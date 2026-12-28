from common import *
import requests, gzip, time
from concurrent.futures import ThreadPoolExecutor
t0=time.time()
def f(d):
    for k in range(4):
        try:
            r=requests.get(f'https://persiann.eng.uci.edu/CHRSdata/PDIRNow/PDIRNowdaily/pdirnow1d{d:%y%m%d}.bin.gz',timeout=120)
            if r.status_code==404: print(d,404,flush=True); return None
            a=np.frombuffer(gzip.decompress(r.content),'<f4').reshape(3000,9000); o=np.full((len(ST),7,7),np.nan,'f4')
            for s,p in enumerate(ST.itertuples()):
                y=int((60-p.lat)/.04); x=int(p.lon/.04); o[s]=a[y-3:y+4,x-3:x+4]
            o[o<0]=np.nan; return o
        except Exception as e: err=e; time.sleep(3)
    print(d,repr(err)[:150],flush=True)
with ThreadPoolExecutor(5) as e: R=list(e.map(f,DAYS))
z=np.stack([np.full((len(ST),7,7),np.nan,'f4') if r is None else r for r in R]); print(z.shape,sum(r is not None for r in R),time.time()-t0)
np.savez_compressed(OUT+'pdir.npz',days=np.array(DAYS),ids=ST.id.values.astype(str),p=z)
