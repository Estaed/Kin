// The live and offline graphs use the same event functions. All sounds are synthesized here.
(function(root){
'use strict'
const {exp,sin,PI,cos,pow,min,max}=Math
const {hz,rate,call}=Song
const table=new Map()
function samples(type,note){
  const id=type+note
  if(table.has(id))return table.get(id)
  const f=hz(note)
  const length=type==='bow'?5.4:type==='bell'?4:3.8
  let a=new Float32Array(Math.round(rate*length))
  for(let i=0;i<a.length;i++){
    let t=i/rate,p=2*PI*f*t,z=0
    if(type==='bow'){
      const v=.18*sin(4.1*t)+.11*sin(12.67*t)
      z=(.52*sin(p+v)+.23*sin(p*1.004-v)+.14*sin(p*2+.28*sin(t*3))+.085*sin(p*3-v)+.04*sin(p*5+v))*
        (1-exp(-t*2.2))*exp(-t*.62)
    }else if(type==='bell'){
      z=(.6*sin(p)+.17*sin(2.001*p)+.12*sin(2.994*p)+.11*sin(4.1*p)*exp(-t*7)+.14*sin(p*1.002))*
        (1-exp(-t*115))*exp(-t*1.65)
    }else{
      z=(sin(p-.27*exp(-t*15))+.49*sin(p*1.5)*exp(-t*2)+.16*sin(2*p))*(1-exp(-t*8))*exp(-t*.92)
    }
    a[i]=z*min(1,(length-t)*3)
  }
  table.set(id,a)
  return a
}
class Orchestra{
  constructor(ac,volume=1,bedOnly=false){
    this.ac=ac;this.bank=new Map();this.bedOnly=bedOnly
    const impulse=ac.createBuffer(2,ac.sampleRate*3,ac.sampleRate)
    const r=Water.random(412)
    for(let j=0;j<2;j++){
      let x=impulse.getChannelData(j)
      for(let i=0;i<x.length;i++){
        const t=i/ac.sampleRate
        x[i]=t>.025?(r()*2-1)*exp(-t*2.03)*(1-exp(-t*18)):0
      }
    }
    const mix=this.mix=ac.createGain(),dry=this.dry=ac.createGain()
    const reverb=ac.createConvolver(),wet=ac.createGain(),filter=ac.createBiquadFilter()
    reverb.buffer=impulse
    filter.type='lowpass';filter.frequency.value=5300
    dry.connect(filter);filter.connect(mix);filter.connect(reverb);reverb.connect(wet);wet.connect(mix)
    wet.gain.value=1.35;mix.gain.value=volume
    mix.connect(ac.destination)
    this.live=[];this.enabled=volume>0
  }
  volume(on){
    this.enabled=on
    this.mix.gain.setTargetAtTime(+on,this.ac.currentTime,.03)
  }
  stop(){
    let now=this.ac.currentTime
    for(let [src,gain] of this.live){
      gain.gain.setTargetAtTime(0,now,.034)
      src.stop(now+.21)
    }
    this.live=[]
  }
  voice(arr,amp,pan,time,raw=false){
    const ac=this.ac
    let b=this.bank.get(arr)
    if(!b){
      b=ac.createBuffer(1,arr.length,rate)
      b.copyToChannel(arr,0)
      if(!raw)this.bank.set(arr,b)
    }
    const src=ac.createBufferSource(),gain=ac.createGain(),p=ac.createStereoPanner()
    src.buffer=b;p.pan.value=Water.clamp(pan,-1,1);gain.gain.value=amp
    src.connect(gain);gain.connect(p);p.connect(raw?this.mix:this.dry)
    src.start(time)
    const entry=[src,gain]
    this.live.push(entry)
    src.onended=()=>{const i=this.live.indexOf(entry);if(i!==-1)this.live.splice(i,1)}
  }
  pluck(note,pan=0){this.voice(samples('bell',note),.115,pan,this.ac.currentTime)}
  play(pair,base){
    const t=base+pair.time
    if(pair.contact===pair.time){
      if(this.bedOnly)return
      this.voice(samples('low',38),.32,0,t)
      pair.ringing?.forEach((ch,j)=>this.voice(ch,1,j?1:-1,t+1,true))
      ;[62,69,76,78,81,88].forEach((m,i)=>this.voice(samples('bell',m),.21-i*.025,.52*sin(i*1.8),t+.106*i+.024*i*i))
      ;[50,54,57,64].forEach((m,i)=>this.voice(samples('bow',m),.215,.49*cos(i*3),t+.12*i))
    }
    if(pair.contact||pair.ticks%15!==1)return
    const note=pair.calls.at(-1),j=(pair.ticks-1)/15,i=j%16,bar=(j>>4)%4
    if(!this.bedOnly){
      const gain=[.147,.026,.065,.034,.043,.079,.021,.034,.099,.022,.036,.09,.025,.06,.036,.023][i]
      const pan=note.pos[0]*.44
      this.voice(call(note.f).samples,gain,pan,t)
      if(i%4===0)this.voice(samples('bell',Math.round(69+12*Math.log2(note.f/440))+12),.061,-pan,t+.004)
    }
    if(i===0){
      const chord=[[38,45,54,64],[35,42,50,57],[31,43,50,59],[33,40,52,62]][bar]
      this.voice(samples('low',chord[0]),.23,0,t)
      chord.forEach((n,k)=>this.voice(samples('bow',n),k?.17:.21,.48*cos(k*2),t+k*.075))
    }
  }
}
async function render(pair,duration,bedOnly=false,moves=[],blocks=[]){
  const ac=new OfflineAudioContext(2,Math.ceil(duration*rate),rate)
  const o=new Orchestra(ac,1,bedOnly)
  for(let i=0;i<duration*90;i++){
    pair.hearing=!blocks.some(b=>i>=b&&i<b+360)
    pair.aim=moves[Math.floor(i/3)]||null
    pair.tick();o.play(pair,0)
  }
  const b=await ac.startRendering()
  return [b.getChannelData(0),b.getChannelData(1)]
}
root.Score={Orchestra,render}
})(globalThis);
