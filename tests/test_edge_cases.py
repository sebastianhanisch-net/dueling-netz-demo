"""Enden der Regler und Sonderfälle."""

import numpy as np
import pytest

import dul_constants as C
import dul_evaluation as E
import dul_visualization as V
import dul_welt as W
from dul_pdf_export import build_pdf


@pytest.mark.parametrize("A", C.AKTIONSZAHLEN)
@pytest.mark.parametrize("eps", C.ZUFALL)
def test_pdf_fuer_jede_einstellung(daten, A, eps):
    pdf = build_pdf(daten, A, eps)
    assert pdf[:5] == b"%PDF-" and len(pdf) > 1000


def test_alle_achsen_fest(daten):
    a, b = daten["lauf"][E.schluessel(5, 0.001, False)], daten["lauf"][E.schluessel(5, 0.001, True)]
    figuren = (V.build_gaenge(), V.build_fehler(daten["schritt"], a["kurve"][0], b["kurve"][0], (a["kurve"][1], b["kurve"][1]), 0.02),
               V.build_aktionen(5, a["Q"][0][0], b["Q"][0][0], np.zeros(5)))
    for fig in figuren:
        assert all(x.fixedrange for x in list(fig.select_xaxes()) + list(fig.select_yaxes()))


def test_wenigste_aktionen_haben_genau_ein_warten():
    assert W.aktionsnamen(5) == ["hoch", "runter", "rechts", "links", "warten 1"]
