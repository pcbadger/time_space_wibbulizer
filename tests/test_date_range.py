#!/usr/bin/env python3
"""Date ranges (The Dude, 21 Dec 2026): a beat dated by two years is plotted at the midpoint and its span shows in the inspector when it is selected.
Usage (repo root): python3 tests/test_date_range.py   Needs Python Playwright with Chromium."""
import functools, http.server, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); H.log_message = lambda *a, **k: None
srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else ""))
    if not ok: fails.append(name)
STAND_IN = """document.addEventListener('DOMContentLoaded',()=>{if(typeof tailwind==='undefined'){const s=document.createElement('style');s.textContent='.w-full{width:100%}.h-full{height:100%}.block{display:block}.relative{position:relative}.overflow-hidden{overflow:hidden}.hidden{display:none!important}.flex{display:flex}.flex-wrap{flex-wrap:wrap}.max-w-full{max-width:100%}.flex-col{flex-direction:column}.grid{display:grid}.gap-2\\\\.5{gap:10px}.xl\\\\:col-span-9{}#canvasWrapper{height:500px;width:900px}#telemetryCanvas{width:100%;height:100%;display:block}#mainGrid{min-height:600px}';document.head.appendChild(s)}});"""

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1600, "height": 1000}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.add_init_script(STAND_IN)
    pg.goto("http://127.0.0.1:%d/index.html" % port); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>5000', timeout=120000); pg.wait_for_timeout(1500)
    r = pg.evaluate("""() => { const b = TIMELINE_BEATS.find(x => x.beatId === 'S23-PLAN-4'); updateInspector(b);
        const d = document.getElementById('insDateDetail'); return {year: b.year, from: b.yearFrom, to: b.yearTo, text: d.textContent, hidden: d.hidden}; }""")
    check("range beat is plotted at the midpoint", r["year"] == 1984.5 and (r["from"], r["to"]) == (1980, 1989), str(r))
    check("selecting the beat shows the span", (not r["hidden"]) and r["text"].startswith("Span: 1980 CE to 1989 CE") and "1984.5 CE" in r["text"], r["text"])
    r = pg.evaluate("""() => { const b = TIMELINE_BEATS.find(x => x.beatId !== 'S23-PLAN-4' && x.yearFrom == null); updateInspector(b); return document.getElementById('insDateDetail').textContent.startsWith('Span:'); }""")
    check("an ordinary beat shows no span", r is False)
    check("no script errors", not errs, str(errs[:2]))
    b.close()
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
