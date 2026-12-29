"""Jede Zahl der README: aus den gespeicherten Läufen nachgerechnet. Dazu ein kurzer Lauf gegen die Speicherung (mit Spielraum, weil
verschiedene Rechenbibliotheken im letzten Bit abweichen können)."""

import math
import re
from pathlib import Path
from statistics import median

import pytest

import dul_constants as C
import dul_evaluation as E
import dul_kern as K
import dul_welt as W

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
ALLE = [(A, eps) for A in C.AKTIONSZAHLEN for eps in C.ZUFALL]


def _v(daten, A, eps, lr=C.TRAINING["lr"]):
    return E.vergleich(daten, A, eps, W.konstante_schaetzung(A, eps), lr)


def test_daten_vollstaendig(daten):
    namen = {E.schluessel(A, eps, d) for A, eps in ALLE for d in (False, True)}
    gegen = {E.schluessel(C.DEFAULT_A, C.DEFAULT_EPS, d, lr) for lr in C.LERNRATEN_GEGENPROBE for d in (False, True)}
    assert set(daten["lauf"]) == namen and set(daten["gegenprobe"]) == gegen
    assert all(len(v["ende"]) == len(v["kurve"]) == len(v["Q"]) == len(C.LAEUFE) for v in daten["lauf"].values())
    assert all(len(v["ende"]) == len(C.LAEUFE) for v in daten["gegenprobe"].values())
    assert daten["schritt"][-1] == C.TRAINING["schritte"]


def test_tabelle_der_fehler(daten):
    for A, eps in ALLE:
        v = _v(daten, A, eps)
        zeile = (f"| {A} | {E.eps_text(eps)} | {E.komma(v['dqn'], 4)} | {E.komma(v['duell'], 4)} | {v['besser']} | {v['unter_dqn']} | "
                 f"{v['unter_duell']} | {E.komma(v['konstant'], 4)} |")
        assert zeile in README, zeile


def test_saetze_bei_wenig_zufall(daten):
    w = [_v(daten, A, 0.001) for A in C.AKTIONSZAHLEN]
    assert all(v["duell"] < v["dqn"] and v["p"] < 0.001 and v["duell"] < v["konstant"] for v in w)
    assert w[0]["faktor"] < w[1]["faktor"] < w[2]["faktor"]
    a, b, c = (E.komma(v["faktor"], 1) for v in w)
    assert f"im Median {a}-mal bei 5, {b}-mal bei 10 und {c}-mal bei 20" in README
    assert f"nur {w[2]['unter_dqn']} DQN-Läufe unter der konstanten Schätzung, mit Dueling {w[2]['unter_duell']}" in README


def test_saetze_bei_viel_zufall(daten):
    w = [_v(daten, A, 0.2) for A in C.AKTIONSZAHLEN]
    assert all(v["p"] > 0.01 and abs(v["dqn"] - v["duell"]) <= 0.1 * min(v["dqn"], v["duell"]) for v in w)
    assert "Mediane höchstens 10 % auseinander" in README
    assert w[0]["dqn"] < w[0]["duell"] and abs(w[0]["p"] - 0.015) < 0.001
    assert f"lag hier das DQN knapp und in {w[0]['schlechter']} Läufen vorn (p = 0,015)" in README


def test_trainingslaenge(daten):
    a = E.median_kurve(daten["lauf"][E.schluessel(5, 0.001, False)]["kurve"])
    b = E.median_kurve(daten["lauf"][E.schluessel(5, 0.001, True)]["kurve"])
    vorn = [s for s, x, y in zip(daten["schritt"], a, b) if x < y]
    assert vorn == [s for s in daten["schritt"] if vorn[0] <= s <= vorn[-1]]      # ein zusammenhängender Abschnitt
    assert f"von {E.tausender(vorn[0])} bis {E.tausender(vorn[-1])} Schritten das DQN vorn" in README
    i = daten["schritt"].index(20500)
    assert f"bei 20.500 Schritten {E.komma(a[i], 3)} gegen {E.komma(b[i], 3)}" in README


def test_gegenprobe(daten):
    for lr in C.LERNRATEN_GEGENPROBE:
        v = _v(daten, C.DEFAULT_A, C.DEFAULT_EPS, lr)
        zeile = (f"| {E.eps_text(lr)} | {E.komma(v['dqn'], 4)} | {E.komma(v['duell'], 4)} | {v['besser']} | {v['unter_dqn']} | "
                 f"{v['unter_duell']} |")
        assert zeile in README, zeile
        assert v["duell"] < v["dqn"] and v["p"] < 0.001


def test_voreinstellungen_zeigen_was_ihr_hilfetext_sagt(daten):
    viele, wenige, probiert = (_v(daten, p["aktionen"], p["eps"]) for p in C.PRESETS.values())
    assert viele["p"] < 0.001 and wenige["p"] < 0.001 and probiert["p"] > 0.01
    assert viele["faktor"] == max(_v(daten, A, eps)["faktor"] for A, eps in ALLE)
    assert 1 < wenige["faktor"] < viele["faktor"]


def test_voreingestellter_lauf_liegt_nahe_den_medianen(daten):
    a, b = (daten["lauf"][E.schluessel(C.DEFAULT_A, C.DEFAULT_EPS, d)]["ende"] for d in (False, True))
    ma, mb = median(a), median(b)
    abstand = [abs(math.log(x / ma)) + abs(math.log(y / mb)) for x, y in zip(a, b)]
    assert C.LAEUFE[abstand.index(min(abstand))] == C.DEFAULT_SEED
    assert f"Zufalls-Seed {C.DEFAULT_SEED}, in der Voreinstellung" in README


def test_ein_kurzer_lauf_passt_zur_speicherung(daten):
    r = K.bewerte(C.DEFAULT_A, C.DEFAULT_EPS, True, [C.DEFAULT_SEED], schritte=daten["schritt"][0])
    alt = daten["lauf"][E.schluessel(C.DEFAULT_A, C.DEFAULT_EPS, True)]["kurve"][E.lauf_index(C.DEFAULT_SEED)][0]
    assert float(r["kurve"][0, -1]) == pytest.approx(alt, rel=0.2)


def test_testzahl_der_readme():
    assert re.search(r"\d+ Tests", README)
