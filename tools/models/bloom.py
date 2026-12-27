"""Landmarks of the Overbloom: spring with nobody to tell it when.
Usage: bloom.py [name ...]"""
import sys
from build import *
from carve import *
from depths import petal, cap
from great import leaves
ALL = {}
def model(f): ALL[f.__name__.replace("__", "/", 1)] = f; return f
ST, ST2, LF = "leaf:5f8a34:sway=0,scale=0.7,bumpy=0.6", "leaf:77a040:sway=0,scale=0.7,bumpy=0.6", "leaf:4f7c30:sway=0,scale=0.5,bumpy=0.7"
BK, SG = "wood:5a4a34:moss=0.9,bumpy=1.4", "stone:a8a890:moss=0.9"

def stalk(m, P, r0, r1, mat=ST, n=9, thorns=0, seed=0):
    """A stem with a slight wander, ribs, and thorns if it is that kind of flower."""
    C = curve(P, 22); m.tube(mat, C, np.linspace(r0, r1, 22) * (1 + 0.06 * np.sin(np.arange(22) * 1.7 + seed)), n, wob=0.10, seed=seed); q = np.random.default_rng(seed)
    for i in range(thorns): k = q.integers(3, 19); a = q.random() * TAU; d = V3(math.cos(a), 0.15, math.sin(a)); R = np.interp(k, [0, 21], [r0, r1]); m.tube("wood:7a3a4a:moss=0", [C[k] + d * R * 0.8, C[k] + d * (R * 1.2 + 0.12) + V3(0, 0.10, 0)], [0.07, 0.004], 5)
    return C
def blade(m, at, L, W, yaw, bend=70, mat=LF): petal(m, mat, L, W, bend, yaw, at, 0.30, 0.18, "leaf:8ab454:sway=0", 0.45)
def head(m, at, tilt, yaw, fn): m.push(at, (tilt, 0, 0) if yaw is None else (0, yaw, 0)); m.push((0, 0, 0), (tilt if yaw is not None else 0, 0, 0)); fn(); m.pop(); m.pop()

@model
def bloom__lily():
    """Eleven metres of lily."""
    m = M(1); C = stalk(m, [(0, -0.6, 0), (0.3, 3.4, 0.1), (-0.1, 7.2, 0.5), (0.1, 9.8, 1.7)], 0.36, 0.20, thorns=0, seed=1); [blade(m, (0, 0.05 + 0.4 * i, 0), 4.6 - 0.5 * i, 1.35, i * 137 + 20, 62 + i * 6) for i in range(4)]; blade(m, C[11], 2.4, 0.7, 200, 60)
    def f():
        m.lathe(ST2, [(0.2, -0.3), (0.42, 0.0), (0.62, 0.4), (0.4, 0.5)], n=12)
        for i in range(6): petal(m, "leaf:%s:rough=0.45,glow=0.06,sway=0" % ("e8709c" if i % 2 else "f090b4"), 3.7, 1.55, 82 if i % 2 else 74, i * 60, (0, 0.25, 0), 0.42, 0.40, "leaf:ffd0dc:glow=0.12,sway=0", 0.35)
        for i in range(7): a = i * TAU / 7; P = curve([(0, 0.4, 0), (math.cos(a) * 0.35, 1.7, math.sin(a) * 0.35), (math.cos(a) * 0.95, 2.6, math.sin(a) * 0.95)], 8); m.tube("leaf:f4e8a0:glow=0.15,sway=0", P, [0.045, 0.03], 5); m.rock("glow:ffc850:glow=1.2", (0.16, 0.10, 0.30), P[-1], (0, -math.degrees(a), 0), seed=i, n=4)
    head(m, C[-1], 38, None, f); m.hit((0.8, 9, 0.8), base=True); return m
@model
def bloom__daisy():
    """A daisy that would like to be a tree."""
    m = M(2); C = stalk(m, [(0, -0.6, 0), (-0.3, 2.6, 0.2), (0.2, 5.6, 0.1), (0, 7.8, 1.0)], 0.30, 0.17, ST2, seed=2); [blade(m, (0, 0.1, 0), 3.2, 1.3, i * 95, 74) for i in range(4)]
    def f():
        m.lathe(ST2, [(0.15, -0.4), (0.9, -0.1), (1.15, 0.1), (0.9, 0.2)], n=18)
        for i in range(17): petal(m, "leaf:%s:rough=0.6,sway=0" % ("fff2ec" if i % 3 else "ffd8e2"), 2.7 + 0.2 * math.sin(i * 2.3), 0.86, 86 + 6 * math.sin(i * 3.1), i * 360 / 17, (0, 0.12, 0), 0.12, 1.18, None, 0.1)
        m.lathe("leaf:f0b838:bumpy=1.4,scale=2.2,glow=0.08,sway=0", [(1.18, 0.12), (1.12, 0.36), (0.7, 0.62), (0, 0.72)], n=22, wob=0.03); q = np.random.default_rng(2)
        for i in range(60): d = 1.08 * math.sqrt((i + 0.5) / 60); a = i * 2.39996; m.rock("leaf:%s:sway=0" % ("d88a28" if d > 0.6 else "f4d060"), (0.12, 0.10, 0.12), (math.cos(a) * d, 0.72 - 0.42 * d * d, math.sin(a) * d), seed=i % 7, n=3, facet=False)
    head(m, C[-1], 46, None, f); m.hit((0.7, 7, 0.7), base=True); return m
