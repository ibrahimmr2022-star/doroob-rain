import requests,re
U='https://www.yanbuweather.com/pages/RainRadar/'
r=requests.get(U,timeout=60,headers={'User-Agent':'Mozilla/5.0'}); t=r.text; print(r.status_code,len(t))
print(re.sub(r'\s+',' ',re.sub(r'<(script|style)[\s\S]*?</\1>|<[^>]+>',' ',t))[:2500])
print('--- links'); 
for m in sorted(set(re.findall(r'(?:src|href|url|data-src)\s*[=:(]\s*["\']?([^"\'\s)>]+)',t))): print(m[:200])
print('--- scripts')
for s in re.findall(r'<script(?![^>]*src)[^>]*>([\s\S]*?)</script>',t): print(s[:2500]); print('-----')
