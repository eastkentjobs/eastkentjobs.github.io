#!/usr/bin/env python3
"""
Turn docs/jobs.json into JPG slides for a TV's USB photo slideshow.

Each slide is 1920x1080 with the 9:16 design already turned 270 degrees,
so a TV mounted on its side shows it upright.
Output: docs/usb/JOBS_01.jpg, JOBS_02.jpg ... and docs/usb/slides.zip

Needs:  pip install playwright pillow  &&  python -m playwright install chromium
"""
import functools
import http.server
import io
import json
import os
import shutil
import socketserver
import subprocess
import sys
import time
import threading
import zipfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qr import make_qr, to_svg_path          # noqa: E402

SITE = "https://eastkentjobs.github.io/"
KEEP_SNAPSHOT_DAYS = 14   # a downloaded video can stay on the TV for up to two weeks
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
OUT = os.path.join(DOCS, "usb")
TV = os.path.join(DOCS, "tv")      # snapshots behind each video's "this page on your phone" QR codes


def write_snapshot(src, short, day, min_days, cap):
    """Copy the job list the video is made from, plus a QR code for every page (opens that page on a phone)."""
    import datetime as _dt
    os.makedirs(TV, exist_ok=True)
    shutil.copyfile(os.path.join(DOCS, src), os.path.join(TV, f"{day}-{short}.json"))
    key = "a" if short == "apps" else "m"
    pages = []
    for n in range(1, 61):
        m = make_qr(f"{SITE}?v={day}&{key}={n}", "M")
        pages.append({"path": to_svg_path(m, border=0), "size": len(m)})
    with open(os.path.join(TV, f"{day}-{short}-qr.json"), "w") as fh:
        json.dump({"date": day, "min_days": min_days, "cap": cap, "pages": pages}, fh, separators=(",", ":"))
    cutoff = str(_dt.date.fromisoformat(day) - _dt.timedelta(days=KEEP_SNAPSHOT_DAYS))
    for f in os.listdir(TV):                   # forget snapshots older than two weeks
        if f[:10] < cutoff:
            os.remove(os.path.join(TV, f))


def bar_inputs(bar, secs, track_rgb):
    """ffmpeg inputs + filter_complex for a moving 'time left on this page' bar over the empty track."""
    if not bar:
        return [], ["-vf", "fps=25"]
    import re as _re
    rgb = [int(v) for v in _re.findall(r"\d+", bar["color"])[:3]] or [255, 221, 0]
    fill, track = "0x%02x%02x%02x" % tuple(rgb), "0x%02x%02x%02x" % tuple(track_rgb)
    x, y, bw, bh = (round(bar[k]) for k in ("x", "y", "w", "h"))
    f = f"mod(t\\,{secs})/{secs}"
    if bw >= bh:
        pos = f"x=-W+W*{f}:y=0" if abs(bar["sx"] - bar["x"]) < 2 else f"x=W-W*{f}:y=0"
    else:
        pos = f"x=0:y=-H+H*{f}" if abs(bar["sy"] - bar["y"]) < 2 else f"x=0:y=H-H*{f}"
    graph = (f"[0:v]fps=25[bg];"
             f"color=c={track}:s={bw}x{bh}:r=25[tr];color=c={fill}:s={bw}x{bh}:r=25[fi];"
             f"[tr][fi]overlay={pos}:eval=frame:shortest=1[bar];"
             f"[bg][bar]overlay=x={x}:y={y}:shortest=1[v]")
    return [], ["-filter_complex", graph, "-map", "[v]"]


