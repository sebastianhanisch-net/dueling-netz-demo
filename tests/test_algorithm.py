"""Bausteine einzeln: Welt, Regel, Zerlegung im Netz, Gradient, Handbeispiel, kurze Läufe."""

import numpy as np
import pytest

import dul_constants as C
import dul_kern as K
import dul_welt as W
import rb_netz as netze
import rb_rng as rng


@pytest.mark.parametrize("A", C.AKTIONSZAHLEN)
def test_welt(A):
    w = W.gaenge(A)
    assert w.n == 70 and len(w.aktiv) == 68 and len(W.aktionsnamen(A)) == A
    assert w.folge[w.start, 0] != w.start and w.folge[w.start, 1] == w.start          # hoch geht, runter nicht
    assert (w.folge[:, 4:] == np.arange(w.n)[:, None]).all()                          # „warten“ bleibt stehen
    assert sorted(w.ziele.values()) == [0.5, 1.0]


@pytest.mark.parametrize("eps", C.ZUFALL)
def test_regel_ist_eine_verteilung_und_fast_immer_gierig(eps):
    w = W.gaenge(10)
    pi, Q = w.regel(eps)
    assert pi.sum(axis=1) == pytest.approx(np.ones(w.n)) and (pi >= eps / 10 - 1e-15).all()
    assert pi[w.start, 0] == pytest.approx(1 - eps + eps / 10)                        # am Start führt nur „hoch“ weiter
    assert (Q[w.aktiv] >= 0).all() and Q[w.aktiv].max() == pytest.approx(1.0)


def _netz(dueling):
    return netze.Netz(1, 3, 4, 6, 5, [0], dueling=dueling)


def test_vorteile_haben_mittel_null_und_q_ist_wert_plus_vorteil():
    netz = _netz(True)
    x = rng.uniform(5, 9, 0, np.arange(6)).reshape(1, 2, 3)
    q, _ = netz.vor(x)
    for name in ("a2.W", "a2.b"):
        netz.p[name] = netz.p[name] * 0
    nur_wert, _ = netz.vor(x)
    assert (nur_wert - nur_wert[..., :1]) == pytest.approx(np.zeros((1, 2, 4)))       # ohne Vorteile sind alle Aktionen gleich V
    assert (q - nur_wert).mean(axis=2) == pytest.approx(np.zeros((1, 2)), abs=1e-12)  # die Vorteile ändern das Mittel nicht


def test_handbeispiel_wert_hebt_alle_aktionen():
    V, A = 2.0, np.array([1.0, 0.0, -1.0, 0.0])
    q = V + A - A.mean()
    assert q.tolist() == [3.0, 2.0, 1.0, 2.0]
    assert ((V + 0.5) + A - A.mean() - q).tolist() == [0.5] * 4


@pytest.mark.parametrize("dueling", [False, True])
def test_gradient_gegen_numerische_ableitung(dueling):
    netz = _netz(dueling)
    x = rng.uniform(5, 9, 0, np.arange(6)).reshape(1, 2, 3)
    gewicht = rng.uniform(5, 9, 1, np.arange(8)).reshape(1, 2, 4) - 0.5

    def verlust():
        return float((netz.vor(x)[0] * gewicht).sum())

    g = netz.rueck(netz.vor(x)[1], gewicht)
    h = 1e-6
    for name, wert in netz.p.items():
        for stelle in ((0, 0, 0), tuple(np.array(wert.shape) - 1)):
            alt = wert[stelle]
            wert[stelle] = alt + h
            oben = verlust()
            wert[stelle] = alt - h
            unten = verlust()
            wert[stelle] = alt
            assert g[name][stelle] == pytest.approx((oben - unten) / (2 * h), abs=1e-5), (name, stelle)


def test_kurzer_lauf_wiederholbar_und_unabhaengig_vom_stapel():
    a = K.bewerte(5, 0.001, True, [1, 2], schritte=1200)
    b = K.bewerte(5, 0.001, True, [2], schritte=1200)
    assert a["schritt"].tolist() == [500, 1000, 1200] and a["kurve"].shape == (2, 3) and a["Q"].shape == (2, 68, 5)
    assert a["kurve"][1] == pytest.approx(b["kurve"][0], rel=1e-9)


def test_dueling_aendert_den_lauf():
    a = K.bewerte(20, 0.001, False, [50], schritte=1500)["kurve"]
    b = K.bewerte(20, 0.001, True, [50], schritte=1500)["kurve"]
    assert b[0, -1] < a[0, -1]


def test_fehler_am_ende_ist_das_mittel_der_letzten_zehn_prozent():
    kurve = np.arange(40.0)[None, :]
    assert K.fehler_am_ende(kurve).tolist() == [np.mean([36, 37, 38, 39])]
