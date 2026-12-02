"""
Printable job cards for the Jobcentre's "Jobs on offer in your area" noticeboard.

Green cards (default 18 x 9 cm, three to an A4 page, cut along the grey lines), each with the job title,
employer, place, closing date, hours, pay and a QR code that opens the employer's own advert. Nothing on a
card links to our own site.

    python scripts/job_cards.py [--count 12] [--height-cm 9] [--out job-cards.pdf]

Picks entry-level jobs from docs/jobs.json: open for at least another week, nearest towns first, real pay
shown where possible, one card per employer.
"""
import argparse
import datetime as dt
import json
import os
import re

try:      # only needed to draw the PDF (picking the cards works without it)
    from reportlab.lib.colors import HexColor, black, white
    from reportlab.lib.units import mm
    from reportlab.pdfbase.pdfmetrics import stringWidth
    from reportlab.pdfgen import canvas
except ImportError:
    mm = 72 / 25.4

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GREEN = HexColor("#7CC24A") if "HexColor" in globals() else None
SHEETS = {"A4": (210 * mm, 297 * mm), "A3": (297 * mm, 420 * mm), "A3L": (420 * mm, 297 * mm), "SRA3": (320 * mm, 450 * mm)}


def pick(jobs, today, count, min_days=7, until=None, exclude=()):
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from discover import AGENCY          # recruitment agencies: direct employers suit a Jobcentre board better
    soon = str(until or today + dt.timedelta(days=min_days))
    ok = [j for j in jobs if (j.get("closing") or "9999") >= soon and j.get("title") and j.get("employer") and j.get("qr")
          and j.get("id") not in exclude and not j.get("step_up")
          and not AGENCY.search(j["employer"]) and not re.search(r"randstad|darcy ?brook|superior healthcare", j["employer"], re.I)
          and "/" not in (j.get("place") or "") and not under_minimum(j.get("pay") or "")
          and not re.search(r"optometrist|optician|dentist|pharmacist|nurse\b", j["title"], re.I)]
    # nearest first; a real pay figure and a real closing date help people decide, so those go first at each distance
    ok.sort(key=lambda j: (int(j.get("travel_minutes") or 99) // 15, (j.get("pay") or "See advert") == "See advert",
                           bool(j.get("closing_estimated")), j.get("closing") or ""))
    out, seen = [], set()
    for j in ok:
        key = (re.sub(r"^the\s+", "", j["employer"].lower()).split() or [""])[0]      # "Barchester Healthcare" = "Barchester care homes"
        if key in seen:
            continue
        seen.add(key)
        out.append(j)
        if len(out) == count:
            break
    return out


ADULT_HOURLY = 12.71    # National Living Wage for 21 and over, from April 2026


def under_minimum(pay):
    """An hourly rate whose top is below the adult minimum wage (a youth rate, or a mistake): not for the wall."""
    if "/hr" not in pay:
        return False
    nums = [float(x) for x in re.findall(r"£(\d+(?:\.\d+)?)", pay)]
    return bool(nums) and max(nums) < ADULT_HOURLY


def nice_date(s):
    d = dt.date.fromisoformat(s)
    return f"{d.day} {d.strftime('%B %Y')}"


def fit(c, text, font, size, width):
    """Shrink the text a little, then shorten it, so it fits on one line."""
    while size > 7.5 and stringWidth(text, font, size) > width:
        size -= 0.5
    while stringWidth(text, font, size) > width and len(text) > 4:
        text = text[:-2].rstrip(" ,-") + "…"
    return text, size


def draw_qr(c, path, n, x, y, size):
    cell = size / n
    c.setFillColor(black)
    for mx, my, w in re.findall(r"M(\d+) (\d+)h(\d+)", path):
        mx, my, w = int(mx), int(my), int(w)
        c.rect(x + mx * cell, y + size - (my + 1) * cell, w * cell + 0.05, cell + 0.05, stroke=0, fill=1)


