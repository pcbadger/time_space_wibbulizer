#!/usr/bin/env python3
"""Minimal browser test: does the Graph Lord app load a dataset and draw trajectory lines?

Usage (from the repo root):
    python3 tests/test_graph.py                 # tests data/doctor_01.json via index.html?data=doctor_01
    python3 tests/test_graph.py --data doctor_01  # same, name of a file in data/ without .json
    python3 tests/test_graph.py --screenshot out.png

Needs Python Playwright with Chromium (pip install playwright; playwright install chromium).
It starts its own local web server, so nothing else has to be running. Exit code 0 = pass.

Checks:
  1. the page loads with no JavaScript errors
  2. the dataset loads: plotted beat count equals the beats in the JSON minus non-plot rows
  3. non-plot rows are held back, not drawn
  4. the canvas draws trajectory lines: line segments and strokes are issued, at least one per beat pair
  5. the canvas is not blank (many distinct pixel colours)
  6. the 1st Doctor filter keeps every beat (including the Soul variant row) and the Audio switch removes audio beats
  7. a blank cast stays blank (shown as unknown, never turned into Solo) and every y is used as stored
  8. the trajectory segments the app builds match an independent routing of the JSON, never touch non-plot rows,
     and never join one branch to another (checked with all beats, then with variants switched off)
  9. friends and foes reach the app unchanged and show in the inspector; the Short Story and Mini Episode buttons filter
     their own categories; legacy "short" stays a screen mini episode, ship/summons become space/scoop, and a blank
     transit shows as UNKNOWN
 10. with every category off no trajectory is built; a missing or invalid ?data= shows a visible DATA ERROR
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


def expected_segments(beats, hide_variants=False, hide_ids=()):
    """Independent re-implementation of the routing rules in the app (index.html, trajectory routing)."""
    def is_variant(b):
        return "variant" in (b.get("flags") or []) or b.get("plotScope") == "variant"
    plotted = [b for b in beats if not NONPLOT.match(b.get("plotScope") or "") and not (hide_variants and is_variant(b)) and b["id"] not in hide_ids]
    segs, last_main, last_branch, seen = [], None, {}, {}
    for b in plotted:
        seen[b["id"]] = b
        prev = None
        if b.get("branchId"):
            if b["branchId"] in last_branch:
                prev = last_branch[b["branchId"]]
            elif b.get("branchFromId") and b["branchFromId"] in seen:
                prev = seen[b["branchFromId"]]
            else:
                prev = last_main
            last_branch[b["branchId"]] = b
        elif last_main is not None:
            prev = last_main
        if prev is not None:
            segs.append((prev["id"], b["id"]))
        if not is_variant(b) and "echo" not in (b.get("flags") or []) and not b.get("branchId"):
            last_main = b
    return segs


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
    ap.add_argument("--data", default="doctor_01")
    ap.add_argument("--screenshot", default=None)
    args = ap.parse_args()

    beats = json.load(open(os.path.join(ROOT, "data", f"{args.data}.json"), encoding="utf-8"))["beats"]
    for b in beats:  # empty values are left out of the JSON; a missing field means blank
        for k in ("transit", "companions", "friends", "foes", "plotScope", "branchId", "branchFromId", "event", "note"):
            b.setdefault(k, None if k.startswith("branch") else "")
        b.setdefault("flags", [])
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
        # Keep the canvas a sensible size even when the Tailwind CDN is unreachable (unstyled pages make it very tall and slow).
        page.add_style_tag(content="#telemetryCanvas { height: 900px !important; }")
        page.evaluate("resizeAndRender()")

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

        page.click("#btnIncarnationAll"); page.click("#btnIncarnationAll"); page.click("#btnDoc1")   # NONE, then the 1st Doctor alone
        page.wait_for_timeout(300)
        n1 = page.evaluate("getFilteredBeats().length")
        def set_cat(key, btn, mode):
            for _ in range(3):
                if page.evaluate(f"state.catModes['{key}']") == mode:
                    return
                page.click(btn)
            raise RuntimeError(f"could not set {key} to {mode}")

        def set_class(key, btn, mode):
            for _ in range(3):
                if page.evaluate(f"state.classModes['{key}']") == mode:
                    return
                page.click(btn)
            raise RuntimeError(f"could not set class {key} to {mode}")

        check("1st Doctor filter keeps all plotted beats", n1 == expected_plotted, f"{n1} of {expected_plotted}")

        set_cat("audio", "#btnCatAudio", "off")
        page.wait_for_timeout(300)
        n2 = page.evaluate("getFilteredBeats().length")
        check("Audio switch off removes audio beats", n2 == expected_plotted - expected_audio, f"{n2}, expected {expected_plotted - expected_audio}")
        set_cat("audio", "#btnCatAudio", "on")

        # 7. blank cast and y fidelity, all beats (plotted and held back)
        norm = page.evaluate("[...TIMELINE_BEATS, ...NON_PLOT_BEATS].map(b => ({ id: b.beatId, companions: b.companions, castUnknown: b.castUnknown, y: b.y }))")
        by_id = {n["id"]: n for n in norm}
        blank_ok = all(
            (by_id[b["id"]]["companions"] == b["companions"]) and (bool(by_id[b["id"]]["castUnknown"]) == (not b["companions"] and not b.get("friends") and not b.get("foes")))
            for b in beats
        )
        n_blank = sum(1 for b in beats if not b["companions"])
        solo_new = [b["id"] for b in beats if by_id[b["id"]]["companions"].lower() == "solo" and (b["companions"] or "").lower() != "solo"]
        check("blank cast stays blank, no accidental Solo", len(by_id) == len(beats) and blank_ok and not solo_new, f"{n_blank} blank legacy casts of {len(beats)} ({sum(1 for b in beats if not b['companions'] and not b.get('friends') and not b.get('foes'))} fully unknown); accidental Solo: {solo_new[:3]}")
        bad_y = [b["id"] for b in beats if abs(by_id[b["id"]]["y"] - b["y"]) > 1e-9]
        check("y used as stored for every beat", len(bad_y) == 0, f"{len(beats) - len(bad_y)} of {len(beats)} match; first mismatches {bad_y[:3]}")

        # friends / foes
        ff = page.evaluate("[...TIMELINE_BEATS, ...NON_PLOT_BEATS].map(b => ({ id: b.beatId, friends: b.friends, foes: b.foes, transit: b.transit, cat: b.category }))")
        ffm = {x["id"]: x for x in ff}
        ff_bad = [b["id"] for b in beats if ffm[b["id"]]["friends"] != (b.get("friends") or "") or ffm[b["id"]]["foes"] != (b.get("foes") or "")]
        check("friends and foes carried unchanged for every beat", not ff_bad, f"{sum(1 for b in beats if b.get('friends'))} with friends, {sum(1 for b in beats if b.get('foes'))} with foes; mismatches {ff_bad[:3]}")
        foe_beat = next(b for b in beats if b.get("foes") and not NONPLOT.match(b.get("plotScope") or ""))
        page.evaluate(f"updateInspector(TIMELINE_BEATS.find(b => b.beatId === {json.dumps(foe_beat['id'])}))")
        foes_txt = page.evaluate("document.getElementById('insFoes').textContent")
        foes_vis = page.evaluate("!document.getElementById('insFoesRow').classList.contains('hidden')")
        check("inspector shows friends and foes", foes_vis and foe_beat["foes"] in foes_txt and page.evaluate("document.getElementById('insCrewLabel').textContent") == "Friends:", f"{foe_beat['id']}: foes '{foes_txt}'")

        eddy = next(b for b in beats if b["id"] == "MD-1-S10")
        page.evaluate("updateInspector(TIMELINE_BEATS.find(b => b.beatId === 'MD-1-S10'))")
        check("Three Doctors time eddy shows Solo (owner ruling)", eddy["friends"] == "Solo" and page.evaluate("document.getElementById('insCompanions').textContent") == "Solo", f"friends {eddy['friends']!r}")

        # categories
        n_short = sum(1 for b in beats if b["category"] == "short" and not NONPLOT.match(b.get("plotScope") or ""))
        check("Mini Episode button exists", page.evaluate("!!document.getElementById('btnCatMini') && state.catModes.mini === 'on'"))
        set_cat("short", "#btnCatShort", "off")
        n_noshort = page.evaluate("getFilteredBeats().length")
        check("Short Story switch removes exactly the short stories", n_noshort == expected_plotted - n_short and n_short > 0, f"{n_short} short stories")
        set_cat("short", "#btnCatShort", "on")
        legacy = page.evaluate("""() => ({
            shortLegacy: normalizeImportedBeat({ id: 'x', category: 'short', doctor: '4th Doctor' }, 0).category,
            shortConformed: normalizeImportedBeat({ id: 'x', category: 'short', doctor: '1st Doctor', conformedDataset: true, plotScope: 'main' }, 0).category,
            miniStays: normalizeImportedBeat({ id: 'x', category: 'mini', doctor: '1st Doctor' }, 0).category,
            ship: normalizeImportedBeat({ id: 'x', transit: 'ship' }, 0).transit,
            summons: normalizeImportedBeat({ id: 'x', transit: 'summons' }, 0).transit,
            blankLegacy: normalizeImportedBeat({ id: 'x', transit: '' }, 0).transit,
            blankConformed: normalizeImportedBeat({ id: 'x', transit: '', conformedDataset: true, plotScope: 'main' }, 0).transit })""")
        check("legacy category and transit values map as the guide says", legacy == {"shortLegacy": "mini", "shortConformed": "short", "miniStays": "mini", "ship": "space", "summons": "scoop", "blankLegacy": "vortex", "blankConformed": ""}, str(legacy))
        blank_t = next((b for b in beats if not b["transit"] and not NONPLOT.match(b.get("plotScope") or "")), None)
        if blank_t:
            page.evaluate(f"updateInspector(TIMELINE_BEATS.find(b => b.beatId === {json.dumps(blank_t['id'])}))")
            check("blank transit shows as UNKNOWN", "UNKNOWN" in page.evaluate("document.getElementById('insTransit').textContent"), blank_t["id"])
        check("transit values in the app match the JSON (after ship/summons mapping)", all(ffm[b["id"]]["transit"] == ({"ship": "space", "summons": "scoop"}.get(b["transit"], b["transit"])) for b in beats))

        # 8. trajectories
        ids_nonplot = {b["id"] for b in beats if NONPLOT.match(b.get("plotScope") or "")}
        def trajectory_checks(label, hide_variants, hide_ids=()):
            page.evaluate("resizeAndRender()")
            page.wait_for_timeout(400)
            got = [tuple(x) for x in page.evaluate("(resizeAndRender(), Array.from({ length: fastOverview.S }, (_, s) => [fastOverview.ref[fastOverview.segFrom[s]].beatId, fastOverview.ref[fastOverview.segTo[s]].beatId]))")]
            exp = expected_segments(beats, hide_variants, hide_ids)
            check(f"{label}: trajectory segments match independent routing", got == exp, f"{len(got)} built, {len(exp)} expected")
            check(f"{label}: no trajectory touches a non-plot row", not any(a in ids_nonplot or b in ids_nonplot for a, b in got))
            info = {b["id"]: b for b in beats}
            unrelated = [(a, b) for a, b in got if info[b].get("branchId") and info[a].get("branchId") and info[a]["branchId"] != info[b]["branchId"]]
            check(f"{label}: no segment joins two different branches", not unrelated, str(unrelated[:2]))
            return got
        got_all = trajectory_checks("all beats", False)
        check("trajectory segments drawn on the canvas", d["lineTo"] + d["bezier"] >= len(got_all), f"{d['lineTo'] + d['bezier']} segments for {len(got_all)} trajectories")

        # the variants button is gone (The Dude, 20 Dec 2026): variants are a subset of divergent-timeline stories, so DIV off hides them too
        div_on_page = set(page.evaluate("TIMELINE_BEATS.filter(b => b.classes && b.classes.divergentTimeline === true).map(b => b.beatId)"))
        set_class("divergentTimeline", "#btnClassDivergentTimeline", "off")
        page.wait_for_timeout(300)
        shown = page.evaluate("getFilteredBeats().map(b => b.beatId)")
        check("the variants button no longer exists", page.locator("#btnVariants").count() == 0)
        check("divergent-timeline off hides every divergent beat on the page", div_on_page and not (set(shown) & div_on_page), f"{len(div_on_page)} divergent beats, {len(shown)} beats shown")
        got_nv = trajectory_checks("divergent off", False, div_on_page)
        check("divergent off: no trajectory touches a divergent beat", not any(a in div_on_page or b in div_on_page for a, b in got_nv))

        # 9. nothing selected -> no trajectories; bad ?data= is visible
        for key, btn in (("tv", "#btnCatTv"), ("novel", "#btnCatNovel"), ("audio", "#btnCatAudio"), ("comic", "#btnCatComic"), ("game", "#btnCatGame"), ("short", "#btnCatShort"), ("untelevised", "#btnCatUntelevised"), ("stage", "#btnCatStage")):
            set_cat(key, btn, "off")
        page.evaluate("resizeAndRender()")
        page.wait_for_timeout(300)
        check("all categories off: no trajectories", page.evaluate("(resizeAndRender(), fastOverview.S)") == 0)

        for q, what in (("nope", "missing file"), ("..%2Fx", "invalid name")):
            pg2 = browser.new_page()
            pg2.goto(f"http://127.0.0.1:{port}/index.html?data={q}", wait_until="load")
            pg2.wait_for_timeout(1500)
            txt = pg2.evaluate("document.getElementById('subtitleEra').textContent")
            check(f"?data= {what} shows a visible error", txt.startswith("DATA ERROR"), txt[:70])
            pg2.close()

        if args.data == "doctor_01":
            # Default page load (no ?data=) reads all production files: the First Doctor beats must keep conformed behaviour.
            pg3 = browser.new_page(viewport={"width": 1600, "height": 1000})
            pg3.goto(f"http://127.0.0.1:{port}/index.html", wait_until="load")
            pg3.wait_for_function("TIMELINE_BEATS.length > 1000", timeout=30000)
            ids = [b["id"] for b in beats]
            first = pg3.evaluate("ids => TIMELINE_BEATS.filter(b => ids.includes(b.beatId) && b.series === '1st Doctor').map(b => ({id: b.beatId, y: b.y, cat: b.category, unk: b.castUnknown, comp: b.companions}))", ids)
            want = {b["id"]: b for b in beats if not NONPLOT.match(b.get("plotScope") or "")}
            y_bad = [x["id"] for x in first if abs(x["y"] - want[x["id"]]["y"]) > 1e-9]
            short_bad = [x["id"] for x in first if (want[x["id"]]["category"] == "short") != (x["cat"] == "short")]
            solo_bad = [x["id"] for x in first if x["comp"].lower() == "solo"]
            check("default load keeps First Doctor data conformed (y, short, cast)", len(first) == len(want) and not y_bad and not short_bad and not solo_bad,
                  f"{len(first)} of {len(want)} conformed; y off {len(y_bad)}, short off {len(short_bad)}, legacy Solo {len(solo_bad)}")
            pg3.close()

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
