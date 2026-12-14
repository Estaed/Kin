from camera import *
from roundtrip import fingerprint,settle
out=root/'qa'/sys.argv[1]
with sync_playwright() as pw:
    b=launch(pw)
    data={}
    for width,height,label in [(1320,790,'desktop'),(390,844,'phone')]:
        p=camera(b,width,height,mobile=width<500)
        p.set_default_timeout(5000)
        p.evaluate('window.requestAnimationFrame=()=>0')
        p.wait_for_timeout(70)
        p.locator('#wave').click()
        p.locator('#split').click()
        p.locator('#inspect').click()
        p.evaluate('for(let i=0;i<300;i++)tick();paint()')
        p.screenshot(path=out/(label+'.png'))
        p.locator('#block').click()
        p.evaluate('for(let i=0;i<210;i++)tick();paint()')
        p.screenshot(path=out/(label+'-blocked.png'))
        data[label]=p.evaluate("()=>({off:!pair.hearing,received:pair.calls.at(-1).hearing,lab:$('lab').textContent.trim(),d:pair.distance})")
        data[label]['restored']=settle(p)
        p.locator('#inspect').click()
        if width>500:
            with p.expect_download() as result:
                p.locator('#save').click()
            result.value.save_as(out/'counterfactual.wav')
        p.close()
    p=camera(b)
    p.evaluate('window.requestAnimationFrame=()=>0')
    p.wait_for_timeout(100)
    p.locator('#file').set_input_files(out/'counterfactual.wav')
    p.wait_for_function("mode==='swim'",polling=60,timeout=5000)
    data['decoded']=settle(p)
    data['blocks']=p.evaluate('blocks')
    data['steady']=p.evaluate("""()=>{
        const p=new Tide.Pair(drawing,cut)
        while(!p.contact&&p.time<40)p.tick()
        return p.contact
    }""")
    b.close()
    print(data)
    (out/'control.json').write_text(json.dumps(data,indent=2))
