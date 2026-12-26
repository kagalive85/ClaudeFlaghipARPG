"""Original fighting moves. Each returns keys for pose.animate; `ev` marks hit windows, cancels and sounds in seconds."""
from pose import *

G0 = GUARD
SW = dict(R=(0.24, -0.36, 0.30), W=(-0.18, 0.80, 0.50), E=(-0.1, -0.35, 1), L=(-0.20, -0.30, 0.24))          # one-handed blade, point up and forward
GS = dict(R=(0.20, -0.36, 0.26), W=(0.15, 0.62, -0.70), E=(0.2, 0.6, 0.7), two=-0.30, L=(0, -0.3, 0.3))        # great blade resting back over the shoulder
SK = dict(R=(0.30, -0.28, 0.30), W=(-0.1, 0.55, 0.80), E=(-0.6, -0.2, 0.5), L=(-0.30, -0.24, 0.34), WL=(0.1, 0.55, 0.80, 0.6, -0.2, 0.5))   # paired sickles
ST = dict(R=(0.22, -0.28, 0.26), W=(-0.25, 0.95, 0.20), E=(0, -0.1, 1), two=-0.42, L=(0, -0.4, 0.3))          # staff upright
RG = dict(R=(0.34, -0.18, 0.18), W=(0.1, 0.9, 0.3), E=(0, -0.3, 1), L=(-0.34, -0.18, 0.24), WL=(-0.1, 0.9, 0.3, 0, -0.3, 1))              # rings held out
BW = dict(R=(0.12, -0.20, 0.20), L=(-0.10, -0.10, 0.50), WL=(0.12, 1.0, 0.05, 0, 0, 1), W=None)               # bow in the left hand


def lead(u, side=1):
    """Torso drive during a cut to the left (side=1) or right (-1)."""
    s = u * u * (3 - 2 * u); return dict(hrot=(6 + 6 * s, side * (34 - 74 * s), 0), ch=(4 + 8 * s, side * (30 - 62 * s), 0), hd=(0, side * (-48 + 84 * s) * 0.6, 0))


def cut(t_wind, t_hit, t_end, dur, stance, tilt, a0, a1, side=1, step="r", go=0.55, two=None, low=-0.14, wind=None, sw=None, hold=0.05, back=None):
    """A complete cut: gather, strike, follow through, recover. step names the foot that comes forward."""
    s0 = dict(stance); f0, b0 = G0["lf"], G0["rf"]; feet = {}
    if step == "r": start = dict(lf=f0, rf=b0); mid = dict(rf=(0.15, 0.10, 0.10, 20)); end = dict(rf=(0.14, 0, go + 0.20, 6)); keep = dict(lf=(-0.14, 0, 0.24, -20), toe=(28, 0)); rec = dict(lf=(-0.15, 0, go + 0.24, -4), rf=(0.17, 0, go - 0.26, 42), toe=(0, 0)); lift = dict(lf=(-0.15, 0.08, go * 0.9, -4))
    elif step == "l": start = dict(lf=f0, rf=b0); mid = dict(lf=(-0.15, 0.08, 0.40, -4)); end = dict(lf=(-0.15, 0, go + 0.24, -6)); keep = dict(rf=(0.17, 0, -0.10, 40), toe=(0, 30)); rec = dict(lf=(-0.15, 0, go + 0.24, -4), rf=(0.17, 0, go - 0.26, 42), toe=(0, 0)); lift = dict(rf=(0.17, 0.08, go * 0.3, 42))
    else: start = dict(lf=f0, rf=b0); mid = end = keep = {}; rec = dict(lf=(-0.15, 0, go + 0.24, -4), rf=(0.17, 0, go - 0.26, 42), toe=(0, 0)); lift = {}
    K = [(0, dict(s0, **start))]; w = swing(0, 1, tilt, a0, a1, n=2, **(sw or {}))[0][1]; K.append((t_wind, dict(w, **lead(0, side), hip=(0.03 * side, low * 0.7, -0.06), adv=0.0, ten=0.75, two=two, L=(-0.30, -0.12, 0.30) if side > 0 else (-0.20, -0.45, -0.10), **(wind or {})))); K.append((t_wind + hold, {}))
    for i, (t, k) in enumerate(swing(t_wind + hold, t_end, tilt, a0, a1, n=7, extra=lambda u: lead(u, side), **(sw or {}))):
        u = i / 6
        if i == 0: continue
        k = dict(k, hip=(0.03 * side * (1 - 2 * u), low, -0.04 + 0.10 * u), adv=go * min(1, u * 1.15) * 0.86, L=mix((-0.30, -0.12, 0.30), (-0.42, -0.30, -0.22), u) if side > 0 else mix((-0.20, -0.45, -0.10), (-0.40, -0.10, 0.10), u), **(mid if i == 2 else end | keep if i == 4 else {})); K.append((t, k))
    K.append((t_end + 0.10, dict(ten=0.6, adv=go * 0.92))); K.append(((t_end + dur) / 2 + 0.03, dict(lift, hip=(0, -0.11, 0), adv=go * 0.97, hrot=(5, side * 0 + 6, 0), ch=(6, -4, 0), hd=(0, -6, 0), R=mix(K[-1][1].get("R", w["R"]), s0["R"], 0.55))))
    K.append((dur, dict(s0, **rec, hip=G0["hip"], hrot=G0["hrot"], ch=G0["ch"], hd=G0["hd"], adv=go, two=s0.get("two")))); return K


def fix(K):
    """Resolve inherited values that fell out of the short-hand above."""
    out, cur = [], {}
    for t, k in K: cur = {**cur, **k}; out.append((t, dict(cur, ten=k.get("ten", 0.0))))
    return out


MOVES = {}


def move(name, keys, stance, ev, fps=30, loop=False): MOVES[name] = dict(keys=fix(keys), base=dict(G0, **stance), ev=ev, fps=fps, loop=loop)


# Longsword: right cut, left backhand, rising diagonal, heavy overhead
move("sword_1", cut(0.17, 0.27, 0.36, 0.86, SW, 32, -128, 104), SW, dict(hit=[0.23, 0.35], cancel=0.42, whoosh=0.21))
move("sword_2", cut(0.15, 0.25, 0.34, 0.84, SW, 196, -112, 100, side=-1, step="l", go=0.45, sw=dict(c0=(-0.06, -0.02, 0.05), c1=(0.12, -0.04, 0.05))), SW, dict(hit=[0.21, 0.33], cancel=0.40, whoosh=0.19))
move("sword_3", cut(0.19, 0.29, 0.38, 0.92, SW, -38, -120, 112, go=0.55), SW, dict(hit=[0.25, 0.37], cancel=0.45, whoosh=0.22))
move("sword_4", cut(0.30, 0.42, 0.50, 1.15, SW, 88, -140, 62, go=0.80, low=-0.20, sw=dict(rm=0.66, r0=0.30)), SW, dict(hit=[0.38, 0.50], cancel=0.64, whoosh=0.35))


def lswing(t1, t2, tilt, a0, a1, n=5, **kw):
    """A swing for the left hand: the mirror image, written into L and WL."""
    out = []
    for t, k in swing(t1, t2, tilt, a0, a1, n=n, **kw): m = lambda v: (-v[0], v[1], v[2]); out.append((t, dict(L=m(k["R"]), WL=m(k["W"]) + m(k["E"]))))
    return out


def merge(*tracks):
    """Overlay key lists that drive different limbs."""
    T = sorted({round(t, 4) for tr in tracks for t, _ in tr}); out = {t: {} for t in T}
    for tr in tracks:
        for t, k in tr: out[round(t, 4)].update(k)
    names = {v for k in out.values() for v in k if v != "ten"}
    for v in names:  # fill gaps by interpolation so one hand's keys do not freeze the other
        ts = [t for t in T if v in out[t]]
        for t in T:
            if v in out[t]: continue
            b = [x for x in ts if x < t]; a = [x for x in ts if x > t]
            if b and a:
                x, y = out[b[-1]][v], out[a[0]][v]
                if x is None or y is None: out[t][v] = x
                else: u = (t - b[-1]) / (a[0] - b[-1]); out[t][v] = (x * (1 - u) + y * u) if np.isscalar(x) else mix(x, y, u) if len(x) == len(y) else x
            else: out[t][v] = out[b[-1]][v] if b else out[a[0]][v]
    return [(t, out[t]) for t in T]


def body(t, side=1, u=0.0, **k): return (t, dict(lead(u, side), **k))


FL, FR = G0["lf"], G0["rf"]
REC = dict(hip=G0["hip"], hrot=G0["hrot"], ch=G0["ch"], hd=G0["hd"], toe=(0, 0))


