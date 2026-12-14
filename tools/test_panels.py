#!/usr/bin/env python3
"""Edge tabs (14 Dec 2026): the Hide Controls / Hide Telemetry buttons are gone, the debug button lives in the plot control bar,
the controls tab and telemetry tab click-toggle and drag-slide, and the plot control bar stays visible when controls are hidden.
Usage (repo root): python3 tools/test_panels.py   Needs Python Playwright with Chromium."""
import functools, http.server, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); H.log_message = lambda *a, **k: None
srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else ""))
    if not ok: fails.append(name)
STAND_IN = """document.addEventListener('DOMContentLoaded',()=>{if(typeof tailwind==='undefined'){const s=document.createElement('style');s.textContent='.w-full{width:100%}.h-full{height:100%}.block{display:block}.relative{position:relative}.overflow-hidden{overflow:hidden}.hidden{display:none!important}.flex{display:flex}.flex-col{flex-direction:column}.grid{display:grid}.gap-2\\\\.5{gap:10px}.xl\\\\:col-span-9{}#canvasWrapper{height:500px;width:900px}#telemetryCanvas{width:100%;height:100%;display:block}#mainGrid{min-height:600px}';document.head.appendChild(s)}});"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1600, "height": 1000}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.add_init_script(STAND_IN)
    pg.goto("http://127.0.0.1:%d/index.html" % port); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>5000', timeout=120000); pg.wait_for_timeout(1500)
    check("old buttons removed", pg.evaluate("!document.getElementById('btnToggleControls') && !document.getElementById('btnToggleSidebar')"))
    check("debug button is inside the plot control bar", pg.evaluate("!!document.getElementById('btnPrevStep').closest('.recess-bay').contains(document.getElementById('btnToggleDebug'))"))
    pg.click("#btnToggleDebug"); check("debug button still opens the debug drawer", pg.evaluate("!document.getElementById('debugDrawer').classList.contains('hidden')"))
    pg.click("#btnToggleDebug")
    vis = "id=>{const e=document.getElementById(id);const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'}"
    check("controls open at start", pg.evaluate(vis, "searchInput"))
    H0 = pg.evaluate("document.getElementById('collapsibleControlsBody').offsetHeight")
    pg.click("#controlsTab"); pg.wait_for_timeout(200)
    check("clicking the controls tab hides the controls", not pg.evaluate(vis, "searchInput") and pg.evaluate("state.controlsCollapsed"), str(pg.evaluate("(()=>{const b=document.getElementById('collapsibleControlsBody');return [b.className,b.style.cssText,state.controlsCollapsed,getComputedStyle(b).display]})()")))
    check("plot control bar stays visible", pg.evaluate(vis, "btnPrevStep") and pg.evaluate(vis, "btnPlayTour") and pg.evaluate(vis, "btnToggleDebug"))
    check("tab remains visible", pg.evaluate(vis, "controlsTab"))
    pg.click("#controlsTab"); pg.wait_for_timeout(200)
    check("clicking again restores the controls", pg.evaluate(vis, "searchInput") and not pg.evaluate("state.controlsCollapsed"))
    bb = pg.locator("#controlsTab").bounding_box(); x = bb["x"] + bb["width"] / 2; y = bb["y"] + bb["height"] / 2
    pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x, y - H0 / 2, steps=6); pg.mouse.up(); pg.wait_for_timeout(200)
    h = pg.evaluate("document.getElementById('collapsibleControlsBody').offsetHeight")
    check("dragging up slides the controls part-way", 5 < h < H0 - 5, "%s of %s" % (h, H0))
    check("plot control bar visible while part-slid", pg.evaluate(vis, "btnPrevStep"))
    bb = pg.locator("#controlsTab").bounding_box(); x = bb["x"] + bb["width"] / 2; y = bb["y"] + bb["height"] / 2
    pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x, y + H0, steps=6); pg.mouse.up(); pg.wait_for_timeout(200)
    check("dragging down restores them fully", pg.evaluate(vis, "searchInput") and pg.evaluate("document.getElementById('collapsibleControlsBody').style.height")=="" )
    # telemetry
    w0 = pg.evaluate("document.getElementById('telemetrySidebar').getBoundingClientRect().width")
    check("telemetry visible and tab present", w0 > 100 and pg.evaluate(vis, "telemetryTab"), str(w0))
    pg.click("#telemetryTab"); pg.wait_for_timeout(300)
    check("clicking the telemetry tab hides telemetry", pg.evaluate("document.getElementById('telemetrySidebar').getBoundingClientRect().width")==0 or pg.evaluate("getComputedStyle(document.getElementById('telemetrySidebar')).display")=="none")
    check("telemetry tab still visible at the right edge", pg.evaluate(vis, "telemetryTab"))
    pg.click("#telemetryTab"); pg.wait_for_timeout(300)
    w1 = pg.evaluate("document.getElementById('telemetrySidebar').getBoundingClientRect().width")
    check("clicking again restores telemetry", w1 > 100, str(w1))
    bb = pg.locator("#telemetryTab").bounding_box(); x = bb["x"] + bb["width"] / 2; y = bb["y"] + bb["height"] / 2
    pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x - 150, y, steps=6); pg.mouse.up(); pg.wait_for_timeout(300)
    w2 = pg.evaluate("document.getElementById('telemetrySidebar').getBoundingClientRect().width")
    check("dragging left widens telemetry", w2 > w1 + 60, "%s -> %s" % (w1, w2))
    bb = pg.locator("#telemetryTab").bounding_box(); x = bb["x"] + bb["width"] / 2; y = bb["y"] + bb["height"] / 2
    pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x + 300, y, steps=6); pg.mouse.up(); pg.wait_for_timeout(300)
    w3 = pg.evaluate("document.getElementById('telemetrySidebar').getBoundingClientRect().width")
    check("dragging right narrows telemetry", w3 < w2 - 100, "%s -> %s" % (w2, w3))
    pg.screenshot(path="/tmp/panels.png")
    check("no JavaScript errors", not errs, str(errs[:3]))
    b.close()
print("RESULT:", "FAIL" if fails else "PASS"); sys.exit(1 if fails else 0)
