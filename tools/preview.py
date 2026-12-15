"""Open moving images as files. Test their first frame independently of animation playback."""
from camera import *
from hashlib import sha256
import subprocess
out=root/'qa'/sys.argv[1]
expect=json.loads((out/'hand.json').read_text())['signature']
work=root/'.tmp/front'
files=[Path(x) for x in sys.argv[2:]]
results=[]
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b,960,660,'Kin.html')
    p.context.set_offline(True)
    p.evaluate("""()=>{
      window.requestAnimationFrame=()=>0
      const u=document.createElement('input');u.type='file';u.id='a';document.head.appendChild(u)
    }""")
    for file in files:
        f=(root/file).resolve()
        p.keyboard.press('r')
        p.locator('#a').set_input_files(f)
        q=p.evaluate("""async()=>{
          const file=$('a').files[0],im=await createImageBitmap(file)
          const {width,height}=im;im.close()
          let where='',signature=''
          try{const r=await Portrait.load(file);signature=JSON.stringify([r.drawing,r.cut])}catch(e){where=e.message}
          await openKin(file)
          paint()
          return {width,height,where,signature,player:mode==='divide'?JSON.stringify([drawing,cut]):'',mode}
        }""")
        for key in ['signature','player']:
            q[key]=sha256(q[key].encode()).hexdigest() if q[key] else None
        meta=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_entries','stream=duration,nb_frames,codec_name,width,height','-of','json',f]))['streams'][0]
        q.update(name=f.name,bytes=f.stat().st_size,expected=expect,match=q['signature']==expect,opened=q['player']==expect,stream=meta)
        print(f.name,q['bytes'],q['width'],q['match'],q['opened'],meta,flush=True)
        if q['opened']:p.screenshot(path=out/'reopened.png')
        results.append(q)
    b.close()
(out/'gif.json').write_text(json.dumps(results,indent=1))
