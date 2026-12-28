"""Where did it rain today, yesterday and the day before, and where is rain expected.
Sky: PARDIG near-real-time (Google DeepMind / Google Research, CC BY 4.0). Forecast: ECMWF open data (CC BY 4.0). Ground: official SYNOP reports (via ogimet.com).
Writes one small file, rain.json, that a map can read. Days are Riyadh days (UTC+3)."""
import json, os, re, sys, time, datetime as dt
from concurrent.futures import ProcessPoolExecutor
import numpy as np, requests

W, S, NX, NY, DX = 33.0, 15.0, 281, 191, .1            # the grid: cell centres, west to east, south to north
CACHE, KSA = 'cache', dt.timedelta(hours=3)
now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
today = (now + KSA).replace(hour=0, minute=0, second=0, microsecond=0)

def frame(t):
    f = f'{CACHE}/{t:%Y%m%dT%H%M}.npy'
    if os.path.exists(f):
        try: return np.load(f)
        except Exception: os.remove(f)
    import zarr
    for k in range(4):
        try:
            g = zarr.open_group(f'gs://pardig_1/NRT/zarr/2026_to_present/{t:%Y%m%dT%H%M%S}/predictions.zarr', mode='r', storage_options=dict(token='anon'))
            j, i = round((S + 90) * 10), round(W * 10); a = (g['precipitation'][j:j + NY, i:i + NX] * 1000).astype('f2')      # metres an hour to millimetres an hour
            np.save(f, a); return a
        except FileNotFoundError: return None
        except Exception as e:
            if k == 3: print(t, repr(e)[:160], flush=True)
            time.sleep(1 + k)

def smooth(a):                                          # mean of the nine cells around: this is what was checked against the stations
    p = np.pad(a, 1, mode='edge'); return sum(p[1 + y:p.shape[0] - 1 + y, 1 + x:p.shape[1] - 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1)) / 9

def pack(v):                                            # letters are amounts, 2^((n-1)/4) mm; a number is that many dry cells
    q = np.where(v < 1, 0, np.clip(np.rint(4 * np.log2(np.maximum(v, 1e-6))) + 1, 1, 50)).astype(int).ravel(); o, n = [], 0
    for x in q:
        if x == 0: n += 1; continue
        if n: o.append(str(n)); n = 0
        o.append(chr(64 + x))
    return ''.join(o)

NAMES = {'40356': 'طريف', '40357': 'عرعر', '40360': 'القريات', '40361': 'الجوف', '40362': 'رفحاء', '40373': 'القيصومة', '40375': 'تبوك', '40394': 'حائل', '40400': 'الوجه', '40401': 'العلا', '40405': 'القصيم', '40417': 'الدمام', '40420': 'الأحساء', '40430': 'المدينة', '40435': 'الدوادمي', '40437': 'الرياض', '40439': 'ينبع', '41024': 'جدة', '41031': 'منى', '41036': 'الطائف', '41055': 'الباحة', '41061': 'وادي الدواسر', '41084': 'بيشة', '41112': 'أبها', '41114': 'خميس مشيط', '41128': 'نجران', '41136': 'شرورة', '41140': 'جازان'}
AT = {'40356': (31.693, 38.731), '40357': (30.907, 41.138), '40360': (31.412, 37.280), '40361': (29.785, 40.1), '40362': (29.626, 43.491), '40373': (28.317, 46.133), '40375': (28.383, 36.6), '40394': (27.438, 41.686), '40400': (26.199, 36.476), '40401': (26.483, 38.119), '40405': (26.303, 43.774), '40417': (26.433, 49.8), '40420': (25.285, 49.485), '40430': (24.553, 39.705), '40435': (24.45, 44.121), '40437': (24.925, 46.721), '40439': (24.144, 38.063), '41024': (21.66, 39.122), '41031': (21.417, 39.867), '41036': (21.483, 40.544), '41055': (20.296, 41.634), '41061': (20.504, 45.2), '41084': (19.984, 42.621), '41112': (18.240, 42.657), '41114': (18.297, 42.804), '41128': (17.611, 44.419), '41136': (17.467, 47.121), '41140': (16.901, 42.586)}

def stations(days):
    """amounts of the last twelve hours, reported at 00 and 12 UTC; the pair 12 UTC + next 00 UTC is the Riyadh day"""
    a, b = days[0] - KSA, now
    t = requests.get('https://www.ogimet.com/cgi-bin/getsynop', params=dict(begin=f'{a:%Y%m%d%H%M}', end=f'{b:%Y%m%d%H%M}', state='Saudi'), timeout=120).text; out = [dict() for _ in days]
    for x in t.splitlines():
        p = x.split(',', 6)
        if len(p) < 7 or not p[6].startswith('AAXX') or p[0] not in NAMES: continue
        k = p[6].replace('=', '').split(); at = dt.datetime(*map(int, p[1:5]))
        if len(k) < 5 or at.hour not in (0, 12): continue
        s1 = k[5:k.index('333')] if '333' in k else k[5:]; g = [q for q in s1 if len(q) == 5 and q[0] == '6' and q[4] == '2' and q[1:4].isdigit()]
        if not g: continue
        n = int(g[0][1:4]); mm = 0 if n in (0, 990) else (n - 990) / 10 if n > 990 else n; d = (at - dt.timedelta(hours=1) + KSA).replace(hour=0, minute=0)
        if d in days and mm: i = days.index(d); out[i][p[0]] = out[i].get(p[0], 0) + mm
    return [[[*AT[i], round(m, 1), NAMES[i]] for i, m in d.items() if m >= 1] for d in out]

