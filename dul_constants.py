"""Regler-Stufen, feste Annahmen, Farben und Presets."""

AKTIONSZAHLEN = (5, 10, 20)
ZUFALL = (0.001, 0.2)           # Anteil ε zufälliger Aktionen der bewerteten Regel
DEFAULT_A = 20
DEFAULT_EPS = 0.001
LAEUFE = tuple(range(50, 100))  # alle gespeicherten Läufe; der Zufalls-Seed der App ist die Laufnummer
DEFAULT_SEED = 64               # der Lauf, der in der Voreinstellung beiden Medianen am nächsten liegt
SEED_MIN, SEED_MAX = LAEUFE[0], LAEUFE[-1]

GRUNDWERT = 20261229
GAMMA = 0.99
TRAINING = dict(schritte=100000, lr=3e-3, ziel_alle=10, H=50, batch=32, lern_alle=2, lern_start=200, max_versuch=500, pruefe_alle=500)
LERNRATEN_GEGENPROBE = (1e-3, 1e-2)     # nur bei DEFAULT_A und DEFAULT_EPS gerechnet
ANTEIL_ENDE = 0.1               # „Fehler am Ende“: Mittel der letzten 10 % der Kontrollpunkte
ZEHN, FUENFZIG, FUENF = 10, 50, 5      # Aufbau der Gänge: Felder nach oben, nach rechts, in jedem Seitengang

FARBE_DQN = "#1f77b4"
FARBE_DUELL = "#ff7f0e"
FARBE_WAHR = "#8c8c8c"
FARBE_KONSTANT = "#d62728"
FARBE_FELD = "#eef1f5"
FARBE_START = "#9467bd"
FARBE_GROSS = "#2ca02c"
FARBE_KLEIN = "#a6d96a"

PRESETS = {
    "Viele Aktionen, wenig probiert": {"aktionen": 20, "eps": 0.001, "seed": DEFAULT_SEED},
    "Wenige Aktionen": {"aktionen": 5, "eps": 0.001, "seed": DEFAULT_SEED},
    "Viel probiert": {"aktionen": 10, "eps": 0.2, "seed": DEFAULT_SEED},
}
# Was die Hilfetexte behaupten, prüft tests/test_claims.py an den gespeicherten Läufen.
PRESET_HELP = {
    "Viele Aktionen, wenig probiert": "20 Aktionen, die Regel wählt fast nie zufällig (ε = 0,001). Hier ist der Vorsprung von Dueling am größten.",
    "Wenige Aktionen": "5 Aktionen, ε = 0,001: Dueling liegt noch vorn, aber knapper.",
    "Viel probiert": "10 Aktionen, jede fünfte Aktion ist zufällig (ε = 0,2): kein klarer Unterschied.",
}
