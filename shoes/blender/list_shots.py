import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shotlib, shots_1  # noqa
for m in ('shots_2', 'shots_3', 'shots_4', 'shots_5', 'shots_6'):
    try: __import__(m)
    except ModuleNotFoundError: pass
tl = [dict(id=k, t0=v['t0'], t1=v['t1'], dur=v['dur'], frames=round(v['dur'] * 30)) for k, v in sorted(shotlib.SHOTS.items(), key=lambda kv: kv[1]['t0'])]
json.dump(tl, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'timeline.json'), 'w'), indent=1)