def feet(go): return dict(lf=(-0.15, 0, go + 0.24, -4), rf=(0.17, 0, go - 0.26, 42), adv=go)


# ---- longsword extras
move("sword_launch", cut(0.26, 0.38, 0.47, 1.05, SW, 262, -62, 128, side=1, step="r", go=0.45, low=-0.24, sw=dict(rm=0.62, c0=(0.16, -0.30, 0.0), c1=(0.06, 0.12, 0.10))), SW, dict(hit=[0.32, 0.47], cancel=0.55, whoosh=0.29))
move("sword_dash", [(0, dict(SW, **feet(0))), (0.14, dict(R=(0.30, -0.18, -0.12), W=(-0.08, 0.06, 1), E=(0, -1, 0.1), hip=(0, -0.20, -0.02), hrot=(12, 40, 0), ch=(6, 26, 0), hd=(0, -48, 0), adv=0.15, lf=(-0.15, 0, 0.4, 0), ten=0.4)), (0.24, dict(R=(0.10, -0.02, 0.62), W=(-0.05, 0.02, 1), hip=(0, -0.26, 0.10), hrot=(18, -26, 0), ch=(10, -22, 0), hd=(-6, 26, 0), adv=0.95, rf=(0.12, 0, 1.35, 4), lf=(-0.14, 0, 0.55, -20), toe=(34, 0), L=(-0.42, -0.10, -0.30))), (0.42, dict(R=(0.10, -0.03, 0.60), adv=1.10, ten=0.8)), (0.62, dict(R=(0.2, -0.3, 0.35), W=(-0.15, 0.6, 0.7), lf=(-0.15, 0.09, 1.0, -4), adv=1.12, hip=(0, -0.14, 0))), (0.88, dict(SW, **REC, **feet(1.12)))], SW, dict(hit=[0.18, 0.36], cancel=0.46, whoosh=0.16))
AIR = dict(lf=(-0.16, 0.30, 0.10, 0), rf=(0.16, 0.18, -0.24, 10), toe=(30, 40), hip=(0, 0.06, 0))
AREC = dict(hrot=(6, 10, 0), ch=(6, 0, 0), hd=(0, -8, 0))


def air(name, tilt, a0, a1, side, st=SW, dur=0.52, w=0.10, h=0.24, **sw): move(name, [(0, dict(st, **AIR, **AREC))] + [(t, dict(k, **lead(i / 5, side), **AIR, L=mix((-0.35, -0.05, 0.2), (-0.45, -0.1, -0.15), i / 5), ten=0.6 if i == 0 else 0)) for i, (t, k) in enumerate(swing(w, h, tilt, a0, a1, n=6, **sw))] + [(h + 0.08, dict(ten=0.5)), (dur, dict(st, **AIR, **AREC))], st, dict(hit=[w + 0.02, h], cancel=h + 0.06, whoosh=w))


air("air_1", 20, -120, 110, 1); air("air_2", 200, -110, 100, -1); air("air_3", 60, -130, 110, 1)
move("air_slam", [(0, dict(SW, **AIR, **AREC)), (0.16, dict(R=(0.12, 0.42, -0.10), W=(-0.1, 0.25, -0.95), E=(0, 0.95, 0.2), hrot=(-14, 0, 0), ch=(-18, 0, 0), hd=(14, 0, 0), L=(-0.14, 0.38, -0.04), **dict(AIR, lf=(-0.14, 0.42, -0.14, 0), rf=(0.16, 0.38, -0.20, 0)), ten=0.7)), (0.30, dict(R=(0.04, -0.20, 0.52), W=(0, -0.75, 0.62), E=(0, -0.6, -0.8), hrot=(26, 0, 0), ch=(26, 0, 0), hd=(-24, 0, 0), hip=(0, -0.22, 0), L=(-0.30, -0.35, 0.10), lf=(-0.20, 0, 0.28, -10), rf=(0.22, 0, -0.22, 40), toe=(0, 0))), (0.36, dict(hip=(0, -0.40, 0), R=(0.06, -0.34, 0.46), W=(0, -0.55, 0.83))), (0.62, dict(ten=0.8)), (0.95, dict(SW, **REC, **feet(0)))], SW, dict(hit=[0.24, 0.44], cancel=0.62, whoosh=0.2, land=0.32))

# ---- greatblades: slow gathers, long arcs, the whole body behind them
GW = dict(rm=0.52, r0=0.30, r1=0.42)
move("great_1", cut(0.34, 0.48, 0.60, 1.30, GS, 14, -138, 118, go=0.65, low=-0.18, two=-0.30, sw=GW), GS, dict(hit=[0.42, 0.59], cancel=0.74, whoosh=0.38))
move("great_2", cut(0.28, 0.42, 0.54, 1.25, GS, 194, -124, 116, side=-1, step="l", go=0.60, low=-0.18, two=-0.30, sw=dict(GW, c0=(-0.10, -0.06, 0.08), c1=(0.12, 0.0, 0.05))), GS, dict(hit=[0.36, 0.53], cancel=0.68, whoosh=0.32))
move("great_3", cut(0.42, 0.56, 0.66, 1.50, GS, 90, -150, 66, go=0.90, low=-0.28, two=-0.30, sw=dict(GW, rm=0.58)), GS, dict(hit=[0.52, 0.66], cancel=0.90, whoosh=0.48, slam=0.64))
move("great_hold", [(0, dict(GS, **feet(0))), (0.45, dict(R=(0.10, 0.44, -0.16), W=(0.05, 0.10, -1), E=(0, 1, 0.1), hip=(0, 0.02, -0.06), hrot=(-10, 10, 0), ch=(-22, 10, 0), hd=(12, -12, 0), lf=(-0.15, 0.14, 0.40, 0), adv=0.10, ten=0.8)), (0.60, dict(hip=(0, 0.03, -0.05))), (0.76, dict(R=(0.02, -0.22, 0.50), W=(0, -0.45, 0.90), E=(0, -0.9, -0.4), hip=(0, -0.40, 0.05), hrot=(26, -6, 0), ch=(34, -8, 0), hd=(-26, 6, 0), lf=(-0.22, 0, 0.95, -8), rf=(0.24, 0, 0.18, 40), adv=0.62)), (0.82, dict(R=(0.02, -0.34, 0.46), W=(0, -0.35, 0.94), hip=(0, -0.46, 0.05))), (1.15, dict(ten=0.9)), (1.60, dict(GS, **REC, **feet(0.70)))], GS, dict(hit=[0.70, 0.86], cancel=1.15, whoosh=0.64, slam=0.77))
move("great_spin", [(0, dict(GS, **feet(0)))] + [(0.22 + 0.62 * i / 10, dict(R=(0.10 + 0.05 * np.sin(i), -0.16, 0.44), W=(0.55, 0.0, 0.85), E=(-0.85, 0.05, 0.5), hip=(0, -0.18, 0), hrot=(6, 40 - 72 * i, 0), ch=(6, 24 - 20 * i / 10, 0), hd=(0, 24 - 72 * i, 0), lf=(-0.2 * np.cos(i * 0.6), 0.03, 0.2 * np.cos(i * 0.6), -72 * i), rf=(0.2 * np.cos(i * 0.6), 0.03, -0.2 * np.cos(i * 0.6), 30 - 72 * i), adv=0.06 * i)) for i in range(11)] + [(1.05, dict(ten=0.5)), (1.45, dict(GS, hip=G0["hip"], hrot=(4, 24 - 720, 0), ch=G0["ch"], hd=(0, -14 - 720, 0), toe=(0, 0), lf=(-0.15, 0, 0.84, -724), rf=(0.17, 0, 0.34, 42 - 720), adv=0.60))], GS, dict(hit=[0.24, 0.88], cancel=1.0, whoosh=0.24, multi=3))

# ---- paired sickles: quick, close, alternating hands
KW = dict(rm=0.52, r0=0.30, r1=0.40)


