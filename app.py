"""Was ist ein Feld wert? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)

import streamlit as st

import dul_constants as C
import dul_evaluation as E
import dul_welt as W
from dul_layout import dunkles_design, kopf_css
from dul_pdf_export import build_pdf
from dul_presets import (
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from dul_visualization import build_aktionen, build_fehler, build_gaenge

modul_frisch.aktualisieren(__file__)

st.set_page_config(page_title="Was ist ein Feld wert? – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _daten():
    return E.lade_daten()


@st.cache_data(show_spinner=False)
def _wahr(A: int, eps: float) -> tuple:
    """Konstante Schätzung und die wahren Werte in den drei wählbaren Feldern."""
    w = W.gaenge(A)
    Q = w.regel(eps)[1]
    return W.konstante_schaetzung(A, eps), [Q[s].tolist() for s in (w.start, w.mitte, w.gabel)]


daten = _daten()

st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧭 Was ist ein Feld wert?")
st.markdown(
    """
Ein Roboter fährt durch drei Gänge und folgt dabei einer festen Regel: meist die beste Richtung. Ein kleines neuronales Netz soll für jedes
Feld und jede Aktion schätzen, wie viel unter dieser Regel noch zu holen ist. Die zusätzlichen Aktionen („warten“) bringen nichts, und bei
kleinem ε probiert die Regel außer der besten Aktion kaum etwas. **Dueling** teilt das Netz in zwei Ströme: **eine Zahl je Feld** (den Mittelwert über alle Aktionen) und **einen Vorteil je Aktion**. Weiter unten: die **Kernfrage**,
**Ein Feld, alle Aktionen** und der Expander **📐 Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert die Zerlegung", expanded=True):
    st.markdown(
        """
1. Gewöhnlich hat das Netz je Aktion einen eigenen Ausgang. Eine Erfahrung verbessert vor allem die Aktion, die darin vorkam.
2. Beim **Dueling** rechnet ein Strom eine Zahl für das Feld, **V**, und ein zweiter je Aktion einen Vorteil **A**. Der Wert ist
   **Q = V + A − Mittel(A)**.
3. Jede Erfahrung verändert auch V und damit die Werte **aller** Aktionen dieses Felds.

**Ein Beispiel:** V = 2 und Vorteile (1; 0; −1; 0) mit Mittel 0 ergeben Q = (3; 2; 1; 2). Ändert eine Erfahrung nur V um 0,5, steigen alle vier
Werte um 0,5.
"""
    )

