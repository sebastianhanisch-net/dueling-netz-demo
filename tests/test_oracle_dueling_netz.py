"""Orakel: andere Rechenwege für die Teile, auf denen die Aussagen stehen.

1. Wahre Werte der Regel (lineares Gleichungssystem) gegen Simulation in der Welt.
2. Dieselben Werte gegen wiederholtes Einsetzen in die Bellman-Gleichung.
3. Konstante Schätzung gegen eine Suche über viele Zahlen."""

import numpy as np
import pytest

import dul_constants as C
import dul_welt as W
import rb_rng as rng


@pytest.mark.parametrize("eps", C.ZUFALL)
def test_wahre_werte_gegen_bellman_iteration(eps):
    w = W.gaenge(10)
    pi, Q = w.regel(eps)
    neu = np.zeros_like(Q)
    for _ in range(3000):
        V = (pi * neu).sum(axis=1)
        V[list(w.ziele)] = 0.0
        neu = w.lohn + w.gamma * V[w.folge] * (1.0 - w.ende)
    assert neu[w.aktiv] == pytest.approx(Q[w.aktiv], abs=1e-9)


def test_wahrer_wert_gegen_simulation():
    """Ab der Gabelung 4000 Versuche laufen lassen (erste Aktion „hoch“, danach die Regel mit ε = 0,2); Mittel gegen den exakten Wert."""
    w = W.gaenge(5)
    pi, Q = w.regel(0.2)
    kum = np.cumsum(pi, axis=1)
    S, T = 4000, 400
    s = np.full(S, w.folge[w.gabel, 0])
    summe = w.lohn[w.gabel, 0] * np.ones(S)
    offen = np.ones(S, dtype=bool) & (w.ende[w.gabel, 0] == 0)
    rabatt = w.gamma
    for t in range(T):
        u = rng.uniform(23, 1, np.arange(S), t)
        a = np.minimum((u[:, None] >= kum[s]).sum(axis=1), 4)
        summe += np.where(offen, rabatt * w.lohn[s, a], 0.0)
        offen = offen & (w.ende[s, a] == 0)
        s = w.folge[s, a]
        rabatt *= w.gamma
    fehler = summe.std() / np.sqrt(S)
    assert abs(summe.mean() - Q[w.gabel, 0]) < 4 * fehler + 1e-3


@pytest.mark.parametrize("A", C.AKTIONSZAHLEN)
def test_konstante_schaetzung_gegen_suche(A):
    w = W.gaenge(A)
    Q = w.regel(0.001)[1][w.aktiv]
    beste = min(float(((Q - z) ** 2).mean()) for z in np.linspace(0, 1, 2001))
    assert W.konstante_schaetzung(A, 0.001) == pytest.approx(beste, abs=1e-6)
