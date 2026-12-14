const {summary}=require('./measure.cjs')
require('../src/song.js')
const r=Water.random(577),res={}
for(let mode of ['clean','tank','rough','reversed','silent']){
  let err=[],range=[],missing=0
  for(let i=0;i<640;i++){
    let a=r()*6.28,h=r()*6.28,d=.48+r()*4,f=Song.notes[i%2]
    let buffers=Song.channel([d*Math.cos(a),d*Math.sin(a)],[0,0],h,f,
      mode==='clean'?0:mode==='rough'?.34:.095,mode==='clean'?0:mode==='rough'?.12:.012,i)
    if(mode==='silent')buffers.forEach(b=>b.fill(0))
    if(mode==='reversed')buffers=[buffers[1],buffers[0],buffers[3],buffers[2]]
    let answer=Song.listen(buffers,f)
    if(!answer){missing++;continue}
    err.push(Math.abs(Water.wrap(answer.bearing+h-a))*180/Math.PI)
    range.push(Math.abs(answer.range-d))
  }
  res[mode]={deg:summary(err),dist:summary(range),missing}
}
console.log(JSON.stringify(res,null,2))
