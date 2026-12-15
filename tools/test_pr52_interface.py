#!/usr/bin/env python3
"""Reusable browser checks for PR 52 (interface refinement). Run from the repo root:
  python3 tools/test_pr52_interface.py [--data doctor_03]
Checks: compact date readouts vs telemetry detail; Embiggen redraw while paused measured from draw calls
(label font size from fillText, node radius from arc; exact 5x font ratio asserted, canvas hashes not used); Zoom stays paused with
unchanged index and leg; controls tab hide/reopen by click, Enter and drag; dwell formula evaluated from the page source (not copied here);
telemetry tab hide/show by keyboard and drag (widen, collapse, clamp). Zoom frame timing is printed as INFO, never pass/fail (software GL here).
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
        pg.add_init_script("window.__t=[];const P=CanvasRenderingContext2D.prototype;const o=P.fillText;P.fillText=function(...x){if(this.canvas&&this.canvas.id==='zoomJourneyCanvas')window.__t.push({t:x[0],f:this.font});return o.apply(this,x)};const oa=P.arc;window.__a=[];P.arc=function(...x){if(this.canvas&&this.canvas.id==='zoomJourneyCanvas')window.__a.push(x[2]);return oa.apply(this,x)}")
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
        def draw():
            pg.evaluate('window.__t.length=0;window.__a.length=0'); pg.evaluate('GraphLordZoom.refresh()'); pg.wait_for_timeout(400)
            f = pg.evaluate("(()=>{const l=window.__t.filter(x=>/bold/.test(x.f));return l.length?l[l.length-1].f:''})()")
            m = re.search(r'([\d.]+)px', f); rad = pg.evaluate('Math.max(0,...window.__a.filter(r=>isFinite(r)))')
            return (float(m.group(1)) if m else 0), rad
        pg.evaluate('setMaxFocusBoost(1)'); pg.wait_for_timeout(500); (s1, r1) = draw(); st1 = pg.evaluate('GraphLordZoom.inspect()')
        pg.focus('#maxFocusDial')
        for _ in range(8): pg.keyboard.press('ArrowUp')
        pg.wait_for_timeout(500)
        e = pg.evaluate('state.zoomEmbiggen'); (s2, r2) = draw(); st2 = pg.evaluate('GraphLordZoom.inspect()')
        chk('Eight ArrowUp presses on the dial give 5x', abs(e - 5) < 1e-6, e)
        chk('Embiggen label font is exactly 5x', s1 > 0 and abs(s2 / s1 - 5) < 0.02, f'{s1:.1f}px -> {s2:.1f}px')
        chk('Embiggen enlarges the largest drawn node radius', r2 > r1 * 1.5, f'{r1:.1f} -> {r2:.1f} (ratio {r2 / r1 if r1 else 0:.2f})')
        chk('Playback not restarted', not st2['playing'])
        chk('Paused index and leg unchanged by Embiggen', st1['index'] == st2['index'] and st1['leg'] == st2['leg'], (st1['index'], st2['index']))
        pg.evaluate('setMaxFocusBoost(1)'); pg.wait_for_timeout(500); (s3, r3) = draw()
        chk('Reset to 1x restores label size and radius', abs(s3 - s1) < 0.05 and abs(r3 - r1) < 0.05, f'{s1:.1f} vs {s3:.1f}; radius {r1:.1f} vs {r3:.1f}')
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
        # 4. dwell: the expression is read from the page's own source and evaluated, not re-typed here
        d = pg.evaluate("""async()=>{const t=await (await fetch('index.html')).text();const m=t.match(/const dwell=\\(\\)=>([^;]+);/);if(!m)return null;
          const f=new Function('speed','return '+m[1]);return [0.05,0.5,1,4,15].map(v=>f(()=>v))}""")
        chk('Dwell (from page source) shortens as speed rises, within 45..1400 ms', d and d == sorted(d, reverse=True) and min(d) >= 45 and max(d) <= 1400, d and [round(v) for v in d])
        # 5. layout-dependent
        w = pg.evaluate("document.getElementById('telemetrySidebar').getBoundingClientRect().width"); full = pg.evaluate("document.getElementById('mainGrid').getBoundingClientRect().width")
        if w > full * 0.9: skip('Telemetry tab drag/keyboard and Zoom frame timing', 'Tailwind stylesheet not loaded; sidebar is stacked, layout is not the real one')
        else:
            hid = lambda: pg.evaluate("document.getElementById('telemetrySidebar').classList.contains('hidden')")
            wid = lambda: pg.evaluate("document.getElementById('telemetrySidebar').getBoundingClientRect().width")
            tt = pg.locator('#telemetryTab'); tt.focus()
            for _ in range(8):
                pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(150)
                if hid(): break
            chk('Telemetry: ArrowRight hides', hid())
            pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(300); chk('Telemetry: ArrowLeft reopens', not hid())
            def drag(dx):
                bb = tt.bounding_box(); x, y = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
                pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x + dx, y, steps=12); pg.mouse.up(); pg.wait_for_timeout(500)
            w0 = wid(); drag(-250); w1 = wid(); chk('Telemetry: dragging left widens the panel', w1 > w0 + 50, f'{w0:.0f} -> {w1:.0f}px')
            drag(-2000); w2 = wid(); chk('Telemetry: width is clamped (60% of the grid at most)', w2 <= full * 0.61, f'{w2:.0f} of {full:.0f}px')
            drag(60); w3 = wid(); chk('Telemetry: dragging right narrows the panel', w3 < w2 - 20, f'{w2:.0f} -> {w3:.0f}px')
            drag(3000); chk('Telemetry: dragging far right collapses it', hid())
            drag(-300); chk('Telemetry: dragging left from collapsed reopens it', not hid())
            tt.click(); pg.wait_for_timeout(300); a1 = hid(); tt.click(); pg.wait_for_timeout(300); chk('Telemetry: click toggles hide and show', a1 and not hid())
            # Zoom frame timing: informational only (software rendering here, so never a pass/fail)
            pg.click('#btnZoomJourney'); pg.wait_for_timeout(1200)
            if not pg.evaluate('GraphLordZoom.inspect().playing'): pg.click('#btnPlayTour'); pg.wait_for_timeout(500)
            ft = pg.evaluate("new Promise(r=>{const t=[];let l=performance.now();function f(n){t.push(n-l);l=n;if(t.length<120)requestAnimationFrame(f);else r(t)}requestAnimationFrame(f)})"); ft.sort()
            print(f'INFO  Zoom frame time while playing, real layout: median {ft[60]:.1f} ms, p95 {ft[113]:.1f} ms, max {ft[-1]:.0f} ms (software GL, no GPU; not a pass/fail)', flush=True)
            skip('Portrait decode, crop and redraw profiling', 'separate script: tools/test_pr52_portraits.py')
        chk('No JavaScript errors', not errs, errs[:2]); b.close()
    sys.exit(0 if all(res) else 1)
if __name__ == '__main__': main()
