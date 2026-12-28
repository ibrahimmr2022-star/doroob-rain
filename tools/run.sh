mkdir -p /tmp/res/x
python tools/x_soilmap.py > /tmp/res/x/s.log 2>&1
tail -5 /tmp/res/x/s.log
