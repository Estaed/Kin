const path=require('node:path')
require('../src/water.js')
const {random,anatomy,trial,Swimmer,tau}=Water
const rnd=random(145)
function marks(n=96){
  return Array.from({length:n},(_,k)=>{
    const density=.5+rnd()*7, offset=rnd()*6, up=.02+.39*rnd(),curl=rnd()*.27
    return Array.from({length:81},(_,j)=>{
      let u=j/80,a=density*u+offset
      return [u+curl*Math.sin(3*a),up*Math.cos(2*a)+.1*Math.sin(5*a)]
    })
  })
}
function summary(v){
  if(!v.length)return {n:0}
  let a=[...v].sort((a,b)=>a-b)
  return {n:v.length,min:a[0],median:a[a.length>>1],avg:v.reduce((a,b)=>a+b)/v.length,max:a.at(-1)}
}
if(require.main===module){
  const length=[],iso=[],err=[],back=[],idle=[]
  for(const mark of marks()){
    let b=anatomy(mark), g=[.16,.9,6,1.8*rnd()-.9,.32]
    let a=trial(b,g,48),fine=trial(b,g,384),off=trial(b,g,48,1)
    err.push(Math.hypot(...fine.map((v,i)=>v-a[i])))
    iso.push(Math.hypot(off[0],off[1]))
    let w=new Swimmer(b,g)
    for(let i=0;i<96;i++)w.advance(0,g)
    idle.push(Math.hypot(w.x,w.y,w.a))
    for(let i=0;i<96;i++)w.advance(Math.PI/48,g)
    const p=w.points()
    length.push(Math.abs(p.slice(1).reduce((a,[x,y],i)=>a+Math.hypot(x-p[i][0],y-p[i][1]),0)-1))
    for(let i=0;i<96;i++)w.advance(-Math.PI/48,g)
    back.push(Math.hypot(w.x,w.y,w.a))
  }
  console.log(JSON.stringify(Object.fromEntries(Object.entries({length,iso,err,back,idle}).map(([k,v])=>[k,summary(v)])),null,2))
}
module.exports={marks,summary}
