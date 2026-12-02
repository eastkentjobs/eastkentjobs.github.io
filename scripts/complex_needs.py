"""
Complex Needs Index as one printable PDF (docs/usb/complex-needs-index.pdf): a contents page, then ONE page per complex
need - who it is for, any emergency line, the organisations that can help listed from the office and Thanet (top) to
Kent and national (bottom) with what each does and how to contact them, a "good to know" tip, and an "office leads"
box to fill in by hand. Content: data/complex_needs.json (checked by hand - see "checked" in the file).

Every page fits one sheet of A4: if a need runs over, the least useful lines are cut (never the text size).

    python scripts/complex_needs.py [--out complex-needs-index.pdf]
"""
import argparse
import io
import json
import os
from xml.sax.saxutils import escape

from reportlab.lib.colors import Color, HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK, GREY, LINE = HexColor("#1a1a1a"), HexColor("#5a5a5a"), HexColor("#d9d9d9")
RED, RED_BG = HexColor("#b71c1c"), HexColor("#fdecea")
W = A4[0] - 32 * mm                      # text width (16 mm margins)
MARGINS = dict(leftMargin=16 * mm, rightMargin=16 * mm, topMargin=12 * mm, bottomMargin=16 * mm)
TIER_ORDER = ["O", "L", "K", "N"]

BODY = ParagraphStyle("b", fontName="Helvetica", fontSize=10, leading=12.6, textColor=INK)
NAME = ParagraphStyle("n", parent=BODY, fontName="Helvetica-Bold", fontSize=10.5, leading=13)
WHAT = ParagraphStyle("w", parent=BODY, textColor=HexColor("#333333"))
CONTACT = ParagraphStyle("c", parent=BODY, fontSize=10, leading=12.6)
WHO = ParagraphStyle("who", parent=BODY, fontSize=10.5, leading=13.5, textColor=HexColor("#333333"), fontName="Helvetica-Oblique")
TITLE = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=20, leading=23, textColor=white)
THEME = ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=8.5, leading=10, textColor=white)
NUM = ParagraphStyle("num", fontName="Helvetica-Bold", fontSize=26, leading=28, textColor=white, alignment=1)
TIER = ParagraphStyle("tier", fontName="Helvetica-Bold", fontSize=8.5, leading=10, textColor=white)
SMALL = ParagraphStyle("s", parent=BODY, fontSize=9, leading=11.5, textColor=GREY)


def tint(c, k):
    """A lighter version of colour c (k = 0 white .. 1 c)."""
    return Color(1 - (1 - c.red) * k, 1 - (1 - c.green) * k, 1 - (1 - c.blue) * k)


def p(t, st=BODY):
    return Paragraph(escape(t), st)


def contact_line(c):
    """Phone numbers in bold so they stand out; everything else plain."""
    import re
    s = escape(c)
    return re.sub(r"((?:\+44 ?)?\b0\d[\d ]{7,13}\d\b|\b1\d{2} ?\d{3}\b|\b999\b|\b101\b|\b111\b|\b85258\b|\b81212\b|\b88247\b)", r"<b>\1</b>", s)


def header(i, need, colour, theme_label):
    t = Table([[p(f"{i:02d}", NUM), [p(theme_label.upper(), THEME), Spacer(1, 1.5 * mm), p(need["name"], TITLE)]]],
              colWidths=[22 * mm, W - 22 * mm], rowHeights=[24 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), tint(colour, 1)), ("BACKGROUND", (1, 0), (1, 0), tint(colour, 0.82)),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (1, 0), (1, 0), 5 * mm)]))
    return t


def strip(text, fg, bg, bold=True):
    st = ParagraphStyle("strip", parent=BODY, textColor=fg, fontName="Helvetica-Bold" if bold else "Helvetica")
    t = Table([[Paragraph(contact_line(text), st)]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LEFTPADDING", (0, 0), (-1, -1), 4 * mm),
                           ("TOPPADDING", (0, 0), (-1, -1), 2.2 * mm), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2 * mm),
                           ("LINEBEFORE", (0, 0), (0, -1), 2.2, fg)]))
    return t


