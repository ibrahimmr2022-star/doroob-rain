# Ground truth: official station reports (SYNOP via ogimet) and airport reports (METAR via IEM)
import requests, time, os, sys, json
import pandas as pd
C='/tmp/cache/ground'; os.makedirs(C,exist_ok=True); os.makedirs('/tmp/res/ground',exist_ok=True)
months=[p for a,b in (('2024-11','2025-04'),('2025-11','2025-12'),('2026-10','2026-12')) for p in pd.period_range(a,b,freq='M')]
out=[]
for p in months:
    f=f'{C}/syn_{p}.txt'
    if not (os.path.exists(f) and str(p)!='2026-12'):
        for k in range(6):
            e=p.end_time.strftime('%Y%m%d')+'2359'
            t=requests.get('https://www.ogimet.com/cgi-bin/getsynop',params=dict(begin=p.start_time.strftime('%Y%m%d0000'),end=e,state='Saudi'),timeout=300).text
            if t.count('AAXX')>500: open(f,'w').write(t); break
            print('ogimet',p,k,repr(t[:120]),flush=True); time.sleep(45)
        time.sleep(22)
    if os.path.exists(f):
        L=[x for x in open(f).read().splitlines() if 'AAXX' in x]; print('syn',p,len(L),flush=True); out+=L
import gzip
gzip.open('/tmp/res/ground/synop.txt.gz','wt').write('\n'.join(out))
st=[]
for n in ('SA','KW','QA','BH','AE','OM'):
    try:
        for x in requests.get(f'https://mesonet.agron.iastate.edu/geojson/network/{n}__ASOS.geojson',timeout=60).json()['features']:
            st.append((x['id'],n,x['properties']['sname'],x['geometry']['coordinates'][1],x['geometry']['coordinates'][0]))
    except Exception as e: print(n,repr(e))
pd.DataFrame(st,columns='id,net,name,lat,lon'.split(',')).to_csv('/tmp/res/ground/metar_st.csv',index=False); print('metar stations',len(st))
rows=[]
for p in months:
    f=f'{C}/met_{p}.csv'
    if not (os.path.exists(f) and str(p)!='2026-12'):
        a=p.start_time; b=p.end_time+pd.Timedelta(days=1)
        q=[('station',s[0]) for s in st]+[('data','metar'),('year1',a.year),('month1',a.month),('day1',a.day),('year2',b.year),('month2',b.month),('day2',b.day),('tz','UTC'),('format','onlycomma'),('missing','M'),('report_type',3),('report_type',4)]
        for k in range(4):
            r=requests.get('https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py',params=q,timeout=600)
            if r.ok and r.text.count('\n')>1000: open(f,'w').write(r.text); break
            print('iem',p,r.status_code,r.text[:200],flush=True); time.sleep(20)
        time.sleep(3)
    if os.path.exists(f):
        d=pd.read_csv(f); print('met',p,len(d),d.station.nunique(),flush=True); rows.append(d)
d=pd.concat(rows); d.to_csv('/tmp/res/ground/metar.csv.gz',index=False)
h=pd.read_csv('https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv',dtype=str); h=h[h.USAF.str.startswith(('40','41'))]; h.to_csv('/tmp/res/ground/isd.csv',index=False); print('isd',len(h))
