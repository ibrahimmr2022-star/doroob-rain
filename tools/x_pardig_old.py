from common import *
import gcsfs, xarray as xr, time
from concurrent.futures import ThreadPoolExecutor
fs=gcsfs.GCSFileSystem(token='anon')
ds=xr.open_zarr(fs.get_mapper('pardig_1/NRT/zarr_rechunked_as_timeseries/2016_to_2025/predictions.zarr')).precipitation
t0=time.time()
def one(r):
    i=int(round((r.lat+90)*10)); j=int(round(r.lon*10))
    x=ds.isel(latitude=slice(i-2,i+3),longitude=slice(j-2,j+3)).sel(time=slice('2024-10-25','2025-12-31T23:59')).load()
    # rate m/h every 15 min -> mm per hour block
    h=(x*1000).resample(time='1h').mean(); print(r.id,h.shape,float(h.sum()),time.time()-t0,flush=True)
    return r.id,h
with ThreadPoolExecutor(6) as e: R=list(e.map(one,ST.itertuples()))
np.savez_compressed(OUT+'pardig_old.npz',ids=[a for a,_ in R],time=R[0][1].time.values,p=np.stack([b.values for _,b in R]).astype('f4'))
