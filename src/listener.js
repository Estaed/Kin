// This view observes the same PCM, population and coordinates as the stage.
(function(root){
'use strict'
const pick=id=>document.getElementById(id)
const {min,max,cos,sin,PI}=Math
const colors=['#82e6ff','#ffa675']
let previous=0
function waveform(arr){
  const canvas=pick('scope'),c=canvas.getContext('2d'),w=canvas.width,h=canvas.height
  c.clearRect(0,0,w,h)
  for(let j=0;j<2;j++){
    c.strokeStyle=colors[j];c.globalAlpha=.9;c.lineWidth=2
    c.beginPath()
    for(let i=0;i<310;i++){
      let y=arr?arr[j][i]*60:0
      c.lineTo(i*w/310,h*.5+y)
    }
    c.stroke()
  }
}
function focus(ctx,k,line,screen,now,roll){
  const color=colors[k.index],points=k.points().map(screen)
  line(points,'#001523',3,.68)
  line(points,color,1.35,1)
  ctx.save();ctx.strokeStyle=color;ctx.fillStyle=color;ctx.lineWidth=1
  for(let i=1;i<24;i+=3){
    ctx.beginPath();ctx.arc(...points[i],2,0,2*PI);ctx.fill()
  }
  const [x,y]=screen(k.pos),fade=max(0,1-(now-k.heard)*1.65)
  if(fade>0&&k.voice){
    ctx.translate(x,y);ctx.rotate(-k.heading-roll)
    ctx.globalAlpha=.2+.76*fade
    ctx.beginPath();ctx.arc(0,0,43,-.31,.31)
    ctx.moveTo(42,0);ctx.lineTo(74,0);ctx.lineTo(68,-4);ctx.moveTo(74,0);ctx.lineTo(68,4)
    ctx.stroke()
  }
  ctx.restore()
}
function panel(pair,ctx,screen,line,trace,blocked,roll){
  const latest=pair.calls.at(-1)
  for(const k of pair.kids){
    line(trace.map(p=>screen(p[k.index])),colors[k.index],1,.5)
    focus(ctx,k,line,screen,pair.time,roll)
  }
  const b=pick('block')
  b.disabled=!!blocked
  b.textContent=blocked?'Hearing returns in '+(blocked/90).toFixed(1)+' s':pair.contact?'Block 4 s in replay':'Block hearing for 4 s'
  if(pair.ticks===previous)return
  previous=pair.ticks
  const trials=pair.kids.reduce((n,k)=>n+k.mind.trials,0)
  pick('trials').textContent=trials.toLocaleString('en-US')+' strokes'
  const stats=pair.kids.map(k=>k.mind.history)
  const start=stats.reduce((n,h)=>n+h[0].error,0)*90/PI
  const end=stats.reduce((n,h)=>n+h.at(-1).error,0)*90/PI
  pick('fit').textContent='Turn error '+start.toFixed(1)+'° → '+end.toFixed(1)+'°'
  pick('time').textContent=(pair.contact||pair.time).toFixed(2)+' s'
  pick('travel').textContent='Peak gap '+pair.farthest.toFixed(2)+' lengths'
  if(latest){
    pick('tone').textContent=latest.hearing?Math.round(latest.f)+' Hz':'No signal'
    pick('source').textContent=latest.source?'Amber calling':'Blue calling'
    waveform(latest.hearing?pair.sample:null)
  }
}
root.Listener={panel}
})(globalThis);
