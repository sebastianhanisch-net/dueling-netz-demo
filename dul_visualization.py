"""Plotly-Figuren. Alle Achsen sind fest (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import math

import plotly.graph_objects as go

import dul_constants as C
import dul_welt as W


def _fest(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def build_gaenge() -> go.Figure:
    """Die drei Gänge von oben: Start unten links, zwei Belohnungen am rechten Ende."""
    w = W.gaenge(5)
    fig = go.Figure()
    for s, (x, y) in enumerate(w.felder):
        farbe = C.FARBE_START if s == w.start else C.FARBE_GROSS if w.ziele.get(s) == 1.0 else C.FARBE_KLEIN if s in w.ziele else C.FARBE_FELD
        fig.add_shape(type="rect", x0=x - 0.45, x1=x + 0.45, y0=y - 0.45, y1=y + 0.45, line_width=0, fillcolor=farbe, layer="below")
    fig.add_annotation(x=0, y=0, text="Start", showarrow=False, xshift=30, font=dict(size=12))
    fig.add_annotation(x=C.FUENFZIG, y=C.ZEHN - 1 + C.FUENF, text="Belohnung 1", showarrow=False, xshift=-55, font=dict(size=12))
    fig.add_annotation(x=C.FUENFZIG, y=C.ZEHN - 1 - C.FUENF, text="Belohnung 0,5", showarrow=False, xshift=-60, font=dict(size=12))
    fig.add_trace(go.Scatter(x=[x for x, _ in w.felder], y=[y for _, y in w.felder], mode="markers", marker=dict(opacity=0), hoverinfo="skip"))
    fig.update_xaxes(range=[-1, C.FUENFZIG + 1], visible=False)
    fig.update_yaxes(range=[-1, C.ZEHN + C.FUENF + 0.5], visible=False)
    fig.update_layout(height=190, margin=dict(l=0, r=0, t=0, b=0), showlegend=False, plot_bgcolor="rgba(0,0,0,0)")
    return _fest(fig)


def build_fehler(schritt: list, dqn: list, duell: list, mitte: tuple, konstant: float) -> go.Figure:
    """Fehler über die Schritte: die Kurven eines Laufs (kräftig), die Mediane über alle Läufe (dünn gestrichelt) und die konstante Schätzung."""
    fig = go.Figure()
    for kurve, median_, farbe, name in ((dqn, mitte[0], C.FARBE_DQN, "DQN"), (duell, mitte[1], C.FARBE_DUELL, "Dueling")):
        fig.add_trace(go.Scatter(x=schritt, y=kurve, mode="lines", name=name + ", dieser Lauf", line=dict(color=farbe, width=3),
                                 hovertemplate="%{x} Schritte: %{y:.4f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=schritt, y=median_, mode="lines", name=name + ", Median", line=dict(color=farbe, width=1.5, dash="dot"),
                                 hovertemplate="%{x} Schritte: %{y:.4f}<extra></extra>"))
    fig.add_hline(y=konstant, line=dict(color=C.FARBE_KONSTANT, dash="dash"))
    # Legendeneintrag für die Linie: eine Beschriftung an der Linie landet bei logarithmischer Achse außerhalb des Bildes.
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", name="konstante Schätzung", line=dict(color=C.FARBE_KONSTANT, dash="dash")))
    werte = [v for k in (dqn, duell, mitte[0], mitte[1]) for v in k] + [konstant]
    fig.update_xaxes(title_text="Schritte im Training", range=[0, schritt[-1]])
    fig.update_yaxes(title_text="Fehler (logarithmisch)", type="log",
                     range=[math.log10(min(werte)) - 0.1, math.log10(max(werte)) + 0.1])
    fig.update_layout(height=400, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.22), separators=",.",
                      plot_bgcolor="rgba(0,0,0,0)")
    return _fest(fig)


def build_aktionen(A: int, dqn: list, duell: list, wahr: list) -> go.Figure:
    """Alle Aktionen eines Feldes: geschätzte Werte beider Netze neben den wahren."""
    namen = W.aktionsnamen(A)
    fig = go.Figure()
    for werte, farbe, name in ((wahr, C.FARBE_WAHR, "wahrer Wert"), (dqn, C.FARBE_DQN, "DQN"), (duell, C.FARBE_DUELL, "Dueling")):
        fig.add_trace(go.Scatter(x=namen, y=[float(v) for v in werte], mode="markers", name=name,
                                 marker=dict(color=farbe, size=11, symbol="line-ew-open" if name == "wahrer Wert" else "circle",
                                             line=dict(width=3, color=farbe)),
                                 hovertemplate="%{x}: %{y:.3f}<extra></extra>"))
    alle = [float(v) for v in list(wahr) + list(dqn) + list(duell)]
    rand = 0.1 * (max(alle) - min(alle)) + 0.01
    fig.update_yaxes(title_text="Wert der Aktion", range=[min(alle) - rand, max(alle) + rand])
    fig.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.3), separators=",.",
                      plot_bgcolor="rgba(0,0,0,0)")
    return _fest(fig)
