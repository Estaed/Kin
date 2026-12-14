"""Five disposable experiments. Run from repo root with default Python."""
import numpy as np, json,cv2, os
from scipy.optimize import least_squares
from pathlib import Path
from scipy.linalg import eigh
rng=np.random.default_rng(42)
out=Path(__file__).parent
results={}
# 1. Four velocities. Head-on collisions switch axes. Both maps are bijections.
def shift(s,d):
 return np.stack([np.roll(x,d*sign,axis) for x,(sign,axis) in zip(s,[(1,0),(-1,0),(1,1),(-1,1)])])
def collide(x):
 a,b,c,d=x
 return x^((a&b&~c&~d)|(c&d&~a&~b))
mask=np.zeros((128,224),np.uint8)
cv2.putText(mask,'ECHO',(9,86),cv2.FONT_HERSHEY_DUPLEX,2.42,1,6,cv2.LINE_AA)
target=(rng.random((4,*mask.shape))<(.06+.75*mask)).astype(np.uint8)
s=target
for i in range(120):s=shift(collide(s),-1)
a=s.copy(); b=s.copy(); b[0,64,112]^=1
for i in range(120):a=collide(shift(a,1)); b=collide(shift(b,1))
cv2.imwrite(str(out/'gas.png'),np.hstack([x.sum(0)*63 for x in [s,a,b]]).astype(np.uint8))
results['gas']=dict(recovered_errors=int((a!=target).sum()),one_flip_errors=int((a!=b).sum()),bits=s.size)
# 2. Find a bar profile for a tunable chord. Discrete bending energy plus mass.
N=32; D=np.diff(np.eye(N),n=2,axis=0)
def modes(p):
 h=np.exp(np.interp(np.arange(N),np.linspace(0,N-1,len(p)),p))
 return np.sqrt(eigh((D.T*h[1:-1]**3)@D,np.diag(h),subset_by_index=(2,4),eigvals_only=True))*1e4
freq=np.array([220,440,660])
fit=least_squares(lambda p:np.r_[np.log(modes(p)/freq),.003*np.diff(p)],np.zeros(8),bounds=(-1.8,1.8))
results['bar']=dict(uniform=modes(np.zeros(8)).tolist(),tuned=modes(fit.x).tolist(),thickness=np.exp(fit.x).tolist())
# 3. Sender and receiver learn from joint reconstruction through one categorical bottleneck.
import torch as t
t.manual_seed(13);t.set_num_threads(1)
x=t.eye(6); sender=t.nn.Linear(6,6); recv=t.nn.Linear(6,6)
opt=t.optim.Adam([*sender.parameters(),*recv.parameters()],lr=.045)
for step in range(600):
 p=sender(x).softmax(-1)
 cost=-recv(x).log_softmax(-1).T
 loss=(p*cost).sum(1).mean()+.3*((p.sum(0)-1)**2).mean()
 opt.zero_grad(); loss.backward();opt.step()
code=p.argmax(1);decoded=recv(x[code]).argmax(1)
results['language']=dict(code=code.tolist(),received=decoded.tolist(),shifted=recv(x[code.roll(1)]).argmax(1).tolist())
# 4. One crank and connecting rod tracing the foot of a walking machine, no keyframes.
ang=np.arange(80)*np.pi/40
goal=np.c_[np.cos(ang),np.maximum(0,np.sin(ang))*.7]
def solve(p):
 A,B,L,T,alpha,angle,offset,dy=p
 c=np.exp(1j*(ang+angle))*A
 u=B-c
 beta=np.arccos(np.clip((abs(u)**2+L**2-T**2)/(2*L*abs(u)),-1,1))
 tip=c+offset*np.exp(1j*(np.angle(u)+beta+alpha))
 err=np.r_[np.maximum(0,abs(u)-L-T),np.maximum(0,abs(L-T)-abs(u))]
 return np.c_[tip.real-tip.real.mean(),tip.imag+dy],err
def cost(p):
 y,e=solve(p)
 return np.r_[(goal-y).ravel(),e*12]
sol=least_squares(cost,[.7,2,1.7,1.2,2,0,2,1],bounds=([.1,.5,.1,.1,-8,-8,-5,-6],[2,4,4,4,8,8,5,6]))
curve,e=solve(sol.x)
results['crank']=dict(rmse=float(((curve-goal)**2).mean()**.5),closure_error=float(e.max()),p=sol.x.tolist())
# 5. Free-swimming stroke. Solve simultaneous force & torque balance in local drag model.
def swim(pop,drag=3):
 u=np.linspace(0,1,13)[None,None,:]
 a,b,c,d=pop.T[:, :,None,None]
 time=np.linspace(0,2*np.pi,65)[None,:,None]
 theta=(a+b*u)*np.sin(time+c*u)+d*np.sin(time*2+4*u)
 z=np.exp(1j*theta).cumsum(-1)/13
 z=z-z.mean(-1,keepdims=True)
 dz=np.diff(z,axis=1); z=z[:,:-1]; q=np.exp(-1j*theta[:,:-1])
 def dot(a,b):return (a.real*b.real+drag*a.imag*b.imag).sum(-1)
 k=[q,1j*q,1j*q*z]
 H=np.stack([np.stack([dot(i,j) for i in k],-1) for j in k],-1)
 x=np.linalg.solve(H,np.stack([-dot(i,dz*q) for i in k],-1)[...,None])[...,0]
 return ((x[...,0]+1j*x[...,1])*np.exp(1j*x[...,2].cumsum(1))).sum(1)
pop=rng.uniform([0,0,0,-.3],[.4,.9,9,.3],(120,4))
history=[]
for _ in range(10):
 d=swim(pop); fit=d.real-abs(d.imag); best=pop[fit.argsort()[-12:]]
 history.append([float(np.median(fit)),float(fit.max())])
 pop=np.r_[best,np.clip(best[rng.integers(0,12,108)]+rng.normal(size=(108,4))*[.04,.1,.5,.04],[0,0,0,-.3],[.4,.9,9,.3])]
results['swim']=dict(history=history,gait=best[-1].tolist(),isotropic=float(abs(swim(best[-1:],1)[0])))
print(results); (out/'spikes.json').write_text(json.dumps(results,indent=2))
