// Visible luminous plankton carry only the normalized line and split.
// Three parity lanes, interleaved so that a fin hides scattered symbols.
(function(root){
'use strict'
const {abs,exp,floor,max,min,round}=Math
const bytes=Parity.bytes,steps=bytes*8+6,polys=[0o171,0o133,0o165]
const cells=120*72
const parity=new Int8Array(128)
for(let i=1;i<128;i++)parity[i]=parity[i>>1]^(i&1)
const perm=Array.from({length:cells*2},(_,i)=>i)
const rng=Water.random(117)
for(let i=perm.length-1;i;i--){
  const j=floor((i+1)*rng())
  ;[perm[i],perm[j]]=[perm[j],perm[i]]
}
const mask=perm.map(()=>rng()<.5?0:1)
const jitter=perm.map(()=>rng()*2-1)
function encode(drawing,cut){
  const raw=Parity.encode(Record.pack({drawing,cut,moves:[]}))
  if(raw.length!==bytes)throw Error('Unexpected drawing length')
  const field=new Uint8Array(perm.length).fill(2)
  let history=0
  for(let i=0;i<steps;i++){
    history=((history<<1)|((raw[i>>3]>>(i&7))&1))&127
    for(let j=0;j<3;j++){
      const index=perm[i*3+j]
      field[index]=parity[history&polys[j]]^mask[index]
    }
  }
  return field
}
function decode(field){
  const cost=new Float32Array(64).fill(-1e7),next=new Float32Array(64)
  const from=new Uint8Array(steps*64)
  cost[0]=0
  for(let i=0;i<steps;i++){
    let q=perm.slice(i*3,i*3+3).map(index=>field[index]*(mask[index]?-1:1))
    for(let j=0;j<64;j++){
      // All generators include the most significant shift bit.
      const s=(parity[j&polys[0]]?q[0]:-q[0])+(parity[j&polys[1]]?q[1]:-q[1])+(parity[j&polys[2]]?q[2]:-q[2])
      let a=j>>1,b=a|32
      let best=cost[a]+s>cost[b]-s?a:b
      from[64*i+j]=best
      next[j]=best===a?cost[a]+s:cost[b]-s
    }
    cost.set(next)
  }
  let state=0
  const raw=new Uint8Array(bytes)
  for(let i=steps-1;i>=0;i--){
    if(i<bytes*8)raw[i>>3]|=(state&1)<<(i&7)
    state=from[64*i+state]
  }
  const result=Parity.decode(raw)
  const v=new DataView(result.buffer)
  if(v.getUint32(0)!==0x4b494e31||v.getUint32(4,true)!==Parity.payload)throw Error('No Kin line found in these pixels.')
  return Record.unpack(result)
}
// Layout is always sampled at 1920 x 1080 in the long orientation.
function sites(i){
  const x=round(i%120*16+8+1.8*jitter[2*i]),y=round(floor(i/120)*15+7.5+1.65*jitter[2*i+1])
  return [min(1913,x),min(1073,y)]
}
const kernel=[]
for(let r=-3;r<=3;r++)for(let c=-3;c<=3;c++)kernel.push(255*exp(-(c*c+r*r)/3.9))
function* expose(drawing,cut,energy){
  const canvas=document.createElement('canvas')
  canvas.width=1920;canvas.height=1080
  const g=canvas.getContext('2d'),field=encode(drawing,cut)
  const pixels=g.createImageData(1920,1080),d=pixels.data
  for(let i=0;i<cells;i++){
    if(i%960===0)yield
    let a=field[i*2],b=field[i*2+1]
    if(a===2&&b===2)continue
    let [x,y]=sites(i)
    x+=(a&1)?3:-3;y+=(b&1)?3:-3
    const gain=energy*(1+.28*jitter[i])
    for(let r=-3,j=0;r<=3;r++){
      let k=4*((y+r)*1920+x-3)
      for(let c=0;c<7;c++,k+=4){
        d[k]=192;d[k+1]=239;d[k+2]=255;d[k+3]=gain*kernel[j++]
      }
    }
  }
  g.putImageData(pixels,0,0)
  return canvas
}
function constellation(drawing,cut,energy=.043){
  const it=expose(drawing,cut,energy)
  for(;;){
    const step=it.next()
    if(step.done)return step.value
  }
}
function measure(rgba){
  const value=new Float32Array(cells*2)
  for(let i=0;i<cells;i++){
    let [x,y]=sites(i)
    const spots=[]
    for(let dy of [-3,3])for(let dx of [-3,3]){
      let q=0
      for(let r=-3;r<=3;r++)for(let c=-3;c<=3;c++){
        let k=4*((y+dy+r)*1920+x+dx+c)
        let v=rgba[k]*.21+rgba[k+1]*.72+rgba[k+2]*.07
        q+=v*(abs(r)<=1&&abs(c)<=1?1/9:-1/40)
      }
      spots.push(q)
    }
    const [a,b,c,d]=spots
    const norm=max(7,abs(a)+abs(b)+abs(c)+abs(d))
    value[2*i]=(b+d-a-c)/norm
    value[2*i+1]=(c+d-a-b)/norm
  }
  return value
}
// Run the local patch model once per light. The two answers are signed
// log likelihood ratios for horizontal and vertical displacement.
function read(rgba){
  const [first,bias,second,out]=Retina
  const patch=new Float32Array(169),scores=new Float32Array(cells*2)
  for(let i=0;i<cells;i++){
    let [x,y]=sites(i),sum=0,sq=0,n=0
    for(let row=-6;row<=6;row++){
      for(let k=4*((y+row)*1920+x-6),j=0;j<13;j++,k+=4){
        const v=.21*rgba[k]+.72*rgba[k+1]+.07*rgba[k+2]
        patch[n++]=v;sum+=v;sq+=v*v
      }
    }
    const mean=sum/169,scale=1/Math.sqrt(4+sq/169-mean*mean)
    for(let j=0;j<169;j++)patch[j]=(patch[j]-mean)*scale
    let a=out[0],b=out[1]
    for(let j=0;j<24;j++){
      let dot=bias[j]
      for(let k=0;k<169;k++)dot+=patch[k]*first[j*169+k]
      if(dot>0){a+=second[j]*dot;b+=second[24+j]*dot}
    }
    scores[i*2]=max(-10,min(10,a));scores[i*2+1]=max(-10,min(10,b))
  }
  return scores
}
function stamp(g,lights){
  const {width:w,height:h}=g.canvas
  g.save()
  if(w<h){
    g.translate(w,0);g.rotate(Math.PI/2)
    g.drawImage(lights,0,0,h,w)
  }else g.drawImage(lights,0,0,w,h)
  g.restore()
}
function save(drawing,cut,water,hand){
  const canvas=document.createElement('canvas')
  const {width:w,height:h}=hand
  const k=min(3240/max(w,h),max(1920/max(w,h),1080/min(w,h)))
  canvas.width=round(w*k);canvas.height=round(h*k)
  const g=canvas.getContext('2d',{alpha:false})
  g.drawImage(water,0,0,canvas.width,canvas.height)
  g.drawImage(hand,0,0,canvas.width,canvas.height)
  stamp(g,constellation(drawing,cut))
  return new Promise((resolve,reject)=>canvas.toBlob(blob=>blob?resolve(blob):reject(Error('Could not save this frame.'))))
}
function sample(source,w,h){
  const canvas=document.createElement('canvas')
  canvas.width=1920;canvas.height=1080
  const g=canvas.getContext('2d',{willReadFrequently:true})
  if(w<h){
    g.translate(0,1080);g.rotate(-Math.PI/2)
    g.drawImage(source,0,0,1080,1920)
  }else g.drawImage(source,0,0,1920,1080)
  return read(g.getImageData(0,0,1920,1080).data)
}
// Normal portraits take the direct path. For a cropped frame or an
// inset, estimate the lost borders and discard samples outside the picture.
function realign(im){
  const turn=im.height>im.width
  const factor=min(1,2560/max(im.width,im.height))
  const plane=document.createElement('canvas')
  const w=plane.width=round(factor*max(im.width,im.height))
  const h=plane.height=round(factor*min(im.width,im.height))
  const g=plane.getContext('2d',{willReadFrequently:true})
  if(turn){g.translate(0,h);g.rotate(-Math.PI/2)}
  g.drawImage(im,0,0,turn?h:w,turn?w:h)
  const found=Register.locate(g.getImageData(0,0,w,h).data,w,h)
  if(!found)throw Error()
  const [left,top,width,height]=found.rect
  const target=document.createElement('canvas')
  target.width=1920;target.height=1080
  const q=target.getContext('2d',{willReadFrequently:true})
  q.drawImage(plane,left,top,width,height,0,0,1920,1080)
  const field=read(q.getImageData(0,0,1920,1080).data)
  for(let i=0;i<cells;i++){
    const [x,y]=sites(i),u=left+x*width/1920,v=top+y*height/1080
    if(u<3||v<3||u>=w-3||v>=h-3)field[i*2]=field[i*2+1]=0
  }
  return decode(field)
}
async function load(file){
  const im=await createImageBitmap(file)
  try{return decode(sample(im,im.width,im.height))}
  catch{
    try{return realign(im)}
    catch{throw Error('No complete line found. Try the uncropped Kin portrait.')}
  }
  finally{im.close()}
}
// Only the light field in decoded video frames is read. The movie is
// muted throughout. Neither its tags nor the audio track are inspected.
async function film(file){
  const el=document.createElement('video'),url=URL.createObjectURL(file)
  el.muted=true;el.preload='auto';el.playsInline=true
  const retry=()=>Error('This film could not be read. Try a still from the original.')
  function wait(event,action){
    return new Promise((resolve,reject)=>{
      const limit=setTimeout(()=>reject(retry()),4500)
      el['on'+event]=()=>{clearTimeout(limit);resolve()}
      el.onerror=()=>{clearTimeout(limit);reject(retry())}
      action()
    })
  }
  try{
    await wait('loadeddata',()=>{el.src=url})
    if(!isFinite(el.duration)||el.duration<=0)throw retry()
    const total=new Float32Array(cells*2)
    for(const f of [.46,.2,.78]){
      await wait('seeked',()=>{el.currentTime=el.duration*f})
      const field=sample(el,el.videoWidth,el.videoHeight)
      try{return decode(field)}catch{}
      for(let i=0;i<field.length;i++)total[i]+=field[i]
    }
    try{return decode(total)}catch{throw Error('No complete line found in these frames.')}
  }finally{
    el.onerror=null;el.removeAttribute('src');el.load();URL.revokeObjectURL(url)
  }
}
root.Portrait={encode,decode,expose,constellation,measure,read,sites,stamp,save,sample,load,film}
})(globalThis);
