"""Can a lost half swim home without a position tween? Can one send a bearing?"""
import numpy as np, json
from pathlib import Path
from scipy.ndimage import gaussian_filter1d
out=Path(__file__).parent
rng=np.random.default_rng(149)
# Motion over one stroke of an inextensible line with independent controls for bend, amplitude and phase.
def stroke(rest,p,drag=3):
 n=len(rest)
 u=np.linspace(0,1,n)[None,None,:]
 a,b,c,d=p.T[:,:,None,None]
 time=np.linspace(0,2*np.pi,33)[None,:,None]
 theta=rest+d*(u-.5)+(a+b*u)*np.sin(time+c*u)
 z=np.exp(1j*theta).cumsum(-1)/n
 z-=z.mean(-1,keepdims=True)
 dz=np.diff(z,axis=1);z=z[:,:-1];q=np.exp(-1j*theta[:,:-1])
 def dot(a,b):return (a.real*b.real+drag*a.imag*b.imag).sum(-1)
 k=[q,1j*q,1j*q*z]
 H=np.stack([np.stack([dot(i,j) for i in k],-1) for j in k],-1)
 x=np.linalg.solve(H,np.stack([-dot(i,dz*q) for i in k],-1)[...,None])[...,0]
 return ((x[...,0]+1j*x[...,1])*np.exp(1j*x[...,2].cumsum(1))).sum(1),x[...,2].sum(1)
def travel(step,w,quant=0,scramble=False):
 z=0j;ang=0.;target=np.exp(1j*np.linspace(-np.pi,np.pi,36,endpoint=False))*2
 alive=np.ones(len(target),bool)
 if quant:
  m=int(np.sqrt(quant));target=np.round(target*m/2)*2/m
 for _ in range(50):
  r=(target-z)*np.exp(-1j*ang)
  if scramble:r*=1j**2
  aim=np.clip(np.angle(r),-.4,.4)
  cmd=(step.real[:,None]*.4-(w[:,None]-aim)**2-.25*abs(step.imag[:,None])).argmax(0)
  z+=step[cmd]*np.exp(1j*ang)*alive
  ang+=w[cmd]*alive
  alive&=abs(z-target)>.24
 return int((~alive).sum())
params=rng.uniform([.08,.2,2,-2],[.58,.9,9,2],(360,4))
res=[]
for i in range(8):
 profile=gaussian_filter1d(rng.normal(size=32),2);profile*=.45/profile.std()
 for half in [profile[:16],profile[16:]]:
  dx,w=stroke(half-half.mean(),params)
  res.append(dict(reached=travel(dx,w),reversed=travel(dx,w,scramble=True),maxturn=float(np.max(abs(w))),range=float(np.max(dx.real))))
print(sum(x['reached'] for x in res),sum(x['reversed'] for x in res),len(res)*36,min(x['reached'] for x in res))
(out/'return.json').write_text(json.dumps(res,indent=1))
