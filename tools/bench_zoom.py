#!/usr/bin/env python3
"""Zoom performance benchmark (14 Dec 2026): run it on a machine with a real GPU and a normal Chrome, then send the printed lines to Clive or Chas.
Usage (repo root): python3 tools/bench_zoom.py [data]    data = a file name in data/ without .json (default: all Doctors).
Needs Python Playwright. Pass --headed to see the window. Add --dpr 2 to test a high-density screen, and --3d to play with 3D on.
If the Tailwind script cannot load (a sandbox with no outside network) the script injects a few equivalent rules, because without them the main canvas grows and redraws in a loop and the numbers are meaningless (see the build guide, "Zoom performance"). Reports route length, route build and frame build time (JavaScript), time to open Zoom,
frames per second during 8 seconds of playback, and the share of time spent in JavaScript (CPU profile) against everything else (drawing and compositing)."""
import functools, http.server, json, os, socketserver, sys, threading, time, collections
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); H.log_message = lambda *a, **k: None
srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
argv = [a for i, a in enumerate(sys.argv[1:]) if not a.startswith("--") and not (i > 0 and sys.argv[i] == "--dpr")]; data = argv[0] if argv else ""
with sync_playwright() as p:
    b = p.chromium.launch(headless="--headed" not in sys.argv)
    dpr = float(sys.argv[sys.argv.index("--dpr") + 1]) if "--dpr" in sys.argv else 1
    pg = b.new_context(viewport={"width": 1900, "height": 1000}, device_scale_factor=dpr).new_page()
    pg.add_init_script("""document.addEventListener('DOMContentLoaded',()=>{if(typeof tailwind==='undefined'){const s=document.createElement('style');s.textContent='.w-full{width:100%}.h-full{height:100%}.block{display:block}.relative{position:relative}.overflow-hidden{overflow:hidden}#canvasWrapper{height:900px;width:1800px}#telemetryCanvas{width:100%;height:100%;display:block}';document.head.appendChild(s);window.__cssStandIn=true}});""")
    pg.goto("http://127.0.0.1:%d/index.html%s" % (port, "?data=" + data if data else ""))
    pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>50', timeout=120000); pg.wait_for_timeout(2000)
    r = pg.evaluate("""()=>{const t=performance.now();const route=GraphLordZoom.routeOf(getFilteredBeats());const t1=performance.now();const fr=GraphLordZoom.buildFrames(route,[]);const t2=performance.now();
        return {beats:TIMELINE_BEATS.length,route_frames:route.length,route_build_ms:Math.round(t1-t),frame_build_ms:Math.round(t2-t1),max_characters_on_a_frame:Math.max(...fr.map(f=>f.actors.size))}}""")
    c = pg.context.new_cdp_session(pg); c.send("Profiler.enable"); c.send("Profiler.setSamplingInterval", {"interval": 500}); c.send("Profiler.start")
    t = time.time(); pg.click("#btnZoomJourney"); pg.wait_for_function("GraphLordZoom.inspect()!==null", timeout=120000); r["open_s"] = round(time.time() - t, 1)
    if "--3d" in sys.argv: pg.evaluate("document.getElementById('btn3D').click()"); pg.wait_for_timeout(1500)
    pg.evaluate("window.__f=0;(function l(){window.__f++;requestAnimationFrame(l)})()"); pg.wait_for_timeout(8000)
    r["stylesheet_stand_in_used"] = bool(pg.evaluate("!!window.__cssStandIn")); r["device_pixel_ratio"] = dpr; r["three_d"] = "--3d" in sys.argv
    r["adaptive_quality_level_at_end"] = pg.evaluate("GraphLordZoom.perf().level"); r["playback_fps"] = round(pg.evaluate("window.__f") / 8, 1)
    prof = c.send("Profiler.stop")["profile"]; nodes = {n["id"]: n for n in prof["nodes"]}; tot = js = 0
    for sid, d in zip(prof["samples"], prof["timeDeltas"]):
        fn = nodes[sid]["callFrame"]["functionName"]; tot += d
        if fn not in ("(program)", "(idle)", "(garbage collector)", "(root)"): js += d
    r["javascript_share_percent"] = round(100 * js / max(tot, 1), 1)
    print(json.dumps(r, indent=1)); b.close()
