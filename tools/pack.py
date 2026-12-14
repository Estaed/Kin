"""Build a deterministic, dependency-free edition with the font licenses intact."""
from pathlib import Path
import re,base64,hashlib,sys
root=Path(__file__).resolve().parents[1]
def pack():
    page=(root/'index.html').read_text(encoding='utf8')
    def style(match):
        src=root/match[1]
        def url(m):
            if not m[1]:return m[0]
            if m[1].endswith('ortu.png'):return 'none'
            data=(src.parent/m[1]).read_bytes()
            return 'url(data:font/woff2;base64,'+base64.b64encode(data).decode()+')'
        return '<style>\n'+re.sub(r'url\(([^()]*)\)',url,src.read_text(encoding='utf8'))+'</style>'
    def inline(match):
        return '<script>\n'+(root/match[1]).read_text(encoding='utf8')+'</script>\n'
    page=re.sub(r'<link rel="stylesheet" href="([^"]+)">',style,page)
    page=re.sub(r'<script src="([^"]+)"></script>',inline,page)
    licenses='\n'.join(f.read_text(encoding='utf8') for f in sorted((root/'assets').glob('OFL*.txt')))
    return page.replace('</head>','<!--\n'+licenses+'\n-->\n</head>').encode('utf8')
if __name__=='__main__':
    payload=pack()
    path=root/'Kin.html'
    if '--check' in sys.argv:
        if path.read_bytes()!=payload:raise SystemExit('Stale release')
    else:path.write_bytes(payload)
    print(len(payload),hashlib.sha256(payload).hexdigest())
