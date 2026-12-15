"""Make camera training data from our own procedural stage. Never visit a media library."""
from camera import *
import subprocess
tmp=root/'.tmp/plates'
tmp.mkdir(exist_ok=True,parents=True)
def launch_set(p):
    p.evaluate("""()=>{
      const painter=document.createElement('canvas')
      painter.width=1920;painter.height=1080
      const g=painter.getContext('2d',{alpha:false})
      const r=Water.random(213)
      window.scenes=(j,alpha)=>{
        const a=r()*6,b=1+r()*8,c=r()*.25
        const shape=Array.from({length:180},(_,i)=>{
          const t=i/179
          return [t+c*sin(t*b*1.8+a),(.08+r()*.001)*sin(t*b*2.7)+.26*cos(t*b+a)]
        })
        drawing=Record.round(Tide.normalized(shape));cut=.25+Math.floor(r()*75)/150
        const packet=Record.pack({drawing,cut,moves:[]})
        const labels=Portrait.encode(drawing,cut)
        const mark=Portrait.constellation(drawing,cut,alpha)
        lens.begin(3*j)
        for(let i=0;i<2;i++){
          const body=Water.anatomy(drawing.slice(i*75,i*75+76))
          let theta=6.28*r(),w=new Water.Swimmer(body,[.27,.74,6.13,.75*sin(theta),0],r()*2*PI,theta)
          const len=270+r()*590
          const x=420+i*910+r()*310,y=260+r()*480
          lens.body(w.points().map(([a,b])=>[x+a*len,y+b*len]),len,w.phase,r(),i,1,0,body.traits)
        }
        lens.end()
        g.drawImage(lens.canvas,0,0)
        g.drawImage(mark,0,0)
        return {bytes:btoa(String.fromCharCode(...packet)),labels:btoa(String.fromCharCode(...labels)),pixels:painter.toDataURL('image/png').split(',')[1]}
      }
    }""")
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b,1920,1080)
    p.evaluate('window.requestAnimationFrame=()=>0')
    p.wait_for_timeout(100)
    if p.evaluate('typeof Portrait')=='undefined':p.add_script_tag(path=root/'src/portrait.js')
    launch_set(p)
    import base64
    samples=[]
    for j in range(60):
        alpha=[.032,.044,.058,.075,.095][j%5]
        entry=p.evaluate('q=>scenes(...q)',[j,alpha])
        (tmp/('%02d.png'%j)).write_bytes(base64.b64decode(entry.pop('pixels')))
        samples.append(dict(amp=alpha,**entry))
        if j%10==9:print('scenes',j+1,flush=True)
    sites=p.evaluate('Array.from({length:8640},(_,i)=>Portrait.sites(i))')
    (tmp/'sites.json').write_text(json.dumps(sites))
    (tmp/'data.json').write_text(json.dumps(samples))
    b.close()
for width,crf in [(1920,17),(1280,20),(960,19),(1280,26)]:
    subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','30','-i',str(tmp/'%02d.png'),'-vf','scale=%d:-2:flags=lanczos'%width,'-pix_fmt','yuv420p','-c:v','libx264','-crf',str(crf),str(tmp/f'w{width}-{crf}.mp4')],check=True)
    print(width,crf,flush=True)
