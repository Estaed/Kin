'use strict'
const $=id=>document.getElementById(id)
const {sin,cos,hypot,PI,abs,min,max}=Math
const {dt,mix,smooth,dist}=Tide
const {tau,clamp}=Water
const hand=$('hand'),ctx=hand.getContext('2d'),stage=$('ocean')
let lens
try{lens=new Lens($('water'))}catch(e){
  $('alert').textContent=e.message;$('alert').hidden=false;throw e
}
const current=lens.hdr?new Current(lens):null
const after=new After(lens)
let music=null,audioBase=null,enabled=true
function startMusic(){
  if(!window.AudioContext)return
  if(!music){
    try{music=new Score.Orchestra(new AudioContext(),+enabled)}
    catch{notice('Audio is unavailable on this device.');return}
  }
  if(!paused&&music.ac.state!=='running')music.ac.resume()
}
$('sound').onclick=()=>{
  enabled=!enabled;startMusic();music?.volume(enabled)
  $('waves').setAttribute('d',enabled?'M16 8q4 4 0 8M19 5q7 7 0 14':'M16 9l6 6M22 9l-6 6')
  $('sound').setAttribute('aria-label',enabled?'Mute':'Unmute')
  $('sound').title=enabled?'Mute (M)':'Unmute (M)'
}
let W,H,D,mode='',drawing=[],cut=.5,moves=[],playback=null,pair=null,t=0,last=0,acc=0,paused=false,holding=false
let ending=null,blocks=[],lab=false,blocked=0
let roll=0,view=[0,0,1],trace=[],pointer=null,contactTime=0
const reduced=matchMedia('(prefers-reduced-motion:reduce)').matches
function size(){
  W=innerWidth;H=innerHeight;D=min(2,devicePixelRatio||1,2600/max(W,H))
  hand.width=Math.round(W*D);hand.height=Math.round(H*D)
  lens.resize(hand.width,hand.height)
  ctx.setTransform(D,0,0,D,0,0)
  if(mode==='divide')frameDrawing()
}
size();addEventListener('resize',size)
function show(which,text,extra=''){
  mode=which
  $('wave').hidden=which!=='idle'
  $('reset').hidden=['idle','draw'].includes(which)
  $('split').hidden=which!=='divide'
  $('photo').hidden=$('inspect').hidden=$('pause').hidden=!['swim','meet'].includes(which)
  $('again').hidden=$('save').hidden=which!=='meet'
  $('open').hidden=!['idle','meet'].includes(which)
  $('prompt').replaceChildren(text)
  if(extra){
    const small=document.createElement('small');small.textContent=extra;$('prompt').appendChild(small)
  }
  hand.setAttribute('aria-label',text+' '+extra)
  stage.dataset.mode=which
}
function pause(flag){
  paused=flag
  if(flag){pointer=null;holding=false}
  if(music)flag?music.ac.suspend():music.ac.resume()
  $('pause').title=flag?'Resume (Space)':'Pause (Space)'
  $('pause').setAttribute('aria-label',flag?'Resume':'Pause')
  $('pause').querySelector('path').setAttribute('d',flag?'M7 5l11 7-11 7z':'M8 5v14M16 5v14')
}
function reset(){
  const refocus=document.activeElement?.tagName==='BUTTON'
  inspect(false);music?.stop();pause(false);pair=null;holding=false;pointer=null;cut=.5;trace=[];drawing=[]
  $('plankton')?.remove()
  loading++;ending=null;blocks=[];moves=[];playback=null;blocked=0;contactTime=0
  $('notice').hidden=true
  if(refocus)hand.focus({preventScroll:true})
  show('idle','Draw one continuous line.')
}
const waveLine=()=>Array.from({length:121},(_,i)=>[i/60-1,.21*sin(tau*i/120-.42)])
function turn(x,y,a){return [x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)]}
function screen([x,y]){
  const [a,b]=turn(x-view[0],y-view[1],roll)
  return [W*.5+a*view[2],H*.465-b*view[2]]
}
function world([x,y]){
  const [a,b]=turn((x-W*.5)/view[2],(H*.465-y)/view[2],-roll)
  return [a+view[0],b+view[1]]
}
function gpu([x,y]){return [x*D,(H-y)*D]}
function frameDrawing(){
  roll=0
  let xs=drawing.map(p=>p[0]),ys=drawing.map(p=>p[1])
  view=[(min(...xs)+max(...xs))/2,(min(...ys)+max(...ys))/2,
    min(.72*W/max(.5,max(...xs)-min(...xs)),.47*H/max(.45,max(...ys)-min(...ys)),H*.72)]
}
function ink(points){
  startMusic()
  try{drawing=Record.checked(Record.round(Tide.normalized(points)))}
  catch{reset();notice('Try a longer stroke with fewer turns.');return}
  music?.pluck(69)
  frameDrawing()
  show('divide','Where should it split?','Choose a point along the line.')
}
function release(replay=null,events=[]){
  blocks=[...events];blocked=0
  playback=replay;moves=[]
  startMusic();music?.stop();audioBase=null;current?.reset()
  pair=new Tide.Pair(drawing,cut)
  pair.phrase=Overtone.phrase(drawing,cut)
  $('plankton')?.remove()
  const density=smooth((min(hand.width,hand.height)-360)/170)
  pair.print=Portrait.expose(drawing,cut,mix(.027,.015,density))
  after.listen(ending)
  trace=[];contactTime=0;holding=false;pointer=null
  frameDrawing()
  pause(false)
  show('swim','Hold anywhere to lead the blue one.','Let go to hear them find each other.')
}
function tick(){
  if(paused)return
  t+=dt
  if(!pair)return
  if(pair.ticks%3===0&&!pair.contact){
    let p=pointer?world(pointer).map(x=>Math.round(clamp(x,-31,31)*1024)/1024):null
    if(p&&playback){playback=null;blocks=blocks.filter(n=>n<=pair.ticks)}
    pair.aim=playback?.[moves.length]||p
    moves.push(pair.aim)
  }
  const tick=pair.ticks
  const off=blocks.find(b=>tick>=b&&tick<b+360)
  blocked=off===undefined?0:360+off-tick
  pair.hearing=!blocked
  pair.tick()
  if(pair.print){
    const {done,value}=pair.print.next()
    if(done){
      pair.print=null
      value.id='plankton';value.setAttribute('aria-hidden','true')
      stage.insertBefore(value,hand)
    }
  }
  if(pair.phrase){
    const part=pair.phrase.next()
    if(part.done){
      pair.phrase=null;pair.ringing=part.value
      if(!ending&&!reduced)after.listen(pair.ringing)
    }
  }
  if(!reduced)after.tick(pair)
  if(pair.ticks%3===0)current?.step(pair)
  if(music){
    const now=music.ac.currentTime
    if(audioBase===null||Math.abs(audioBase+pair.time-now)>.095)audioBase=now+.035-pair.time
    music.play(pair,audioBase)
  }
  const [a,b]=pair.kids
  if(pair.ticks%4===0){
    trace.push([a.points()[0],b.points()[0]])
    if(trace.length>540)trace.shift()
  }
  if(pair.contact&&!contactTime){
    contactTime=pair.contact
    show('meet','Together in '+contactTime.toFixed(1)+' seconds.','A portrait keeps your line. The song remembers your journey.')
  }
  framePair(a,b)
}
function framePair(a,b){
  const x=(a.pos[0]+b.pos[0])/2,y=(a.pos[1]+b.pos[1])/2
  if(W<.9*H&&!reduced){
    const aim=Math.atan2(b.pos[1]-a.pos[1],b.pos[0]-a.pos[0])
    let d=Water.wrap((PI*.5-aim-roll)*2)*.5
    if(pair.distance<.98||contactTime)d=0
    roll+=clamp(d*dt*2.8,-dt*.95,dt*.95)
  }else roll*=1-dt*4
  // Fit the actual pose and a swept tail envelope in screen space.
  let l=Infinity,r=-Infinity,lo=Infinity,hi=-Infinity
  for(const k of pair.kids){
    const pts=k.points()
    for(let i=0;i<=24;i+=2){
      const [u,v]=turn(pts[i][0]-x,pts[i][1]-y,roll)
      const margin=k.size*(i===24?.335:i<4?.105:i<17?.218:.155)
      l=min(l,u-margin);r=max(r,u+margin);lo=min(lo,v-margin);hi=max(hi,v+margin)
    }
  }
  const [cx,cy]=turn((l+r)*.5,(lo+hi)*.5,-roll)
  const tx=x+cx*.88,ty=y+cy*.88
  const target=min(.899*W/(r-l),.644*H/(hi-lo),.615*H/max(a.size,b.size))
  const speed=dt*(view[2]>target?7.2:2.4)
  const [ox,oy]=turn(view[0]-x,view[1]-y,roll)
  const px=mix(ox,cx*.88,dt*5),py=mix(oy,cy*.88,dt*5)
  const safe=min(.49*W/max(px-l,r-px),.368*H/max(py-lo,hi-py))
  view=[mix(view[0],tx,dt*5),mix(view[1],ty,dt*5),min(safe,mix(view[2],target,speed))]
}
function line(points,base,stroke,alpha=1,glow=0){
  if(!points.length)return
  ctx.save()
  ctx.lineJoin='round';ctx.lineCap='round'
  ctx.strokeStyle=base;ctx.shadowColor=base;ctx.shadowBlur=glow;ctx.lineWidth=stroke
  ctx.globalAlpha=alpha;ctx.beginPath()
  for(const p of points)ctx.lineTo(...p)
  ctx.stroke();ctx.restore()
}
function ring([x,y],r,c,a=1,w=1){
  ctx.beginPath();ctx.arc(x,y,r,0,tau);ctx.lineWidth=w;ctx.globalAlpha=a;ctx.strokeStyle=c;ctx.stroke();ctx.globalAlpha=1
}
function hero(){
  const tm=reduced?0:t
  const phase=1.29+tm*.81
  const narrow=W/H<.82
  const len=narrow?min(.84*W,.49*H):min(.55*W,.82*H)
  const body=Water.anatomy([[0,0],[.5,.22],[1,0]])
  const w=new Water.Swimmer(body,[.12,.72,5.7,.14,0],(narrow?.88:.24)+.09*sin(tm*.55),phase)
  const points=w.points().map(([x,y])=>gpu([W*.565+len*x,H*.432-len*(y+.037*sin(tm*.58))]))
  lens.body(points,len*D,phase,.37,.07)
}
function paint(){
  ctx.clearRect(0,0,W,H)
  lens.begin(reduced&&!pair?1:t,pair?view.slice(0,2):[t*.078,0])
  if(mode==='idle')hero()
  if(mode==='draw')line(drawing,'#aff3ff',2,1,10)
  if(mode==='divide'){
    const path=drawing.map(screen),j=Math.round(150*cut)
    line(path.slice(0,j+1),'#8feaff',2.7,1,14)
    line(path.slice(j),'#ffae70',2.7,1,14)
    for(let k of [38,112])ring(path[k],3,'#fff',.7,1.5)
    ring(path[j],13,'white',.92,2);ring(path[j],4,'white',1,6)
    ring(path[j],20+4*sin(t*2),'white',.28)
  }
  if(pair){
    current?.draw(view,D,roll)
    const age=pair.time-contactTime
    for(const k of pair.kids){
      const points=k.points().map(screen)
      if(pair.grow<1)line(points,k.index?'#ffab68':'#9aeaff',2,1-pair.grow,9)
      if(pair.grow>.01)lens.body(points.map(gpu),k.size*view[2]*D,k.w.phase,k.w.body.hash/4294967296,k.index,pair.grow,contactTime?1.8*Math.exp(-age*1.5):0,k.w.body.traits)
    }
    if(!reduced){
      const tips=pair.kids.map(k=>screen(k.points()[0]))
      if(pair.seek&&!pointer&&(!contactTime||age<.45)){
        const close=(1-smooth((dist(...tips)/view[2]-.16)/.33))*(contactTime?1-smooth(age/.45):1)
        if(close>0){
          const g=ctx.createLinearGradient(...tips[0],...tips[1])
          g.addColorStop(0,'#90eaff');g.addColorStop(.5,'#fff');g.addColorStop(1,'#ffad73')
          line(tips,g,1.8,close)
          const m=tips[0].map((v,i)=>(v+tips[1][i])*.5)
          const glow=ctx.createRadialGradient(...m,0,...m,43)
          glow.addColorStop(0,'#fff');glow.addColorStop(.2,'#ffe7bd77');glow.addColorStop(1,'#fff0')
          ctx.save();ctx.globalAlpha=close;ctx.fillStyle=glow;ctx.fillRect(m[0]-43,m[1]-43,86,86);ctx.restore()
        }
      }
      if(contactTime)after.draw(age)
    }
    if(lab)Listener.panel(pair,ctx,screen,line,trace,blocked,roll)
    if(pointer)for(let i=0;i<3;i++)ring(pointer,8+((t*30+15*i)%45),'#b4f3ff',.8*(1-((t*30+15*i)%45)/45),1.5)
    if(contactTime&&age<2.5)for(let i=0;i<3;i++){
      let a=(age-.18*i)*.54
      if(a>0&&a<1)ring(screen(pair.meeting),H*(.01+smooth(a)*.5),'#ffedd9',.56*(1-a)**2,1.4)
    }
  }
  lens.end()
}
function setCut(pos){
  let best=Infinity
  for(let j=38;j<=112;j++){
    let d=dist(pos,screen(drawing[j]))
    if(d<best){best=d;cut=j/150}
  }
}
function input(p){
  if(mode==='draw'){
    if(!drawing.length||dist(p,drawing.at(-1))>=2)drawing.push(p)
  }else if(mode==='divide')setCut(p)
  else if(mode==='swim')pointer=p
}
hand.onpointerdown=e=>{
  if(!e.isPrimary||e.button!==0||paused)return
  if(mode==='idle'||mode==='meet'){reset();show('draw','')}
  startMusic();if(mode==='draw')music?.pluck(62)
  holding=true;hand.setPointerCapture(e.pointerId);input([e.clientX,e.clientY])
}
hand.onpointermove=e=>{
  if(!holding||!e.isPrimary)return
  const events=e.getCoalescedEvents?.()
  for(const p of events?.length?events:[e])input([p.clientX,p.clientY])
}
function up(e){
  if(!holding||!e.isPrimary)return
  if(mode==='draw')input([e.clientX,e.clientY])
  holding=false;pointer=null
  if(mode==='draw'){
    let sum=0
    for(let i=1;i<drawing.length;i++)sum+=dist(drawing[i-1],drawing[i])
    if(sum<38){reset();$('prompt').textContent='Keep drawing a little longer.'}
    else ink(drawing.map(([x,y])=>[x,-y]))
  }
}
hand.onpointerup=up
hand.onpointercancel=hand.onlostpointercapture=()=>{
  if(!holding)return
  pointer=null;holding=false
  if(mode==='draw')reset()
}
$('wave').onclick=()=>ink(waveLine())
$('split').onclick=()=>release();$('again').onclick=()=>release(moves,blocks)
let timeout
function notice(text){
  clearTimeout(timeout);$('notice').hidden=false;$('notice').textContent=text
  timeout=setTimeout(()=>$('notice').hidden=true,5100)
}
function download(file,title){
  const url=URL.createObjectURL(file)
  const a=document.createElement('a')
  a.href=url;a.download=title;a.click()
  setTimeout(()=>URL.revokeObjectURL(url),30000)
}
$('photo').onclick=async()=>{
  if(!pair)return
  const title='Kin-'+pair.time.toFixed(2)+'s.png'
  const button=$('photo')
  button.disabled=true
  try{
    const was=lab
    lab=false
    try{paint()}finally{lab=was}
    const image=await Portrait.save(drawing,cut,lens.canvas,hand)
    download(image,title)
    notice('Drop the portrait here to recover your line.')
  }catch(e){notice(e.message)}
  finally{button.disabled=false}
}
$('save').onclick=async()=>{
  const button=$('save')
  const title='Kin-'+contactTime.toFixed(2)+'s.wav'
  button.disabled=true;button.textContent='Scoring…'
  try{
    const data=await Record.compose({drawing,cut,moves,blocks},Math.max(12,Math.ceil(contactTime+6)))
    download(new Blob([data],{type:'audio/wav'}),title)
    notice('Drop the WAV here to bring them back, even after you close this window.')
  }catch(e){notice(e.message)}
  finally{button.textContent='Save their song';button.disabled=false}
}
let loading=0
async function openKin(file){
  if(!file)return
  const request=++loading
  try{
    startMusic()
    const header=new DataView(await file.slice(0,16).arrayBuffer())
    const kind=file.size<12?0:header.getUint32(0)
    const film=file.size>=12&&header.getUint32(4)===0x66747970
    if(film||kind===0x47494638||kind===0x89504e47||(kind>>>16)===0xffd8||(kind===0x52494646&&header.getUint32(8)===0x57454250)){
      if(file.size>(film?120e6:25e6))throw Error('That file is too large. Try a Kin portrait.')
      const photo=await (film?Portrait.film(file):Portrait.load(file))
      if(request!==loading)return
      reset();drawing=photo.drawing;cut=photo.cut
      frameDrawing();music?.pluck(69)
      show('divide','Your line, again.','Keep the split or choose a new point.')
      return
    }
    if(kind!==0x52494646)throw Error('Choose a Kin portrait, film or song.')
    if(file.size>19e6)throw Error('This file is too large for a Kin song.')
    const song=Record.recover(await file.arrayBuffer(),true)
    await Score.ready
    if(request!==loading)return
    ending=song.ending;drawing=song.drawing;cut=song.cut;release(song.moves,song.blocks)
    notice(song.repairs?'Recovered from sound · repaired '+song.repairs+' bit'+(song.repairs===1?'':'s'):'Recovered from sound')
  }catch(e){if(request===loading)notice(e.message)}
}
$('open').onclick=()=>$('file').click()
$('file').onchange=e=>{openKin(e.target.files[0]);e.target.value=''}
// Only an intentional paste can supply a file. No system clipboard access.
addEventListener('paste',e=>{
  const file=Array.from(e.clipboardData?.files||[]).find(f=>f.type.startsWith('image/'))
  if(file){e.preventDefault();openKin(file)}
})
window.ondragover=e=>e.preventDefault()
window.ondrop=e=>{e.preventDefault();openKin(e.dataTransfer.files[0])}
function inspect(on){
  lab=on;$('lab').hidden=!lab
  $('inspect').setAttribute('aria-expanded',String(lab))
  $('inspect').querySelector('span').textContent=lab?'Close':'Inside'
  stage.classList.toggle('listening',lab)
}
$('inspect').onclick=()=>inspect(!lab)
$('block').onclick=()=>{
  if(!pair)return
  if(pair.contact)release(moves,[243])
  else if(!blocked){blocks=blocks.filter(n=>n<pair.ticks);blocks.push(pair.ticks)}
  if(paused)pause(false)
}
$('pause').onclick=()=>pause(!paused);$('reset').onclick=reset
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():stage.requestFullscreen()
addEventListener('keydown',e=>{
  if(e.metaKey||e.ctrlKey||e.altKey)return
  if(e.repeat&&!e.key.startsWith('Arrow'))return
  if(e.key==='Enter'&&e.target.tagName!=='BUTTON'){
    if(mode==='idle')ink(waveLine())
    else if(mode==='divide')release()
    else if(mode==='meet')release(moves,blocks)
  }
  if(mode==='divide'&&['ArrowLeft','ArrowRight'].includes(e.key)){
    e.preventDefault()
    cut=clamp(Math.round(cut*150)+(e.key==='ArrowLeft'?-3:3),38,112)/150
  }
  if(e.code==='KeyR')reset()
  if(e.code==='KeyI'&&pair)inspect(!lab)
  if(e.code==='KeyP'&&pair&&!e.repeat)$('photo').click()
  if(e.code==='KeyM')$('sound').click()
  if(e.code==='KeyF')$('full').click()
  if(e.code==='Space'&&pair&&e.target.tagName!=='BUTTON'){e.preventDefault();pause(!paused)}
})
$('water').addEventListener('webglcontextlost',e=>{
  e.preventDefault();pause(true)
  $('alert').textContent='Graphics interrupted. Refresh to restart Kin.'
  $('alert').hidden=false
})
document.addEventListener('visibilitychange',()=>{
  if(document.hidden&&pair)pause(true)
  last=0
})
function step(now){
  acc+=min(.1,(now-(last||now))/1000);last=now
  while(acc>=dt){tick();acc-=dt}
  paint()
  requestAnimationFrame(step)
}
reset()
requestAnimationFrame(step)
