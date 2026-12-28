mkdir -p /tmp/res/x
python tools/x_pardig_old.py > /tmp/res/x/a.log 2>&1 &
python tools/x_model.py > /tmp/res/x/e.log 2>&1 &
python tools/x_gibs.py > /tmp/res/x/b.log 2>&1 &
python tools/x_pdir.py > /tmp/res/x/d.log 2>&1 &
wait %1
python tools/x_pardig_new.py > /tmp/res/x/c.log 2>&1
wait
tail -n 5 /tmp/res/x/*.log
