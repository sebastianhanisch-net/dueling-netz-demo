"""Die feste Regel bewerten, mit gewöhnlichem Kopf (DQN) oder zerlegtem Kopf (Dueling), für S Läufe gleichzeitig. Lernziel: Belohnung plus der
über die Aktionswahrscheinlichkeiten der Regel gemittelte Folgewert des Zielnetzes (kein Maximum), quadratischer Verlust."""

import numpy as np

import dul_constants as C
import dul_welt as W
import rb_netz as netze
import rb_rng as rng


def bewerte(A: int, eps: float, dueling: bool, laeufe, lr: float = C.TRAINING["lr"], schritte: int = C.TRAINING["schritte"],
            grundwert: int = C.GRUNDWERT) -> dict:
    """Zurück: `schritt` (Kontrollpunkte), `kurve` (S, Kontrollpunkte: mittlerer quadratischer Fehler gegen die wahren Werte) und `Q`
    (S, Felder ohne Ziele, A: Schätzungen am Ende)."""
    w = W.gaenge(A)
    k = C.TRAINING
    batch, pruefe_alle = k["batch"], k["pruefe_alle"]
    pi, wahr = w.regel(eps)
    kum = np.cumsum(pi, axis=1)
    laeufe = np.asarray(laeufe, dtype=np.int64)
    S = len(laeufe)
    zeilen = np.arange(S)[:, None]
    X = np.eye(w.n)
    alle = np.broadcast_to(X[w.aktiv], (S, len(w.aktiv), w.n))
    netz = netze.Netz(S, w.n, A, k["H"], grundwert, laeufe, dueling=dueling)
    zielnetz = netz.kopie()
    adam = netze.Adam(netz.p)
    bs, ba, bn = (np.zeros((S, schritte), dtype=np.int64) for _ in range(3))
    br, bd = np.zeros((S, schritte)), np.zeros((S, schritte))
    s = np.full(S, w.start, dtype=np.int64)
    dauer = np.zeros(S, dtype=np.int64)
    punkte, kurve = [], []
    for t in range(schritte):
        u = rng.uniform(grundwert, rng.STROM_ZUFALLSAKTION, laeufe, t)
        a = np.minimum((u[:, None] >= kum[s]).sum(axis=1), A - 1)
        sn, r, fertig = w.folge[s, a], w.lohn[s, a], w.ende[s, a]
        bs[:, t], ba[:, t], br[:, t], bn[:, t], bd[:, t] = s, a, r, sn, fertig
        dauer += 1
        neu = (fertig > 0) | (dauer >= k["max_versuch"])
        s = np.where(neu, w.start, sn)
        dauer = np.where(neu, 0, dauer)
        if t >= k["lern_start"] and t % k["lern_alle"] == 0:
            v = rng.uniform(grundwert, rng.STROM_STICHPROBE, laeufe[:, None], (t * 64 + np.arange(batch))[None, :])
            j = (v * (t + 1)).astype(np.int64)
            folge = bn[zeilen, j]
            q_folge = zielnetz.vor(X[folge])[0]
            soll = br[zeilen, j] + w.gamma * (q_folge * pi[folge]).sum(axis=2) * (1.0 - bd[zeilen, j])
            qa, c = netz.vor(X[bs[zeilen, j]])
            aj = ba[zeilen, j][:, :, None]
            delta = np.take_along_axis(qa, aj, axis=2)[:, :, 0] - soll
            dQ = np.zeros_like(qa)
            np.put_along_axis(dQ, aj, (delta / batch)[:, :, None], axis=2)
            adam.schritt(netz.p, netz.rueck(c, dQ), lr)
        if t % k["ziel_alle"] == 0:
            zielnetz.uebernimm(netz)
        if (t + 1) % pruefe_alle == 0 or t + 1 == schritte:
            Q = netz.vor(alle)[0]
            punkte.append(t + 1)
            kurve.append(((Q - wahr[w.aktiv][None]) ** 2).mean(axis=(1, 2)))
    return {"schritt": np.array(punkte), "kurve": np.stack(kurve, axis=1), "Q": Q}


def fehler_am_ende(kurve: np.ndarray) -> np.ndarray:
    """Mittel der letzten 10 % der Kontrollpunkte je Lauf."""
    zehntel = max(1, int(round(kurve.shape[1] * C.ANTEIL_ENDE)))
    return kurve[:, -zehntel:].mean(axis=1)
