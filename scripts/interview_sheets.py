"""
Interview prep sheets as one printable PDF (docs/usb/interview-sheets.pdf): a contents page, "Interview basics",
then one page per type of work - what employers look for, the questions they usually ask with what a good answer
covers, what to have ready, tips for the day and questions to ask them. Content: data/interview_sheets.json.
Same look as the sector guides; every sheet fits one page (lines are cut, never the text size).

    python scripts/interview_sheets.py [--out interview-sheets.pdf]
"""
import argparse
import datetime as dt
import json
import os
import sys
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sector_guides import BODY, GREY, H1, H2, TAG, bullets, page_numbers, pages_needed  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = ParagraphStyle("q", parent=BODY, fontName="Helvetica-Bold", spaceBefore=3)
TIP = ParagraphStyle("tip", parent=BODY, leftIndent=10, textColor=HexColor("#333333"))
MARK = "Interview prep · Thanet & East Kent"


def p(t, st=BODY):
    return Paragraph(escape(t), st)


def sheet(s, cut=0):
    """cut 0 = everything; 1 = no 'questions to ask them'; 2 = 3 'have ready' items at most; 3 = 2 'on the day' tips."""
    out = [p(s["name"], H1), p(f"{MARK} · {s['for']}", TAG)]
    out += [p("What they are looking for", H2), bullets(s["looking"])]
    out.append(p("Questions you'll probably be asked", H2))
    for q, tip in s["questions"]:
        out += [p(f"“{q}”", Q), p(tip, TIP)]
    out += [p("Have ready", H2), bullets(s["ready"][:3] if cut >= 2 else s["ready"])]
    out += [p("On the day", H2), bullets(s["day"][:2] if cut >= 3 else s["day"])]
    if cut < 1:
        out += [p("Questions you could ask them", H2), bullets(s["ask"])]
    return out


def basics(b):
    out = [p(b["name"], H1), p(MARK, TAG), p(b["intro"])]
    for title, items in b["sections"]:
        out += [p(title, H2), bullets(items)]
    return out


def fitted(make, *a):
    for cut in range(4):
        f = make(*a, cut) if make is sheet else make(*a)
        if pages_needed(f) == 1 or make is not sheet:
            return f, cut
    return make(*a, 3), 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "usb", "interview-sheets.pdf"))
    a = ap.parse_args()
    data = json.load(open(os.path.join(ROOT, "data", "interview_sheets.json"), encoding="utf-8"))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)

    def footer(c, d):
        c.saveState()
        c.setFont("Helvetica", 8)
        c.setFillColor(GREY)
        c.drawString(18 * mm, 10 * mm, "Interview prep sheets · Thanet & East Kent")
        c.drawRightString(192 * mm, 10 * mm, f"Page {d.page}")
        c.restoreState()

    def build(nums):
        doc = SimpleDocTemplate(a.out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=18 * mm,
                                title="Interview prep sheets", author="East Kent Jobs")
        names = [data["basics"]["name"]] + [s["name"] for s in data["sectors"]]
        story = [p("Interview prep sheets", H1),
                 p(f"{len(data['sectors'])} types of work, one sheet each · {dt.date.today().strftime('%B %Y')}", TAG),
                 p("Start with Interview basics, then the sheet for the job you are going for. Each sheet has the questions "
                   "employers usually ask and what a good answer covers. Ask a member of staff if you would like to practise."),
                 Spacer(1, 6 * mm)]
        t = Table([[p(n), p(str(nums.get(n, "")))] for n in names], colWidths=[140 * mm, 20 * mm], hAlign="LEFT")
        t.setStyle(TableStyle([("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("LINEBELOW", (0, 0), (-1, -1), 0.3, HexColor("#dddddd")),
                               ("ALIGN", (1, 0), (1, -1), "RIGHT")]))
        story.append(t)
        f = basics(data["basics"])
        if not nums and pages_needed(f) > 1:
            print("  Interview basics runs over one page")
        story += [PageBreak()] + f
        for s in data["sectors"]:
            f, cut = fitted(sheet, s)
            if cut and not nums:
                print(f"  {s['name']}: shortened to fit one page (level {cut})")
            story += [PageBreak()] + f
        doc.build(story, onFirstPage=footer, onLaterPages=footer)

    build({})
    nums = {}
    from pypdf import PdfReader
    for i, pg in enumerate(PdfReader(a.out).pages, 1):     # where each sheet starts (its title is the first line)
        lines = [l.strip() for l in pg.extract_text().split("\n") if l.strip()]
        if i > 1 and any(MARK in l for l in lines[:6]):
            for l in lines[:6]:
                if MARK not in l and not l.startswith("Page ") and "Interview prep sheets" not in l:
                    nums.setdefault(l, i)
                    break
    build(nums)
    print(f"{len(data['sectors'])} interview sheets + basics -> {a.out}")


if __name__ == "__main__":
    main()
