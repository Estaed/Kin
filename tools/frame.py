from camera import *
out=root/'qa'/sys.argv[1]
with sync_playwright() as pw:
    b=launch(pw)
    data={}
    for width,height,label in [(1320,790,'wide'),(390,844,'phone'),(844,390,'landscape'),(768,1024,'tablet')]:
        p=camera(b,width,height,mobile=width<=844)
        p.evaluate('window.requestAnimationFrame=()=>0')
        p.wait_for_timeout(70)
        if label=='phone':p.screenshot(path=out/(label+'-idle.png'))
        p.evaluate('()=>{ink(waveLine());release();inspect(true);for(let i=0;i<300;i++)tick();paint()}')
        p.screenshot(path=out/(label+'.png'))
        data[label]=p.evaluate("""()=>{
          current.step=()=>{};music=null
          let bottom=document.querySelector('#lab').getBoundingClientRect().top,top=document.querySelector('nav').getBoundingClientRect().bottom
          let inverse=0,edges=[1,1,1,1],under=0,over=0
          for(const c of [.25,.34,.5,.7,.75]){
            drawing=Record.round(Tide.normalized(c===.5?waveLine():waveLine().map(([x,y])=>[y*3,x])))
            pair=new Tide.Pair(drawing,c);frameDrawing()
            for(let n=0;n<1480;n++){
              pair.tick()
              framePair(...pair.kids)
              if(n<60)continue
              for(const k of pair.kids)for(const pos of k.points()){
                const [x,y]=screen(pos)
                inverse=Math.max(inverse,dist(pos,world([x,y])))
                const bounds=[x/W,1-x/W,y/H,1-y/H]
                edges=edges.map((z,i)=>Math.min(z,bounds[i]))
                if(y>bottom)under++
                if(y<top)over++
              }
            }
          }
          return {edges,inverse,under,over}
        }""")
        print(label,data[label])
        p.close()
    b.close()
    (out/'camera.json').write_text(json.dumps(data,indent=1))
