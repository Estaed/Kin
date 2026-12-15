"""Read only the PCM from six synthetic hand tests, plot both channels and measure spatial agreement."""
from pathlib import Path
import subprocess,sys,json,wave
import numpy as np,cv2
from scipy.signal import stft
root=Path(__file__).resolve().parents[1]
out=root/'qa'/sys.argv[1]
work=root/'.tmp/band';work.mkdir(exist_ok=True,parents=True)
raw=subprocess.check_output(['node','-e',"""for(const f of ['water','record','tide','overtone'])require('./src/'+f+'.js')
const fs=require('fs'),rate=24000
const bytes=fs.readFileSync('qa/r32/unmarked.wav')
const original=Record.recover(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.length))
const samples=new Int16Array(bytes.buffer,bytes.byteOffset+44,(bytes.length-44)/2)
const curve=fn=>Array.from({length:301},(_,i)=>fn(i/300,i*Math.PI/150))
const shapes=[original.drawing,[[0,0],[0,1]],[[0,0],[1,0]],curve((x,t)=>[x*Math.sin(3*t),x*Math.cos(3*t)]),
  [[0,0],[1,.8],[.1,.85],[.9,0],[.5,1.3],[0,0]],
  curve((x,t)=>[.6*Math.cos(t)+Math.cos(4*t)*.32,.7*Math.sin(t)+.36*Math.sin(4*t)])]
let meta=[]
for(let i=0;i<shapes.length;i++){
  const record={drawing:i?Record.round(Tide.normalized(shapes[i])):shapes[i],cut:[.5,.28,.68,.44,.6,.26][i],moves:[]}
  const a=performance.now()
  const sound=Overtone.sing(record.drawing,record.cut)
  const ms=performance.now()-a
  let clean=[0,1].map(k=>Float32Array.from({length:samples.length/2},(_,j)=>samples[2*j+k]/32768))
  let pcm=Record.wav(Overtone.add(clean,sound),Record.pack(record))
  const x=Record.recover(pcm)
  fs.writeFileSync('.tmp/band/'+i+'.wav',Buffer.from(pcm))
  meta.push({...record,ms,match:JSON.stringify(record.drawing)===JSON.stringify(x.drawing)&&x.cut===record.cut})
}
console.log(JSON.stringify(meta))"""],cwd=root)
def read(path):
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(float)[-120000:]/32768
def band(audio):
    _,_,z=stft(audio.T,24000,nperseg=2048,noverlap=2048-375)
    return abs(z[:,686:943,32:289])
source=read(root/'qa/r32/unmarked.wav')
def graph(z):
    return np.clip((20*np.log10(z+1e-10)+113)/26,0,1)
def color(z):
    blue,amber=graph(z)[:,::-1]
    rgb=blue[:,:,None]*[96,206,255]+amber[:,:,None]*[250,135,59]
    return np.clip(rgb+[6,17,27],0,255).astype('uint8')[:,:,::-1]
rows=[];pictures=[]
for i,row in enumerate(json.loads(raw)):
    path=work/('%d.wav'%i)
    y=read(path)
    z=band(y)
    pic=color(z)
    pictures.append(cv2.copyMakeBorder(pic,6,6,6,6,cv2.BORDER_CONSTANT,value=(27,17,6)))
    line=np.array(row.pop('drawing'))
    q=np.rint(128+(line-(line.max(0)+line.min(0))/2)*256*.94/np.ptp(line,axis=0).max()).astype('int32')
    split=round(row['cut']*150)
    truth=np.zeros(z.shape,dtype='uint8')
    for k,part in enumerate([q[:split+1],q[split:]]):cv2.polylines(truth[k],[part],False,1,1)
    see=(graph(z)>.23).astype('uint8')
    def wide(x):return np.stack([cv2.dilate(img,np.ones((7,7),'uint8')) for img in x])
    agree=lambda x,a: round(float((x*wide(a)).sum()/max(x.sum(),1)),6)
    rows.append(dict(**row,coverage=agree(truth,see),precision=agree(see,truth),reverseChannel=agree(truth,see[::-1]),
                     unmarked=agree(truth,(graph(band(source))>.23).astype('uint8')),
                     changedRms=round(float(20*np.log10(np.mean((y-.93*source)**2)**.5)),3)))
cv2.imwrite(str(out/'stereo.png'),np.vstack([np.hstack(pictures[j:j+3]) for j in [0,3]]))
(out/'spatial.json').write_text(json.dumps(rows,indent=1))
print(rows)
