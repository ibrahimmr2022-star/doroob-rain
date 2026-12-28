import requests, json, re, traceback
def sec(n): print('\n=====',n,flush=True)
B='https://storage.googleapis.com/'
def ls(p,d='/',n=20):
    r=requests.get(B+'storage/v1/b/pardig_1/o',params=dict(prefix=p,delimiter=d,maxResults=n),timeout=60).json()
    print(p,'->',r.get('prefixes'),[ (i['name'],i['size'],i['updated']) for i in r.get('items',[])][:n],flush=True)
    return r
try:
    sec('pardig'); ls(''); ls('NRT/'); 
    for q in ('NRT/zarr/','NRT/zarr_rechunked_as_timeseries/'):
        r=ls(q)
        for p in (r.get('prefixes') or [])[-3:]:
            ls(p)
    import gcsfs, xarray as xr
    fs=gcsfs.GCSFileSystem(token='anon')
    for q in ('pardig_1/NRT/zarr','pardig_1/NRT/zarr_rechunked_as_timeseries'):
        c=[x for x in fs.ls(q)]; print(q,len(c),c[:3],c[-3:])
        for u in [q]+c[-1:]:
            try:
                ds=xr.open_zarr(fs.get_mapper(u),consolidated=None); print(u); print(ds); 
                for v in ds.data_vars: print(v,ds[v].encoding.get('chunks'),ds[v].attrs)
                print(ds.time.values[:2],ds.time.values[-2:]) if 'time' in ds else 0
                break
            except Exception as e: print(u,'ERR',repr(e)[:300])
except Exception: traceback.print_exc()
def g(u,**k): return requests.get(u,timeout=90,**k)
def links(u,n=40):
    r=g(u); L=re.findall(r'href="([^"?]+)"',r.text); print(u,r.status_code,len(L),L[1:n],'...',L[-4:],flush=True); return L
try:
    sec('cmorph2'); 
    u='https://ftp.cpc.ncep.noaa.gov/precip/CMORPH2/'
    L=links(u)
    for s in L[1:6]:
        if s.endswith('/') and not s.startswith('/'):
            M=links(u+s)
            for m in M[1:4]:
                if m.endswith('/') and not m.startswith('/'): links(u+s+m)
    links('https://ftp.cpc.ncep.noaa.gov/precip/CMORPH_RT/')
except Exception: traceback.print_exc()
try:
    sec('pdir'); links('https://persiann.eng.uci.edu/CHRSdata/PDIRNow/PDIRNow6hourly/',10); print(g('https://persiann.eng.uci.edu/CHRSdata/PDIRNow/PDIRNow_readme.txt').text)
except Exception: traceback.print_exc()
try:
    sec('s3')
    for b,p in (('noaa-enterprise-rainrate-pds','BLEND/'),('noaa-enterprise-rainrate-pds','BLEND/2026/12/27/'),('noaa-ghe-pds','')):
        r=g(f'https://{b}.s3.amazonaws.com/?list-type=2&delimiter=/&max-keys=12&prefix={p}').text
        print(b,p,re.findall(r'<Key>([^<]+)|<Prefix>([^<]+)|<Size>(\d+)',r)[:30])
except Exception: traceback.print_exc()
try:
    sec('gibs caps'); t=g('https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/1.0.0/WMTSCapabilities.xml').text
    for l in ('IMERG_Precipitation_Rate','IMERG_Precipitation_Rate_30min','SMAP_L3_Passive_Enhanced_Day_Soil_Moisture','SMAP_L3_Passive_Enhanced_Night_Soil_Moisture','SMAP_L2_Passive_Enhanced_Day_Soil_Moisture_Option1','SMAP_L2_Passive_Enhanced_Night_Soil_Moisture_Option1','SMAP_L4_Analyzed_Surface_Soil_Moisture','AMSRU2_Soil_Moisture_NPD_Day','AMSRU2_Soil_Moisture_SCA_Day','LPRM_AMSR2_Downscaled_Surface_Soil_Moisture_C1_Band_Day_Daily','SMAP_Sentinel-1_L2_Active_Passive_Soil_Moisture','CYGNSS_L3_Soil_Moisture_SDR_Daily'):
        i=t.find(f'<ows:Identifier>{l}</ows:Identifier>'); s=t[i:t.find('</Layer>',i)]
        print(l,re.findall(r'<Value>([^<]+)',s)[-2:],re.findall(r'<Default>([^<]+)',s),re.findall(r'<TileMatrixSet>([^<]+)',s),re.findall(r'colormaps/[^"]+',s)[:2])
except Exception: traceback.print_exc()
try:
    sec('ogimet'); 
    t=g('https://www.ogimet.com/cgi-bin/getsynop?begin=202612260000&end=202612281200&state=Saudi').text
    ids=sorted({x[:5] for x in t.splitlines()}); print(len(ids),ids)
    for x in t.splitlines():
        if x[:5] in ('41024','41014','41030','40439') : print(x)
    print('--- any rain group not 000')
    for x in t.splitlines():
        m=re.findall(r' 6(\d{3})(\d)\b',x)
        if any(a!='000' for a,_ in m) or re.search(r' 7[5-9]\d\d\d\b',x): print(x)
except Exception: traceback.print_exc()
