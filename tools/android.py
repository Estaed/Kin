"""Build a disposable, network-free WebView harness, aimed only at the labelled test AVD."""
from pathlib import Path
import sys,os,subprocess,zipfile,json,shutil,time,hashlib
root=Path(__file__).resolve().parents[1]
out=root/'qa'/sys.argv[1]
tmp=root/'.tmp/droid'
sdk=Path(os.environ['ANDROID_HOME'])
J=Path(os.environ['JAVA_HOME'])/'bin'
build=sdk/'build-tools/36.0.0'
platform=sdk/'platforms/android-36/android.jar'
pkg='local.kin.surface'
adb=sdk/'platform-tools/adb.exe'
target='emulator-5602'
def run(*args):
    return subprocess.run([str(x) for x in args],cwd=tmp,check=True,capture_output=False)
def device(*args,raw=False):
    data=subprocess.check_output([str(adb),'-s',target,*map(str,args)],timeout=20)
    return data if raw else data.decode('utf8',errors='replace').strip()
manifest="""<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="local.kin.surface">
 <uses-sdk android:minSdkVersion="29" android:targetSdkVersion="34"/>
 <application android:theme="@android:style/Theme.Material.NoActionBar" android:hardwareAccelerated="true" android:allowBackup="false">
  <activity android:name=".Probe" android:exported="true" android:configChanges="orientation|screenSize|screenLayout|keyboardHidden"/>
 </application>
</manifest>"""
probe=r"""package local.kin.surface;
import android.app.Activity;
import android.os.Bundle;
import android.webkit.*;
import android.util.Log;
public class Probe extends Activity {
  WebView view;
  @Override public void onCreate(Bundle state){
    super.onCreate(state);
    view=new WebView(this);
    setContentView(view);
    view.getSettings().setJavaScriptEnabled(true);
    view.getSettings().setAllowFileAccess(false);
    view.getSettings().setAllowContentAccess(false);
    view.setWebChromeClient(new WebChromeClient(){
      public boolean onConsoleMessage(ConsoleMessage m){
        if(m.messageLevel()==ConsoleMessage.MessageLevel.ERROR)Log.i("KinError",m.message());
        return true;
      }
    });
    view.setWebViewClient(new WebViewClient(){
      public void onPageFinished(WebView v,String url){view.postDelayed(Probe.this::read,500);}
    });
    view.loadUrl("file:///android_asset/Kin.html");
  }
  void read(){
    int[] pt=new int[2];view.getLocationOnScreen(pt);
    String js="(()=>{try{const canvas=document.getElementById('water'),gl=canvas.getContext('webgl2');"+
      "if(!gl)return {error:'no WebGL2'};const ext=gl.getExtension('WEBGL_debug_renderer_info');"+
      "const boxes={};for(const e of document.querySelectorAll('button:not([hidden])')){const r=e.getBoundingClientRect();"+
      "if(r.width)boxes[e.id]=[r.x+r.width*.5,r.y+r.height*.5]}"+
      "return {mode,renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'masked',hdr:lens.hdr,w:innerWidth,h:innerHeight,"+
      "scale:devicePixelRatio,contact:pair?.contact,tick:pair?.ticks,steps:current?.steps,hearing:pair?.hearing,lab,paused,err:gl.getError(),boxes}"+
      "}catch(e){return {error:e.message}}})()";
    view.evaluateJavascript(js,value->{
      Log.i("KinProbe",pt[0]+" "+pt[1]+" "+value);
      view.postDelayed(this::read,320);
    });
  }
}"""
def compile():
    tmp.mkdir(parents=True,exist_ok=True)
    (tmp/'AndroidManifest.xml').write_text(manifest)
    (tmp/'Probe.java').write_text(probe)
    for path in ['assets','dex','classes']:(tmp/path).mkdir(exist_ok=True)
    shutil.copyfile(root/'Kin.html',tmp/'assets/Kin.html')
    run(build/'aapt2.exe','link','-I',platform,'--manifest','AndroidManifest.xml','-A','assets','-o','test.apk')
    run(J/'javac.exe','-d','classes','-source','8','-target','8','-classpath',platform,'Probe.java')
    run(J/'java.exe','-cp',build/'lib/d8.jar','com.android.tools.r8.D8','--min-api','29','--lib',platform,'--output','dex',*list((tmp/'classes').rglob('*.class')))
    with zipfile.ZipFile(tmp/'test.apk','a') as archive:
        archive.write(tmp/'dex/classes.dex','classes.dex')
        assert archive.read('assets/Kin.html')==(root/'Kin.html').read_bytes()
    run(build/'zipalign.exe','-f','4','test.apk','aligned.apk')
    keys=tmp/'local.p12'
    if not keys.exists():
        run(J/'keytool.exe','-genkeypair','-keystore',keys,'-keyalg','RSA','-keysize','2048','-alias','test','-storepass','emulator','-dname','CN=Temporary','-validity','7')
    run(J/'java.exe','-jar',build/'lib/apksigner.jar','sign','--ks',keys,'--ks-pass','pass:emulator','--out','probe.apk','aligned.apk')
