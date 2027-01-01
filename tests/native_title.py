"""Browser check of the native title bridge; not an AppKit interaction test."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os

web = Path(__file__).resolve().parents[1] / 'Web'
html = (web / 'index.html').read_text().replace('<link rel="stylesheet" href="style.css">', '<style>' + (web / 'style.css').read_text() + '</style>').replace('<script src="app.js"></script>', '<script>window.nativeMessages=[];window.webkit={messageHandlers:{paint:{postMessage:m=>nativeMessages.push(m)}}};</script><script>' + (web / 'app.js').read_text() + '</script>')
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=os.environ.get('CHROMIUM_PATH') or None, args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':1440,'height':870})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content(html)
    assert page.locator('body').evaluate("e=>e.classList.contains('native')")
    assert page.locator('.titlebar').is_hidden()
    assert page.locator('#menu').bounding_box()['y'] == 0
    def titles():
        return page.evaluate("nativeMessages.filter(m=>m.action==='title').map(m=>m.title)")
    assert titles() == ['Untitled - Paint'], titles()
    page.locator('[data-tool=pencil]').click()
    r = page.locator('#overlay').bounding_box()
    page.mouse.move(r['x']+40,r['y']+40);page.mouse.down();page.mouse.move(r['x']+90,r['y']+40,steps=8);page.mouse.up()
    assert titles()[-1] == 'Untitled * - Paint', titles()
    page.evaluate("window.paintSaved('Test.png','/tmp/Test.png')")
    assert titles()[-1] == 'Test.png - Paint', titles()
    page.evaluate('title();title()')
    assert titles() == ['Untitled - Paint','Untitled * - Paint','Test.png - Paint'], titles()
    page.locator('[data-menu=brushes]').hover()
    assert page.locator('#popup').is_hidden()
    page.locator('[data-menu=brushes]').click()
    assert page.locator('#popup').is_visible()
    assert not errors, errors
    print('PASS: mock native title bridge, hidden duplicate title bar, menu layout, dirty/save title updates and deduplication.')
    browser.close()
