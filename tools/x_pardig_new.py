from common import *
import requests, time, zarr, numcodecs, json, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import gcsfs
fs=gcsfs.GCSFileSystem(token='anon')
IJ=[(int(round((r.lat+90)*10)),int(round(r.lon*10))) for r in ST.itertuples()]
# region kept too: 15-34N, 33-61E
def one(t):
    f=f'/tmp/cache/pn/{t:%Y%m%dT%H%M}.npy'
    if os.path.exists(f): return np.load(f)
    for k in range(4):
        try:
            g=zarr.open_group(f'gs://pardig_1/NRT/zarr/2026_to_present/{t:%Y%m%dT%H%M%S}/predictions.zarr',mode='r',storage_options=dict(token='anon'))
            a=g['precipitation'][1050:1241,330:611]*1000
            np.save(f,a.astype('f2')); return a.astype('f2')
        except FileNotFoundError: return None
        except Exception as e:
            if k==3: print(t,repr(e)[:200],flush=True)
            time.sleep(1+k)
if __name__=='__main__':
    os.makedirs('/tmp/cache/pn',exist_ok=True); t0=time.time()
    H=pd.date_range(TEST[0],TEST[-1]+pd.Timedelta(hours=23),freq='1h'); out=np.full((len(IJ),len(H),5,5),np.nan,'f4'); reg=[]
    with ProcessPoolExecutor(12) as e:
        T=[h+pd.Timedelta(minutes=15*q) for h in H for q in range(4)]
        A=e.map(one,T,chunksize=8); day=None
        for n,h in enumerate(H):
            q=[next(A) for _ in range(4)]; q=[x for x in q if x is not None]
            if q:
                m=np.nan_to_num(np.mean(np.stack(q).astype('f4'),0))
                for s,(i,j) in enumerate(IJ): out[s,n]=m[i-1052:i-1047,j-332:j-327]
                day=m if day is None else day+m
            if h.hour==23:
                reg.append(np.zeros((191,281),'f2') if day is None else day.astype('f2')); day=None
                print(h,len(q),time.time()-t0,flush=True)
    np.savez_compressed(OUT+'pardig_new.npz',ids=ST.id.values.astype(str),time=H.values,p=out)
    np.savez_compressed(OUT+'pardig_region.npz',day=np.array(TEST),d=np.stack(reg))
