// The score is the save file. A 24 kHz PCM recording carries 48 quiet
// orthogonal tones per 320 samples. No RIFF metadata or browser storage.
(function(root){
'use strict'
const N=256,pad=32,hop=N+2*pad,rate=24000,bytesPerBlock=4
// Matched Hann analysis suppresses leakage from the score. Neighbouring
// carriers differ by a quarter cycle modulo pi, so its two side lobes
// do not interfere with their real projections.
const amplitude=.000014
const analysis=Float32Array.from({length:hop},(_,i)=>1-Math.cos(2*Math.PI*(i-pad)/N))
const bank=Array.from({length:48},(_,i)=>Float32Array.from({length:hop},(_,j)=>
  Math.cos(2*Math.PI*((70+i)*(j-pad)/N+.25*i+.5*Math.floor(i*i*.116)))))
const windowFn=Float32Array.from({length:hop},(_,j)=>
  Math.min(1,Math.min(j,hop-1-j)/pad)**2)
const positions=[3,5,6,7,9,10,11,12,13,14,15]
function hamming(value){
  let code=0,check=0,parity=0
  for(let j=0;j<11;j++)if((value>>j)&1){code|=1<<positions[j];check^=positions[j];parity^=1}
  for(let p=1;p<=8;p*=2)if(check&p){code|=1<<p;parity^=1}
  return code|parity
}
function correct(bits,status){
  let check=0,parity=0
  for(let j=0;j<16;j++)if((bits>>j)&1){check^=j;parity^=1}
  if(check&&!parity)throw Error('The song is damaged. Use the original WAV.')
  if(parity){bits^=1<<check;status.repairs++}
  let v=0
  for(let j=0;j<11;j++)v|=((bits>>positions[j])&1)<<j
  return v
}
function crc(data){
  let a=-1
  for(const x of data){
    a^=x
    for(let j=0;j<8;j++)a=(a>>>1)^((a&1)?0xedb88320:0)
  }
  return (a^-1)>>>0
}
function round(points){return points.map(a=>a.map(x=>Math.round(x*16000)/16000))}
function checked(points){
  const distinct=section=>section.some(([x,y])=>x!==section[0][0]||y!==section[0][1])
  if(points.length!==151||!points.every(p=>p.every(Number.isFinite))||
     !distinct(points.slice(0,37))||!distinct(points.slice(-37)))throw Error('This line has no usable split.')
  return points
}
function pack({drawing,cut,moves,blocks=[]}){
  const payload=new Uint8Array(620+(moves.length+blocks.length)*4)
  const v=new DataView(payload.buffer)
  v.setUint32(0,0x4b494e31)
  v.setUint32(4,payload.length,true)
  v.setUint16(8,Math.round(cut*150),true)
  v.setUint16(10,151,true)
  let j=12
  for(const p of drawing)for(const x of p){v.setInt16(j,Math.round(x*16000),true);j+=2}
  for(const p of moves)for(const x of p||[-32,-32]){v.setInt16(j,Math.round(x*1024),true);j+=2}
  for(const tick of blocks){v.setInt16(j,-32767,true);v.setUint16(j+2,tick,true);j+=4}
  v.setUint32(j,crc(payload.subarray(0,j)),true)
  return payload
}
function unpack(data){
  const v=new DataView(data.buffer,data.byteOffset,data.byteLength)
  const last=data.length-4
  if(data.length<620||data.length%4||v.getUint32(0)!==0x4b494e31||v.getUint32(4,true)!==data.length)throw Error('Unrecognized recording.')
  if(v.getUint32(last,true)!==crc(data.subarray(0,last)))throw Error('The recording is incomplete or has changed.')
  const cut=v.getUint16(8,true)/150
  if(cut<.24||cut>.76||v.getUint16(10,true)!==151)throw Error('Unrecognized drawing.')
  let j=12
  const points=(scale)=>[v.getInt16(j,true)/scale,v.getInt16(j+2,true)/scale]
  const drawing=[],moves=[],blocks=[]
  for(;j<616;j+=4)drawing.push(points(16000))
  for(;j<last;j+=4){
    if(v.getInt16(j,true)===-32767){blocks.push(v.getUint16(j+2,true));continue}
    let p=points(1024)
    moves.push(p[0]===-32?null:p)
  }
  return {drawing:checked(drawing),cut,moves,blocks}
}
function wav(samples,bytes){
  const [l,r]=samples,n=l.length
  if(bytes.length/4*hop>n)throw Error('This take needs a longer recording.')
  let peak=1
  for(let i=0;i<n;i++)peak=Math.max(peak,Math.abs(l[i]),Math.abs(r[i]))
  const gain=.93/peak
  const target=new ArrayBuffer(44+4*n),v=new DataView(target)
  const string=(i,s)=>{for(let j=0;j<4;j++)v.setUint8(i+j,s.charCodeAt(j))}
  const put=(i,x)=>v.setUint32(i,x,true),short=(i,x)=>v.setUint16(i,x,true)
  string(0,'RIFF');put(4,target.byteLength-8);string(8,'WAVE');string(12,'fmt ')
  put(16,16);short(20,1);short(22,2);put(24,rate);put(28,rate*4);short(32,4);short(34,16)
  string(36,'data');put(40,n*4)
  const pcm=new Int16Array(target,44)
  const dust=new Float32Array(hop)
  const input=new DataView(bytes.buffer,bytes.byteOffset,bytes.length)
  for(let start=0,b=0;start<n;start+=hop,b+=4){
    dust.fill(0)
    if(b<bytes.length){
      const word=input.getUint32(b,true)
      for(let k=0;k<3;k++){
        const bits=hamming((word>>>(k*11))&2047)
        for(let j=0;j<16;j++){
          const lane=bank[j*3+k]
          let interference=0
          for(let m=pad;m<N+pad;m++)interference+=(l[start+m]+r[start+m])*lane[m]*analysis[m]
          const delta=amplitude*(((bits>>j)&1)?1:-1)-gain*interference/N
          for(let m=0;m<hop;m++)dust[m]+=lane[m]*delta
        }
      }
    }
    for(let m=0;m<hop&&m+start<n;m++){
      const i=m+start,v=dust[m]*windowFn[m]
      pcm[2*i]=Math.round(32767*(l[i]*gain+v))
      pcm[2*i+1]=Math.round(32767*(r[i]*gain+v))
    }
  }
  return target
}
function recover(buf,listen=false){
  const v=new DataView(buf),str=i=>v.getUint32(i)
  const bad=()=>{throw Error('Choose an uncut 24 kHz Kin WAV.') }
  if(v.byteLength<44||str(0)!==0x52494646||str(8)!==0x57415645)bad()
  let channels=0,first=0,size=0
  for(let a=12;a+8<=buf.byteLength;){
    let n=v.getUint32(a+4,true),id=str(a)
    if(a+n+8>buf.byteLength)bad()
    if(id===0x666d7420){
      if(n<16||v.getUint16(a+8,true)!==1||v.getUint32(a+12,true)!==rate||v.getUint16(a+22,true)!==16)bad()
      channels=v.getUint16(a+10,true)
    }
    if(id===0x64617461){first=a+8;size=n;break}
    a+=8+n+(n%2)
  }
  if((channels!==1&&channels!==2)||!first||size%(2*channels))bad()
  const pcm=new Int16Array(buf,first,size/2),status={repairs:0}
  let data=new Uint8Array(8),info=new DataView(data.buffer)
  for(let start=0,b=0;b<data.length;start+=hop,b+=bytesPerBlock){
    if((start+hop)*channels>pcm.length)bad()
    let word=0
    for(let k=0;k<3;k++){
      let bits=0
      for(let j=0;j<16;j++){
        const lane=bank[j*3+k]
        let dot=0
        for(let m=pad;m<N+pad;m++){
          let i=(start+m)*channels
          dot+=lane[m]*analysis[m]*(pcm[i]+pcm[i+channels-1])
        }
        if(dot>0)bits|=1<<j
      }
      word|=correct(bits,status)<<(k*11)
    }
    info.setUint32(b,word,true)
    if(!b&&info.getUint32(0)!==0x4b494e31)bad()
    if(b===4){
      const n=info.getUint32(4,true)
      if(n<620||n>620+4*31*180||n%4)bad()
      const full=new Uint8Array(n);full.set(data);data=full;info=new DataView(data.buffer)
    }
  }
  if(listen){
    if(pcm.length<channels*Overtone.N)bad()
    status.ending=[0,channels-1].map(k=>Float32Array.from({length:Overtone.N},
      (_,i)=>pcm[pcm.length-(Overtone.N-i)*channels+k]/32768))
  }
  return {...unpack(data),...status}
}
async function compose(record,duration){
  if(duration>186)throw Error('For a song, keep your swim under three minutes.')
  const p=new Tide.Pair(record.drawing,record.cut)
  const audio=await Score.render(p,duration,false,record.moves,record.blocks)
  Overtone.add(audio,Overtone.sing(record.drawing,record.cut))
  return wav(audio,pack(record))
}
root.Record={pack,unpack,checked,wav,recover,compose,round}
})(globalThis);