def sick(name, right, left, dur, side, go, step, cancel, hits):
    tr = []
    if right: tr.append([(0, dict(R=SK["R"], W=SK["W"], E=SK["E"]))] + swing(right[0], right[1], *right[2:5], n=6, **KW) + [(right[1] + 0.08, swing(0, 1, *right[2:5], n=2, **KW)[1][1]), (dur, dict(R=SK["R"], W=SK["W"], E=SK["E"]))])
    if left: tr.append([(0, dict(L=SK["L"], WL=SK["WL"]))] + lswing(left[0], left[1], *left[2:5], n=6, **KW) + [(left[1] + 0.08, lswing(0, 1, *left[2:5], n=2, **KW)[1][1]), (dur, dict(L=SK["L"], WL=SK["WL"]))])
    a = min(x[0] for x in (right, left) if x); b = max(x[1] for x in (right, left) if x); f = dict(rf=(0.15, 0, go + 0.22, 8), lf=(-0.15, 0, 0.22, -18)) if step == "r" else dict(lf=(-0.15, 0, go + 0.26, -6), rf=(0.17, 0, -0.10, 40)); md = dict(rf=(0.15, 0.09, 0.05, 20)) if step == "r" else dict(lf=(-0.15, 0.07, 0.36, -4))
    tr.append([(0, dict(REC, **feet(0))), (a, dict(lead(0, side), hip=(0, -0.12, -0.04), adv=0.0)), ((a + b) / 2, dict(lead(0.55, side), hip=(0, -0.17, 0.02), adv=go * 0.55, **md)), (b, dict(lead(1, side), hip=(0, -0.17, 0.05), adv=go * 0.92, toe=(26, 0) if step == "r" else (0, 26), **f)), (b + 0.08, dict(lead(1, side), adv=go * 0.96)), (dur, dict(REC, **feet(go)))])
    move(name, merge(*tr), SK, dict(hit=hits, cancel=cancel, whoosh=a))


sick("sickle_1", (0.10, 0.22, 25, -115, 100), None, 0.62, 1, 0.42, "r", 0.27, [0.13, 0.22]); sick("sickle_2", None, (0.09, 0.21, 20, -115, 100), 0.60, -1, 0.40, "l", 0.26, [0.12, 0.21])
sick("sickle_3", (0.12, 0.26, 200, -100, 95), (0.18, 0.31, 200, -100, 95), 0.70, -1, 0.40, "r", 0.36, [0.15, 0.31]); sick("sickle_4", (0.14, 0.27, 75, -130, 80), (0.14, 0.27, 75, -130, 80), 0.74, 1, 0.55, "l", 0.36, [0.18, 0.28])
sick("sickle_5", (0.22, 0.38, 8, -140, 125), (0.24, 0.40, 8, -140, 125), 1.00, 1, 0.75, "r", 0.52, [0.27, 0.40])
move("sickle_hold", [(0, dict(SK, **feet(0)))] + [(0.18 + 0.85 * i / 15, dict(R=(0.52, -0.12 + 0.12 * np.sin(i * 1.3), 0.20), W=(0.80, 0.1, 0.55), E=(-0.5, 0, 0.85), L=(-0.52, -0.20 - 0.12 * np.sin(i * 1.3), 0.16), WL=(-0.80, 0.1, 0.55, -0.5, 0, 0.85), hip=(0, -0.16, 0), hrot=(8, 24 - 72 * i, 0), ch=(6, -14, 0), hd=(0, 10 - 72 * i, 0), lf=(-0.17, 0.02, 0.10, -72 * i), rf=(0.17, 0.02, -0.10, 20 - 72 * i), adv=0.05 * i)) for i in range(16)] + [(1.45, dict(SK, hip=G0["hip"], hrot=(4, 24 - 1080, 0), ch=G0["ch"], hd=(0, -14 - 1080, 0), lf=(-0.15, 0, 0.99, -1084), rf=(0.17, 0, 0.49, 42 - 1080), adv=0.75))], SK, dict(hit=[0.2, 1.05], cancel=1.1, whoosh=0.2, multi=6))

# ---- bow: left hand carries it, right hand draws
AIM = dict(L=(-0.10, 0.02, 0.66), WL=(0.10, 1.0, 0.0, 0.05, 0, 1), hrot=(2, 62, 0), ch=(0, 24, 0), hd=(0, -84, 0), lf=(-0.12, 0, 0.30, 10), rf=(0.10, 0, -0.30, 80), polR=(0.9, 0.35, -0.6), hip=(0, -0.08, 0))
DRAWN = dict(AIM, R=(0.14, 0.05, -0.02))


def shot(name, nock, draw, dur, hold=0.05): move(name, [(0, dict(BW, **feet(0))), (nock, dict(AIM, R=(0.02, 0.0, 0.50))), (draw, dict(DRAWN, ten=0.7)), (draw + hold, {}), (draw + hold + 0.05, dict(R=(0.24, 0.10, -0.20), L=(-0.10, 0.03, 0.68))), (draw + hold + 0.22, dict(ten=0.6)), (dur, dict(BW, **REC, **feet(0), polR=REST["polR"]))], BW, dict(shoot=draw + hold + 0.01, cancel=draw + hold + 0.16, draw=nock))


shot("bow_1", 0.10, 0.24, 0.72); shot("bow_2", 0.09, 0.22, 0.70); shot("bow_3", 0.14, 0.40, 0.95, 0.08)
move("bow_draw", [(0, dict(BW, **feet(0))), (0.14, dict(AIM, R=(0.02, 0.0, 0.50))), (0.50, dict(DRAWN, R=(0.16, 0.06, -0.06), hip=(0, -0.14, 0), ten=1))], BW, dict(draw=0.14))
move("bow_hold", [(0, dict(DRAWN, R=(0.16, 0.06, -0.06), hip=(0, -0.14, 0))), (0.8, dict(R=(0.165, 0.065, -0.065), hip=(0, -0.145, 0))), (1.6, dict(R=(0.16, 0.06, -0.06), hip=(0, -0.14, 0)))], BW, {}, loop=True)
move("bow_release", [(0, dict(DRAWN, R=(0.16, 0.06, -0.06), hip=(0, -0.14, 0))), (0.06, dict(R=(0.30, 0.14, -0.30), L=(-0.10, 0.05, 0.70))), (0.28, dict(ten=0.7)), (0.75, dict(BW, **REC, **feet(0), polR=REST["polR"]))], BW, dict(shoot=0.01, cancel=0.25))

# ---- staff: sweeping arcs with the whole length
SW2 = dict(rm=0.46, r0=0.28, r1=0.38, lag0=-60, lag1=50)
move("staff_1", cut(0.20, 0.32, 0.42, 0.92, ST, 24, -125, 105, go=0.35, low=-0.12, two=-0.42, sw=SW2), ST, dict(cast=0.32, hit=[0.28, 0.42], cancel=0.50, whoosh=0.24))
move("staff_2", cut(0.18, 0.30, 0.40, 0.90, ST, 204, -115, 105, side=-1, step="l", go=0.35, low=-0.12, two=-0.42, sw=dict(SW2, c0=(-0.08, -0.04, 0.05), c1=(0.12, 0, 0.05))), ST, dict(cast=0.30, hit=[0.26, 0.40], cancel=0.48, whoosh=0.22))
move("staff_3", cut(0.28, 0.40, 0.50, 1.10, ST, 80, -140, 60, go=0.45, low=-0.20, two=-0.42, sw=SW2), ST, dict(cast=0.46, hit=[0.38, 0.50], cancel=0.62, whoosh=0.34))
move("staff_hold", [(0, dict(ST, **feet(0))), (0.42, dict(R=(0.10, 0.24, 0.24), W=(0.1, 1, 0), hip=(0, 0.0, 0), hrot=(-6, 8, 0), ch=(-14, 4, 0), hd=(-14, -8, 0), rf=(0.18, 0, -0.10, 30), ten=0.7)), (0.55, dict(hip=(0, 0.02, 0))), (0.66, dict(R=(0.10, -0.36, 0.34), W=(0.05, 1, 0.05), hip=(0, -0.34, 0), hrot=(14, 6, 0), ch=(18, 4, 0), hd=(-6, -6, 0), lf=(-0.22, 0, 0.34, -10), rf=(0.24, 0, -0.26, 40))), (1.05, dict(ten=0.9)), (1.45, dict(ST, **REC, **feet(0)))], ST, dict(cast=0.66, slam=0.66, cancel=0.95, whoosh=0.58))

