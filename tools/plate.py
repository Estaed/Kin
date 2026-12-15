"""Draw the plate in both themes, add the film's line to the print, reopen it."""
from camera import *
import base64,subprocess
out=root/'qa'/sys.argv[1]
target=root/'docs/img'
target.mkdir(exist_ok=True,parents=True)
subprocess.run(['node','tools/plate.mjs',sys.argv[1]],check=True,cwd=root)
with sync_playwright() as pw:
    b=launch(pw)
    reader=camera(b,1024,620,'Kin.html')
    reader.context.set_offline(True)
    reader.evaluate('window.requestAnimationFrame=()=>0')
    reader.locator('#file').set_input_files(root/'performance/Kin.wav')
    reader.wait_for_function("mode==='swim'",polling=50,timeout=8000)
    expected=reader.evaluate("JSON.stringify([drawing,cut])")
    pages={}
    for theme in ['dark','light']:
        p=b.new_page(viewport={'width':1920,'height':1080})
        p.context.set_offline(True)
        p.goto((root/'.tmp'/('call-'+theme+'.html')).as_uri())
        p.evaluate('document.fonts.ready')
        pages[theme]=p.evaluate("""()=>{
          const dims=['.manset','.alt','.capa','.kaynak','.iso-stage'].map(id=>{
            const {left,top,right,bottom}=document.querySelector(id).getBoundingClientRect()
            return {id,left,top,right,bottom}
          })
          return {dims,angle:document.querySelector('.capa-deger').textContent}
        }""")
        raw=root/'.tmp'/('paper-'+theme+'.png')
        p.screenshot(path=raw)
        p.close()
        reader.evaluate("""()=>{
          const input=document.createElement('input')
          input.type='file';input.id='plate'
          document.head.appendChild(input)
        }""")
        reader.locator('#plate').set_input_files(raw)
        pixels=reader.evaluate("""async()=>{
          const sheet=document.createElement('canvas')
          sheet.width=1920;sheet.height=1080
          const c=sheet.getContext('2d')
          const im=await createImageBitmap($('plate').files[0])
          c.drawImage(im,0,0)
          c.globalCompositeOperation='lighter'
          Portrait.stamp(c,Portrait.constellation(drawing,cut,.034))
          im.close();$('plate').remove()
          return sheet.toDataURL().split(',')[1]
        }""")
        file=target/('call-'+theme+'.png')
        file.write_bytes(base64.b64decode(pixels))
        second=camera(b,992,600,'Kin.html')
        second.context.set_offline(True)
        second.locator('#file').set_input_files(file)
        second.wait_for_function("mode==='divide'||!$('notice').hidden",polling=50)
        pages[theme]['match']=second.evaluate('JSON.stringify([drawing,cut])')==expected
        second.context.close()
        print(theme,pages[theme],flush=True)
    b.close()
(out/'diagram.json').write_text(json.dumps(pages,indent=2))
for page in pages.values():
    dims=page["dims"]
    assert page["match"] and all(a["bottom"]<=b["top"] for a,b in zip(dims[:3],dims[1:4]))
