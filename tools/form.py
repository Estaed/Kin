from camera import *
out=root/'qa'/sys.argv[1]
with sync_playwright() as pw:
    b=launch(pw)
    p=camera(b,800,510)
    p.evaluate('window.requestAnimationFrame=()=>0')
    p.wait_for_timeout(80)
    report=[]
    for j in range(4):
        mark=p.evaluate("""j=>{
          let k=[0,.1,.35,.9][j]
          const shape=Water.anatomy(Array.from({length:25},(_,i)=>[i/24,k*Math.sin(i/3)]))
          const w=new Water.Swimmer(Water.anatomy([[0,0],[.5,.22],[1,0]]),[.12,.72,5.7,.14,0],.24,1.29)
          const points=w.points().map(([x,y])=>gpu([W*.575+480*x,H*.49-480*y]))
          lens.begin(0);lens.body(points,480,1.29,.37,.07,1,0,shape.traits);lens.end()
          return {traits:shape.traits,error:lens.gl.getError()}
        }""",j)
        report.append(mark)
        p.locator('#water').screenshot(path=out/('shape%d.png'%j))
    print(report)
    (out/'traits.json').write_text(json.dumps(report,indent=2))
    p.evaluate('()=>{ink(waveLine());release();while(!pair.contact&&pair.ticks<3000)tick();paint()}')
    p.screenshot(path=out/'encounter.png')
    b.close()
