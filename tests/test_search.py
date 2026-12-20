#!/usr/bin/env python3
"""Search box (14 Dec 2026): suggestions by group, choosing one highlights every matching node and dims the rest, stepping through matches, clearing.
Usage (repo root): python3 tests/test_search.py   Needs Python Playwright with Chromium. Exit code 0 = pass."""
import functools, http.server, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); H.log_message = lambda *a, **k: None
srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else ""))
    if not ok: fails.append(name)
STAND_IN = """document.addEventListener('DOMContentLoaded',()=>{if(typeof tailwind==='undefined'){const s=document.createElement('style');s.textContent='.w-full{width:100%}.h-full{height:100%}.block{display:block}.relative{position:relative}.overflow-hidden{overflow:hidden}#canvasWrapper{height:700px;width:1200px}#telemetryCanvas{width:100%;height:100%;display:block}';document.head.appendChild(s)}});"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1600, "height": 1000}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.add_init_script(STAND_IN)
    pg.goto("http://127.0.0.1:%d/index.html" % port); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>5000', timeout=120000); pg.wait_for_timeout(1500)
    def sug(q): return pg.evaluate("q=>GraphLordSearch.suggest(q).map(s=>({g:s.g,label:s.label,count:s.count}))", q)
    def ids(g, label): return pg.evaluate("([g,l])=>{const s=GraphLordSearch.suggest(l).find(x=>x.g===g&&x.label===l);return s?[...s.ids]:[]}", [g, label])
    check("fewer than 2 characters gives no suggestions", sug("a") == [])
    s = sug("cardiff"); gs = {x["g"] for x in s}
    check("a place name offers Places and a text match", "place" in gs and "text" in gs, str(s[:4]))
    s = sug("sarah jane"); check("a person name offers People", any(x["g"] == "person" for x in s), str([x for x in s if x["g"] == "person"][:3]))
    s = sug("pyramids of mars"); check("a story title offers Story titles", any(x["g"] == "story" and "pyramids of mars" in x["label"].lower() for x in s))
    s = sug("daleks"); check("a monster offers Monsters", any(x["g"] == "monster" and x["label"] == "Daleks" for x in s), str([x for x in s if x["g"] == "monster"][:2]))
    check("an exact name puts its group first (daleks: Monsters; skaro: Places)", sug("daleks")[0]["g"] == "monster" and sug("skaro")[0]["g"] == "place", str((sug("daleks")[0], sug("skaro")[0])))
    check("a trailing qualifier does not split a name (Cardiff counts Cardiff (1960))", next(x for x in sug("cardiff") if x["g"] == "place" and x["label"] == "Cardiff")["count"] > 38)
    s = sug("1997"); check("a year offers Dates", any(x["g"] == "date" for x in s), str([x for x in s if x["g"] == "date"][:2]))
    s = sug("1990-2000"); check("a year range offers a range match", s and s[0]["label"] == "Years 1990 to 2000" and s[0]["count"] > 10, str(s[:1]))
    # type, pick with the keyboard, check highlight
    pg.fill("#searchInput", "pyramids of mars"); pg.wait_for_timeout(200)
    check("the list opens with options", pg.evaluate("!document.getElementById('searchList').hidden && document.querySelectorAll('#searchList [role=option]').length>0"))
    pg.keyboard.press("Enter"); pg.wait_for_timeout(500)
    st = pg.evaluate("GraphLordSearch.state()")
    check("choosing a story highlights all its beats", st["ids"] and len(st["ids"]) >= 2 and st["shown"] >= 1, str(st["label"]) + " %d" % len(st["ids"]))
    r = pg.evaluate("""()=>{resizeAndRender();const set=new Set(state.searchIds);const drawn=Array.from({length:fastOverview.n},(_,k)=>fastOverview.ref[k].beatId);const matchesDrawn=drawn.filter(id=>set.has(id)).length;return {n:fastOverview.n,hl:fastOverview.searchDrawn,allMatch:fastOverview.searchDrawn<=matchesDrawn,matchesDrawn}}""")
    check("every drawn match is ringed (and nothing else)", r["allMatch"] and r["hl"] == r["matchesDrawn"] and r["hl"] > 0 and r["hl"] < r["n"], str(r))
    check("count and step buttons appear", pg.evaluate("!document.getElementById('searchCount').hidden && !document.getElementById('searchNext').hidden && !document.getElementById('searchClear').hidden"))
    before = pg.evaluate("state.selectedBeatId"); pg.click("#searchNext"); pg.wait_for_timeout(300)
    after = pg.evaluate("state.selectedBeatId"); check("next steps to a matching beat", pg.evaluate("a=>state.searchIds.has(a)", after), "%s -> %s" % (before, after))
    seen = set()
    for _ in range(10):
        pg.click("#searchNext"); pg.wait_for_timeout(120); seen.add(pg.evaluate("state.selectedBeatId"))
    check("stepping visits only matches and cycles", all(pg.evaluate("a=>state.searchIds.has(a)", x) for x in seen) and len(seen) >= 2, str(sorted(seen))[:80])
    # place search: every match really mentions it
    pg.fill("#searchInput", "cardiff"); pg.wait_for_timeout(200)
    pg.evaluate("GraphLordSearch.choose(GraphLordSearch.suggest('cardiff').find(s=>s.g==='place'))"); pg.wait_for_timeout(300)
    ok = pg.evaluate("""()=>{const ids=state.searchIds;const bad=TIMELINE_BEATS.filter(b=>ids.has(b.beatId)&&!(b.location||'').toLowerCase().includes('cardiff'));return {n:ids.size,bad:bad.length}}""")
    check("a place search selects only beats at that place", ok["n"] > 3 and ok["bad"] == 0, str(ok))
    # a date range
    pg.evaluate("GraphLordSearch.choose(GraphLordSearch.suggest('1990-2000')[0])"); pg.wait_for_timeout(300)
    ok = pg.evaluate("()=>{const ids=state.searchIds;const bad=TIMELINE_BEATS.filter(b=>ids.has(b.beatId)&&!(b.year>=1990&&b.year<=2000));const miss=TIMELINE_BEATS.filter(b=>b.year>=1990&&b.year<=2000&&!ids.has(b.beatId));return {n:ids.size,bad:bad.length,miss:miss.length}}")
    check("a year range selects exactly the beats in that range", ok["n"] > 10 and ok["bad"] == 0 and ok["miss"] == 0, str(ok))
    # notes text
    pg.evaluate("GraphLordSearch.choose(GraphLordSearch.suggest('ice warrior').find(s=>s.g==='text'))"); pg.wait_for_timeout(300)
    check("a text search finds beats from their notes", pg.evaluate("state.searchIds.size") > 5)
    # clear
    pg.click("#searchClear"); pg.wait_for_timeout(300)
    r = pg.evaluate("({ids:state.searchIds,hl:(resizeAndRender(),fastOverview.searchDrawn),n:0,val:document.getElementById('searchInput').value,btn:document.getElementById('searchClear').hidden})")
    check("clear removes every search ring and hides the controls", r["ids"] is None and r["hl"] == 0 and r["val"] == "" and r["btn"], str(r))
    pg.fill("#searchInput", "zzzzqq"); pg.wait_for_timeout(200)
    check("no match shows a message and selects nothing", pg.evaluate("document.getElementById('searchList').textContent.includes('Nothing matches') && state.searchIds===null"))
    pg.keyboard.press("Escape"); pg.keyboard.press("Escape")
    check("no JavaScript errors", not errs, str(errs[:2]))
    b.close()
print("RESULT:", "FAIL" if fails else "PASS"); sys.exit(1 if fails else 0)
