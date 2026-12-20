#!/usr/bin/env python3
"""Fast overview prototype: the switch button toggles renderers, the fast renderer draws the Doctor line (2D, focus warp, 3D, magnified) without errors,
and switching back restores the classic renderer (renderedNodes repopulated for hit testing). Usage (repo root): python3 tests/test_overview_fast.py"""
import functools, http.server, os, socketserver, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a, **k): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT)); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
STAND_IN = """document.addEventListener('DOMContentLoaded',()=>{if(typeof tailwind==='undefined'){const s=document.createElement('style');s.textContent='.w-full{width:100%}.h-full{height:100%}.block{display:block}.relative{position:relative}.overflow-hidden{overflow:hidden}.hidden{display:none!important}.flex{display:flex}.flex-wrap{flex-wrap:wrap}.max-w-full{max-width:100%}.flex-col{flex-direction:column}.grid{display:grid}.gap-2\\\\.5{gap:10px}.xl\\\\:col-span-9{}#canvasWrapper{height:500px;width:900px}#telemetryCanvas{width:100%;height:100%;display:block}#mainGrid{min-height:600px}';document.head.appendChild(s)}});"""
fails = []
def check(name, ok):
    print(("PASS  " if ok else "FAIL  ") + name)
    if not ok: fails.append(name)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1600, "height": 1000}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.add_init_script(STAND_IN)
    pg.goto("http://127.0.0.1:%d/index.html" % port); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>5000', timeout=120000)
    pg.wait_for_timeout(1500)
    check("starts in the classic renderer", pg.evaluate("state.overviewMode") == "classic" and pg.evaluate("state.renderedNodes.length") > 1000)
    pg.evaluate("document.getElementById('btnOverviewFast').click()")
    check("switch selects the fast renderer", pg.evaluate("state.overviewMode") == "fast" and pg.get_attribute("#btnOverviewFast", "aria-pressed") == "true")
    n = pg.evaluate("fastOverview.n")
    check("fast renderer carries every visible beat (branches, variants, echoes too)", n == pg.evaluate("getFilteredBeats().slice(0, state.visibleCount).length") and n > 5000)
    pg.evaluate("""() => { const s = document.getElementById('magnifySlider'); state.timeAnchorYear = 1500; state.spaceFocalBand = 0; state.spaceFocus = 6; resizeAndRender();
        state.threeDMode = true; state.threeDRotationY = 0.7; state.threeDRotationX = 0.3; resizeAndRender(); state.threeDMode = false; s.value = 4; resizeAndRender(); s.value = 1; state.spaceFocus = 1; state.timeAnchorYear = 1963.896; resizeAndRender(); }""")
    check("2D, warped, 3D and magnified frames draw without errors", not errs and pg.evaluate("fastOverview.frames") >= 5)
    check("every drawn position is finite", pg.evaluate("Array.from(fastOverview.sx).every(Number.isFinite) && Array.from(fastOverview.sy).every(Number.isFinite)"))
    # Segment routing is identical to classic (mainline, branches, variants, echoes)
    pg.evaluate("document.getElementById('btnOverviewFast').click()")          # back to classic to read its routing
    classic = pg.evaluate("state.trajectorySegments.map(s => s.join('>'))")
    pg.evaluate("document.getElementById('btnOverviewFast').click()")
    fast = pg.evaluate("Array.from({ length: fastOverview.S }, (_, s) => fastOverview.ref[fastOverview.segFrom[s]].beatId + '>' + fastOverview.ref[fastOverview.segTo[s]].beatId)")
    check("segment routing matches classic (%d segments)" % len(classic), classic == fast and len(classic) > 5000)
    # Curves, labels (all modes), companion worldline, story and search highlights draw without errors
    pg.evaluate("""() => { state.curveMode = true; resizeAndRender(); state.curveMode = false;
        state.showLabels = true; for (const m of ['key', 'auto', 'all']) { state.labelMode = m; resizeAndRender(); }
        state.selectedBeatId = fastOverview.ref[100].beatId; state.highlightedStoryName = getStoryBaseName(fastOverview.ref[100].title); resizeAndRender();
        state.searchIds = new Set([fastOverview.ref[50].beatId]); resizeAndRender(); state.searchIds = null; state.highlightedStoryName = null; state.companionFilter = 'all'; resizeAndRender(); state.companionFilter = 'none'; resizeAndRender(); }""")
    check("curves, labels, highlights and companion lines draw without errors", not errs)
    # Parity extras: companion branch nodes (drawn and hit-testable), direction arrows, pulse trace, portraits, magnify on a branch node
    r = pg.evaluate("""() => { const comp = COMPANION_WORLDLINES[0]; state.companionFilter = comp.id; resizeAndRender(); const n = fastOverview.extra.length, node = fastOverview.extra[Math.floor(n / 2)];
        const rc = canvas.getBoundingClientRect(), g = graphHitViewport, hit = findNodeAt(rc.left + node.px * rc.width / g.width, rc.top + node.py * rc.height / g.height);
        state.selectedBeatId = node.beatId; const m = document.getElementById('magnifySlider'); m.value = 3; resizeAndRender(); m.value = 1; state.selectedBeatId = null;
        return { n, pts: comp.points.length, hit: !!hit && hit.beatId === node.beatId && hit.isBranchNode }; }""")
    check("companion branch nodes are drawn and hit-testable (%s)" % r, r["n"] == r["pts"] and r["hit"])
    pg.evaluate("""() => { state.companionFilter = 'none'; state.curveMode = true; state.selectedBeatId = fastOverview.ref[Math.floor(fastOverview.n / 3)].beatId; resizeAndRender();
        state.pulseAnimId = 1; state.pulsePhase = 0.4; resizeAndRender(); state.pulseAnimId = 0; telemetrySynth.stopContinuousGlide();
        window.graphPortraits = new Map([['firstdoctor', { naturalWidth: 0 }]]); resizeAndRender(); state.curveMode = false; state.selectedBeatId = null; resizeAndRender(); }""")
    check("arrows, pulse trace and portraits draw without errors", not errs)
    # Fade (classic rule: distance from the selected beat) and outlined node sprites
    pg.evaluate("state.fadeEnabled = true; state.selectedBeatId = fastOverview.ref[2000].beatId; state.threeDMode = true; resizeAndRender();")
    fl = pg.evaluate("Array.from(new Set(fastOverview.fl))")
    check("fade gives several levels, full at the selected beat (%s)" % fl, len(fl) >= 4 and pg.evaluate("fastOverview.fl[2000]") == 7 and pg.evaluate("fastOverview.fl[0]") < 7)
    check("nodes are drawn from outlined sprites (not draft squares)", pg.evaluate("fastOverview.sprites.size") > 5 and not errs)
    pg.evaluate("state.fadeEnabled = false; state.threeDMode = false; state.selectedBeatId = null; resizeAndRender();")
    # Colour parity with classic (rainbow: >256 colours, and a branch beat shifting later indices)
    pg.evaluate("state.showRainbow = true; resizeAndRender();")
    bad = pg.evaluate("""() => { const f = fastOverview, list = getFilteredBeats().slice(0, state.visibleCount); let bad = 0;
        for (let k = 0; k < f.n; k++) { if (f.colors[f.cidx[k]] !== getBeatColor(f.ref[k], list.indexOf(f.ref[k]), list.length)) bad++; } return [bad, f.colors.length, f.n]; }""")
    check("rainbow colours match classic for every mainline beat (%s)" % bad, bad[0] == 0 and bad[1] > 256)
    pg.evaluate("state.showRainbow = false; resizeAndRender();")
    # Hit testing, hover tooltip and click selection work in the fast view
    hit = pg.evaluate("""() => { const f = fastOverview, k = Math.floor(f.n / 2), r = canvas.getBoundingClientRect(), g = graphHitViewport;
        const cx = r.left + f.sx[k] * r.width / g.width, cy = r.top + f.sy[k] * r.height / g.height;
        const h = findNodeAt(cx, cy); canvas.dispatchEvent(new MouseEvent('mousemove', { clientX: cx, clientY: cy }));
        const tipShown = !tooltip.classList.contains('hidden'); canvas.dispatchEvent(new MouseEvent('click', { clientX: cx, clientY: cy }));
        return { same: !!h && h.beatId === f.ref[k].beatId || (h && Math.hypot(h.px - f.sx[k], h.py - f.sy[k]) < 18), tipShown, selected: state.selectedBeatId, want: f.ref[k].beatId }; }""")
    check("hover finds a beat and shows the tooltip", hit["same"] and hit["tipShown"])
    check("click selects a beat", hit["selected"] is not None)
    pg.evaluate("document.getElementById('btnOverviewFast').click()")
    check("entering or leaving clears the tooltip", pg.evaluate("tooltip.classList.contains('hidden')"))
    pg.evaluate("document.getElementById('btnOverviewFast').click()")
    pg.evaluate("document.getElementById('btnOverviewBench').click()")
    check("the switch is disabled during the benchmark", pg.evaluate("document.getElementById('btnOverviewFast').disabled"))
    pg.wait_for_function("!document.getElementById('btnOverviewBench').disabled", timeout=60000)
    check("the switch is enabled again afterwards", not pg.evaluate("document.getElementById('btnOverviewFast').disabled"))
    pg.evaluate("document.getElementById('btnOverviewFast').click()")
    check("switching back restores the classic renderer", pg.evaluate("state.overviewMode") == "classic" and pg.evaluate("state.renderedNodes.length") > 1000)
    check("no page errors", not errs)
    b.close()
print("RESULT: " + ("FAIL" if fails else "PASS")); raise SystemExit(1 if fails else 0)
