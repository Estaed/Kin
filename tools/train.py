"""Train a motor policy directly through one periodic shape cycle. No samples from users."""
from pathlib import Path
import torch as t, torch.nn as nn, json, time, math, sys
root=Path(__file__).resolve().parents[1]
t.manual_seed(715)
dev='cuda'
t.set_float32_matmul_precision('highest')
N=24
s=(t.arange(N,device=dev)+.5)/N
time_grid=t.linspace(0,math.tau,33,device=dev)[None,:,None]
center=t.tensor([.26,.7,6,0,0],device=dev)
scale=t.tensor([.22,.45,2.7,2.65,3.0],device=dev)
def data(n):
    u=t.rand((n,6),device=dev)
    z=t.randn(n,1,N,device=dev)
    z=nn.functional.avg_pool1d(z,5,stride=1,padding=2).squeeze(1)
    bend=(z*u[:,0:1]*3+u[:,1:2]*t.sin((s*u[:,2:3]*11+u[:,3:4])*3)+(s-.5)*(u[:,4:5]-.5)*7)*u[:,5:6]*2
    bend=bend-bend.mean(1,keepdim=True)
    rest=.55*t.tanh(1.5*bend)
    width=(1.12-.68*s)*(.91+.14*t.cos(3*bend))
    turn=(t.rand((n,1),device=dev)-.5)*1.6
    return rest,width,turn

def simulate(rest,width,g):
    a,b,k,d,h=g[:,None,None,:].unbind(-1)
    angle=rest[:,None,:]+d*(s-.5)+(a+b*s)*t.sin(time_grid-k*s+h*s*(1-s))
    tx,ty=t.cos(angle),t.sin(angle)
    def line(tangent):
        pos=(tangent*.5-tangent.cumsum(-1))/N
        return pos-pos.mean(-1,keepdim=True)
    def mid(x):return (x[:,1:]+x[:,:-1])*.5
    X,Y=line(tx),line(ty)
    x,y=mid(X),mid(Y)
    dx,dy=X.diff(dim=1),Y.diff(dim=1)
    ta,tb=mid(tx),mid(ty)
    w=width[:,None,:]
    f=w*4/(ta*ta+tb*tb)
    xx,yy,xy=w+f*tb*tb,w+f*ta*ta,-f*ta*tb
    ex,ey=x*xy-y*xx,x*yy-y*xy
    spin=tx[:,:-1]*ty[:,1:]-ty[:,:-1]*tx[:,1:]
    I=w*5/(12*N*N)
    A,B,C,D,E,F,U,V,W=[v.sum(-1) for v in (xx,xy,yy,ex,ey,x*ey-y*ex+I,-xx*dx-xy*dy,-xy*dx-yy*dy,-ex*dx-ey*dy-I*spin)]
    det=A*C-B*B
    r=(C*D-B*E)/det
    q=(A*E-B*D)/det
    da=(W-r*U-q*V)/(F-r*D-q*E)
    vx=(C*U-B*V)/det-r*da
    vy=(A*V-B*U)/det-q*da
    theta=da.cumsum(1)-da*.5
    return (vx*theta.cos()-vy*theta.sin()).sum(1),(vx*theta.sin()+vy*theta.cos()).sum(1),da.sum(1)

def policy(rest,width,turn):
    return center+scale*net(t.cat([rest,width-.75,turn],1))
def evaluate(data,learned):
    rest,width,turn=data
    g=policy(*data) if learned else center+t.cat([turn*0,turn*0,turn*0,-turn*2.7,turn*0],1)
    dx,dy,angle=simulate(rest,width,g)
    e=(angle-turn.flatten()).abs()
    return dict(meanProgress=dx.mean().item(),meanTurnError=e.mean().item(),p95TurnError=e.quantile(.95).item(),wrongWay=((angle*turn.flatten()<0)&(turn.flatten().abs()>.2)).float().mean().item(),meanSlip=dy.abs().mean().item())
net=nn.Sequential(nn.Linear(2*N+1,48),nn.Tanh(),nn.Linear(48,32),nn.Tanh(),nn.Linear(32,5),nn.Tanh()).to(dev)
opt=t.optim.AdamW(net.parameters(),lr=.004,fused=True)
schedule=t.optim.lr_scheduler.CosineAnnealingLR(opt,1200,eta_min=.0003)
t.cuda.synchronize()
start=time.perf_counter()
for i in range(1200):
    rest,width,turn=data(320)
    g=policy(rest,width,turn)
    dx,dy,angle=simulate(rest,width,g)
    loss=(8*(angle-turn.flatten())**2+.65*dy.square()-dx+.12*(g[:,0]+g[:,1]-1).square()+.12*g[:,0].square()+.003*g[:,4].square()).mean()
    opt.zero_grad(set_to_none=True)
    loss.backward()
    nn.utils.clip_grad_norm_(net.parameters(),1)
    opt.step()
    schedule.step()
    if i%200==0:print(i,loss.item(),flush=True)
t.cuda.synchronize()
report=dict(device=t.cuda.get_device_name(),torch=t.__version__,seconds=time.perf_counter()-start,examples=320*1200,holdout=2048)
with t.no_grad():
    test=data(2048)
    report.update(fixed=evaluate(test,False),policy=evaluate(test,True),peakMiB=t.cuda.max_memory_allocated()/2**20)
print(report)
weights=[[[[round(x,7) for x in row] for row in layer.weight.tolist()],layer.bias.tolist()] for layer in net if isinstance(layer,nn.Linear)]
(root/'src/policy.js').write_text('// Exported by tools/train.py\nglobalThis.MotorWeights='+json.dumps(weights,separators=(',',':'))+';\n')
(root/'qa/r4/learn.json').write_text(json.dumps(report,indent=2))
