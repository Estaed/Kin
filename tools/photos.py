"""Use the save button and keyboard, then open the pixels in a second, offline browser context."""
from camera import *
from walk import stroke
import cv2,hashlib
out=root/'qa'/sys.argv[1]
tmp=root/'.tmp'
tmp.mkdir(exist_ok=True)
out.mkdir(exist_ok=True)
errors=[]
with sync_playwright() as pw:
    b=launch(pw)
    def open_page(w,h):
        page=camera(b,w,h,'Kin.html',mobile=w<500)
        page.set_default_timeout(5500)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.context.set_offline(True)
        page.evaluate('window.requestAnimationFrame=()=>0')
        page.wait_for_timeout(100)
        return page
    q=open_page(1240,790)
    images=[]
    for j,(w,h) in enumerate([(1440,900),(390,844),(1920,1080),(320,650),(780,400),(600,600),(3440,1440)]):
        p=open_page(w,h)
        stroke(p)
        p.keyboard.press('ArrowLeft')
        if j%2:p.keyboard.press('ArrowRight');p.keyboard.press('ArrowRight')
        p.locator('#split').click()
        p.evaluate('n=>{while(pair.ticks<n)tick();paint()}',[530,340,808,720,560,1010,430][j])
        signature='()=>JSON.stringify([drawing,Math.round(cut*150)])'
        expected=p.evaluate(signature)
        if j in [0,1,3]:
            p.screenshot(path=out/('stage%d.png'%w))
            p.keyboard.press('i')
            p.evaluate('paint()')
        with p.expect_download() as d:
            if j%2:p.keyboard.press('p')
            else:p.locator('#photo').click()
        png=out/'portrait.png' if j==0 else tmp/('portrait%d.png'%j)
        d.value.save_as(png)
        image=cv2.imread(str(png))
        assert image is not None
        h1,w1=image.shape[:2]
        p.evaluate('()=>{while(!pair.contact&&pair.ticks<3800)tick();inspect(false);paint()}')
        if j in [1,3,5]:p.screenshot(path=out/('return%d.png'%w))
        extent=p.evaluate("""()=>{
            const parts=[...document.querySelectorAll('button:not([hidden]),#brand,#prompt')].filter(x=>x.offsetWidth).map(x=>[x.id,x.getBoundingClientRect()])
            const bad=parts.filter(x=>x[1].right>W+.5||x[1].left<0||x[1].bottom>H+.5)
            return {mode,bad:bad.map(x=>x[0]),width:document.body.scrollWidth}
        }""")
        p.context.close()
        row=dict(screen=[w,h],size=[w1,h1],layout=extent,hash=hashlib.sha256(expected.encode()).hexdigest())
        for kind,sz in [('png',1),('jpg',.5)]:
            file=png
            if kind=='jpg':
                file=tmp/('small%d.jpg'%j)
                shrink=cv2.resize(image,None,fx=sz,fy=sz,interpolation=cv2.INTER_AREA)
                cv2.imwrite(str(file),shrink,[cv2.IMWRITE_JPEG_QUALITY,85])
            q.keyboard.press('r')
            q.evaluate("()=>{$('notice').hidden=true}")
            q.locator('#file').set_input_files(file)
            q.wait_for_function("mode==='divide'||!$('notice').hidden",polling=50)
            row[kind]=q.evaluate(signature)==expected
            if not row[kind]:row[kind+'err']=q.locator('#notice').text_content()
        images.append(row);print(row,flush=True)
    q.evaluate("()=>{$('notice').hidden=true}")
    before=q.evaluate(signature)
    q.locator('#file').set_input_files(root/'qa/r23/stage1440.png')
    q.wait_for_function("!$('notice').hidden",polling=50)
    negative=dict(message=q.locator('#notice').text_content(),unchanged=before==q.evaluate(signature))
    b.close()
(out/'photo.json').write_text(json.dumps(dict(scenes=images,unmarked=negative,errors=errors),indent=1))
assert not errors and negative['unchanged'] and all(r['png'] and not r['layout']['bad'] for r in images)