@model
def bloom__poppy():
    m = M(3); C = stalk(m, [(0, -0.5, 0), (0.4, 2.2, -0.2), (0.0, 4.4, 0.1), (0.1, 6.0, 0.4)], 0.22, 0.13, seed=3); [blade(m, (0, 0.05, 0), 2.6, 0.7, i * 72 + 10, 66) for i in range(5)]
    def f():
        for i in range(4): petal(m, "leaf:%s:rough=0.5,glow=0.05,sway=0" % ("d8385a" if i % 2 else "e65070"), 2.5, 3.1, 40 if i % 2 else 58, i * 90, (0, 0, 0), 0.55, 0.35, None, 0.0)
        m.lathe("leaf:3a2a40:sway=0", [(0, 0.05), (0.55, 0.12), (0.42, 0.5), (0.5, 0.62), (0, 0.66)], n=12); [m.rock("leaf:2a1c30:sway=0", (0.10, 0.2, 0.10), (math.cos(a) * 0.62, 0.78, math.sin(a) * 0.62), seed=2, n=3, facet=False) for a in np.arange(14) * TAU / 14]
    head(m, C[-1], 24, None, f); m.hit((0.5, 5, 0.5), base=True); return m
@model
def bloom__foxglove():
    """A tower of bells, each with a light left on."""
    m = M(4); C = stalk(m, [(0, -0.6, 0), (0.2, 4, 0.1), (-0.1, 9, 0.2), (0.3, 14.6, 0.5)], 0.40, 0.06, ST2, seed=4); [blade(m, (0, 0.05 + 0.3 * i, 0), 4.0 - 0.3 * i, 1.6, i * 100, 70) for i in range(5)]; q = np.random.default_rng(4)
    for i in range(24):
        t = 0.36 + 0.60 * i / 24; k = min(int(t * 21), 20); a = i * 2.39996; s = (1.35 - 1.05 * (t - 0.36) / 0.6) * q.uniform(0.9, 1.1); p = C[k] + (C[k + 1] - C[k]) * (t * 21 - k); col = ("b070d0", "c884dc", "d89ae0")[i % 3]
        m.push(p, (0, -math.degrees(a) + 90, 0)); m.push((0, 0.0, 0.16 * s), (118, 0, 0)); m.lathe("leaf:%s:rough=0.5,glow=0.08,sway=0" % col, [(0.03, -0.05), (0.16 * s, 0.06 * s), (0.30 * s, 0.34 * s), (0.34 * s, 0.85 * s), (0.50 * s, 1.18 * s), (0.62 * s, 1.24 * s)], n=11, wob=0.04, flute=0); m.lathe("glow:ffe0f0:glow=0.9", [(0.0, 0.62 * s), (0.27 * s, 0.70 * s)], n=9); m.pop(); m.pop()
    m.hit((0.9, 10, 0.9), base=True); return m
@model
def bloom__bell():
    """What lights the paths here. It minds being picked."""
    m = M(5); q = np.random.default_rng(5)
    for i, (x, y, z, s) in enumerate(((0.9, 2.5, 0.2, 1.0), (-0.7, 1.9, 0.5, 0.8), (0.1, 1.4, -0.8, 0.66))):
        C = curve([(0, -0.1, 0), (x * 0.1, y * 0.75, z * 0.1), (x * 0.55, y * 1.18, z * 0.55), (x, y, z)], 14); m.tube(ST, C, [0.07 * s, 0.025], 7); m.push((x, y + 0.02, z), (180, 0, 0)); m.lathe("leaf:9ad8d0:glow=0.3,rough=0.4,sway=0", [(0.03, -0.02), (0.13 * s, 0.05 * s), (0.22 * s, 0.24 * s), (0.25 * s, 0.46 * s), (0.36 * s, 0.62 * s)], n=12, wob=0.05); m.lathe("glow:d8fff0:glow=2.6", [(0, 0.20 * s), (0.10 * s, 0.32 * s), (0.08 * s, 0.50 * s), (0, 0.56 * s)], n=8); m.pop()
    [blade(m, (0, 0.02, 0), 1.0, 0.36, i * 72, 74) for i in range(5)]; m.hit((0.3, 2, 0.3), base=True); return m
@model
def bloom__pitcher():
    """It is patient. It has a lid."""
    m = M(6); m.lathe("leaf:8aa84a:sway=0,scale=0.5", [(0.35, -0.2), (0.7, 0.3), (1.15, 1.1), (1.2, 1.9), (0.86, 2.9), (0.74, 3.5), (0.98, 3.95)], n=22, wob=0.05, flute=0); m.lathe("leaf:b83a5a:sway=0,rough=0.3", [(0.98, 3.95), (1.20, 4.02), (1.14, 4.16), (0.92, 4.08), (0.70, 3.6)], n=22, wob=0.05); m.lathe("glow:e8ff90:glow=0.5", [(0, 3.0), (0.78, 3.05)], n=16)
    for i in range(9): a = i * TAU / 9; m.tube("leaf:a83c58:sway=0", curve([(math.cos(a) * 0.62, 0.5, math.sin(a) * 0.62), (math.cos(a) * 1.18, 1.5, math.sin(a) * 1.18), (math.cos(a) * 0.86, 2.9, math.sin(a) * 0.86), (math.cos(a) * 0.9, 3.7, math.sin(a) * 0.9)], 10), [0.05, 0.02], 5)
    petal(m, "leaf:c85070:sway=0,rough=0.35", 2.5, 2.1, 58, 0, (0, 3.9, -0.95), 0.25, -0.1, "leaf:8aa84a:sway=0", 0.1); [blade(m, (0, 0, 0), 2.6, 0.9, i * 60 + 30, 76) for i in range(6)]; [m.tube(ST, curve([(0.5 * s, 0.1, 0.2), (1.6 * s, 0.7, 0.8), (2.2 * s, 0.1, 1.8), (2.6 * s, 0.4, 2.1)], 12), [0.08, 0.03], 6) for s in (-1, 1)]; m.hit((1.9, 4, 1.9), base=True); return m
