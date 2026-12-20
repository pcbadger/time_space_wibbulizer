#!/usr/bin/env python3
"""Console hardware (20 Dec 2026): the keys, buttons and 3D nav panel follow each console theme, so the eleven consoles no longer share one button look.
Usage (repo root): python3 tests/test_console_hardware.py   Needs Python Playwright with Chromium."""
import functools, http.server, os, re, socketserver, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); H.log_message = lambda *a, **k: None
srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else ""))
    if not ok: fails.append(name)
src = open(os.path.join(ROOT, "tests", "test_panels.py")).read()
STAND_IN = re.search(r'STAND_IN = (""".*?""")', src, re.S).group(1)[3:-3]
MODES = ["1963", "1970", "1975", "1976-wood", "1983", "1996-8th", "2005-9th", "2010-11th", "2014-12th", "2018-13th", "2023-15th"]
JS = """m => { setTheme(m); const q = (s) => document.querySelector(s), cs = (e) => getComputedStyle(e), on = q('.phys-btn.state-on'), key = q('#btnDoc2'), nav = q('#threeDPopupPanel');
    q('#btnDoc5').click(); const hi = q('#btnDoc5');
    return { phys: cs(on).backgroundImage + cs(on).borderRadius + cs(on).borderColor, key: cs(key).backgroundImage + cs(key).borderRadius, hi: cs(hi).backgroundImage, nav: cs(nav).borderColor + cs(nav).borderRadius + cs(nav).backgroundImage,
        core: cs(q('#btnDpadCenter')).backgroundImage }; }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1400, "height": 820}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.add_init_script(STAND_IN)
    pg.goto("http://127.0.0.1:%d/index.html" % port); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>5000', timeout=120000); pg.wait_for_timeout(1500)
    res = {}
    for m in MODES:
        pg.evaluate("document.getElementById('btnDoc5').className.includes('amber') && document.getElementById('btnDoc5').click()")   # start each theme with the 5th not yet highlighted
        res[m] = pg.evaluate(JS, m)
        pg.evaluate("state.doctorMode = 'all'; updateDoctorButtonsUI()")
    for field, label in (("phys", "emoji buttons"), ("key", "Doctor keys"), ("hi", "highlighted keys"), ("nav", "3D nav panel"), ("core", "3D nav centre button")):
        vals = [res[m][field] for m in MODES]
        check("every console has its own look for the %s (%d distinct of %d)" % (label, len(set(vals)), len(vals)), len(set(vals)) == len(vals))
    check("the highlighted key looks different from a plain key in every console", all(res[m]["hi"] != res[m]["key"] for m in MODES))
    check("the default console (5th) keeps the original steel look", "rgb(71, 85, 105)" in res["1983"]["phys"] or "71, 85, 105" in res["1983"]["phys"], res["1983"]["phys"][:80])
    check("no JavaScript errors", not errs, str(errs[:2]))
    b.close()
print("RESULT: " + ("FAIL" if fails else "PASS")); raise SystemExit(1 if fails else 0)
