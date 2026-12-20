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
JS = """m => { setTheme(m); const q = (s) => document.querySelector(s), cs = (e) => getComputedStyle(e), on = q('.phys-btn.state-on'), key = q('#btnDoc2'), nav = q('#threeDPopupPanel'), hi = q('#btnDoc5');
    return { phys: cs(on).backgroundImage + cs(on).borderRadius + cs(on).borderColor, key: cs(key).backgroundImage + cs(key).borderRadius, hi: cs(hi).backgroundImage, nav: cs(nav).borderColor + cs(nav).borderRadius + cs(nav).backgroundImage,
        core: cs(q('#btnDpadCenter')).backgroundImage }; }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1400, "height": 820}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.add_init_script(STAND_IN)
    pg.goto("http://127.0.0.1:%d/index.html" % port); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>5000', timeout=120000); pg.wait_for_timeout(1500)
    res = {}
    pg.click("#btnDoc5")   # one click lights the 5th in either Doctor-button model; theme changes leave Doctor state alone
    check("the 5th Doctor key is lit (amber class) before sampling", pg.evaluate("document.getElementById('btnDoc5').className.includes('bg-amber-400')"))
    for m in MODES:
        res[m] = pg.evaluate(JS, m)
    check("only themed consoles carry the hardware class", all(pg.evaluate("m => { setTheme(m); return document.body.classList.contains('kb-themed'); }", m) == (m != "1983") for m in MODES))
    check("search and step buttons keep their own look (Doctor controls only)", pg.evaluate("() => { setTheme('2010-11th'); const e = document.getElementById('searchNext'); return !!e && getComputedStyle(e).backgroundImage === 'none'; }"))
    # contrast: sample every key and highlighted face at 30, 50 and 70 per cent of its height, plus hover, against its text colour
    cr = pg.evaluate("""() => { const out = []; const lum = (r, g, b) => { const f = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
        const parse = (c) => c.match(/\d+(\.\d+)?/g).slice(0, 3).map(Number);
        for (const m of %s) { setTheme(m); if (m === '1983') continue; const cs = getComputedStyle(document.body);
            for (const [t, mid, bot, tx] of [['--kb-top', '--kb-mid', '--kb-bot', '--kb-text'], ['--kh-top', '--kh-mid', '--kh-bot', '--kh-text']]) {
                const get = (v) => { const e = document.createElement('i'); e.style.color = cs.getPropertyValue(v).trim(); document.body.appendChild(e); const c = parse(getComputedStyle(e).color); e.remove(); return c; };
                const [a, b, c2, text] = [get(t), get(mid), get(bot), get(tx)], lt = lum(...text);
                for (const f of [a, b, c2]) for (const k of [1, 1.1]) { const l = lum(...f.map((v) => Math.min(255, v * k))); const hi = Math.max(l, lt), lo = Math.min(l, lt); out.push({ m, ratio: (hi + 0.05) / (lo + 0.05) }); } } }
        return out; }""" % str(MODES))
    worst = min(cr, key=lambda x: x["ratio"])
    check("key text keeps at least 4.5:1 on every face and highlight stop, also on hover (worst %s %.2f)" % (worst["m"], worst["ratio"]), worst["ratio"] >= 4.5)
    for field, label in (("phys", "emoji buttons"), ("key", "Doctor keys"), ("hi", "highlighted keys"), ("nav", "3D nav panel"), ("core", "3D nav centre button")):
        vals = [res[m][field] for m in MODES]
        check("every console has its own look for the %s (%d distinct of %d)" % (label, len(set(vals)), len(vals)), len(set(vals)) == len(vals))
    check("the highlighted key looks different from a plain key in every console", all(res[m]["hi"] != res[m]["key"] for m in MODES))
    # The Dude, 20 Dec 2026: 5th Doctor keys look like BBC Micro keys (sharp, concave top, flared sides); levers no longer copy the panel colour
    bbc = pg.evaluate("""() => { setTheme('1983'); const out = {}; for (const sel of ['.phys-btn.state-on', '#doctorControlBay .console-key.bg-slate-800']) { const e = document.querySelector(sel), c = getComputedStyle(e), r = e.getBoundingClientRect();
        out[sel] = { radius: c.borderTopLeftRadius, concave: /radial-gradient/.test(c.backgroundImage), bottomBorder: parseFloat(c.borderBottomWidth), topBorder: parseFloat(c.borderTopWidth), clip: c.clipPath, w: r.width, h: r.height }; } return out; }""")
    for sel, v in bbc.items():
        check("5th Doctor key %s: sharp corners, concave dish, thicker base, flared sides (%s)" % (sel, v), v["radius"] in ("0px", "0px 0px 0px 0px") and v["concave"] and v["bottomBorder"] > v["topBorder"] and "polygon" in v["clip"])
    lv = pg.evaluate("""(modes) => { const out = {}; for (const m of modes) { setTheme(m); const bar = document.querySelector('#plotControlBay .magnify-lever-track'), panel = getComputedStyle(document.body).getPropertyValue('--panel-bg').trim(), lc = getComputedStyle(bar);
        out[m] = { plate: lc.backgroundImage, shaft: getComputedStyle(bar.querySelector('.magnify-lever-shaft'), '::after').backgroundImage, panel }; } return out; }""", MODES)
    check("no console's lever plate is just the panel gradient (every plate differs from every shaft)", all(v["plate"] != v["shaft"] for v in lv.values()))
    check("every console has its own lever plate finish (%d distinct of %d)" % (len(set(v["plate"] for v in lv.values())), len(lv)), len(set(v["plate"] for v in lv.values())) == len(lv))
    check("4th Doctor lever is brushed aluminium (fine vertical grain in the plate)", "repeating-linear-gradient" in lv["1975"]["plate"])
    h = pg.evaluate("document.getElementById('plotControlBay').getBoundingClientRect().height")
    check("the plot bar is slim (%.0f px, was 50)" % h, h <= 38)
    check("the 1st Doctor keys have a dark face with a light raised rim", pg.evaluate("() => { setTheme('1963'); const c = getComputedStyle(document.querySelector('.phys-btn.state-on')); const rgb = (x) => x.match(/\\d+/g).slice(0, 3).map(Number); const face = rgb(c.backgroundImage.match(/rgb\\([^)]*\\)/)[0]), rim = rgb(c.borderTopColor); return face.every((v) => v < 90) && rim.every((v) => v > 200) && parseFloat(c.borderTopWidth) >= 2; }"))
    # Chas's optional coverage: the small PC window, 1st Doctor selected, a plain Doctor key too, and nothing clipped sideways
    FIT = """() => { setTheme('1963'); const bay = document.getElementById('plotControlBay'), br = bay.getBoundingClientRect();
        const rgb = (x) => x.match(/\\d+/g).slice(0, 3).map(Number), rim = (e) => { const c = getComputedStyle(e); return rgb(c.borderTopColor).every((v) => v > 200) && parseFloat(c.borderTopWidth) >= 2 && rgb(c.backgroundImage.match(/rgb\\([^)]*\\)/)[0]).every((v) => v < 90); };
        const kids = [...bay.querySelectorAll('button, input, #speedBay')].filter((e) => e.getBoundingClientRect().width > 0), out = kids.filter((e) => { const r = e.getBoundingClientRect(); return r.left < br.left - 0.5 || r.right > br.right + 0.5 || r.top < br.top - 0.5 || r.bottom > br.bottom + 0.5; });
        return { h: br.height, clipped: out.map((e) => e.id || e.className.slice(0, 20)), spread: Math.max(...kids.map((e) => { const r = e.getBoundingClientRect(); return r.top + r.height / 2; })) - Math.min(...kids.map((e) => { const r = e.getBoundingClientRect(); return r.top + r.height / 2; })), plainKey: rim(document.getElementById('btnDoc2')), physKey: rim(document.querySelector('#plotControlBay .phys-btn.state-on')), overflow: bay.scrollWidth > bay.clientWidth + 1 }; }"""
    real = pg.evaluate("typeof tailwind !== 'undefined'")   # the real Tailwind loaded (CI); the local stand-in stylesheet cannot lay out the default console's bar
    for vp in ((1400, 820), (1280, 349)):
        pg.set_viewport_size({"width": vp[0], "height": vp[1]})
        for th in ("1983", "1963", "1983"):   # the return to the default console is measured too (Chas, 20 Dec)
            pg.evaluate("t => setTheme(t)", th); pg.wait_for_timeout(700)
            r = pg.evaluate(FIT.replace("setTheme('1963');", ""))
            strict = real or th == "1963"
            ok = not r["clipped"] and not r["overflow"] and (not strict or (r["h"] <= 38 and r["spread"] < 14))
            if th == "1963": ok = ok and r["plainKey"] and r["physKey"]
            check("%s at %dx%d: nothing clipped%s (%s)" % (th, vp[0], vp[1], ", slim and on one row" if strict else "", {k: r[k] for k in ("h", "spread", "clipped", "overflow")}), ok)
    check("no JavaScript errors", not errs, str(errs[:2]))
    # speed lever on the plot bar: hairline rims, wide centre channel, shaft thick enough to see at the pivot
    lv = pg.evaluate("""() => { const t = document.getElementById('speedTrack'), sl = t.querySelector('.magnify-lever-slot'), sh = t.querySelector('.magnify-lever-shaft'), a = getComputedStyle(sh, '::after');
        return { slot: sl.getBoundingClientRect().height, track: t.getBoundingClientRect().height, rim: getComputedStyle(t).boxShadow, ring: getComputedStyle(sl).boxShadow, shaftH: parseFloat(a.height), clip: a.clipPath }; }""")
    check("speed lever channel is wide (slot at least 14px of the 24px track)", lv["slot"] >= 14 and lv["track"] <= 26, str(lv["slot"]))
    check("speed lever rims are hairlines (0.5px)", "0.5px" in lv["rim"] and "0.5px" in lv["ring"], lv["rim"][:60])
    check("speed lever shaft is taller than the old 1px sliver at the pivot", lv["shaftH"] >= 18, str(lv["shaftH"]))
    # pivot thickness after clipping, at minimum and maximum speed (at the exact centre the knob sits on the pivot, so zero there is expected)
    for val, label in (("0.05", "minimum"), ("3", "maximum")):
        th = pg.evaluate("""v => { const sl = document.getElementById('pulseSpeedSlider'); sl.value = v; sl.dispatchEvent(new Event('input', { bubbles: true }));
            const a = getComputedStyle(document.querySelector('#speedTrack .magnify-lever-shaft'), '::after'), h = parseFloat(a.height);
            const y = (t) => { const n = parseFloat((t.match(/-?[\\d.]+px/) || ['0'])[0]); return /calc/.test(t) ? h - n : n; };
            const inner = (a.clipPath.match(/polygon\\((.*)\\)$/) || [, ''])[1], pts = inner.split(/,(?![^(]*\\))/).map((q) => y(q.trim().split(/\\s+(?![^(]*\\))/)[1] || '0'));
            if (pts.length < 4) return -1; return Math.min(pts[3] - pts[0], pts[2] - pts[1]); }""", val)
        check("speed lever shaft is at least 8px thick at the pivot after clipping, at %s speed" % label, th >= 8, str(th))
    # short windows (max-height 760px): the Z Focus lever must keep a wide channel and a visible shaft as well
    for size in ((1280, 700), (1400, 820)):
        pg.set_viewport_size({"width": size[0], "height": size[1]}); pg.wait_for_timeout(300)
        zl = pg.evaluate("""() => { const sl = document.getElementById('zFocusSlider'); sl.value = '0.9'; sl.dispatchEvent(new Event('input', { bubbles: true }));
            const t = document.getElementById('zFocusTrack'), a = getComputedStyle(t.querySelector('.magnify-lever-shaft'), '::after'), h = parseFloat(a.height);
            const y = (q) => { const n = parseFloat((q.match(/-?[\\d.]+px/) || ['0'])[0]); return /calc/.test(q) ? h - n : n; };
            const inner = (a.clipPath.match(/polygon\\((.*)\\)$/) || [, ''])[1], pts = inner.split(/,(?![^(]*\\))/).map((q) => y(q.trim().split(/\\s+(?![^(]*\\))/)[1] || '0'));
            return { slot: t.querySelector('.magnify-lever-slot').getBoundingClientRect().height, thick: pts.length < 4 ? -1 : Math.min(pts[3] - pts[0], pts[2] - pts[1]) }; }""")
        check("Z Focus lever at %dx%d: channel at least 12px and shaft at least 8px at the pivot" % size, zl["slot"] >= 12 and zl["thick"] >= 8, str(zl))
    b.close()
print("RESULT: " + ("FAIL" if fails else "PASS")); raise SystemExit(1 if fails else 0)
