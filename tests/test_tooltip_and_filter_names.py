#!/usr/bin/env python3
"""Chas's round 360 review: (1) the hover tooltip stays inside the graph, also with a long crew list at the lower right and 3D on,
and the protruding era tab stays clickable; (2) the SPIN/DIV/COMP/APOC emoji filters have accessible names with their current mode.
Usage (repo root): python3 tests/test_tooltip_and_filter_names.py"""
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
LONG = ", ".join(["Sarah Jane Smith", "Brigadier Lethbridge-Stewart", "Harry Sullivan", "Leela of the Sevateem", "Adric of Alzarius", "Nyssa of Traken", "Tegan Jovanka"] * 3)
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    for W, Hh in ((1400, 820), (1280, 600)):
        pg = b.new_page(viewport={"width": W, "height": Hh}); pg.on("pageerror", lambda e: errs.append(str(e))); pg.add_init_script(STAND_IN)
        pg.goto("http://127.0.0.1:%d/index.html" % port); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>5000', timeout=120000); pg.wait_for_timeout(1200); pg.add_style_tag(content='#hoverTooltip{position:absolute;pointer-events:none;z-index:30}')   # the Tailwind stand-in has no utility classes for it
        for mode3d in (False, True):
            if mode3d: pg.evaluate("() => { const b = document.getElementById('btn3D'); if (b) b.click(); }"); pg.wait_for_timeout(300)
            r = pg.evaluate("""(long) => { const base = getFilteredBeats()[0]; window.findNodeAt = () => ({ ...base, title: 'A very long story title that wraps over more than one line in the tooltip', location: 'Somewhere with a long place name, Earth', friends: long, castUnknown: false, px: 0, py: 0, color: '#fff', highlighted: true, fadeAlpha: 1, zNorm: 0 });
                const cv = document.getElementById('canvas') || document.querySelector('#canvasWrapper canvas'), cr = document.getElementById('canvasWrapper').getBoundingClientRect();
                cv.dispatchEvent(new MouseEvent('mousemove', { clientX: cr.right - 6, clientY: cr.bottom - 6, bubbles: true }));
                const t = document.getElementById('hoverTooltip').getBoundingClientRect(), tab = document.getElementById('btnTemporalOrbit').getBoundingClientRect();
                return { inside: t.left >= cr.left - 0.5 && t.right <= cr.right + 0.5 && t.top >= cr.top - 0.5 && t.bottom <= cr.bottom + 0.5, t: [t.width, t.height].map(Math.round), x: tab.left + tab.width / 2, y: tab.top + 4, before: document.getElementById('orbitTabLabel').textContent }; }""", LONG)
            check("%dx%d%s: long-crew tooltip at the lower right stays inside the graph (%s)" % (W, Hh, " 3D" if mode3d else "", r["t"]), r["inside"])
            xy = pg.evaluate("() => { const t = document.getElementById('btnTemporalOrbit'); t.scrollIntoView({ block: 'center' }); const q = t.getBoundingClientRect(); return [q.left + q.width / 2, q.top + 4]; }")   # small windows scroll the page
            pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(150)
            after = pg.evaluate("() => document.getElementById('orbitTabLabel').textContent")
            check("%dx%d%s: the era tab still changes the era while the tooltip is showing (%s to %s)" % (W, Hh, " 3D" if mode3d else "", r["before"], after), after != r["before"])
        pg.close()
    pg = b.new_page(viewport={"width": 1400, "height": 820}); pg.on("pageerror", lambda e: errs.append(str(e))); pg.add_init_script(STAND_IN)
    pg.goto("http://127.0.0.1:%d/index.html" % port); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>5000', timeout=120000); pg.wait_for_timeout(1200)
    for bid, name in (("btnClassSpinoff", "Spin-off stories"), ("btnClassDivergentTimeline", "Divergent-timeline stories"), ("btnClassCompanionOnly", "Companion-only stories (no Doctor)"), ("btnClassApocryphal", "Apocryphal stories")):
        seq = [pg.get_attribute("#" + bid, "aria-label")]
        for _ in range(3):
            pg.click("#" + bid); pg.wait_for_timeout(60); seq.append(pg.get_attribute("#" + bid, "aria-label"))
        check("%s: accessible name follows On > Highlight > Off > On" % bid, seq == [name + ", on", name + ", highlight", name + ", off", name + ", on"], seq)
    check("no JavaScript errors", not errs, errs[:2])
    b.close()
print("RESULT: " + ("FAIL" if fails else "PASS")); raise SystemExit(1 if fails else 0)
