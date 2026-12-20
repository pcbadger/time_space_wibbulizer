#!/usr/bin/env python3
"""The Magnify lever works in a Zoom journey with reversed polarity (The Dude, 20 Dec 2026): bottom is maximum magnification,
moving it up zooms out; leaving the journey restores the normal Magnify setting. Usage (repo root): python3 tests/test_zoom_magnify.py"""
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
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1400, "height": 900}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.add_init_script(STAND_IN)
    pg.goto("http://127.0.0.1:%d/index.html" % port); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>5000', timeout=120000); pg.wait_for_timeout(1200)
    set_lever = lambda v: pg.evaluate("v => { const s = document.getElementById('magnifySlider'); s.value = v; s.dispatchEvent(new Event('input', { bubbles: true })); }", v)
    read = lambda: pg.evaluate("() => ({ disabled: document.getElementById('magnifySlider').disabled, value: document.getElementById('magnifySlider').value, out: document.getElementById('magnifyValue').value, time: (document.getElementById('timeFocusVal') || {}).textContent, mag: state.zoomMag })")
    set_lever(5); before = read()
    check("normal mode: the lever shows ordinary magnification (5.0x)", before["out"] == "5.0×", before)
    pg.click("#btnZoomJourney"); pg.wait_for_timeout(600)
    z = read()
    check("Zoom journey: the Magnify lever is enabled", z["disabled"] is False, z)
    check("Zoom journey: it starts at the bottom, which is maximum magnification (100%)", z["value"] == "1" and z["out"] == "100%", z)
    t0 = z["time"]
    set_lever(40); pg.wait_for_timeout(300); mid = read()
    set_lever(80); pg.wait_for_timeout(300); top = read()
    check("moving the lever up zooms out (100% > mid > top)", 1 > mid["mag"] > top["mag"] > 0, "%s %s" % (mid["out"], top["out"]))
    check("the top of the lever shows one eighth as much magnification (13%)", top["out"] == "13%", top["out"])
    check("the camera scale follows the lever (time readout %s to %s)" % (t0, top["time"]), t0 != top["time"])
    set_lever(1); pg.wait_for_timeout(300)
    check("back at the bottom the journey returns to maximum magnification", read()["time"] == t0, read()["time"])
    set_lever(30)
    pg.click("#btnZoomJourney"); pg.wait_for_timeout(500)
    a = read()
    check("leaving the journey restores the ordinary Magnify setting (5.0x)", a["out"] == "5.0×" and a["value"] == "5" and not a["disabled"], a)
    pg.click("#btnZoomJourney"); pg.wait_for_timeout(500)
    check("re-entering the journey remembers the zoom lever (30 of 80)", read()["value"] == "30", read())
    pg.click("#btnZoomJourney"); pg.wait_for_timeout(300)
    # Chas, round 363: RESET on the ordinary graph clears the remembered zoom lever too
    pg.click("#btnZoomJourney"); pg.wait_for_timeout(400); set_lever(30); pg.click("#btnZoomJourney"); pg.wait_for_timeout(300)
    pg.click("#btnResetFocus"); pg.wait_for_timeout(200)
    pg.click("#btnZoomJourney"); pg.wait_for_timeout(500)
    r = read()
    check("RESET between journeys clears the remembered zoom lever (back to 100%)", r["value"] == "1" and r["out"] == "100%", r)
    pg.click("#btnZoomJourney"); pg.wait_for_timeout(300)
    check("no JavaScript errors", not errs, errs[:2])
    b.close()
print("RESULT: " + ("FAIL" if fails else "PASS")); raise SystemExit(1 if fails else 0)
