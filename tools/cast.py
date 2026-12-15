"""Rebuild a performance from a film and read the posed 3D surfaces off the GPU."""
from camera import *
import base64,numpy as np
out=root/'qa'/sys.argv[1]
data=root/'.tmp/cast'
data.mkdir(parents=True,exist_ok=True)
frame=float(sys.argv[2]) if len(sys.argv)>2 else 7.15
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b,1920,1080,'Kin.html')
    p.context.set_offline(True)
    p.evaluate('window.requestAnimationFrame=()=>0')
    p.wait_for_timeout(100)
    p.locator('#file').set_input_files(root/'performance/Kin.mp4')
    p.wait_for_function("mode==='divide'",polling=60,timeout=10000)
    report=p.evaluate("""n=>{
      release();t=0;music.stop();music=null
      while(pair.ticks<n)tick()
      paint()
      for(const e of document.querySelectorAll('header,footer,#notice'))e.hidden=true
      const gl=lens.gl
      const prog=lens.compile(Tissue.vertex,Tissue.fragment)
      gl.transformFeedbackVaryings(prog,['world'],gl.INTERLEAVED_ATTRIBS)
      gl.linkProgram(prog)
      if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(prog))
      gl.useProgram(prog)
      let uniform=name=>gl.getUniformLocation(prog,name)
      gl.enable(gl.RASTERIZER_DISCARD)
      const chunk=193*33*3
      const buf=gl.createBuffer()
      gl.bindBuffer(gl.TRANSFORM_FEEDBACK_BUFFER,buf)
      gl.bufferData(gl.TRANSFORM_FEEDBACK_BUFFER,chunk*17*4,gl.STREAM_READ)
      gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER,0,buf)
      const bodies=[]
      const result=new Float32Array(chunk*27*2)
      let offset=0
      for(const k of pair.kids){
        const pts=k.points().map(screen).map(gpu)
        const len=k.size*view[2]*D
        const pars={lengthPx:len,phase:k.w.phase,gene:k.w.body.hash/4294967296,born:pair.grow,time:t}
        gl.uniform2fv(uniform('spine'),pts.flat())
        gl.uniform3fv(uniform('traits'),k.w.body.traits)
        gl.uniform2f(uniform('resolution'),W,H)
        for(const [key,val] of Object.entries(pars))gl.uniform1f(uniform(key),val)
        for(let layer=0;layer<=10;layer++){
          const count=layer===10?17:1
          gl.uniform1i(uniform('layer'),layer)
          gl.beginTransformFeedback(gl.POINTS)
          gl.drawArraysInstanced(gl.POINTS,0,193*33,count)
          gl.endTransformFeedback()
          gl.getBufferSubData(gl.TRANSFORM_FEEDBACK_BUFFER,0,result,offset,chunk*count)
          offset+=chunk*count
        }
        bodies.push({...pars,hash:k.w.body.hash,traits:k.w.body.traits})
      }
      gl.disable(gl.RASTERIZER_DISCARD)
      window.vertexBytes=new Uint8Array(result.buffer)
      return {tick:n,bodies,width:W,height:H,error:gl.getError(),bytes:vertexBytes.length,vertices:offset/3}
    }""",round((frame-3)*90))
    print(report,flush=True)
    assert report['error']==0
    p.screenshot(path=out/'live.png')
    with (data/'both.bin').open('wb') as f:
        for i in range(0,report['bytes'],491520):
            chunk=p.evaluate("""i=>{
              const d=vertexBytes.subarray(i,i+491520);let s=''
              for(let j=0;j<d.length;j+=32768)s+=String.fromCharCode(...d.subarray(j,j+32768))
              return btoa(s)
            }""",i)
            f.write(base64.b64decode(chunk))
    b.close()
points=np.fromfile(data/'both.bin',dtype='<f4').reshape(2,27,33,193,3)
assert np.isfinite(points).all() and np.min(points.std((2,3))[:,:6,2])>0
report['bounds']=[points.min((1,2,3)).tolist(),points.max((1,2,3)).tolist()]
for path in [out,data]:(path/'geometry.json').write_text(json.dumps(report,indent=2))
