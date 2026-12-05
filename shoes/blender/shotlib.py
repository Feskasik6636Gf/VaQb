from sets import mv  # noqa
SHOTS = {}
def shot(sid, t0, t1):
    def deco(fn):
        SHOTS[sid] = dict(fn=fn, t0=t0, t1=t1, dur=round(t1 - t0, 3)); return fn
    return deco
