require('../src/parity.js')
require('../src/water.js')
require('../src/record.js')
require('../src/retina.js')
require('../src/portrait.js')
const rng=Water.random(2976)
const summary={lanes:4,perLaneLimit:12,levels:[],uniform:false,uncoded:0,noiseAccepts:0}
for(let n of [0,1,4,8,11,12,13,20]){
  let equal=0,exceptions=0,other=0
  for(let t=0;t<100;t++){
    const orig=Uint8Array.from({length:620},()=>rng()*256|0)
    const scratch=Parity.encode(orig)
    for(let lane=0;lane<4;lane++){
      const index=new Set()
      while(index.size<n)index.add(rng()*179|0)
      for(const j of index)scratch[j*4+lane]^=1+(rng()*255|0)
    }
    try{
      const result=Parity.decode(scratch)
      if(result.every((x,i)=>x===orig[i]))equal++
      else other++
    }catch{exceptions++}
  }
  summary.levels.push({changed:n*4,equal,exceptions,other})
}
for(let i=0;i<65;i++){
  let field=Float32Array.from({length:17280},()=>i?rng()-.5:0)
  try{Portrait.decode(field);if(i)summary.noiseAccepts++;else summary.uniform=true}catch{}
}
for(let i=0;i<30;i++){
  let drawing=Array.from({length:151},(_,j)=>[(j-70)/140,Math.sin(i*j*.03)*.25])
  let packet=Portrait.encode(drawing,.5)
  let field=Float32Array.from(packet,x=>x===2?0:x*2-1)
  const saved=Portrait.decode(field)
  const a=Record.pack(saved),b=Record.pack({drawing,cut:.5,moves:[]})
  if(a.every((x,i)=>x===b[i]))summary.uncoded++
}
console.log(JSON.stringify(summary,null,2))
