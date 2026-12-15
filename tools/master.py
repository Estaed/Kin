from camera import *
import subprocess,hashlib,numpy as np,wave
from scipy import signal
D=root/'performance'
out=root/'qa'/sys.argv[1]
target=D/'Kin.mp4'
last=D/'Last light.png'
subprocess.run(['ffmpeg','-loglevel','error','-y','-ss','19.98','-i',target,'-vf','format=rgba','-frames:v','1',last],check=True)
data=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,start_time,duration,width,height,avg_frame_rate,nb_read_frames,sample_rate','-of','json',target]))
audio=np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',target,'-ac','1','-ar','24000','-f','f32le','-']),'<f4')
with wave.open(str(root/'.tmp/mix.wav')) as f:
    ref=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,2).mean(1)/32768.
offset=int(signal.correlate(audio,ref).argmax()-len(ref)+1)
data.update(peak=float(abs(audio).max()),rms=float(np.mean(audio**2)**.5),offsetSamples=offset,
            size=target.stat().st_size,sha256=hashlib.sha256(target.read_bytes()).hexdigest())
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b,1200,760,'Kin.html')
    p.evaluate('window.requestAnimationFrame=()=>0')
    p.wait_for_timeout(60)
    p.locator('#file').set_input_files(D/'Kin.wav')
    p.wait_for_function("mode==='swim'",polling=90,timeout=6000)
    signature="JSON.stringify([drawing,cut])"
    song=p.evaluate(signature)
    data['replay']=p.evaluate("""()=>{
       while(!pair.contact&&pair.ticks<3000)tick()
       paint()
       return {duration:pair.contact,position:pair.meeting,peak:pair.farthest,gl:lens.gl.getError()}
    }""")
    p.screenshot(path=out/'recovered.png')
    p.keyboard.press('r')
    p.locator('#file').set_input_files(last)
    p.wait_for_function("mode==='divide'||!$('notice').hidden",polling=50,timeout=6000)
    recovered=p.evaluate(signature)
    import cv2
    x=cv2.imread(str(last))
    info=dict(mode=p.evaluate('mode'),digest=hashlib.sha256(recovered.encode()).hexdigest(),
              match=recovered==song,black=float((x.max(2)==0).mean()),maxRGB=int(x.max()),meanRGB=float(x.mean()))
    print(info)
    (out/'black.json').write_text(json.dumps(info,indent=2))
    p.evaluate('paint()')
    p.screenshot(path=out/'unfolded.png')
    assert info['match'] and info['mode']=='divide'
    b.close()
print(data)
(out/'master.json').write_text(json.dumps(data,indent=2))