# ---- harvest rings: thrown from the hip, caught on return
move("ring_1", merge([(0, dict(R=RG["R"], W=RG["W"], E=RG["E"]))] + swing(0.14, 0.28, 10, -130, 60, n=6, **KW) + [(0.40, dict(R=(-0.10, -0.05, 0.50), W=(-0.4, 0.9, 0.2))), (0.74, dict(R=RG["R"], W=RG["W"], E=RG["E"]))], [(0, dict(REC, L=RG["L"], WL=RG["WL"], **feet(0))), (0.14, dict(lead(0, 1), L=(-0.24, -0.10, 0.36))), (0.28, dict(lead(1, 1), adv=0.22, rf=(0.15, 0, 0.42, 10), toe=(24, 0), L=(-0.44, -0.16, -0.12))), (0.40, dict(ten=0.5)), (0.74, dict(REC, L=RG["L"], **feet(0.22)))]), RG, dict(shoot=0.24, cancel=0.36, whoosh=0.16))
move("ring_2", merge([(0, dict(L=RG["L"], WL=RG["WL"]))] + lswing(0.13, 0.27, 10, -130, 60, n=6, **KW) + [(0.39, dict(L=(0.10, -0.05, 0.50), WL=(0.4, 0.9, 0.2, 0, -0.3, 1))), (0.72, dict(L=RG["L"], WL=RG["WL"]))], [(0, dict(REC, R=RG["R"], W=RG["W"], E=RG["E"], **feet(0))), (0.13, dict(lead(0, -1), R=(0.24, -0.10, 0.36))), (0.27, dict(lead(1, -1), adv=0.20, lf=(-0.15, 0, 0.50, -6), toe=(0, 24), R=(0.44, -0.16, -0.12))), (0.39, dict(ten=0.5)), (0.72, dict(REC, R=RG["R"], **feet(0.20)))]), RG, dict(shoot=0.23, cancel=0.35, whoosh=0.15))
move("ring_3", merge([(0, dict(R=RG["R"], W=RG["W"], E=RG["E"]))] + swing(0.24, 0.40, 60, -140, 60, n=6, **KW) + [(0.95, dict(R=RG["R"], W=RG["W"], E=RG["E"]))], [(0, dict(L=RG["L"], WL=RG["WL"]))] + lswing(0.24, 0.40, 60, -140, 60, n=6, **KW) + [(0.95, dict(L=RG["L"], WL=RG["WL"]))], [(0, dict(REC, **feet(0))), (0.24, dict(hip=(0, 0.02, -0.04), hrot=(-12, 0, 0), ch=(-18, 0, 0), hd=(10, 0, 0))), (0.40, dict(hip=(0, -0.24, 0.06), hrot=(20, 0, 0), ch=(20, 0, 0), hd=(-18, 0, 0), adv=0.35, rf=(0.15, 0, 0.55, 8), toe=(28, 0))), (0.56, dict(ten=0.6)), (0.95, dict(REC, **feet(0.35)))]), RG, dict(shoot=0.35, cancel=0.52, whoosh=0.28))
move("ring_hold", [(0, dict(RG, **feet(0))), (0.30, dict(R=(0.10, -0.10, 0.34), L=(-0.10, -0.10, 0.34), W=(-0.2, 0.9, 0.2), WL=(0.2, 0.9, 0.2, 0, -0.3, 1), hip=(0, -0.24, 0), hrot=(12, 0, 0), ch=(18, 0, 0), hd=(-6, 0, 0), ten=0.7)), (0.48, dict(R=(0.62, 0.16, 0.10), L=(-0.62, 0.16, 0.10), W=(0.5, 0.8, 0.1), WL=(-0.5, 0.8, 0.1, 0, -0.3, 1), hip=(0, 0.0, 0), hrot=(-8, 0, 0), ch=(-14, 0, 0), hd=(-6, 0, 0))), (0.90, dict(ten=0.7)), (1.30, dict(RG, **REC, **feet(0)))], RG, dict(cast=0.44, cancel=0.75, whoosh=0.38))

# ---- the scythe: the Reaping Hour
SC = dict(R=(0.26, -0.30, 0.26), W=(0.30, 0.90, -0.30), E=(0, 0.3, 1), two=-0.46, L=(0, -0.4, 0.3)); SCW = dict(rm=0.50, r0=0.30, r1=0.42, lag0=-70, lag1=55)
move("scythe_1", cut(0.20, 0.32, 0.44, 0.90, SC, 6, -145, 130, go=0.80, low=-0.20, two=-0.46, sw=SCW), SC, dict(hit=[0.27, 0.44], cancel=0.50, whoosh=0.24)); move("scythe_2", cut(0.18, 0.30, 0.42, 0.88, SC, 186, -135, 125, side=-1, step="l", go=0.80, low=-0.20, two=-0.46, sw=dict(SCW, c0=(-0.1, -0.04, 0.05), c1=(0.12, 0, 0.05))), SC, dict(hit=[0.25, 0.42], cancel=0.48, whoosh=0.22)); move("scythe_3", cut(0.32, 0.46, 0.58, 1.20, SC, 96, -150, 70, go=1.10, low=-0.30, two=-0.46, sw=dict(SCW, rm=0.56)), SC, dict(hit=[0.42, 0.58], cancel=0.72, whoosh=0.36, slam=0.56))
move("reap_start", [(0, dict(SC, **feet(0))), (0.50, dict(R=(0.20, 0.36, 0.10), W=(0.1, 1, 0.1), two=None, L=(-0.44, -0.30, 0.10), hip=(0, 0.01, 0), hrot=(-8, 10, 0), ch=(-16, 6, 0), hd=(-16, -10, 0), ten=0.8)), (0.95, dict(R=(0.20, 0.37, 0.10))), (1.10, dict(R=(0.24, -0.38, 0.32), W=(0.05, 1, 0), hip=(0, -0.22, 0), hrot=(10, 12, 0), ch=(14, 6, 0), hd=(-4, -14, 0), lf=(-0.2, 0, 0.32, -8), rf=(0.22, 0, -0.26, 42))), (1.35, dict(ten=0.8)), (1.70, dict(SC, **REC, **feet(0)))], SC, dict(ring=0.52, slam=1.08, cancel=1.35))
move("final_rite", [(0, dict(SC, **feet(0))), (0.35, dict(R=(0.30, 0.16, -0.24), W=(0.55, 0.35, -0.75), E=(0.4, 0.7, 0.6), hip=(0, -0.18, -0.08), hrot=(4, 46, 0), ch=(0, 34, 0), hd=(0, -62, 0), ten=0.8)), (0.80, dict(R=(0.31, 0.17, -0.25)))] + [(t, dict(k, **lead(i / 6, 1), hip=(0, -0.22, 0.04), adv=0.7 * i / 6, **({} if i < 4 else dict(rf=(0.15, 0, 0.90, 6), toe=(30, 0))))) for i, (t, k) in enumerate(swing(0.82, 1.02, 30, -135, 128, n=7, **SCW))] + [(1.45, dict(ten=0.9, adv=0.72)), (2.10, dict(SC, **REC, **feet(0.72)))], SC, dict(hit=[0.88, 1.02], cancel=1.6, whoosh=0.84))

# ---- guard, parry, being hit
BLK = dict(SW, R=(0.02, -0.12, 0.42), W=(-0.86, 0.42, 0.10), E=(0, 0.2, 1), hip=(0, -0.14, -0.03), ch=(10, -4, 0), L=(-0.26, -0.06, 0.34))
move("guard", [(0, BLK), (0.9, dict(hip=(0, -0.148, -0.03), R=(0.02, -0.126, 0.42))), (1.8, dict(BLK))], BLK, {}, loop=True)
move("guard_hit", [(0, BLK), (0.06, dict(R=(0.04, -0.16, 0.28), hip=(0, -0.18, -0.10), ch=(-4, -2, 0), adv=-0.12, lf=(-0.15, 0, 0.10, -4), rf=(0.17, 0, -0.46, 42))), (0.16, dict(ten=0.6)), (0.42, dict(BLK, **feet(-0.14)))], BLK, dict(cancel=0.16))
move("parry", [(0, BLK), (0.05, dict(R=(0.10, -0.16, 0.34), W=(-0.4, 0.7, 0.5))), (0.13, dict(R=(-0.24, 0.10, 0.54), W=(-0.75, 0.62, 0.15), hrot=(6, -16, 0), ch=(4, -24, 0), hd=(0, 26, 0), hip=(0, -0.12, 0.06), L=(-0.4, -0.2, 0.0))), (0.30, dict(ten=0.8)), (0.62, dict(SW, **REC, **feet(0)))], BLK, dict(cancel=0.16))
move("hit_front", [(0, SW), (0.06, dict(ch=(-24, 14, 0), hrot=(-10, 30, 0), hd=(-18, 0, 0), hip=(0, -0.10, -0.12), R=(0.44, -0.30, 0.06), L=(-0.46, -0.24, 0.10), rf=(0.18, 0, -0.42, 42), adv=-0.16)), (0.20, dict(ch=(10, 4, 0), hip=(0, -0.14, -0.06), ten=0.4)), (0.50, dict(SW, **REC, **feet(-0.18)))], SW, dict(cancel=0.24))
move("hit_heavy", [(0, SW), (0.08, dict(ch=(-34, 20, 6), hrot=(-20, 34, 0), hd=(-26, 0, 0), hip=(0, -0.08, -0.22), R=(0.55, -0.12, -0.02), L=(-0.55, -0.05, 0.05), lf=(-0.15, 0.16, 0.05, 0), rf=(0.20, 0, -0.55, 42), adv=-0.35)), (0.26, dict(ch=(26, 10, 0), hrot=(18, 20, 0), hip=(0, -0.34, -0.10), lf=(-0.18, 0, -0.35, -4), rf=(0.22, 0, -0.95, 42), adv=-0.75, R=(0.30, -0.5, 0.2), L=(-0.30, -0.5, 0.25))), (0.48, dict(ten=0.7)), (0.95, dict(SW, **REC, **feet(-0.80)))], SW, dict(cancel=0.6))

