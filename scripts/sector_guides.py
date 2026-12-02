"""
The sector guides as one printable PDF (no mention of the Pathway app on it) (docs/usb/sector-guides.pdf): a contents page, then one guide
per sector - what the work is, what to expect, typical roles, what you need, steps to get in, where to look
locally and useful links. Content comes straight from docs/pathway/data.js, so it always matches Pathway.

    python scripts/sector_guides.py [--out sector-guides.pdf]
"""
import argparse
import datetime as dt
import json
import os
import subprocess

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (KeepTogether, ListFlowable, ListItem, PageBreak, Paragraph, SimpleDocTemplate, Spacer,
                                Table, TableStyle)
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAVY, GREEN, GREY = HexColor("#0b2a4a"), HexColor("#2e7d32"), HexColor("#555555")

H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=24, leading=28, textColor=NAVY, spaceAfter=4)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=12.5, leading=15, textColor=NAVY, spaceBefore=7, spaceAfter=2)
BODY = ParagraphStyle("b", fontName="Helvetica", fontSize=10.5, leading=13.6, alignment=TA_LEFT)
SMALL = ParagraphStyle("s", parent=BODY, fontSize=8.8, leading=11, textColor=GREY)
TAG = ParagraphStyle("t", parent=BODY, fontSize=9.5, textColor=GREY, spaceAfter=6)


def load_pathway():
    """Run data.js in node and get window.PATHWAY as JSON (no copy of the data to keep in step)."""
    js = ("const vm=require('vm');const c={};c.window=c;vm.createContext(c);"
          f"vm.runInContext(require('fs').readFileSync({json.dumps(os.path.join(ROOT, 'docs', 'pathway', 'data.js'))},'utf8'),c);"
          "process.stdout.write(JSON.stringify(c.PATHWAY))")
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


def short(u):
    """A web address as a person would type it: no https://, no www., no search string."""
    import re
    u = re.sub(r"^https?://(www\.)?", "", u).split("?")[0].split("#")[0].rstrip("/")
    return u if len(u) <= 70 else u.split("/")[0]


def paper(text):
    """Wording for print: no references to our website or app."""
    import re
    return re.sub(r"\bon our board\b", "on the Jobcentre's jobs boards", str(text))


def p(text, style=BODY):
    return Paragraph(escape(paper(text)), style)


def bullets(items, numbered=False):
    return ListFlowable([ListItem(i if not isinstance(i, str) else p(i), leftIndent=12) for i in items],
                        bulletType="1" if numbered else "bullet", start="1" if numbered else None,
                        bulletFontSize=9 if not numbered else 10, leftIndent=14, bulletOffsetY=0)


def pages_needed(flows):
    """Lay the guide out on its own (same page size and margins) and count the pages it takes."""
    import io
    n = [0]
    doc = SimpleDocTemplate(io.BytesIO(), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=18 * mm)
    doc.build(list(flows), onFirstPage=lambda c, d: n.__setitem__(0, n[0] + 1), onLaterPages=lambda c, d: n.__setitem__(0, n[0] + 1))
    return n[0]


def fitted(s, where):
    """The guide on ONE page: if it would run over, cut the least useful lines first (never shrink the text)."""
    for level in range(5):
        if pages_needed(guide(s, where, level)) == 1:
            return guide(s, where, level), level
    return guide(s, where, 4), 4


