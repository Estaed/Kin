"""Can a guest see the original mark by looking at the ending in a spectrogram?"""
from pathlib import Path
import subprocess,wave,json
import numpy as np
from scipy.signal import stft
import cv2
out=Path('qa/r31')
file=Path('performance/Kin.wav')
def get(path):
    raw=subprocess.check_output(['node','-e',"""require('./src/record');const b=require('fs').readFileSync(process.argv[1]);console.log(JSON.stringify(Record.recover(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))))""",str(path)])
    return json.loads(raw)
source=get(file)
with wave.open(str(file)) as w:
    rate=w.getframerate();data=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype('d')/32768
line=np.array(source['drawing'])
line-=(line.max(0)+line.min(0))/2
line/=np.ptp(line,axis=0).max()
phase=np.random.default_rng(17)
note=np.zeros_like(data)
t0=json.loads(Path('performance/take.json').read_text())['contact']+3
window=np.arange(-1100,1101)/rate
for i in range(150):
    for x,y in np.linspace(line[i],line[i+1],16,endpoint=False):
        start=round(rate*(t0+4*x))
        bell=np.cos(2*np.pi*(4900+3200*y)*window+phase.random()*6.28)*np.hanning(len(window))
        note[start-1100:start+1101,int(i>=75)]+=bell
note*=.00057/np.max(abs(note))
written=out/'embedded.wav'
pcm=np.round((data+note)*32768).clip(-32768,32767).astype('<i2')
with wave.open(str(written),'wb') as f:
    f.setparams((2,2,rate,0,'NONE','NONE'));f.writeframes(pcm.tobytes())
def analyze(x):
    f,t,z=stft(x,rate,nperseg=1056,noverlap=996,nfft=2048)
    return abs(z[(f>=3300)&(f<=6500),:][:,(t>=t0-2.2)&(t<t0+2.2)])
graphs=[]
for j,x in enumerate([data,pcm/32768.]):
    z=analyze(x.mean(1))
    db=20*np.log10(z[::-1]+1e-10)
    graphs.append(cv2.applyColorMap(np.clip((db+113)*255/29,0,255).astype('uint8'),cv2.COLORMAP_MAGMA))
cv2.imwrite(str(out/'spectrum.png'),np.concatenate(graphs))
status=dict(matchingPacket=get(written)==source,diffRMSdB=20*np.log10(np.mean((pcm/32768-data)**2)**.5),start=t0-2,end=t0+2)
(out/'audio.json').write_text(json.dumps(status,indent=1))
print(status)
