from camera import *
import numpy as np, wave,base64
if __name__=='__main__':
    with sync_playwright() as pw:
        b=launch(pw)
        p=camera(b,850,480)
        data={}
        for mode in ['fixed','responsive']:
            settings=p.evaluate("""async fixed=>{
              window.requestAnimationFrame=()=>0
              const example=new Tide.Pair(waveLine())
              const [a,b]=await Score.render(example,16,fixed)
              window.pcm=new Int16Array(a.length*2)
              let peak=0
              for(let i=0;i<a.length;i++){
                pcm[i*2]=a[i]*32767;pcm[i*2+1]=b[i]*32767
                peak=Math.max(peak,Math.abs(a[i]),Math.abs(b[i]))
              }
              return {peak,bytes:pcm.byteLength,contact:example.contact}
            }""",mode=='fixed')
            raw=b''.join(base64.b64decode(p.evaluate("n=>btoa(String.fromCharCode(...new Uint8Array(pcm.buffer).subarray(n,n+49152)))",i)) for i in range(0,settings['bytes'],49152))
            channels=np.frombuffer(raw,'<i2').reshape(-1,2)/32767.
            settings.update(db=float(20*np.log10(np.mean(channels**2)**.5)),corr=float(np.corrcoef(channels.T)[0,1]))
            with wave.open('qa/r10/'+mode+'.wav','wb') as f:
                f.setparams((2,2,24000,0,'NONE','NONE'))
                f.writeframes(raw)
            data[mode]=settings
        (root/'qa/r10/levels.json').write_text(json.dumps(data,indent=2))
        print(data)
        b.close()
