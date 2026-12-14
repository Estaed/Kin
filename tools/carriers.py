from camera import *
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b)
    p.evaluate('window.requestAnimationFrame=()=>0')
    original=(root/'src/record.js').read_text()
    p.evaluate("""async()=>{
      const drawing=Record.round(Tide.normalized(waveLine())),cut=.45
      const random=Water.random(13)
      window.hands=Array.from({length:7},(_,i)=>Record.pack({drawing,cut,moves:Array.from({length:360},()=>[random()*3,random()-.5])}))
      window.audio=await Score.render(new Tide.Pair(drawing,cut),14)
    }""")
    data=[]
    for a in [.000055,.000020,.000014,.000010,.000008,.000006,.000004]:
        p.evaluate(original.replace('const amplitude=.000014','const amplitude='+str(a)))
        d=p.evaluate("""amp=>{
            const result={amp,exact:0,mono:0,corrected:0}
            for(const hand of hands){
              const file=Record.wav(audio,hand),pcm=new Int16Array(file,44)
              try{Record.recover(file);result.exact++}catch{}
              let power=0
              for(let i=0;i<pcm.length;i+=2){
                 power+=(pcm[i]/32767-audio[0][i/2]*.93)**2
                 pcm[i]=pcm[i+1]=Math.round((pcm[i]+pcm[i+1])*.255)
              }
              result.errorDB=10*Math.log10(power/(pcm.length/2))
              try{result.corrected+=Record.recover(file).repairs;result.mono++}catch{}
            }
            return result
        }""",a)
        print(d);data.append(d)
    b.close()
    (root/'qa/r16/tones.json').write_text(json.dumps(data,indent=1))