@model
def bloom__fern():
    m = M(7); q = np.random.default_rng(7)
    for i in range(10):
        L = q.uniform(3.6, 5.2); y = q.uniform(2.2, 3.4); a = i * 36 + q.uniform(-9, 9); m.push((0, 0, 0), (0, a, 0)); C = curve([(0, -0.1, 0.1), (0, y * 0.75, L * 0.25), (0, y, L * 0.62), (0, y * 0.62, L)], 18); m.tube(ST, C, [0.06, 0.012], 5); T = unit(np.gradient(C, axis=0)); mat = ("leaf:5f9238:scale=1.2", "leaf:74a842:scale=1.2")[i % 2]
        V, F = [], []
        for k in range(2, 18):
            w = 0.95 * math.sin((k / 18) ** 0.8 * math.pi) ** 0.7 + 0.08
            for s in (-1, 1): o = len(V); p = C[k]; d = V3(s, -0.18, 0) + T[k] * 0.45; d = unit(d) * w; h = T[k] * 0.15; V += [p, p + d * 0.5 + h, p + d, p + d * 0.5 - h]; F += [[o, o + 1, o + 2, o + 3], [o + 3, o + 2, o + 1, o]]
        m.add(mat, V, F, tone=q.uniform(0.3, 0.7), sway=0.12); m.pop()
    return m
@model
def bloom__lilypad():
    """Will take the weight of a gravedigger. Will not enjoy it."""
    m = M(8)
    def f(u, v): a = 0.16 + u * (TAU - 0.32); r = v * 2.9 * (1 + 0.03 * np.sin(a * 9)); return np.stack([np.cos(a) * r, 0.06 + 0.32 * np.clip((v - 0.86) / 0.14, 0, 1) ** 1.5 + 0.02 * np.sin(a * 14) * v, np.sin(a) * r], -1)
    m.sheet("leaf:5a9a48:sway=0,scale=0.5,rough=0.4", f, 40, 12, 0.06, 0.5, lambda u, v: v ** 6); [m.tube("leaf:8cc060:sway=0", [f(np.array([u]), np.array([v]))[0] + [0, 0.03, 0] for v in np.linspace(0.04, 0.85, 6)], [0.05, 0.015], 4) for u in np.linspace(0.03, 0.97, 13)]
    petal_ = [petal(m, "leaf:f4a8c8:rough=0.4,glow=0.1,sway=0", 0.8, 0.42, 40 + 30 * (i % 2), i * 36, (1.5, 0.12, 0.9), 0.4, 0.25, None, 0.3) for i in range(10)]; m.rock("glow:ffe080:glow=1.0", (0.2, 0.14, 0.2), (1.5, 0.3, 0.9), seed=1, n=5); m.hit((4.6, 0.12, 4.6), (0, 0, 0)); return m
@model
def bloom__mushroom():
    """Shade for twenty."""
    m = M(9); cap(m, (0, -0.4, 0), 6.6, 4.4, "e88a5a", "bone:d8c8a8", 0.12, 3, 0.9); cap(m, (2.6, -0.3, 1.2), 3.2, 1.9, "e88a5a", "bone:d8c8a8", 0.3, 4, 0.9); cap(m, (-1.8, -0.2, 1.9), 1.7, 1.0, "e88a5a", "bone:d8c8a8", -0.4, 5, 0.9); m.hit((1.6, 6, 1.6), base=True); m.hit((0.7, 3, 0.7), (2.6, 0, 1.2), base=True); return m
@model
def bloom__root():
    """A root that came up for air."""
    m = M(10); q = np.random.default_rng(10)
    for i, (w, h, z, r) in enumerate(((9.5, 4.4, 0, 0.62), (7.0, 2.9, 1.3, 0.38), (5.0, 1.9, -1.2, 0.30))): m.tube(BK, curve([(-w / 2, -1.4, z + 0.4), (-w * 0.36, h * 0.62, z), (0.1 * w, h, z - 0.3), (w * 0.36, h * 0.5, z + 0.3), (w / 2, -1.4, z)], 30), [r * 1.2, r, r * 0.8, r * 1.1], 11, wob=0.18, seed=i, edge=0.3)
    for i in range(12): x = q.uniform(-3, 3); y = 4.1 - (x / 4.7) ** 2 * 3.0; m.tube(ST, curve([(x, y, 0.2), (x + 0.2, y - 0.9, 0.4), (x + 0.1, y - q.uniform(1.2, 2.2), 0.35)], 7), [0.03, 0.01], 4); petal(m, "leaf:f0a0c0:glow=0.1", 0.3, 0.2, 60, i * 50, (x + 0.1, y - 1.2, 0.36), 0.3, 0.3)
    for sx in (-1, 1): m.hit((1.4, 4, 1.6), (sx * 3.9, 0, 0), base=True)
    return m
@model
def bloom__vine_arch():
    """Somebody trained this once. It has since trained itself. Passage along z."""
    m = M(11); q = np.random.default_rng(11)
    for i in range(7):
        ph = i * TAU / 7; t = np.linspace(0, 1, 40); a = math.pi * t; R = 2.6; P = np.stack([-np.cos(a) * (R + 0.18 * np.cos(t * 16 + ph)), np.sin(a) * 4.7 + np.where((t < 0.02) | (t > 0.98), -0.3, 0), 0.34 * np.sin(t * 16 + ph)], 1); m.tube(BK if i % 3 == 0 else ST, P, q.uniform(0.07, 0.17), 7, wob=0.15, seed=i)
    c = [(-math.cos(a) * 2.7, math.sin(a) * 4.8, q.uniform(-0.4, 0.4)) for a in q.uniform(0.25, math.pi - 0.25, 13)]; leaves(m, "Leaves_NormalTree", "CommonTree_2", [(V3(*p), q.uniform(0.14, 0.24)) for p in c], 11, 0.5)
    for i in range(16): a = q.uniform(0.1, math.pi - 0.1); p = V3(-math.cos(a) * 2.75, math.sin(a) * 4.8, q.choice((-1, 1)) * 0.45); [petal(m, "leaf:%s:rough=0.4,glow=0.1" % ("f08ab8", "ffd0a8", "f4f0e8")[i % 3], 0.42, 0.30, 62, k * 72, p, 0.35, 0.4) for k in range(5)]
    for s in (-1, 1): m.hit((0.7, 3, 0.8), (s * 2.6, 0, 0), base=True)
    return m
