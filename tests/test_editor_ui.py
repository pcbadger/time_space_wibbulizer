"""Run with Python Playwright and Chromium. No saves or deployments."""
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'editor'))
from app import Desk, Handler, HTTPServer


def check(page):
    page.wait_for_selector('tr.selected')
    assert page.locator('#beforeBeat').bounding_box()['y'] < page.locator('#afterBeat').bounding_box()['y']
    assert page.locator('#media option', has_text='Stage').count()
    assert not page.locator('#media option', has_text='Live').count()
    for width in (1440, 390):
        page.set_viewport_size({'width': width, 'height': 900})
        caption = page.locator('.confidence-group strong').bounding_box()
        place = page.locator('#place').bounding_box()
        assert abs(caption['x'] + caption['width']/2 - place['x'] - place['width']/2) < 2
        assert caption['y'] < place['y'] and caption['x'] + caption['width'] <= width
    page.set_viewport_size({'width': 1440, 'height': 900})
    page.select_option('#band', '6')
    page.check('#labels')
    page.click('#advanced')
    assert page.input_value('#band') == '6'
    assert '6 ≤ Y < 7' in page.inner_text('#plotScope')
    plot = page.locator('#plot')
    plot.scroll_into_view_if_needed()
    rect = plot.bounding_box()
    for offset, expected in [(6, 6.99), (rect['height']-6, 6)]:
        page.mouse.click(rect['x'] + 90, rect['y'] + offset)
        assert float(page.input_value('#f-y')) == expected
    page.click('#branches')
    body = page.inner_text('#body')
    assert 'eighth-A' in body and 'Beats now' in body and 'divergent_branches_v1.csv' in body
    page.click('#modal button:has-text("Close")')
    # Advanced mode: IDs, flag checkboxes, raw JSON link
    panel = page.inner_text('#advancedFields')
    assert 'Story ID' in panel and 'Beat ID' in panel and 'Legacy ID' in panel and ('BT-' in panel or 'not yet allocated' in panel), panel[:200]
    assert 'Classes (as of the last build) · Spin-off' in panel and 'Apocryphal' in panel, panel[:300]
    for flag in ('flags.spinoff', 'flags.variant', 'v2.multiDoctorStory'):
        assert page.locator('[data-check="%s"]' % flag).count() == 1, flag
    assert page.locator('#rawTab').get_attribute('href').startswith('/raw/')
    page.click('#rawOpen')
    assert '"title"' in page.input_value('#rawText') and page.locator('#rawText').get_attribute('readonly') is not None
    assert 'Read-only' in page.inner_text('#body') and page.locator('#rawSave').count() == 0 and page.locator('#rawCopy').count() == 1
    assert page.evaluate("fetch('/rawsave',{method:'POST',headers:{'X-Desk':'x'},body:'{}'}).then(r=>r.status)") in (403, 404)
    page.click('#modal button:has-text("Close")')
    # Beat-level branch dropdown and class overrides become drafts
    save0 = page.inner_text('#save')
    assert page.locator('#branchSel option').count() >= 2 and page.locator('select[data-cls]').count() == 4
    assert page.locator('select[data-cls="apocryphal"] option[value="true"]').get_attribute('disabled') is not None
    page.select_option('select[data-cls="companionOnly"]', 'true')
    page.select_option('select[data-cls="apocryphal"]', 'unknown')
    assert page.inner_text('#save') != save0 and page.evaluate("Object.keys(drafts.get(current)).filter(k=>k.startsWith('v2.cls_')).length") == 2
    page.click('#revert')
    # A beat with unsaved edits asks first (save/discard/cancel); cancelling keeps every draft
    page.select_option('select[data-cls="companionOnly"]', 'true')
    n0 = page.evaluate("drafts.size")
    page.click('#splitOpen'); page.wait_for_selector('#gSave'); assert page.is_visible('#gDiscard')
    page.click('#gCancel'); assert page.evaluate("drafts.size") == n0 and page.evaluate("drafts.has(current)")
    page.click('#deleteOpen'); page.wait_for_selector('#gSave'); page.click('#gCancel')
    assert page.evaluate("drafts.size") == n0
    page.click('#revert')
    # Split and delete dialogs open and validate without writing anything
    page.click('#splitOpen'); page.click('#spGo')
    page.wait_for_function("document.getElementById('structErr').textContent.length>0"); assert 'own title' in page.inner_text('#structErr'), page.inner_text('#structErr')
    page.click('#modal button:has-text("Close")')
    page.click('#deleteOpen'); page.click('#delGo')
    page.wait_for_function("document.getElementById('structErr').textContent.length>0"); assert 'reason' in page.inner_text('#structErr'), page.inner_text('#structErr')
    page.click('#modal button:has-text("Close")')
    # Story picker: Doctor's stories first, then the rest; choosing a story shows its beats and defaults to the first
    page.click('#afterBeat')
    assert page.locator('.pick h5').count() >= 1
    first = page.locator('.pick button').first
    assert ' · ' in first.inner_text()
    first.click()
    beats = page.locator('#afterBeat').locator('xpath=ancestor::label/following-sibling::select[1]')
    assert beats.is_visible() and beats.locator('option').count() >= 1
    assert page.input_value('#afterBeat')
    # Drag a row in Doctor's timeline view: a move draft appears; protected rows are not draggable
    page.select_option('#doctor', '1st Doctor') if page.locator('#doctor option', has_text='1st Doctor').count() else None
    rows = page.locator('tr[data-id]')
    assert rows.first.get_attribute('draggable') == 'false'
    ids = [rows.nth(i).get_attribute('data-id') for i in range(6)]
    drafts = lambda: int(page.inner_text('#summary').split('·')[1].split()[0])
    before = drafts()
    rows.nth(2).drag_to(rows.nth(4), target_position={'x': 40, 'y': 40})
    assert drafts() == before + 1, (before, drafts())
    # Negative cases: protected source is not draggable; dropping before the protected first beat must not crash or break a boundary
    assert rows.first.get_attribute('draggable') == 'false'
    n = drafts()
    rows.nth(3).drag_to(rows.first, target_position={'x': 40, 'y': 2})   # before the protected first beat
    assert drafts() in (n, n + 1)
    for choice, bounds in [('-1', '-1 ≤ Y < 0'), ('13.15', '13 ≤ Y < 14'), ('', 'All bands')]:
        page.select_option('#band', choice)
        assert bounds in page.inner_text('#plotScope')


if __name__ == '__main__':
    with HTTPServer(('127.0.0.1', 0), Handler) as server, sync_playwright() as pw:
        server.address = '127.0.0.1:%s' % server.server_port
        server.desk = Desk(ROOT)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch()
        try:
            page = browser.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto('http://' + server.address)
            check(page)
            assert not errors, errors
            print('Editor controls and band zoom passed')
        finally:
            browser.close()
            server.shutdown()
