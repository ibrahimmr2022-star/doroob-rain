import subprocess,json,datetime as dt
def c(u):
    r=subprocess.run(['curl','-s','-A','Doroob','-m','30','-o','/tmp/f','-w','%{http_code} %{content_type} %{size_download} %{time_total}',u],capture_output=True,text=True).stdout; print(r,u[:120]); return r
c('https://api.rainviewer.com/public/weather-maps.json'); j=json.load(open('/tmp/f')); p=j['radar']['past'][-1]['path']; print(p)
c('https://tilecache.rainviewer.com'+p+'/512/5/20/13/2/0_0.png'); c('https://tilecache.rainviewer.com/v2/coverage/0/512/5/20/13/0/0_0.png')
n=dt.datetime.now(dt.timezone.utc)-dt.timedelta(minutes=30); n=n.replace(minute=n.minute//15*15)
c('https://view.eumetsat.int/geoserver/wms?service=WMS&request=GetMap&version=1.1.1&layers=msg_iodc:h63&styles=&srs=EPSG:3857&bbox=3784863,1631643,6734829,3961860&width=603&height=463&format=image/png&transparent=true&time='+n.strftime('%Y-%m-%dT%H:%M:00Z'))
c('https://raw.githubusercontent.com/ibrahimmr2022-star/doroob-rain/data/rain.json')