@model
def bloom__trellis():
    """Three metres of garden fence along x, holding up rather more roses than it was sold to."""
    m = M(12); w = "wood:e0dcc8:moss=0.5"; q = np.random.default_rng(12); [m.box(w, (0.10, 1.9, 0.10), (x, 0.95, 0), bevel=0.012) for x in (-1.45, 1.45)]; [m.box(w, (3.0, 0.07, 0.05), (0, y, 0), bevel=0.01) for y in (0.2, 1.05, 1.85)]
    for s in (-1, 1): [m.box(w, (0.045, 2.2, 0.02), (x, 1.02, 0.012 * s), (0, 0, s * 45), bevel=0.004) for x in np.linspace(-0.9, 0.9, 6)]
    leaves(m, "Leaves_NormalTree", "CommonTree_2", [(V3(x, q.uniform(0.6, 1.9), q.uniform(-0.1, 0.1)), q.uniform(0.09, 0.15)) for x in np.linspace(-1.3, 1.3, 6)], 12, 0.5); [[petal(m, "leaf:%s:rough=0.4" % ("e85a80", "f49ab0")[i % 2], 0.20, 0.18, 30 + 26 * (k % 2), k * 60, p, 0.4, 0.3) for k in range(6)] for i, p in enumerate(zip(q.uniform(-1.4, 1.4, 9), q.uniform(0.4, 1.95, 9), np.where(q.random(9) < 0.5, -0.22, 0.22)))]; m.hit((3, 1.9, 0.3), base=True); return m
@model
def bloom__hedge():
    """Four metres of formal hedge, no longer on speaking terms with formality."""
    m = M(13); q = np.random.default_rng(13); m.box("HedgeWall", (3.9, 1.5, 1.0), (0, 0.75, 0), bevel=0.18, jitter=0.03); spots = [(V3(x + q.uniform(-0.2, 0.2), y, z), q.uniform(0.13, 0.19)) for x in np.linspace(-1.75, 1.75, 6) for y, z in ((0.45, 0.42), (1.25, 0.40), (1.55, 0.0), (0.45, -0.42), (1.25, -0.40))]; leaves(m, "LeavesHedge", "CommonTree_2", spots, 13, 0.42)
    tufts = []
    for i in range(5):                                               # wild shoots, in leaf up to the tip
        x = q.uniform(-1.8, 1.8); C = curve([(x, 1.5, 0), (x + 0.1, 2.0, 0.1), (x + q.uniform(-0.4, 0.4), q.uniform(2.3, 2.9), 0.2)], 9); m.tube(ST, C, [0.028, 0.006], 5); tufts += [(C[k], s) for k, s in ((3, 0.085), (5, 0.075), (7, 0.06), (8, 0.045))]
    leaves(m, "LeavesHedge", "CommonTree_2", tufts, 14, 0.13)
    m.hit((4, 1.7, 1.2), base=True); return m
@model
def bloom__glasshouse():
    """The Queen's glasshouse. It was built to keep the spring in. 12 x 7 m, door towards +z on the long side."""
    m = M(14); ir, gl = "iron:dce4dc:moss=0.4,wear=0.4", "sunglass:c8f0d8"; W, D, h = 12.0, 7.0, 3.2; q = np.random.default_rng(14); m.box(SG, (W + 0.5, 0.6, D + 0.5), (0, 0.15, 0), bevel=0.05); flags(m, SG, W - 0.4, D - 0.4, (0, 0.46, 0), 0.8, 0.10, 4, 0.10)
    roof = lambda t: (h + 2.4 * math.sin(min(t, 1 - t) * math.pi), (t - 0.5) * D); T = np.linspace(0, 1, 11)
    for x in np.linspace(-W / 2, W / 2, 9):
        m.tube(ir, [(x, 0.4, -D / 2), (x, h, -D / 2)] + [(x, *roof(t)) for t in T[1:-1]] + [(x, h, D / 2), (x, 0.4, D / 2)], 0.055, 6)
    for t in T: y, z = roof(t); m.tube(ir, [(-W / 2, y, z), (W / 2, y, z)], 0.03, 5)
    for s in (-1, 1): m.tube(ir, [(-W / 2, 1.2, s * D / 2), (W / 2 if s < 0 else -1.5, 1.2, s * D / 2)], 0.03, 5); [m.tube(ir, [(s * W / 2, 0.4, z), (s * W / 2, h + 2.4 * math.sin(min(z / D + 0.5, 0.5 - z / D) * math.pi), z)], 0.03, 5) for z in np.linspace(-D / 2, D / 2, 7)[1:-1]]
    xs = np.linspace(-W / 2, W / 2, 9)
    for a, b in zip(xs[:-1], xs[1:]):
        for k in range(10):
            if q.random() < 0.42: continue
            (y0, z0), (y1, z1) = roof(T[k]), roof(T[k + 1]); m.add(gl, [(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], [[0, 1, 2, 3][::-1]], tone=0.5)
        for s in (-1, 1):
            if q.random() < 0.7 and not (s > 0 and abs((a + b) / 2) < 1.6): m.add(gl, [(a, 0.5, s * D / 2), (b, 0.5, s * D / 2), (b, h, s * D / 2), (a, h, s * D / 2)], [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]], tone=0.5)
    for x, z in ((-4.4, -1.6), (-1.5, -2.2), (2.2, -2.0), (4.6, -0.6), (-4.8, 1.8)): m.lathe("bronze:8a6a3a:moss=0.6", [(0.42, 0.5), (0.62, 0.9), (0.66, 1.2), (0.54, 1.2), (0.5, 1.0), (0, 1.0)], (x, 0, z), n=16); [blade(m, (x, 1.0, z), q.uniform(1.6, 2.6), 0.5, i * 62, q.uniform(30, 70)) for i in range(6)]
    leaves(m, "Leaves_NormalTree", "CommonTree_2", [(V3(q.uniform(-5.6, 5.6), 5.7 + q.uniform(-0.2, 0.8), q.uniform(-1.6, 1.6)), q.uniform(0.25, 0.42)) for _ in range(11)], 14, 0.45); C = curve([(-4.8, 0.5, 1.8), (-4.0, 3.0, 1.6), (-2.2, 5.4, 0.9), (1.5, 6.2, 0.1), (4.4, 5.4, -1.2)], 30); m.tube(BK, C, [0.22, 0.10], 8, wob=0.2)
    m.hits = []; m.hit((W, 0.5, D), (0, 0.25, 0)); m.hit((W, 3, 0.2), (0, 0.5, -D / 2), base=True); [m.hit((0.2, 3, D), (s * W / 2, 0.5, 0), base=True) for s in (-1, 1)]; [m.hit((W / 2 - 1.5, 3, 0.2), (s * (W / 4 + 0.75), 0.5, D / 2), base=True) for s in (-1, 1)]; [m.hit((1.1, 1, 1.1), (x, 0.5, z), base=True) for x, z in ((-4.4, -1.6), (-1.5, -2.2), (2.2, -2.0), (4.6, -0.6), (-4.8, 1.8))]; return m
