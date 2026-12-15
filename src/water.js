// Coordinates are measured in body lengths, +y up. Index zero is the nose.
// No target, velocity override or wall can enter the force solve.
(function(root){
'use strict'
const {cos,sin,atan2,hypot,min,max,abs,PI}=Math, tau=PI*2
const wrap=a=>atan2(sin(a),cos(a)), clamp=(x,lo,hi)=>min(hi,max(lo,x))
function random(seed){
  return ()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed)
    t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296}
}
function sample(points,n){
  let arc=[0]
  for(let i=1;i<points.length;i++)arc.push(arc[i-1]+hypot(points[i][0]-points[i-1][0],points[i][1]-points[i-1][1]))
  if(!(arc.at(-1)>1e-6))throw Error('Draw a longer line')
  let out=[],k=1
  for(let i=0;i<=n;i++){
    let d=i*arc.at(-1)/n
    while(k<arc.length-1&&arc[k]<d)k++
    let f=(d-arc[k-1])/max(1e-12,arc[k]-arc[k-1])
    out.push([0,1].map(j=>points[k-1][j]*(1-f)+points[k][j]*f))
  }
  return out
}
function anatomy(points,n=24){
  const line=sample(points,n),raw=[],rest=[],width=[]
  let hash=17,energy=0
  for(let i=0;i<n;i++){
    const a=atan2(line[i][1]-line[i+1][1],line[i][0]-line[i+1][0])
    raw.push(i?raw[i-1]+wrap(a-raw[i-1]):a)
  }
  const mean=raw.reduce((a,b)=>a+b)/n
  for(let i=0;i<n;i++){
    let sum=0
    for(let j=-2;j<=2;j++)sum+=raw[clamp(i+j,0,n-1)]*(3-abs(j))/9
    let bend=sum-mean,s=(i+.5)/n
    rest.push(.55*Math.tanh(bend*1.5))
    energy+=abs(bend)/n
    width.push((1.12-.68*s)*(.91+.14*cos(3*bend)))
    hash=Math.imul(hash^Math.round(100*bend),16777619)
  }
  const end=line[n],chord=hypot(line[0][0]-end[0],line[0][1]-end[1])
  let length=0,change=0
  for(let i=1;i<=n;i++){
    length+=hypot(line[i][0]-line[i-1][0],line[i][1]-line[i-1][1])
    if(i<n)change+=abs(wrap(raw[i]-raw[i-1]))
  }
  const traits=[clamp(1-chord/max(length,1e-12),0,1),clamp(change/10,0,1),clamp(energy,0,1)]
  return {line,raw,rest,width,energy,traits,hash:hash>>>0,angle:mean,n}
}
function pose(n){
  const a=()=>new Float64Array(n)
  return {x:a(),y:a(),tx:a(),ty:a()}
}
function shape(body,g,phase,P,grow=1){
  const {rest,n,raw,angle}=body
  let x=0,y=0,cx=0,cy=0
  for(let i=0;i<n;i++){
    const u=(i+.5)/n
    let theta=(rest[i]+g[3]*(u-.5)+(g[0]+g[1]*u)*sin(phase-g[2]*u+g[4]*u*(1-u)))*grow
    if(grow!==1)theta+=(1-grow)*(raw[i]-angle)
    let a=P.tx[i]=cos(theta),b=P.ty[i]=sin(theta)
    cx+=P.x[i]=x-a*.5/n;cy+=P.y[i]=y-b*.5/n
    x-=a/n;y-=b/n
  }
  cx/=n;cy/=n
  for(let i=0;i<n;i++){P.x[i]-=cx;P.y[i]-=cy}
}
// Minimize instantaneous dissipation over the three rigid velocities. Each
// segment's normal drag exceeds tangential drag. Include its own spin moment.
function solve(body,P,Q,ratio,out){
  let A=0,B=0,C=0,D=0,E=0,F=0,U=0,V=0,W=0
  let {width,n}=body, inertia=ratio/(12*n*n)
  for(let i=0;i<n;i++){
    let x=.5*(P.x[i]+Q.x[i]), y=.5*(P.y[i]+Q.y[i])
    let a=P.tx[i]+Q.tx[i],b=P.ty[i]+Q.ty[i]
    let w=ratio===1?1:width[i],k=(ratio-1)*w/max(a*a+b*b,1e-12)
    let xx=w+k*b*b, yy=w+k*a*a, xy=-k*a*b
    let ex=x*xy-y*xx, ey=x*yy-y*xy
    let dx=Q.x[i]-P.x[i],dy=Q.y[i]-P.y[i]
    A+=xx;B+=xy;C+=yy;D+=ex;E+=ey;F+=x*ey-y*ex+w*inertia
    U-=xx*dx+xy*dy;V-=xy*dx+yy*dy
    W-=ex*dx+ey*dy+w*inertia*(P.tx[i]*Q.ty[i]-P.ty[i]*Q.tx[i])
  }
  let det=A*C-B*B, r=(C*D-B*E)/det, s=(A*E-B*D)/det
  let da=(W-r*U-s*V)/(F-r*D-s*E)
  out[0]=(C*U-B*V)/det-r*da;out[1]=(A*V-B*U)/det-s*da;out[2]=da
  return out
}
class Swimmer {
  constructor(body,gait=[.22,.68,6,0,0],angle=0,phase=0,grow=1){
    this.body=body;this.g=[...gait];this.phase=phase;this.a=angle;this.x=this.y=0
    this.P=pose(body.n);this.Q=pose(body.n);this.step=[0,0,0];this.work=0
    shape(body,gait,phase,this.P,grow)
  }
  advance(dphase,g,ratio=5,mix=1,grow=1){
    for(let i=0;i<5;i++)this.g[i]+=(g[i]-this.g[i])*mix
    this.phase+=dphase
    shape(this.body,this.g,this.phase,this.Q,grow)
    let [x,y,da]=solve(this.body,this.P,this.Q,ratio,this.step)
    const c=cos(this.a+da*.5),s=sin(this.a+da*.5)
    this.x+=x*c-y*s;this.y+=x*s+y*c;this.a+=da
    this.work+=hypot(x,y)
    let old=this.P;this.P=this.Q;this.Q=old
  }
  points(){
    const p=this.P,n=this.body.n,c=cos(this.a),s=sin(this.a),list=[]
    for(let j=0;j<=n;j++){
      let i=min(j,n-1),h=(j===n?-.5:.5)/n
      let x=p.x[i]+h*p.tx[i],y=p.y[i]+h*p.ty[i]
      list.push([this.x+x*c-y*s,this.y+x*s+y*c])
    }
    return list
  }
}
function trial(body,gait,steps=36,ratio=5,phase=0){
  const w=new Swimmer(body,gait,0,phase)
  for(let i=0;i<steps;i++)w.advance(tau/steps,gait,ratio)
  return [w.x,w.y,w.a]
}
root.Water={tau,wrap,clamp,random,sample,anatomy,Swimmer,trial}
})(globalThis);
