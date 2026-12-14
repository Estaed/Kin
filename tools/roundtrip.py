from camera import *
from walk import stroke
import wave, numpy as np, hashlib,subprocess
out=root/'qa'/sys.argv[1]
def fingerprint(p):
    return p.evaluate('''()=>({
        generation:pair.kids.map(k=>k.mind.generation),
        contact:pair.contact,at:pair.meeting,
        hashes:pair.kids.map(k=>k.w.body.hash),
        cut:pair.cut, ticks:pair.ticks,
        moves:moves.filter(Boolean).length,stroke:drawing.length,
        rewards:pair.kids.map(k=>k.mind.report().score)
    })''')
def settle(p,hold=False):
    p.evaluate("""hold=>{
      for(let i=0;i<4200&&!pair.contact;i++){
        if(hold)pointer=i>=345&&i<=525?[662,140]:null
        tick()
      }
      paint()
    }""",hold)
    assert p.evaluate('mode')=='meet'
    return fingerprint(p)
def wav(target,x):
    with wave.open(str(target),'wb') as w:
        w.setparams((1,2,24000,0,'NONE','NONE'));w.writeframes(x.astype('<i2').tobytes())
def run(pw):
    b=launch(pw)
    p=camera(b,1024,680,'Kin.html')
    p.context.set_offline(True)
    p.reload()
    p.evaluate('window.requestAnimationFrame=()=>0')
    p.wait_for_timeout(60)
    stroke(p)
    p.keyboard.press('ArrowLeft')
    p.keyboard.press('ArrowLeft')
    p.locator('#split').click(timeout=5000)
    original=settle(p,True)
    path=out/'memory.wav'
    p.set_default_timeout(12000)
    with p.expect_download() as d:
        p.locator('#save').click()
    d.value.save_as(path)
    b.close()
    with wave.open(str(path)) as w:
        x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float).reshape(-1,2)
    plain=x.mean(axis=1)
    y=plain*.51
    wav(out/'mono.wav',y)
    z=y.copy(); basis=np.cos(2*np.pi*(np.arange(256)*70/256))
    lane=z[2*320+32:2*320+288]
    lane-=basis*4*np.sign(np.dot(lane,basis))
    wav(root/'.tmp/correct.wav',z)
    y[3200:3850]=0
    wav(root/'.tmp/gap.wav',y)
    wav(root/'.tmp/empty.wav',np.zeros(len(y)))
    b=launch(pw)
    report={'original':original,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'peak':float(np.abs(x).max()/32768)}
    for label,test in [('stereo',path),('mono',out/'mono.wav'),('error',root/'.tmp/correct.wav'),('gap',root/'.tmp/gap.wav'),('silence',root/'.tmp/empty.wav'),('music',root/'qa/r10/fixed.wav')]:
        p=camera(b,880,640,'Kin.html')
        p.context.set_offline(True)
        p.reload()
        p.evaluate('window.requestAnimationFrame=()=>0')
        p.wait_for_timeout(75)
        p.locator('#file').set_input_files(test)
        p.wait_for_function("!document.querySelector('#notice').hidden",polling=50,timeout=4000)
        result={'message':p.locator('#notice').inner_text()}
        if p.evaluate("mode==='swim'"):
            result['recreated']=settle(p)
            result['equal']=result['recreated']==original
        print(label,result.get('equal'),result['message'])
        report[label]=result
        p.close()
    b.close()
    (out/'decode.json').write_text(json.dumps(report,indent=1))
    return report
if __name__=='__main__':
    with sync_playwright() as pw:run(pw)
