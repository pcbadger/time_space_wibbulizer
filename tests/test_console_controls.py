#!/usr/bin/env python3
"""Console controls (16 Dec 2026): foes dropdown, one labels button, line width toggle, last-control readout, debug overlay, themed lever. Earlier note, edge tabs (14 Dec 2026): the Hide Controls / Hide Telemetry buttons are gone, the debug button lives in the plot control bar,
the controls tab and telemetry tab click-toggle and drag-slide, and the plot control bar stays visible when controls are hidden.
Usage (repo root): python3 tests/test_panels.py   Needs Python Playwright with Chromium."""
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
    pg.goto("http://127.0.0.1:%d/index.html" % port); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>5000', timeout=120000); pg.wait_for_timeout(1500)
    check("foes control matches friends: labelled box, red text, same select styling", pg.evaluate("(()=>{const f=document.getElementById('foeSelect'),c=document.getElementById('companionSelect');return f.className.replace('text-red-300','X')===c.className.replace('text-emerald-300','X')&&f.parentElement.className===c.parentElement.className&&f.previousElementSibling.className.includes('text-red-300')})()"))
    check("labels is one button and the density dropdown is gone", pg.evaluate("!!document.getElementById('toggleLabels')&&!document.getElementById('labelMode')"))
    seq = []
    for _ in range(3): pg.click("#toggleLabels"); seq.append(pg.get_attribute("#toggleLabels", "data-mode"))
    check("labels cycle all, none, auto", seq == ["all", "none", "auto"], str(seq))
    seq = []
    for _ in range(3): pg.click("#lineWidthToggle"); seq.append((pg.get_attribute("#lineWidthToggle", "data-width"), pg.evaluate("state.lineWidthScale")))
    check("line width cycles thick, thin, medium", seq == [("thick", 1.8), ("thin", 0.6), ("medium", 1.0)], str(seq))
    pg.click("#btnClassDivergentTimeline"); pg.wait_for_timeout(100)
    check("readout names the control and its state", any(w in pg.text_content("#lastControl") for w in ("ON", "OFF", "HIGHLIGHT")), pg.text_content("#lastControl"))
    pg.evaluate("s=document.getElementById('spaceFocusSlider');s.value=3;s.dispatchEvent(new Event('input',{bubbles:true}))")
    check("readout follows a slider", "SPACE FOCUS" in pg.text_content("#lastControl"), pg.text_content("#lastControl"))
    check("retired controls removed", pg.locator("#spaceFocalSelect,#btnSpaceCenterLock,#btnAxisToggleXZ,#spaceAnchorSlider,#timeAnchorSlider").count() == 0)
    check("long status leaves Doctor selector fixed", pg.evaluate("""() => {
        const box = document.getElementById('lastControl'), doctors = document.getElementById('doctorControlBay');
        const before = doctors.getBoundingClientRect(), old = box.textContent;
        box.textContent = 'CONTROL: ' + 'long message '.repeat(60);
        const after = doctors.getBoundingClientRect();
        box.textContent = old;
        return before.x === after.x && before.y === after.y && box.clientHeight === 28;
    }"""))
    check("time and depth adjust independently, with 3D enabled", pg.evaluate("""() => {
        for (const [id, value] of [['timeFocusSlider', .35], ['zFocusSlider', .5]]) {
            const slider = document.getElementById(id);
            slider.value = value;
            slider.dispatchEvent(new Event('input', {bubbles:true}));
        }
        const track = document.getElementById('zFocusTrack');
        const expected = getLeverAppearance(.5, leverLengths.get(track)).knobScale;
        return state.threeDMode && state.baseTimeFocusT === .35 && state.baseZFocusT === .5
            && Number(track.style.getPropertyValue('--lever-knob-scale')) === expected;
    }"""))
    pad = pg.locator("#rotationPad")
    pad.scroll_into_view_if_needed()
    rect = pad.bounding_box()
    cx, cy = rect["x"] + rect["width"]/2, rect["y"] + rect["height"]/2
    def angles():
        return pg.evaluate("[state.threeDRotationX, state.threeDRotationY, state.threeDRotationZ]")
    def drag():
        pg.mouse.move(cx, cy)
        pg.mouse.down()
        pg.mouse.move(cx+24, cy+18, steps=3)
        pg.wait_for_function("padDrag && padDrag.x > 0 && padDrag.y > 0")
        pg.evaluate("new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => done(true))))")
    start = angles()
    drag()
    held = angles()
    check("diagonal drag turns both axes", held[0] != start[0] and held[1] != start[1])
    pg.mouse.up()
    released = angles()
    pg.wait_for_timeout(160)
    check("release stops rotation", pg.evaluate("padDrag === null") and angles() == released)
    drag()
    pg.evaluate("document.getElementById('btnResetFocus').click()")
    pg.wait_for_timeout(160)
    check("reset while held stops rotation", pg.evaluate("padDrag === null") and angles() == [0,0,0])
    pg.mouse.up()
    expected = [[1950,2050],[2000,2030],[1960,1990],[-2000,4000],[-1000,1950],[2050,5000],[-1000000,8000]]
    domains = pg.evaluate("""() => Array.from({length: 9}, () => {
        document.getElementById('btnTemporalOrbit').click();
        const {minYear,maxYear} = getDomainBounds();
        return [minYear,maxYear];
    })""")
    check("Temporal orbit cycles all seven ranges, then the full timeline, then the first again", domains == expected + [[-15000000000, 100000000000000]] + expected[:1])
    pg.evaluate("document.getElementById('btnResetFocus').click()")
    check("reset restores the full timeline", pg.evaluate("state.temporalOrbit === -1 && getDomainBounds().minYear === -15e9 && getDomainBounds().maxYear === 1e14"))
    check("reset clears both axes", pg.evaluate("state.baseTimeFocusT === 0 && state.baseZFocusT === 0 && document.getElementById('zFocusSlider').value === '0'"))
    pg.evaluate("if (state.threeDMode) document.getElementById('btn3D').click()")
    pg.click("#btnToggleDebug")
    check("debug tools drop down from the title bay button", pg.evaluate("(()=>{const d=document.getElementById('debugDrawer');return !d.classList.contains('hidden')&&document.getElementById('statusLed').parentElement.contains(d)&&getComputedStyle(d).position==='absolute'})()"))
    pg.click("#btnToggleDebug")
    for sel, word in (("#btnDoc3", "DOCTOR"), ("#btnNextStep", "NEXT")):
        pg.evaluate("document.getElementById('lastControl').textContent='LAST CONTROL: —'")
        pg.click(sel); pg.wait_for_timeout(80)
        check("readout reports " + sel, "—" not in pg.text_content("#lastControl"), pg.text_content("#lastControl"))
    pg.evaluate("document.getElementById('lastControl').textContent='LAST CONTROL: —'")
    pg.click("#themeDrumPicker"); pg.keyboard.press("ArrowDown"); pg.wait_for_timeout(150)
    check("readout reports the theme drum", "THEME" in pg.text_content("#lastControl"), pg.text_content("#lastControl"))
    pg.evaluate("document.getElementById('lastControl').textContent='LAST CONTROL: —'")
    pg.select_option("#companionSelect", index=1); pg.wait_for_timeout(80)
    check("readout reports friends select", "FRIEND" in pg.text_content("#lastControl"), pg.text_content("#lastControl"))
    pg.evaluate("document.getElementById('lastControl').textContent='LAST CONTROL: —'")
    pg.focus("#foeSelect"); pg.select_option("#foeSelect", index=1); pg.wait_for_timeout(80)
    check("readout reports foes select", "FOE" in pg.text_content("#lastControl"), pg.text_content("#lastControl"))
    pg.click("#btnToggleDebug") if pg.evaluate("document.getElementById('debugDrawer').classList.contains('hidden')") else None
    with pg.expect_file_chooser() as fc:
        pg.click("#btnLoadJson")
    fc.value.set_files(["data/doctor_03.json"]); pg.wait_for_timeout(600)
    check("Load JSON opens the picker and loads the chosen file", pg.evaluate("TIMELINE_BEATS.length") < 1000 and "LOAD JSON" in pg.text_content("#lastControl"), pg.text_content("#lastControl"))
    def drawer_closed():
        return pg.is_visible("#btnToggleDebug") and not pg.is_visible("#debugDrawer") and pg.get_attribute("#btnToggleDebug", "aria-expanded") == "false"
    check("JSON closes only the drawer", drawer_closed())
    pg.click("#btnToggleDebug")
    check("debug tools reopen after loading", pg.is_visible("#debugDrawer"))
    check("lever colours come from theme variables", pg.evaluate("(()=>{const t=[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(e){return []}}).map(r=>r.cssText).join('');return t.includes('var(--seam-accent)')&&!t.includes('#ed4e38')})()"))
    check("canvas sits inside its wrapper and the wrapper is not emptied by a stray closing tag", pg.evaluate("document.getElementById('canvasWrapper').contains(document.getElementById('telemetryCanvas'))"))
    pg.set_viewport_size({"width": 1400, "height": 900}); pg.wait_for_timeout(300)
    g = pg.evaluate("(()=>{const w=document.getElementById('canvasWrapper'),c=document.getElementById('telemetryCanvas');const cr=c.getBoundingClientRect();return [w.clientWidth,w.clientHeight,cr.width,cr.height]})()")
    check("canvas fills its wrapper (geometry, within 1px)", abs(g[0]-g[2])<=1 and abs(g[1]-g[3])<=1, str(g))
    pg.set_input_files("#cssFileInput", files=[{"name":"e.css","mimeType":"text/css","buffer":b"   "}]); pg.wait_for_timeout(200)
    check("empty CSS does not hide the debug button", pg.evaluate("document.getElementById('btnToggleDebug').hidden===false"))
    pg.set_input_files("#cssFileInput", files=[{"name":"e.css","mimeType":"text/css","buffer":b"body{}"}]); pg.wait_for_timeout(200)
    if pg.evaluate("!!document.getElementById('zoomPortraitPicker')"):
        pg.set_input_files("#zoomPortraitPicker", files=[{"name":"Jamie.png","mimeType":"image/png","buffer":b"not an image"}]); pg.wait_for_timeout(500)
        check("corrupt portrait batch does not hide the debug button", pg.evaluate("document.getElementById('btnToggleDebug').hidden===false"))
        pg.click("#btnToggleDebug")
        import base64
        good = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
        pg.set_input_files("#zoomPortraitPicker", files=[{"name":"Jamie.png","mimeType":"image/png","buffer":good}]); pg.wait_for_timeout(800)
        check("a good portrait closes only the drawer", drawer_closed())
    pg.click("#btnToggleDebug")
    pg.set_input_files("#cssFileInput", files=[{"name":"e.css","mimeType":"text/css","buffer":b"body{}"}]); pg.wait_for_timeout(200)
    check("CSS closes only the drawer", drawer_closed())
    check("no JavaScript errors", not errs, str(errs[:3]))
    b.close()
print("RESULT:", "FAIL" if fails else "PASS"); sys.exit(1 if fails else 0)