def tier_block(tier_label, orgs, colour):
    rows = [[p(tier_label.upper(), TIER), ""]]
    for _, name, what, contacts in orgs:
        rows.append([[p(name, NAME), p(what, WHAT)], [Paragraph(contact_line(c), CONTACT) for c in contacts]])
    t = Table(rows, colWidths=[W * 0.56, W * 0.44])
    st = [("SPAN", (0, 0), (-1, 0)), ("BACKGROUND", (0, 0), (-1, 0), colour),
          ("TOPPADDING", (0, 0), (-1, 0), 1.2 * mm), ("BOTTOMPADDING", (0, 0), (-1, 0), 1.2 * mm),
          ("VALIGN", (0, 1), (-1, -1), "TOP"), ("TOPPADDING", (0, 1), (-1, -1), 1.8 * mm), ("BOTTOMPADDING", (0, 1), (-1, -1), 1.8 * mm),
          ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm)]
    for r in range(1, len(rows)):
        st.append(("LINEBELOW", (0, r), (-1, r), 0.4, LINE))
        if r % 2 == 0:
            st.append(("BACKGROUND", (0, r), (-1, r), HexColor("#f7f7f7")))
    t.setStyle(TableStyle(st))
    return KeepTogether([t, Spacer(1, 2.5 * mm)])


def leads_box(colour, rows):
    head = ParagraphStyle("lh", parent=NAME, textColor=colour)
    data = [[p("Office lead(s) for this need", head), "", ""], [p("Name", SMALL), p("Role / team", SMALL), p("Ext. / Teams", SMALL)]]
    data += [["", "", ""] for _ in range(rows)]
    t = Table(data, colWidths=[W * 0.4, W * 0.35, W * 0.25], rowHeights=[7 * mm, 5 * mm] + [8 * mm] * rows)
    st = [("SPAN", (0, 0), (-1, 0)), ("BOX", (0, 0), (-1, -1), 1, colour), ("BACKGROUND", (0, 0), (-1, 1), tint(colour, 0.08)),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm)]
    for r in range(2, 2 + rows):
        st.append(("LINEBELOW", (0, r), (-1, r), 0.5, LINE))
    t.setStyle(TableStyle(st))
    return t


def need_page(i, need, data, cut=0):
    """cut 0 = everything; 1 = 2 lead rows not 3; 2 = no tip; 3+ = drop national organisations from the end."""
    th = data["themes"][need["theme"]]
    colour = HexColor(th["colour"])
    out = [header(i, need, colour, th["label"]), Spacer(1, 3 * mm), p(need["who"], WHO), Spacer(1, 3 * mm)]
    if need.get("emergency"):
        out += [strip(need["emergency"], RED, RED_BG), Spacer(1, 3 * mm)]
    orgs = list(need["orgs"])
    for _ in range(max(0, cut - 2)):
        if sum(o[0] == "N" for o in orgs) > 1:
            last = max(j for j, o in enumerate(orgs) if o[0] == "N")
            orgs.pop(last)
    for t in TIER_ORDER:
        group = [o for o in orgs if o[0] == t]
        if group:
            out.append(tier_block(data["tiers"][t], group, colour))
    if need.get("tip") and cut < 2:
        out += [strip("Good to know: " + need["tip"], tint(colour, 1), tint(colour, 0.08), bold=False), Spacer(1, 3 * mm)]
    out.append(leads_box(colour, 2 if cut >= 1 else 3))
    return out


def pages_needed(flows):
    n = [0]
    doc = SimpleDocTemplate(io.BytesIO(), pagesize=A4, **MARGINS)
    count = lambda c, d: n.__setitem__(0, n[0] + 1)  # noqa: E731
    doc.build(list(flows), onFirstPage=count, onLaterPages=count)
    return n[0]


