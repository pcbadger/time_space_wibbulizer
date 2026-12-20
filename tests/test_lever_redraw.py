#!/usr/bin/env python3
"""Lever canvases (5th Doctor console): switching consoles and back redraws with the right finish, and no lever, even at the midpoint,
is cut off by the edge of its drawing area (shadow included). Usage (repo root): python3 tests/test_lever_redraw.py"""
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
    pg.evaluate("setTheme('1983')"); pg.wait_for_timeout(200)
    canv = lambda: pg.evaluate("() => [...document.querySelectorAll('.lever-canvas')].map(c => c.toDataURL())")
    first = canv()
    check("the default console has lever drawings", len(first) >= 3 and all(len(d) > 500 for d in first), len(first))
    pg.evaluate("setTheme('1963')"); pg.wait_for_timeout(200); pg.evaluate("setTheme('1983')"); pg.wait_for_timeout(200)
    after = canv()
    check("1963 -> 1983 redraws with no leftover (identical to before, with no extra input)", after == first)
    pg.evaluate("() => document.querySelectorAll('.magnify-lever input').forEach(s => s.dispatchEvent(new Event('input', { bubbles: true })))"); pg.wait_for_timeout(200)
    check("nudging every lever to its own value changes nothing", canv() == first)
    # edges: for each lever at its midpoint and ends, the outer 1px ring of the canvas must be transparent (nothing cut off)
    js = """() => { const out = []; document.querySelectorAll('.magnify-lever input').forEach(s => {
        const saved = s.value, mid = String((Number(s.min) + Number(s.max)) / 2);
        [s.min, mid, s.max].forEach(v => { s.value = v; s.dispatchEvent(new Event('input', { bubbles: true }));
          const c = s.closest('.magnify-lever').querySelector('.lever-canvas'), g = c.getContext('2d'), w = c.width, h = c.height; let m = 0;
          const strips = [g.getImageData(0, 0, w, 1), g.getImageData(0, h - 1, w, 1), g.getImageData(0, 0, 1, h), g.getImageData(w - 1, 0, 1, h)];
          strips.forEach(st => { for (let i = 3; i < st.data.length; i += 4) m = Math.max(m, st.data[i]); }); out.push({ id: s.id, v, edgeAlpha: m }); });
        s.value = saved; s.dispatchEvent(new Event('input', { bubbles: true })); }); return out; }"""
    edges = pg.evaluate(js)
    worst = max(e["edgeAlpha"] for e in edges) if edges else -1
    check("no lever (ends or midpoint) touches the edge of its drawing area (alpha at the border <= 6/255)", edges and worst <= 6, [e for e in edges if e["edgeAlpha"] > 6])
    check("no page errors", not errs, errs[:2])
    b.close()
print("RESULT:", "FAIL" if fails else "PASS"); raise SystemExit(1 if fails else 0)
