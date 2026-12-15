"""Trace the actual callback clock around a cold or warm release, including Web Audio."""
from camera import *
import statistics
out=root/'qa'/sys.argv[1]
name=sys.argv[2]
setup="""()=>{
  let calls={},frames=[],t0=performance.now(),last=t0,go=0
  const timed=(obj,key,id=key)=>{
    const original=obj[key]
    if(!original)return
    obj[key]=function(...args){
      const n=performance.now(),tick=pair?.ticks||0
      const x=original.apply(this,args)
      const d=performance.now()-n
      if(key==='release')go=n
      ;(calls[id]||=[]).push([d,tick])
      return x
    }
  }
  timed(window,'tick');timed(window,'paint');timed(window,'release')
  timed(Mind.School.prototype,'learn')
  timed(Overtone,'sing');timed(after,'tick','fft+shear')
  if(current)timed(current,'step')
  timed(Score.Orchestra.prototype,'play')
  timed(Tide.Pair.prototype,'tick','physics')
  const a=()=>{const t=performance.now();if(go)frames.push([t-last,pair?.ticks||0]);last=t;requestAnimationFrame(a)}
  requestAnimationFrame(a)
  window.collect=()=>{
    let summary={frames:frames.length}
    for(const [k,v] of Object.entries({...calls,clock:frames})){
      v.sort((a,b)=>b[0]-a[0]);const total=v.reduce((s,x)=>s+x[0],0)
      summary[k]={n:v.length,max:v[0],p95:v[Math.floor(v.length*.05)][0],over40:v.filter(x=>x[0]>40).slice(0,10),ms:Math.round(total)}
    }
    const gl=lens.gl
    summary.gpu=gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)
    summary.cells=after.cells
    summary.audio=music?.ac.state
    summary.wall=performance.now()-go
    summary.simTime=pair.time
    return summary
  }
}"""
results=[]
with sync_playwright() as pw:
    b=launch(pw)
    for i in range(3):
        page=b.new_page(viewport={'width':1536,'height':864})
        page.context.set_offline(True)
        page.goto((root/'Kin.html').as_uri())
        page.evaluate('document.fonts.ready')
        page.evaluate(setup)
        page.locator('#wave').click()
        page.wait_for_timeout(250)
        page.locator('#split').click()
        page.wait_for_function('pair&&pair.time>2.6',timeout=18000)
        r=page.evaluate('collect()')
        print(i,[(k,round(v['max'][0],2),v['max'][1])for k,v in r.items()if type(v)==dict],r['wall'],flush=True)
        results.append(r)
        page.close()
    b.close()
(out/(name+'.json')).write_text(json.dumps(results,indent=1))
