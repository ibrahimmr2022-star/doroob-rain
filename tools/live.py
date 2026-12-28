import requests,re,subprocess,sys
B='https://www.yanbuweather.com/pages/RainRadar/'
for f in ('functions4.js?36','export_local.js?21'):
    t=requests.get(B+f,timeout=60,headers={'User-Agent':'Mozilla/5.0','Referer':B}).text; print(f,len(t))
    print('hosts',sorted(set(re.findall(r'https?://[\w.\-/]+',t)))[:40])
subprocess.run([sys.executable,'-m','pip','install','-q','playwright']); subprocess.run(['playwright','install','--with-deps','chromium'],stdout=subprocess.DEVNULL)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']); g=b.new_page(viewport=dict(width=900,height=1100)); H=set()
    g.on('response',lambda r:H.add(r.url.split('?')[0].rsplit('/',1)[0][:110])); g.goto(B,timeout=60000); g.wait_for_timeout(20000); g.screenshot(path='/tmp/res/yanbu.png'); b.close()
print('\n'.join(sorted(H))[:3000])
