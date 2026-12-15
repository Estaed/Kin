"""Photograph a deterministic run at the simulation clock. No prerecorded motion."""
from camera import *
import time,base64,subprocess,math
from pathlib import Path
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('directory')
parser.add_argument('--width',type=int,default=960)
parser.add_argument('--fps',type=int,default=30)
parser.add_argument('--phase',type=int,default=3)
parser.add_argument('--light',type=float,default=.029)
parser.add_argument('--study',action='store_true')
args=parser.parse_args()
out=root/args.directory
out.mkdir(exist_ok=True,parents=True)
width=args.width;height=int(width*9/16);fps=args.fps
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b,width,height,"Kin.html")
    p.evaluate('window.requestAnimationFrame=()=>0')
    p.wait_for_timeout(100)
    settings=[0,.016,.023,.029,.035,.043] if args.study else [args.light]
    config=p.evaluate("""async ([phase,settings])=>{
      const points=Array.from({length:200},(_,i)=>{
        const q=6.283*i/199+phase*.54
        return [sin(q),.39*sin(q*2)+.12*sin(q)]
      })
      ink(points);release();music.stop();music=null;t=0
      const trial=new Tide.Pair(drawing,cut)
      while(!trial.contact&&trial.time<45)trial.tick()
      const duration=Math.ceil(trial.contact+6)
      const bytes=await Record.compose({drawing,cut,moves:[]},duration)
      window.binary=new Uint8Array(bytes)
      const ac=new OfflineAudioContext(2,Song.rate*(duration+3),Song.rate)
      const band=new Score.Orchestra(ac,.94)
      const bell=Song.call(Song.hz(62)).samples,high=Song.call(Song.hz(69)).samples
      band.voice(bell,.14,-.14,.37);band.voice(high,.086,-.6,1.15)
      band.voice(Song.call(Song.hz(66)).samples,.09,.21,1.69)
      band.voice(bell,.077,.54,2.28)
      const live=new Tide.Pair(drawing,cut)
      live.ringing=Overtone.sing(drawing,cut)
      for(let i=0;i<duration*90;i++){live.tick();band.play(live,3)}
      const master=await ac.startRendering()
      window.clean=new Uint8Array(Record.wav([master.getChannelData(0),master.getChannelData(1)],new Uint8Array(0)))
      window.frameCanvas=document.createElement('canvas')
      frameCanvas.width=W;frameCanvas.height=H
      const g=frameCanvas.getContext('2d',{alpha:false})
      const path=drawing.map(screen)
      const variants=settings.map(amp=>amp?Portrait.constellation(drawing,cut,amp):null)
      window.grab=([frame,v])=>{
        if(frame<0&&pair.ticks){release();music.stop();music=null;t=0}
        if(frame<0){
          const a=clamp((frame/90+2.4)/1.87,0,1)
          lens.begin(frame/90);lens.end()
          ctx.clearRect(0,0,W,H)
          const count=Math.round(smooth(a)*150)
          line(path.slice(0,Math.min(count,76)),'#91e7ff',W/680,.98,14)
          if(count>75)line(path.slice(75,count+1),'#ffad74',W/680,.98,14)
          if(count>0)ring(path[count],4,'white',1,4)
        }else{
          while(pair.ticks<frame)tick()
          paint()
        }
        g.drawImage(lens.canvas,0,0)
        g.drawImage(hand,0,0)
        if(frame/90>duration-.85){g.fillStyle="rgba(0,0,0,"+smooth((frame/90-duration+.85)/.82)+")";g.fillRect(0,0,W,H)}
        if(variants[v])Portrait.stamp(g,variants[v])
        return frameCanvas.toDataURL('image/jpeg',.991).split(',')[1]
      }
      return {contact:trial.contact,peak:trial.farthest,duration,lead:3,mix:clean.length,bytes:bytes.byteLength,
       renderer:lens.gl.getParameter(lens.gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}
    }""",[args.phase,settings])
    print(config,flush=True)
    with (out/'Kin.wav').open('wb') as file:
        for n in range(0,config['bytes'],49152):
            file.write(base64.b64decode(p.evaluate("n=>btoa(String.fromCharCode(...binary.subarray(n,n+49152)))",n)))
    mix=root/'.tmp/mix.wav'
    mix.parent.mkdir(exist_ok=True)
    with mix.open('wb') as file:
        for n in range(0,config['mix'],49152):
            file.write(base64.b64decode(p.evaluate("n=>btoa(String.fromCharCode(...clean.subarray(n,n+49152)))",n)))
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','mjpeg','-framerate',str(fps),'-i','pipe:0','-i',str(mix),
         '-c:v','libx264','-threads','6','-crf','14','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',str(out/'Kin.mp4')]
    start=time.perf_counter()
    length=(config['duration']+3)*fps
    total=length*len(settings)
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(total):
            data=p.evaluate("n=>grab(n)",[round((i%length/fps-3)*90),i//length])
            proc.stdin.write(base64.b64decode(data))
            if i%120==119:print(i+1,total,round(time.perf_counter()-start,2),flush=True)
    finally:
        proc.stdin.close()
        code=proc.wait()
    if code:raise RuntimeError(code)
    config.update(light=settings,frames=total,fps=fps,width=width,height=height,wall=time.perf_counter()-start)
    config['observed']=p.evaluate('()=>({contact:pair.contact,steps:current?.steps,error:lens.gl.getError()})')
    (out/'take.json').write_text(json.dumps(config,indent=2))
    print(config)
    b.close()
