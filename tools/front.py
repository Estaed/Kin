"""Record a second hand from the real UI. Its opening frame carries the line like the film."""
from camera import *
import math,subprocess,hashlib
out=root/'qa'/sys.argv[1]
work=root/'.tmp/front'
work.mkdir(exist_ok=True,parents=True)
if len(sys.argv)==2:
    with sync_playwright() as pw:
        b=launch(pw)
        p=b.new_page(viewport={'width':920,'height':558},device_scale_factor=2)
        p.context.set_offline(True)
        p.add_init_script('window.requestAnimationFrame=()=>0')
        p.goto((root/'Kin.html').as_uri())
        p.evaluate('document.fonts.ready')
        p.evaluate('()=>{t=0;paint()}')
        for j in range(90):
            q=(.5+j/89)*math.pi*2
            x=460+round(130*math.sin(q)**3)
            y=240-round(8*(13*math.cos(q)-5*math.cos(2*q)-2*math.cos(3*q)-math.cos(4*q)))
            p.mouse.move(x,y)
            if not j:p.mouse.down()
        p.mouse.up()
        assert p.evaluate('mode')=='divide'
        p.evaluate("""()=>{
          const c=Portrait.constellation(drawing,cut,.036)
          c.id='plankton';stage.insertBefore(c,hand);paint()
        }""")
        signature=hashlib.sha256(p.evaluate('JSON.stringify([drawing,cut])').encode()).hexdigest()
        p.screenshot(path=out/'first.png')
        box=p.locator('#split').bounding_box()
        p.mouse.click(box['x']+box['width']/2,box['y']+box['height']/2)
        p.mouse.move(9,9)
        p.evaluate("""()=>{music.stop();music=null}""")
        frames=0
        for j in range(264):
            stop=p.evaluate("""n=>{
              while(pair.ticks<n)tick()
              paint()
              return pair.contact&&pair.time>pair.contact+3.27
            }""",j*6)
            p.screenshot(path=work/f'{j:04}.jpg',type='jpeg',quality=95)
            frames+=1
            if j%40==0:print(j,flush=True)
            if stop:break
        meta=p.evaluate('({contact:pair.contact,steps:pair.ticks,renderer:lens.gl.getParameter(lens.gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL)})')
        assert stop and meta['contact']
        meta.update(frames=frames,signature=signature)
        (out/'hand.json').write_text(json.dumps(meta,indent=2))
        print(meta,flush=True)
        b.close()
meta=json.loads((out/'hand.json').read_text())
def encode(width,rate,colors=256,pace=1):
    gif=work/(str(width)+'.gif')
    chain=(f'[0:v]scale={width}:-2:flags=lanczos,setsar=1,format=rgb24[a];'
        f'[1:v]trim=end_frame={meta["frames"]},setpts=(PTS-STARTPTS)/{pace},scale={width}:-2:flags=lanczos,setsar=1,hqdn3d=1:1:4:4,format=rgb24[b];'
        f'[a][b]concat=n=2:v=1:a=0,fps={rate},split[p][q];[p]palettegen=stats_mode=full:max_colors={colors}[pal];[q][pal]paletteuse=dither=none:diff_mode=rectangle')
    cmd=['ffmpeg','-loglevel','error','-y','-loop','1','-framerate','15','-t','1.3','-i',out/'first.png',
        '-framerate','15','-i',work/'%04d.jpg','-filter_complex',chain,'-loop','0',gif]
    subprocess.run(cmd,check=True)
    print(gif.name,gif.stat().st_size,flush=True)
encode(800,15,232,1.25)
encode(736,14,208,1.25)
encode(688,12,192,1.22)
