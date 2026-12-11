#!/usr/bin/env python3
"""Minimal browser test: does the Graph Lord app load a dataset and draw trajectory lines?

Usage (from the repo root):
    python3 tools/test_graph.py                 # tests data/test.json via index.html?data=test
    python3 tools/test_graph.py --data test     # same, name of a file in data/ without .json
    python3 tools/test_graph.py --screenshot out.png

Needs Python Playwright with Chromium (pip install playwright; playwright install chromium).
It starts its own local web server, so nothing else has to be running. Exit code 0 = pass.

Checks:
  1. the page loads with no JavaScript errors
  2. the dataset loads: plotted beat count equals the beats in the JSON minus non-plot rows
  3. non-plot rows are held back, not drawn
  4. the canvas draws trajectory lines: line segments and strokes are issued, at least one per beat pair
  5. the canvas is not blank (many distinct pixel colours)
  6. the 1st Doctor filter keeps every beat (including the Soul variant row) and the Audio switch removes audio beats
"""
import argparse, functools, http.server, json, os, re, socketserver, sys, threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NONPLOT = re.compile(r"^(non-plot|nonphysical)", re.I)

COUNTER_JS = """
(() => {
  window.__draw = { stroke: 0, lineTo: 0, bezier: 0, moveTo: 0 };
  const P = CanvasRenderingContext2D.prototype;
  for (const [name, key] of [["stroke","stroke"],["lineTo","lineTo"],["bezierCurveTo","bezier"],["moveTo","moveTo"]]) {
    const orig = P[name];
    P[name] = function (...a) { window.__draw[key]++; return orig.apply(this, a); };
  }
})();
"""


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k):
            pass
    handler = functools.partial(Quiet, directory=ROOT)
    srv = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="test")
    ap.add_argument("--screenshot", default=None)
    args = ap.parse_args()

    beats = json.load(open(os.path.join(ROOT, "data", f"{args.data}.json"), encoding="utf-8"))["beats"]
    expected_plotted = sum(1 for b in beats if not NONPLOT.match(b.get("plotScope") or ""))
    expected_nonplot = len(beats) - expected_plotted
    expected_audio = sum(1 for b in beats if not NONPLOT.match(b.get("plotScope") or "") and b.get("category") == "audio")

    from playwright.sync_api import sync_playwright
    srv = serve()
    port = srv.server_address[1]
    results, errors = [], []

    def check(name, ok, detail=""):
        results.append(ok)
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1600, "height": 1000})
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.add_init_script(COUNTER_JS)
        page.goto(f"http://127.0.0.1:{port}/index.html?data={args.data}", wait_until="load")
        try:
            page.wait_for_function(f"TIMELINE_BEATS.length === {expected_plotted}", timeout=20000)
        except Exception:
            pass
        page.wait_for_timeout(1500)

        check("no JavaScript errors", not errors, "; ".join(errors[:3]))
        plotted = page.evaluate("TIMELINE_BEATS.length")
        nonplot = page.evaluate("typeof NON_PLOT_BEATS === 'undefined' ? -1 : NON_PLOT_BEATS.length")
        check("dataset loaded and plotted", plotted == expected_plotted, f"plotted {plotted}, expected {expected_plotted} of {len(beats)} beats")
        check("non-plot rows held back", nonplot == expected_nonplot, f"{nonplot}, expected {expected_nonplot}")

        page.evaluate("window.__draw.stroke = window.__draw.lineTo = window.__draw.bezier = window.__draw.moveTo = 0")
        page.evaluate("resizeAndRender()")
        page.wait_for_timeout(500)
        d = page.evaluate("window.__draw")
        segs = d["lineTo"] + d["bezier"]
        check("trajectory lines drawn", segs >= expected_plotted - 1 and d["stroke"] > 0, f"{segs} line segments, {d['stroke']} strokes in one render")

        colours = page.evaluate("""() => {
            const c = document.getElementById('telemetryCanvas');
            const ctx = c.getContext('2d');
            const w = c.width, h = c.height;
            const img = ctx.getImageData(0, 0, w, h).data;
            const seen = new Set();
            for (let i = 0; i < img.length; i += 4 * 37) seen.add((img[i] >> 4) + ',' + (img[i+1] >> 4) + ',' + (img[i+2] >> 4));
            return { w, h, colours: seen.size };
        }""")
        check("canvas is not blank", colours["w"] > 100 and colours["colours"] > 20, f"{colours['w']}x{colours['h']}, {colours['colours']} distinct colours sampled")

        page.click("#btnDoc1")
        page.wait_for_timeout(300)
        n1 = page.evaluate("getFilteredBeats().length")
        check("1st Doctor filter keeps all plotted beats", n1 == expected_plotted, f"{n1} of {expected_plotted}")

        page.click("#btnCatAudio")  # on -> highlight
        page.click("#btnCatAudio")  # highlight -> off
        page.wait_for_timeout(300)
        n2 = page.evaluate("getFilteredBeats().length")
        check("Audio switch off removes audio beats", n2 == expected_plotted - expected_audio, f"{n2}, expected {expected_plotted - expected_audio}")

        if args.screenshot:
            page.screenshot(path=args.screenshot)
            print(f"screenshot: {args.screenshot}")
        browser.close()
    srv.shutdown()
    ok = all(results)
    print("\nRESULT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
