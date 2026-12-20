#!/usr/bin/env python3
"""Era tab (20 Dec 2026): the Temporal orbit control is a tab on the bottom edge of the graph that shows the current era,
keeps one width for every era, and the Max Focus dial follows the console theme.
Usage (repo root): python3 tests/test_era_tab.py   Needs Python Playwright with Chromium."""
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
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1400, "height": 820}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.add_init_script(STAND_IN)
    pg.goto("http://127.0.0.1:%d/index.html" % port); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>5000', timeout=120000); pg.wait_for_timeout(1500)
    geo = pg.evaluate("""() => { const t = document.getElementById('btnTemporalOrbit'), c = document.getElementById('canvasWrapper'), tr = t.getBoundingClientRect(), cr = c.getBoundingClientRect(), hb = document.querySelector('header');
        return { inWrapper: c.contains(t), inHeader: hb.contains(t), straddles: tr.top < cr.bottom - 2 && tr.bottom > cr.bottom + 2, centred: Math.abs((tr.left + tr.width / 2) - (cr.left + cr.width / 2)) < 2, label: t.textContent.trim(), hit: document.elementFromPoint(tr.left + tr.width / 2, tr.top + 4) === t || t.contains(document.elementFromPoint(tr.left + tr.width / 2, tr.top + 4)) }; }""")
    check("the era tab is on the graph, not in the header", geo["inWrapper"] and not geo["inHeader"])
    check("the tab straddles the bottom edge of the graph and is centred", geo["straddles"] and geo["centred"], str(geo))
    check("the tab can be clicked (nothing covers it)", geo["hit"])
    for vw, vh in ((1400, 820), (1280, 600)):
        pg.set_viewport_size({"width": vw, "height": vh}); pg.wait_for_timeout(400)
        pg.evaluate("() => document.getElementById('btnTemporalOrbit').scrollIntoView({block:'center'})"); pg.wait_for_timeout(100)
        hits = pg.evaluate("""() => { const t = document.getElementById('btnTemporalOrbit'), r = t.getBoundingClientRect(), h = t.closest('.crt-housing').getBoundingClientRect(), out = {};
            for (const [k, y] of [['top', r.top + 2], ['mid', r.top + r.height / 2], ['bottom', r.bottom - 2]]) for (const [k2, x] of [['left', r.left + 12], ['centre', r.left + r.width / 2], ['right', r.right - 12]]) { const e = document.elementFromPoint(x, y); out[k + '-' + k2] = !!e && (e === t || t.contains(e)); }
            return { out, inside: r.bottom <= h.bottom + 0.5 && r.top >= h.top }; }""")
        check("%dx%d: the whole era tab sits inside the housing" % (vw, vh), hits["inside"], str(hits))
        check("%dx%d: hit targets near every edge of the tab respond" % (vw, vh), all(hits["out"].values()), str([k for k, v in hits["out"].items() if not v]))
    pg.set_viewport_size({"width": 1400, "height": 820}); pg.wait_for_timeout(300)
    check("the tab starts on the full timeline", geo["label"] == "Full timeline era", geo["label"])
    labels, widths = [], []
    for _ in range(9):
        pg.click("#btnTemporalOrbit"); pg.wait_for_timeout(120)
        r = pg.evaluate("() => { const t = document.getElementById('btnTemporalOrbit'); return [t.textContent.trim(), t.getBoundingClientRect().width, t.scrollWidth <= t.clientWidth + 1]; }")
        labels.append(r[0]); widths.append(r[1])
    check("clicking steps through the eras and appends era (%s)" % ", ".join(labels[:8]), labels[:9] == ["Modern era", "Present era", "Classic era", "Humanian era", "Humanian past era", "Humanian future era", "Rassilonian era", "Full timeline era", "Modern era"], str(labels))
    check("no label says era twice", all(not re.search(r"era era", l, re.I) for l in labels), str(labels))
    check("the tab keeps the same width for every era", max(widths) - min(widths) < 0.5, str(sorted(set(round(w, 1) for w in widths))))
    check("every era fits inside the tab", pg.evaluate("() => { const t = document.getElementById('btnTemporalOrbit'), s = document.getElementById('orbitTabLabel'); return s.scrollWidth <= s.clientWidth + 1; }"))
    pg.click("#btnTemporalOrbit"); pg.click("#btnResetFocus"); pg.wait_for_timeout(150)
    check("RESET returns the tab to the full timeline", pg.evaluate("() => document.getElementById('orbitTabLabel').textContent") == "Full timeline era")
    check("the control readout still names the era", pg.evaluate("() => { document.getElementById('btnTemporalOrbit').click(); return document.getElementById('orbitTabLabel').textContent; }") == "Modern era")
    # Max Focus dial follows the console
    JS = """m => { setTheme(m); const d = document.getElementById('maxFocusDial'), pt = document.getElementById('maxFocusPointer'), cs = getComputedStyle(d), tab = getComputedStyle(document.getElementById('btnTemporalOrbit'));
        return { dial: cs.backgroundImage + cs.borderColor, pointer: getComputedStyle(pt).backgroundColor, tab: tab.backgroundImage + tab.borderColor }; }"""
    res = {m: pg.evaluate(JS, m) for m in MODES}
    themed = [m for m in MODES if m != "1983"]
    check("the Max Focus dial looks different on every themed console (%d distinct of %d)" % (len({res[m]["dial"] for m in themed}), len(themed)), len({res[m]["dial"] for m in themed}) == len(themed))
    check("the era tab looks different on every themed console", len({res[m]["tab"] for m in themed}) == len(themed))
    check("the default console keeps the original steel dial and the original tab", "71, 85, 105" in res["1983"]["dial"] and "148, 163, 184" in res["1983"]["dial"], res["1983"]["dial"][:60])
    # pointer contrast against the dial face (tokens), at least 3:1 for a graphic
    cr = pg.evaluate("""() => { const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
        const parse = (c) => c.match(/\\d+(\\.\\d+)?/g).slice(0, 3).map(Number); const out = [];
        for (const m of %s) { if (m === '1983') continue; setTheme(m); const cs = getComputedStyle(document.body);
            const get = (v) => { const e = document.createElement('i'); e.style.color = cs.getPropertyValue(v).trim(); document.body.appendChild(e); const c = parse(getComputedStyle(e).color); e.remove(); return c; };
            const txt = lum(get('--kb-text'));
            for (const v of ['--kb-top', '--kb-mid', '--kb-bot']) { const l = lum(get(v)), hi = Math.max(l, txt), lo = Math.min(l, txt); out.push({ m, ratio: (hi + 0.05) / (lo + 0.05) }); } }
        return out; }""" % str(MODES))
    worst = min(cr, key=lambda x: x["ratio"])
    check("the dial pointer reads against the dial face on every console (worst %s %.2f)" % (worst["m"], worst["ratio"]), worst["ratio"] >= 3.0)
    check("the old header button is gone from the second row", pg.evaluate("() => !document.querySelector('header #btnTemporalOrbit')"))
    check("no JavaScript errors", not errs, str(errs))
    b.close()
print("RESULT: " + ("FAIL" if fails else "PASS")); raise SystemExit(1 if fails else 0)
