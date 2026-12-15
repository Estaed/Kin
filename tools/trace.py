"""Reveal an ending with a plain stereo spectrogram. No Kin runtime or drawing decoder."""
from pathlib import Path
import subprocess,json,sys,wave
import numpy as np
from scipy.signal import stft
import cv2

def read(path):
    if path.suffix.lower()=='.wav':
        with wave.open(str(path)) as w:
            if (w.getframerate(),w.getnchannels(),w.getsampwidth())!=(24000,2,2):
                raise ValueError('Expected the original 24 kHz, 16-bit stereo WAV')
            return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(float)/32768
    raw=subprocess.check_output(['ffmpeg','-loglevel','error','-i',path,'-vn','-ar','24000','-ac','2','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2).astype(float)

def analyze(x):
    if len(x)<120000:raise ValueError('The ending needs five seconds')
    _,_,z=stft(x[-120000:].T,24000,nperseg=2048,noverlap=2048-375)
    return abs(z[:,686:943,32:289])

def graph(z):
    left,right=np.clip((20*np.log10(z[:,::-1]+1e-10)+113)/26,0,1)
    rgb=left[:,:,None]*[96,206,255]+right[:,:,None]*[250,135,59]
    return np.clip(rgb+[6,17,27],0,255).astype('uint8')[:,:,::-1]

def save(path,pixels):
    path.parent.mkdir(exist_ok=True,parents=True)
    if not cv2.imwrite(str(path),pixels):raise OSError(path)

if __name__=='__main__':
    path=Path(sys.argv[1])
    out=Path(sys.argv[2])
    image=analyze(read(path))
    save(out,graph(image))
    threshold=3.8e-6
    mask=image>threshold
    report=dict(sampleRate=24000,window=2048,hop=375,frequency=[686*24000/2048,942*24000/2048],
                activePerChannel=mask.sum((1,2)).tolist(),active=int(mask.sum()))
    if len(sys.argv)>3:
        # Align only in time. The performance uses a different prelude and audio codec.
        # Inspect how much of the image survives a second path to the listener.
        audio=read(Path(sys.argv[3]))
        _,_,z=stft(audio[-144000:].T,24000,nperseg=2048,noverlap=2048-375)
        band=abs(z[:,686:943])
        reference=np.minimum(1,image/2e-5)
        vals=np.minimum(1,band/2e-5)
        scores=[]
        for i in range(129):
            candidate=vals[:,:,i:i+257]
            scores.append((reference*candidate).sum()/np.sqrt((candidate**2).sum()*(reference**2).sum()+1e-18))
        start=int(np.argmax(scores))
        best=band[:,:,start:start+257]
        report['other']=dict(cosine=float(scores[start]),columns=start,active=int((best>threshold).sum()),
            overlap=int(((best>threshold)&mask).sum()),correlationAtFirst=float(scores[0]),correlationAtLast=float(scores[-1]))
        save(out.parent/'compressed.png',graph(best))
    print(json.dumps(report,indent=2))
