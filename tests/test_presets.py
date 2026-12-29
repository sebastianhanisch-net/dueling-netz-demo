"""Presets und Permalink: vollständig, gültige Werte, und das erste Preset ist die Standardeinstellung."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import dul_constants as C
import dul_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def test_jedes_preset_hat_hilfe_und_gueltige_werte():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert preset["aktionen"] in C.AKTIONSZAHLEN and preset["eps"] in C.ZUFALL and C.SEED_MIN <= preset["seed"] <= C.SEED_MAX
        assert C.PRESET_HELP[name]


def test_erstes_preset_ist_die_standardeinstellung():
    erstes = next(iter(C.PRESETS.values()))
    assert {P.PRESET_KEYS[k]: w for k, w in erstes.items()} == {k: s.default for k, s in P.SETTING_SPECS.items()}


def test_zufalls_seeds_sind_die_gespeicherten_laeufe():
    assert C.LAEUFE == tuple(range(C.SEED_MIN, C.SEED_MAX + 1))


@pytest.mark.parametrize("parameter, A, eps, seed", [
    ({"aktionen": "5", "eps": "0.2", "seed": "77"}, 5, 0.2, 77),
    ({"aktionen": "7", "eps": "0.5", "seed": "5000"}, C.DEFAULT_A, C.DEFAULT_EPS, C.SEED_MAX),
    ({"aktionen": "x", "seed": "0"}, C.DEFAULT_A, C.DEFAULT_EPS, C.SEED_MIN),
    ({}, C.DEFAULT_A, C.DEFAULT_EPS, C.DEFAULT_SEED),
])
def test_permalink(parameter, A, eps, seed):
    at = AppTest.from_file(APP, default_timeout=300)
    for name, wert in parameter.items():
        at.query_params[name] = wert
    at.run()
    assert not at.exception
    assert at.sidebar.radio(key="aktionen_wahl").value == A
    assert at.sidebar.radio(key="eps_wahl").value == eps
    assert at.sidebar.number_input(key="seed_input").value == seed
