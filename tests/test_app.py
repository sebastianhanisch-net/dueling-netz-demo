"""Rauchtest mit Streamlits AppTest: jede Einstellung, jeder Knopf, die Grenzen des Zufalls-Seeds."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import dul_constants as C

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _app(**parameter) -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    for name, wert in parameter.items():
        at.query_params[name] = str(wert)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


@pytest.mark.parametrize("A", C.AKTIONSZAHLEN)
@pytest.mark.parametrize("eps", C.ZUFALL)
def test_jede_einstellung(A, eps):
    at = _app(aktionen=A, eps=eps)
    assert [m.label for m in at.metric] == ["Fehler am Ende: DQN", "Fehler am Ende: Dueling", "Konstante Schätzung"]
    meldungen = list(at.success) + list(at.info) + list(at.warning)
    assert len(meldungen) == 1 and f"bei {A} Aktionen" in meldungen[0].value


@pytest.mark.parametrize("seed", [C.SEED_MIN, C.SEED_MAX])
def test_zufalls_seed_an_den_grenzen(seed):
    assert _app(seed=seed).sidebar.number_input(key="seed_input").value == seed


def test_pflichtteile_der_seite():
    at = _app()
    assert at.title[0].value == "🧭 Was ist ein Feld wert?"
    assert [e.label for e in at.expander] == ["So funktioniert die Zerlegung", "📐 Mathematische Formulierung"]
    assert at.get("download_button") and at.selectbox(key="feld").value == "Mitte des langen Gangs"


@pytest.mark.parametrize("feld", ["Start", "Gabelung"])
def test_anderes_feld(feld):
    at = _app()
    at.selectbox(key="feld").set_value(feld).run()
    assert not at.exception


def test_jeder_button_ohne_fehler():
    namen = [b.label for b in _app().button]
    assert set(C.PRESETS) <= set(namen)
    for index in range(len(namen)):
        at = _app()
        at.button[index].click().run()
        assert not at.exception, namen[index]
