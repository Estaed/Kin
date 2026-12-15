"""Offline Markdown surrogate. Inspect both picture branches without sending anything to a converter."""
from pathlib import Path
import json,re,urllib.parse
from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parent
tmp=root/'.tmp';tmp.mkdir(exist_ok=True)
doc=MarkdownIt('commonmark',{'html':True}).enable('table').render((root/'README.md').read_text('utf8'))
style="""*{box-sizing:border-box}body{color:#1f2328;background:#fff;font:16px/1.5 'Segoe UI',sans-serif;margin:0}main{padding:32px;max-width:944px;margin:auto}img{max-width:100%}h1,h2{line-height:1.25;border-bottom:1px solid #8885;padding-bottom:.3em}a{color:#0969da;text-decoration:none}summary{cursor:pointer}code,pre{font:14px/1.45 Consolas,monospace;padding:3px;background:#8882;border-radius:4px}pre{padding:16px;overflow:auto}pre code{background:none}td,th{padding:6px;border:1px solid #9997}table{border-collapse:collapse}details{margin:15px 0}@media(prefers-color-scheme:dark){body{background:#0d1117;color:#e6edf3}a{color:#4493f8}}@media(max-width:600px){main{padding:16px}}"""
file=tmp/'guide.html'
file.write_text('<!doctype html><meta charset="utf-8"><base href="../"><style>'+style+'</style><main>'+doc+'</main>',encoding='utf8')
report={}
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chromium',args=['--disable-gpu'])
    for theme,width in [('dark',1080),('light',1080),('dark',392)]:
        p=b.new_page(viewport={'width':width,'height':750},color_scheme=theme)
        p.context.set_offline(True)
        p.goto(file.as_uri())
        p.evaluate('Promise.all(Array.from(document.images,im=>im.decode()))')
        name=theme+str(width)
        p.screenshot(path=out/(name+'.png'),full_page=True)
        metrics=p.evaluate("""()=>{
          const dims=()=>({w:document.body.scrollWidth,h:document.body.scrollHeight})
          const closed=dims()
          for(let t of document.querySelectorAll('details'))t.open=true
          return {closed,opened:dims(),media:[...document.images].map(i=>i.currentSrc.split('/').pop())}
        }""")
        report[name]=metrics
        assert metrics['closed']['w']==metrics['opened']['w']==width and metrics['media'][1]=='call-'+theme+'.png'
        p.close()
    b.close()
broken=[];count=0
for rel in ['README.md','CAPABILITIES.md','AUDIT.md','IDEAS.md','QUALITY.md','docs/blueprint.md','qa/r39/independent/report.md','qa/r37/watch.md']:
    path=root/rel
    for target in re.findall(r'\]\(([^)]*)\)',path.read_text('utf8')):
        if target.startswith('http'):continue
        count+=1
        if not (path.parent/urllib.parse.unquote(target)).exists():broken.append([rel,target])
report['local_links']=count;report['missing']=broken
(out/'layout.json').write_text(json.dumps(report,indent=1))
print(report)
assert not broken
