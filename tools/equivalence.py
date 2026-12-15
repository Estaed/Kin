"""Compare two Chromium renders with a worker bypass and the previous release."""
from camera import *
import base64,numpy as np
out=root/'qa'/sys.argv[1]
old=root/'qa/r33/original.wav'
def render(b,bypass=False):
    p=b.new_page()
    p.context.set_offline(True)
    if bypass:p.add_init_script('window.Worker=undefined')
    p.goto((root/'Kin.html').as_uri())
    p.wait_for_timeout(1250)
    p.locator('#file').set_input_files(old)
    p.wait_for_function("mode==='swim'",polling=30)
    n=p.evaluate("""async ()=>{
      const r=await Record.compose({drawing,cut,moves:[]},17)
      window.songBytes=new Uint8Array(r);return r.byteLength
    }""")
    raw=b''.join(base64.b64decode(p.evaluate('n=>btoa(String.fromCharCode(...songBytes.subarray(n,n+49152)))',n)) for n in range(0,n,49152))
    p.close()
    return raw
def diff(a,b):
    x,y=[np.frombuffer(d[44:],'<i2').astype(float) for d in (a,b)]
    d=np.abs(x-y)
    return dict(samples=len(x),different=int((d>0).sum()),maxLSB=int(d.max()),correlation=float(np.corrcoef(x,y)[0,1]),rmsLSB=float(np.sqrt((d**2).mean())))
with sync_playwright() as pw:
    b=launch(pw)
    x,y,z=render(b),render(b),render(b,True)
    b.close()
def read(p):return json.loads(p.read_text('utf-8-sig'))
a,b=(read(p/'stress.json')['results'] for p in [root/'qa/r28',out])
report=dict(stressSame=a==b,stressCount=len(a),ba=diff(old.read_bytes(),(out/'original.wav').read_bytes()),before=diff(old.read_bytes(),x),repeated=diff(x,y),noWorker=diff(x,z))
print(report)
(out/'comparison.json').write_text(json.dumps(report,indent=2))
