"""Landmarks: the Hollow Oak and the other things that can be seen from a mile away.
Usage: great.py [name ...]"""
import sys
from build import *
from carve import *
import bake
from props import ST, SD, SL, WD, WM, WL, IR, GD, BZ, AM, MO, EARTH, FW, cs, lantern, finial, filigree
ALL = {}
def model(f): ALL[f.__name__.replace("__", "/")] = f; return f

def leaves(m, mat, src, spots, seed=0, keep=1.0):
    """Clumps of leaf cards lifted from a kit tree and hung on branch ends. spots: (centre, scale). Goes on its own node so nobody bumps into it."""
    p = next(q for q in bake.read(f"{ROOT}/assets/kits/nature/{src}.glb") if q["mat"].startswith("Leaves")); V, N, U, C = p["P"].astype(float), p["N"].astype(float), p["UV"].astype(float), p["C"]; I = np.asarray(p["I"]).reshape(-1, 3); r = np.random.default_rng(seed); mid = V.mean(0); all_ = np.array([c for c, _ in spots]); heart = all_.mean(0)
    for c, k in spots:
        R = euler(r.uniform(-25, 25), r.random() * 360, r.uniform(-25, 25)) * k; T = I
        if keep < 1: q = r.random(len(I) // 2) < keep; T = I[np.repeat(q, 2)[: len(I)]]
        f = T.reshape(-1); P = (V[f] - mid) * [1, 0.8, 1] @ R.T + c; n = unit((P - c) * 0.6 + (P - heart) * [1, 1.3, 1] * 0.35 + V3(0, k * 1.2, 0)); d = np.linalg.norm((P - c) / (k * 6.0), axis=1); col = np.stack([np.clip(0.35 + 0.65 * d + 0.25 * (P[:, 1] - c[1]) / (k * 5), 0, 1), np.clip(P[:, 1] / 40, 0, 1), np.clip(d, 0, 1), np.ones(len(P))], 1); m.d.setdefault(mat, []).append((P, n, U[f], col))
    return m

@model
def great__hollow_oak():
    """Forty metres of oak with a door between its roots. The door stands at z = +21.5."""
    r = np.random.default_rng(5); f = Field((-30, -4, -28), (30, 34, 30), 0.32); f.path([(0, -3, 0), (0.4, 4, -0.3), (0.8, 10, -0.6), (0.2, 16, 0.3), (-0.6, 21, 0.4)], [8.6, 6.9, 5.6, 5.2, 4.6], 2.0)
    for i in range(15):
        a = i * TAU / 15 + r.uniform(-0.12, 0.12)
        if abs((a - math.pi / 2 + math.pi) % TAU - math.pi) < 0.2: continue
        c, s = math.cos(a), math.sin(a); L = r.uniform(17, 25); w = r.uniform(-3, 3); P = curve([(c * 4.2, r.uniform(6, 10), s * 4.2), (c * 7.6, 3.4, s * 7.6), (c * L * 0.55 - s * w, 1.5, s * L * 0.55 + c * w), (c * L * 0.8 + s * w, 0.3, s * L * 0.8 - c * w), (c * L, -1.8, s * L)], 16); f.path(P, [1.5, 2.0, 1.35, 0.8, 0.25], 1.3)
        if r.random() < 0.7: b = P[9]; e = b + V3(c * 5 - s * 4 * r.choice((-1, 1)), -1.8, s * 5 + c * 4 * r.choice((-1, 1))); f.path(curve([b, (b + e) / 2 + V3(0, 0.7, 0), e], 8), [0.8, 0.5, 0.15], 0.7)
    f.path([(0, 1.0, 5), (0, 1.2, 12), (0, 1.3, 19.6)], [6.2, 4.6, 3.9], 1.5, 1.15)
    for s in (-1, 1): f.path(curve([(s * 5.5, 7.5, 4), (s * 5.6, 5.2, 10), (s * 4.2, 4.3, 16), (s * 3.1, 3.4, 20.6), (s * 3.6, 0.8, 22.6), (s * 5.2, -1.5, 25)], 18), [1.6, 1.4, 1.1, 0.85, 0.7, 0.3], 0.9); f.path(curve([(s * 2.0, 8.4, 5), (s * 1.4, 6.1, 12), (s * 0.9, 5.0, 18), (s * 1.6, 4.4, 21.3), (s * 2.9, 2.5, 22.0)], 16), [1.2, 0.9, 0.6, 0.5, 0.3], 0.6)
    f.box((0, 1.6, 23.2), (2.0, 2.9, 2.0), k=0.35, cut=True); f.ball((3.6, 8.5, 4.6), (1.5, 2.6, 2.2), (20, 30, 0), 0.8, cut=True); f.ball((-4.2, 13.5, 2.6), (1.3, 1.9, 1.7), (0, 20, 10), 0.8, cut=True)
    tips = []
    for i in range(11):
        a = i * TAU / 11 + r.uniform(-0.2, 0.2); c, s = math.cos(a), math.sin(a); y = r.uniform(12, 20); L = r.uniform(12, 18) * (1.15 - (y - 12) / 26); up = r.uniform(5, 10); P = curve([(c * 2.4, y, s * 2.4), (c * L * 0.35, y + up * 0.22, s * L * 0.35), (c * L * 0.7 - s * 1.5, y + up * 0.65, s * L * 0.7 + c * 1.5), (c * L, y + up, s * L)], 14); f.path(P, [2.1, 1.4, 0.85, 0.35], 1.1); tips += [(P[13], 1.25), (P[10], 1.0)]
        for k in range(2): b = P[7 + 2 * k]; q = a + r.choice((-1, 1)) * r.uniform(0.5, 1.0); e = b + V3(math.cos(q) * 6.0, r.uniform(1.5, 5), math.sin(q) * 6.0); f.path(curve([b, (b + e) / 2 + V3(0, -0.4, 0), e], 9), [0.62, 0.4, 0.16], 0.5); tips.append((e, 1.05))
    for i in range(6): a = i * TAU / 6 + 0.4; P = curve([(0, 19, 0), (math.cos(a) * 2.5, 24, math.sin(a) * 2.5), (math.cos(a) * 6.5, 31, math.sin(a) * 6.5)], 10); f.path(P, [2.6, 1.3, 0.4], 0.9); tips += [(P[9] + V3(0, 1.5, 0), 1.3)]
    f.noise(0.55, 1.35, 3, ridge=True, stretch=(1, 0.22, 1), seed=2); f.noise(0.35, 0.5, 2, seed=4); V, F = f.mesh(46000); m = M(80); t = grain(V, None, 0.8, 3); n = smooth_n(V, F); m.add("wood:5e4532:bumpy=1.6,moss=0.9,scale=0.35", V, F, edge=np.clip(0.25 + n[:, 1] * 0.3, 0, 1), tone=t, crease=60); g = Field((-30, -4, -28), (30, 34, 30), 1.2)
    V2, F2 = f.mesh(5200); m.colm = [(V2, F2)]
    # knots, brackets and old offerings
    for i in range(26): a = r.random() * TAU; y = r.uniform(1.5, 14); d = 9.5; c, s = math.cos(a), math.sin(a)
    for i in range(34):
        a = r.random() * TAU; y = r.uniform(0.8, 11); c, s = math.cos(a), math.sin(a); d = 14.0
        while d > 3 and f.at((c * d, y, s * d)) > 0: d -= 0.15
        if d < 13.5: k = r.uniform(0.35, 0.9); m.push((c * (d + 0.05), y, s * (d + 0.05)), (0, 90 - math.degrees(a), 0)); m.lathe("leaf:d8a25a:rough=0.8", [(0, 0.10 * k), (0.35 * k, 0.07 * k), (0.62 * k, -0.02 * k), (0.4 * k, -0.08 * k), (0, -0.14 * k)], n=14, wob=0.08); m.pop()
    for s in (-1, 1): lantern(m, (s * 2.6, 2.9, 22.7), 1.5)
    for i, x in enumerate((-2.0, -1.4, 1.5, 2.1)): m.push((x, 0.0, 23.4 + 0.3 * (i % 2)), (0, i * 40, 0)); m.lathe("linen:efe6cf", [(0, 0), (0.06, 0), (0.05, 0.22 + 0.06 * i), (0, 0.23 + 0.06 * i)], n=8); m.crystal("glow:ffc070:glow=6", 0.09, 0.02, (0, 0.24 + 0.06 * i, 0)); m.pop()
    L = M(81); L.ao_min = 1.0; spots = tips + [(V3(math.cos(a) * d, y, math.sin(a) * d), 1.1) for a, d, y in [(r.random() * TAU, r.uniform(2, 11), r.uniform(25, 34)) for _ in range(14)]]; leaves(L, "LeavesGreat", "TwistedTree_3", spots, 3, 0.62); m.hits = []; return {"hollow_oak": m, "leaves_nc": L}

if __name__ == "__main__":
    t = 0
    for k, f in ALL.items():
        if len(sys.argv) > 1 and not any(a in k for a in sys.argv[1:]): continue
        o = f(); o, ex = o if isinstance(o, tuple) else (o, None); t += save(k, o, extras=ex)
    print("total", t)
