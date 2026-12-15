// Time is x. Frequency is y. The two halves sound on different channels.
// These five seconds can be read in any spectrogram. No byte decoder needed.
(function(root){
'use strict'
const rate=24000,seconds=5,size=2048,side=256,base=686
const {max,min,round,sin,cos,PI}=Math
const N=rate*seconds,tau=2*PI
const env=Float32Array.from({length:size},(_,i)=>.5-.5*cos(tau*i/size))
function sing(line,cut){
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
function add(audio,stereo){
  for(let i of [0,1]){
    const ch=audio[i],start=ch.length-N
    if(start<0)throw Error('Incomplete ending.')
    for(let j=0;j<N;j++)ch[start+j]+=stereo[i][j]
  }
  return audio
}
root.Overtone={sing,add,N,size,side,base}
})(globalThis);
