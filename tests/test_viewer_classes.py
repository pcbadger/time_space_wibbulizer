#!/usr/bin/env python3
"""Viewer class badges and filters (spin-off, divergent, companion-only, apocryphal): data carries classes, buttons cycle on/highlight/off, Off hides class-true beats only, badges show in the inspector, unknown is never hidden.
Usage (repo root): python3 tests/test_viewer_classes.py   Needs Python Playwright with Chromium."""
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
    pg.goto("http://127.0.0.1:%d/index.html" % port); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>5000', timeout=120000); pg.wait_for_timeout(500)
    n = pg.evaluate("TIMELINE_BEATS.length")
    check("beats carry classes from the data", pg.evaluate("TIMELINE_BEATS.some(b=>b.classes&&b.classes.spinoff===true)&&TIMELINE_BEATS.some(b=>b.classes&&b.classes.divergentTimeline===true)"))
    check("four class buttons exist", pg.locator("button[data-class]").count() == 4)
    # Synthetic fixtures for every class and every state: one true, one false, one unknown beat per class.
    for k, btn in [("spinoff", "#btnClassSpinoff"), ("divergentTimeline", "#btnClassDivergentTimeline"), ("companionOnly", "#btnClassCompanionOnly"), ("apocryphal", "#btnClassApocryphal")]:
        pg.evaluate("""(k) => { window.__saved = {}; const vis = getFilteredBeats().slice(0, 40);
            window.__fx = {t: vis[0].beatId, f: vis[1].beatId, u: vis[2].beatId};
            for (const id of Object.values(window.__fx)) { const b = TIMELINE_BEATS.find(x => x.beatId === id); window.__saved[id] = JSON.stringify(b.classes); }
            const get = id => TIMELINE_BEATS.find(x => x.beatId === id);
            get(window.__fx.t).classes = {...get(window.__fx.t).classes, [k]: true};
            get(window.__fx.f).classes = {...get(window.__fx.f).classes, [k]: false};
            const u = {...get(window.__fx.u).classes}; delete u[k]; get(window.__fx.u).classes = u; }""", k)
        base = set(pg.evaluate("getFilteredBeats().map(b=>b.beatId)"))
        trues = set(pg.evaluate("(k)=>TIMELINE_BEATS.filter(b=>b.classes&&b.classes[k]===true).map(b=>b.beatId)", k))
        fx = pg.evaluate("window.__fx")
        pg.click(btn)
        check(k + ": highlight marks only the true beats", pg.evaluate("(k)=>state.classModes[k]", k) == "highlight" and pg.evaluate("(f)=>[isBeatHighlighted(TIMELINE_BEATS.find(b=>b.beatId===f.t)),isBeatHighlighted(TIMELINE_BEATS.find(b=>b.beatId===f.f)),isBeatHighlighted(TIMELINE_BEATS.find(b=>b.beatId===f.u))]", fx) == [True, False, False])
        pg.click(btn)
        shown = set(pg.evaluate("getFilteredBeats().map(b=>b.beatId)"))
        check(k + ": off hides exactly the true beats (false and unknown stay)", shown == base - trues and fx["t"] not in shown and fx["f"] in shown and fx["u"] in shown)
        pg.click(btn)
        check(k + ": third click is on and restores every beat", pg.evaluate("(k)=>state.classModes[k]", k) == "on" and set(pg.evaluate("getFilteredBeats().map(b=>b.beatId)")) == base)
        pg.evaluate("""() => { for (const [id, c] of Object.entries(window.__saved)) TIMELINE_BEATS.find(x => x.beatId === id).classes = JSON.parse(c); }""")
    check("apocryphal is true on no real beat (none applied)", pg.evaluate("TIMELINE_BEATS.every(b=>!(b.classes&&b.classes.apocryphal===true))"))
    # badge in the inspector for a divergent beat
    pg.evaluate("updateInspector(TIMELINE_BEATS.find(b=>b.classes.divergentTimeline===true&&b.branchId))")
    badge = pg.inner_text("#insClassBadges")
    check("inspector shows the divergent badge with the branch ID", "DIVERGENT" in badge and "·" in badge, badge)
    pg.evaluate("updateInspector(TIMELINE_BEATS.find(b=>!b.classes.divergentTimeline&&!b.classes.spinoff))")
    check("beat without classes shows no badge", "DIVERGENT" not in pg.inner_text("#insClassBadges") and "SPIN-OFF" not in pg.inner_text("#insClassBadges"))
    check("no JavaScript errors", not errs, str(errs))
    b.close()
print("RESULT:", "FAIL" if fails else "PASS"); sys.exit(1 if fails else 0)
