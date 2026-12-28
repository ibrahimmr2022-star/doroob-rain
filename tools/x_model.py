from common import *
import requests, time
rows=[]
def q(url,model,a,b,extra=''):
    for k in range(5):
        r=requests.get(url,params=dict(latitude=','.join(map(str,ST.lat)),longitude=','.join(map(str,ST.lon)),start_date=a,end_date=b,hourly='precipitation'+extra,timezone='UTC',models=model),timeout=180)
        if r.ok: return r.json()
        print(model,a,r.status_code,r.text[:200],flush=True); time.sleep(65)
for a,b in (('2024-10-25','2025-01-31'),('2025-02-01','2025-04-30'),('2025-10-25','2025-12-31'),('2026-10-15','2026-12-27')):
    for u,m,x in (('https://historical-forecast-api.open-meteo.com/v1/forecast','ecmwf_ifs025',''),('https://historical-forecast-api.open-meteo.com/v1/forecast','icon_global',''),('https://historical-forecast-api.open-meteo.com/v1/forecast','gfs_global',''),('https://archive-api.open-meteo.com/v1/archive','ecmwf_ifs',''),('https://archive-api.open-meteo.com/v1/archive','era5','')):
        j=q(u,m,a,b,x)
        if not j: continue
        for s,e in zip(ST.id,j):
            d=pd.DataFrame({'t':pd.to_datetime(e['hourly']['time']),'v':e['hourly']['precipitation']}); d['id']=s; d['m']=m+('_a' if 'archive' in u else ''); rows.append(d)
        print(a,m,sum(d.v.notna().sum() for d in rows[-len(ST):]),flush=True); time.sleep(20)
D=pd.concat(rows); D['day']=D.t.dt.normalize(); D=D.groupby(['m','id','day']).v.agg(['sum','count']).reset_index(); D.to_csv(OUT+'model.csv.gz',index=False); print(len(D))
