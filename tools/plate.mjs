// Use the workshop Scene renderer to annotate an actual four-ear measurement.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {createRequire} from 'node:module'
const require=createRequire(import.meta.url)
const kit=process.env.KIN_OBJE||'D:/TarikOS/.brain/skills/obje'
const {sahnePage,slabDefs}=await import(pathToFileURL(resolve(kit,'style/sahne.mjs')))
for(const f of ['water','policy','mind','song','tide','record'])require('../src/'+f+'.js')
const b=readFileSync('performance/Kin.wav')
const seed=Record.recover(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))
const meta=JSON.parse(readFileSync('qa/r26/geometry.json'))
const p=new Tide.Pair(seed.drawing,seed.cut)
while(p.ticks<meta.tick)p.tick()
if(!p.kids.every((k,i)=>k.w.body.hash===meta.bodies[i].hash))throw Error('Different anatomies')
const call=p.calls.at(-1)
if(call.source!==0)throw Error('Expected blue to call')
const bearing=call.hearing.bearing*180/Math.PI
const tone=call.f.toFixed(1)+' Hz'
const art='data:image/png;base64,'+readFileSync('qa/r26/optix.png').toString('base64')
const earNames=['Front','Back','Left','Right']
const sampleCount=360
const chart=p.sample.map((channel,j)=>{
  const y=595+67*j
  const d=Array.from(channel.subarray(0,sampleCount),(x,i)=>[170+810*i/(sampleCount-1),y-65*x].map(v=>v.toFixed(2)).join(',')).join(' ')
  return '<text x="50" y="'+(y+9)+'">'+earNames[j]+'</text><path stroke="#32414a" stroke-width="2" d="M170 '+y+'h810"/>'+
    '<polyline fill="none" stroke="#ffb56e" stroke-linejoin="round" stroke-width="2.4" points="'+d+'"/>'
}).join('')
let ticks=''
for(let i=0;i<=15;i++){
  const x=170+i*54
  ticks+='<path d="M'+x+' 847v'+(i%5?7:13)+'" stroke="#899499" stroke-width="2"/>'
  if(i%5===0)ticks+='<text x="'+x+'" y="898" text-anchor="middle">'+i+' ms</text>'
}
const plate='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1030 945">'+slabDefs()+
  '<g filter="url(#ob-slab)"><rect width="1030" height="935" rx="23" fill="#18313c"/><rect x="4" y="4" width="1022" height="921" rx="20" fill="#001622"/></g>'+
  '<svg x="18" y="18" width="994" height="490" viewBox="239 74 975 560"><image width="1440" height="810" href="'+art+'"/></svg>'+
  '<g fill="#ccdae0" font-family="Manrope" font-size="28" font-weight="600">'+
  '<text x="50" y="71" fill="#91e3ff">Blue calls</text><text x="980" y="71" text-anchor="end" fill="#ffb56e">Amber listens</text>'+
  '<path d="M49 515H981" stroke="#32414a" stroke-width="2"/>'+chart+ticks+'</g></svg>'
mkdirSync('.tmp',{recursive:true})
const out='qa/'+process.argv[2]+'/'
writeFileSync(out+'call.json',JSON.stringify({call,frame:meta.tick,hz:Song.rate,used:sampleCount,channels:p.sample.length,samples:p.sample[0].length,bearing},null,2))
for(const theme of ['dark','light']){
  const html=sahnePage({theme,view:'2d',title:'Kin · One call',headline:'They swim by ear.',
    body:'One note reaches four sensors at slightly different times. Amber uses the delays to estimate the direction of Blue.',
    anchor:{value:bearing.toFixed(1)+'°',line:'Relative to Amber’s heading'},
    source:'Kin · '+call.t.toFixed(2)+' s into the swim · '+tone,
    figure:plate,box:{x:812,y:76,w:1030},isoCss:'',
    extraCss:'.sahne h1.manset{width:640px;top:127px;font-size:110px}.sahne .alt{width:594px;top:411px;font-size:39px;line-height:1.37}.sahne .capa{top:732px}.sahne .kaynak{font-size:27px;top:981px}.sahne .derz{display:none}.sahne::after{opacity:.1}.sahne .iso-stage{z-index:51}.sahne .capa-deger{color:#bd3800}.sahne[data-theme="light"] .capa-deger{color:#ff7e41}.sahne[data-theme="light"] .kaynak{color:#393939}'
  })
  writeFileSync('.tmp/call-'+theme+'.html',html.replace('lang="tr"','lang="en"').replace('They swim by ear.','They swim<br>by ear.'))
}
