"""Local production gate, run from the root. Independent acceptance is a separate job."""
from pathlib import Path
import subprocess,sys,json,hashlib
from camera import camera,launch,sync_playwright,root
from pack import pack
from walk import stroke
def must(check,message):
    if not check:raise SystemExit(message)
def main():
    report={}
    html=(root/'Kin.html').read_bytes()
    must(pack()==html,'Regenerate Kin.html from the current source')
    report['file']=hashlib.sha256(html).hexdigest()
    def run(script,*args):
        return json.loads(subprocess.check_output(['node','tools/'+script,*args],cwd=root))
    motion=run('measure.cjs')
    report['motion']=motion
    must(motion['idle']['max']==0 and max(motion[k]['max'] for k in ['length','iso','back'])<1e-9,'Motion invariants failed')
    ears=run('hear.cjs')
    report['hearing']={k:v['deg'].get('avg') for k,v in ears.items()}
    must(ears['silent']['missing']==640 and ears['tank']['deg']['avg']<4 and ears['reversed']['deg']['avg']>170,'Channels failed')
    good=run('pursuit.cjs','10')
    must(good['reunited']==good['n']==12,'Did not reach contact')
    report['contacts']=good['reunited']
    for disabled in ['off','deaf']:
        bad=run('pursuit.cjs','2',disabled)
        must(bad['reunited']==0 and bad['n']==4,'Negative control met')
        report[disabled]=bad['reunited']
    errors=[];requests=[]
    with sync_playwright() as pw:
        b=launch(pw)
        page=b.new_page(viewport={'width':1280,'height':800})
        page.set_default_timeout(6500)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:requests.append(r.url.split(':')[0]) if r.url.startswith(('http:','https:')) else None)
        page.context.set_offline(True)
        page.goto((root/'Kin.html').as_uri())
        page.wait_for_function("document.body.dataset.mode==='idle'||document.querySelector('main').dataset.mode==='idle'")
        page.keyboard.press('Tab')
        report['focus']=page.evaluate("getComputedStyle(document.activeElement).outlineStyle")
        must(report['focus']!='none','No keyboard focus')
        page.keyboard.press('Enter')
        page.keyboard.press('ArrowRight')
        page.keyboard.press('Enter')
        page.wait_for_function("pair&&pair.ticks>20")
        page.keyboard.press('Space')
        a=page.evaluate('pair.ticks')
        page.wait_for_timeout(150)
        must(page.evaluate('paused&&pair.ticks')==a,'Space did not pause')
        page.keyboard.press('Space')
        page.keyboard.press('i')
        page.locator('#block').click()
        page.wait_for_function('blocked>0')
        report['blocked']=page.evaluate('!pair.hearing')
        must(report['blocked'],'Block did not take effect')
        page.keyboard.press('r')
        page.mouse.click(100,200)
        must(page.evaluate('mode')=='idle','Tap gave a degenerate body')
        stroke(page)
        page.locator('#split').click()
        page.wait_for_function("pair&&pair.ticks>17")
        page.evaluate('window.requestAnimationFrame=()=>0')
        page.wait_for_timeout(75)
        first=page.evaluate("""()=>{
          while(!pair.contact&&pair.ticks<2800)tick()
          paint()
          return {time:pair.contact,coords:pair.meeting,hashes:pair.kids.map(k=>k.w.body.hash),
            trials:pair.kids.map(k=>k.mind.trials),graphics:lens.gl.getError(),rate:music.ac.sampleRate}
        }""")
        must(first['time']>0 and first['graphics']==0 and first['trials']==[1089,1089],'Missing simulation')
        report['interactive']=first
        with page.expect_download() as d:page.locator('#save').click()
        file=d.value.path()
        must(file.stat().st_size>1000000,'Empty download')
        second=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
        second.on('pageerror',lambda e:errors.append(str(e)))
        second.context.set_offline(True)
        second.goto((root/'Kin.html').as_uri())
        second.evaluate('window.requestAnimationFrame=()=>0')
        second.wait_for_timeout(75)
        second.locator('#file').set_input_files(file)
        second.wait_for_function("mode==='swim'",polling=30,timeout=5000)
        restored=second.evaluate("""()=>{
          while(!pair.contact&&pair.ticks<2800)tick()
          paint()
          return {time:pair.contact,coords:pair.meeting}
        }""")
        report['restored']=restored
        must(restored['time']==first['time'] and restored['coords']==first['coords'],'Actual WAV did not restore')
        b.close()
    report.update(errors=errors,network=requests)
    must(not errors and not requests,str(report))
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