@model
def bloom__hives():
    """Six skeps on a bench, all of them busy."""
    m = M(15); w = "wood:7a6248:moss=0.5"; q = np.random.default_rng(15); m.box(w, (4.4, 0.10, 0.9), (0, 0.72, 0), bevel=0.02); [m.box(w, (0.12, 0.7, 0.12), (x, 0.35, z), bevel=0.02) for x in (-2.0, 0, 2.0) for z in (-0.32, 0.32)]
    for i, x in enumerate((-1.75, -0.6, 0.6, 1.75)):
        prof = [(0.44, 0), (0.46, 0.25), (0.42, 0.5), (0.28, 0.72), (0.06, 0.82)]; H = np.linspace(0, 0.80, 11); [m.tube("linen:c8a050:bumpy=1.4,scale=2.5,sway=0", [(x + math.cos(a) * np.interp(y, [p[1] for p in prof], [p[0] for p in prof]), 0.80 + y, math.sin(a) * np.interp(y, [p[1] for p in prof], [p[0] for p in prof])) for a in np.linspace(0, TAU, 17)], 0.048, 6, caps=False) for y in H]; m.rock("wood:2a1a10:moss=0", (0.16, 0.12, 0.06), (x, 0.90, 0.46), seed=1, n=6, facet=False); m.lathe("glow:ffc040:glow=0.8", [(0, 0), (0.05, 0.01)], (x, 0.90, 0.492), (90, 0, 0), n=8)
    for i in range(22): m.rock("glow:ffd060:glow=1.0", (0.035,) * 3, (q.uniform(-2.6, 2.6), q.uniform(0.9, 2.3), q.uniform(-0.8, 1.6)), seed=i, n=3)
    m.hit((4.4, 1.6, 0.9), base=True); return m
@model
def bloom__mercy_shrine():
    """The hill where people came to ask for things to stop. A ring of stone, a bowl, and three hundred years of folded paper. Faces +z."""
    m = M(16); q = np.random.default_rng(16); R = 2.4; n = 22
    for i in range(n): a = (i + 0.5) * TAU / n; m.push((math.cos(a) * R, R + 0.35 + math.sin(a) * R, 0), (0, 0, math.degrees(a))); m.stone(SG, (0.62, TAU * R / n * 1.0, 0.7), (0, 0, 0), (q.uniform(-2, 2), q.uniform(-2, 2), 0), 0.03, 5, round_=0.2); m.pop()
    for i in range(3): m.stone(SG, (6.4 - i * 1.0, 0.24, 4.2 - i * 0.8), (0, 0.10 + i * 0.20 - 0.1, 0), None, 0.02, 6, round_=0.2)
    m.lathe(SG, [(0.55, 0.5), (0.28, 0.7), (0.24, 1.1), (0.62, 1.35), (0.72, 1.55), (0.60, 1.55), (0.48, 1.42), (0, 1.38)], (0, 0, 1.0), n=18); m.lathe("glow:b8ffe0:glow=0.6", [(0, 1.49), (0.56, 1.50)], (0, 0, 1.0), n=16)
    for i in range(42): a = q.uniform(0.15, math.pi - 0.15); r = R - 0.32; x, y = math.cos(a) * r, R + 0.35 + math.sin(a) * r; L = q.uniform(0.3, 1.5); m.tube("silk:c84a60", [(x, y, 0.1), (x, y - L, 0.12)], 0.007, 3); m.push((x, y - L - 0.10, 0.12), (q.uniform(-20, 20), q.random() * 360, q.uniform(-20, 20))); m.box("linen:f0e8d4", (0.14, 0.20, 0.01), bevel=0.002); m.pop()
    leaves(m, "Leaves_NormalTree", "CommonTree_2", [(V3(math.cos(a) * 2.7, 2.75 + math.sin(a) * 2.7, 0), q.uniform(0.14, 0.24)) for a in (0.5, 1.0, 2.0, 2.5, 3.0)], 16, 0.5); m.hits = []; m.hit((6.4, 0.5, 4.2), (0, 0.2, 0)); m.hit((1.2, 1.5, 1.2), (0, 0, 1.0), base=True); [m.hit((0.8, 4, 0.8), (s * R, 0, 0), base=True) for s in (-1, 1)]; return m
