"""Optional browser smoke test: pip install playwright; playwright install chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True, executable_path=os.environ.get('CHROMIUM_PATH') or None, args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1633,'height':1044},accept_downloads=True)
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    web=Path(__file__).resolve().parents[1]/"Web"
    import base64
    html=(web/"index.html").read_text().replace('<link rel="stylesheet" href="style.css">','<style>'+(web/"style.css").read_text()+'</style>').replace('<script src="app.js"></script>','<script>'+(web/"app.js").read_text()+'</script>').replace('src="icon.svg"','src="data:image/svg+xml;base64,'+base64.b64encode((web/"icon.svg").read_bytes()).decode()+'"')
    page.set_content(html)
    page.wait_for_function("document.querySelector('#display').width===980")
    if os.environ.get('PAINT_SCREENSHOT'):page.screenshot(path=os.environ['PAINT_SCREENSHOT'])
    def click(s):page.locator(s).click()
    def pixel(x,y):return page.evaluate(f"Array.from(document.querySelector('#display').getContext('2d').getImageData({x},{y},1,1).data)")
    def drag(x1,y1,x2,y2):
        r=page.locator('#overlay').bounding_box(); scale=r['width']/page.locator('#display').evaluate('(e)=>e.width')
        page.mouse.move(r['x']+x1*scale,r['y']+y1*scale);page.mouse.down();page.mouse.move(r['x']+x2*scale,r['y']+y2*scale,steps=12);page.mouse.up()
    assert pixel(100,100)==[255,255,255,255]
    # Removed Copilot group and dispatch entries; independent Image tool remains.
    assert page.locator('[data-menu=copilot], .copilotmark, [data-action=copilotinfo]').count()==0
    assert page.evaluate("!Object.hasOwn(menuItems,'copilot')")
    assert page.locator('#ribbon section > label').all_text_contents()==['Selection','Image','Tools','Brushes','Shapes','Colors','Layers']
    click('[data-action=removebg]');assert page.locator('#dialogtitle').inner_text()=='Remove background'
    click('#dialogok')
    page.wait_for_function('activeCtx().getImageData(0,0,1,1).data[3]===0')
    click('[data-action=undo]');assert page.evaluate('activeCtx().getImageData(0,0,1,1).data[3]')==255
    click('[data-tool=pencil]');drag(100,100,200,100);assert pixel(150,100)[0]<100
    click('[data-action=undo]');assert pixel(150,100)==[255,255,255,255]
    click('[data-action=redo]');assert pixel(150,100)[0]<100
    # Eraser restores opaque white even when opacity is below 100%.
    click('[data-tool=eraser]');page.locator('#opacity').evaluate("e=>{e.value=20;e.dispatchEvent(new Event('input'))}")
    drag(140,100,160,100);assert pixel(150,100)==[255,255,255,255]
    click('[data-action=undo]');assert pixel(150,100)[0]<100
    click('[data-action=redo]');assert pixel(150,100)==[255,255,255,255]
    page.locator('#opacity').evaluate("e=>{e.value=100;e.dispatchEvent(new Event('input'))}")
    # Single-point erasure and the eyedropper's primary/secondary behavior.
    drag(110,100,110,100);assert pixel(110,100)==[255,255,255,255]
    click('[data-tool=pencil]');page.locator('#brushsize').evaluate("e=>{e.value=15;e.dispatchEvent(new Event('input'))}");click('[data-swatch="3"]');drag(110,130,190,130)
    click('[data-swatch="0"]');click('[data-tool=picker]');drag(150,130,150,130)
    assert page.locator('#primary').evaluate('e=>e.style.background')=='rgb(237, 28, 36)'
    assert page.locator('[data-tool=pencil]').evaluate("e=>e.classList.contains('selected')")
    click('[data-tool=picker]');r=page.locator('#overlay').bounding_box();scale=r['width']/980
    page.mouse.click(r['x']+170*scale,r['y']+130*scale,button='right')
    assert page.locator('#secondary').evaluate('e=>e.style.background')=='rgb(237, 28, 36)'
    click('[data-tool=picker]');drag(90,130,90,130);assert page.locator('#primary').evaluate('e=>e.style.background')=='rgb(255, 255, 255)'
    click('[data-swatch="0"]');
    # All arrow controls require a click, and moving off a menu does not dismiss it.
    for root in page.locator('[data-menu]').all():
        root.hover();page.wait_for_timeout(260);assert page.locator('#popup').is_hidden()
        root.click();assert page.locator('#popup').is_visible()
        root.click();assert page.locator('#popup').is_hidden()
    click('[data-menu=brushes]');page.locator('[data-menu=rotate]').hover();page.wait_for_timeout(300)
    assert page.locator('#popup').get_attribute('data-name')=='brushes'
    click('[data-menu=rotate]');page.locator('#popup [data-action=rot90]').wait_for(state='visible')
    page.keyboard.press('Escape');assert page.locator('#popup').is_hidden()
    click('[data-menu=file]');page.locator('[data-action=saveas]').hover();page.wait_for_timeout(300);assert page.locator('#submenu').is_hidden()
    click('[data-action=saveas]');page.locator('#submenu [data-action="export:png"]').wait_for(state='visible')
    page.locator('#submenu [data-action="export:png"]').hover();page.wait_for_timeout(350)
    assert page.locator('#popup').is_visible() and page.locator('#submenu').is_visible()
    page.keyboard.press('Escape');assert page.locator('#popup').is_hidden() and page.locator('#submenu').is_hidden()
    click('[data-menu=view]');page.locator('[data-action=zoommenu]').hover();page.wait_for_timeout(300);assert page.locator('#submenu').is_hidden()
    click('[data-action=zoommenu]');page.locator('#submenu [data-action=fit]').click();assert page.locator('#popup').is_hidden()
    click('[data-shape=rectangle]');drag(240,180,360,300);assert pixel(300,180)[0]<200
    click('[data-menu=selection]');click('[data-action=rectselect]');drag(80,80,220,125);click('[data-action=crop]');assert page.locator('#display').evaluate('(e)=>e.width') in [139,140,141]
    click('[data-action=resize]');click('input[value=pixel]');page.locator('#rw').fill('200');click('#dialogok');page.wait_for_function("document.querySelector('#display').width===200")
    click('#ribbon [data-action=layers]');click('[data-action=addlayer]');assert page.locator('.layerrow').count()==2
    click('[data-action=colors]');page.locator('#hex').fill('#ff0000');click('#dialogok');page.wait_for_function("document.querySelector('#primary').style.background==='rgb(255, 0, 0)'")
    click('[data-tool=fill]');drag(20,10,20,10);assert pixel(20,10)==[255,0,0,255]
    # Upper-layer erasure exposes underlying pixels and hidden layers can be sampled.
    click('[data-tool=eraser]');drag(20,10,20,10)
    assert page.evaluate('layers[active].c.getContext("2d").getImageData(20,10,1,1).data[3]')==0
    assert pixel(20,10)==[255,255,255,255]
    click('[data-action=undo]');assert pixel(20,10)==[255,0,0,255]
    click('[data-eye="1"]');click('[data-tool=picker]');drag(20,10,20,10)
    assert page.locator('#primary').evaluate('e=>e.style.background')=='rgb(255, 255, 255)'
    click('[data-eye="1"]');
    click('[data-menu=rotate]');click('[data-action=rot90]');assert page.locator('#display').evaluate('(e)=>e.height')==200
    click('[data-menu=file]');
    with page.expect_download() as dl:click('[data-action=project]')
    assert dl.value.suggested_filename.endswith('.paintproj')
    assert not errors, errors
    print('PASS: drawing, undo/redo, eraser (base and upper layers), eyedropper (left/right/hidden layer), click-only dropdowns and nested menus, shapes, crop, resize, layers, colors, fill, rotation and project export; no browser errors.')
    browser.close()