def card(c, j, x, y, w, h, plain=False):
    if not plain:                       # plain = printing onto green card: no green ink needed
        c.setFillColor(GREEN)
        c.rect(x, y, w, h, stroke=0, fill=1)
    pad = 6 * mm
    qr_box = min(h - 2 * pad - 8 * mm, 50 * mm)
    text_w = w - 3 * pad - qr_box
    lines = []
    lines.append(j["employer"])
    lines.append(j.get("place") or j.get("town") or "")
    if j.get("closing_estimated") or not j.get("closing"):
        lines.append("Closing date: not stated - apply soon")
    else:
        lines.append(f"Closing date: {nice_date(j['closing'])}")
    hours = " · ".join(v for v in (j.get("contract"), j.get("hours")) if v)
    if hours:
        lines.append(hours)
    pay = j.get("pay") or ""
    lines.append(pay if pay and pay != "See advert" else "Pay: see advert")
    if j.get("n"):       # card number, so staff know which card to swap each week
        c.setFillColor(black)
        c.setFont("Helvetica-Bold", 12)
        c.drawRightString(x + w - pad, y + h - pad - 8, f"No. {j['n']}")
    # title
    title, ts = fit(c, j["title"], "Helvetica-Bold", 21 if h >= 80 * mm else 16, text_w)
    c.setFillColor(black)
    top = y + h - pad - ts * 0.8
    c.setFont("Helvetica-Bold", ts)
    c.drawString(x + pad, top, title)
    # details
    size = 14 if h >= 80 * mm else 10.5
    step = min((h - 2 * pad - ts * 1.6) / max(len(lines), 5), size * 1.65)
    yy = top - ts * 0.6 - step
    for line in lines:
        t, s = fit(c, line, "Helvetica", size, text_w)
        c.setFont("Helvetica", s)
        c.drawString(x + pad, yy, t)
        yy -= step
    # QR on a white square so it scans well on green
    qx, qy = x + w - pad - qr_box, y + (h - qr_box) / 2 - 1 * mm
    c.setFillColor(white)
    c.rect(qx - 1.5 * mm, qy - 1.5 * mm, qr_box + 3 * mm, qr_box + 3 * mm, stroke=0, fill=1)
    draw_qr(c, j["qr"]["path"], j["qr"]["size"], qx, qy, qr_box)
    c.setFillColor(black)
    c.setFont("Helvetica", 10)
    c.drawCentredString(qx + qr_box / 2, qy - 5.5 * mm, "Scan for the advert")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=12)
    ap.add_argument("--height-cm", type=float, default=9)
    ap.add_argument("--width-cm", type=float, default=18)
    ap.add_argument("--today")
    ap.add_argument("--week", action="store_true", help="use this week's cards (docs/cards-week.json) instead of picking")
    ap.add_argument("--all", action="store_true", help="with --week: every card, not just this week's new ones")
    ap.add_argument("--sheet", default="A4", choices=list(SHEETS), help="paper or card size (A3L = A3 sideways)")
    ap.add_argument("--plain", action="store_true", help="for coloured card: no green background printed")
    ap.add_argument("--out", default=os.path.join(ROOT, "job-cards.pdf"))
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    if a.week:
        jobs = json.load(open(os.path.join(ROOT, "docs", "cards-week.json"), encoding="utf-8"))["jobs"]
        if not a.all:
            jobs = [j for j in jobs if j.get("new", True)]       # only the cards that need printing this week
    else:
        jobs = pick(json.load(open(os.path.join(ROOT, "docs", "jobs.json"), encoding="utf-8"))["jobs"], today, a.count)
    w, h = a.width_cm * 10 * mm, a.height_cm * 10 * mm
    W, H = SHEETS[a.sheet]
    cols, rows = int((W - 12 * mm) // w), int((H - 12 * mm) // h)
    per = cols * rows
    x_left, y_top = (W - cols * w) / 2, (H + rows * h) / 2
    c = canvas.Canvas(a.out, pagesize=(W, H))
    c.setTitle("Job cards for the noticeboard")
    if not jobs:          # every card stays up this week
        c.setFont("Helvetica-Bold", 20)
        c.drawCentredString(W / 2, H / 2, "No new cards this week - every card stays up.")
    for i, j in enumerate(jobs):
        k = i % per
        if i and k == 0:
            c.showPage()
        x0, y = x_left + (k % cols) * w, y_top - (k // cols + 1) * h
        card(c, j, x0, y, w, h, a.plain)
        # cut guides
        c.setStrokeColor(HexColor("#999999"))
        c.setLineWidth(0.3)
        c.setDash(2, 2)
        c.rect(x0, y, w, h, stroke=1, fill=0)
        c.setDash()
    c.save()
    print(f"{len(jobs)} cards, {per} per page -> {a.out}")
    for j in jobs:
        print(f"  {j['title']} | {j['employer']} | {j.get('town')} | closes {j.get('closing')} | {j.get('pay')}")


if __name__ == "__main__":
    main()
