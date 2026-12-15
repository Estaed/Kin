(function(root){
'use strict'
const {trial,clamp,random,wrap,tau}=Water
const center=[.26,.7,6,0,0],scale=[.22,.45,2.7,2.65,3]
function motor(body,turn){
  let inputs=body.rest.concat(body.width.map(x=>x-.75),turn)
  for(const [w,b] of MotorWeights){
    inputs=w.map((row,i)=>{
      let a=b[i]
      for(let j=0;j<row.length;j++)a+=row[j]*inputs[j]
      return Math.tanh(a)
    })
  }
  return inputs.map((v,i)=>center[i]+scale[i]*v)
}
const targets=[-.8,-.6,-.4,-.2,0,.2,.4,.6,.8]
const square=x=>x*x
function score([x,y,da],want,g){
  return x-11*square(da-want)-1.5*square(y)-.12*square(g[0]+g[1]-1)-.12*g[0]*g[0]-.003*g[4]*g[4]
}
// One small population for each bearing. No material from a previous hand.
class School{
  constructor(body){
    this.body=body
    this.random=random(body.hash)
    this.generation=0;this.trials=0
    this.pools=targets.map(a=>[this.test(motor(body,a),a)])
    this.history=[this.report()]
  }
  test(g,want){
    this.trials++
    const motion=trial(this.body,g,32)
    return {g,motion,score:score(motion,want,g)}
  }
  report(){
    const elite=this.pools.map(p=>p[0])
    return {score:elite.reduce((sum,e)=>sum+e.score,0)/elite.length,
      error:elite.reduce((sum,e,i)=>sum+Math.abs(e.motion[2]-targets[i]),0)/elite.length,
      speed:elite[4].motion[0],trials:this.trials}
  }
  // Compute two or three turn targets per tick. A generation becomes
  // visible to the swimmer only when all nine have been compared.
  learn(limit=targets.length){
    const r=this.random,temp=.38/(1+this.generation*.16)
    const next=this.next ??= []
    for(let i=next.length;i<limit;i++){
      const pool=this.pools[i].slice(),n=pool.length
      for(let k=0;k<10;k++){
        const parent=pool[(r()*n)|0].g
        const g=parent.map((a,j)=>clamp(a+(r()+r()-1)*scale[j]*temp,center[j]-scale[j],center[j]+scale[j]))
        pool.push(this.test(g,targets[i]))
      }
      pool.sort((a,b)=>b.score-a.score)
      pool.length=3
      next.push(pool)
    }
    if(next.length<targets.length)return
    this.pools=next;this.next=null
    this.generation++
    this.history.push(this.report())
  }
  command(turn){
    let t=clamp(turn*5+4,0,8),i=Math.min(t|0,7),f=t-i
    const a=this.pools[i][0].g,b=this.pools[i+1][0].g
    return a.map((v,j)=>v+(b[j]-v)*f)
  }
}
root.Mind={motor,School,score,targets}
})(globalThis);