@model
def bloom__camp():
    """Nettle's house: one leaf, four sticks, and strong opinions."""
    m = M(17); q = np.random.default_rng(17); [m.tube(BK, curve([(x, -0.2, z), (x * 0.96, y * 0.6, z * 0.95), (x * 0.86, y, z * 0.9)], 7), [0.09, 0.06], 7, wob=0.2) for x, z, y in ((-1.9, 1.3, 2.4), (1.9, 1.3, 2.4), (-1.7, -1.5, 1.7), (1.7, -1.5, 1.7))]
    def f(u, v): x = (u - 0.5) * 5.4 * np.sin(np.clip(v * 0.9 + 0.12, 0, 1) * math.pi) ** 0.5; z = 2.8 - v * 6.0; return np.stack([x, 2.62 - 0.28 * v * 2.4 - 0.10 * (x * 0.8) ** 2 + 0.10 * np.sin(u * 21) * 0.4 - 1.6 * np.clip(v - 0.8, 0, 1) ** 1.2, z], -1)
    m.sheet("leaf:6a9a3a:sway=0,scale=0.35,bumpy=1.0", f, 24, 18, 0.05, 0.5); m.tube("leaf:a8c868:sway=0", f(np.full(14, 0.5), np.linspace(0, 0.97, 14)) + [0, 0.04, 0], [0.09, 0.03], 6); [m.tube("leaf:a8c868:sway=0", f(np.linspace(0.5, 0.5 + s * 0.45, 8), np.linspace(v, v + 0.12, 8)) + [0, 0.03, 0], [0.04, 0.01], 4) for v in (0.1, 0.25, 0.4, 0.55, 0.7) for s in (-1, 1)]
    m.sheet("wool:a84a5a", lambda u, v: np.stack([(u - 0.5) * 2.7, 0.75 + 0.55 * (2 * u - 1) ** 2 + 0.10 * (2 * v - 1) ** 2, -0.5 + (v - 0.5) * 0.9], -1), 14, 6, 0.02, 0.5, edge=0.2); [m.tube("linen:c8b898", [(s * 1.35, 1.3, -0.5), (s * 1.78, 1.75, -0.6)], 0.015, 5) for s in (-1, 1)]
    for i, (x, z, c) in enumerate(((1.2, 0.7, "8ad070"), (1.45, 0.5, "d07ab0"), (1.0, 0.42, "e0c050"), (1.3, 0.25, "70b8c8"))): m.lathe("sunglass:%s" % c, [(0.09, 0), (0.10, 0.16), (0.05, 0.22), (0.05, 0.27)], (x, 0.52, z), n=10); m.lathe("wood:8a6a48:moss=0", [(0.045, 0.26), (0.05, 0.31), (0, 0.32)], (x, 0.52, z), n=8)
    m.box("wood:7a6248:moss=0.3", (1.0, 0.07, 0.8), (1.25, 0.48, 0.45), bevel=0.02); [m.box("wood:7a6248:moss=0.3", (0.07, 0.46, 0.07), (1.25 + a, 0.23, 0.45 + b), bevel=0.01) for a in (-0.42, 0.42) for b in (-0.32, 0.32)]; [m.tube(ST, [(x, 2.3, 0.9), (x, 1.85, 0.9)], 0.008, 4) for x in (-1.2, -0.9, -0.6)]; [petal(m, "leaf:9ab060", 0.30, 0.10, 130, k * 90, (x, 1.88, 0.9), 0.2, 0.4) for x in (-1.2, -0.9, -0.6) for k in range(4)]
    m.hits = []; [m.hit((0.3, 2, 0.3), (x, 0, z), base=True) for x, z in ((-1.9, 1.3), (1.9, 1.3), (-1.7, -1.5), (1.7, -1.5))]; m.hit((1.1, 0.8, 0.9), (1.25, 0, 0.45), base=True); return m
@model
def bloom__statue():
    """Maelis with a child on her hip, from before. The roses have got as far as her elbows."""
    m = M(18); s = "stone:c8c4b0:moss=0.7"; m.box(SG, (1.8, 0.9, 1.8), (0, 0.45, 0), bevel=0.08); m.box(SG, (2.1, 0.2, 2.1), (0, 0.1, 0), bevel=0.05); m.lathe(s, [(0.86, 0.9), (0.74, 1.4), (0.50, 2.3), (0.36, 2.9), (0.40, 3.3), (0.44, 3.55), (0.18, 3.78), (0.13, 3.92)], n=22, wob=0.06, flute=11); m.rock(s, (0.44, 0.54, 0.46), (0.03, 4.16, 0.04), (0, 0, -6), seed=2, n=10, lump=0.05, facet=False); m.rock(s, (0.56, 0.40, 0.56), (0, 4.28, -0.08), seed=4, n=9, lump=0.25, facet=False)
    m.tube(s, curve([(0.38, 3.45, 0), (0.72, 2.95, 0.15), (0.50, 2.75, 0.55), (0.10, 2.85, 0.6)], 12), [0.13, 0.11, 0.08], 9); m.rock(s, (0.40, 0.62, 0.38), (0.42, 3.10, 0.46), (0, 0, -14), seed=5, n=9, lump=0.12, facet=False); m.rock(s, (0.30, 0.32, 0.30), (0.36, 3.56, 0.44), seed=6, n=9, lump=0.05, facet=False); m.tube(s, curve([(-0.38, 3.45, 0), (-0.66, 2.9, 0.05), (-0.56, 2.45, 0.4)], 10), [0.13, 0.10, 0.07], 9)
    q = np.random.default_rng(18)
    for i in range(5): ph = i * TAU / 5; t = np.linspace(0, 1, 34); P = np.stack([np.cos(t * 9 + ph) * (1.15 - 0.72 * t), t * (2.2 + 0.35 * i), np.sin(t * 9 + ph) * (1.15 - 0.72 * t)], 1); m.tube(ST if i % 2 else BK, P, [0.07, 0.025], 6, wob=0.2, seed=i); [[petal(m, "leaf:%s:rough=0.4" % ("e85a80", "f8c0cc")[i % 2], 0.24, 0.2, 34 + 26 * (k % 2), k * 60, P[j], 0.4, 0.3) for k in range(6)] for j in q.integers(4, 33, 3)]
    m.hit((1.9, 4, 1.9), base=True); return m
