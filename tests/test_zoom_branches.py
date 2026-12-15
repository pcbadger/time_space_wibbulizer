#!/usr/bin/env python3
"""Zoom plays timeline branches: trunk to the divergence beat, the whole branch, a hop back to the divergence beat, then the rest of the trunk.
Usage (repo root): python3 tests/test_zoom_branches.py   Needs Python Playwright with Chromium. Exit code 0 = pass.
Checks on doctor_08 (Timeline A is branchId eighth-A) and doctor_03 (no timeline branch: Zoom route unchanged, legacy branches stay out)."""
import functools, http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); H.log_message = lambda *a, **k: None
srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); 
    if not ok: fails.append(name)
def load(p, d):
    pg = p.new_page(viewport={"width": 1600, "height": 1000}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:%d/index.html?data=%s" % (port, d)); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>50', timeout=30000); pg.wait_for_timeout(1500)
    return pg, errs
with sync_playwright() as p:
    b = p.chromium.launch()
    j8 = json.load(open(os.path.join(ROOT, "data/doctor_08.json")))["beats"]
    A = [x["id"] for x in j8 if x.get("branchId") == "eighth-A"]; first_a = A[0]
    anchor = next(x["branchFromId"] for x in j8 if x["id"] == first_a)
    pg, errs = load(b, "doctor_08")
    r = pg.evaluate("GraphLordZoom.routeOf(getFilteredBeats()).map(b=>({id:b.beatId,br:b.branchId||null,hop:!!b.zoomHop}))")
    ids = [x["id"] for x in r]; hops = [i for i, x in enumerate(r) if x["hop"]]
    expA = pg.evaluate("getFilteredBeats().filter(b=>b.branchId==='eighth-A'&&!b.isEcho&&!/^(non-plot|nonphysical|companion|variant)/i.test(b.plotScope||'')&&Number.isFinite(+b.year)&&Number.isFinite(+b.y)).map(b=>b.beatId)")
    check("route contains every Timeline A beat once, in order (alternate-timeline novels included)", [i for i in ids if i in set(A) and i != anchor] == expA and len(expA) == len(A), "%d of %d A beats" % (len(expA), len(A)))
    check("exactly one hop frame, and it is the divergence beat", len(hops) == 1 and ids[hops[0]] == anchor, str(hops))
    ia = [i for i, x in enumerate(r) if x["br"] == "eighth-A"]
    check("Timeline A plays as one block straight after the divergence beat", ia == list(range(ia[0], ia[-1] + 1)) and ids[ia[0] - 1] == anchor)
    check("the hop comes right after the last Timeline A beat and the trunk resumes", hops[0] == ia[-1] + 1 and all(x["br"] is None for x in r[hops[0]:]))
    check("trunk before the divergence is the shared opening only", all(x["br"] is None for x in r[:ia[0]]) and ia[0] == ids.index(anchor) + 1)
    pg.click("#btnZoomJourney"); pg.wait_for_timeout(1200)
    ins = pg.evaluate("GraphLordZoom.inspect()")
    check("Zoom opens on the branched route with one frame per route item", ins and ins["count"] == len(r), "%s frames" % (ins and ins["count"]))
    check("no JavaScript errors in doctor_08", not errs, str(errs[:2]))
    # hop back restores the cast of the divergence beat (14 Dec 2026): characters from Timeline A must not carry into the trunk
    hp = pg.evaluate("""() => { const route = GraphLordZoom.routeOf(getFilteredBeats()); const fr = GraphLordZoom.buildFrames(route, []);
        const i = route.findIndex(x => x.zoomHop); const k = fr.findIndex(f => !f.beat.zoomHop && f.beat.beatId === route[i].beatId);
        return {before: fr[i-1].actors.size, hop: fr[i].actors.size, anchor: fr[k].actors.size, same: [...fr[i].actors.keys()].sort().join('|') === [...fr[k].actors.keys()].sort().join('|'), paths: fr[i].paths.length}; }""")
    check("hop frame restores the divergence beat's cast and TARDIS state", hp["same"] and hp["hop"] == hp["anchor"] and hp["hop"] < hp["before"] and hp["paths"] == 0, str(hp))
    fb = pg.evaluate("""() => { const all = getFilteredBeats(); const r = GraphLordZoom.routeOf(all.filter(b => b.beatId !== 'VNA-61Bb')); const h = r.filter(x => x.zoomHop);
        const r2 = GraphLordZoom.routeOf(all.filter(b => b.branchId === 'eighth-A')); const r3 = GraphLordZoom.routeOf(all.filter(b => !b.branchId));
        return {n: h.length, fallback: h.length && h[0].zoomHopFallback, normalFallback: GraphLordZoom.routeOf(all).filter(x => x.zoomHop).every(x => !x.zoomHopFallback), noTrunkHops: r2.filter(x => x.zoomHop).length, trunkOnlyHops: r3.filter(x => x.zoomHop).length}; }""")
    check("divergence beat filtered out: one hop to the nearest earlier trunk beat, flagged as a fallback", fb["n"] == 1 and fb["fallback"] and fb["normalFallback"], str(fb))
    check("no trunk or no branch in the route: no hop frame and no error", fb["noTrunkHops"] == 0 and fb["trunkOnlyHops"] == 0, str(fb))
    # adaptive quality (14 Dec 2026): slow frames lower the Zoom canvas resolution and thin the 3D grid; fast frames bring them back; a failed step up sets a floor
    pf = pg.evaluate("""() => { const Z = GraphLordZoom, out = {}; Z.close(); Z.perfReset();   // no live playback or earlier slow frames mixed into the test
        const feed = (ms, n) => { for (let i = 0; i < n; i++) Z.perfSample(ms); return Z.perf().level; };
        out.start = Z.perf().level; document.dispatchEvent(new Event('visibilitychange')); Z.perfSample(5000); out.skipped = Z.perf().n; out.skipHeld = Z.perf().skip; out.ignoredGap = (feed(300, 29), Z.perf().level); Z.perfReset();
        out.slow1 = feed(60, 30); out.slow2 = feed(60, 30); out.slow3 = feed(60, 30); out.slow4 = feed(60, 30); out.cap = out.slow4;
        out.dprFloor = Z.perf().dpr >= Math.min(1, window.devicePixelRatio || 1);
        const win = (ms) => feed(ms, 30);
        const before = Z.perf().level; let windows = 0; while (Z.perf().level === before && windows < 20) { win(15); windows++; }
        out.windowsToStepUp = windows; out.afterUp = Z.perf().level; out.justUp = Z.perf().justUp;
        win(60); out.afterSlow = Z.perf().level; out.floor = Z.perf().floor;
        for (let i = 0; i < 12; i++) win(15); out.noRetry = Z.perf().level;
        feed(15, 4100); out.afterCooldown = Z.perf().level; out.floorAfter = Z.perf().floor;
        return out; }""")
    check("slow frames step quality down one level per 30 frames, to a limit of 3", pf["start"] == 0 and pf["slow1"] == 1 and pf["slow2"] == 2 and pf["slow3"] == 3 and pf["cap"] == 3, str(pf))
    check("the first frame after the tab is hidden or shown is skipped, and the canvas never drops below 1 pixel per CSS pixel", pf["skipped"] == 0 and not pf["skipHeld"] and pf["ignoredGap"] == 0 and pf["dprFloor"], str(pf))
    check("a sustained very slow machine (over 250 ms per frame) still steps down", pg.evaluate("() => { const Z = GraphLordZoom; Z.close(); Z.perfReset(); for (let i = 0; i < 30; i++) Z.perfSample(400); return Z.perf().level; }") == 1)
    check("a floor expires after 60 s of animation so quality can recover", pf["floorAfter"] == 0 and pf["afterCooldown"] < 3, str(pf))
    check("four fast checks in a row step back up; a slow window right after sets a floor that holds", pf["windowsToStepUp"] == 4 and pf["afterUp"] == 2 and pf["justUp"] and pf["afterSlow"] == 3 and pf["floor"] == 3 and pf["noRetry"] == 3, str(pf))
    pg.close()
    pg, errs = load(b, "doctor_03")
    n_main = pg.evaluate("GraphLordZoom.routeOf(getFilteredBeats()).length"); n_exp = pg.evaluate("getFilteredBeats().filter(b=>!b.branchId&&!b.isEcho&&!b.isVariant&&!/^(non-plot|nonphysical|companion|variant)/i.test(b.plotScope||'')&&Number.isFinite(+b.year)&&Number.isFinite(+b.y)&&Object.prototype.hasOwnProperty.call(GraphLordZoom.colors,b.doctor)).length")
    check("doctor_03 Zoom route unchanged (no timeline branch, no hop)", n_main == n_exp and pg.evaluate("GraphLordZoom.routeOf(getFilteredBeats()).every(b=>!b.zoomHop)"), "%d vs %d" % (n_main, n_exp))
    b.close()
print("RESULT:", "FAIL" if fails else "PASS"); sys.exit(1 if fails else 0)