def main():
    cfg = json.load(open(os.path.join(ROOT, "config.json")))
    rotate = int(cfg.get("usb_rotate", 270))
    min_days = int(cfg.get("usb_min_days_open", 4))

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=DOCS)
    srv = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    secs = int(cfg.get("video_seconds_per_slide", 15))
    cap = int(cfg.get("video_max_pages", 35)) * 6        # 6 jobs a page; keeps the video about 7 minutes at most
    boards = [("JOBS", "", "jobs-this-week.mp4", "slides.zip", "info.json", "jobs.json")]
    if os.path.exists(os.path.join(DOCS, "apprenticeships.json")):
        boards.append(("APPS", "&board=apprenticeships", "apprenticeships-this-week.mp4", "apprenticeship-slides.zip",
                       "info-apprenticeships.json", "apprenticeships.json"))
    w, h = (1920, 1080) if rotate % 180 else (1080, 1920)
    with sync_playwright() as p:
        exe = os.environ.get("CHROME_PATH")
        browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        page = browser.new_page(viewport={"width": w, "height": h})
        # the weekly "Hot jobs" sheet for the desk, as a ready-made A4 PDF to download
        try:
            sheet = browser.new_page()
            sheet.goto(f"http://127.0.0.1:{port}/hot.html")
            sheet.wait_for_function("document.querySelectorAll('.job').length > 0 || !document.getElementById('grid').textContent.includes('Loading')", timeout=20000)
            sheet.emulate_media(media="print")
            sheet.pdf(path=os.path.join(DOCS, "usb", "hot-jobs-this-week.pdf"), format="A4", print_background=True,
                      margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
            sheet.close()
            print("Hot jobs sheet saved as PDF")
        except Exception as e:
            print("Could not make the hot jobs PDF:", e)
        # Pathway's sector guides as one printable PDF (scripts/sector_guides.py) - always matches Pathway
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sector_guides.py"),
                            "--out", os.path.join(DOCS, "usb", "sector-guides.pdf")], capture_output=True, text=True)
        print(r.stdout.strip() if r.returncode == 0 else f"Could not make the sector guides: {r.stderr[-300:]}")
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "interview_sheets.py"),
                            "--out", os.path.join(DOCS, "usb", "interview-sheets.pdf")], capture_output=True, text=True)
        print(r.stdout.strip().splitlines()[-1] if r.returncode == 0 and r.stdout.strip() else f"Could not make the interview sheets: {r.stderr[-300:]}")
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "complex_needs.py"),
                            "--out", os.path.join(DOCS, "usb", "complex-needs-index.pdf")], capture_output=True, text=True)
        print(r.stdout.strip().splitlines()[-1] if r.returncode == 0 and r.stdout.strip() else f"Could not make the complex needs index: {r.stderr[-300:]}")
        # this week's noticeboard cards (scripts/job_cards.py), ready to print onto green card or plain paper

        for args, name in ((["--sheet", "A3L", "--plain"], "job-cards-A3-green-card.pdf"),     # this week's new cards only
                           (["--sheet", "A4", "--plain"], "job-cards-A4-green-card.pdf"),
                           (["--sheet", "A4"], "job-cards-A4-plain-paper.pdf"),
                           (["--sheet", "A4", "--plain", "--all"], "job-cards-all-A4-green-card.pdf")):   # every card (one went missing)
            r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "job_cards.py"), "--week",
                                *args, "--out", os.path.join(DOCS, "usb", name)], capture_output=True, text=True)
            print(r.stdout.splitlines()[0] if r.returncode == 0 and r.stdout else f"Could not make {name}: {r.stderr[-300:]}")
        import datetime as _dt0
        day = str(_dt0.date.today())
        for prefix, extra, video_name, zip_name, info_name, src in boards:
            write_snapshot(src, "apps" if prefix == "APPS" else "jobs", day, min_days, cap)
            files, n, total, track_rgb = [], 1, None, (60, 80, 100)
            while total is None or n <= total:
                page.goto(f"http://127.0.0.1:{port}/index.html?usb=1&rotate={rotate}&mindays={min_days}&cap={cap}&page={n}{extra}")   # no "this page on your phone" QR: nothing on the TV links to our own site
                page.wait_for_function("document.body.dataset.ready === '1' || document.body.dataset.pages === '0'", timeout=20000)
                total = int(page.evaluate("document.body.dataset.pages") or 0)
                if n == 1:
                    shown = int(page.evaluate("document.body.dataset.count || 0") or 0)   # what the video really shows
                bar = json.loads(page.evaluate("document.body.dataset.bar || 'null'") or "null")
                if total == 0:
                    total = 1  # still make one "nothing right now" slide
                png = page.screenshot(type="png")
                img = Image.open(io.BytesIO(png)).convert("RGB")
                if bar:
                    track_rgb = img.getpixel((round(bar["x"] + bar["w"] / 2), round(bar["y"] + bar["h"] / 2)))
                name = f"{prefix}_{n:02d}.jpg"
                img.save(os.path.join(OUT, name), "JPEG", quality=95, subsampling=0)
                files.append(name)
                n += 1
            with zipfile.ZipFile(os.path.join(OUT, zip_name), "w", zipfile.ZIP_DEFLATED) as z:
                for f in files:
                    z.write(os.path.join(OUT, f), f)
            # MP4 for the TV: every slide shown for secs seconds, already rotated, plays on any TV (H.264).
            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "error",
                "-framerate", f"1/{secs}", "-i", os.path.join(OUT, f"{prefix}_%02d.jpg"),
                *bar_inputs(bar, secs, track_rgb)[1],
                "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage",
                "-r", "25", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                "-t", str(secs * len(files)), os.path.join(OUT, video_name),
            ], check=True)
            import datetime as _dt
            count = shown                                   # the same number as "Page 1 of 31 · 186 jobs" on the slides
            with open(os.path.join(OUT, info_name), "w") as fh:
                json.dump({"made": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "slides": len(files),
                           "seconds_per_slide": secs, "min_days_open": min_days, "count": count}, fh)
            print(f"Made {len(files)} slides + {video_name} ({len(files) * secs}s) in docs/usb/ "
                  f"(everything stays open at least {min_days} more days)")
        browser.close()
    srv.shutdown()


if __name__ == "__main__":
    sys.exit(main())
