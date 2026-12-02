"""Reproduce the two example figures with exact dyadic rounding (ReportLab)."""
from fractions import Fraction
from pathlib import Path
import os
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
INK, MUTED, GRID, BLUE = [HexColor(s) for s in ("#20272d", "#474e53", "#d9dfe1", "#195b77")]


def register_font():
    candidates = [
        os.environ.get("FIGURE_FONT"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if path and Path(path).is_file():
            pdfmetrics.registerFont(TTFont("figure", path))
            return
    raise SystemExit("Set FIGURE_FONT to a TrueType font with Latin and Cyrillic glyphs.")


def nearest(z, p):
    z = Fraction(z)
    if not z:
        return z, False
    a = abs(z)
    exponent = a.numerator.bit_length() - a.denominator.bit_length()
    if a < Fraction(2)**exponent:
        exponent -= 1
    quantum = Fraction(2)**(exponent - p + 1)
    units = z / quantum
    return round(units) * quantum, units.denominator == 2


def traces(inputs, word, p, strict=False, corridor=None):
    rows = [list(map(Fraction, inputs))]
    for addend in word:
        assert nearest(addend, p)[0] == addend
        exact = [x + addend for x in rows[-1]]
        pairs = [nearest(x, p) for x in exact]
        assert not strict or all(not tie for _, tie in pairs)
        states = [value for value, _ in pairs]
        if corridor:
            low, high = corridor
            assert all(low <= y < high for y in exact + states)
        rows.append(states)
    return rows


def text(c, x, y, value, size=9, align="center", color=INK):
    c.setFillColor(color)
    c.setFont("figure", size)
    {"left": c.drawString, "center": c.drawCentredString,
     "right": c.drawRightString}[align](x, y, str(value))


def line(c, x, y, u, v, color=GRID, width=.6):
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(x, y, u, v)


def dot(c, x, y, radius=2, fill=BLUE, stroke=BLUE):
    c.setStrokeColor(stroke)
    c.setFillColor(fill)
    c.setLineWidth(.9)
    c.circle(x, y, radius, stroke=1, fill=1)


def new_canvas(lang, stem, height):
    return Canvas(str(ROOT/lang/"figures"/(stem+".pdf")), pagesize=(370,height), invariant=1)


def threshold(lang):
    c = new_canvas(lang, "threshold", 105)
    marks = list(range(8, 64, 4))
    for letter, cuts, y in (("S", (16,28,44), 68), ("T", (16,32,44), 45)):
        word = []
        for i, t in enumerate(cuts):
            radius = 64 + (1 if i % 2 == 0 else 4) - t
            word.extend((radius, -radius))
        outputs = traces(marks, word, 6)[-1]
        bits = [x - value for x, value in zip(marks, outputs)]
        assert bits == [sum(t <= x for t in cuts) % 2 for x in marks]
        assert traces([0], word, 6)[-1] == [0]
        text(c, 14, y-3, letter, 10)
        for i, (x, bit) in enumerate(zip(marks, bits)):
            px = 37 + i*24.4
            if x == 28 and letter == "S":
                c.setFillColor(HexColor("#eaf0f2"))
                c.roundRect(px-9, 33, 18, 46, 3, stroke=0, fill=1)
            dot(c, px, y, 3.2, BLUE if bit else white)
            if letter == "T":
                text(c, px, 21, x, 8)
    text(c, 14, 21, "x", 9)
    dot(c, 139, 94, 3.2, white)
    text(c, 146, 91, "0", 9, "left")
    dot(c, 189, 94, 3.2)
    text(c, 196, 91, "1", 9, "left")
    text(c, 121, 91, "x − F(x)", 9, "right")
    c.showPage()
    c.save()


def trajectory(lang):
    c = new_canvas(lang, "six-trajectories", 154)
    inputs = list(range(72, 93, 4))
    failed = [Fraction(-27,8), 960, Fraction(-95,4), -856]
    exact = [420] + [4 + Fraction(1,16)]*5 + [-368]
    rows = [traces(inputs, failed, 7, True, (64,2048)),
            traces(inputs, exact, 7, True, (64,1024))]
    assert rows[0][-1] == [144,160,160,160,160,184]
    assert rows[1][-1] == [2*x for x in inputs]
    titles = (("Four additions", "Seven additions") if lang == "en"
              else ("Четыре сложения", "Семь сложений"))
    ylabel = ("Gap from the smallest state" if lang == "en"
              else "Разность с наименьшим значением")
    text(c, 6, 144, ylabel, 9, "left")
    for col, sequence in enumerate(rows):
        x0, x1 = 26+187*col, 168+187*col
        px = lambda t: x0 + (x1-x0)*t/(len(sequence)-1)
        py = lambda g: 25 + float(g)*2.12
        text(c, (x0+x1)/2, 122, titles[col], 9.5)
        for v in range(0,41,8):
            line(c, x0, py(v), x1, py(v))
            text(c, x0-5, py(v)-2.5, v, 7, "right", MUTED)
        for t in range(len(sequence)):
            text(c, px(t), 13, t, 7)
        text(c, (x0+x1)/2, 2, "Addition step" if lang == "en" else "Номер сложения", 8)
        gaps = [[v-ys[0] for v in ys] for ys in sequence]
        for t, (a, b) in enumerate(zip(gaps, gaps[1:])):
            for u, v in set(zip(a,b)):
                line(c, px(t), py(u), px(t+1), py(v), MUTED, .85)
        for t, values in enumerate(gaps):
            for v in set(values):
                mult = values.count(v)
                dot(c, px(t), py(v), 3.1 if mult>1 else 1.6,
                    white if mult>1 else BLUE)
                if mult>1:
                    dot(c, px(t), py(v), 1.05)
    c.showPage()
    c.save()


if __name__ == "__main__":
    register_font()
    for language in ("en", "ru"):
        threshold(language)
        trajectory(language)
