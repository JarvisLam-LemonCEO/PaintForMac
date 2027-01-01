"""Set ribbon size once, adjust freehand size, then draw any shape."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
web=Path(__file__).resolve().parents[1]/'Web'
html=(web/'index.html').read_text().replace('<link rel="stylesheet" href="style.css">','<style>'+(web/'style.css').read_text()+'</style>').replace('<script src="app.js"></script>','<script>'+(web/'app.js').read_text()+'</script>')
with sync_playwright() as p:
    engine=os.getenv('PAINT_TEST_ENGINE','chromium')
    options={'headless':True}
    if engine=='chromium':options.update(executable_path=os.getenv('CHROMIUM_PATH') or None,args=['--no-sandbox'])
    browser=getattr(p,engine).launch(**options)
    page=browser.new_page(viewport={'width':1440,'height':900})
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html)
    def click(s):page.locator(s).evaluate('e=>e.click()')
    def drag_shape():
        r=page.locator('#overlay').bounding_box()
        page.mouse.move(r['x']+60,r['y']+55);page.mouse.down();page.mouse.move(r['x']+260,r['y']+175,steps=3)
    def pixels(sel):return page.locator(sel).evaluate('c=>c.toDataURL()')
    def set_freehand(kind,high):
        if kind=='brush':click('[data-menu=brushes]');click('[data-action="brush:Brush"]')
        else:click('[data-tool=pencil]')
        slider=page.locator('#brushsize');assert slider.is_enabled()
        r=slider.bounding_box();page.mouse.click(r['x']+r['width']/2,r['y']+r['height']/2);page.keyboard.press('Home' if not high else 'End')
        v=int(slider.input_value());assert v==(100 if high else 1),v
        return v
    def compare_shape(name,kind):
        results=[]
        for high in (False,True):
            page.evaluate('reset(340,230);setZoom(100)')
            v=set_freehand(kind,high)
            click(f'[data-shape={name}]')
            assert page.locator('#brushsize').is_disabled() and page.locator('#brushrail').is_hidden()
            assert page.locator('[data-menu=size]').get_attribute('title')==f'Shape outline size: {width} px'
            drag_shape();preview=pixels('#overlay');page.mouse.up();committed=pixels('#display')
            assert page.evaluate('activeCtx().getImageData(0,0,W,H).data.some((v,i)=>i%4===0&&v<128)'),name
            results.append((preview,committed))
            click('[data-tool=pencil]');assert int(page.locator('#brushsize').input_value())==v
        assert results[0]==results[1],(name,kind,width,'slider changed pixels')
    count=0
    # First run uses default 5 px, never opens the ribbon size menu.
    for width in (5,1,3,8):
        if width!=5:click('[data-menu=size]');click(f'[data-action="size:{width}"]')
        for name in (page.evaluate('shapes') if width==5 else ['line','rectangle','ellipse']):
            for kind in ('pencil','brush'):
                compare_shape(name,kind);count+=1
        print(f'PASS: {23 if width==5 else 3} shapes, pencil and brush transitions, {width}px, identical preview and commit pixels at slider min/max',flush=True)
    assert not errors,errors
    print(f'PASS: {count} shape/tool/width combinations; no browser errors.')
    browser.close()
