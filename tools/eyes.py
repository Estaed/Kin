"""Hold out whole drawings, compare image readers after real codec damage."""
from camera import *
import cv2,base64,statistics
tmp=root/'.tmp/plates'
out=root/'qa'/sys.argv[1]
data=json.loads((tmp/'data.json').read_text())

def examples():
    for i in range(45,60):
        path=tmp/('%02d.png'%i)
        yield 'png',i,path.read_bytes()
        img=cv2.imread(str(path))
        for width,q in [(1920,80),(1280,80),(960,85),(960,75)]:
            frame=cv2.resize(img,(width,width*9//16),interpolation=cv2.INTER_AREA)
            yield f'jpeg{width}-{q}',i,cv2.imencode('.jpg',frame,[cv2.IMWRITE_JPEG_QUALITY,q])[1]
    for path in sorted(tmp.glob('w*.mp4')):
        cap=cv2.VideoCapture(str(path))
        for i in range(60):
            ok,frame=cap.read()
            assert ok
            if i>=45:yield path.stem,i,cv2.imencode('.png',frame)[1]
        cap.release()

with sync_playwright() as pw:
    b=launch(pw);p=b.new_page()
    for f in ['water','record','retina','parity','portrait']:
        p.add_script_tag(path=root/('src/'+f+'.js'))
    p.evaluate("""()=>{
      const buffer=document.createElement('canvas')
      buffer.width=1920;buffer.height=1080
      const g=buffer.getContext('2d',{willReadFrequently:true})
      window.verify=async ({image,labels,bytes})=>{
        const bytesOf=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0))
        const im=await createImageBitmap(new Blob([bytesOf(image)]))
        g.drawImage(im,0,0,1920,1080)
        im.close()
        const rgba=g.getImageData(0,0,1920,1080).data,truth=bytesOf(labels)
        const results={}
        for(const method of ['measure','read']){
          const start=performance.now()
          const score=Portrait[method](rgba)
          let exact=false
          try{
            const packet=Record.pack(Portrait.decode(score))
            exact=btoa(String.fromCharCode(...packet))===bytes
          }catch{}
          const ms=Math.round((performance.now()-start)*10)/10
          const wrong=truth.reduce((n,t,i)=>n+(t<2&&+(score[i]>0)!==t),0)
          results[method]={exact,wrong,ms}
        }
        return results
      }
    }""")
    records=[]
    for kind,k,frame in examples():
        r=p.evaluate('e=>verify(e)',dict(**data[k],image=base64.b64encode(frame).decode()))
        records.append(dict(scene=k,codec=kind,amp=data[k]['amp'],**r))
    b.close()
(out/'eyes.json').write_text(json.dumps(records,indent=1))
def report(rows):
    return {key:dict(success=sum(t[key]['exact'] for t in rows),count=len(rows),
                     BER=round(statistics.mean(t[key]['wrong'] for t in rows)/17202,5),
                     median_ms=round(statistics.median(t[key]['ms'] for t in rows),2)) for key in ['measure','read']}
summary=dict(all=report(records))
for group in ['codec','amp']:
    for v in sorted({t[group] for t in records}):
        summary[str(v)]=report([t for t in records if t[group]==v])
(out/'comparison.json').write_text(json.dumps(summary,indent=1))
for key,v in summary.items():print(key,v)
