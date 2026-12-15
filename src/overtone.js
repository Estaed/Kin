// Time is x. Frequency is y. The two halves sound on different channels.
// These five seconds can be read in any spectrogram. No byte decoder needed.
(function(root){
'use strict'
const rate=24000,seconds=5,size=2048,side=256,base=686
const {max,min,round,sin,cos,PI}=Math
const N=rate*seconds,tau=2*PI
const env=Float32Array.from({length:size},(_,i)=>.5-.5*cos(tau*i/size))
function* phrase(line,cut){
  const stereo=[new Float32Array(N),new Float32Array(N)]
  const r=Water.random(172)
  const center=[],span=[]
  for(let k of [0,1]){
    const v=line.map(p=>p[k])
    center[k]=(max(...v)+min(...v))/2
    span[k]=max(...v)-min(...v)
  }
  const scale=.94/max(...span)
  for(let i=0;i<150;i++){
    if(i%5===0)yield
    const ch=stereo[+(i>=round(cut*150))]
    const [x,y]=line[i]
    const [a,b]=line[i+1]
    const grains=min(96,max(4,Math.ceil(Math.hypot(a-x,b-y)*scale*1060)))
    for(let j=0;j<grains;j++){
      const f=(j+.5)/grains
      const u=(x+(a-x)*f-center[0])*scale+.5
      const v=(y+(b-y)*f-center[1])*scale+.5
      const n=round((.5+4*u)*rate)-size/2
      const omega=(base+side*v)*tau/size
      const phi=r()*tau
      const c=cos(omega),s=sin(omega)
      let re=cos(phi),im=sin(phi)
      for(let k=0;k<size;k++){
        ch[n+k]+=re*env[k]
        let tmp=re*c-im*s;im=re*s+im*c;re=tmp
      }
    }
  }
  // Bound individual grains even when a guest retraces a stroke many times.
  let peak=0
  for(let ch of stereo)for(let i=0;i<N;i++)peak=max(peak,Math.abs(ch[i]))
  const gain=min(.00016,.00105/max(.001,peak))
  for(let ch of stereo)for(let i=0;i<N;i++)ch[i]*=gain
  return stereo
}
function sing(line,cut){
  const it=phrase(line,cut)
  for(;;){
    const step=it.next()
    if(step.done)return step.value
  }
}
function add(audio,stereo){
  for(let i of [0,1]){
    const ch=audio[i],start=ch.length-N
    if(start<0)throw Error('Incomplete ending.')
    for(let j=0;j<N;j++)ch[start+j]+=stereo[i][j]
  }
  return audio
}
// Only PCM enters this reader. A radix-2 Hann STFT with a 375-sample hop
// maps the last five seconds to 257 times and 257 frequencies per side.
const rev=new Uint16Array(size)
for(let i=1;i<size;i++)rev[i]=(rev[i>>1]>>1)|(i&1?size/2:0)
const c=Float32Array.from({length:size/2},(_,i)=>cos(tau*i/size))
const s=Float32Array.from({length:size/2},(_,i)=>-sin(tau*i/size))
function* cloud(channels){
  const real=new Float32Array(size),imag=new Float32Array(size)
  const spectra=[]
  for(let ch of channels){
    const result=new Float32Array((side+1)**2)
    for(let x=0;x<=side;x++){
      if(x%8===0)yield
      const at=ch.length-N+rate/2+x*375-size/2
      for(let j=0;j<size;j++)real[rev[j]]=env[j]*ch[at+j]
      imag.fill(0)
      for(let h=1;h<size;h*=2){
        const stride=size/(h*2)
        for(let start=0;start<size;start+=h*2){
          for(let j=0;j<h;j++){
            const a=start+j,b=a+h,k=j*stride
            const re=c[k]*real[b]-s[k]*imag[b],im=c[k]*imag[b]+s[k]*real[b]
            real[b]=real[a]-re;real[a]+=re
            imag[b]=imag[a]-im;imag[a]+=im
          }
        }
      }
      for(let j=base;j<=base+side;j++){
        const power=real[j]*real[j]+imag[j]*imag[j]
        result[x*(side+1)+j-base]=Math.sqrt(power)*2/size
      }
    }
    spectra.push(result)
  }
  // Only occupied spectral cells seed particles. A blank chord leaves none.
  const weights=[],ids=[],r=Water.random(137)
  let total=0,blue=0,x1=side,x2=0,y1=side,y2=0
  for(let channel=0;channel<2;channel++){
    let a=spectra[channel]
    for(let i=0;i<a.length;i++){
      const w=min(1,(a[i]-.0000038)*84000)
      if(!(w>0))continue
      let x=(i/(side+1))|0,y=i%(side+1)
      x1=min(x1,x);x2=max(x2,x);y1=min(y1,y);y2=max(y2,y)
      total+=w;weights.push(total);ids.push(i)
    }
    if(channel===0)blue=total
  }
  if(total<30)return null
  const pos=new Int32Array(65536)
  const scale=.75/(side*.94)
  let j=0
  for(let i=0;i<32768;i++){
    const target=(i+r())/32768*total
    while(weights[j]<target)j++
    const x=(ids[j]/(side+1))|0,y=ids[j]%(side+1)
    const radius=i%6?.0027:.021
    pos[2*i]=round(65536*(.5+(x-side/2)*scale+radius*(r()+r()+r()-1.5)))
    pos[2*i+1]=round(65536*(.5+(y-side/2)*scale+radius*(r()+r()+r()-1.5)))
  }
  return {pos,cut:blue/total,aspect:[(x2-x1)*scale,(y2-y1)*scale],cells:ids.length}
}
root.Overtone={phrase,sing,add,N,cloud}
})(globalThis);
