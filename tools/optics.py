from camera import *
out=root/'qa'/sys.argv[1]
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b,1920,1080)
    p.evaluate('window.requestAnimationFrame=()=>0')
    p.wait_for_timeout(70)
    p.add_script_tag(path=root/'src/portrait.js')
    p.evaluate("""()=>{
      ink(waveLine());release()
      music=null
      window.capture=async (amp,scale,q)=>{
        let buffer=document.createElement('canvas')
        buffer.width=1920;buffer.height=1080
        let g=buffer.getContext('2d',{willReadFrequently:true})
        const marks=Portrait.constellation(drawing,cut,amp)
        g.drawImage(lens.canvas,0,0)
        g.drawImage(hand,0,0)
        g.drawImage(marks,0,0)
        if(q){
          let small=document.createElement('canvas');small.width=Math.floor(1920*scale);small.height=Math.floor(1080*scale)
          const sc=small.getContext('2d');sc.imageSmoothingQuality='high';sc.drawImage(buffer,0,0,small.width,small.height)
          const im=await createImageBitmap(await new Promise(r=>small.toBlob(r,'image/jpeg',q)))
          g.drawImage(im,0,0,1920,1080);im.close()
        }
        const f=Portrait.measure(g.getImageData(0,0,1920,1080).data)
        const raw=Portrait.encode(drawing,cut)
        const bits=raw.reduce((n,x,i)=>n+(x<2&&+(f[i]>0)!==x),0)
        let exact=false
        try{const rec=Portrait.decode(f);exact=JSON.stringify(rec.drawing)===JSON.stringify(drawing)}catch{}
        if(amp===.115&&!q){
          document.querySelector('#ocean').hidden=true
          buffer.style.width='100vw';buffer.style.height='100vh'
          document.body.appendChild(buffer);window.still=buffer
        }
        return {amp,scale,q,bits,exact}
      }
    }""")
    results=[]
    for tick in [260,610,867,1010]:
        p.evaluate('n=>{while(pair.ticks<n)tick();paint()}',tick)
        for amp in [.058,.085,.115,.15]:
            for scale,q in [(1,0),(1,.8),(.667,.8),(.5,.85)]:
                s=p.evaluate("p=>capture(...p)",[amp,scale,q])
                results.append(dict(tick=tick,**s))
                if amp==.115 and not q:
                    p.screenshot(path=out/('plate%d.png'%tick))
                    p.evaluate("still.remove();document.querySelector('#ocean').hidden=false")
        print(tick,' '.join(str(r['bits'])+('+' if r['exact'] else '-') for r in results[-16:]),flush=True)
    (out/'optics.json').write_text(json.dumps(results,indent=1))
    b.close()
