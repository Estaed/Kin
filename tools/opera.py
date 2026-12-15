from camera import *
import os,time
path=max((Path(os.environ['LOCALAPPDATA'])/'Programs/Opera').glob('*/opera.exe'),key=lambda p:tuple(map(int,p.parent.name.split('.'))))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=path,headless=True,args=['--disable-background-networking','--no-first-run','--no-default-browser-check','--disable-sync','--disable-extensions','--disable-component-update'])
    p=camera(b,1536,864,"Kin.html")
    p.context.set_offline(True)
    p.reload()
    p.set_default_timeout(5000)
    p.locator('#wave').click();p.locator('#split').click()
    result=p.evaluate("""async()=>{
       const gl=lens.gl
       let n=0,a=performance.now(),durations=[]
       const analyser=music.ac.createAnalyser(),band=new Float32Array(1024)
       music.mix.connect(analyser);let peak=0
       for(let i=0;i<2500&&(!pair.contact||pair.time<pair.contact+1);i++){
         const time=await new Promise(r=>requestAnimationFrame(()=>r(performance.now())))
         durations.push(time-a);a=time;n++
         analyser.getFloatTimeDomainData(band)
         peak=Math.max(peak,...band)
       }
       return {renderer:gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),hdr:lens.hdr,
         audio:music.ac.sampleRate,peak,errors:gl.getError(),steps:current?.steps,mode,contact:pair.contact,
         fps:n*1000/durations.reduce((a,b)=>a+b),n,p95:durations.sort((a,b)=>a-b)[Math.floor(.95*n)]}
    }""")
    result['version']=path.parent.name
    import hashlib
    result['release']=hashlib.sha256((root/'Kin.html').read_bytes()).hexdigest()
    assert result['contact'] and result['peak']>0 and result['errors']==0
    print(result,flush=True)
    out=root/'qa'/sys.argv[1]
    p.screenshot(path=out/'opera.png')
    (out/'opera.json').write_text(json.dumps(result,indent=2))
    b.close()
