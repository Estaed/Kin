from pathlib import Path
import sys,json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
def camera(browser,x=1440,y=900,source='index.html',mobile=False):
    page=browser.new_page(viewport={'width':x,'height':y},has_touch=mobile,is_mobile=mobile)
    page.on('pageerror',lambda e:print('ERROR',e))
    page.on('console',lambda m:print(m.type,m.text[:500]) if m.type in ('error','warning') else None)
    page.goto((root/source).as_uri())
    page.evaluate('document.fonts.ready')
    return page
def launch(pw):
    return pw.chromium.launch(channel='chromium',args=['--use-angle=d3d11','--force_high_performance_gpu','--autoplay-policy=no-user-gesture-required'])
if __name__=='__main__':
    with sync_playwright() as pw:
        b=launch(pw)
        p=camera(b,1248,760,'tools/study.html')
        for i,args in enumerate([(1.4,0,.615),(3.6,1,.54)]):
            print(p.evaluate('a=>study(...a)',args))
            p.screenshot(path='qa/r7/take%d.png'%i)
        b.close()