@model
def great__hedgehog():
    """"That hill's a hedgehog." It is thirty metres long, asleep, and facing +z."""
    m = M(20); m.ao_min = 0.5; q = np.random.default_rng(20); fur, sp = "wood:7a6248:moss=0.9,bumpy=1.6,scale=0.4", ("wood:6a5a44:moss=0.5", "wood:8a785a:moss=0.3", "leaf:5f8a34:sway=0")
    A, B, C = 8.6, 10.2, 13.0; m.rock(fur, (A * 2, B * 2, C * 2), (0, 0.2, -2), seed=3, n=26, lump=0.10, facet=False); m.rock("wood:9a8466:moss=0.5,bumpy=1.4", (9.0, 7.2, 9.0), (0, 2.6, 9.4), seed=4, n=18, lump=0.08, facet=False); m.lathe("wood:9a8466:moss=0.4,bumpy=1.2", [(3.2, 0), (2.3, 2.0), (1.3, 3.8), (0.7, 4.8), (0, 5.1)], (0, 2.0, 12.0), (82, 0, 0), n=18, wob=0.05); m.rock("stone:1c1a20:moss=0,rough=0.25", (1.5, 1.2, 1.1), (0, 2.6, 16.9), seed=2, n=12, lump=0.06, facet=False)
    for s in (-1, 1): m.tube("wood:3a2c22:moss=0", curve([(s * 2.4, 4.5, 12.6), (s * 2.75, 4.05, 13.0), (s * 2.5, 3.95, 13.7)], 9), 0.13, 6); m.rock("wood:8a7458:moss=0.5", (2.2, 2.6, 0.8), (s * 3.5, 6.3, 9.6), (-20, s * 26, s * 12), seed=7, n=12, lump=0.05, facet=False); m.rock("wood:8a7458:moss=0.4", (3.0, 1.5, 4.0), (s * 5.4, 0.5, 9.4), seed=8, n=12, lump=0.12, facet=False); [m.tube("wood:3a3028:moss=0", [(s * 5.4 + (k - 1) * 0.8, 0.6, 11.0), (s * 5.4 + (k - 1) * 0.9, 0.2, 12.2)], [0.26, 0.04], 6) for k in range(3)]
    for i in range(1150):
        t = q.random() * TAU; h = q.random() ** 0.8; ph = h * math.pi * 0.5; d = unit(V3(math.cos(t) * math.cos(ph), math.sin(ph), math.sin(t) * math.cos(ph))); p = V3(d[0] * A, d[1] * B + 0.2, d[2] * C - 2)
        if p[2] > 7.2 or p[1] < 1.6: continue
        n = unit(V3(d[0] / A, d[1] / B, d[2] / C)); e = unit(n + V3(0, 0.15, -0.75) + q.normal(0, 0.14, 3)); s = q.uniform(1.5, 2.9); m.tube(sp[i % 7 % 3], [p - n * 0.3, p + e * s * 0.5, p + e * s], [0.17, 0.12, 0.012], 5, caps=False)
    for i in range(46):
        t = q.random() * TAU; ph = q.uniform(0.35, 1.5); p = V3(math.cos(t) * math.cos(ph) * (A + 0.6), math.sin(ph) * (B + 0.8), math.sin(t) * math.cos(ph) * (C + 0.6) - 2)
        if p[2] < 7: [petal(m, "leaf:%s:rough=0.5,sway=0" % ("f08ab8", "ffd0a8", "f4f0e8")[i % 3], 0.95, 0.7, 64, k * 72, p, 0.35, 0.4) for k in range(5)]
    leaves(m, "LeavesHedge", "CommonTree_2", [(V3(q.uniform(-4, 4), q.uniform(9.6, 11.0), q.uniform(-9, 3)), q.uniform(0.3, 0.6)) for _ in range(9)], 20, 0.4); m.hits = []; [m.hit((w, h, l), (0, 0, z), base=True) for w, h, l, z in ((16, 7, 18, -2), (11, 9, 12, -2), (12, 5, 6, -12), (8, 5.6, 8, 9.6), (3, 4, 5, 14.6))]; return m
