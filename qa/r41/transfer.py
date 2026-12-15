"""Supply the complete unmodified emulator captures to a separate desktop player."""
import json,hashlib,math
from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parent
root=out.parents[1]
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chromium',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    records=[]
    for name in ('ears','home','divide'):
        f=out/(name+'.png')
        p=b.new_page(viewport={'width':1170,'height':754})
        p.context.set_offline(True)
        p.add_init_script('window.requestAnimationFrame=()=>0')
        p.goto((root/'Kin.html').as_uri())
        p.evaluate('document.fonts.ready')
        p.evaluate("""()=>{
          const find=Register.locate
          Register.locate=(...args)=>window.found=find(...args)
        }""")
        p.locator('#file').set_input_files(f)
        p.wait_for_function("mode==='divide'||!$('notice').hidden",polling=60,timeout=15000)
        state=p.evaluate("""()=>{
          paint()
          return {mode,location:window.found,cut,points:drawing.length,first:drawing[0],
            last:drawing.at(-1),line:drawing.length?JSON.stringify([drawing,cut]):null}
        }""")
        line=state.pop('line')
        state.update(file=name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),payload=hashlib.sha256(line.encode()).hexdigest() if line else None)
        if line and name=='home':p.screenshot(path=out/'handoff.png')
        records.append(state)
        print(name,state.get('location'),state['payload'])
        p.context.close()
    b.close()
# Compare the extracted direction to the actual ADB swipe, independent of the
# browser geometry functions. The phone Y axis is downward. The tank Y axis is up.
m=json.loads((out/'android.json').read_text())['observations'][0]
def screen(u,v):
    return round(m['left']+u*m['w']*m['scale']),round(m['top']+v*m['h']*m['scale'])
x0,y0=screen(.18,.32)
x1,y1=screen(.82,.57)
expected=math.degrees(math.atan2(y0-y1,x1-x0))
for r in records[:2]:
    assert r['mode']=='divide' and r['points']==151 and r['cut']==.5
    assert r['location']['rect']==[63,0,2277,1080]
    dx,dy=[a-b for a,b in zip(r['last'],r['first'])]
    actual=math.degrees(math.atan2(dy,dx))
    r.update(adbDegrees=expected,restoredDegrees=actual,deltaDegrees=abs(expected-actual))
    assert r['deltaDegrees']<.1
assert records[0]['payload']==records[1]['payload'] and records[0]['payload']
assert records[0]['sha256']!=records[1]['sha256']
assert records[2]['mode']=='idle' and records[2]['points']==0 and records[2]['payload'] is None
(out/'transfer.json').write_text(json.dumps(records,indent=2))
