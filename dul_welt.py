"""Die drei Gänge (nach Wang u. a. 2016): 10 Felder nach oben (Start unten), 50 nach rechts, dort 5 hinauf (Belohnung 1) und 5 hinunter
(Belohnung 0,5). Aktionen hoch, runter, rechts, links und A − 4 mal „warten“. Dazu die bewertete Regel und ihre exakten Werte."""

from functools import lru_cache

import numpy as np

import dul_constants as C

_RICHTUNG = ((0, 1), (0, -1), (1, 0), (-1, 0))


def aktionsnamen(A: int) -> list:
    return ["hoch", "runter", "rechts", "links"] + ["warten %d" % (i + 1) for i in range(A - 4)]


class Gaenge:
    def __init__(self, A: int, gamma: float = C.GAMMA):
        assert A >= 5
        self.A, self.gamma = A, gamma
        oben, lang, seite = C.ZEHN, C.FUENFZIG, C.FUENF
        felder = [(0, y) for y in range(oben)] + [(x, oben - 1) for x in range(1, lang + 1)]
        felder += [(lang, oben - 1 + i) for i in range(1, seite + 1)] + [(lang, oben - 1 - i) for i in range(1, seite + 1)]
        nr = {f: i for i, f in enumerate(felder)}
        self.felder = felder
        self.n = len(felder)
        self.start = nr[(0, 0)]
        self.mitte = nr[(lang // 2, oben - 1)]
        self.gabel = nr[(lang, oben - 1)]
        self.ziele = {nr[(lang, oben - 1 + seite)]: 1.0, nr[(lang, oben - 1 - seite)]: 0.5}
        self.folge = np.zeros((self.n, A), dtype=np.int64)
        self.lohn = np.zeros((self.n, A))
        self.ende = np.zeros((self.n, A))
        for i, (x, y) in enumerate(felder):
            for a in range(A):
                j = nr.get((x + _RICHTUNG[a][0], y + _RICHTUNG[a][1]), i) if a < 4 else i
                self.folge[i, a] = j
                if j in self.ziele:
                    self.lohn[i, a], self.ende[i, a] = self.ziele[j], 1.0
        self.aktiv = np.array([i for i in range(self.n) if i not in self.ziele], dtype=np.int64)

    def optimum(self):
        V = np.zeros(self.n)
        for _ in range(5000):
            Q = self.lohn + self.gamma * V[self.folge] * (1.0 - self.ende)
            neu = Q.max(axis=1)
            neu[list(self.ziele)] = 0.0
            if np.abs(neu - V).max() < 1e-13:
                return neu, Q
            V = neu
        raise RuntimeError("Value Iteration nicht konvergiert")

    def regel(self, eps: float):
        """Die bewertete Regel (ε-gierig auf den besten Werten, Gleichstände gleich verteilt) und ihre exakten Q-Werte."""
        _, Qs = self.optimum()
        best = (Qs >= Qs.max(axis=1, keepdims=True) - 1e-12).astype(float)
        pi = (1.0 - eps) * best / best.sum(axis=1, keepdims=True) + eps / self.A
        P = np.zeros((self.n, self.n))
        for a in range(self.A):
            np.add.at(P, (np.arange(self.n), self.folge[:, a]), pi[:, a] * (1.0 - self.ende[:, a]))
        R = (pi * self.lohn).sum(axis=1)
        for z in self.ziele:
            P[z], R[z] = 0.0, 0.0
        V = np.linalg.solve(np.eye(self.n) - self.gamma * P, R)
        return pi, self.lohn + self.gamma * V[self.folge] * (1.0 - self.ende)


@lru_cache(maxsize=None)
def gaenge(A: int) -> Gaenge:
    return Gaenge(A)


@lru_cache(maxsize=None)
def konstante_schaetzung(A: int, eps: float) -> float:
    """Kleinster Fehler, den eine einzige Zahl für alle Felder und Aktionen erreicht: die Streuung der wahren Werte."""
    w = gaenge(A)
    Q = w.regel(eps)[1][w.aktiv]
    return float(Q.var())
