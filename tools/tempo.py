"""Check lock to the original call clock. Timbre and quality are separate listening questions."""
from pathlib import Path
import sys,json,subprocess
import numpy as np
root=Path(__file__).resolve().parents[1]
out=root/'qa'/sys.argv[1]
def read(path):
    y=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(path),'-ac','1','-ar','24000','-f','f32le','-'])
    return np.frombuffer(y,'<f4').astype('d')
def report(x):
    rate=24000
    win=960;hop=100
    a=np.lib.stride_tricks.sliding_window_view(x,win)[::hop]
    spec=np.abs(np.fft.rfft(a*np.hanning(win),axis=-1))
    flux=np.maximum(0,np.diff(spec,axis=0)).sum(-1)
    t=(np.arange(len(flux))*hop+win/2+hop/2)/rate
    sel=(t>=3)&(t<13.5)
    z=np.sum(flux[sel]*np.exp(2j*np.pi*6*t[sel]))/max(flux[sel].sum(),1e-15)
    sample=t[t>13]
    tail=x[-12000:]
    return dict(seconds=len(x)/rate,monoPeak=round(float(np.max(abs(x))),5),
                monoRMS=round(float((x@x/len(x))**.5),6),
                lastHalfRMS=round(float((tail@tail/len(tail))**.5),7),
                pulseConcentration=round(float(abs(z)),4),
                phaseOffsetMS=round(float(np.angle(z)*1000/(2*np.pi*6)),2) if abs(z)>.1 else None,
                lastActLargestRiseSec=round(float(sample[np.argmax(flux[t>13])]),3) if sample.size and flux.max()>0 else None)
def impulses(hz):
    y=np.zeros(20*24000);y[np.arange(300,20*24000,round(24000/hz))]=1
    return y
scores={'perfect':report(impulses(6)),'wrong':report(impulses(5.5)),'empty':report(impulses(6)*0),
        'liveComposition':report(read(root/'performance/Kin.mp4')),
        'generated':report(read(out/'alternative.flac'))}
print(json.dumps(scores,indent=1))
(out/'timing.json').write_text(json.dumps(scores,indent=1))
assert scores['perfect']['pulseConcentration']>.9 and scores['wrong']['pulseConcentration']<.1
assert scores['empty']['pulseConcentration']==0
