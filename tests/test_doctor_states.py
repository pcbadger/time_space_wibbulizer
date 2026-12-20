#!/usr/bin/env python3
"""Doctor buttons (20 Dec 2026): each Doctor button is visible (default), highlighted or off; the ALL button is ALL, ANY or NONE (default ALL);
the first Doctor click moves ALL (or NONE) to ANY; the variants menu keeps the Canon / All / variant choice for the 9th, 10th, 13th and 14th;
the first plot button is gone. Usage (repo root): python3 tests/test_doctor_states.py   Needs Python Playwright with Chromium."""
import functools, http.server, os, re, socketserver, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); H.log_message = lambda *a, **k: None
srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else ""))
    if not ok: fails.append(name)
src = open(os.path.join(ROOT, "tests", "test_panels.py")).read()
STAND_IN = re.search(r'STAND_IN = (""".*?""")', src, re.S).group(1)[3:-3]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1600, "height": 1000}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.add_init_script(STAND_IN)
    pg.goto("http://127.0.0.1:%d/index.html" % port); pg.wait_for_function('typeof TIMELINE_BEATS!=="undefined" && TIMELINE_BEATS.length>5000', timeout=120000); pg.wait_for_timeout(1500)
    n = lambda: pg.evaluate("getFilteredBeats().length")
    mode = lambda: pg.evaluate("state.doctorMode")
    label = lambda: pg.inner_text("#btnIncarnationAll").strip()
    st = lambda key: pg.evaluate("k => state.doctorStates[k] || 'visible'", key)
    hl = lambda: pg.evaluate("getFilteredBeats().filter(isBeatHighlighted).length")
    check("the closed variants menu cannot block clicks", pg.evaluate("getComputedStyle(document.getElementById('docVariantMenu')).display") == "none")
    check("the first plot button is gone, the pin plot button stays", pg.evaluate("!document.getElementById('btnPlayTour') && !document.getElementById('btnPlayTourCompact') && !!document.getElementById('btnPlayTourStatic')"))
    total = n()
    check("default is ALL, every Doctor visible, every beat plotted", mode() == "all" and label() == "ALL" and total > 5000 and pg.evaluate("[...document.querySelectorAll('#doctorControlBay [id^=btnDoc]')].filter((e) => e.id !== 'btnDocVariants').every((e) => e.getAttribute('aria-label').endsWith('visible'))"))
    # first click on a Doctor: ALL becomes ANY, that Doctor is highlighted, the rest stay visible
    pg.click("#btnDoc5")
    check("a Doctor click turns ALL into ANY", mode() == "any" and label() == "ANY")
    check("the clicked Doctor is highlighted, others visible, nearly all beats still plotted", st("5th Doctor") == "highlight" and st("4th Doctor") == "visible" and 0.9 * total < n() <= total)   # ANY applies the variants menu, so non-canon variants drop out
    h = hl(); check("highlighting dims the rest (%d of %d bright)" % (h, total), 0 < h < total * 0.3)
    pg.click("#btnDoc5")
    check("second click turns the Doctor off and hides its beats", st("5th Doctor") == "off" and n() < total and pg.evaluate("getFilteredBeats().every((b) => b.doctor !== '5th Doctor')"))
    pg.click("#btnDoc7"); pg.click("#btnDoc7")
    check("more than one Doctor can be off at once", st("7th Doctor") == "off" and st("5th Doctor") == "off" and pg.evaluate("getFilteredBeats().every((b) => b.doctor !== '7th Doctor' && b.doctor !== '5th Doctor')"))
    pg.click("#btnDoc3"); pg.click("#btnDoc4")
    check("two Doctors can be highlighted together", st("3rd Doctor") == "highlight" and st("4th Doctor") == "highlight" and pg.evaluate("getFilteredBeats().filter(isBeatHighlighted).every((b) => ['3rd Doctor','4th Doctor'].includes(b.doctor) || ['3rd Doctor','4th Doctor'].includes(b.sharedWith))"))
    pg.click("#btnDoc5")
    check("third click makes the Doctor visible again", st("5th Doctor") == "visible")
    # ALL button cycle ALL -> ANY -> NONE -> ALL
    pg.click("#btnIncarnationAll"); check("ALL button from ANY goes to NONE and plots nothing", mode() == "none" and label() == "NONE" and n() == 0)
    pg.click("#btnIncarnationAll"); check("then back to ALL with everything", mode() == "all" and n() == total)
    pg.click("#btnIncarnationAll"); check("ALL to ANY restores the earlier Doctor choices", mode() == "any" and st("7th Doctor") == "off" and st("3rd Doctor") == "highlight")
    pg.click("#btnIncarnationAll"); pg.click("#btnDoc2")
    check("a Doctor click in NONE gives ANY with only that Doctor visible", mode() == "any" and st("2nd Doctor") == "visible" and st("1st Doctor") == "off" and 0 < n() < total and pg.evaluate("getFilteredBeats().every((b) => b.doctor === '2nd Doctor' || b.sharedWith === '2nd Doctor' || b.series === '2nd Doctor')"))
    # variants menu
    while mode() != "none": pg.click("#btnIncarnationAll")
    pg.click("#btnDoc9")   # NONE, then the 9th alone
    canon = n()
    check("the 9th alone, canon, plots only 9th Doctor beats", canon > 0 and pg.evaluate("getFilteredBeats().every((b) => b.doctor === '9th Doctor' || b.sharedWith === '9th Doctor')"))
    pg.click("#btnDocVariants"); check("the variants menu opens with four rows", pg.evaluate("!document.getElementById('docVariantMenu').hidden && document.querySelectorAll('#docVariantMenu [data-key]').length === 4"))
    pg.click("#docVariantMenu [data-key='9th']")
    check("9th Canon to Canon + variant", pg.evaluate("state.ninthCycle") == "all" and n() >= canon)
    pg.click("#docVariantMenu [data-key='9th']")
    check("then variant only (Shalka)", pg.evaluate("state.ninthCycle") == "shalka" and pg.evaluate("getFilteredBeats().every((b) => b.doctor === 'Shalka Doctor' || (b.sharedWith && b.sharedWith !== '9th Doctor'))"))
    # Same variant choice before and after switching off an unrelated Doctor (Chas, 20 Dec): the menu's exclusion must hold
    pg.keyboard.press("Escape")
    while mode() != "all": pg.click("#btnIncarnationAll")
    pg.click("#btnDoc5")   # ANY, the 5th highlighted, nobody off, the 9th still on its Shalka-only choice
    before = pg.evaluate("getFilteredBeats().filter((b) => b.doctor === '9th Doctor').length")
    pg.click("#btnDoc5"); pg.click("#btnDoc2"); pg.click("#btnDoc2")   # the 5th off, the 2nd off
    after = pg.evaluate("getFilteredBeats().filter((b) => b.doctor === '9th Doctor').length")
    check("canonical 9th stays out under Shalka only, with or without an unrelated Doctor off (%d, %d)" % (before, after), before == 0 and after == 0)
    check("genuinely unlisted beats stay while nobody is off and go once a Doctor is off", pg.evaluate("TIMELINE_BEATS.some((b) => !DOCTOR_BUTTONS.some(([, k]) => doctorKeyFamily(b, k)))"))
    pg.click("#btnDoc2")
    pg.evaluate("DOCTOR_BUTTONS.forEach(([, k]) => { state.doctorStates[k] = 'visible'; }); state.doctorStates['5th Doctor'] = 'highlight'; resizeAndRender()")
    unl = pg.evaluate("TIMELINE_BEATS.filter((b) => !DOCTOR_BUTTONS.some(([, k]) => doctorKeyFamily(b, k))).length")
    shown_none_off = pg.evaluate("getFilteredBeats().filter((b) => !DOCTOR_BUTTONS.some(([, k]) => doctorKeyFamily(b, k))).length")
    pg.evaluate("state.doctorStates['2nd Doctor'] = 'off'")
    shown_one_off = pg.evaluate("getFilteredBeats().filter((b) => !DOCTOR_BUTTONS.some(([, k]) => doctorKeyFamily(b, k))).length")
    check("unlisted beats: shown with nothing off, hidden with a Doctor off (%d, %d, %d)" % (unl, shown_none_off, shown_one_off), shown_none_off > 0 and shown_one_off == 0)
    pg.keyboard.press("Escape"); check("Escape closes the menu", pg.evaluate("document.getElementById('docVariantMenu').hidden"))
    check("no JavaScript errors", not errs, str(errs[:2]))
    b.close()
print("RESULT: " + ("FAIL" if fails else "PASS")); raise SystemExit(1 if fails else 0)
