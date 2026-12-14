const {marks,summary}=require('./measure.cjs')
require('../src/policy.js')
require('../src/mind.js')
const {trial,anatomy}=Water
const m=marks(60)
let data={fixed:[],learned:[],refined:[]}
let times=[]
for(const line of m){
  const b=anatomy(line)
  let t=performance.now(),s=new Mind.School(b)
  for(let j=0;j<12;j++)s.learn()
  times.push(performance.now()-t)
  for(const a of Mind.targets){
    for(const [name,g] of Object.entries({fixed:[.26,.7,6,-a*2.7,0],learned:Mind.motor(b,a),refined:s.command(a)})){
      const d=trial(b,g,96)
      data[name].push([Math.abs(d[2]-a),d[0],Math.abs(d[1]),Mind.score(d,a,g)])
    }
  }
}
const report={ms:summary(times)}
for(let key in data){
  report[key]=Object.fromEntries(['error','progress','slip','reward'].map((k,i)=>[k,summary(data[key].map(row=>row[i]))]))
}
console.log(JSON.stringify(report,null,2))
