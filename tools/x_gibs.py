from common import *
import requests, re, io, time
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
S=requests.Session(); S.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=24)); t0=time.time()
def cmap(n):
    t=requests.get(f'https://gibs.earthdata.nasa.gov/colormaps/v1.3/{n}.xml',timeout=60).text; D={}
    for m in re.finditer(r'<ColorMapEntry ([^>]*)>',t):
        a=dict(re.findall(r'(\w+)="([^"]*)"',m[1])); 
        if a.get('nodata')=='true' or 'value' not in a: continue
        v=[x for x in re.findall(r'-?\d+\.?\d*(?:e-?\d+)?',a['value'])]
        if not v: continue
        D[tuple(map(int,a['rgb'].split(',')))]=(float(v[0])+float(v[-1]))/2 if '-INF' not in a['value'] else 0.
    return D
def get(layer,time_,w,h,fmt='image/png',box='34,16,60,33'):
    p=dict(SERVICE='WMS',REQUEST='GetMap',VERSION='1.1.1',LAYERS=layer,STYLES='',SRS='EPSG:4326',BBOX=box,WIDTH=w,HEIGHT=h,FORMAT=fmt,TRANSPARENT='true',TIME=time_)
    for k in range(5):
        try:
            r=S.get('https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi',params=p,timeout=60)
            if r.ok and r.headers.get('content-type','').startswith('image'): return Image.open(io.BytesIO(r.content))
        except Exception as e: pass
        time.sleep(1+2*k)
def dec(im,D):
    a=np.asarray(im.convert('RGBA')).astype(int); k=a[...,0]<<16|a[...,1]<<8|a[...,2]
    lut={(r<<16|g<<8|b):v for (r,g,b),v in D.items()}; u,ix=np.unique(k,return_inverse=True)
    v=np.array([lut.get(x,np.nan) for x in u])[ix].reshape(k.shape); v[a[...,3]==0]=np.nan; return v
def nb(v,n,w,h):   # n x n block around each station
    out=np.full((len(ST),n,n),np.nan,'f4')
    for s,r in enumerate(ST.itertuples()):
        x=int((r.lon-34)/26*w); y=int((33-r.lat)/17*h); q=n//2
        if q<=x<w-q and q<=y<h-q: out[s]=v[y-q:y+q+1,x-q:x+q+1]
    return out
def soil(layer,cm,w,h,n):
    D=cmap(cm)
    def f(d):
        im=get(layer,f'{d:%Y-%m-%d}',w,h)
        return None if im is None else nb(dec(im,D),n,w,h)
    with ThreadPoolExecutor(10) as e: R=list(e.map(f,DAYS))
    z=np.stack([np.full((len(ST),n,n),np.nan,'f4') if r is None else r for r in R]); print(layer,z.shape,'days ok',sum(r is not None for r in R),'valid',np.isfinite(z).mean(),np.nanmean(z),time.time()-t0,flush=True); return z
A={'days':np.array(DAYS),'ids':ST.id.values.astype(str)}
A['smap_am']=soil('SMAP_L3_Passive_Enhanced_Day_Soil_Moisture','SMAP_Soil_Moisture',290,190,3)
A['smap_pm']=soil('SMAP_L3_Passive_Enhanced_Night_Soil_Moisture','SMAP_Soil_Moisture',290,190,3)
A['amsr']=soil('LPRM_AMSR2_Downscaled_Surface_Soil_Moisture_C1_Band_Day_Daily','LPRM_AMSR2_Downscaled_Surface_Soil_Moisture_C1_Band_Day_Daily',260,170,3)
np.savez_compressed(OUT+'soil.npz',**A)
D=cmap('GPM_Precipitation_Rate')
T=[d+pd.Timedelta(minutes=30*k) for d in DAYS for k in range(48)]
def f(t):
    im=get('IMERG_Precipitation_Rate_30min',f'{t:%Y-%m-%dT%H:%M:%SZ}',260,170)
    return None if im is None else np.nan_to_num(nb(dec(im,D),5,260,170))
with ThreadPoolExecutor(20) as e: R=list(e.map(f,T))
print('imerg',sum(r is not None for r in R),len(R),time.time()-t0,flush=True)
z=np.stack([np.full((len(ST),5,5),np.nan,'f4') if r is None else r for r in R]); z=z.reshape(len(DAYS),24,2,len(ST),5,5)
np.savez_compressed(OUT+'imerg.npz',days=np.array(DAYS),ids=ST.id.values.astype(str),p=np.nanmean(z,2).astype('f2'))
# colour pictures: SWIR band darkens on wet soil
for lay in ('VIIRS_NOAA20_CorrectedReflectance_BandsM11-I2-I1','VIIRS_NOAA21_CorrectedReflectance_BandsM11-I2-I1','VIIRS_SNPP_CorrectedReflectance_BandsM11-I2-I1','MODIS_Terra_CorrectedReflectance_Bands721','MODIS_Aqua_CorrectedReflectance_Bands721'):
    def f(d):
        im=get(lay,f'{d:%Y-%m-%d}',2600,1700,'image/jpeg')
        if im is None: return None
        a=np.asarray(im.convert('RGB')); out=np.zeros((len(ST),15,15,3),'u1')
        for s,r in enumerate(ST.itertuples()):
            x=int((r.lon-34)/26*2600); y=int((33-r.lat)/17*1700); q=a[y-7:y+8,x-7:x+8]
            if q.shape==(15,15,3): out[s]=q
        return out
    with ThreadPoolExecutor(8) as e: R=list(e.map(f,DAYS))
    z=np.stack([np.zeros((len(ST),15,15,3),'u1') if r is None else r for r in R]); np.savez_compressed(OUT+lay.split('_Corr')[0]+'.npz',days=np.array(DAYS),ids=ST.id.values.astype(str),c=z)
    print(lay,sum(r is not None for r in R),time.time()-t0,flush=True)
