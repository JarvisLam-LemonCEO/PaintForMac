"""Ribbon shape size and freehand slider must be independent, including previews."""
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
    def click(s): page.locator(s).click()
    def slider(n):
        page.locator('#brushsize').evaluate('(e,n)=>{e.value=n;e.dispatchEvent(new Event("input",{bubbles:true}))}',n)
    def menu(n):
        click('[data-menu=size]');click(f'[data-action="size:{n}"]')
    def drag(a,b,release=True):
        r=page.locator('#overlay').bounding_box(); w,h=page.evaluate('[W,H]')
        def move(pt,steps=1): page.mouse.move(r['x']+pt[0]*r['width']/w,r['y']+pt[1]*r['height']/h,steps=steps)
        move(a);page.mouse.down();move(b,3)
        if release:page.mouse.up()
    def thickness(x,y,preview=False):
        return page.evaluate('''([x,y,preview])=>{const c=preview?overlay:paint;const d=c.getContext('2d').getImageData(x,y-35,1,70).data;let sum=0;for(let i=0;i<d.length;i+=4)sum+=(preview?d[i+3]:255-d[i])/255;return sum}''',[x,y,preview])
    def expect_width(x,y,n,preview=False):
        actual=thickness(x,y,preview)
        assert abs(actual-n)<0.15,(x,y,n,actual,preview)
    total=0
    for z in [100,150]:
        for n in [1,3,5,8]:
            page.evaluate('(z)=>{reset(400,300);setZoom(z)}',z)
            click('[data-menu=brushes]');click('[data-action="brush:Brush"]');slider(30)
            # Menu must not overwrite the brush slider, even with brush selected.
            menu(n)
            assert page.locator('#brushsize').input_value()=='30','Shape size changed brush slider'
            assert page.locator('#brushval').inner_text()=='30'
            drag((40,45),(140,45));expect_width(90,45,30)
            click('[data-shape=line]');drag((40,115),(140,115),False);expect_width(90,115,n,True);page.mouse.up();expect_width(90,115,n)
            click('[data-tool=pencil]');slider(18)
            click('[data-shape=rectangle]');drag((40,185),(140,270),False);expect_width(90,185,n,True);page.mouse.up();expect_width(90,185,n)
            click('[data-menu=size]');assert 'chosen' in page.locator(f'[data-action="size:{n}"]').get_attribute('class');page.keyboard.press('Escape')
            click('[data-menu=brushes]');click('[data-action="brush:Brush"]');assert page.locator('#brushsize').input_value()=='18'
            drag((200,45),(300,45));expect_width(250,45,18)
            total+=1
            print(f'PASS: {n}px shape size at {z}% zoom, independent slider, line/rectangle preview and commit',flush=True)
    assert not errors,errors
    print(f'PASS: {total} shape size/zoom combinations; no browser errors.')
    browser.close()