@model
def great__cradle():
    """A basket for one flower, woven by nobody, thirty metres high. The way in is at z = +27, facing +z."""
    m = M(19); m.ao_min = 0.45; q = np.random.default_rng(19); R, H = 24.0, 27.0
    rad = lambda y: R * (1 + 0.10 * np.sin(np.clip(y / H, 0, 1) * math.pi)) * np.sqrt(np.clip(1 - (np.clip(y, 0, H) / H) ** 2.4, 0.03, 1))
    def dome(u, v): a = -u * TAU; y = -2 + (H - 0.3) * v; r = (rad(y) - 1.0) * (1 + 0.03 * np.sin(a * 7 + y * 0.4) + 0.02 * np.sin(a * 17 - y)); return np.stack([np.cos(a) * r, y, np.sin(a) * r], -1)
    m.sheet("leaf:2c4420:sway=0,bumpy=1.8,scale=0.35", dome, 72, 26, 0, 0.4, edge=0, crease=70)
    for d in (-1, 1):
        for i in range(17):
            t = np.linspace(0, 1, 34); a = i * TAU / 17 + d * t * 1.55 + 0.08 * np.sin(t * 9 + i * 2.1); y = -2.5 + (H + 1.6) * t; r = rad(y) + 0.35 * d * np.sin(t * 15 + i) + 0.15; w = np.interp(t, [0, 0.12, 0.6, 1], [1.5, 0.95, 0.62, 0.34]) * q.uniform(0.75, 1.15); P = np.stack([np.cos(a) * r, y, np.sin(a) * r], 1)
            keep = ~((np.abs(P[:, 0]) < 4.4) & (P[:, 2] > 0) & (P[:, 1] < 8.4)); j = np.flatnonzero(keep); j = j[j >= (np.flatnonzero(~keep).max() + 1 if (~keep).any() else 0)]
            if len(j) > 4: m.tube((BK, ST, "wood:6a5638:moss=0.6,bumpy=1.4")[i % 3], P[j], w[j], 9, wob=0.16, seed=i + 20 * (d + 1), edge=0.3)
    for i in range(20):
        a = i * TAU / 20 + 0.1
        if abs((a - math.pi / 2 + math.pi) % TAU - math.pi) < 0.34: continue
        c, s = math.cos(a), math.sin(a); L = q.uniform(7, 15); w = q.uniform(-4, 4); m.tube(BK, curve([(c * R, 3.5, s * R), (c * (R + 2.5), 1.6, s * (R + 2.5)), (c * (R + L * 0.6) - s * w, 0.4, s * (R + L * 0.6) + c * w), (c * (R + L), -2.0, s * (R + L))], 16), [1.5, 1.1, 0.7, 0.2], 10, wob=0.22, seed=i + 90, edge=0.3)
    # the way in: roots drawn aside like a curtain
    for i in range(6): k = i / 5; [m.tube(BK if i % 2 else ST, curve([(s * (5.6 - 0.9 * k), -1, 26.5 - 1.4 * k), (s * (4.6 - 0.5 * k), 4.6, 27.6 - 1.7 * k), (s * (2.4 - 0.3 * k), 8.4 - 0.5 * k, 27.0 - 1.8 * k), (-s * 0.6, 9.4 - 0.5 * k, 26.2 - 1.8 * k)], 22), [0.85 - 0.08 * i, 0.5, 0.32], 9, wob=0.2, seed=i + 120) for s in (-1, 1)]
    m.box("leaf:182814:sway=0", (8.6, 9.0, 0.6), (0, 4.0, 23.2), bevel=0.1); [m.stone(SG, (7.4 - i * 0.7, 0.32, 1.5), (0, -0.05 + i * 0.26, 29.6 - i * 1.3), None, 0.03, 5, round_=0.25) for i in range(3)]
    spots = []
    for i in range(86): a, y = q.random() * TAU, H * q.random() ** 0.75; r = rad(y) + 0.6; p = V3(math.cos(a) * r, y, math.sin(a) * r); spots.append((p, q.uniform(0.55, 1.0))) if not (abs(p[0]) < 6 and p[2] > 0 and y < 10.5) else None
    leaves(m, "Leaves_NormalTree", "CommonTree_2", spots[::2], 19, 0.42); leaves(m, "Leaves_TwistedTree", "TwistedTree_3", spots[1::2], 20, 0.32)
    for i in range(34):
        a, y = q.random() * TAU, H * (0.12 + 0.8 * q.random()); r = rad(y) + 1.1; p = V3(math.cos(a) * r, y, math.sin(a) * r); e = unit(p * [1, 0, 1] + V3(0, (y / H) ** 2 * R, 0)); s = q.uniform(1.2, 2.6)
        if abs(p[0]) < 5 and p[2] > 0 and y < 10: continue
        m.push(p, (0, math.degrees(math.atan2(e[0], e[2])), 0)); m.push((0, 0, 0), (math.degrees(math.acos(np.clip(e[1], -1, 1))), 0, 0)); [petal(m, "leaf:%s:rough=0.45,glow=0.08,sway=0" % ("e86a9c", "f4a0bc", "ffd6c0")[i % 3], s, s * 0.72, 66, k * 60, (0, 0, 0), 0.4, 0.55, None, 0.2) for k in range(6)]; m.rock("glow:ffd860:glow=1.0", (s * 0.36, s * 0.3, s * 0.36), (0, s * 0.12, 0), seed=i % 5, n=5); m.pop(); m.pop()
    # the crown: a bud that has been about to open for three hundred years
    for ring_, (n, L, W, b, y) in enumerate(((7, 13.5, 8.0, 34, 25.0), (6, 12.5, 7.0, 14, 25.6), (5, 11.0, 6.0, -4, 26.0))): [petal(m, "leaf:%s:rough=0.45,glow=%.2f,sway=0" % (("b83a70", "d85a8c", "f08cb0")[ring_], 0.05 + 0.04 * ring_), L, W, b, k * 360 / n + ring_ * 25, (0, y, 0), 0.5, 0.42 - 0.14 * ring_, "leaf:f8b0c8:glow=0.15,sway=0", 0.35) for k in range(n)]
    m.lathe("glow:ffe8b0:glow=1.2", [(2.4, 27.0), (2.0, 31), (0.8, 34.5), (0, 35)], n=16); m.hits = []
    for i in range(20):
        a = i * TAU / 20 + TAU / 40
        if abs((a - math.pi / 2 + math.pi) % TAU - math.pi) < 0.30: continue
        m.hit((8.2, 14, 3.0), (math.cos(a) * (R + 0.6), 0, math.sin(a) * (R + 0.6)), (0, 90 - math.degrees(a), 0), base=True)
    m.hit((10, 10, 1.0), (0, 0, 23.0), base=True); [m.hit((2.0, 8, 4), (s * 5.4, 0, 26), base=True) for s in (-1, 1)]; return m

if __name__ == "__main__":
    t = 0
    for k, f in ALL.items():
        if len(sys.argv) > 1 and not any(a in k for a in sys.argv[1:]): continue
        o = f(); o, ex = o if isinstance(o, tuple) else (o, None); t += save(k, o, extras=ex)
    print("total", t)
