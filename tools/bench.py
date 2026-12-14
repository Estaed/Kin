from camera import *
def run(p,wake):
    if not wake:p.evaluate('()=>{current.step=current.draw=()=>{}}')
    p.locator('#wave').click()
    p.locator('#split').click()
    return p.evaluate("""async()=> {
      const analyser=music.ac.createAnalyser();music.mix.connect(analyser)
      const wave=new Float32Array(analyser.fftSize)
      let output=[],last=performance.now(),peak=0
      for(let i=0;i<165;i++){
        let n=await new Promise(r=>requestAnimationFrame(()=>r(performance.now())))
        if(i>=15)output.push(n-last)
        last=n
        analyser.getFloatTimeDomainData(wave)
        for(const a of wave)peak=Math.max(peak,Math.abs(a))
      }
      output.sort((a,b)=>a-b)
      return {renderer:lens.gl.getParameter(lens.gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),
        fps:150000/output.reduce((a,b)=>a+b),p95ms:output[142],median:output[75],peak,sampleRate:music.ac.sampleRate,error:lens.gl.getError(),
        displacement:pair.farthest,steps:current.steps}
    }""")
if __name__=='__main__':
    with sync_playwright() as pw:
        b=launch(pw)
        data={}
        for wet in [True,False]:
            p=camera(b,1536,864)
            result=run(p,wet)
            data['wet' if wet else 'dry']=result
            p.close()
        print(data)
        (root/'qa'/sys.argv[1]/'bench.json').write_text(json.dumps(data,indent=2))
        b.close()
