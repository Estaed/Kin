"""Feed the edition real files through its drop handler. Match the shape and split exactly."""
from camera import *
from hashlib import sha256
out=root/'qa'/sys.argv[1]
folder=root/sys.argv[2]
negative=root/sys.argv[3] if len(sys.argv)>3 else None
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b,1280,800,'Kin.html');p.context.set_offline(True)
    p.evaluate("""()=>{
      window.requestAnimationFrame=()=>0
      const input=document.createElement('input');input.type='file';input.id='drop'
      input.onchange=()=>{
        const files=new DataTransfer()
        files.items.add(input.files[0])
        window.dispatchEvent(new DragEvent('drop',{dataTransfer:files,cancelable:true}))
        input.value=''
      }
      document.head.appendChild(input)
    }""")
    def drop(file):
        p.evaluate("()=>{$('notice').hidden=true}")
        p.locator('#drop').set_input_files(file)
        p.wait_for_function("mode==='divide'||!$('notice').hidden",polling=60,timeout=15000)
        return p.evaluate("({mode,message:$('notice').hidden?'':$('notice').textContent})")
    def line():return sha256(p.evaluate("JSON.stringify([drawing,cut])").encode()).hexdigest()
    report={}
    if negative:
        report['original']=drop(negative)
        assert report['original']['mode']=='idle'
    report['song']=drop(folder/'Kin.wav')
    report['song']['digest']=line()
    p.keyboard.press('r')
    report['video']=drop(folder/'Kin.mp4')
    report['video']['digest']=line()
    p.evaluate('paint()')
    p.screenshot(path=out/'split.png')
    report['match']=report['song']['digest']==report['video']['digest'] and report['video']['mode']=='divide'
    (out/'drop.json').write_text(json.dumps(report,indent=2))
    print(report)
    b.close()
assert report['match']
