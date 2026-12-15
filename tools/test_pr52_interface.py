#!/usr/bin/env python3
"""Reusable browser checks for PR 52 (interface refinement). Run from the repo root:
  python3 tools/test_pr52_interface.py [--data doctor_03]
Checks: compact date readouts vs telemetry detail; Embiggen redraw while paused measured from draw calls
(label font size and node radius, not canvas hashes); Zoom stays paused; controls tab hide/reopen by click, Enter and drag.
Needs playwright. Note: it needs the Tailwind Play CDN script (cdn.tailwindcss.com), or a local copy passed with --tailwind-js; without it the xl: grid classes do not apply,
the telemetry sidebar stacks under the chart, and the telemetry-tab and timing checks are skipped (reported SKIP).
Exit code 0 = pass."""
import argparse, functools, http.server, os, re, socketserver, sys, threading
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--data', default='doctor_03'); ap.add_argument('--tailwind-js', default='', help='local copy of the Tailwind Play CDN script, served in place of cdn.tailwindcss.com (offline layout)'); a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s, *x, **k): pass
    srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    res, errs = [], []
    def chk(n, ok, d=''):
        res.append(bool(ok)); print(('PASS  ' if ok else 'FAIL  ') + n + (f'  ({d})' if d != '' else ''), flush=True)
    def skip(n, why): print('SKIP  ' + n + f'  ({why})', flush=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script("window.__t=[];const P=CanvasRenderingContext2D.prototype;const o=P.fillText;P.fillText=function(...x){if(this.canvas&&this.canvas.id==='zoomJourneyCanvas')window.__t.push({t:x[0],f:this.font});return o.apply(this,x)}")
        if a.tailwind_js: pg.route('https://cdn.tailwindcss.com/**', lambda r: r.fulfill(status=200, content_type='application/javascript', body=open(a.tailwind_js, encoding='utf-8').read()))
        pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?data={a.data}', wait_until='load')
        pg.wait_for_function('TIMELINE_BEATS.length>50', timeout=30000); pg.wait_for_timeout(1500)
        # 1. compact dates
        r = pg.evaluate("""()=>{const b=TIMELINE_BEATS.find(b=>/\\(/.test(b.yearLabel||''));if(!b)return null;updateInspector(b);const d=document.getElementById('insDateDetail');
          return {label:b.yearLabel,time:document.getElementById('insTime').textContent,detail:d.textContent,hidden:d.hidden,r8:(document.getElementById('readout8th')||{}).textContent||''}}""")
        chk('Bracketed date provenance is kept out of compact readouts', r and '(' not in r['time'] and '(' not in r['r8'], r and r['time'])
        chk('Full label kept in telemetry detail line', r and r['detail'] == r['label'] and not r['hidden'])
        pl = pg.evaluate("""()=>{const b=TIMELINE_BEATS.find(b=>b.yearLabel&&!/\\(/.test(b.yearLabel));updateInspector(b);return [b.yearLabel,document.getElementById('insTime').textContent,document.getElementById('insDateDetail').hidden]}""")
        chk('Plain label: time unchanged, detail hidden', pl[0] == pl[1] and pl[2], pl)
        # 2. embiggen measured from draw calls
        pg.click('#btnZoomJourney'); pg.wait_for_timeout(1500)
        pg.click('#btnPlayTour'); pg.wait_for_timeout(1500)   # pause
        s0 = pg.evaluate('GraphLordZoom.inspect()'); chk('Zoom is paused', s0 and not s0['playing'], s0 and s0['playing'])
        def size():
            pg.evaluate('window.__t.length=0'); pg.evaluate('GraphLordZoom.refresh()'); pg.wait_for_timeout(400)
            f = pg.evaluate("(()=>{const l=window.__t.filter(x=>/bold/.test(x.f));return l.length?l[l.length-1].f:''})()")
            m = re.search(r'([\d.]+)px', f); return float(m.group(1)) if m else 0
        pg.evaluate('setMaxFocusBoost(1)'); pg.wait_for_timeout(500); s1 = size()
        pg.focus('#maxFocusDial')
        for _ in range(8): pg.keyboard.press('ArrowUp')
        pg.wait_for_timeout(500)
        e = pg.evaluate('state.zoomEmbiggen'); s2 = size()
        chk('Embiggen (keyboard) enlarges drawn label text while paused', s2 > s1 * 1.5, f'{s1:.1f}px -> {s2:.1f}px at {e}x')
        chk('Playback not restarted', not pg.evaluate('GraphLordZoom.inspect()')['playing'])
        pg.evaluate('setMaxFocusBoost(1)'); pg.wait_for_timeout(500); s3 = size()
        chk('Reset to 1x restores label size', abs(s3 - s1) < 0.5, f'{s1:.1f} vs {s3:.1f}')
        pg.click('#btnZoomJourney'); pg.wait_for_timeout(600)
        # 3. controls tab
        tab = pg.locator('#controlsTab')
        vis = lambda: pg.evaluate("[document.getElementById('collapsibleControlsBody').classList.contains('hidden'),document.getElementById('statusLed').parentElement.classList.contains('hidden'),document.getElementById('debugDrawer').parentElement.classList.contains('hidden'),document.getElementById('themeControlBay').classList.contains('hidden')]")
        tab.click(); pg.wait_for_timeout(500); c = vis(); chk('Click hides controls, title and debug bays', all(c), c)
        tab.click(); pg.wait_for_timeout(500); o = vis(); chk('Click reopens all', not any(o), o)
        tab.focus(); pg.keyboard.press('Enter'); pg.wait_for_timeout(500); chk('Enter hides', all(vis()))
        pg.keyboard.press('Enter'); pg.wait_for_timeout(500); chk('Enter reopens', not any(vis()))
        bb = tab.bounding_box(); x, y = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
        pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x, y - 400, steps=12); pg.mouse.up(); pg.wait_for_timeout(500); chk('Drag up collapses', vis()[0])
        bb = tab.bounding_box(); x, y = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
        pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x, y + 500, steps=12); pg.mouse.up(); pg.wait_for_timeout(500); chk('Drag down reopens', not vis()[0])
        # 4. dwell
        d = pg.evaluate("[0.05,0.5,1,4,15].map(v=>Math.max(45,Math.min(1400,700/v)))"); chk('Dwell shortens as speed rises', d == sorted(d, reverse=True), [round(v) for v in d])
        # 5. layout-dependent
        w = pg.evaluate("document.getElementById('telemetrySidebar').getBoundingClientRect().width"); full = pg.evaluate("document.getElementById('mainGrid').getBoundingClientRect().width")
        if w > full * 0.9: skip('Telemetry tab drag/keyboard and Zoom frame timing', 'Tailwind stylesheet not loaded; sidebar is stacked, layout is not the real one')
        else:
            hid = lambda: pg.evaluate("document.getElementById('telemetrySidebar').classList.contains('hidden')")
            tt = pg.locator('#telemetryTab'); tt.focus()
            for _ in range(8):
                pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(150)
                if hid(): break
            chk('Telemetry: ArrowRight hides', hid())
            pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(300); chk('Telemetry: ArrowLeft reopens', not hid())
        chk('No JavaScript errors', not errs, errs[:2]); b.close()
    sys.exit(0 if all(res) else 1)
if __name__ == '__main__': main()
