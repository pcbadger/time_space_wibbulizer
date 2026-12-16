#!/usr/bin/env python3
"""Targeted browser checks for the interface controls added in PR 41 (Friends/Foes filters, label modes,
portrait manifest, Zoom start, Embiggen, speed). Run from the repo root: python3 tests/test_interface_controls.py [--data doctor_03]
Works on a temporary copy of the repo, so the portrait fixtures never touch assets/. Exit code 0 = pass."""
import argparse, functools, http.server, os, shutil, socketserver, struct, sys, tempfile, threading, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def png(w=64, h=64):
    raw = b''.join(b'\x00' + bytes([200, 50, 50]) * w for _ in range(h))
    def ch(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b'')
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--data', default='doctor_03'); a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    tmp = tempfile.mkdtemp(); root = os.path.join(tmp, 'site')
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns('.git', 'archive', '__pycache__'))
    pd = os.path.join(root, 'assets', 'portraits'); os.makedirs(pd, exist_ok=True)
    for n in ('3rd Doctor.png', 'Jo Grant.png'): open(os.path.join(pd, n), 'wb').write(png())
    open(os.path.join(pd, 'manifest.json'), 'w').write('["3rd Doctor.png","Jo Grant.png","../evil.png","x.txt"]')
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s, *x, **k): pass
    srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=root)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    res, errs = [], []
    def chk(n, ok, d=''):
        res.append(bool(ok)); print(('PASS  ' if ok else 'FAIL  ') + n + (f'  ({d})' if d != '' else ''))
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script("window.__c={fillText:0,drawImage:0};const P=CanvasRenderingContext2D.prototype;for(const n of['fillText','drawImage']){const o=P[n];P[n]=function(...a){window.__c[n]++;return o.apply(this,a)}}")
        pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?data={a.data}', wait_until='load')
        pg.wait_for_function('TIMELINE_BEATS.length>50', timeout=30000); pg.wait_for_timeout(2000)
        pg.add_style_tag(content='#telemetryCanvas{height:900px !important}')
        n = pg.evaluate('TIMELINE_BEATS.length')
        # Friends filter must find beats whose cast sits in companions or friends, with titles and aliases
        for name in ('Jo Grant', 'Brigadier'):
            c = pg.evaluate("v=>{state.companionFilter=v;const n=getFilteredBeats().length;state.companionFilter='none';return n}", name)
            chk(f'Friends filter "{name}" finds beats', c > 0, c)
        c = pg.evaluate("()=>{state.companionFilter='Ace';const l=getFilteredBeats();state.companionFilter='none';return l.some(b=>/grace/i.test(String(b.friends||'')+String(b.companions||''))&&!/(^|[^a-z])ace($|[^a-z])/i.test(String(b.friends||'')+String(b.companions||'')))}")
        chk('Friends filter "Ace" does not match inside other names', c is False)
        # Foes and empty intersections
        foes = pg.evaluate("(()=>{const s=new Set();TIMELINE_BEATS.forEach(b=>String(b.foes||'').split(/[,;]/).forEach(x=>x.trim()&&s.add(x.trim())));return [...s]})()")
        opts = pg.evaluate("[...document.getElementById('companionSelect').options].map(o=>o.value).filter(v=>v!=='none'&&v!=='all')")
        e0 = len(errs)
        pg.evaluate("document.getElementById('foeSelect').dispatchEvent(new Event('focus'))")
        pg.select_option('#foeSelect', foes[0]); pg.wait_for_timeout(300)
        nf = pg.evaluate('getFilteredBeats().length'); chk('Foe filter narrows the list', 0 < nf < n, f'{nf} of {n}')
        for v in opts:
            pg.select_option('#companionSelect', v)
            if pg.evaluate('getFilteredBeats().length') == 0: break
        chk('Empty friend+foe intersection is empty', pg.evaluate('getFilteredBeats().length') == 0)
        pg.wait_for_timeout(500)
        try: pg.click('#btnZoomJourney', timeout=2000); pg.wait_for_timeout(600); pg.click('#btnZoomJourney', timeout=2000)
        except Exception: pass
        chk('Empty intersection (plot, Zoom) raises no JS error', len(errs) == e0, errs[e0:e0 + 2])
        pg.select_option('#companionSelect', 'none'); pg.select_option('#foeSelect', 'none'); pg.wait_for_timeout(300)
        chk('Resetting filters restores every beat', pg.evaluate('getFilteredBeats().length') == n)
        # Portraits
        keys = sorted(pg.evaluate('[...window.graphPortraits.keys()]'))
        chk('Portrait manifest loads valid names and rejects unsafe or unsupported entries', keys == ['3rddoctor', 'jogrant'], keys)
        # Labels
        def draws():
            pg.evaluate('window.__c.fillText=0;resizeAndRender()'); return pg.evaluate('window.__c.fillText')
        m = {}
        for k in ('key', 'auto', 'all'): pg.evaluate("k=>{state.labelMode=k;state.showLabels=true}", k); pg.wait_for_timeout(150); m[k] = draws()
        chk('Label modes ordered KEY <= AUTO <= ALL', m['key'] <= m['auto'] <= m['all'], m)
        pg.evaluate("state.labelMode='auto';state.showLabels=true"); on = draws()
        pg.click('#toggleLabels'); pg.click('#toggleLabels'); pg.wait_for_timeout(150); off = draws()
        chk('Labels button cycles auto, all, none; none draws fewer labels', off < on and pg.get_attribute('#toggleLabels', 'data-mode') == 'none' and pg.get_attribute('#toggleLabels', 'aria-label') == 'Labels: none', (on, off))
        pg.click('#toggleLabels'); pg.wait_for_timeout(150)
        chk('Labels button returns to auto', pg.get_attribute('#toggleLabels', 'data-mode') == 'auto' and pg.evaluate('state.showLabels') is True)
        pg.evaluate('window.__c.drawImage=0;resizeAndRender()'); chk('Portrait is drawn on the selected beat', pg.evaluate('window.__c.drawImage') >= 1)
        # Zoom
        mid = pg.evaluate('TIMELINE_BEATS[Math.floor(TIMELINE_BEATS.length/2)].beatId')
        pg.evaluate('id=>updateInspector(TIMELINE_BEATS.find(x=>x.beatId===id))', mid); pg.wait_for_timeout(200)
        title = pg.evaluate('id=>TIMELINE_BEATS.find(x=>x.beatId===id).title.split("(")[0].trim()', mid)
        e0 = len(errs); pg.click('#btnZoomJourney'); pg.wait_for_timeout(1500)
        chk('Zoom opens on the selected beat without errors', pg.evaluate('state.zoomActive') and len(errs) == e0 and title in pg.evaluate('document.body.innerText'), mid)
        mb0 = pg.evaluate('state.maxFocusBoost'); pg.focus('#maxFocusDial')
        for _ in range(4): pg.keyboard.press('ArrowUp')
        chk('Embiggen scales Zoom only; the normal dial value is untouched', pg.evaluate('state.zoomEmbiggen') >= 3 and pg.evaluate('state.maxFocusBoost') == mb0)
        chk('Dial is labelled EMBIGGEN in Zoom', pg.evaluate('maxFocusDial.previousElementSibling.textContent') == 'EMBIGGEN')
        pg.evaluate("s=document.getElementById('pulseSpeedSlider');s.value=15;s.dispatchEvent(new Event('input'))"); hi = pg.evaluate('state.pulseSpeed')
        pg.evaluate("s=document.getElementById('pulseSpeedSlider');s.value=0.01;s.dispatchEvent(new Event('input'))"); lo = pg.evaluate('state.pulseSpeed')
        chk('Speed stays within 0.05 to 15 in Zoom', lo >= 0.05 and hi <= 15, (lo, hi))
        pg.evaluate("s=document.getElementById('pulseSpeedSlider');s.value=12;s.dispatchEvent(new Event('input'))")
        pg.evaluate('window.__c.fillText=0'); pg.evaluate("state.labelMode='all';state.showLabels=true"); pg.wait_for_timeout(400); lon = pg.evaluate('window.__c.fillText')
        pg.evaluate("state.showLabels=false"); pg.evaluate('window.__c.fillText=0;resizeAndRender()'); pg.wait_for_timeout(500); loff = pg.evaluate('window.__c.fillText')
        chk('Paused Zoom: label toggle takes effect', loff < lon, (lon, loff)); pg.evaluate("state.labelMode='auto';state.showLabels=true")
        pg.click('#btnZoomJourney'); pg.wait_for_timeout(600)
        st = pg.evaluate("[state.zoomActive,state.maxFocusBoost,state.pulseSpeed,document.getElementById('pulseSpeedSlider').max,maxFocusDial.previousElementSibling.textContent,document.getElementById('lineWidthToggle').parentElement.style.display]")
        chk('Leaving Zoom restores the normal dial, label, speed range and line slider', st[0] is False and st[1] == mb0 and st[2] <= 3 and st[3] == '3' and st[4] == 'MAX FOCUS' and st[5] == '', st)
        chk('No JavaScript errors', not errs, errs[:3]); b.close()
    shutil.rmtree(tmp, ignore_errors=True)
    print('RESULT:', 'PASS' if all(res) else 'FAIL'); return 0 if all(res) else 1
if __name__ == '__main__': sys.exit(main())
