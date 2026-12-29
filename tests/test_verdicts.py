"""Verdikt und Kennzahlen an von Hand gesetzten Werten."""

import pytest

import dul_evaluation as E


def _daten(dqn, duell):
    return {"lauf": {"a20_e0.001_d0_lr0.003": {"ende": dqn}, "a20_e0.001_d1_lr0.003": {"ende": duell}}}


def test_vorzeichentest_von_hand():
    assert E.vorzeichentest(0, 0) == 1.0 and E.vorzeichentest(5, 0) == pytest.approx(2 / 32)


def test_deutlich_kleiner_und_unter_der_konstanten():
    art, text = E.verdikt(_daten([0.03] * 40 + [0.01] * 10, [0.006] * 50), 20, 0.001, 0.02)
    assert art == "success"
    for teil in ("5,0-mal kleiner", "0,0300", "0,0060", "in 50 Läufen kleiner und in 0 größer", "10 DQN- und 50 Dueling-Läufe", "0,0200"):
        assert teil in text, teil


def test_kleiner_aber_ueber_der_konstanten():
    art, text = E.verdikt(_daten([0.3] * 50, [0.1] * 50), 20, 0.001, 0.02)
    assert art == "info" and "nicht unter der konstanten Schätzung" in text


def test_wenig_kleiner():
    art, text = E.verdikt(_daten([0.012] * 50, [0.01] * 50), 20, 0.001, 0.02)
    assert art == "success" and "ein wenig" in text and "1,20" in text


def test_schadet_und_kein_unterschied():
    art, text = E.verdikt(_daten([0.006] * 50, [0.01] * 50), 20, 0.001, 0.02)
    assert art == "warning" and "schadet" in text
    art, text = E.verdikt(_daten([0.006, 0.01] * 25, [0.01, 0.006] * 25), 20, 0.001, 0.02)
    assert art == "info" and "Kein klarer Unterschied" in text


def test_formate():
    assert E.eps_text(0.001) == "0,001" and E.komma(0.0057, 4) == "0,0057" and E.lauf_index(50) == 0 and E.lauf_index(99) == 49
    assert E.median_kurve([[1, 4], [3, 6], [2, 5]]) == [2, 5]
