"""Test whether the requested order of pitches is more evident than a shuffle of those same notes."""
from pathlib import Path
import re,numpy as np,json,subprocess,sys
root=Path(__file__).resolve().parents[1]
out=root/'qa/r29'
parts=(out/'call.abc').read_text().splitlines()
notes=re.findall(r'[A-G],*',' '.join(parts[7:11]))+[parts[11].split()[0]]
assert len(notes)==64
midi=np.array([dict(C=61,D=62,E=64,F=66,G=67,A=69,B=71)[s[0]]-12*s.count(',') for s in notes])
freq=440*2**((midi-69)/12)
pitch,index=np.unique(freq,return_inverse=True)
def get(path):
    if path.suffix=='.flac':
        target=root/'.tmp/alternative.m4a'
        target.parent.mkdir(exist_ok=True)
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(path),'-ar','48000','-c:a','aac','-b:a','192k',str(target)],check=True)
        path=target
    return np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(path),'-ar','24000','-ac','1','-f','f32le','-']),'<f4')
def tone(fs):
    t=np.arange(4000)/24000
    audio=np.sin(2*np.pi*t[None,:]*fs[:,None])*np.hanning(4000)
    return np.r_[np.zeros(72000),audio.ravel()]
rng=np.random.default_rng(34)
shuffle=np.stack([rng.permutation(index) for _ in range(1000)])
def check(x):
    x=np.pad(x,(0,4000*64+72000))
    sections=x[72000:72000+4000*64].reshape(-1,4000)[:,:3000]
    waves=np.exp(2j*np.pi*np.arange(3000)[None,:]/24000*pitch[:,None])
    z=(sections*np.hanning(3000))@waves.T
    energy=np.abs(z)**2
    shares=energy/(energy.sum(1,keepdims=True)+1e-16)
    observed=shares[np.arange(64),index].mean()
    controls=shares[np.arange(64),shuffle].mean(axis=1)
    return dict(share=round(float(observed),5),shuffled=round(float(controls.mean()),5),aboveShuffles=int((observed>controls).sum()))
data=dict(notes=midi.tolist(),perfect=check(tone(freq)),wrong=check(tone(freq[::-1])),silent=check(tone(np.zeros_like(freq))),live=check(get(root/'performance/Kin.mp4')),ace=check(get(out/'alternative.flac')))
print(data)
((root/'qa'/sys.argv[1] if len(sys.argv)>1 else out)/'notes.json').write_text(json.dumps(data,indent=1))
assert data['perfect']['aboveShuffles']==1000 and data['silent']['share']==0 and data['wrong']['aboveShuffles']<990
