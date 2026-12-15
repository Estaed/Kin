"""Fresh offline contexts. No export button or encoding calls on the capture path."""
from camera import *
from walk import stroke
from hashlib import sha256
from time import perf_counter
out=root/'qa'/sys.argv[1]
tmp=root/'.tmp';tmp.mkdir(exist_ok=True)
rows=[];errors=[]
signature="()=>JSON.stringify([drawing,cut])"
with sync_playwright() as pw:
    b=launch(pw)
    def page(w,h,d=1):
        q=b.new_page(viewport={'width':w,'height':h},device_scale_factor=d)
        q.context.set_offline(True)
        q.set_default_timeout(9000)
        q.on('pageerror',lambda e:errors.append(str(e)))
        return q
    reader=page(1280,800)
    reader.goto((root/'Kin.html').as_uri())
    reader.evaluate("""()=>{
      window.requestAnimationFrame=()=>0
      const f=Register.locate
      Register.locate=(...args)=>window.alignment=f(...args)
    }""")
    def test(name,target,expect,kind,file):
        target.screenshot(path=file)
        reader.keyboard.press('r')
        reader.evaluate('window.alignment=false')
        at=perf_counter()
        reader.locator('#file').set_input_files(file)
        reader.wait_for_function("mode==='divide'||!$('notice').hidden",polling=30)
        got=reader.evaluate(signature) if reader.evaluate('mode')=='divide' else None
        def digest(raw):return sha256(raw.encode()).hexdigest() if raw else None
        row=dict(name=name,type=kind,expected=digest(expect),got=digest(got),match=expect==got,ms=round(1000*(perf_counter()-at),1),alignment=reader.evaluate('window.alignment'))
        rows.append(row)
        print(name,kind,row['match'],row['ms'],row['alignment'] and row['alignment']['rect'],flush=True)
        (out/'screens.json').write_text(json.dumps(dict(inputs=rows,errors=errors),indent=1))
    for j,(w,h,d) in enumerate([(1536,864,1),(1024,600,1),(390,844,3),(1366,768,1),(1280,800,1.25),(960,960,1),(1920,1080,1),(1024,530,1),(620,348,1)]):
        p=page(w,h,d)
        p.goto((root/'Kin.html').as_uri())
        p.evaluate('window.requestAnimationFrame=()=>0')
        p.evaluate('document.fonts.ready')
        p.wait_for_timeout(90)
        stroke(p)
        for k in range(j%5):p.keyboard.press('ArrowLeft')
        p.locator('#split').click()
        n=[320,90,620,1080,580,480,1110,132,260][j]
        p.evaluate('n=>{while(pair.ticks<n)tick();paint()}',n)
        expected=p.evaluate(signature)
        file=out/(f'window{j}.png') if j in [0,2,6] else tmp/f'window{j}.png'
        test([w,h,d],p,expected,'screen',file)
        p.screenshot(path=tmp/'screen.png')
        p.keyboard.press('i')
        p.evaluate('paint()')
        test([w,h,d],p,expected,'inspect',tmp/'inside.png')
        p.keyboard.press('i')
        p.evaluate("()=>{paint();$('plankton').style.visibility='hidden'}")
        test([w,h,d],p,None,'unmarked',tmp/'negative.png')
        p.context.close()
    reader.keyboard.press('r')
    reader.locator('#file').set_input_files(root/'performance/Kin.wav')
    reader.wait_for_function("mode==='swim'",polling=40)
    source=reader.evaluate(signature)
    for j,(w,h,iw,theme) in enumerate([(1536,940,1275,'film'),(1464,916,1199,'dark'),(1471,990,1024,'light'),(1640,960,1155,'film')]):
        paper=tmp/'field.html'
        media='<video controls preload="auto" muted src="../performance/Kin.mp4"></video>' if theme=='film' else '<img src="../docs/img/call-'+theme+'.png">'
        bg,fg=('#f7f6f3','#0f2032') if theme=='light' else ('#101b23','#f4f5f8')
        paper.write_text(f'''<!doctype html><meta charset=utf-8><style>body{{margin:0;background:{bg};color:{fg};font:18px/1.5 Arial}}main{{margin:44px auto;width:{iw}px}}video,img{{display:block;width:100%}}h1{{letter-spacing:.15em;margin:0 0 13px}}p{{margin:12px 0}}</style><main><h1>KIN</h1>{media}<p>One drawing, two swimmers. Drop this screenshot into Kin to make the drawing yours.</p></main>''',encoding='utf8')
        p=page(w,h)
        p.goto(paper.as_uri())
        if theme=='film':
            p.evaluate("""async t=>{
              const v=document.querySelector('video')
              await new Promise(r=>{v.onseeked=r;v.currentTime=t})
            }""",5.127+3*j)
        p.wait_for_timeout(160)
        loc=p.locator('video,img').bounding_box()
        test([w,h,loc],p,source,'surround-'+theme,out/f'inset{j}.png')
        p.context.close()
    b.close()
assert not errors