# ---- abilities
CAST = dict(R=(0.24, -0.36, 0.30), L=(-0.24, -0.36, 0.30), W=None)


def cast(name, wind, thrust, dur, k1, k2, ev=None, st=None): move(name, [(0, dict(st or CAST, **feet(0))), (wind, dict(k1, ten=0.7)), (thrust, k2), (thrust + 0.18, dict(ten=0.8)), (dur, dict(st or CAST, **REC, **feet(k2.get("adv", 0))))], st or CAST, dict(cast=thrust - 0.02, cancel=thrust + 0.16, whoosh=wind, **(ev or {})))


cast("cast_bolt", 0.20, 0.30, 0.78, dict(R=(0.34, -0.06, -0.14), L=(-0.14, -0.10, 0.44), hrot=(2, 40, 0), ch=(0, 28, 0), hd=(0, -58, 0)), dict(R=(0.06, 0.02, 0.64), L=(-0.36, -0.30, -0.06), hrot=(10, -16, 0), ch=(8, -22, 0), hd=(0, 26, 0), hip=(0, -0.16, 0.06), rf=(0.15, 0, 0.36, 8), adv=0.16, toe=(20, 0)))
cast("cast_sweep", 0.24, 0.40, 0.95, dict(R=(-0.30, -0.10, 0.34), L=(-0.40, -0.20, 0.10), hrot=(4, -40, 0), ch=(4, -36, 0), hd=(0, 56, 0), hip=(0, -0.14, 0)), dict(R=(0.60, 0.02, 0.26), L=(-0.30, -0.30, 0.10), hrot=(6, 36, 0), ch=(4, 32, 0), hd=(0, -44, 0), hip=(0, -0.18, 0.02)))
cast("cast_raise", 0.30, 0.46, 1.05, dict(R=(0.20, -0.46, 0.30), L=(-0.20, -0.46, 0.30), hip=(0, -0.28, 0), hrot=(14, 0, 0), ch=(20, 0, 0), hd=(-8, 0, 0)), dict(R=(0.34, 0.50, 0.10), L=(-0.34, 0.50, 0.10), hip=(0, 0.02, 0), hrot=(-8, 0, 0), ch=(-18, 0, 0), hd=(-18, 0, 0)))
cast("cast_ward", 0.18, 0.34, 0.85, dict(R=(-0.10, -0.04, 0.30), L=(0.10, -0.08, 0.32), hip=(0, -0.22, 0), hrot=(12, 0, 0), ch=(18, 0, 0), hd=(6, 0, 0)), dict(R=(0.52, -0.06, 0.22), L=(-0.52, -0.06, 0.22), hip=(0, -0.10, 0), hrot=(-4, 0, 0), ch=(-10, 0, 0), hd=(-6, 0, 0)))
cast("cast_slam", 0.34, 0.50, 1.20, dict(R=(0.18, 0.48, -0.02), L=(-0.18, 0.48, -0.02), hip=(0, 0.03, -0.04), hrot=(-10, 0, 0), ch=(-20, 0, 0), hd=(8, 0, 0)), dict(R=(0.12, -0.50, 0.42), L=(-0.12, -0.50, 0.42), hip=(0, -0.46, 0.02), hrot=(26, 0, 0), ch=(30, 0, 0), hd=(-24, 0, 0), lf=(-0.22, 0, 0.32, -8), rf=(0.24, 0, -0.24, 40)), dict(slam=0.50))
cast("cast_throw", 0.16, 0.27, 0.72, dict(R=(-0.24, 0.02, 0.30), L=(-0.34, -0.20, 0.14), hrot=(4, -34, 0), ch=(2, -34, 0), hd=(0, 52, 0)), dict(R=(0.56, 0.04, 0.38), L=(-0.30, -0.34, 0.0), hrot=(8, 30, 0), ch=(4, 26, 0), hd=(0, -40, 0), hip=(0, -0.16, 0.03)))
cast("cast_place", 0.20, 0.42, 0.95, dict(R=(0.20, -0.30, 0.34), hip=(0, -0.24, 0), hrot=(12, 6, 0), ch=(14, 0, 0)), dict(R=(0.12, -0.52, 0.52), L=(-0.24, -0.36, 0.20), hip=(0, -0.56, 0.0), hrot=(30, 0, 0), ch=(26, 0, 0), hd=(-14, 0, 0), lf=(-0.18, 0, 0.36, -4), rf=(0.18, 0, -0.32, 30), toe=(0, 40)))
move("roar", [(0, dict(SW, **feet(0))), (0.26, dict(R=(0.28, -0.34, 0.20), L=(-0.28, -0.34, 0.20), hip=(0, -0.26, 0), hrot=(18, 0, 0), ch=(26, 0, 0), hd=(6, 0, 0), ten=0.7)), (0.44, dict(R=(0.52, -0.30, -0.04), L=(-0.52, -0.30, -0.04), hip=(0, -0.10, 0.03), hrot=(-10, 0, 0), ch=(-24, 0, 0), hd=(-14, 0, 0), sh=(8, 8))), (0.95, dict(ten=0.8)), (1.30, dict(SW, **REC, sh=(0, 0), **feet(0)))], SW, dict(cast=0.42, cancel=0.85))
move("charge", [(0, dict(SW, hip=(0, -0.24, 0.06), hrot=(26, -30, 0), ch=(16, -26, 0), hd=(-22, 40, 0), R=(0.26, -0.34, -0.10), L=(-0.16, -0.20, 0.34), lf=(-0.13, 0, 0.36, 0), rf=(0.13, 0.10, -0.30, 0), W=(0.4, 0.3, -0.8), sh=(10, 0))), (0.16, dict(lf=(-0.13, 0, -0.05, 0), rf=(0.13, 0.22, 0.05, 0), hip=(0, -0.20, 0.06))), (0.30, dict(lf=(-0.13, 0.10, -0.30, 0), rf=(0.13, 0, 0.36, 0), hip=(0, -0.24, 0.06))), (0.46, dict(lf=(-0.13, 0.22, 0.05, 0), rf=(0.13, 0, -0.05, 0), hip=(0, -0.20, 0.06))), (0.60, dict(lf=(-0.13, 0, 0.36, 0), rf=(0.13, 0.10, -0.30, 0), hip=(0, -0.24, 0.06)))], SW, {}, loop=True)
move("hook", [(0, dict(SW, **feet(0))), (0.22, dict(L=(-0.46, 0.06, -0.30), WL=None, hrot=(0, -40, 0), ch=(0, -30, 0), hd=(0, 58, 0), hip=(0, -0.12, -0.04), ten=0.7)), (0.36, dict(L=(-0.06, 0.06, 0.66), hrot=(10, 20, 0), ch=(6, 26, 0), hd=(0, -36, 0), hip=(0, -0.18, 0.06))), (0.55, dict(ten=0.9)), (0.75, dict(L=(-0.34, -0.22, -0.16), hrot=(-4, -44, 0), ch=(-4, -30, 0), hd=(0, 60, 0), hip=(0, -0.24, -0.12))), (0.95, dict(ten=0.7)), (1.25, dict(SW, **REC, **feet(0)))], SW, dict(cast=0.35, pull=0.60, cancel=0.95, whoosh=0.26))
move("vanish", [(0, dict(SW, **feet(0))), (0.18, dict(R=(-0.20, -0.20, 0.24), W=(-0.7, 0.2, -0.6), E=(0.3, 0, 1), hip=(0, -0.40, 0), hrot=(24, -30, 0), ch=(26, -30, 0), hd=(-20, 40, 0), ten=0.8)), (0.30, dict(hip=(0, -0.42, 0.05))), (0.50, dict(SW, **REC, **feet(0)))], SW, dict(cast=0.20, cancel=0.3))

