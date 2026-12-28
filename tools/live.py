# What is available right now (minutes, not hours) over Saudi Arabia?
import requests, re, datetime as dt, json
now=dt.datetime.now(dt.timezone.utc); print('now',now)
W='https://view.eumetsat.int/geoserver/wms'
t=requests.get(W,params=dict(service='WMS',request='GetCapabilities',version='1.3.0'),timeout=120).text
for l in re.findall(r'<Name>([^<]+)</Name>',t):
    if re.search(r'h40|h60|h63|h90|rain|precip|_li_|lightning|:li|afa|cloud_type|dust|convection|crrph|rdt',l,re.I): 
        i=t.find(f'<Name>{l}</Name>'); s=t[i:i+6000]; e=s.find('</Layer>'); s=s[:e]
        d=re.findall(r'<Dimension name="time"[^>]*>([^<]*)',s); print(l,'|',re.findall(r'<Title>([^<]*)',s)[:1],'|',[x[:60]+' ... '+x[-60:] for x in d], re.findall(r'<Dimension name="time"([^>]*)',s))
for l in ('mtg_fd:h40b','msg_iodc:h63'):
    for tm in (None,'2026-12-01T09:00:00Z','2026-11-10T12:00:00Z'):
        p=dict(service='WMS',request='GetMap',version='1.1.1',layers=l,styles='',srs='EPSG:4326',bbox='34,15,57,33',width=920,height=720,format='image/png',transparent='true')
        if tm: p['time']=tm
        r=requests.get(W,params=p,timeout=120); print(l,tm,r.status_code,r.headers.get('content-type'),len(r.content),r.text[:200] if 'xml' in r.headers.get('content-type','') else '')
        open(f"/tmp/res/live_{l.replace(':','_')}_{(tm or 'now')[:10]}.png",'wb').write(r.content)
r=requests.get('https://api.rainviewer.com/public/weather-maps.json',timeout=60); print('rainviewer',r.status_code,r.text[:700])
try:
    j=r.json(); h=j['host']; p=j['radar']['past'][-1]
    print(dt.datetime.fromtimestamp(p['time'],dt.timezone.utc))
    for z,x,y in ((5,19,13),(5,20,13),(5,19,14),(5,20,14)):
        a=requests.get(f"{h}/v2/coverage/0/256/{z}/{x}/{y}/0/0_0.png",timeout=60); open(f'/tmp/res/cov_{x}_{y}.png','wb').write(a.content); print('cov',x,y,a.status_code,len(a.content))
except Exception as e: print(repr(e))
