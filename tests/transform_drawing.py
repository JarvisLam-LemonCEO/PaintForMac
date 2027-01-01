"""Regression: pointer drawing after rotation/flip must use screen-aligned pixels."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os

web = Path(__file__).resolve().parents[1] / 'Web'
html = (web/'index.html').read_text().replace('<link rel="stylesheet" href="style.css">', '<style>'+(web/'style.css').read_text()+'</style>').replace('<script src="app.js"></script>', '<script>'+(web/'app.js').read_text()+'</script>')

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=os.environ.get('CHROMIUM_PATH') or None, args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':1600,'height':1050})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content(html)
    def click(s): page.locator(s).evaluate("e=>e.click()")
    def pixel(x,y,which='display'):
        return page.evaluate('''([x,y,which])=>Array.from((which==='layer'?layers[active].c:document.getElementById(which)).getContext('2d').getImageData(x,y,1,1).data)''',[x,y,which])
    def drag(a,b,release=True):
        r=page.locator('#overlay').bounding_box(); w,h=page.evaluate('[W,H]')
        def move(pt,steps=1): page.mouse.move(r['x']+pt[0]*r['width']/w,r['y']+pt[1]*r['height']/h,steps=steps)
        move(a);page.mouse.down();move(b,2)
        if release:page.mouse.up()
    def transform(op):
        click('[data-menu='+('flip' if op.startswith('flip') else 'rotate')+']');click('[data-action='+op+']')
        if op=='rotcustom':page.locator('#angle').fill('33');click('#dialogok')
    cases=[('right 90',['rot90']),('left 90',['rotleft']),('180',['rot180']),('horizontal flip',['fliph']),('vertical flip',['flipv']),('custom angle',['rotcustom']),('combined',['rot90','fliph','rotleft','flipv'])]
    total=0
    for z in list(map(int,os.environ.get("PAINT_TEST_ZOOMS","67,100,150").split(","))):
        for label,ops in cases:
            for upper in [False,True]:
                page.evaluate('''([z,upper])=>{reset(320,240);setZoom(z);chooseTool('pencil');setColor('#000000',1);setColor('#ffffff',2);freehandSize=9;opacity=1;outline='Solid outline';fillstyle='No fill';let x=activeCtx();x.fillStyle='#ff0000';x.fillRect(150,110,20,20);if(upper){layers.push(layer('Upper'));active=1;x=activeCtx();x.fillStyle='#0000ff';x.fillRect(155,115,10,10)}redraw(true)}''',[z,upper])
                for op in ops: transform(op)
                w,h=page.evaluate('[W,H]')
                assert pixel(w//2,h//2)==([0,0,255,255] if upper else [255,0,0,255]),(label,z,upper,'original artwork')
                # Real pointer gestures, not direct calls into stroke/drawShape.
                click('[data-tool=pencil]');drag((25,25),(85,25))
                assert pixel(55,25)[:3]==[0,0,0],(label,z,upper,'pencil',pixel(55,25))
                assert page.evaluate('layers.every(l=>l.c.getContext("2d").getTransform().isIdentity)'),(label,z,upper,'persistent transform')
                click('[data-menu=brushes]');click('[data-action="brush:Brush"]');drag((25,50),(85,50))
                assert pixel(55,50)[:3]==[0,0,0],(label,z,upper,'brush')
                click('[data-shape=rectangle]');drag((25,75),(95,110),False)
                assert pixel(60,75,'overlay')==[0,0,0,255],(label,z,upper,'shape preview')
                page.mouse.up();assert pixel(60,75)==[0,0,0,255],(label,z,upper,'committed shape')
                assert pixel(60,90)==[255,255,255,255],(label,z,upper,'shape interior')
                click('[data-action=undo]');assert pixel(60,75)==[255,255,255,255]
                click('[data-action=redo]');assert pixel(60,75)==[0,0,0,255]
                click('[data-tool=picker]');drag((55,50),(55,50));assert page.evaluate('primary')=='#000000'
                click('[data-tool=eraser]');drag((55,50),(55,50));assert pixel(55,50)==[255,255,255,255]
                assert pixel(40,50)==[0,0,0,255]
                total+=1
                print(f"PASS: {label}, {z}% zoom, {'upper' if upper else 'base'} layer",flush=True)
    assert not errors,errors
    print(f'PASS: {total} transform/layer/zoom combinations; real pointer pencil, brush, shape preview and placement, undo/redo, picker and eraser; no browser errors.')
    browser.close()