# ---- the gravedigger's own work
DG = dict(R=(0.16, -0.30, 0.34), W=(0.10, -0.86, 0.50), E=(0, 0.4, 0.9), two=-0.42, L=(-0.1, 0, 0.2))
move("dig", [(0, dict(DG, hip=(0, -0.10, 0), hrot=(12, 10, 0), ch=(14, 4, 0), hd=(6, -8, 0))), (0.42, dict(R=(0.14, -0.10, 0.32), W=(0.05, -0.95, 0.30), hip=(0, -0.02, -0.02), hrot=(4, 10, 0), ch=(4, 4, 0), rf=(0.12, 0.34, 0.22, 10), ten=0.6)), (0.62, dict(R=(0.14, -0.46, 0.40), W=(0.05, -0.94, 0.34), hip=(0, -0.20, 0.06), hrot=(24, 8, 0), ch=(24, 4, 0), rf=(0.12, 0.10, 0.30, 10))), (0.95, dict(R=(0.12, -0.52, 0.38), W=(0.05, -0.80, 0.60), hip=(0, -0.26, 0.02), rf=(0.17, 0, -0.10, 30), ten=0.5)), (1.25, dict(R=(0.10, -0.36, 0.50), W=(0.05, -0.30, 0.95), hip=(0, -0.24, -0.02), hrot=(20, 0, 0), ch=(20, -4, 0))), (1.55, dict(R=(-0.10, -0.12, 0.40), W=(-0.75, 0.10, 0.62), hip=(0, -0.10, 0), hrot=(6, -34, 0), ch=(8, -38, 0), hd=(6, 30, 0))), (1.80, dict(ten=0.6)), (2.30, dict(DG, hip=(0, -0.10, 0), hrot=(12, 10, 0), ch=(14, 4, 0), hd=(6, -8, 0), rf=G0["rf"]))], DG, dict(dig=0.62, toss=1.52), loop=True)
KN = dict(hip=(0.02, -0.56, -0.04), hrot=(10, 0, 0), ch=(14, 0, 0), hd=(16, 0, 0), lf=(-0.16, 0, 0.36, -4), rf=(0.15, 0, -0.34, 8), toe=(0, 52), R=(0.14, -0.40, 0.36), L=(-0.14, -0.34, 0.40), W=None)
move("kneel", [(0, dict(KN)), (1.5, dict(ch=(16, 0, 0), hip=(0.02, -0.565, -0.04))), (3.0, dict(KN))], KN, {}, loop=True)
# ---- Mother Tansy receives visitors: propped on her pillows, hands in her lap, knees a little up beneath the quilt. She faces the foot of the bed; the mattress is 0.74 above her origin.
PB = dict(hip=(0, -0.183, 0), hrot=(-34, 0, 0), ch=(8, 0, 0), hd=(3, 0, 0), lf=(-0.09, 0.74, 0.915, -4), rf=(0.09, 0.74, 0.905, 4), toe=(0, 0), R=(0.05, -0.33, 0.36), L=(-0.09, -0.30, 0.34), W=None, polR=(0.9, -0.5, -0.1), polL=(-0.9, -0.5, -0.1))
move("propped", [(0, dict(PB)), (1.9, dict(ch=(6.2, 0.6, 0), hd=(2, 1.5, 0), sh=(2, 2))), (4.4, dict(PB, sh=(0, 0)))], PB, {}, loop=True)
move("propped_talk", [(0, dict(PB)), (0.7, dict(R=(0.17, -0.20, 0.36), ch=(10, 2, 0), hd=(1, -3, 1))), (1.3, dict(R=(0.20, -0.17, 0.33))), (2.1, dict(R=(0.07, -0.30, 0.37), ch=(7, 0, 0), hd=(5, 1, 0))), (2.9, dict(L=(-0.17, -0.22, 0.34), hd=(1, 4, -2), ch=(9, -2, 0))), (3.7, dict(L=(-0.15, -0.24, 0.35))), (4.8, dict(PB))], PB, {}, loop=True)
HH = dict(PB, L=(-0.36, -0.17, 0.30), WL=(0.55, 0.05, 0.75, -0.15, 0.95, 0.2), ch=(9, -5, 0), hd=(1, -10, 3))   # somebody has got hold of her hand
move("propped_hand", [(0, dict(HH)), (1.8, dict(L=(-0.36, -0.155, 0.305), ch=(8, -5, 0))), (3.6, dict(HH))], HH, {}, loop=True)
move("propped_rest", [(0, dict(HH)), (0.9, dict(ch=(4, -4, 0), hd=(-2, -6, 4), sh=(5, 5))), (2.4, dict(ch=(13, -3, 3), hd=(20, -6, 12), sh=(-3, -3), L=(-0.30, -0.30, 0.26))), (3.3, dict(ch=(14, -3, 3), hd=(26, -6, 15), L=(-0.20, -0.36, 0.30))), (4.0, dict(hd=(25, -6, 15)))], HH, {})
# ---- by the fire. On a log (seat 0.40 high) with the elbows on the knees, and on the ground with the arms about the knees
SL = dict(hip=(0, -0.505, 0), hrot=(8, 0, 0), ch=(25, 0, 0), hd=(4, 0, 0), lf=(-0.17, 0, 0.40, -10), rf=(0.18, 0, 0.47, 12), toe=(0, 0), R=(0.055, -0.365, 0.265), L=(-0.045, -0.345, 0.29), W=None, polR=(0.95, -0.35, -0.25), polL=(-0.95, -0.35, -0.25))
move("sit_log", [(0, dict(SL)), (1.7, dict(ch=(23.2, 1, 0), hd=(2, 3, 0), sh=(1.5, 1.5))), (3.3, dict(ch=(25, 0, 0), hd=(5, 1, 1), sh=(0, 0), R=(0.05, -0.355, 0.275))), (4.8, dict(ch=(23.4, -1, 0), hd=(3, -4, 0), sh=(1.5, 1.5))), (6.4, dict(SL, sh=(0, 0)))], SL, {}, loop=True)
move("sit_log_talk", [(0, dict(SL)), (0.7, dict(R=(0.17, -0.25, 0.36), ch=(19, 3, 0), hd=(0, -3, 1))), (1.4, dict(R=(0.20, -0.23, 0.35), hd=(-1, -4, 0))), (2.3, dict(R=(0.07, -0.34, 0.29), ch=(23, 0, 0), hd=(2, 1, 0))), (3.1, dict(L=(-0.16, -0.27, 0.34), ch=(20, -3, 0), hd=(0, 4, -1))), (3.9, dict(L=(-0.14, -0.29, 0.34))), (5.2, dict(SL))], SL, {}, loop=True)
SGR = dict(hip=(0, -0.905, 0), hrot=(-14, 0, 0), ch=(30, 0, 0), hd=(7, 0, 0), lf=(-0.10, 0, 0.45, -6), rf=(0.11, 0, 0.41, 8), toe=(0, 0), R=(0.06, -0.235, 0.40), L=(-0.055, -0.215, 0.42), W=None, polR=(1.0, -0.25, 0.10), polL=(-1.0, -0.25, 0.10))
move("sit_ground", [(0, dict(SGR)), (1.8, dict(ch=(28.4, 1, 0), hd=(5, 3, 0), sh=(1.5, 1.5))), (3.5, dict(ch=(30, 0, 0), hd=(8, 0, 1), sh=(0, 0))), (5.0, dict(ch=(28.6, -1, 0), hd=(6, -4, 0), sh=(1.5, 1.5))), (6.6, dict(SGR, sh=(0, 0)))], SGR, {}, loop=True)
move("sit_ground_talk", [(0, dict(SGR)), (0.7, dict(R=(0.22, -0.14, 0.38), ch=(25, 3, 0), hd=(1, -3, 1))), (1.5, dict(R=(0.25, -0.11, 0.36), hd=(0, -4, 1))), (2.4, dict(R=(0.10, -0.21, 0.40), ch=(28, 0, 0), hd=(5, 1, 0))), (3.2, dict(R=(0.18, -0.17, 0.40), ch=(26, 2, 0), hd=(2, 3, -2))), (4.0, dict(R=(0.17, -0.18, 0.40))), (5.2, dict(SGR))], SGR, {}, loop=True)
# ---- the year wheel: Wren's knees give way, and Hollis holds her. He sits on his heels, she lies across his lap with her head on his right arm.
# In his frame her hips are 0.30 to his left and 0.28 in front of him, and she faces his left.
CR = dict(hip=(0, -0.735, -0.20), hrot=(9, 0, 0), ch=(18, 5, 3), hd=(23, 14, 6), lf=(-0.14, 0.02, -0.40, -8), rf=(0.14, 0.02, -0.42, 8), toe=(62, 64), R=(0.04, -0.33, 0.45), L=(-0.17, -0.35, 0.39), W=None, polR=(1.0, -0.45, 0.25), polL=(-1.0, -0.35, 0.0))
move("cradle", [(0, dict(CR)), (2.1, dict(ch=(19.5, 5, 3), hd=(25, 14, 7), sh=(1.5, 1.5))), (4.2, dict(CR, sh=(0, 0)))], CR, {}, loop=True)
OH = dict(CR, ch=(18, 0, 0), hd=(30, 4, 2), R=(0.19, -0.40, 0.33), L=(-0.19, -0.40, 0.33), WL=None, polR=(1.0, -0.4, -0.2), polL=(-1.0, -0.4, -0.2))   # the arms she lay in, open
move("open_hands", [(0, dict(CR)), (1.5, dict(CR, hd=(26, 13, 6))), (3.4, dict(OH, ch=(20, 2, 1), hd=(32, 6, 3))), (5.0, dict(OH, ch=(22, 0, 0), hd=(20, 0, 0), sh=(4, 4))), (7.5, dict(OH, ch=(24, 0, 0), hd=(28, 0, 0), sh=(0, 0)))], CR, {})
CD = dict(hip=(0, -0.873, 0), hrot=(-50, 0, 0), ch=(14, 0, 0), hd=(-24, -10, -5), lf=(-0.10, 0, 0.80, -10), rf=(0.11, 0, 0.66, 12), toe=(0, 0), R=(0.05, -0.10, 0.22), L=(-0.17, -0.26, 0.06), W=None, polR=(0.9, -0.5, -0.2), polL=(-0.9, -0.5, -0.4))
move("cradled", [(0, dict(CD)), (1.9, dict(ch=(12.4, 0, 0), hd=(-25, -9, -5), sh=(2, 2))), (4.2, dict(CD, sh=(0, 0)))], CD, {}, loop=True)
move("cradled_offer", [(0, dict(CD)), (1.1, dict(R=(0.14, 0.0, 0.42), ch=(20, 4, 0), hd=(-14, 6, 0), ten=0.7)), (3.2, dict(R=(0.15, -0.012, 0.43), hd=(-13, 8, 0))), (5.4, dict(R=(0.145, -0.02, 0.425), hd=(-14, 7, 0))), (7.0, dict(CD))], CD, {})
# ---- the queen on the floor beside her daughter's bed, one hand on the coverlet
BE = dict(CR, ch=(12, 0, 0), hd=(6, 10, 0), R=(0.20, -0.44, 0.24), L=(-0.24, -0.20, 0.42), polL=(-1.0, -0.5, -0.2))
move("bedside", [(0, dict(BE)), (2.0, dict(ch=(13.5, 0, 0), hd=(8, 8, 0), sh=(1.5, 1.5))), (4.4, dict(BE, sh=(0, 0)))], BE, {}, loop=True)
move("sink", [(0, dict(CAST, hrot=(0, 0, 0), ch=(2, 0, 0), hd=(0, 0, 0), hip=(0, -0.03, 0), lf=(-0.13, 0, 0.05, -8), rf=(0.13, 0, -0.03, 8), polR=(0.9, -0.6, -0.2))),
    (0.35, dict(R=(0.05, -0.13, 0.17), L=(-0.30, -0.34, 0.10), ch=(12, 4, 0), hd=(12, 0, 0), hrot=(3, 0, 0), hip=(0, -0.05, -0.02))),
    (0.95, dict(R=(0.04, -0.13, 0.17), L=(-0.32, -0.30, 0.16), ch=(16, 6, 2), hd=(18, 3, 2), hrot=(8, 0, 0), hip=(0.02, -0.17, -0.03), rf=(0.14, 0.02, -0.16, 10))),
    (1.45, dict(L=(-0.28, -0.40, 0.18), ch=(14, 3, 0), hd=(16, 0, 0), hrot=(8, 0, 0), hip=(0.01, -0.505, -0.03), lf=(-0.14, 0.02, -0.41, -6), rf=(0.14, 0.02, -0.43, 8), toe=(62, 66))),
    (1.62, dict(hip=(0, -0.495, -0.03))),
    (2.15, dict(R=(0.04, -0.15, 0.18), L=(-0.24, -0.44, 0.20), ch=(20, 0, 2), hd=(14, 0, 3), hrot=(8, 0, 0), hip=(0, -0.725, -0.17), toe=(62, 64))),
    (3.2, dict(ch=(17, 0, 2), hd=(10, 0, 3))), (4.4, dict(ch=(20, 0, 2), hd=(13, 0, 3))), (6.0, dict(ch=(21, 0, 3), hd=(16, 0, 4)))], CAST, {})
