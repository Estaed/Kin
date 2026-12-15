"""Hold the first 12 seconds, including every gesture byte, fixed. Swap only the last five."""
from camera import *
import base64, hashlib, numpy as np, cv2, wave
from scipy.signal import stft
out=root/'qa'/sys.argv[1]
if len(sys.argv)>2:
    out=out/sys.argv[2];out.mkdir(exist_ok=True)
orig=root/'qa/r32/unmarked.wav'
alt=root/'.tmp/band/3.wav'
if not alt.exists():raise SystemExit('Run python tools/band.py in a separate QA directory first.')
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b,1280,720,'Kin.html')
    p.context.set_offline(True)
    p.evaluate('window.requestAnimationFrame=()=>0')
    p.wait_for_timeout(80)
    p.locator('#file').set_input_files(orig)
    p.wait_for_function("mode==='swim'",polling=30)
    n=p.evaluate("""async ()=>{
      const r=await Record.compose({drawing,cut,moves:[]},17)
      window.songBytes=new Uint8Array(r);return r.byteLength
    }""")
    head=b''.join(base64.b64decode(p.evaluate('n=>btoa(String.fromCharCode(...songBytes.subarray(n,n+49152)))',n)) for n in range(0,n,49152))
    p.close()
    cut=-5*24000*4
    cases={'original':head,'spiral':head[:cut]+alt.read_bytes()[cut:],'blank':head[:cut]+orig.read_bytes()[cut:]}
    result={};shots=[]
    for name,data in cases.items():
        file=out/(name+'.wav')
        file.write_bytes(data)
        assert len(data)==len(head) and data[:cut]==head[:cut]
        p=b.new_page(viewport={'width':1280,'height':720})
        p.context.set_offline(True)
        p.add_init_script('window.requestAnimationFrame=()=>0')
        p.goto((root/'Kin.html').as_uri())
        p.evaluate('document.fonts.ready')
        p.locator('#file').set_input_files(file)
        p.wait_for_function("mode==='swim'",polling=30,timeout=10000)
        p.evaluate("$('notice').hidden=true")
        r=p.evaluate("""()=>{
          let time=0,maxMs=0
          while(!pair.contact&&pair.ticks<2700){
            const scan=!!after.reader,t0=performance.now();tick()
            if(scan){const elapsed=performance.now()-t0;time+=elapsed;maxMs=max(maxMs,elapsed)}
          }
          paint()
          return {body:pair.kids.map(k=>k.w.body.hash),meet:pair.contact,where:pair.meeting,
            controls:moves.filter(Boolean).length,cells:after.cells,visible:after.visible,scanTicksMs:time,worstMs:maxMs}
        }""")
        assert r['meet']
        p.evaluate('()=>{for(let i=0;i<240;i++)tick();paint()}')
        p.screenshot(path=out/(name+'.png'))
        shots.append(cv2.imread(str(out/(name+'.png'))))
        r.update(prefix=hashlib.sha256(data[:cut]).hexdigest(),suffix=hashlib.sha256(data[cut:]).hexdigest())
        x=np.frombuffer(data[cut:],'<i2').astype(float).reshape(-1,2)/32768
        _,_,z=stft(x.T,24000,nperseg=2048,noverlap=2048-375)
        z=abs(z[:,686:943,32:289])
        r['scipyCells']=int((z>3.8e-6).sum())
        assert abs(r['scipyCells']-r['cells'])<3
        r['gl']=p.evaluate('lens.gl.getError()')
        assert r['gl']==0
        result[name]=r
        print(name,r,flush=True)
        p.close()
    b.close()
for k in ['body','meet','where','controls','prefix']:
    assert len(set(str(r[k]) for r in result.values()))==1
assert result['blank']['cells']==0 and min(result[i]['cells'] for i in ('original','spiral'))>1000
# The image differences are evaluated inside the play area, away from the controls.
for name,shot in zip(cases,shots):
    diff=cv2.absdiff(shot,shots[-1])[80:575].max(2)
    result[name]['pixelsOver24']=int((diff>24).sum())
    if name!='blank':assert result[name]['pixelsOver24']>3000
    cv2.imwrite(str(out/(name+'-difference.png')),diff)
(out/'splice.json').write_text(json.dumps(result,indent=2))
