#!/usr/bin/env python3
"""Portrait decode/crop/redraw profiling for PR 52. Run from the repo root:
  python3 tools/test_pr52_portraits.py [--count 60] [--size 1200] [--tailwind-js PATH]
Builds a temporary copy of the site (the repo is not touched), adds COUNT square PNG portraits of SIZE px through the portrait picker,
and checks: all are stored, each stored as a 128x128 canvas (not the full-size image), no long task over 400 ms, JS heap does not grow with image size.
Prints Zoom frame times in a portrait viewport as INFO (software GL here, never pass/fail). Needs playwright. Exit code 0 = pass."""
import argparse, functools, http.server, os, shutil, socketserver, struct, sys, tempfile, threading, time, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def png(w, h, c):
    raw = b''.join(b'\x00' + bytes(c) * w for _ in range(h))
    def ch(t, d): x = struct.pack('>I', len(d)) + t + d; return x + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b'')
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--count', type=int, default=60); ap.add_argument('--size', type=int, default=1200); ap.add_argument('--tailwind-js', default=''); a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    tmp = tempfile.mkdtemp(); root = os.path.join(tmp, 'site'); shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns('.git', 'archive', '__pycache__'))
    pd = os.path.join(root, 'assets', 'portraits'); os.makedirs(pd, exist_ok=True); open(os.path.join(pd, 'manifest.json'), 'w').write('[]')
    data = png(a.size, a.size, (120, 60, 200)); files = []
    for i in range(a.count):
        f = os.path.join(pd, 'Person %d.png' % i); open(f, 'wb').write(data); files.append(f)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s, *x, **k): pass
    srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=root)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    res, errs = [], []
    def chk(n, ok, d=''): res.append(bool(ok)); print(('PASS  ' if ok else 'FAIL  ') + n + (f'  ({d})' if d != '' else ''), flush=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--enable-precise-memory-info']); pg = b.new_page(viewport={'width': 430, 'height': 900}); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script("window.__long=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>window.__long.push(e.duration))).observe({entryTypes:['longtask']})")
        if a.tailwind_js: pg.route('https://cdn.tailwindcss.com/**', lambda r: r.fulfill(status=200, content_type='application/javascript', body=open(a.tailwind_js, encoding='utf-8').read()))
        pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?data=doctor_03', wait_until='load'); pg.wait_for_function('TIMELINE_BEATS.length>50', timeout=30000); pg.wait_for_timeout(1000)
        m0 = pg.evaluate('performance.memory.usedJSHeapSize'); pg.evaluate('window.__long.length=0')
        t = time.time(); pg.set_input_files('#zoomPortraitPicker', files)
        pg.wait_for_function(f'window.graphPortraits&&window.graphPortraits.size>={a.count}', timeout=180000); dt = time.time() - t
        m1 = pg.evaluate('performance.memory.usedJSHeapSize'); sizes = pg.evaluate("[...new Set([...window.graphPortraits.values()].map(v=>v.width+'x'+v.height+':'+v.constructor.name))]")
        lt = pg.evaluate('window.__long'); mx = max(lt or [0])
        chk(f'{a.count} portraits of {a.size}px all stored', pg.evaluate('window.graphPortraits.size') >= a.count, f'{dt:.1f}s')
        chk('Each portrait stored as a 128x128 canvas, not the full image', sizes == ['128x128:HTMLCanvasElement'], sizes)
        chk('No long task over 400 ms during the batch', mx < 400, f'max {mx:.0f} ms, {len(lt)} long tasks')
        chk('JS heap does not grow by the decoded image sizes', (m1 - m0) < a.count * a.size * a.size * 4 * 0.05, f'{m0 / 1e6:.0f} -> {m1 / 1e6:.0f} MB (decoded images would be {a.count * a.size * a.size * 4 / 1e6:.0f} MB)')
        pg.click('#btnZoomJourney'); pg.wait_for_timeout(1200)
        if not pg.evaluate('GraphLordZoom.inspect().playing'): pg.click('#btnPlayTour'); pg.wait_for_timeout(500)
        ft = pg.evaluate("new Promise(r=>{const t=[];let l=performance.now();function f(n){t.push(n-l);l=n;if(t.length<120)requestAnimationFrame(f);else r(t)}requestAnimationFrame(f)})"); ft.sort()
        print(f'INFO  Zoom frame time with {a.count} portraits loaded: median {ft[60]:.1f} ms, p95 {ft[113]:.1f} ms, max {ft[-1]:.0f} ms (software GL; not a pass/fail)', flush=True)
        chk('No JavaScript errors', not errs, errs[:2]); b.close()
    shutil.rmtree(tmp, ignore_errors=True); sys.exit(0 if all(res) else 1)
if __name__ == '__main__': main()
