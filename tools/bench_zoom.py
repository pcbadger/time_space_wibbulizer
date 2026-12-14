#!/usr/bin/env python3
"""Zoom performance benchmark (14 Dec 2026): run it on a machine with a real GPU and a normal Chrome, then send the printed lines to Clive or Chas.
Usage (repo root): python3 tools/bench_zoom.py [data]    data = a file name in data/ without .json (default: all Doctors).
Needs Python Playwright. Pass --headed to see the window. Reports route length, route build and frame build time (JavaScript), time to open Zoom,
frames per second during 8 seconds of playback, and the share of time spent in JavaScript (CPU profile) against everything else (drawing and compositing)."""
import functools, http.server, json, os, socketserver, sys, threading, time, collections
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); H.log_message = lambda *a, **k: None
srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
args = [a for a in sys.argv[1:] if not a.startswith("--")]; data = args[0] if args else ""
with sync_playwright() as p:
    b = p.chromium.launch(headless="--headed" not in sys.argv)
    pg = b.new_page(viewport={"width": 1600, "height": 1000})
    pg.goto("http://127.0.0.1:%d/index.html%s" % (port, "?data=" + data if data else ""))
    pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>50', timeout=120000); pg.wait_for_timeout(2000)
    r = pg.evaluate("""()=>{const t=performance.now();const route=GraphLordZoom.routeOf(getFilteredBeats());const t1=performance.now();const fr=GraphLordZoom.buildFrames(route,[]);const t2=performance.now();
        return {beats:TIMELINE_BEATS.length,route_frames:route.length,route_build_ms:Math.round(t1-t),frame_build_ms:Math.round(t2-t1),max_characters_on_a_frame:Math.max(...fr.map(f=>f.actors.size))}}""")
    c = pg.context.new_cdp_session(pg); c.send("Profiler.enable"); c.send("Profiler.setSamplingInterval", {"interval": 500}); c.send("Profiler.start")
    t = time.time(); pg.click("#btnZoomJourney"); pg.wait_for_function("GraphLordZoom.inspect()!==null", timeout=120000); r["open_s"] = round(time.time() - t, 1)
    pg.evaluate("window.__f=0;(function l(){window.__f++;requestAnimationFrame(l)})()"); pg.wait_for_timeout(8000)
    r["playback_fps"] = round(pg.evaluate("window.__f") / 8, 1)
    prof = c.send("Profiler.stop")["profile"]; nodes = {n["id"]: n for n in prof["nodes"]}; tot = js = 0
    for sid, d in zip(prof["samples"], prof["timeDeltas"]):
        fn = nodes[sid]["callFrame"]["functionName"]; tot += d
        if fn not in ("(program)", "(idle)", "(garbage collector)", "(root)"): js += d
    r["javascript_share_percent"] = round(100 * js / max(tot, 1), 1)
    print(json.dumps(r, indent=1)); b.close()
