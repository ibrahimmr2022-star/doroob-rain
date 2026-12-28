# Which public sources answer without an account?
g(){ echo; echo "=== $1"; curl -sSL -m 60 -o /tmp/o -w '%{http_code} %{size_download} %{content_type}\n' "$2"; head -c "${3:-500}" /tmp/o | tr -d '\000' | head -"${4:-12}"; echo; }
D=2026-12-27; Y=$(date -u -d "$D" +%Y); J=$(date -u -d "$D" +%j)
echo "## stations"
g iem_asos "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=OEJN&data=metar&year1=2026&month1=12&day1=27&year2=2026&month2=12&day2=29&tz=UTC&format=onlycomma&latlon=yes&missing=M&trace=T&report_type=3&report_type=4" 900
g iem_net "https://mesonet.agron.iastate.edu/geojson/network/SA__ASOS.geojson" 400
g ogimet "https://www.ogimet.com/cgi-bin/getsynop?begin=202612270000&end=202612280600&state=Saudi" 1200
g gsod_dir "https://www.ncei.noaa.gov/data/global-summary-of-the-day/access/2026/40405099999.csv" 600
g isd_hist "https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv" 200
g ghcnh "https://www.ncei.noaa.gov/oa/global-historical-climatology-network/index.html" 200
g awc "https://aviationweather.gov/api/data/metar?bbox=16,34,33,60&format=json&hours=6" 600
echo "## sky"
g gibs_domains "https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/1.0.0/WMTSCapabilities.xml" 200
grep -oE '<ows:Identifier>[^<]*(IMERG|SMAP|Precip|Soil|M11-I2-I1|7-2-1|721)[^<]*</ows:Identifier>' /tmp/o | sort -u
g pdir "https://persiann.eng.uci.edu/CHRSdata/PDIRNow/PDIRNow1hourly/$Y/" 1500 40
g pdir3 "https://persiann.eng.uci.edu/CHRSdata/PDIRNow/" 1500 40
g ghe "https://noaa-enterprise-rainrate-pds.s3.amazonaws.com/?list-type=2&delimiter=/&max-keys=20" 900
g ghe2 "https://noaa-ghe-pds.s3.amazonaws.com/?list-type=2&delimiter=/&max-keys=20" 900
g cmorph2 "https://ftp.cpc.ncep.noaa.gov/precip/" 3000 60
g cmorph_cdr "https://noaa-cdr-precip-cmorph-pds.s3.amazonaws.com/?list-type=2&delimiter=/&max-keys=20" 900
g pardig "https://storage.googleapis.com/storage/v1/b/pardig_1/o?prefix=NRT/&delimiter=/&maxResults=5" 700
g gsmap "https://sharaku.eorc.jaxa.jp/GSMaP/index.htm" 200
g mtg "https://view.eumetsat.int/geoserver/wms?service=WMS&request=GetCapabilities" 300
grep -oE '<Name>[^<]*(rain|h60|h63|precip|soil|h40|h90)[^<]*</Name>' /tmp/o | sort -u | head -30
echo "## model"
g openmeteo "https://archive-api.open-meteo.com/v1/archive?latitude=21.7&longitude=39.19&start_date=2026-12-20&end_date=2026-12-28&daily=precipitation_sum&timezone=Asia/Riyadh" 600
g openmeteo_fc "https://api.open-meteo.com/v1/forecast?latitude=21.7&longitude=39.19&past_days=7&daily=precipitation_sum&timezone=Asia/Riyadh" 600
echo "## radar image / s1"
g pc_s1 "https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-1-rtc" 200
g pc_tok "https://planetarycomputer.microsoft.com/api/sas/v1/token/sentinel-1-rtc" 60
