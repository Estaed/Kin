"""Find the unknown rectangle of a cropped or inset light field from its spatial frequencies alone."""
import cv2,numpy as np,sys,subprocess,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'qa'/sys.argv[1]
work=root/'.tmp/lattice'
work.mkdir(exist_ok=True,parents=True)
def extract():
    a=cv2.VideoCapture(str(root/'performance/Kin.mp4'))
    for i in [0,320,630,840,979,1188]:
        a.set(cv2.CAP_PROP_POS_FRAMES,i)
        ok,x=a.read()
        assert ok
        cv2.imwrite(str(work/f'frame{i}.png'),x)
    a.release()
def cases():
    extract()
    for i in [0,320,630,840,979,1188,'plate','portrait','unmarked']:
        file={'plate':root/'docs/img/call-dark.png','portrait':root/'qa/r23/portrait.png','unmarked':root/'qa/r33/original.png'}.get(i,work/f'frame{i}.png')
        z=cv2.imread(str(file))
        for l,width,edge in [('original',1920,(0,0,0,0)),('crop',1707,(-78,-34,-56,-20)),('bars',1280,(43,108,84,35)),('page',1024,(277,173,250,68))]:
            height=round(width*z.shape[0]/z.shape[1])
            x=cv2.resize(z,(width,height),interpolation=cv2.INTER_AREA)
            dx,dy,e,f=edge
            if dx<0:frame=x[-dy:f,-dx:e]
            else:frame=cv2.copyMakeBorder(x,dy,f,dx,e,cv2.BORDER_CONSTANT,value=(34,27,22))
            yield f'{i}-{l}',frame,[dx,dy,width,height]
def scan(q,n):
    x=q-q.mean()
    spec=np.fft.rfft(x,n=65536)
    k=np.arange(65536//2+1)
    y=abs(spec)
    y[(k<65536*n/len(q)*.77)|(k>min(.235*65536,65536*n/len(q)*2.49))]=0
    idx=np.where((y[1:-1]>y[:-2])&(y[1:-1]>y[2:]))[0]+1
    idx=sorted(idx,key=lambda v:-y[v])[:6]
    return [[round(65536*n/v,2),round(((.5-np.angle(spec[v])/(2*np.pi))*65536/v+.5)%(65536/v)-.5,2),round(float(y[v]/np.linalg.norm(x)/len(x)**.5),4)] for v in idx]
def locate(a):
    u=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype('float32')
    x=np.clip(u-cv2.blur(u,(7,7)),0,4)
    return [scan(x.mean(0),120),scan(x.mean(1),72)]
if __name__=='__main__':
    rows=[]
    for name,x,truth in cases():
        w,h=locate(x)
        print(name,truth,w[:1],h[:1])
        rows.append(dict(name=name,truth=truth,w=w,h=h))
    (out/'peaks.json').write_text(json.dumps(rows,indent=1))
