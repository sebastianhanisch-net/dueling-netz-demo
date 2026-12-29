"""Rechnet alle Zahlen der App und schreibt dul_daten.json. Die App rechnet selbst nichts: Ein Lauf über 100.000 Schritte dauert Minuten.

Aufruf aus dem Demo-Ordner: python tools/dul_erzeugen.py [Prozesse]  (Dauer: etwa eine Stunde mit 8 Prozessen)."""

import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import numpy as np  # noqa: E402

import dul_constants as C  # noqa: E402
import dul_kern as K  # noqa: E402
import dul_welt as W  # noqa: E402

ZIEL = WURZEL / "dul_daten.json"
ZWISCHEN = WURZEL / "tools" / "_zwischen"      # je Teillauf eine Datei; ein Abbruch verliert nur laufende Teile
KURVENPUNKTE = 40


def name(A, eps, dueling, lr):
    return "a%d_e%g_d%d_lr%g" % (A, eps, int(dueling), lr)


def felder(A):
    w = W.gaenge(A)
    aktiv = w.aktiv.tolist()
    return [aktiv.index(s) for s in (w.start, w.mitte, w.gabel)]


def _auftrag(auftrag):
    A, eps, dueling, lr, anfang = auftrag
    datei = ZWISCHEN / (name(A, eps, dueling, lr) + "__%d.npz" % anfang)
    t = time.time()
    if not datei.exists():
        r = K.bewerte(A, eps, dueling, range(anfang, anfang + 10), lr)
        tmp = datei.with_suffix(".tmp.npz")
        np.savez_compressed(tmp, kurve=r["kurve"], schritt=r["schritt"], Q=r["Q"][:, felder(A)])
        os.replace(tmp, datei)
    return auftrag, time.time() - t


def auftraege():
    anfaenge = list(C.LAEUFE[::10])
    aus = []
    for A in (C.DEFAULT_A,) + tuple(a for a in C.AKTIONSZAHLEN if a != C.DEFAULT_A):
        for eps in C.ZUFALL:
            for dueling in (False, True):
                aus += [(A, eps, dueling, C.TRAINING["lr"], v) for v in anfaenge]
    for lr in C.LERNRATEN_GEGENPROBE:
        for dueling in (False, True):
            aus += [(C.DEFAULT_A, C.DEFAULT_EPS, dueling, lr, v) for v in anfaenge]
    return aus


def rund(x, stellen=5):
    return [float("%.*g" % (stellen, v)) for v in x]


def zusammenbauen():
    daten = {"schritt": None, "lauf": {}, "gegenprobe": {}}
    for A, eps, dueling, lr, anfang in auftraege():
        if anfang != C.LAEUFE[0]:
            continue
        teile = [np.load(ZWISCHEN / (name(A, eps, dueling, lr) + "__%d.npz" % v)) for v in C.LAEUFE[::10]]
        kurve = np.concatenate([t["kurve"] for t in teile])
        ende = K.fehler_am_ende(kurve)
        if lr != C.TRAINING["lr"]:
            daten["gegenprobe"][name(A, eps, dueling, lr)] = {"ende": rund(ende)}
            continue
        schritt = teile[0]["schritt"]
        idx = np.linspace(0, len(schritt) - 1, KURVENPUNKTE + 1).round().astype(int)[1:]
        daten["schritt"] = [int(s) for s in schritt[idx]]
        daten["lauf"][name(A, eps, dueling, lr)] = {
            "ende": rund(ende),
            "kurve": [rund(z, 4) for z in kurve[:, idx]],
            "Q": [[[round(float(v), 3) for v in feld] for feld in lauf] for lauf in np.concatenate([t["Q"] for t in teile])],
        }
    ZIEL.write_text(json.dumps(daten, separators=(",", ":")), encoding="utf-8")
    print("geschrieben:", ZIEL, "(%d KB)" % (ZIEL.stat().st_size // 1024))


def main(prozesse: int):
    ZWISCHEN.mkdir(exist_ok=True)
    alle = auftraege()
    t = time.time()
    with mp.Pool(prozesse) as pool:
        for nr, ((A, eps, dueling, lr, anfang), dauer) in enumerate(pool.imap_unordered(_auftrag, alle), 1):
            print("%3d/%d %-24s ab %d %7.1f s (gesamt %.0f s)" % (nr, len(alle), name(A, eps, dueling, lr), anfang, dauer, time.time() - t),
                  flush=True)
    zusammenbauen()


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else max(1, (os.cpu_count() or 2) // 2))