def forecast(days):
    import eccodes
    def get(path, **k):                                 # the same files in three places
        err = None
        for n in range(6):
            B = ('https://storage.googleapis.com/ecmwf-open-data/', 'https://data.ecmwf.int/forecasts/', 'https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com/')[n % 3]
            try:
                q = requests.get(B + path, timeout=90, **k); q.raise_for_status(); return q
            except Exception as e: err = e; time.sleep(.5 + n)
        raise err
    for back in range(0, 30, 6):
        r = (now - dt.timedelta(hours=back + 6)); r = r.replace(hour=r.hour // 6 * 6, minute=0, second=0, microsecond=0); acc = {}
        try:
            ends = [d - KSA for d in days] + [days[-1] - KSA + dt.timedelta(days=1)]
            for e in ends:
                h = int((e - r).total_seconds() // 3600)
                if h <= 0: acc[e] = 0; continue
                u = f'{r:%Y%m%d}/{r:%H}z/ifs/0p25/oper/{r:%Y%m%d%H}0000-{h}h-oper-fc'
                q = get(u + '.index'); x = next(json.loads(l) for l in q.text.splitlines() if '"param": "tp"' in l)
                m = get(u + '.grib2', headers={'Range': f'bytes={x["_offset"]}-{x["_offset"] + x["_length"] - 1}'})
                g = eccodes.codes_new_from_message(m.content); v = eccodes.codes_get_values(g).reshape(eccodes.codes_get(g, 'Nj'), eccodes.codes_get(g, 'Ni')) * 1000; la0 = eccodes.codes_get(g, 'latitudeOfFirstGridPointInDegrees'); lo0 = eccodes.codes_get(g, 'longitudeOfFirstGridPointInDegrees'); eccodes.codes_release(g)
                j = [round((la0 - (S + .25 * n)) * 4) for n in range(77)]; i = [round(((W + .25 * n - lo0) % 360) * 4) for n in range(113)]; acc[e] = v[np.ix_(j, i)]
            print('forecast', r); return f'{r:%Y-%m-%dT%H:00Z}', [np.maximum(0, acc[b] - acc[a]) for a, b in zip(ends, ends[1:])]
        except Exception as e: print('no forecast of', r, repr(e)[:160])
    return None, None

if __name__ == '__main__':
    os.makedirs(CACHE, exist_ok=True); old = {}
    try: old = json.load(open('old.json'))
    except Exception: pass
    days = [today - dt.timedelta(days=k) for k in (2, 1, 0)]; t0 = days[0] - KSA; T = []
    while t0 <= now: T.append(t0); t0 += dt.timedelta(minutes=15)
    with ProcessPoolExecutor(8) as e: F = list(e.map(frame, T, chunksize=4))
    have = [t for t, f in zip(T, F) if f is not None]
    if not have: sys.exit('no satellite frames at all')
    upto = max(have) + dt.timedelta(minutes=15); D = []
    for d in days:
        k = [f.astype('f4') for t, f in zip(T, F) if f is not None and d <= t + KSA < d + dt.timedelta(days=1)]
        D.append(dict(d=f'{d:%Y-%m-%d}', n=len(k), g=pack(smooth(np.sum(k, 0) / 4)) if k else ''))
    try:
        for x, s in zip(D, stations(days)): x['s'] = s
    except Exception as e:
        print('stations', repr(e)[:160]); was = {x['d']: x.get('s') for x in old.get('days', [])}
        for x in D: x['s'] = was.get(x['d']) or []
    fd = [today + dt.timedelta(days=k) for k in (1, 2)]; run, G = forecast(fd)
    fc = [dict(d=f'{d:%Y-%m-%d}', g=pack(g)) for d, g in zip(fd, G)] if G else old.get('fc', [])
    o = dict(v=1, upto=f'{upto:%Y-%m-%dT%H:%MZ}', grid=[W, S, DX, NX, NY], days=D, fgrid=[W, S, .25, 113, 77], fc=fc, run=run or old.get('run'))
    if {k: old.get(k) for k in o} == o: print('nothing new'); sys.exit(0)
    json.dump(o, open('rain.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print('wrote', os.path.getsize('rain.json'), 'bytes, up to', upto, [(x['d'], x['n'], len(x['g']), x['s']) for x in D], [(x['d'], len(x['g'])) for x in fc])
    keep = {f'{t:%Y%m%dT%H%M}.npy' for t in T}
    for f in os.listdir(CACHE):
        if f not in keep: os.remove(f'{CACHE}/{f}')
