(function(root){
'use strict'
const {tau,anatomy,sample,Swimmer,clamp,wrap}=Water
const {PI,sin,cos,hypot,abs,atan2,max,min}=Math
const dt=1/90
const smooth=x=>x<=0?0:x>=1?1:x*x*(3-2*x)
const dist=(a,b)=>hypot(a[0]-b[0],a[1]-b[1])
const mix=(a,b,f)=>a+(b-a)*f
function normalized(points){
  let line=sample(points,150),x=0,y=0,l=0
  for(let i=0;i<line.length;i++){
    x+=line[i][0];y+=line[i][1]
    if(i)l+=dist(line[i-1],line[i])
  }
  if(!(l>1e-6))throw Error('Draw a longer line')
  return line.map(([a,b])=>[(a-x/line.length)*2/l,(b-y/line.length)*2/l])
}
function piece(line,size,index){
  const body=anatomy(line),mind=new Mind.School(body)
  const w=new Swimmer(body,mind.command(0),body.angle,index*PI,0)
  for(let i=0;i<body.n;i++){
    w.x+=(body.line[i][0]+body.line[i+1][0])/(2*size*body.n)
    w.y+=(body.line[i][1]+body.line[i+1][1])/(2*size*body.n)
  }
  return {w,mind,size,index,turn:0,speed:1,pos:[w.x*size,w.y*size],voice:null,dir:w.a,heading:w.a,heard:0,
    points(){return w.points().map(([x,y])=>[x*size,y*size])}}
}
class Pair{
  constructor(points,cut=.5){
    const line=normalized(points),j=Math.round(clamp(cut,.25,.75)*150)
    this.line=line;this.cut=j/150;this.time=0;this.ticks=0;this.ratio=5
    this.kids=[piece(line.slice(0,j+1),2*this.cut,0),piece(line.slice(j).reverse(),2-2*this.cut,1)]
    this.distance=dist(...this.kids.map(k=>k.pos));this.farthest=this.distance;this.contact=0
    this.hearing=true;this.calls=[];this.seek=0;this.retry=0;this.grow=0;this.aim=null
    const [a,b]=this.kids.map(k=>k.pos)
    this.axis=atan2(a[1]-b[1],a[0]-b[0])
  }
  tick(){
    const kids=this.kids,t=this.time=++this.ticks*dt
    this.grow=smooth(t/1.45)
    const home=this.contact>0
    // Alternate calls every 1/6 second. Steering between calls uses
    // the last estimate, never ground truth or the other swimmer's pose.
    if(!home&&this.ticks%15===1){
      const source=((this.ticks-1)/15)%2,receiver=kids[1-source],f=Song.pitch((this.ticks-1)/15,this.kids[source].w.body.hash)
      this.sample=this.hearing?Song.channel(kids[source].pos,receiver.pos,
        receiver.w.a,f,.095,.012,this.ticks):null
      const hearing=this.sample?Song.listen(this.sample,f):null
      if(hearing){
        receiver.heading=receiver.w.a+hearing.bearing
        receiver.heard=t;receiver.voice=hearing
      }
      this.calls.push({source,t,f,hearing,pos:[...kids[source].pos]})
      if(this.calls.length>120)this.calls.shift()
    }
    const recent=kids.every(k=>k.voice&&t-k.heard<.55)
    const range=recent?(kids[0].voice.range+kids[1].voice.range)/2:0
    if(!this.seek&&range>1.68&&t>2.9)this.seek=t
    // Missed nose-to-nose approach. Make room for another turn under power.
    if(this.seek&&!home&&!this.aim&&recent&&range<.67){
      this.seek=0;this.retry++
      this.axis=kids[0].heading+PI
    }
    const away=!this.seek
    for(let i=0;i<2;i++){
      const k=kids[i],w=k.w
      const batch=(this.ticks-1+4*i)%8
      if(k.mind.generation<12&&batch>=4)k.mind.learn([2,4,6,9][batch-4])
      let desired=away?this.axis+PI*i:(t-k.heard<.6?k.heading:k.dir)
      if(home)desired=this.heading+.8*sin((t-this.contact)*.42)+.4*(t-this.contact)
      if(this.aim&&i===0)desired=atan2(this.aim[1]-k.pos[1],this.aim[0]-k.pos[0])
      let error=wrap(desired-k.dir)
      // Latch a side when the signal is directly behind.
      if(abs(error)>2.7)error=abs(error)*Math.sign(k.turn||1)
      const cmd=clamp(error*1.25,-.8,.8)
      k.turn=mix(k.turn,cmd,dt*6)
      const rate=(home?.57:1.18+.38*abs(k.turn))/Math.pow(k.size,.55)
      k.speed=mix(k.speed,rate,.07)
      w.advance(tau*dt*k.speed,k.mind.command(k.turn),this.ratio,.09,this.grow)
      k.dir+=wrap(w.a-k.dir)*dt*8
    }
    for(let k of kids)k.pos=[k.w.x*k.size,k.w.y*k.size]
    this.distance=dist(kids[0].pos,kids[1].pos)
    this.farthest=max(this.farthest,this.distance)
    if(!home&&this.seek&&!this.aim&&this.distance<1.2){
      const a=kids[0].points()[0],b=kids[1].points()[0]
      if(dist(a,b)<.16){
        this.contact=t;this.gap=dist(a,b)
        this.meeting=[(a[0]+b[0])*.5,(a[1]+b[1])*.5]
        this.heading=kids[0].dir+.5*wrap(kids[1].dir-kids[0].dir)
      }
    }
  }
}
root.Tide={Pair,normalized,dist,dt,smooth,mix}
})(globalThis);
