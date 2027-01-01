"""Actual pointer tests for all eight canvas handles, at two zoom levels."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
web=Path(__file__).resolve().parents[1]/'Web'
html=(web/'index.html').read_text().replace('<link rel="stylesheet" href="style.css">','<style>'+(web/'style.css').read_text()+'</style>').replace('<script src="app.js"></script>','<script>'+(web/'app.js').read_text()+'</script>')
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1600,'height':1050}); errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html)
    def state():return page.evaluate('[W,H,history.length]')
    def pixel(x,y,index=0):return page.evaluate(f'Array.from(layers[{index}].c.getContext("2d").getImageData({x},{y},1,1).data)')
    def prep(z):
        page.evaluate('''z=>{reset(320,240);setZoom(z);let x=activeCtx();x.fillStyle='#ff0000';x.fillRect(100,80,10,10);layers.push(layer('Upper'));active=1;x=activeCtx();x.fillStyle='#0000ff';x.fillRect(120,90,5,5);redraw()}''',z)
    def drag(mode,dx,dy,z,cancel=False):
        r=page.locator(f'[data-resize={mode}]').bounding_box();x=r['x']+r['width']/2;y=r['y']+r['height']/2
        before=page.locator('#paper').bounding_box();page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+dx*z/100,y+dy*z/100,steps=5)
        during=page.locator('#paper').bounding_box()
        if 'w' in mode:assert abs(before['x']+before['width']-during['x']-during['width'])<1.1
        else:assert abs(before['x']-during['x'])<1.1
        if 'n' in mode:assert abs(before['y']+before['height']-during['y']-during['height'])<1.1
        else:assert abs(before['y']-during['y'])<1.1
        assert page.locator('#display').bounding_box()['width']==before['width'], 'Preview stretches image'
        if cancel:page.keyboard.press('Escape')
        page.mouse.up()
    assert page.locator('[data-resize]').count()==8
    for z in [100, 150]:
        for mode in ['nw','n','ne','w','e','sw','s','se']:
            for sign in [1,-1]:
                prep(z)
                dx=(-34 if 'w' in mode else 34)*sign;dy=(-18 if 'n' in mode else 18)*sign
                nw=320+(34*sign if 'w' in mode or 'e' in mode else 0);nh=240+(18*sign if 'n' in mode or 's' in mode else 0)
                ox=nw-320 if 'w' in mode else 0;oy=nh-240 if 'n' in mode else 0
                drag(mode,dx,dy,z)
                assert state()==[nw,nh,1],(mode,z,sign,state())
                assert pixel(100+ox,80+oy)==[255,0,0,255]
                assert pixel(120+ox,90+oy,1)==[0,0,255,255]
                page.evaluate('undo()');assert state()==[320,240,0];assert pixel(100,80)==[255,0,0,255]
                page.evaluate('redo()');assert state()==[nw,nh,1];assert pixel(100+ox,80+oy)==[255,0,0,255]
    prep(100);drag('nw',-30,-20,100,cancel=True);assert state()==[320,240,0]
    assert not page.locator('#paper').evaluate("e=>e.classList.contains('resizing')")
    assert page.evaluate("canvasDragBounds('e',320,240,-500,0).w") == 1
    assert page.evaluate("(()=>{let b=canvasDragBounds('se',320,240,99999,99999);return b.w<=8192&&b.h<=8192&&b.w*b.h<=16000000})()")
    assert not errors,errors
    print('PASS: all eight handles, expand/shrink, 100%/150% zoom, fixed opposite edge in preview, unscaled multilayer pixels, undo/redo, Escape and size limits.')
    browser.close()
