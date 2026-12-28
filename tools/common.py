import pandas as pd, numpy as np, os
ST=pd.read_csv('tools/stations.csv',dtype={'id':str})
TRAIN=list(pd.date_range('2024-10-25','2025-04-30'))+list(pd.date_range('2025-10-25','2025-12-31'))
TEST=list(pd.date_range('2026-10-15','2026-12-27'))
DAYS=TRAIN+TEST
OUT='/tmp/res/x/'
