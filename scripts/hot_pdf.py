#!/usr/bin/env python3
"""Make docs/usb/hot-jobs-this-week.pdf from docs/hot.html (the weekly Hot jobs sheet for the desk).
The morning update does this too (in render_slides.py); this is for remaking it on its own."""
import functools, http.server, os, socketserver, threading
from playwright.sync_api import sync_playwright

DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=DOCS))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    os.makedirs(os.path.join(DOCS, "usb"), exist_ok=True)
    out = os.path.join(DOCS, "usb", "hot-jobs-this-week.pdf")
    with sync_playwright() as p:
        b = p.chromium.launch()
        s = b.new_page()
        s.goto(f"http://127.0.0.1:{srv.server_address[1]}/hot.html")
        s.wait_for_function("document.querySelectorAll('.job').length > 0 || !document.getElementById('grid').textContent.includes('Loading')", timeout=20000)
        s.emulate_media(media="print")
        s.pdf(path=out, format="A4", print_background=True, margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        b.close()
    print("Saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
