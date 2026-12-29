"""Kennzahlen, Verdikt und Zahlenformate. Alle Messwerte kommen aus dul_daten.json (tools/dul_erzeugen.py)."""

import json
from functools import lru_cache
from math import comb
from pathlib import Path
from statistics import median

import dul_constants as C

DATEN = Path(__file__).resolve().parent / "dul_daten.json"
DEUTLICH = 1.5      # ab diesem Verhältnis der Mediane „deutlich kleiner“


@lru_cache(maxsize=1)
def lade_daten() -> dict:
    return json.loads(DATEN.read_text(encoding="utf-8"))


def schluessel(A: int, eps: float, dueling: bool, lr: float = C.TRAINING["lr"]) -> str:
    return "a%d_e%g_d%d_lr%g" % (A, eps, int(dueling), lr)


def vorzeichentest(besser: int, schlechter: int) -> float:
    """Zweiseitiger Vorzeichentest für gepaarte Läufe; Gleichstände zählen nicht."""
    m = besser + schlechter
    if m == 0:
        return 1.0
    k = min(besser, schlechter)
    return min(1.0, 2 * sum(comb(m, i) for i in range(k + 1)) / 2 ** m)


def vergleich(daten: dict, A: int, eps: float, konstant: float, lr: float = C.TRAINING["lr"]) -> dict:
    """Fehler am Ende je Netz (Median über die Läufe), Zahl der Läufe, in denen Dueling darunter bzw. darüber liegt, und Zahl der Läufe
    unter der konstanten Schätzung. `teil` ist bei anderer Lernrate die Gegenprobe."""
    teil = "lauf" if lr == C.TRAINING["lr"] else "gegenprobe"
    a, b = daten[teil][schluessel(A, eps, False, lr)]["ende"], daten[teil][schluessel(A, eps, True, lr)]["ende"]
    besser = sum(y < x for x, y in zip(a, b))
    schlechter = sum(y > x for x, y in zip(a, b))
    return {"dqn": median(a), "duell": median(b), "faktor": median(a) / median(b), "besser": besser, "schlechter": schlechter,
            "p": vorzeichentest(besser, schlechter), "laeufe": len(a), "unter_dqn": sum(x < konstant for x in a),
            "unter_duell": sum(x < konstant for x in b), "konstant": konstant}


def verdikt(daten: dict, A: int, eps: float, konstant: float) -> tuple[str, str]:
    """(Art der Meldung, Text) zur Kernfrage."""
    v = vergleich(daten, A, eps, konstant)
    zahlen = (f"Fehler am Ende, Median über {v['laeufe']} Läufe: DQN **{komma(v['dqn'], 4)}**, Dueling **{komma(v['duell'], 4)}**; Dueling war in "
              f"{v['besser']} Läufen kleiner und in {v['schlechter']} größer. Eine konstante Schätzung hätte {komma(konstant, 4)}; darunter liegen "
              f"{v['unter_dqn']} DQN- und {v['unter_duell']} Dueling-Läufe.")
    wo = f"bei {A} Aktionen und ε = {eps_text(eps)}"
    if v["p"] < 0.01 and v["duell"] < v["dqn"]:
        wie = f"**Ja: der Fehler ist mit Zerlegung im Median {komma(v['faktor'], 1)}-mal kleiner** {wo}." if v["faktor"] >= DEUTLICH else \
              f"**Ja, ein wenig: der Fehler ist mit Zerlegung im Median kleiner** (Verhältnis {komma(v['faktor'], 2)}) {wo}."
        art = "success" if v["duell"] < konstant else "info"
        if v["duell"] >= konstant:
            wie += " Beide liegen aber nicht unter der konstanten Schätzung: Sie sind hier nicht besser als eine einzige Zahl für alles."
        return art, wie + " " + zahlen
    if v["p"] < 0.01 and v["duell"] > v["dqn"]:
        return "warning", f"**Nein, hier schadet die Zerlegung** {wo}. " + zahlen
    return "info", f"**Kein klarer Unterschied** {wo}. " + zahlen


def lauf_index(seed: int) -> int:
    return C.LAEUFE.index(seed)


def median_kurve(kurven: list) -> list:
    return [median(z) for z in zip(*kurven)]


def komma(x: float, stellen: int = 1) -> str:
    return f"{x:.{stellen}f}".replace(".", ",")


def eps_text(eps: float) -> str:
    return ("%g" % eps).replace(".", ",")


def tausender(x) -> str:
    return f"{int(round(x)):,}".replace(",", ".")
