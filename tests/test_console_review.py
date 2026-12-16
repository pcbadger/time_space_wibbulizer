#!/usr/bin/env python3
"""PR 57 regression checks: dropdown, decorative keys/counters and jukebox lifecycle.

Run: python3 tests/test_console_review.py (requires Playwright Chromium).
No layout/contrast claim: run the theme browser matrix separately.
"""
import functools
import http.server
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    server = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1600, "height": 1000},
                                    reduced_motion="reduce")
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{server.server_port}/index.html?data=doctor_01")
            page.wait_for_function('TIMELINE_BEATS.length > 200 && document.querySelectorAll("#jumpSelect option").length > 200')
            info = page.evaluate("""() => {
                const opts = Array.from(document.querySelectorAll('#jumpSelect option'));
                const base = b => displayStoryTitle(b.title) + ' (' + compactYearLabel(b) + ')';
                const counts = new Map();
                for (const b of TIMELINE_BEATS) counts.set(base(b), (counts.get(base(b)) || 0) + 1);
                return {number: opts.length, unique: new Set(opts.map(o => o.textContent)).size,
                    duplicateGroups: [...counts.values()].filter(n => n > 1).length,
                    validValues: opts.every(o => TIMELINE_BEATS.some(b => b.beatId === o.value)),
                    tabs: [...document.querySelectorAll('.greeblie-key')].map(e => e.tabIndex)};
            }""")
            assert info["duplicateGroups"] > 0
            assert info["number"] == info["unique"] and info["validValues"], info
            assert info["tabs"] and all(t == -1 for t in info["tabs"]), info
            assert page.evaluate("""() => {
                const old = state.selectedBeatId;
                const key = document.querySelector('.strip-wood .greeblie-key');
                const pressed = key.getAttribute('aria-pressed');
                key.click();
                return key.getAttribute('aria-pressed') !== pressed && state.selectedBeatId === old;
            }""")
            # Only the two intended decorative counters carry the explicit marker.
            assert page.evaluate("""() => {
                const marked = [...document.querySelectorAll('[data-decor-counter]')];
                return marked.length === 2 && marked.every(e => !e.id);
            }""")
            page.evaluate("setThemeByDrumIndex(CONSOLE_DRUM_ITEMS.findIndex(x=>x.mode==='2023-15th'))")
            # Give the actual audio context a user gesture; force only bypasses hit testing.
            page.locator("#btnJukebox15th").click(force=True)
            assert page.evaluate("Boolean(jukeboxAudio.playing && jukeboxAudio.output && jukeboxAudio.echoDelay)")
            page.evaluate("setThemeByDrumIndex(CONSOLE_DRUM_ITEMS.findIndex(x=>x.mode==='1976-wood'))")
            assert page.evaluate("!jukeboxAudio.playing && jukeboxAudio.timerId===null && jukeboxAudio.output===null && jukeboxAudio.echoDelay===null")
            assert not errors, errors
            browser.close()
            print("PASS: duplicate labels, decorative tab order, click isolation, counter markers, jukebox stop")
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
