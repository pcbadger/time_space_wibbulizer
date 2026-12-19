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
    spin = pg.evaluate("TIMELINE_BEATS.filter(b=>b.classes&&b.classes.spinoff===true).length")
    check("four class buttons exist", pg.locator("button[data-class]").count() == 4)
    visible = pg.evaluate("getFilteredBeats().length")
    pg.click("#btnClassSpinoff"); modes = [pg.evaluate("state.classModes.spinoff")]
    check("first click highlights", modes == ["highlight"], str(modes))
    hl = pg.evaluate("TIMELINE_BEATS.filter(b=>isBeatHighlighted(b)).length")
    check("highlight keeps every beat visible but highlights only class-true beats", pg.evaluate("getFilteredBeats().length") == visible)
    check("highlighted beats are the class-true beats", hl == spin, "%d vs %d" % (hl, spin))
    pg.click("#btnClassSpinoff")
    check("second click turns off and hides only class-true beats", pg.evaluate("state.classModes.spinoff") == "off" and pg.evaluate("getFilteredBeats().every(b=>b.classes.spinoff!==true)") and pg.evaluate("getFilteredBeats().length") == visible - pg.evaluate("getFilteredBeats().length*0+TIMELINE_BEATS.filter(b=>b.classes.spinoff===true&&b.category!==undefined).length") + pg.evaluate("0"))
    check("beats with unknown class are not hidden", pg.evaluate("getFilteredBeats().filter(b=>b.classes.spinoff!==true).length") == visible - spin)
    pg.click("#btnClassSpinoff")
    check("third click returns to on", pg.evaluate("state.classModes.spinoff") == "on")
    # companion-only is unknown nearly everywhere: turning it off must hide nothing that is unknown
    before = pg.evaluate("getFilteredBeats().length"); pg.click("#btnClassCompanionOnly"); pg.click("#btnClassCompanionOnly")
    check("companion-only off hides only known companion-only beats", pg.evaluate("getFilteredBeats().length") >= before - pg.evaluate("TIMELINE_BEATS.filter(b=>b.classes.companionOnly===true).length"))
    pg.click("#btnClassCompanionOnly")
    # badge in the inspector for a divergent beat
    pg.evaluate("updateInspector(TIMELINE_BEATS.find(b=>b.classes.divergentTimeline===true&&b.branchId))")
    badge = pg.inner_text("#insClassBadges")
    check("inspector shows the divergent badge with the branch ID", "DIVERGENT" in badge and "·" in badge, badge)
    pg.evaluate("updateInspector(TIMELINE_BEATS.find(b=>!b.classes.divergentTimeline&&!b.classes.spinoff))")
    check("beat without classes shows no badge", "DIVERGENT" not in pg.inner_text("#insClassBadges") and "SPIN-OFF" not in pg.inner_text("#insClassBadges"))
    check("no JavaScript errors", not errs, str(errs))
    b.close()
print("RESULT:", "FAIL" if fails else "PASS"); sys.exit(1 if fails else 0)
