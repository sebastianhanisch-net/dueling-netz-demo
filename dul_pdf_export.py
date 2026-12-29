"""PDF mit der gewählten Einstellung und der Tabelle über alle Einstellungen (fpdf2, Kernschrift: nur Latin-1-Zeichen)."""

from fpdf import FPDF

import dul_constants as C
import dul_evaluation as E
import dul_welt as W


def _latin(text: str) -> str:
    return text.replace("**", "").replace("ε", "eps").replace("−", "-")


def _text(pdf, inhalt):
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 6, _latin(inhalt), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)


def build_pdf(daten: dict, A: int, eps: float) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Was ist ein Feld wert?", new_x="LMARGIN", new_y="NEXT")
    _text(pdf, f"Drei Gänge, eine feste Regel wird bewertet, {E.tausender(C.TRAINING['schritte'])} Schritte, Lernrate 0,003. Gewählt: "
               f"{A} Aktionen, ε = {E.eps_text(eps)}.")
    _text(pdf, E.verdikt(daten, A, eps, W.konstante_schaetzung(A, eps))[1])
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "Fehler am Ende, Median (50 Läufe)", new_x="LMARGIN", new_y="NEXT")
    zeilen = [("Aktionen", "eps", "DQN", "Dueling", "konstant")]
    for a in C.AKTIONSZAHLEN:
        for e in C.ZUFALL:
            v = E.vergleich(daten, a, e, W.konstante_schaetzung(a, e))
            zeilen.append((str(a), E.eps_text(e), E.komma(v["dqn"], 4), E.komma(v["duell"], 4), E.komma(v["konstant"], 4)))
    for i, zeile in enumerate(zeilen):
        pdf.set_font("Helvetica", "B" if i == 0 else "", 10)
        for wert in zeile:
            pdf.cell(32, 7, wert, border=1)
        pdf.ln()
    return bytes(pdf.output())
