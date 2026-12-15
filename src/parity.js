// Four interleaved, shortened Reed-Solomon (179,155) words over GF(256).
// One Viterbi slip can ruin adjacent bytes. Give each byte a different lane.
(function(root){
'use strict'
const payload=620,lanes=4,n=179,checks=24
const powers=new Uint8Array(510),logs=new Uint8Array(256)
let p=1
for(let i=0;i<255;i++){
  powers[i+255]=powers[i]=p;logs[p]=i
  p<<=1
  if(p&256)p^=0x11d
}
const mul=(a,b)=>a&&b?powers[logs[a]+logs[b]]:0
const inv=a=>powers[255-logs[a]]
const invalid=()=>{throw Error('Not enough lights.')}
function syndromes(word){
  return Array.from({length:checks},(_,i)=>{
    let value=0
    for(const x of word)value=mul(value,powers[i])^x
    return value
  })
}
// The known locations are either the blank parity suffix (writing)
// or the roots of the locator (reading). Solve for their values.
function repair(word,locations,s){
  const m=locations.length
  const a=Array.from({length:m},(_,i)=>[...locations.map(j=>powers[(i*(n-j-1))%255]),s[i]])
  for(let i=0;i<m;i++){
    const pivot=a[i][i]
    if(!pivot)invalid()
    const factor=inv(pivot)
    for(let j=i;j<=m;j++)a[i][j]=mul(a[i][j],factor)
    for(let k=0;k<m;k++)if(k!==i){
      const v=a[k][i]
      for(let j=i;j<=m;j++)a[k][j]^=mul(v,a[i][j])
    }
  }
  for(let i=0;i<m;i++)word[locations[i]]^=a[i][m]
  if(syndromes(word).some(Boolean))invalid()
}
// Berlekamp-Massey on consecutive syndromes, then search the 179 sites.
function locate(s){
  let c=[1],b=[1],length=0,shift=1,last=1
  for(let i=0;i<checks;i++){
    let d=s[i]
    for(let j=1;j<=length;j++)d^=mul(c[j],s[i-j])
    if(d){
      const old=c.slice(),scale=mul(d,inv(last))
      for(let k=0;k<b.length;k++)c[k+shift]=(c[k+shift]||0)^mul(scale,b[k])
      if(2*length<=i){
        b=old;length=i+1-length;last=d;shift=0
      }
    }
    shift++
  }
  if(length>checks/2)invalid()
  const where=[]
  for(let j=0;j<n;j++){
    let y=0,x=powers[255-(n-j-1)]
    for(let k=length;k>=0;k--)y=mul(y,x)^c[k]
    if(y===0)where.push(j)
  }
  if(where.length!==length)invalid()
  return where
}
function apply(input,write){
  if(input.length!==(write?payload:n*lanes))invalid()
  const result=new Uint8Array(n*lanes)
  result.set(input)
  for(let i=0;i<lanes;i++){
    const word=Uint8Array.from({length:n},(_,j)=>result[j*lanes+i])
    const s=syndromes(word)
    if(!s.some(Boolean))continue
    const where=write?Array.from({length:checks},(_,j)=>j+n-checks):locate(s)
    repair(word,where,s)
    for(let j=0;j<n;j++)result[j*lanes+i]=word[j]
  }
  return write?result:result.slice(0,payload)
}
root.Parity={encode:data=>apply(data,true),decode:data=>apply(data,false),payload,bytes:n*lanes}
})(globalThis);
