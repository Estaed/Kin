from camera import *
import math
def stroke(p):
    x,y=p.viewport_size.values()
    p.mouse.move(.18*x,.4*y)
    p.mouse.down()
    for j in range(31):
        p.mouse.move((.18+.64*j/30)*x,(.43+.105*math.sin(j/4))*y)
    p.mouse.up()
def info(p):
    return p.evaluate('''()=>({mode,t,cut,gl:lens.gl.getError(),time:pair?.time,contact:pair?.contact,view,renderer:lens.gl.getParameter(lens.gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL)})''')
def film(p,out):
    p.evaluate('()=>{window.requestAnimationFrame=()=>0}')
    p.wait_for_timeout(100)
    def shot(name,sec=0):
        p.evaluate('s=>{if(s)for(let j=0;j<Math.round(90*s);j++)tick();paint()}',sec)
        p.screenshot(path=out/(name+'.png'))
        return info(p)
    trail=[shot('welcome')]
    stroke(p)
    trail.append(shot('divide'))
    p.locator('#split').click(timeout=3000)
    for j,s in enumerate([.76,1.6,1.6,2.3,1.43,1.07,1.35,3.62]):
        trail.append(shot('scene'+str(j),s))
    return trail
if __name__=='__main__':
    with sync_playwright() as pw:
        b=launch(pw)
        p=camera(b,1366,768)
        out=root/'qa'/sys.argv[1]
        trail=film(p,out)
        print(trail[0],trail[-1])
        (out/'walk.json').write_text(json.dumps(trail,indent=1))
        b.close()