def guide(s, where, cut=0):
    """cut 0 = everything; 1 = no web addresses under 'Find out more'; 2 = at most 2 'Find out more' links;
    3 = no web addresses under 'Where to look' either; 4 = 'Find out more' left out."""
    out = [p(s["name"], H1), p("Sector guide · Thanet & East Kent", TAG)]
    if s.get("about"):
        out.append(p(s["about"]))
    if s.get("expect"):
        out += [p("What to expect", H2), bullets(s["expect"])]
    if s.get("roles"):
        out += [p("Typical jobs", H2), p(" · ".join(s["roles"]))]
    need = s.get("needs") or {}
    rows = [(k, need.get(f)) for k, f in (("Experience", "experience"), ("Qualifications", "quals"), ("Cards / licences", "card")) if need.get(f)]
    if rows:
        out.append(p("What you need", H2))
        t = Table([[p(k, ParagraphStyle("k", parent=BODY, fontName="Helvetica-Bold")), p(v)] for k, v in rows],
                  colWidths=[32 * mm, 140 * mm])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOTTOMPADDING", (0, 0), (-1, -1), 2), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
        out.append(t)
    if s.get("steps"):
        out.append(p("How to get in", H2))
        out.append(bullets([Paragraph(f"<b>{escape(paper(x['t']))}.</b> {escape(paper(x['d']))}", BODY) for x in s["steps"]], numbered=True))
    if where:
        out.append(p("Where to look locally", H2))
        out.append(bullets([Paragraph(f"<b>{escape(n)}</b> – {escape(why)}" + ("" if cut >= 3 else f"<br/><font size=8.5 color='#555555'>{escape(short(u))}</font>"), BODY)
                            for n, u, why in where]))
    if s.get("links") and cut < 4:
        links = s["links"][:2] if cut >= 2 else s["links"]
        out.append(p("Find out more", H2))
        out.append(bullets([Paragraph(escape(n) + ("" if cut >= 1 else f"<br/><font size=8.5 color='#555555'>{escape(short(u))}</font>"), BODY) for n, u in links]))
    return out


def page_numbers(pdf):
    """Which page each guide starts on (read back from a first build)."""
    from pypdf import PdfReader
    pages = {}
    for i, pg in enumerate(PdfReader(pdf).pages, 1):
        t = [l.strip() for l in pg.extract_text().split("\n") if l.strip()]
        if any("Sector guide" in l for l in t[:6]):
            for l in t[:6]:
                if "Sector guide" not in l and "Sector guides ·" not in l and not l.startswith("Page "):
                    pages.setdefault(l, i)
                    break
    return pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "usb", "sector-guides.pdf"))
    a = ap.parse_args()
    P = load_pathway()
    sectors = sorted(P["SECTORS"], key=lambda s: s["name"].lower())
    os.makedirs(os.path.dirname(a.out), exist_ok=True)

    def footer(c, d):
        c.saveState()
        c.setFont("Helvetica", 8)
        c.setFillColor(GREY)
        c.drawString(18 * mm, 10 * mm, "Sector guides · Thanet & East Kent")
        c.drawRightString(192 * mm, 10 * mm, f"Page {d.page}")
        c.restoreState()

    def build(nums):
      doc = SimpleDocTemplate(a.out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=18 * mm,
                            title="Sector guides", author="East Kent Jobs")
      story = [p("Sector guides", H1),
             p(f"34 types of work, one guide per page · {dt.date.today().strftime('%B %Y')}", TAG),
             p("Each guide explains what the work is like, typical jobs, what you need, how to get in and where to look in East Kent. "
               "Ask a member of staff if you would like help with any of the steps."),
             Spacer(1, 6 * mm)]
      half = (len(sectors) + 1) // 2
      names = [s["name"] for s in sectors]
      cell = lambda i: [p(names[i]), p(str(nums.get(names[i], "")))] if i < len(names) else ["", ""]
      rows = [cell(i) + cell(i + half) for i in range(half)]
      t = Table(rows, colWidths=[72 * mm, 13 * mm, 72 * mm, 13 * mm])
      t.setStyle(TableStyle([("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("LINEBELOW", (0, 0), (-1, -1), 0.3, HexColor("#dddddd")),
                             ("ALIGN", (1, 0), (1, -1), "RIGHT"), ("ALIGN", (3, 0), (3, -1), "RIGHT"), ("RIGHTPADDING", (1, 0), (1, -1), 10)]))
      story += [t]
      for s in sectors:
          flows, lvl = fitted(s, P.get("WHERE", {}).get(s["id"]))
          if lvl and not nums:
              print(f"  {s['name']}: shortened to fit one page (level {lvl})")
          story += [PageBreak()] + flows
      doc.build(story, onFirstPage=footer, onLaterPages=footer)

    build({})
    build(page_numbers(a.out))           # second pass: now we know where each guide starts
    print(f"{len(sectors)} sector guides -> {a.out}")


if __name__ == "__main__":
    main()
