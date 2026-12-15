// Find a missing border without storing the source image or drawing.
// The second harmonic estimates scale. The small nonperiodic offsets
// of the lights distinguish the correct cell from its neighbours.
(function(root){
'use strict'
const {min,max,cos,sin,round,floor,ceil,sqrt,PI}=Math
function highpass(data,w,h){
  const stride=w+1,sums=new Float64Array((w+1)*(h+1))
  const z=new Float32Array(w*h),cols=new Float32Array(w),rows=new Float32Array(h)
  for(let y=0,i=0;y<h;y++){
    let sum=0
    for(let x=0;x<w;x++,i++){
      sum+=z[i]=data[i*4]*.21+data[i*4+1]*.72+data[i*4+2]*.07
      sums[(y+1)*stride+x+1]=sums[y*stride+x+1]+sum
    }
  }
  for(let y=0;y<h;y++){
    const t=max(0,y-3)*stride,b=min(h,y+4)*stride
    let row=0
    for(let x=0;x<w;x++){
      const l=max(0,x-3),r=min(w,x+4),j=y*w+x
      const mean=(sums[b+r]-sums[t+r]-sums[b+l]+sums[t+l])*stride/((b-t)*(r-l))
      const d=z[j]-mean
      // Strong type, player controls and window edges can outvote a faint lattice.
      const v=z[j]=Math.abs(d)>12?0:max(-1.8,min(4,d))
      cols[x]+=v;row+=v
    }
    rows[y]=row
  }
  return {z,cols,rows}
}
function axis(plan,q,n,bias){
  const m=q.length,N=plan.size
  let mean=0,ss=0
  for(let i=0;i<m;i++)mean+=q[i]/m
  for(let i=0;i<m;i++){q[i]-=mean;ss+=q[i]**2}
  if(ss<1)return null
  plan.transform(q)
  let k=0,amp=0
  const lo=floor(N*2*n*.79/m),hi=min(ceil(N*2*n*1.83/m),floor(.44*N))
  for(let i=lo;i<hi;i++){
    const a=plan.amplitude(i)
    if(a>amp){k=i;amp=a}
  }
  const strength=amp/sqrt(m*ss)
  if(strength<.083)return null
  const a=plan.amplitude(k-1),b=plan.amplitude(k+1)
  const period=N/(k+.5*(a-b)/(a+b-2*amp))
  const width=2*n*period
  let re=0,im=0
  for(let i=0;i<m;i++){
    const phase=i*2*PI/period
    re+=cos(phase)*q[i];im-=sin(phase)*q[i]
  }
  const offset=(.5-Math.atan2(im,re)/(2*PI))*period+.5-bias*width
  const margin=.035*width
  const starts=[]
  for(let x=offset+period*ceil((min(0,m-width)-margin-offset)/period);x<=max(0,m-width)+margin;x+=period)starts.push(x)
  return {width,starts,strength}
}
function locate(data,w,h){
  if(w<740||h<420)return null
  const {z,cols,rows}=highpass(data,w,h),fft=new Spectrum(32768)
  const x=axis(fft,cols,120,.5/1920),y=axis(fft,rows,72,0)
  if(!x||!y||x.width<740||y.width<420)return null
  const points=[]
  for(let i=0;i<8640;i++){
    const j=i*4951%8640
    const [u,v]=Portrait.sites(j)
    const a=2*(j%120*16+8)-u,b=2*(floor(j/120)*15+7.5)-v
    if((u-a)**2+(v-b)**2>=8)points.push([u+.5,v+.5,a+.5,b+.5])
  }
  const count=min(points.length,1024)
  function project(d,offset,len,n){
    const scale=len/(d?1080:1920),q=new Int32Array(n*4)
    for(let i=0;i<n;i++){
      const p=points[i]
      for(let j=0;j<4;j++)q[i*4+j]=floor((p[d+(j&2)]+(j&1?3:-3))*scale+offset)
    }
    return q
  }
  function score(a,b){
    let sum=0
    for(let i=0;i<a.length;i+=4){
      if(a[i]<4||b[i]<4||a[i+1]>=w-4||b[i+1]>=h-4)continue
      let top=b[i]*w,bot=b[i+1]*w,l=a[i],r=a[i+1]
      sum+=z[top+l]+z[top+r]+z[bot+l]+z[bot+r]
      top=b[i+2]*w;bot=b[i+3]*w;l=a[i+2];r=a[i+3]
      sum-=z[top+l]+z[top+r]+z[bot+l]+z[bot+r]
    }
    return sum/(a.length/4)
  }
  let best=-Infinity,rect
  const hor=x.starts.map(t=>project(0,t,x.width,count))
  for(const top of y.starts){
    const vert=project(1,top,y.width,count)
    for(let i=0;i<hor.length;i++){
      const s=score(hor[i],vert)
      if(s>best){best=s;rect=[x.starts[i],top,x.width,y.width]}
    }
  }
  if(!rect||best<.7)return null
  for(let d of [0,1,0,1]){
    const other=project(1-d,rect[1-d],rect[3-d],points.length)
    let fit=-Infinity,off,span
    const n=round(rect[d+2])
    for(let k=n-2;k<=n+2;k++){
      const c=round(rect[d]+(rect[d+2]-k)*.5)
      for(let i=c-1;i<=c+1;i++){
        const test=project(d,i,k,points.length)
        const value=d?score(other,test):score(test,other)
        if(value>fit){fit=value;off=i;span=k}
      }
    }
    rect[d]=off;rect[d+2]=span
  }
  return {rect,best,snr:[x.strength,y.strength]}
}
root.Register={locate}
})(globalThis);