def fitted(i, need, data):
    for cut in range(7):
        f = need_page(i, need, data, cut)
        if pages_needed(f) == 1:
            return f, cut
    return f, cut


def contents(data):
    needs = data["needs"]
    out = [Spacer(1, 4 * mm), p("Complex Needs Index", ParagraphStyle("ct", parent=TITLE, textColor=HexColor("#0b2a4a"), fontSize=28, leading=32, spaceAfter=3 * mm)),
           p(f"Thanet & East Kent · {len(needs)} needs, one page each · checked {data['checked']}", SMALL), Spacer(1, 4 * mm),
           p("Each page lists who can help with that need: first anything in the office, then Thanet services, then Kent-wide "
             "services, then national helplines. Contact details were checked when this index was made, but numbers and "
             "opening times can change, so check before you refer. Fill in the office lead(s) box on each page by hand."),
           Spacer(1, 4 * mm)]
    key = [[p(th["label"], ParagraphStyle("k", parent=SMALL, textColor=white, fontName="Helvetica-Bold")) for th in data["themes"].values()]]
    kt = Table(key, colWidths=[W / len(data["themes"])] * len(data["themes"]))
    kt.setStyle(TableStyle([("BACKGROUND", (j, 0), (j, 0), HexColor(th["colour"])) for j, th in enumerate(data["themes"].values())] +
                           [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 2 * mm)]))
    out += [kt, Spacer(1, 5 * mm)]
    half = (len(needs) + 1) // 2
    rows = []
    cell = lambda j: [p(f"{j + 1:02d}", ParagraphStyle("cn", parent=NAME, textColor=white, alignment=1)), p(needs[j]["name"], BODY),  # noqa: E731
                      p(str(j + 2), ParagraphStyle("pg", parent=BODY, alignment=2, textColor=GREY))]
    for r in range(half):
        rows.append(cell(r) + [""] + (cell(r + half) if r + half < len(needs) else ["", "", ""]))
    cw = [9 * mm, W / 2 - 25 * mm, 10 * mm]
    t = Table(rows, colWidths=cw + [6 * mm] + cw)
    st = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1.6 * mm), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6 * mm)]
    for r in range(half):
        for col, j in ((0, r), (4, r + half)):
            if j < len(needs):
                st += [("BACKGROUND", (col, r), (col, r), HexColor(data["themes"][needs[j]["theme"]]["colour"])),
                       ("LINEBELOW", (col + 1, r), (col + 2, r), 0.4, LINE)]
    t.setStyle(TableStyle(st))
    return out + [t]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "usb", "complex-needs-index.pdf"))
    a = ap.parse_args()
    data = json.load(open(os.path.join(ROOT, "data", "complex_needs.json"), encoding="utf-8"))
    data["needs"].sort(key=lambda n: (not n["name"][0].isdigit(), n["name"].lower()))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)

    def footer(c, d):
        c.saveState()
        c.setFont("Helvetica", 8)
        c.setFillColor(GREY)
        c.drawString(16 * mm, 9 * mm, f"Complex Needs Index · Thanet & East Kent · checked {data['checked']} · check numbers before referring")
        c.drawRightString(A4[0] - 16 * mm, 9 * mm, f"Page {d.page}")
        c.restoreState()

    first = contents(data)
    if pages_needed(first) != 1:
        raise SystemExit("contents page runs over one page")
    story = first
    for i, need in enumerate(data["needs"], 1):
        f, cut = fitted(i, need, data)
        if cut:
            print(f"  {need['name']}: shortened to fit one page (level {cut})")
        story += [PageBreak()] + f
    doc = SimpleDocTemplate(a.out, pagesize=A4, title="Complex Needs Index", author="East Kent Jobs", **MARGINS)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"{len(data['needs'])} complex needs -> {a.out}")


if __name__ == "__main__":
    main()
