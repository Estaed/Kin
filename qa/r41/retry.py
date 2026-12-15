"""Continue the same AVD session after an unacknowledged first pause tap.
Run under the same environment as tools/android.py, with r41 as argv[1].
"""
import sys, json, time
from pathlib import Path
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parents[1]/'tools'))
from android import device, metrics
assert device('emu','avd','name').splitlines()[0]=='Kin_Lab'
assert 'local.kin.surface' in next(s for s in device('shell','dumpsys','window').splitlines() if 'mCurrentFocus' in s)
result=dict(firstPauseAcknowledged=False,retryViaAdb=[744,158],observations=[])
def log(step,r):
    result['observations'].append(dict(step=step,**r))
    (out/'retry.json').write_text(json.dumps(result,indent=1))
    print(step,r.get('tick'),r.get('paused'),r.get('err'),flush=True)
def wait(step,ok,limit=25):
    start=time.monotonic()
    while True:
        r=metrics()
        if ok(r) or time.monotonic()-start>limit:
            log(step,r)
            assert ok(r) and r['err']==0
            return r
        time.sleep(.32)
def tap(r,button):
    pos=[round(r[k]+v*r['scale']) for k,v in zip(('left','top'),r['boxes'][button])]
    result[button+'ViaAdb']=pos
    device('shell','input','tap',*pos)
r=metrics()
log('pause acknowledged',r)
assert r['paused'] and r['mode']=='meet'
(out/'paused.png').write_bytes(device('exec-out','screencap','-p',raw=True))
a=time.perf_counter()
time.sleep(1.1)
same=metrics()
result['waitSeconds']=time.perf_counter()-a
result['pausedClock']=r['tick']==same['tick']
log('still paused',same)
assert result['pausedClock'] and same['paused']
tap(same,'pause')
live=wait('resumed',lambda x:not x['paused'] and x.get('tick',0)>=r['tick']+10)
tap(live,'reset')
end=wait('restart',lambda x:x['mode']=='idle')
assert all(x['err']==0 for x in result['observations'])
