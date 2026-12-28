import requests, json, re, traceback, time
import numpy as np
def sec(n): print('\n=====',n,flush=True)
try:
    sec('pardig')
    import gcsfs, xarray as xr
    fs=gcsfs.GCSFileSystem(token='anon')
    for u in ('pardig_1/NRT/zarr_rechunked_as_timeseries/2016_to_2025/predictions.zarr','pardig_1/NRT/zarr/2016_to_2025/predictions.zarr'):
        ds=xr.open_zarr(fs.get_mapper(u)); print(u); print(ds); 
        for v in ds.data_vars: print(v,ds[v].encoding.get('chunks'),ds[v].encoding.get('shards'),ds[v].attrs)
    a=sorted(fs.ls('pardig_1/NRT/zarr/2026_to_present/')); print(len(a),a[-3:]); 
    u=[x for x in a if '20261227T1200' in x][0]; print(fs.find(u)[:20])
    print([(k,v['size']) for k,v in fs.find(u,detail=True).items()][:20])
    p=[x for x in fs.ls(u) if x.endswith('.zarr')]
    t=time.time(); ds=xr.open_zarr(fs.get_mapper(p[0] if p else u)); print(ds); 
    for v in ds.data_vars: x=ds[v].values; print(v,x.shape,np.nanmin(x),np.nanmax(x),np.nanmean(x),ds[v].encoding.get('chunks'),time.time()-t)
except Exception: traceback.print_exc()
for c in ('SMAP_Soil_Moisture','GPM_Precipitation_Rate','LPRM_AMSR2_Downscaled_Surface_Soil_Moisture_C1_Band_Day_Daily'):
    t=requests.get(f'https://gibs.earthdata.nasa.gov/colormaps/v1.3/{c}.xml',timeout=60).text; open(f'/tmp/res/{c}.xml','w').write(t); print(c,len(t),t[:900])
for l in ('IMERG_Precipitation_Rate','SMAP_L3_Passive_Enhanced_Day_Soil_Moisture','SMAP_L3_Passive_Enhanced_Night_Soil_Moisture','LPRM_AMSR2_Downscaled_Surface_Soil_Moisture_C1_Band_Day_Daily','VIIRS_NOAA20_CorrectedReflectance_BandsM11-I2-I1'):
    r=requests.get('https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi',params=dict(SERVICE='WMS',REQUEST='GetMap',VERSION='1.1.1',LAYERS=l,STYLES='',SRS='EPSG:4326',BBOX='34,16,60,33',WIDTH=1300,HEIGHT=850,FORMAT='image/png',TRANSPARENT='true',TIME='2026-12-24'),timeout=90); print(l,r.status_code,len(r.content),r.headers.get('content-type')); open(f'/tmp/res/{l}.png','wb').write(r.content)
