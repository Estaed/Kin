// Two simulated ears on each axis. The receiver gets PCM and the pitch it
// listens for. The environment alone has the two world-space positions.
(function(root){
'use strict'
const {sin,cos,PI,hypot,atan2,exp,sqrt}=Math,tau=PI*2
const rate=24000, speed=144, length=1200, radius=.078
const notes=[220,329.6275569]
const cache=new Map()
const theme=[
  [50,57,62,64,57,62,54,57,50,66,57,64,62,57,54,64],
  [47,54,57,62,54,66,57,64,50,62,54,61,57,62,54,69],
  [43,50,59,62,54,57,59,66,50,62,55,59,57,62,54,64],
  [45,52,57,61,52,62,57,64,50,57,52,64,57,61,52,57]
]
const hz=m=>440*2**((m-69)/12)
function pitch(i,seed){
  const bar=theme[(i>>4)%4]
  const pos=i%16,step=(seed>>>(pos*2))&3
  return hz(bar[pos%4===0||step>1?pos:(pos+2+step*2)%16])
}
function call(f){
  if(cache.has(f))return cache.get(f)
  const samples=new Float32Array(rate*.85),C=new Float64Array(length),S=C.slice()
  for(let i=0;i<samples.length;i++){
    let t=i/rate,a=tau*f*t
    const env=(1-exp(-t*290))*exp(-t*6.8)*Math.min(1,(samples.length-i)/430)
    samples[i]=env*(.79*sin(a)+.14*sin(2*a+.32*sin(t*22))+.09*sin(3*a+.5)+.08*sin(1.004*a))
    if(i<length){C[i]=cos(a);S[i]=sin(a)}
  }
  const result={samples,C,S};cache.set(f,result);return result
}
const ears=[[1,0],[-1,0],[0,1],[0,-1]]
function channel(source,listener,heading,f,reflection=.115,noise=.014,seed=1){
  const {samples}=call(f)
  const initial=hypot(source[0]-listener[0],source[1]-listener[1])
  const buffers=[]
  const c=cos(heading),s=sin(heading)
  // Open the integration window six milliseconds after the wavefront.
  const gate=Math.floor(rate*(initial/speed+.006))
  for(const [a,b] of ears){
    let x=listener[0]+radius*(a*c-b*s),y=listener[1]+radius*(a*s+b*c)
    let d=hypot(source[0]-x,source[1]-y)
    let offset=gate-rate*d/speed,j=Math.floor(offset),p=offset-j
    // An early reflection arrives from a different direction.
    let echo=j-177+Math.round(12*(a*.6+b*.8))
    const gain=1/(1+d),out=new Float32Array(length)
    for(let i=0;i<length;i++){
      seed=Math.imul(1664525,seed)+1013904223>>>0
      let v=samples[i+j]*(1-p)+samples[i+j+1]*p
      out[i]=(v+(samples[i+echo]||0)*reflection)*gain+noise*(seed/2147483648-1)
    }
    buffers.push(out)
  }
  return buffers
}
function listen(buffers,f){
  const {C,S}=call(f)
  const signal=buffers.map(arr=>{
    let re=0,im=0
    for(let i=0;i<length;i++){re+=arr[i]*C[i];im-=arr[i]*S[i]}
    return [re,im]
  })
  function phase([a,b],[c,d]){return atan2(b*c-a*d,a*c+b*d)}
  const x=phase(signal[0],signal[1]),y=phase(signal[2],signal[3])
  const strength=signal.reduce((a,[x,y])=>a+hypot(x,y),0)/(4*length)
  if(strength<.004||hypot(x,y)<.3)return null
  return {bearing:atan2(y,x),range:Math.max(.1,.35/strength-1),strength}
}
root.Song={channel,listen,call,notes,rate,pitch,hz}
})(globalThis);