st.caption("🔗 Die Adresszeile spiegelt die Einstellungen wider: kopieren, um einen Fall zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()
    st.header("⚙️ Einstellungen")
    A = st.radio("Zahl der Aktionen", C.AKTIONSZAHLEN, horizontal=True, key="aktionen_wahl",
                 help="Vier Richtungen, dazu 1, 6 oder 16 Aktionen „warten“.")
    eps = st.radio("Zufallsanteil ε der Regel", C.ZUFALL, horizontal=True, key="eps_wahl", format_func=E.eps_text,
                   help="So oft wählt die bewertete Regel irgendeine Aktion statt der besten.")
    seed = st.number_input("Zufalls-Seed", C.SEED_MIN, C.SEED_MAX, key="seed_input", step=1,
                           help="Nummer des Laufs. Gespeichert sind die Läufe 50 bis 99; der voreingestellte liegt in der Voreinstellung nahe den Medianen.")
    st.button("🎲 Neuer Zufalls-Seed", width="stretch", on_click=randomize_seed)

sync_query_params({"aktionen_wahl": A, "eps_wahl": eps, "seed_input": int(seed)})
seed = int(seed)
i = E.lauf_index(seed)
konstant, wahr = _wahr(A, eps)
dqn, duell = daten["lauf"][E.schluessel(A, eps, False)], daten["lauf"][E.schluessel(A, eps, True)]

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
st.plotly_chart(build_gaenge(), width="stretch", key="gaenge", config={"displayModeBar": False})
st.caption(f"{W.gaenge(A).n} Felder, {A} Aktionen. Die Läufe sind vorab gerechnet ({E.tausender(C.TRAINING['schritte'])} Schritte je Lauf).")
m1, m2, m3 = st.columns(3)
hilfe = "Mittlere quadratische Abweichung von den wahren Werten, Mittel der letzten 10 % der Kontrollpunkte."
m1.metric("Fehler am Ende: DQN", E.komma(dqn["ende"][i], 4), help=hilfe)
m2.metric("Fehler am Ende: Dueling", E.komma(duell["ende"][i], 4), delta=E.komma(duell["ende"][i] - dqn["ende"][i], 4), delta_color="inverse",
          help=hilfe)
m3.metric("Konstante Schätzung", E.komma(konstant, 4),
          help="Der kleinste Fehler, den eine einzige Zahl für alle Felder und Aktionen erreicht. Wer darüber liegt, ist im Fehler nicht besser als eine einzige Zahl für alle Felder und Aktionen.")
st.plotly_chart(build_fehler(daten["schritt"], dqn["kurve"][i], duell["kurve"][i],
                             (E.median_kurve(dqn["kurve"]), E.median_kurve(duell["kurve"])), konstant),
                width="stretch", key=f"fehler_{A}_{eps}_{seed}", config={"displayModeBar": False})
st.caption(f"Kräftig: der Lauf mit Zufalls-Seed {seed}. Gepunktet: Median über 50 Läufe.")

st.download_button("📄 Ergebnis als PDF", data=build_pdf(daten, A, eps), file_name="dueling.pdf", mime="application/pdf")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Hilft die Zerlegung beim Bewerten?")
art, text = E.verdikt(daten, A, eps, konstant)
getattr(st, art)(text)

zeilen = ["| Aktionen | ε | DQN | Dueling | konstante Schätzung |", "|---|---|---|---|---|"]
for a_ in C.AKTIONSZAHLEN:
    for e_ in C.ZUFALL:
        v = E.vergleich(daten, a_, e_, W.konstante_schaetzung(a_, e_))
        zeilen.append(f"| {a_} | {E.eps_text(e_)} | {E.komma(v['dqn'], 4)} | {E.komma(v['duell'], 4)} | {E.komma(v['konstant'], 4)} |")
st.markdown("**Fehler am Ende, Median über 50 Läufe** (kleiner ist besser).\n\n" + "\n".join(zeilen))
andere = []
for lr in C.LERNRATEN_GEGENPROBE:
    v = E.vergleich(daten, C.DEFAULT_A, C.DEFAULT_EPS, W.konstante_schaetzung(C.DEFAULT_A, C.DEFAULT_EPS), lr)
    andere.append(f"Lernrate {E.eps_text(lr)}: DQN {E.komma(v['dqn'], 4)}, Dueling {E.komma(v['duell'], 4)}")
st.caption(f"Gegenprobe mit anderen Lernraten bei {C.DEFAULT_A} Aktionen und ε = {E.eps_text(C.DEFAULT_EPS)} (gleiche Lernrate für beide): "
           + "; ".join(andere) + ".")

st.markdown("---")

# --- Ein Feld ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🔍 Ein Feld, alle Aktionen")
namen = ("Start", "Mitte des langen Gangs", "Gabelung")
feld = st.selectbox("Feld", namen, index=1, key="feld")
k = namen.index(feld)
st.plotly_chart(build_aktionen(A, dqn["Q"][i][k], duell["Q"][i][k], wahr[k]), width="stretch", key=f"aktionen_{A}_{eps}_{seed}_{k}",
                config={"displayModeBar": False})
st.caption("Schätzungen am Ende des Laufs. Die wahren Werte sind die Werte unter der bewerteten Regel.")

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was das heißt |
|---|---|
| **Nur Bewerten** | Die Regel steht fest. Ob Dueling beim Steuern hilft, zeigt diese Demo nicht. |
| **Aktionen ohne Wirkung** | „Warten“ ändert nichts am Feld, und alle Warte-Aktionen sind gleich: ein für Dueling günstiger Fall. |
| **Trainingslänge** | Bei 5 Aktionen und ε = 0,001 lag an den gespeicherten Kontrollpunkten (alle 2.500 Schritte) im Median von 10.500 bis 25.500 Schritten das DQN vorn, davor und danach Dueling. |
| **Ohne die Atari-Zusätze der Originalarbeit** | Keine Gradientenkappung, kein Faktor 1/√2; für den Korridorversuch nennen Wang u. a. sie nicht. |
| **Eine Welt** | Alle Aussagen gelten für diese Gänge, 100.000 Schritte und diese Einstellungen. |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Gegeben** ist eine feste Regel $\pi$ und die damit erlebten Übergänge. **Gesucht** ist eine Schätzung ihrer Werte $Q^\pi(s,a)$: die erwartete
abgezinste Belohnung, wenn man in Feld $s$ die Aktion $a$ wählt und danach $\pi$ folgt.

| Symbol | Bedeutung |
|---|---|
| $s, a, r, s'$ | Feld, Aktion, Belohnung, nächstes Feld |
| $\gamma = 0{,}99$ | Abzinsung |
| $\pi(a \mid s)$ | Wahrscheinlichkeit der Aktion unter der Regel |
| $\varepsilon$ | Anteil zufälliger Aktionen der Regel |
| $V(s)$, $A(s,a)$ | die zwei Ströme des Dueling-Netzes |

$$y = r + \gamma \sum_{a'} \pi(a' \mid s')\, Q^-(s',a') \qquad Q(s,a) = V(s) + A(s,a) - \frac{1}{|\mathcal A|} \sum_{a'} A(s,a')$$
$Q^-$ ist das Zielnetz; endet der Versuch, ist $y = r$. Verlust: $(Q(s,a) - y)^2$, Optimierer Adam. Die Regel wählt mit Wahrscheinlichkeit
$1-\varepsilon$ eine beste Aktion und sonst irgendeine.

**Regeln zum Nachbauen.** Eingabe: das Feld (eins aus allen). DQN: eine gemeinsame Schicht mit 50 Einheiten und ein Kopf mit 50 Einheiten.
Dueling: dieselbe gemeinsame Schicht und zwei Ströme mit je 25 Einheiten. Lernrate 0,003, Zielnetz alle 10 Schritte, Stapel 32, ein Lernschritt
je zwei Schritte, Versuch höchstens 500 Schritte, 100.000 Schritte, Fehler alle 500 Schritte. Zufall: SplitMix64.

**Literatur.** Wang, Z., Schaul, T., Hessel, M., van Hasselt, H., Lanctot, M. und de Freitas, N. (2016): *Dueling Network Architectures for Deep
Reinforcement Learning.* ICML 2016, arXiv 1511.06581. Der Aufbau mit den drei Gängen folgt ihrem Versuch; Lage und Höhe der Belohnungen sind
hier eigene Festlegungen.
"""
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