# A tall friend bends down to take an old hand, the other arm behind his back
BH = dict(hip=(0, -0.08, -0.05), hrot=(22, 0, 0), ch=(24, 4, 0), hd=(30, 0, 0), lf=(-0.12, 0, 0.10, -6), rf=(0.13, 0, -0.10, 10), R=(0.02, -0.30, 0.285), L=(-0.20, -0.34, -0.16), W=None)
move("hand_hold", [(0, dict(BH)), (1.9, dict(R=(0.02, -0.29, 0.288), ch=(23, 4, 0))), (3.8, dict(BH))], BH, {}, loop=True)
move("kneel_down", [(0, dict(CAST, **REC, lf=(-0.13, 0, 0.05, -6), rf=(0.13, 0, -0.03, 8))), (0.5, dict(hip=(0.01, -0.30, -0.02), hrot=(14, 0, 0), ch=(12, 0, 0), lf=(-0.15, 0.04, 0.32, -4), rf=(0.15, 0, -0.2, 8), toe=(0, 30))), (1.0, dict(KN))], CAST, {})
move("kneel_fall", [(0, dict(CAST, hrot=(0, 0, 0), ch=(2, 0, 0), hd=(0, 0, 0), hip=(0, -0.03, 0), lf=(-0.13, 0, 0.05, -8), rf=(0.13, 0, -0.03, 8))),
    (0.20, dict(R=(0.42, -0.22, 0.02), L=(-0.40, -0.12, 0.10), ch=(-16, 10, 0), hd=(-18, 0, 0), hrot=(-4, 6, 0), hip=(0, -0.07, -0.09), rf=(0.14, 0.03, -0.20, 12))),
    (0.50, dict(R=(0.30, -0.40, 0.16), L=(-0.28, -0.34, 0.20), ch=(16, -4, 0), hd=(20, 0, 0), hrot=(10, 0, 0), hip=(0, -0.28, -0.06), lf=(-0.14, 0, 0.04, -6), rf=(0.15, 0, -0.36, 8), toe=(8, 38))),
    (0.86, dict(R=(0.25, -0.56, 0.10), L=(-0.25, -0.56, 0.10), ch=(18, 0, 0), hd=(26, 0, 0), hrot=(6, 0, 0), hip=(0, -0.505, -0.02), lf=(-0.15, 0.02, -0.40, -4), rf=(0.15, 0.02, -0.44, 6), toe=(62, 66))),
    (1.02, dict(hip=(0, -0.49, -0.02), ch=(14, 0, 0), hd=(20, 0, 0))),
    (1.42, dict(R=(0.23, -0.57, 0.08), L=(-0.23, -0.57, 0.08), hip=(0.01, -0.50, 0.01), ch=(24, 3, 3), hd=(36, 4, 4), hrot=(8, 0, 2))),
    (1.72, dict(R=(0.30, -0.44, 0.12), L=(-0.28, -0.40, 0.18), hip=(0.01, -0.60, 0.20), hrot=(46, 2, 2), ch=(16, 2, 0), hd=(14, 10, 0), toe=(74, 76))),
    (1.96, dict(R=(0.44, -0.05, -0.06), L=(-0.36, -0.05, 0.24), hip=(0.01, -0.895, 0.44), hrot=(87, 2, 0), ch=(3, 2, 0), hd=(-8, 52, 0), lf=(-0.15, 0.07, -0.72, -10), rf=(0.16, 0.07, -0.74, 12), toe=(160, 160))),
    (2.08, dict(hip=(0.01, -0.875, 0.44), hrot=(85, 2, 0))),
    (2.24, dict(hip=(0.01, -0.90, 0.44), hrot=(88, 2, 0), R=(0.45, -0.06, -0.06), L=(-0.37, -0.06, 0.24), ten=0.9)), (2.60, dict(ten=1.0))], CAST, {})
