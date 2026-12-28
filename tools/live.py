import requests
j=requests.get('https://api.rainviewer.com/public/weather-maps.json',timeout=60).json(); h=j['host']; p=j['radar']['past']; print(len(p),p[0]['time'],p[-1]['time'])
for u in ('https://www.rainviewer.com/radars/saudi-arabia.html','https://www.rainviewer.com/api.html','https://user.eumetsat.int/resources/user-guides/eumet-view-user-guide'):
    r=requests.get(u,timeout=60,headers={'User-Agent':'Mozilla/5.0'}); print(u,r.status_code,len(r.text)); 
import re
t=requests.get('https://data.rainviewer.com/images/',timeout=60); print(t.status_code,len(t.text)); print(sorted(set(re.findall(r'\bSA[A-Z]{3}\b',t.text)))[:40])
for s in ('SAQAS','SAHAI','SARIY','SADAW'):
    r=requests.get(f'https://data.rainviewer.com/images/{s}/0_products.json',timeout=60); print(s,r.status_code,r.text[:300])
