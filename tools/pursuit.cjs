const {marks,summary}=require('./measure.cjs')
require('../src/policy.js');require('../src/mind.js');require('../src/song.js');require('../src/tide.js')
const lines=[[[1,0],[-1,0]],[[.1,1],[0,0],[.2,-1],[0,0],[.2,1]],...marks(+(process.argv[2]||28))]
const report=[]
for(let i=0;i<lines.length;i++){
  let p=new Tide.Pair(lines[i],.25+.5*(i*17%31)/30)
  if(process.argv.includes('deaf'))p.hearing=false
  if(process.argv.includes('off'))p.ratio=1
  while(!p.contact&&p.time<40){
    if(process.argv.includes('interfere'))p.aim=p.time>4&&p.time<10?[1.8*Math.cos(p.time),-1]:null
    p.tick()
  }
  report.push({i,contact:p.contact,retry:p.retry,gap:p.gap,seek:p.seek,max:p.farthest,end:p.distance})
}
const ok=report.filter(p=>p.contact>0)
console.log(JSON.stringify({n:report.length,reunited:ok.length,first:summary(ok.map(p=>p.contact)),longest:summary(report.map(p=>p.max)),misses:report.filter(p=>!p.contact),report},null,2))