move("receive", [(0, dict(CAST, hrot=(0, 0, 0), ch=(2, 0, 0), hd=(0, 0, 0), hip=(0, -0.03, 0), lf=(-0.12, 0, 0.02, -8), rf=(0.12, 0, -0.02, 8))), (0.6, dict(R=(0.16, -0.16, 0.50), L=(-0.16, -0.16, 0.50), hd=(16, 0, 0), ch=(8, 0, 0), ten=0.8)), (1.6, dict(R=(0.16, -0.17, 0.50), L=(-0.16, -0.17, 0.50))), (2.2, dict(CAST, ch=(2, 0, 0), hd=(0, 0, 0)))], CAST, {})
move("offer", [(0, dict(CAST, hrot=(0, 0, 0), ch=(2, 0, 0), hd=(0, 0, 0), hip=(0, -0.03, 0), lf=(-0.12, 0, 0.02, -8), rf=(0.12, 0, -0.02, 8))), (0.7, dict(R=(0.10, -0.12, 0.56), hd=(10, 0, 0), ch=(8, -8, 0), ten=0.8)), (1.9, dict(R=(0.10, -0.13, 0.56))), (2.5, dict(CAST, ch=(2, 0, 0), hd=(0, 0, 0)))], CAST, {})
# ---- a book open on the left palm, the pen in the right hand
WR = dict(CAST, hrot=(0, 0, 0), ch=(5, 0, 0), hd=(20, 3, 0), hip=(0, -0.03, 0), lf=(-0.11, 0, 0.03, -8), rf=(0.12, 0, -0.03, 10), toe=(0, 0), L=(-0.055, -0.27, 0.31), WL=(-0.10, 0.34, 0.94, 0.98, 0.05, 0.10), R=(0.045, -0.155, 0.345), W=(0.30, 0.80, -0.42), E=(-0.6, 0.3, 0.5), polL=(-1.0, -0.5, -0.2), polR=(1.0, -0.5, -0.2))
move("write", [(0, dict(WR))] + [(0.3 + 0.13 * i, dict(R=(0.045 + 0.0052 * i, -0.155 + 0.004 * (i % 2), 0.345 + 0.009 * (i % 2)), hd=(20, 3 + 0.25 * i, 0))) for i in range(15)] + [(2.45, dict(R=(0.10, -0.115, 0.33), hd=(17, 5, 0), sh=(1.5, 1.5))), (3.1, dict(R=(0.10, -0.110, 0.33), hd=(16, 4, 1))), (3.8, dict(WR, sh=(0, 0)))], WR, {}, loop=True)
move("cough", [(0, dict(CAST, hrot=(0, 0, 0), ch=(4, 0, 0), hd=(4, 0, 0), hip=(0, -0.03, 0), lf=(-0.12, 0, 0.02, -8), rf=(0.12, 0, -0.02, 8)))] + [(0.25 + 0.17 * i, dict(R=(0.02, 0.02 - 0.03 * (i % 2), 0.20), L=(-0.10, -0.30, 0.18), ch=(16 + 10 * (i % 2), 6, 0), hd=(20 + 8 * (i % 2), 6, 0), hip=(0, -0.06 - 0.02 * (i % 2), 0))) for i in range(7)] + [(1.75, dict(CAST, ch=(4, 0, 0), hd=(4, 0, 0), hip=(0, -0.03, 0)))], CAST, {})
move("stab", [(0, dict(SW, **feet(0))), (0.30, dict(R=(0.32, -0.20, -0.10), W=(-0.1, 0.06, 1), E=(0, -1, 0), hrot=(4, 40, 0), ch=(2, 26, 0), hd=(0, -54, 0), ten=0.8)), (0.42, dict(R=(0.06, -0.14, 0.60), hrot=(12, -22, 0), ch=(8, -20, 0), hd=(0, 34, 0), hip=(0, -0.16, 0.08), rf=(0.14, 0, 0.60, 6), toe=(26, 0), adv=0.40)), (1.9, dict(ten=0.9)), (2.4, dict(SW, **REC, **feet(0.4)))], SW, dict(hit=[0.36, 0.46]))
# ---- a weary captain at his post: the sword stands point down before him, both palms on the pommel
SRE = dict(hip=(0, -0.022, -0.015), hrot=(1, 0, 0), ch=(7, 0, 0), hd=(13, 0, 0), lf=(-0.165, 0, 0.03, -17), rf=(0.165, 0, 0.0, 17), toe=(0, 0), sh=(0, 0), R=(0.006, -0.405, 0.315), L=(-0.004, -0.378, 0.322), W=(-0.90, 0.0, 0.43), E=(0.42, -0.05, 0.90), WL=(0.90, 0.0, 0.43, -0.42, -0.05, 0.90), two=None, polR=(0.95, -0.62, -0.30), polL=(-0.95, -0.62, -0.30))
move("sword_rest", [(0, dict(SRE)), (2.3, dict(ch=(5.2, 1, 0), hd=(10.5, 3, 0), sh=(2.2, 2.2), hip=(0.012, -0.020, -0.015))), (4.8, dict(SRE, sh=(0, 0))), (7.0, dict(ch=(5.6, -1, 0), hd=(12, -4, 0), sh=(2.0, 2.0), hip=(-0.012, -0.020, -0.015))), (9.6, dict(SRE, sh=(0, 0)))], SRE, {}, loop=True)
move("salute", [(0, dict(SW, hrot=(0, 0, 0), ch=(0, 0, 0), hd=(0, 0, 0), hip=(0, -0.03, 0), lf=(-0.11, 0, 0.02, -8), rf=(0.11, 0, -0.02, 8))), (0.55, dict(R=(0.04, -0.10, 0.28), W=(0, 1, 0.02), E=(0.2, 0, 1), ten=0.9)), (1.25, dict(R=(0.04, -0.09, 0.28))), (1.55, dict(R=(0.42, -0.34, 0.30), W=(0.45, -0.55, 0.70), E=(0.5, 0.5, 0.5), ten=0.6)), (2.2, dict(SW, **REC, **feet(0)))], SW, {})

# ---- weapon stances, breathing
for nm, st in (("sword", SW), ("great", GS), ("sickle", SK), ("bow", BW), ("staff", ST), ("ring", RG), ("scythe", SC)):
    up = {k: (st[k][0], st[k][1] + 0.012, st[k][2]) for k in ("R", "L")}; move(nm + "_idle", [(0, dict(st)), (1.2, dict(up, ch=(4, -6, 0), hip=(0, -0.092, -0.02))), (2.4, dict(st, ch=G0["ch"], hip=G0["hip"]))], st, {}, loop=True)


if __name__ == "__main__":
    import sys
    from retarget import *
    from PIL import Image, ImageDraw
    t = Target(sys.argv[1]); sol = Solver(t); names = [n for n in MOVES if any(n.startswith(p) for p in sys.argv[3].split(","))] if len(sys.argv) > 3 else list(MOVES); cols, cell = 9, 200; im = Image.new("RGB", (cols * cell, len(names) * cell), (24, 26, 32)); d = ImageDraw.Draw(im); links = [(b, PAR[b]) for b in BODY if b != "pelvis"]
    for r, nm in enumerate(names):
        m = MOVES[nm]; c = animate(sol, m["keys"], m["base"], m["fps"]); P = t.fk(c["G"], c["hip"] + t.hip); n = len(c["hip"])
        for k in range(cols):
            f = int(round(k / (cols - 1) * (n - 1))); a = 0.75; ox, oy = k * cell + cell * 0.45, (r + 1) * cell - 20; sc = cell / 2.75; z0 = c["root"][f][2]; pr = lambda v: (ox + (-v[0] * np.cos(a) + (v[2] + z0 * 0.6) * np.sin(a)) * sc, oy - v[1] * sc - (v[0] * np.sin(a) + v[2] * np.cos(a)) * sc * -0.12)
            for b, p in links: col = (255, 170, 90) if b.endswith("_l") else (110, 190, 255) if b.endswith("_r") else (235, 235, 235); d.line([pr(P[b][f]), pr(P[p][f])], fill=col, width=3)
            for s in "lr":
                H = c["G"]["hand_" + s][f] @ t.R["hand_" + s].T @ sol.B[s]; q = P["hand_" + s][f]; d.line([pr(q), pr(q + H[:, 0] * 0.1)], fill=(255, 255, 120), width=2)
                if (s == "r" and m["base"]["W"] is not None) or (s == "l" and m["base"]["WL"] is not None): W = np.cos(0.45) * H[:, 1] + np.sin(0.45) * H[:, 0]; g = q + H[:, 0] * 0.085; d.line([pr(g - W * (0.4 if m["base"]["two"] else 0.08)), pr(g + W * (1.0 if m["base"]["two"] else 0.75))], fill=(255, 90, 110), width=3)
            h = P["head"][f] + c["G"]["head"][f] @ t.R["head"].T @ np.array([0, 0.10, 0.0]); x, y = pr(h); d.ellipse([x - 7, y - 9, x + 7, y + 9], outline=(235, 235, 235)); nz = pr(h + c["G"]["head"][f] @ t.R["head"].T @ np.array([0, 0, 0.14])); d.line([(x, y), nz], fill=(235, 235, 235)); d.text((k * cell + 6, r * cell + 18), f"{f / c['fps']:.2f}", fill=(120, 124, 134))
        d.text((6, r * cell + 4), nm, fill=(180, 220, 180))
    im.save(sys.argv[2], quality=88); print("ok", len(names))
