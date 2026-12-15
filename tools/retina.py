"""Train on local 13x13 pixel patches, withhold 15 full drawings for the browser."""
from pathlib import Path
import time, json, base64
import numpy as np
import cv2
import torch
from torch import nn

root=Path(__file__).resolve().parents[1]
source=root/'.tmp/plates'
start=time.perf_counter()
dest=root/'qa/r21'
torch.manual_seed(3029)
rng=np.random.default_rng(3029)
cv2.setNumThreads(3)
assert torch.cuda.is_available()
data=json.loads((source/'data.json').read_text())
sites=np.asarray(json.loads((source/'sites.json').read_text()),np.int32)
def prepare(img,k):
    if img.shape[:2]!=(1080,1920):
        img=cv2.resize(img,(1920,1080),interpolation=cv2.INTER_LINEAR)
    rows=rng.choice(8640,2200,replace=False)
    x,y=sites[rows].T
    b,g,r=cv2.split(img)
    luma=cv2.addWeighted(cv2.addWeighted(r,.21,g,.72,0),1,b,.07,0)
    x=x[:,None,None]+np.arange(-6,7,dtype=np.int32)[None,None,:]
    y=y[:,None,None]+np.arange(-6,7,dtype=np.int32)[None,:,None]
    labels=np.frombuffer(base64.b64decode(data[k]['labels']),np.uint8).reshape(-1,2)
    return luma[y,x].reshape(len(rows),-1),labels[rows]

pairs=[]
for k in range(45):
    img=cv2.imread(str(source/('%02d.png'%k)))
    pairs.append(prepare(img,k))
    for width,q in [(1920,80),(1280,80),(960,85),(960,75)]:
        frame=cv2.resize(img,(width,width*9//16),interpolation=cv2.INTER_AREA)
        jpeg=cv2.imencode('.jpg',frame,[cv2.IMWRITE_JPEG_QUALITY,q])[1]
        pairs.append(prepare(cv2.imdecode(jpeg,1),k))
for movie in sorted(source.glob('w*.mp4')):
    cap=cv2.VideoCapture(str(movie))
    for k in range(45):
        ok,frame=cap.read()
        if not ok:raise RuntimeError(movie)
        pairs.append(prepare(frame,k))
    cap.release()
print('inputs',len(pairs),'batches',flush=True)
X,Y=[torch.from_numpy(np.concatenate(t)).to('cuda').float() for t in zip(*pairs)]
X-=X.mean(-1,keepdim=True)
X/=torch.sqrt(X.square().mean(-1,keepdim=True)+4)
mask=(Y!=2).float()
Y=Y.clamp(0,1)
net=nn.Sequential(nn.Linear(169,24),nn.ReLU(),nn.Linear(24,2)).cuda()
optimizer=torch.optim.AdamW(net.parameters(),lr=.003)
criterion=nn.BCEWithLogitsLoss(reduction='none')
trace=[]
train_start=time.perf_counter()
for epoch in range(16):
    if epoch==12:optimizer.param_groups[0]['lr']=.0006
    for i in torch.randperm(len(X),device='cuda').split(4096):
        loss=(criterion(net(X[i]),Y[i])*mask[i]).mean()
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        optimizer.step()
    with torch.no_grad():
        err=(((net(X[:60000])>0)!=Y[:60000])*mask[:60000]).sum()/mask[:60000].sum()
        trace.append(round(err.item(),6))
print(trace,flush=True)
weights=[[round(x,6) for x in p.detach().cpu().flatten().tolist()] for p in net.parameters()]
text='// Learned locally from 45 simulated encounters. Source: tools/retina.py\n'
text+='globalThis.Retina='+json.dumps(weights,separators=(',',':'))+';\n'
(root/'src/retina.js').write_bytes(text.encode())
json_data=dict(seed=3029,train_drawings=45,held_out_drawings=15,crops=len(X),params=sum(map(len,weights)),
               architecture='169 / ReLU 24 / 2 (independent corner log odds)',device=torch.cuda.get_device_name(),
               torch=torch.__version__,peak_MiB=round(torch.cuda.max_memory_allocated()/2**20),
               training_subset_bit_error=trace,train_seconds=round(time.perf_counter()-train_start,3),
               total_seconds=round(time.perf_counter()-start,3))
(dest/'fit.json').write_text(json.dumps(json_data,indent=2))
print(json_data)
