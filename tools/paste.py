"""Dispatch intentional paste events using image files, without touching the OS clipboard."""
from camera import *
import hashlib
folder=root/'qa'/sys.argv[1]
cases=['window0.png','window2.png','inset0.png','inset1.png','inset2.png','inset3.png','../r23/stage1440.png']
data=json.loads((folder/'screens.json').read_text())['inputs']
digests=[data[k]['expected'] for k in [0,6,-4,-3,-2,-1]]+[None]
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b,1440,900,'Kin.html')
    p.context.set_offline(True)
    p.evaluate("""()=>{
        window.requestAnimationFrame=()=>0
        const input=document.createElement('input');input.type='file';input.id='example'
        input.onchange=()=>{
          const bundle=new DataTransfer()
          bundle.items.add(input.files[0])
          hand.dispatchEvent(new ClipboardEvent('paste',{cancelable:true,bubbles:true,clipboardData:bundle}))
        }
        document.head.appendChild(input)
    }""")
    entries=[]
    for name,expected in zip(cases,digests):
        p.keyboard.press('r')
        p.locator('#example').set_input_files(folder/name)
        p.wait_for_function("mode==='divide'||!$('notice').hidden",polling=40,timeout=5000)
        got=hashlib.sha256(p.evaluate('JSON.stringify([drawing,cut])').encode()).hexdigest() if p.evaluate("mode==='divide'") else None
        entries.append({'name':name,'digest':got,'expected':expected,'match':got==expected})
    b.close()
print([item['match'] for item in entries])
(folder/'paste.json').write_text(json.dumps(entries,indent=1))
assert all(item['match'] for item in entries)