def install():
    assert device('emu','avd','name').splitlines()[0]=='Kin_Lab'
    print(device('install','-t','-r',tmp/'probe.apk'))
    print(device('shell','am','start','-W','-n',pkg+'/.Probe'))
def metrics():
    lines=device('logcat','-d','-v','raw','-s','KinProbe:I','KinError:I').splitlines()
    for line in reversed(lines):
        if line.count(' ')>=2 and line.split(' ')[0].isnumeric():
            x,y,text=line.split(' ',2)
            record=json.loads(text)
            record.update(left=int(x),top=int(y))
            return record
    raise RuntimeError(lines[-2:])
def walk():
    assert device('emu','avd','name').splitlines()[0]=='Kin_Lab'
    status=dict(release=hashlib.sha256((root/'Kin.html').read_bytes()).hexdigest(),
                system=device('shell','getprop','ro.build.version.release'),
                surface=device('shell','wm','size'),
                engine=[s.strip() for s in device('shell','dumpsys','webviewupdate').splitlines() if 'Current WebView package' in s],
                airplaneMode=device('shell','cmd','connectivity','airplane-mode'))
    observations=[]
    status['observations']=observations
    def emit():
        (out/'android.json').write_text(json.dumps(status,indent=1))
    def wait(name,test,limit=25):
        start=time.perf_counter()
        while True:
            record=metrics()
            if test(record) or record.get('error') or time.perf_counter()-start>limit:break
            time.sleep(.22)
        record['step']=name;observations.append(record);emit()
        print(name,record.get('mode'),record.get('tick'),record.get('error'),flush=True)
        if not test(record):raise RuntimeError(record)
        return record
    def shot(name):
        (out/(name+'.png')).write_bytes(device('exec-out','screencap','-p',raw=True))
    def point(m,pos):
        return [round(m[k]+c*m['scale']) for k,c in zip(('left','top'),pos)]
    def tap(m,id):device('shell','input','tap',*point(m,m['boxes'][id]))
    idle=wait('launch',lambda r:r.get('mode')=='idle')
    shot('intro')
    a=idle['w'];b=idle['h']
    device('shell','input','swipe',*point(idle,[a*.18,b*.32]),*point(idle,[a*.82,b*.57]),580)
    split=wait('touch',lambda r:r.get('mode')=='divide')
    shot('divide')
    tap(split,'split')
    swim=wait('release',lambda r:r.get('mode')=='swim' and r['tick']>45)
    tap(swim,'inspect')
    inside=wait('instrument',lambda r:r['lab'])
    tap(inside,'block')
    block=wait('block',lambda r:r.get('hearing')==False)
    shot('ears')
    tap(block,'inspect')
    wait('listen',lambda r:r.get('hearing')==True and not r['lab'],50)
    home=wait('return',lambda r:r.get('mode')=='meet',125)
    shot('home')
    tap(home,'pause')
    paused=wait('pause',lambda r:r['paused'])
    time.sleep(.7)
    same=metrics()['tick']==paused['tick']
    status['pausedClock']=same;emit()
    tap(paused,'reset')
    wait('restart',lambda r:r.get('mode')=='idle')
if __name__=='__main__':
    if 'build' in sys.argv:compile()
    if 'install' in sys.argv:install()
    if 'walk' in sys.argv:walk()
