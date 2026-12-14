const {marks,summary}=require('./measure.cjs')
require('../src/policy.js');require('../src/mind.js');require('../src/song.js');require('../src/tide.js');require('../src/record.js')
const r=Water.random(44)
const results=[]
const special=[[[0,0],[1,0]],[[0,0],[0,1],[0,0]],[[0,0],[1,0],[1,1],[0,1],[0,0]],
  Array.from({length:301},(_,i)=>[Math.cos(i/12),Math.sin(i/12)]),
  Array.from({length:100},(_,i)=>[i%2,i/100]),
  Array.from({length:80},()=>[r(),r()])]
for(const [i,shape] of [...special,...marks(102)].entries()){
  const duration=[0,3,11,25][i%4],cut=[.26,.5,.74][i%3]
  const p=new Tide.Pair(Record.round(Tide.normalized(shape)),cut)
  if(i%5===1)p.hearing=false
  while(!p.contact&&p.time<duration+60){
    p.hearing=!(i%5===1&&p.time>3&&p.time<7)
    p.aim=p.time>2&&p.time<duration+2?[2*Math.cos(p.time*.8),2*Math.sin(p.time*.4)]:null
    p.tick()
  }
  results.push({i,duration,cut,contact:p.contact,retries:p.retry,peak:p.farthest,gap:p.gap})
}
const ok=results.filter(d=>d.contact)
const report={n:results.length,passed:ok.length,afterRelease:summary(ok.map(d=>d.contact-d.duration-2)),fail:results.filter(d=>!d.contact),results}
console.log(JSON.stringify(report,null,1))
