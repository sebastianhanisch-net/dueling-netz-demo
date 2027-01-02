# Was ist ein Feld wert? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-dueling-netz-demo.streamlit.app/)**

Stück der Linie „Vier Reparaturen für DQN“ in der „Konzepte“-Reihe der Website „Sebastian Hanisch – Operations Research und Machine Learning“.
Die Linie nimmt ein kleines DQN und tauscht je Stück einen Baustein: hier **den Kopf des Netzes** (Dueling). Das Grundverfahren zeigt die
[DQN-Demo](https://github.com/sebastian-hanisch/dqn-demo).

## Warum dieses Problem

Ein Roboter fährt durch Gänge und hat neben den vier Richtungen mehrere Aktionen „warten“, die nichts bewirken. Ein gewöhnliches DQN hat für jede
Aktion einen eigenen Ausgang, auch wenn die meisten kaum vorkommen. **Dueling** teilt das Netz in eine Zahl je Feld (den Mittelwert über alle Aktionen) und einen Vorteil je Aktion. Die Frage
der Demo: **Sinkt dadurch der Fehler der geschätzten Werte, wenn eine feste Regel bewertet wird?**

## Modell

- **Welt** (nach Wang u. a. 2016): 10 Felder nach oben, 50 nach rechts, dort 5 hinauf (Belohnung 1) und 5 hinunter (Belohnung 0,5), Abzinsung 0,99,
  Versuch höchstens 500 Schritte. Aktionen: hoch, runter, rechts, links und 1, 6 oder 16 mal „warten“ (zusammen 5, 10 oder 20). Lage und Höhe der
  Belohnungen sind eigene Festlegungen.
- **Nur Bewerten:** Der Roboter folgt fest der besten Politik und wählt mit Anteil ε (0,001 oder 0,2) irgendeine Aktion. Gelernt wird der Wert dieser
  Regel: Das Lernziel mittelt den Folgewert über die Wahrscheinlichkeiten der Regel (kein Maximum), quadratischer Verlust.
- **Die eine Änderung:** statt eines Kopfs mit 50 Einheiten zwei Ströme mit je 25 Einheiten, Q = V + A − Mittel(A). Alle Formeln und Regeln stehen im
  Expander 📐 der App.

## Methodik

- **Verfahren:** kleines Netz in NumPy (gemeinsame Schicht mit 50 Einheiten, Adam mit Lernrate 0,003, Zielnetz alle 10 Schritte, Stapel 32),
  100.000 Schritte je Lauf; beide Netze bis auf den Kopf gleich.
- **Zufall:** SplitMix64. Der Zufalls-Seed der App ist die Nummer des Laufs; beide Netze erleben mit demselben Seed dieselben Schritte.
- **Messreihen:** 50 gepaarte Läufe (Nummern 50 bis 99) je Einstellung, gespeichert in `dul_daten.json`; neu rechnen mit
  `python tools/dul_erzeugen.py`. Die App rechnet selbst nichts, ein Lauf dauert Minuten.
- **Voreingestellter Lauf:** Zufalls-Seed 64, in der Voreinstellung der Lauf, der den Medianen beider Netze am nächsten liegt.
- **Fehler am Ende:** mittlere quadratische Abweichung von den exakt berechneten Werten, Mittel der letzten 10 % der Kontrollpunkte.
- **Maßstab:** die konstante Schätzung, der kleinste Fehler, den eine einzige Zahl für alle Felder und Aktionen erreicht. Wer darüber liegt, ist im
  Fehler nicht besser als eine einzige Zahl für alle Felder und Aktionen.

## Befunde (gemessen)

**Fehler am Ende, Median über 50 Läufe** (kleiner ist besser):

| Aktionen | ε | DQN | Dueling | Dueling kleiner in | DQN unter konstant | Dueling unter konstant | konstante Schätzung |
|---|---|---|---|---|---|---|---|
| 5 | 0,001 | 0,0047 | 0,0034 | 41 | 50 | 50 | 0,0196 |
| 5 | 0,2 | 0,0010 | 0,0010 | 16 | 50 | 50 | 0,0261 |
| 10 | 0,001 | 0,0081 | 0,0040 | 47 | 50 | 50 | 0,0195 |
| 10 | 0,2 | 0,0012 | 0,0011 | 23 | 50 | 50 | 0,0262 |
| 20 | 0,001 | 0,0170 | 0,0069 | 50 | 30 | 48 | 0,0195 |
| 20 | 0,2 | 0,0015 | 0,0014 | 30 | 50 | 50 | 0,0262 |

- Wird außer der besten Aktion kaum etwas probiert (ε = 0,001), hat Dueling bei allen drei Aktionszahlen den kleineren Fehler (Vorzeichentest,
  p < 0,001). Der Vorsprung wächst mit den Aktionen: im Median 1,4-mal bei 5, 2,1-mal bei 10 und 2,4-mal bei 20.
- Ist jede fünfte Aktion zufällig (ε = 0,2), zeigt sich am Ende kein großer Unterschied (Mediane höchstens 10 % auseinander, p > 0,01).
  Bei 5 Aktionen lag hier das DQN knapp und in 34 Läufen vorn (p = 0,015).
- Bei 20 Aktionen und ε = 0,001 liegen am Ende nur 30 DQN-Läufe unter der konstanten Schätzung, mit Dueling 48.

**Gegenprobe** mit anderen Lernraten (20 Aktionen, ε = 0,001, gleiche Lernrate für beide):

| Lernrate | DQN | Dueling | Dueling kleiner in | DQN unter konstant | Dueling unter konstant |
|---|---|---|---|---|---|
| 0,001 | 0,0132 | 0,0057 | 49 | 35 | 46 |
| 0,01 | 0,0407 | 0,0138 | 47 | 3 | 37 |

Dueling hat damit an allen drei Lernraten den kleineren Fehler (Vorzeichentest, p < 0,001).

## Ehrliche Grenzen

- Die Demo bewertet nur eine feste Regel. Ob Dueling beim Steuern hilft, zeigt sie nicht.
- Die Reihenfolge hängt von der Trainingslänge ab: Bei 5 Aktionen und ε = 0,001 lag an den gespeicherten Kontrollpunkten
  (alle 2.500 Schritte) im Median von 10.500 bis 25.500 Schritten das DQN vorn, davor und
  danach Dueling (bei 20.500 Schritten 0,013 gegen 0,029).
- Die Aktionen „warten“ ändern nichts am Feld und sind untereinander gleich: ein für Dueling günstiger Fall.
- Ohne die Atari-Zusätze der Originalarbeit (Gradientenkappung, Faktor 1/√2); für den Korridorversuch nennen Wang u. a. sie nicht.
- Alle Aussagen gelten für diese Gänge, 100.000 Schritte und diese Einstellungen.
- Die gespeicherten Zahlen stammen von Windows. Andere Rechenbibliotheken können im letzten Bit abweichen und damit einzelne Läufe ändern.

## Verifikation

95 Tests.

- **Orakel** (`tests/test_oracle_dueling_netz.py`): wahre Werte aus dem Gleichungssystem gegen wiederholtes Einsetzen und gegen Simulation,
  konstante Schätzung gegen eine Suche.
- **Bausteine** (`tests/test_algorithm.py`): Welt und Regel, Zerlegung im Netz, Gradient gegen numerische Ableitung, Handbeispiel, Wiederholbarkeit.
- **Aussagen** (`tests/test_claims.py`): jede Zahl der Tabellen oben aus `dul_daten.json` nachgerechnet, dazu ein kurzer Lauf gegen die Speicherung.
- **Oberfläche:** AppTest für jede Einstellung, jeden Knopf, Presets, Permalink, Layout und Footer.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `dul_kern.py` | Bewerten der Regel mit gewöhnlichem oder zerlegtem Kopf |
| `rb_netz.py`, `rb_rng.py` | kleines Netz mit Adam und SplitMix64-Zufall, gleich in allen Stücken der Linie |
| `dul_welt.py` | die drei Gänge, die bewertete Regel und ihre exakten Werte |
| `dul_evaluation.py` | Kennzahlen und Verdikte aus den gespeicherten Läufen |
| `dul_daten.json`, `tools/dul_erzeugen.py` | gespeicherte Messreihen und ihr Erzeuger |
| `dul_visualization.py`, `dul_layout.py`, `dul_presets.py`, `dul_pdf_export.py` | Abbildungen, fester Kopf, Presets und Permalink, PDF |
| `dul_constants.py` | Einstellungen und Farben |
| `modul_frisch.py` | lädt Hilfsmodule nach einem Update neu |
| `tests/` | siehe Verifikation |

## Bewusst nicht umgesetzt

- Steuern mit Dueling (Lernziel mit Maximum): nicht Teil dieser Demo.
- Die übrigen Bausteine der Linie (Double DQN, priorisiertes Replay, n-Schritt-Ziele): je ein eigenes Stück.

## Literatur

Wang, Z., Schaul, T., Hessel, M., van Hasselt, H., Lanctot, M. und de Freitas, N. (2016): *Dueling Network Architectures for Deep Reinforcement
Learning.* ICML 2016, [arXiv 1511.06581](https://arxiv.org/abs/1511.06581). Der Aufbau mit den drei Gängen folgt ihrem Versuch.

## Lokal ausführen

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py --server.port 13623
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
