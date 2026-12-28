import requests,os,datetime as dt,concurrent.futures as cf
O='/tmp/res/live/'; os.makedirs(O,exist_ok=True)
t=requests.get('https://api.rainviewer.com/public/weather-maps.json',timeout=60).text; open(O+'r.json','w').write(t)
import json; j=json.loads(t); jobs=[]
for f in j['radar']['past'][::-2]:
    for x in (19,20,21):
        for y in (13,14): jobs.append((f"{j['host']}{f['path']}/512/5/{x}/{y}/2/0_0.png",f"r_{f['time']}_{x}_{y}.png"))
for x in (19,20,21):
    for y in (13,14): jobs.append((f"{j['host']}/v2/coverage/0/512/5/{x}/{y}/0/0_0.png",f'c_{x}_{y}.png'))
import math
R=6378137; mx=lambda l:math.radians(l)*R; my=lambda a:math.asinh(math.tan(math.radians(a)))*R
now=dt.datetime.now(dt.timezone.utc); now=now.replace(minute=now.minute//15*15,second=0,microsecond=0)
for k in range(2,13):
    q=now-dt.timedelta(minutes=15*k); jobs.append((f"https://view.eumetsat.int/geoserver/wms?service=WMS&request=GetMap&version=1.1.1&layers=msg_iodc:h63&styles=&srs=EPSG:3857&bbox={mx(34):.0f},{my(14.5):.0f},{mx(60.5):.0f},{my(33.5):.0f}&width=603&height=463&format=image/png&transparent=true&time={q:%Y-%m-%dT%H:%M:00Z}",f's_{q:%Y%m%dT%H%M}.png'))
def g(a):
    r=requests.get(a[0],timeout=90); open(O+a[1],'wb').write(r.content); return a[1],r.status_code,len(r.content)
with cf.ThreadPoolExecutor(6) as e: print(*e.map(g,jobs),sep='\n')
