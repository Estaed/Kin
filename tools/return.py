from camera import *
out=root/'qa'/sys.argv[1]
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b,1220,740)
    p.evaluate('window.requestAnimationFrame=()=>0')
    p.wait_for_timeout(100)
    result=p.evaluate("""()=>{
        ink(waveLine());release()
        while(pair.phrase||after.reader)tick()
        after.advance(0)
        if(!after.visible)throw Error("No acoustic field")
        const gl=lens.gl
        function read(){
          const a=new Int32Array(65536)
          gl.bindFramebuffer(gl.FRAMEBUFFER,after.maps[after.index].fb)
          gl.readPixels(0,0,256,128,gl.RG_INTEGER,gl.INT,a)
          return a
        }
        const a=read()
        after.advance(180)
        const b=read()
        after.advance(0)
        const c=read()
        after.advance(180)
        gl.bindTexture(gl.TEXTURE_2D,after.maps[after.index].tex)
        const bit=b.slice(0,2);bit[0]^=1
        gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,1,1,gl.RG_INTEGER,gl.INT,bit)
        after.advance(0)
        const d=read()
        release()
        return {count:a.length,changed:a.filter((v,i)=>v!==b[i]).length,restoredErrors:a.filter((v,i)=>v!==c[i]).length,ablation:a.filter((v,i)=>v!==d[i]).length,error:gl.getError()}
    }""")
    print(result)
    (out/'shear.json').write_text(json.dumps(result,indent=2))
    p.evaluate('()=>{while(!pair.contact&&pair.ticks<3000)tick();paint()}')
    for i,frame in enumerate([0,45,100,160,220,300,360,441]):
        p.evaluate('frame=>{while(pair.ticks<Math.round(90*pair.contact)+frame)tick();paint()}',frame)
        p.screenshot(path=out/('light%d.png'%i))
    b.close()
