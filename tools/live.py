import requests,io,re
from PIL import Image
W='https://view.eumetsat.int/geoserver/wms'
r=requests.get(W,params=dict(service='WMS',request='GetLegendGraphic',version='1.0.0',format='image/png',layer='msg_iodc:h63'),timeout=60); print(r.status_code,r.headers.get('content-type'),len(r.content)); open('/tmp/res/h63_legend.png','wb').write(r.content)
r=requests.get(W,params=dict(service='WMS',request='GetLegendGraphic',version='1.0.0',format='application/json',layer='msg_iodc:h63'),timeout=60); print(r.status_code,r.text[:3000])
r=requests.get(W,params=dict(service='WMS',request='GetMap',version='1.1.1',layers='msg_iodc:h63',styles='',srs='EPSG:3857',bbox='3784877,1689200,6679170,3895303',width=1184,height=902,format='image/png',transparent='true',time='2026-12-01T09:00:00Z'),timeout=60); print(r.status_code,len(r.content)); open('/tmp/res/h63.png','wb').write(r.content)
for u in ('https://www.rainviewer.com/files/rainviewer_api_colors_table.csv','https://www.rainviewer.com/api/color-schemes.html'):
    q=requests.get(u,timeout=60); print(u,q.status_code,len(q.text)); print(q.text[:1500] if 'csv' in u else re.findall(r'href="([^"]+csv[^"]*)"',q.text))
    if 'csv' in u and q.ok: open('/tmp/res/rv.csv','w').write(q.text)
j=requests.get('https://api.rainviewer.com/public/weather-maps.json',timeout=60).json(); p=j['radar']['past'][-1]
for z,x,y in ((5,19,13),(5,20,12),(5,20,13)):
  for o in ('512','256'):
    q=requests.get(f"{j['host']}{p['path']}/{o}/{z}/{x}/{y}/2/0_0.png",timeout=60); print(o,x,y,q.status_code,len(q.content)); open(f'/tmp/res/rv_{o}_{x}_{y}.png','wb').write(q.content)
    q=requests.get(f"{j['host']}/v2/coverage/0/{o}/{z}/{x}/{y}/0/0_0.png",timeout=60); print('cov',q.status_code,len(q.content),Image.open(io.BytesIO(q.content)).size if q.ok else '')
import json
b='https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com/'
for d,h in (('20261228','00z'),('20261228','06z'),('20261227','12z'),('20261227','18z')):
    q=requests.get(f'{b}?list-type=2&prefix={d}/{h}/ifs/0p25/&delimiter=/',timeout=60).text; print(d,h,re.findall(r'<Prefix>([^<]+)',q)[:6])
q=requests.get(b+'20261228/00z/ifs/0p25/oper/20261228000000-24h-oper-fc.index',timeout=60); print(q.status_code,[x for x in q.text.splitlines() if '"tp"' in x][:2])
q=requests.get('https://data.ecmwf.int/forecasts/20261228/00z/ifs/0p25/oper/20261228000000-24h-oper-fc.index',timeout=60); print(q.status_code,[x for x in q.text.splitlines() if '"tp"' in x][:2])
