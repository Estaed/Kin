"""Exercise transitions that a single uninterrupted walkthrough cannot reach."""
from camera import *
out=root/'qa'/sys.argv[1]
name=sys.argv[2]
errors=[]
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b,1220,740,'Kin.html')
    p.context.set_offline(True)
    p.set_default_timeout(4500)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.evaluate('window.requestAnimationFrame=()=>0')
    p.wait_for_timeout(100)
    p.keyboard.press('Enter');p.keyboard.press('Enter');p.keyboard.press('i')
    p.evaluate("()=>{for(let i=0;i<120;i++)tick();paint()}")
    p.locator('#block').click();p.evaluate('tick()')
    report={'blocked':p.evaluate('!pair.hearing')}
    p.keyboard.press('r')
    p.keyboard.press('Enter');p.keyboard.press('Enter')
    p.evaluate('()=>{for(let i=0;i<128;i++)tick();paint()}')
    report['keyboard']=p.evaluate("({mode,focus:document.activeElement.id})")
    if not p.evaluate('!!pair'):
        p.locator('#hand').focus()
        if p.evaluate('mode')=='idle':p.keyboard.press('Enter')
        p.keyboard.press('Enter')
    report['fresh']=p.evaluate('({hearing:pair.hearing,blocks})')
    p.mouse.move(110,170);p.mouse.down()
    p.evaluate('tick()')
    p.keyboard.press('Space')
    report['paused']=p.evaluate('({paused,holding,pointer})')
    p.mouse.up()
    p.keyboard.press('Space')
    p.keyboard.press('r')
    p.keyboard.press('Enter')
    for i in range(17):p.keyboard.press('ArrowRight')
    report['end']=p.evaluate('({cut,alias:cut!==Math.round(cut*150)/150})')
    p.keyboard.press('r')
    report['alias']=p.evaluate("""()=>{
       try{
         ink(Array.from({length:301},(_,i)=>[100+(i%2)*10,300]))
         return {accepted:mode==='divide',finite:drawing.flat().every(Number.isFinite)}
       }catch(e){return {error:e.message}}
    }""")
    p.keyboard.press('r')
    report['invalid']=p.evaluate("""()=>{
      try{
        Record.unpack(Record.pack({drawing:Array.from({length:151},()=>[0,0]),cut:.5,moves:[]}))
        return 'accepted flat'
      }catch(e){return e.message}
    }""")
    p.keyboard.press('Enter');p.keyboard.press('Enter')
    p.evaluate('()=>{for(let i=0;i<160;i++)tick();paint()}')
    p.mouse.move(122,133);p.mouse.down()
    p.evaluate('()=>{for(let i=0;i<120;i++)tick()}')
    p.mouse.up()
    p.evaluate('()=>{while(!pair.contact&&pair.ticks<3600)tick();paint()}')
    report['original']=p.evaluate('({ticks:pair.ticks,at:pair.contact,blocks,held:moves.filter(Boolean).length})')
    p.locator('#again').click()
    p.evaluate('()=>{while(!pair.contact&&pair.ticks<3600)tick();paint()}')
    report['replay']=p.evaluate('({ticks:pair.ticks,at:pair.contact,blocks,held:moves.filter(Boolean).length})')
    report.update(errors=errors,gl=p.evaluate('lens.gl.getError()'))
    b.close()
print(report)
(out/(name+'.json')).write_text(json.dumps(report,indent=1))
