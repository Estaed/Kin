"""Seek the local MP4. Compare independently recovered frame packets to the companion WAV."""
from camera import *
import hashlib,statistics,time
out=root/'qa'/sys.argv[1]
folder=root/sys.argv[2]
step=int(sys.argv[3]) if len(sys.argv)>3 else 1
info=json.loads((folder/'take.json').read_text())
with sync_playwright() as pw:
    browser=launch(pw)
    p=browser.new_page()
    p.context.set_offline(True)
    p.goto((root/'Kin.html').as_uri())
    p.evaluate("""()=>{
      window.requestAnimationFrame=()=>0
      const input=document.createElement('input')
      input.type='file';input.id='reel';input.multiple=true
      document.body.appendChild(input)
      window.film=document.createElement('video');film.muted=true
      window.setup=async ()=>{
        const [movie,wav]=input.files
        const packet=Record.recover(await wav.arrayBuffer())
        window.expected=JSON.stringify([packet.drawing,packet.cut])
        window.truth=Portrait.encode(packet.drawing,packet.cut)
        await new Promise((r,e)=>{
          film.onloadeddata=r;film.onerror=()=>e(Error('video decoder unavailable'))
          film.src=URL.createObjectURL(movie)
        })
        return {duration:film.duration,width:film.videoWidth,height:film.videoHeight}
      }
      window.inspectFrame=async sec=>{
        const start=performance.now()
        await new Promise((r,e)=>{
          film.onseeked=r;film.onerror=e;film.currentTime=sec
        })
        const words=Portrait.sample(film,film.videoWidth,film.videoHeight)
        let exact=false,accepted=false
        try{
          const packet=Portrait.decode(words)
          accepted=true;exact=JSON.stringify([packet.drawing,packet.cut])===expected
        }catch{}
        const wrong=truth.reduce((sum,x,i)=>sum+(x<2&&+(words[i]>0)!==x),0)
        return {exact,accepted,wrong,msec:Math.round(performance.now()-start)}
      }
    }""")
    p.locator('#reel').set_input_files([folder/'Kin.mp4',folder/'Kin.wav'])
    meta=p.evaluate('setup()')
    print(meta,flush=True)
    results=[]
    groups={}
    start=time.perf_counter()
    fps=info['fps'];length=info['frames']//len(info['light'])
    frames=sorted(set(range(0,info['frames'],step))|{info['frames']-1})
    for ix,i in enumerate(frames):
        sec=(i+.35)/fps
        row=p.evaluate('s=>inspectFrame(s)',sec)
        key=str(info['light'][i//length])
        results.append(dict(index=i,light=key,**row))
        if (ix+1)%40==0:
            print(i,key,sum(t['exact'] for t in results[-40:]),round(time.perf_counter()-start,1),flush=True)
    for amp in info['light']:
        rows=[r for r in results if r['light']==str(amp)]
        groups[str(amp)]=dict(count=len(rows),success=sum(t['exact'] for t in rows),falsePositive=sum(t['accepted'] and not t['exact'] for t in rows),
                            wrongBitsMedian=statistics.median(t['wrong'] for t in rows),failures=[t['index']%length for t in rows if not t['exact']])
    browser.close()
report=dict(file=hashlib.sha256((folder/'Kin.mp4').read_bytes()).hexdigest(),meta=meta,groups=groups,msMedian=statistics.median(t['msec'] for t in results))
print(groups)
(out/'frames.json').write_text(json.dumps(results,indent=1))
(out/'reel.json').write_text(json.dumps(report,indent=1))
