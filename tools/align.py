from camera import *
from lattice import cases,work,cv2
import time
out=root/'qa'/sys.argv[1]
source=root/'index.html'
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b,1250,760)
    p.context.set_offline(True)
    p.evaluate('window.requestAnimationFrame=()=>0')
    if not p.evaluate("typeof Register==='object'"):
        for path in ['src/spectrum.js','src/register.js']:p.add_script_tag(path=root/path)
    p.evaluate("""()=>{
      const test=document.createElement('input');test.type='file';test.id='locate'
      document.head.appendChild(test)
      window.measure=async()=>{
        const im=await createImageBitmap(test.files[0]),w=im.width,h=im.height
        const c=document.createElement('canvas')
        c.width=w;c.height=h
        const g=c.getContext('2d',{willReadFrequently:true})
        g.drawImage(im,0,0)
        const start=performance.now(),box=Register.locate(g.getImageData(0,0,w,h).data,w,h)
        const out={box,ms:performance.now()-start}
        function trial(x,y,w,h){
          c.width=1920;c.height=1080
          g.drawImage(im,x,y,w,h,0,0,1920,1080)
          const score=Portrait.read(g.getImageData(0,0,1920,1080).data)
          try{
            const info=Portrait.decode(score)
            return JSON.stringify([info.drawing,info.cut])
          }catch{return null}
        }
        out.direct=trial(0,0,w,h)
        out.result=box&&trial(...box.rect)
        im.close()
        return out
      }
    }""")
    import hashlib
    results=[];ref=None
    for name,frame,truth in cases():
        f=work/'query.png'
        cv2.imwrite(str(f),frame)
        p.locator('#locate').set_input_files(f)
        r=p.evaluate('measure()')
        r.update(name=name,truth=truth)
        for k in ['direct','result']:
            if r[k]:r[k]=hashlib.sha256(r[k].encode()).hexdigest()
        if name.endswith('original'):ref=r['direct']
        r['match']=bool(ref and r['result']==ref)
        results.append(r)
        box=r['box']
        print(name,r['match'],round(r['ms']),([b-a for a,b in zip(truth,box['rect'])],round(box['best'],2)) if box else None,flush=True)
        (out/'locate.json').write_text(json.dumps(results,indent=1))
    b.close()
