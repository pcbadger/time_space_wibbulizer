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
    import base64
    def pixel_diff(a, b):   # largest per-channel difference between two PNG screenshots (gradient dithering and the brushed grain move by a few levels; a painted thumb differs by far more)
        return pg.evaluate('''async ([a, b]) => { const load = (u) => new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.src = 'data:image/png;base64,' + u; });
            const [x, y] = await Promise.all([load(a), load(b)]), c = document.createElement('canvas'); c.width = x.width; c.height = x.height; const g = c.getContext('2d', { willReadFrequently: true });
            g.drawImage(x, 0, 0); const p = g.getImageData(0, 0, c.width, c.height).data; g.clearRect(0, 0, c.width, c.height); g.drawImage(y, 0, 0); const q = g.getImageData(0, 0, c.width, c.height).data;
            let m = 0; for (let i = 0; i < p.length; i++) m = Math.max(m, Math.abs(p[i] - q[i])); return m; }''', [base64.b64encode(a).decode(), base64.b64encode(b).decode()])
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
    MODES = ["1983", "1963", "1970", "1975", "1976-wood", "1996-8th", "2005-9th", "2010-11th", "2014-12th", "2018-13th", "2023-15th"]
    sigs = {}; cut = []
    for m in MODES:
        pg.evaluate("m => setTheme(m)", m); pg.wait_for_timeout(250)
        info = pg.evaluate("""() => { const c = document.querySelector('#zFocusSlider').closest('.magnify-lever').querySelector('.lever-canvas'), g = c.getContext('2d'), w = c.width, h = c.height;
            const d = g.getImageData(0, 0, w, h).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++;
            const hidden = getComputedStyle(document.querySelector('#zFocusSlider').closest('.magnify-lever').querySelector('.magnify-lever-shaft')).opacity;
            return { shown: getComputedStyle(c).display !== 'none', n, hidden, url: c.toDataURL() }; }""")
        sigs[m] = info["url"]
        # the native thumb must paint nothing: with the drawn lever hidden, the track looks the same wherever the lever is
        pg.add_style_tag(content=".lever-canvas{visibility:hidden !important}") if m == MODES[0] else None
        shots = []
        for sid in ("zFocusSlider", "magnifySlider", "pulseSpeedSlider"):
            vals = []
            for f in (0, 0.5, 1):
                pg.evaluate("([id, f]) => { const e = document.getElementById(id); e.value = +e.min + (+e.max - +e.min) * f; e.dispatchEvent(new Event('input', { bubbles: true })); }", [sid, f]); pg.wait_for_timeout(40)
                box = pg.evaluate("id => { const t = document.getElementById(id).parentElement; t.scrollIntoView({block:'center'}); const r = t.getBoundingClientRect(); return { x: r.x, y: r.y, width: r.width, height: r.height }; }", sid)
                vals.append(pg.screenshot(clip=box))
            dmax = max(pixel_diff(vals[0], vals[1]), pixel_diff(vals[0], vals[2])); shots.append(dmax <= 16 or dmax)
        check("%s: the native thumb paints nothing under the drawn lever (track identical at both ends and the midpoint, %d levers)" % (m, len(shots)), all(x is True for x in shots), "largest pixel differences: " + str(shots))
        check("%s: the perspective lever is drawn and the old shaft is hidden" % m, info["shown"] and info["n"] > 200 and info["hidden"] == "0", str({k: v for k, v in info.items() if k != "url"}))
    check("every console's lever has its own finish (%d distinct of %d)" % (len(set(sigs.values())), len(MODES)), len(set(sigs.values())) == len(MODES))
    pg.evaluate("setTheme('1983')")
    check("no page errors", not errs, errs[:2])
    b.close()
print("RESULT:", "FAIL" if fails else "PASS"); raise SystemExit(1 if fails else 0)
