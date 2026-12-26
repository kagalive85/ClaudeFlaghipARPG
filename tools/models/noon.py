"""Landmarks of the Glassnoon: a desert at exactly midday, a war with no shadow, and a palace made for looking in mirrors.
Usage: noon.py [name ...]"""
import sys
from build import *
from carve import *
from halls import SUN, MIRROR, gothic, pier, pane, leaf, pane_poly, sunface, wallface, Hole, moulding
ALL = {}
def model(f): ALL[f.__name__.replace("__", "/", 1)] = f; return f
SA, SB, SR = "stone:e8d0a0:moss=0,bumpy=0.8", "stone:d8b27c:moss=0,bumpy=1.0", "stone:c88452:moss=0,bumpy=1.3"
WO, GO, IR = "wood:b08a5c:moss=0,wear=0.8", "gold:e8b24a:bumpy=0.3", "iron:5a5048:moss=0,wear=0.8"
SAND = "stone:e6c890:moss=0,bumpy=0.5,rough=0.95"
GL = ("crystal:7ed8cc", "crystal:a8e8c0", "crystal:f0d890")
SUNW, MERI = ("wool:b8342a", "gold:e8b24a"), ("wool:2a5a9a", "silver:d8dce4")

def shards(seed, n, H, R, lean=16):
    m = M(seed); q = np.random.default_rng(seed)
    for i in range(n): a = q.random() * TAU; d = R * math.sqrt(q.random()) * (0.2 if i == 0 else 1); h = H * (1 if i == 0 else q.uniform(0.25, 0.75)); m.crystal(GL[i % 7 % 3], h * 1.15, h * q.uniform(0.09, 0.14), (math.cos(a) * d, -h * 0.12, math.sin(a) * d), (math.sin(a) * lean * d / R * 1.4 + q.uniform(-5, 5), q.random() * 360, -math.cos(a) * lean * d / R * 1.4 + q.uniform(-5, 5)), sides=5 + i % 3, tip=0.30, seed=i)
    for i in range(n * 2): a = q.random() * TAU; d = R * q.uniform(0.7, 1.5); m.crystal(GL[i % 3], q.uniform(0.2, 0.9), q.uniform(0.05, 0.16), (math.cos(a) * d, -0.05, math.sin(a) * d), (q.uniform(-30, 30), i * 40, q.uniform(-30, 30)), sides=5, seed=i + 50)
    m.hits = []; m.hit((R * 0.9, H * 0.7, R * 0.9), base=True); return m
@model
def noon__shard_a(): return shards(1, 9, 9.5, 2.4)
@model
def noon__shard_b(): return shards(2, 7, 5.0, 1.8, 24)
@model
def noon__shard_c(): return shards(3, 14, 3.0, 3.0, 30)

@model
def noon__wave():
    """Sand that had just decided to become a wave when the sun stopped it. Sixteen metres long, along x, breaking towards +z."""
    m = M(4); q = np.random.default_rng(4)
    def f(u, v):
        x = (u - 0.5) * 16; h = 5.6 * np.sin(np.clip(u, 0.02, 0.98) * math.pi) ** 0.55 * (1 + 0.12 * np.sin(u * 13)); t = v * 1.0; a = t * 4.1; r = h * 0.40 * (1 - 0.45 * t); y = -0.6 + h * (1 - (1 - np.clip(t * 1.6, 0, 1)) ** 2) - np.clip(t - 0.62, 0, 1) ** 1.3 * h * 1.5; z = -3.2 + 3.2 * t * 1.2 + np.clip(t - 0.45, 0, 1) * h * 0.9 - np.clip(t - 0.86, 0, 1) * h * 1.6; return np.stack([x + 0.5 * np.sin(v * 5 + u * 9), y, z], -1)
    m.sheet("crystal:8adcc8", f, 40, 26, 0.16, 0.5, edge=0.6)
    for i in range(16): u = (i + 0.5) / 16 + q.uniform(-0.02, 0.02); P = f(np.full(12, u), np.linspace(0.05, 0.93, 12)); m.tube("crystal:c8f4e0", P + [0, 0.1, 0.05], [0.10, 0.05], 5)
    for i in range(26): u = q.uniform(0.08, 0.92); p = f(np.array([u]), np.array([0.98]))[0]; m.crystal("crystal:d8fff0", q.uniform(0.4, 1.1), q.uniform(0.05, 0.11), p, (150 + q.uniform(-20, 20), i * 50, q.uniform(-20, 20)), sides=5, seed=i)
    m.sheet(SAND, lambda u, v: np.stack([(u - 0.5) * 19, -0.7 + 1.1 * np.sin(v * math.pi) * np.sin(u * math.pi) ** 0.6, -5.5 + v * 5.0], -1), 18, 8, 0, 0.5, edge=0); m.hits = []; [m.hit((2.6, h, 2.6), (x, 0, -1.4), base=True) for x, h in ((-5.2, 3.6), (-2.6, 5), (0, 5.4), (2.6, 5), (5.2, 3.6))]; return m
@model
def noon__sundial():
    """Nine metres across and quite useless."""
    m = M(5); q = np.random.default_rng(5); m.lathe(SA, [(5.6, -0.4), (5.6, 0.3), (5.0, 0.34), (5.0, 0.62), (4.5, 0.66), (4.5, 0.9), (0, 0.92)], n=48); m.lathe(GO, [(4.2, 0.92), (4.2, 0.98), (4.0, 0.98), (4.0, 0.92)], n=48); m.lathe(GO, [(2.5, 0.92), (2.5, 0.97), (2.4, 0.97), (2.4, 0.92)], n=36); num = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")
    for i in range(12):
        a = math.radians(i * 30); m.push((math.sin(a) * 3.25, 0.93, -math.cos(a) * 3.25), (0, -i * 30, 0)); w = len(num[i]) * 0.17
        for k, c in enumerate(num[i]): x = (k - (len(num[i]) - 1) / 2) * 0.30; [m.box(GO, (0.07, 0.05, 0.72), (x, 0.03, 0), (0, r_, 0), 0.01) for r_ in {"I": (0,), "V": (17, -17), "X": (28, -28)}[c]]
        m.box(GO, (0.10, 0.05, 0.42), (0, 0.02, 0.98), bevel=0.01); m.pop()
    m.prism("bronze:b88a4a:moss=0.2", [(-2.4, 0), (2.0, 0), (2.0, 3.6)], 0.26, (0, 0.92, 0), (0, 90, 0), bevel=0.05); m.lathe(GO, [(0.42, 0), (0.5, 0.18), (0.2, 0.3), (0, 0.32)], (0, 0.92, 0), n=16)
    for i in range(8): a = i * TAU / 8 + TAU / 16; m.push((math.cos(a) * 5.3, 0.3, math.sin(a) * 5.3)); h = (2.6, 0.9, 2.4, 1.6, 0.5, 2.6, 2.1, 1.2)[i]; m.lathe(SA, [(0.42, 0), (0.42, 0.2), (0.32, 0.28), (0.28, h)], n=14, wob=0.02); m.lathe(SA, [(0.30, h), (0.44, h + 0.18), (0.44, h + 0.34), (0, h + 0.36)], n=14) if h > 2.2 else m.rock(SA, (0.56, 0.3, 0.56), (0, h, 0), seed=i, n=6); m.pop()
    m.hits = []; m.hit((9.2, 0.9, 9.2), base=True); m.hit((0.4, 3, 4.2), (0, 0.9, 0), base=True); return m
@model
def noon__well():
    """What the war is about. It has a bucket."""
    m = M(6); q = np.random.default_rng(6)
    for k in range(3):
        for i in range(12): a = (i + 0.5 * (k % 2)) * TAU / 12; m.push((math.cos(a) * 1.25, 0.18 + k * 0.33, math.sin(a) * 1.25), (0, 90 - math.degrees(a), 0)); m.stone(SA, (0.66, 0.32, 0.40), (0, 0, 0), (0, q.uniform(-3, 3), 0), 0.03, 5, round_=0.25) if not (k == 2 and i in (3, 4)) else None; m.pop()
    m.lathe("stone:2a2018:moss=0", [(0, 0.10), (1.04, 0.12)], n=20)
    for s in (-1, 1): m.box(WO, (0.20, 2.9, 0.20), (s * 1.45, 1.35, 0), (0, 0, s * 3), bevel=0.03); m.tube(WO, [(s * 1.45, 1.9, 0.05), (s * 0.95, 2.6, 0.05)], 0.07, 6)
    m.tube(WO, [(-1.7, 2.35, 0), (1.9, 2.35, 0)], 0.13, 10); m.tube(IR, curve([(1.9, 2.35, 0), (2.02, 2.35, 0), (2.02, 1.95, 0), (2.25, 1.95, 0)], 9), 0.03, 6); m.tube("linen:d8c090", [(0.1 * math.cos(a * 9) * 1.6 * 0 + -0.35 + a * 0.55, 2.35 + 0.155 * math.cos(a * 26), 0.155 * math.sin(a * 26)) for a in np.linspace(0, 1, 60)], 0.022, 5); m.tube("linen:d8c090", curve([(0.2, 2.2, 0.15), (0.22, 1.6, 0.2), (0.35, 1.12, 0.5), (0.7, 0.6, 1.5), (1.0, 0.24, 2.0)], 16), 0.022, 5)
    [m.box(WO, (3.9, 0.06, 0.55), (0, 3.02 - 0.25 * (abs(k) - 0.5), k * 0.55), (k * -25 / 1.0 * 0.6, 0, 0), bevel=0.01, jitter=0.02) for k in (-1.5, -0.5, 0.5, 1.5)]; m.push((1.05, 0.0, 2.1), (0, 30, 68)); m.lathe("wood:8a6a44:moss=0", [(0.20, 0), (0.26, 0.46), (0.23, 0.46), (0.17, 0.05), (0, 0.05)], n=14); [m.lathe(IR, [(r, y), (r + 0.012, y + 0.05)], n=14) for r, y in ((0.215, 0.08), (0.25, 0.34))]; m.pop(); m.hits = []; m.hit((2.7, 1.1, 2.7), base=True); return m
@model
def noon__split_rock():
    """Ten metres of rock with the sky showing through the middle."""
    m = M(7); [m.rock(SR, (6.8, 13.0, 8.4), (s * 4.0, 4.4, s * 0.5), (s * 2, s * 12, -s * 7), seed=11 + s, n=16, lump=0.32) for s in (-1, 1)]; [m.rock(SB, (r, r * 0.7, r), (math.cos(a) * d, r * 0.15, math.sin(a) * d), seed=i, n=8, lump=0.3) for i, (a, d, r) in enumerate(((0.4, 6.6, 2.6), (2.4, 6.8, 2.2), (3.9, 6.4, 1.8), (5.3, 6.6, 2.4), (1.5, 5.6, 1.6)))]; m.hits = []; [m.hit((5.4, 10, 7.4), (s * 4.2, 0, s * 0.5), base=True) for s in (-1, 1)]; return m
@model
def noon__arch():
    """The wind did this back when there was wind. Passage along z, twelve metres clear."""
    m = M(8); f = Field((-15, -3, -6), (15, 17, 6), 0.36); f.path([(-10.5, -3, 0.4), (-9.6, 4, 0), (-6.6, 10, -0.4), (0, 12.6, 0), (6.8, 9.8, 0.4), (9.8, 4, 0), (11.2, -3, -0.4)], [4.0, 2.9, 2.2, 1.9, 2.3, 3.0, 4.4], 1.0); f.noise(0.5, 0.22, 4, True, seed=3); V, F = f.mesh(); m.add(SR, V, F, tone=0.5); m.hits = []; [m.hit((4.4, 8, 4.4), (s * 9.8, 0, 0), base=True) for s in (-1, 1)]; return m
def ribs(seed, n, W, H, gap):
    m = M(seed); q = np.random.default_rng(seed); b = "bone:f0e4c8:bumpy=0.8,scale=0.6"
    for i in range(n):
        t = i / (n - 1); k = math.sin((0.18 + 0.72 * t) * math.pi) ** 0.8; z = (i - (n - 1) / 2) * gap; w, h = W * k, H * k; m.rock(b, (0.9 * k + 0.3, 0.8 * k + 0.3, gap * 0.8), (0, h * 0.99, z), seed=i, n=8, lump=0.2); m.tube(b, [(0, h, z), (0, h + 1.3 * k, z - 0.5)], [0.22 * k, 0.03], 6)
        for s in (-1, 1): br = q.random() < 0.2 and 0 < i < n - 1; P = curve([(s * 0.2, h, z), (s * w * 0.75, h * 0.93, z + 0.2), (s * w, h * 0.45, z + 0.5), (s * w * 0.72, -0.8, z + 0.3)], 18); m.tube(b, P[: 11 if br else 18], np.linspace(0.34, 0.13, 18)[: 11 if br else 18] * (0.5 + 0.6 * k), 8, wob=0.1, seed=i); m.hit((0.6, 3, 0.6), (s * w * 0.85, 0, z + 0.4), base=True) if not br else None
    return m
@model
def great__wyrm_bones():
    """Something the size of a street came up for air once and found it was noon. Walk through it along z; the skull is at +z."""
    m = ribs(9, 13, 6.0, 8.4, 2.9); b = "bone:f0e4c8:bumpy=0.8,scale=0.6"; m.push((0, 0, 23.5), (4, 0, 0)); m.rock(b, (5.6, 4.2, 7.0), (0, 2.6, 0), seed=3, n=18, lump=0.12, facet=False); m.rock(b, (3.6, 2.4, 6.6), (0, 1.9, 5.0), seed=4, n=14, lump=0.12, facet=False); m.rock(b, (3.4, 0.9, 7.8), (0, 0.1, 4.2), (4, 0, 0), seed=5, n=12, lump=0.12, facet=False)
    for s in (-1, 1): m.rock("stone:2a2018:moss=0", (1.1, 1.3, 1.6), (s * 2.05, 3.3, 2.2), (0, s * 20, s * -14), seed=6, n=10, lump=0.05, facet=False); m.rock(b, (0.8, 1.0, 2.6), (s * 2.35, 4.2, 1.6), (8, s * 12, 0), seed=7, n=9, lump=0.15, facet=False); [m.lathe(b, [(0.20, 0.1), (0.15, -0.5), (0.02, -1.15)], (s * (1.35 - 0.10 * i), 1.35, 3.2 + i * 0.85), (0, 0, s * 6), n=7) for i in range(6)]; [m.lathe(b, [(0.16, -0.1), (0.12, 0.4), (0.02, 0.85)], (s * (1.3 - 0.10 * i), 0.4, 3.0 + i * 0.95), n=7) for i in range(5)]
    m.pop(); m.hit((4.6, 4, 10), (0, 0, 25), base=True); return m
@model
def great__halcyon_head():
    """The Prince, by the Prince, forty times life size. It has settled a little."""
    m = M(10); g, h = "gold:e8b858:bumpy=0.25,wear=0.6", "gold:f4cc70:bumpy=0.4,wear=0.4"; m.push((0, -1.6, 0), (-24, 14, 16)); q = np.random.default_rng(10)
    K = 33.0; to = lambda P: (np.asarray(P, float) - [0, 1.80, 0.05]) * K; import bake
    for part in bake.read(f"{ROOT}/assets/characters/halcyon.glb"):
        P = np.asarray(part["P"], float); I = np.asarray(part["I"]).reshape(-1, 3); mt = part["mat"]
        if (mt.startswith("skin") and P[:, 1].min() > 1.7) or mt.startswith("eye:"): m.add(g, to(P), I, tone=0.5, crease=70)
        if mt == "gold:f8d070": m.add(h, to(P) + [0, 0.4, 0], I, tone=0.6, crease=40, edge=0.4)
    m.lathe(g, [(2.6, -4.5), (2.1, -1.6), (1.9, 0.2), (1.7, 0.6)], (0, 0, -0.9), n=24, wob=0.02)
    for i in range(210):   # curls, combed forward
        a = i * 2.39996; e = 0.10 + 0.86 * ((i + 0.5) / 210); y = math.sin(e * math.pi / 2); r = math.cos(e * math.pi / 2); d = V3(math.sin(a) * r, y, math.cos(a) * r)
        if d[2] > 0.42 and d[1] < 0.80: continue
        p = V3(0, 5.6, 0.3) + d * [3.05, 4.55, 3.75]; k = q.uniform(0.75, 1.15); s_ = math.sin(i * 1.7); n_ = unit(d); t_ = unit(np.cross(n_, [0.2, 1, 0.1])); b_ = np.cross(n_, t_); m.tube(h, curve([p - n_ * 0.3, p + n_ * 0.45 * k + t_ * 0.3, p + n_ * 0.75 * k + b_ * 0.5 * k + t_ * 0.8 * s_, p + n_ * 0.5 * k + b_ * 1.0 * k, p + n_ * 0.15 + b_ * 0.8 * k - t_ * 0.4 * s_], 11), [0.44 * k, 0.40 * k, 0.14], 7, wob=0.08, seed=i)
    m.pop(); [m.sheet(SAND, lambda u, v: np.stack([np.cos(u * TAU) * (3 + v * 6.5), -0.3 + 2.4 * (1 - v) ** 1.6 * (0.7 + 0.3 * np.sin(u * TAU * 2 + 1)), np.sin(u * TAU) * (3 + v * 6.5)], -1), 30, 7, 0, 0.5, edge=0)]; m.hits = []; m.hit((9, 9, 10), base=True); return m
@model
def noon__obelisk():
    m = M(11); q = np.random.default_rng(11); m.box(SA, (3.4, 0.6, 3.4), (0, 0.2, 0), bevel=0.08); m.box(SA, (2.7, 0.7, 2.7), (0, 0.8, 0), bevel=0.06); m.add(SA, *(lambda w0, w1, y0, y1: ([(-w0, y0, -w0), (w0, y0, -w0), (w0, y0, w0), (-w0, y0, w0), (-w1, y1, -w1), (w1, y1, -w1), (w1, y1, w1), (-w1, y1, w1)], [[0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]))(1.0, 0.66, 1.15, 13.0)); m.add(GO, [(-0.68, 13, -0.68), (0.68, 13, -0.68), (0.68, 13, 0.68), (-0.68, 13, 0.68), (0, 14.6, 0)], [[0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]])
    for f_ in range(4):
        m.push((0, 0, 0), (0, f_ * 90, 0)); sunface(m, SUN, (0, 11.2, 0.74), 0.46)
        for k in range(9): y = 2.6 + k * 0.92; z = np.interp(y, [1.15, 13], [1.0, 0.66]) + 0.01; w = 0.62 - 0.02 * k; [m.box(GO, s_, p, r_, 0.006) for s_, p, r_ in ([((w, 0.06, 0.04), (0, y, z), None), ((0.06, 0.34, 0.04), (-w * 0.3, y + 0.25, z), None), ((0.06, 0.34, 0.04), (w * 0.3, y + 0.25, z), None)] if k % 3 == 0 else [((0.30, 0.30, 0.04), (0, y + 0.2, z), (0, 0, 45))] if k % 3 == 1 else [((w * 0.8, 0.06, 0.04), (0, y + 0.1 + 0.16 * j, z), None) for j in range(3)])]
        m.pop()
    m.hits = []; m.hit((3.2, 3, 3.2), base=True); return m
@model
def noon__pillar():
    m = M(12); m.box(SA, (2.0, 0.5, 2.0), (0, 0.15, 0), bevel=0.06); m.lathe(SA, [(0.86, 0.4), (0.86, 0.62), (0.70, 0.72), (0.62, 0.8), (0.56, 5.0), (0.55, 6.1)], n=20, flute=10); m.lathe(SA, [(0.55, 6.1), (0.72, 6.3), (0.95, 6.75), (0.95, 6.95), (0, 7.0)], n=20); m.box(SA, (2.1, 0.4, 2.1), (0, 7.15, 0), bevel=0.05); m.lathe(GO, [(0.74, 0.70), (0.76, 0.78), (0.64, 0.84)], n=20); m.hit((1.5, 7, 1.5), base=True); return m
@model
def noon__pillar_broken():
    m = M(13); q = np.random.default_rng(13); m.box(SA, (2.0, 0.5, 2.0), (0, 0.1, 0), (2, 0, 3), bevel=0.06); m.lathe(SA, [(0.86, 0.35), (0.86, 0.6), (0.66, 0.74), (0.60, 2.1)], n=20, flute=10); m.rock(SA, (1.15, 0.8, 1.15), (0, 2.1, 0), seed=3, n=9)
    m.push((1.9, 0.42, 1.1), (90, 0, 62)); m.lathe(SA, [(0, -1.7), (0.60, -1.7), (0.56, 1.5), (0, 1.6)], n=20, flute=10); m.pop(); m.push((4.6, 0.5, 0.2), (90, 0, 30)); m.lathe(SA, [(0, -0.9), (0.56, -0.8), (0.72, -0.2), (0.95, 0.3), (0.95, 0.6), (0, 0.62)], n=20); m.pop(); m.hits = []; m.hit((1.6, 2.4, 1.6), base=True); m.hit((3.2, 0.9, 1.2), (1.9, 0, 1.1), (0, -28, 0), base=True); return m
def sandbag(m, at, yaw, seed): m.rock("linen:d0b484:sway=0,bumpy=1.6,scale=2", (0.82, 0.30, 0.44), at, (0, yaw, 0), seed=seed, n=6, lump=0.08, facet=False)
@model
def noon__bags():
    """Four metres of parapet along x, manned from +z."""
    m = M(14); q = np.random.default_rng(14)
    for k in range(5):
        for i in range(6 if k % 2 else 5): x = (i - (2.5 if k % 2 else 2)) * 0.78; sandbag(m, (x, 0.13 + k * 0.235, q.uniform(-0.05, 0.05)), q.uniform(-7, 7), i + k * 7); sandbag(m, (x + 0.3, 0.13 + k * 0.235, -0.44), q.uniform(-7, 7), i + k * 7 + 3) if k < 3 else None
    m.hits = []; m.hit((4, 1.25, 0.9), (0, 0, -0.2), base=True); return m
@model
def noon__dugout():
    """Company headquarters, Sunward Third. Timber, sandbags, one lantern, eleven thousand attempts. Open towards +z."""
    m = M(15); q = np.random.default_rng(15); [m.box(WO, (0.24, 2.6, 0.24), (x, 1.2, z), bevel=0.03) for x in (-2.6, 0, 2.6) for z in (-1.9, 1.6)]; [m.box(WO, (5.9, 0.26, 0.26), (0, 2.55, z), bevel=0.03) for z in (-1.9, 1.6)]; [m.box(WO, (0.42, 0.10, 4.4), (-2.7 + 0.45 * i, 2.75, -0.1), bevel=0.02, jitter=0.03) for i in range(13)]; [m.box(WO, (5.4, 0.30, 0.08), (0, 0.2 + 0.32 * i, -2.0), bevel=0.02, jitter=0.02) for i in range(8)]
    for z in (-1.7, -0.9, -0.1, 0.7, 1.5): [sandbag(m, (x + (0.4 if int(z * 10) % 2 else 0), 2.96, z), q.uniform(-8, 8), int(x * 9 + z * 3 + 60)) for x in np.arange(-2.6, 2.7, 0.8)]
    for s in (-1, 1): [sandbag(m, (s * 2.95, 0.13 + k * 0.24, z), 90 + q.uniform(-7, 7), k * 3 + int(z * 4) + 30) for k in range(8) for z in (-1.4, -0.6, 0.2, 1.0)]
    m.box(WO, (2.0, 0.08, 1.0), (-0.9, 0.86, -1.1), bevel=0.02); [m.box(WO, (0.09, 0.84, 0.09), (-0.9 + a, 0.42, -1.1 + b), bevel=0.01) for a in (-0.9, 0.9) for b in (-0.4, 0.4)]; m.box("paper:ecdcb4", (1.2, 0.012, 0.76), (-0.9, 0.91, -1.1), (0, 6, 0), 0.002); [m.box(c, (0.07, 0.07, 0.07), (-0.9 + x, 0.95, -1.1 + z), (0, 30, 0), 0.008) for c, x, z in (("wool:b8342a", -0.3, 0.1), ("wool:b8342a", -0.1, -0.1), ("wool:2a5a9a", 0.2, 0.05), ("wool:2a5a9a", 0.35, -0.15))]
    m.box(WO, (1.1, 0.9, 0.05), (1.4, 1.6, -1.93), bevel=0.01); [m.box("paper:f0e4c4", (0.26, 0.34, 0.01), (1.1 + 0.32 * i, 1.62 + 0.05 * (i % 2), -1.89), (0, 0, q.uniform(-7, 7)), 0.001) for i in range(3)]; m.tube(IR, [(0.6, 2.5, -0.2), (0.6, 2.05, -0.2)], 0.012, 5); m.lathe(IR, [(0.12, 1.60), (0.13, 1.64), (0.10, 1.68)], (0.6, 0, -0.2), n=10); m.lathe("glow:ffc870:glow=2.4", [(0.07, 1.68), (0.09, 1.8), (0.05, 1.92)], (0.6, 0, -0.2), n=8); m.lathe(IR, [(0.13, 1.93), (0.05, 2.05), (0, 2.06)], (0.6, 0, -0.2), n=10)
    [m.box("wood:8a6a44:moss=0", (0.9, 0.5, 0.5), p, (0, r_, 0), 0.02) for p, r_ in (((1.7, 0.25, -1.3), 5), ((1.9, 0.75, -1.35), -8))]; m.hits = []; m.hit((5.6, 2.6, 0.3), (0, 0, -2.0), base=True); [m.hit((0.5, 2.2, 3.4), (s * 2.95, 0, -0.2), base=True) for s in (-1, 1)]; m.hit((2.0, 0.9, 1.0), (-0.9, 0, -1.1), base=True); return m
def pavilion(seed, A, sigil):
    m = M(seed); w, g = A; pale = "linen:f4e8cc"; n = 12; R = 2.9
    for i in range(n):
        a0, a1 = i * TAU / n, (i + 1) * TAU / n; mat = w if i % 2 else pale
        if i not in (8, 9): m.sheet(mat, lambda u, v: np.stack([np.cos(a0 + (a1 - a0) * u) * (R + 0.28 * (1 - v) + 0.05 * np.sin(u * math.pi) * -1), 0.05 + v * 2.2, np.sin(a0 + (a1 - a0) * u) * (R + 0.28 * (1 - v) - 0.05 * np.sin(u * math.pi))], -1), 5, 5, 0.02, 0.5, sway=lambda u, v: (1 - v) * 0.10, edge=0.1)
        m.sheet(mat, lambda u, v: np.stack([np.cos(a0 + (a1 - a0) * u) * (R + 0.25) * (1 - v) ** 0.8, 2.2 + 2.3 * v ** 1.25, np.sin(a0 + (a1 - a0) * u) * (R + 0.25) * (1 - v) ** 0.8], -1), 5, 8, 0.02, 0.5, edge=0.1); m.sheet(mat if i % 2 == 0 else g if False else w, lambda u, v: np.stack([np.cos(a0 + (a1 - a0) * u) * (R + 0.27), 2.24 - v * (0.36 - 0.18 * np.abs(2 * u - 1)), np.sin(a0 + (a1 - a0) * u) * (R + 0.27)], -1), 6, 3, 0.02, 0.5, sway=lambda u, v: v * 0.3, edge=0.3); m.tube(WO, [(math.cos(a0) * R, 0, math.sin(a0) * R), (math.cos(a0) * R, 2.2, math.sin(a0) * R)], 0.045, 6)
        m.tube("linen:d8c090", [(math.cos(a0) * (R + 0.25), 2.2, math.sin(a0) * (R + 0.25)), (math.cos(a0) * (R + 1.7), 0, math.sin(a0) * (R + 1.7))], 0.012, 4) if i % 2 == 0 else None
    m.tube(WO, [(0, 0, 0), (0, 5.4, 0)], 0.07, 7); m.lathe(g, [(0.05, 5.4), (0.14, 5.5), (0.05, 5.62), (0, 5.8)], n=9); m.sheet(w, lambda u, v: np.stack([0.05 + u * 1.5, 5.3 - v * 0.7 * (1 - 0.75 * u), 0.10 * np.sin(u * 5)], -1), 9, 4, 0.01, 0.5, sway=lambda u, v: u * 0.8); m.hits = []; [m.hit((1.6, 2.2, 0.3), (math.cos(a) * R, 0, math.sin(a) * R), (0, 90 - math.degrees(a), 0), base=True) for a in (np.arange(12) + 0.5) * TAU / 12 if not (4.0 < a < 5.4)]; return m
@model
def noon__tent_red(): return pavilion(16, SUNW, 0)
@model
def noon__tent_blue(): return pavilion(17, MERI, 1)
def banner(seed, A, kind):
    m = M(seed); w, g = A; m.box(IR, (0.5, 0.1, 0.5), (0, 0.03, 0), bevel=0.02); m.tube(WO, [(0, 0, 0), (0, 5.2, 0)], [0.06, 0.045], 8); m.tube(g, [(-0.75, 4.95, 0.06), (0.75, 4.95, 0.06)], 0.035, 7); m.lathe(g, [(0.05, 5.15), (0.11, 5.24), (0, 5.55)], n=8); m.cloth(w, 1.36, 2.9, (0, 4.93, 0.09), folds=3, depth=0.05, seed=seed, cut="swallow", trim=g); [m.lathe(g, [(0, -0.1), (0.05, -0.05), (0, 0)], (s * 0.75, 4.95, 0.06), n=7) for s in (-1, 1)]
    if kind == 0: sunface(m, SUN, (0, 3.9, 0.16), 0.36)
    else: m.lathe(g, [(0.42, 0), (0.42, 0.03), (0.34, 0.03), (0.34, 0)], (0, 3.9, 0.14), (90, 0, 0), n=22); [m.box(g, (0.05, 0.62, 0.02), (0, 3.9, 0.16), (0, 0, a), 0.004) for a in (0, 60, 120)]
    return m
@model
def noon__banner_red(): return banner(18, SUNW, 0)
@model
def noon__banner_blue(): return banner(19, MERI, 1)
@model
def noon__ballista():
    """Fires along +z."""
    m = M(20); [m.box(WO, (0.22, 0.24, 3.2), (s * 0.55, 0.62, 0), bevel=0.03) for s in (-1, 1)]; [m.box(WO, (1.5, 0.18, 0.2), (0, 0.62, z), bevel=0.02) for z in (-1.3, 0, 1.3)]
    for s in (-1, 1):
        for z in (-0.95, 0.95): m.push((s * 0.82, 0.55, z), (0, 0, 90)); m.lathe(WO, [(0, -0.07), (0.54, -0.07), (0.56, 0), (0.54, 0.07), (0, 0.07)], n=18); m.lathe(IR, [(0.56, -0.05), (0.585, 0), (0.56, 0.05)], n=18); m.lathe(IR, [(0.14, -0.13), (0.14, 0.13), (0, 0.14)], n=10); m.pop()
        m.box(WO, (0.16, 1.0, 0.2), (s * 0.36, 1.15, 0.3), (0, 0, s * 8), bevel=0.02); m.tube("wood:7a5a38:moss=0", curve([(s * 0.35, 1.78, 0.95), (s * 1.0, 1.80, 1.0), (s * 1.75, 1.80, 0.55)], 10), [0.10, 0.06], 7); m.tube("linen:e8dcc0", [(s * 1.72, 1.80, 0.55), (0, 1.80, -0.7)], 0.016, 5); m.lathe("linen:d0b890", [(0.10, -0.3), (0.13, 0), (0.10, 0.3)], (s * 0.34, 1.78, 0.9), n=10)
    m.box(WO, (0.34, 0.20, 3.4), (0, 1.68, 0), (-4, 0, 0), bevel=0.03); m.box(IR, (0.9, 0.46, 0.12), (0, 1.80, 1.0), bevel=0.02); m.tube("wood:c8a878:moss=0", [(0, 1.86, -0.7), (0, 1.90, 2.1)], 0.035, 6); m.lathe(IR, [(0.09, 0), (0, 0.4)], (0, 1.90, 2.1), (90, 0, 0), n=6); [m.box("leather:8a3a2a", (0.012, 0.16, 0.5), (0, 1.87, -0.4), (0, 0, a), 0.002) for a in (0, 120, 240)]; m.tube(IR, [(-0.6, 1.5, -1.4), (0.6, 1.5, -1.4)], 0.05, 7); m.hits = []; m.hit((1.9, 1.9, 3.3), base=True); return m
@model
def noon__stall():
    """A penny a minute."""
    m = M(21); m.box(WO, (0.14, 2.7, 0.14), (-0.95, 1.35, 0), (0, 0, 2), bevel=0.02); m.box(WO, (0.14, 2.7, 0.14), (0.95, 1.35, 0), (0, 0, -2), bevel=0.02); m.tube(WO, [(-1.15, 2.62, 0), (1.15, 2.62, 0)], 0.045, 7); m.box(WO, (1.7, 0.5, 0.05), (0, 2.25, 0.05), bevel=0.01, jitter=0.01)
    G = {"S": [[(0.9, 0.85), (0.6, 1.0), (0.25, 0.95), (0.1, 0.75), (0.3, 0.55), (0.7, 0.45), (0.9, 0.25), (0.7, 0.03), (0.35, 0.0), (0.05, 0.15)]], "H": [[(0.1, 0), (0.1, 1)], [(0.85, 0), (0.85, 1)], [(0.1, 0.5), (0.85, 0.52)]], "A": [[(0, 0), (0.45, 1), (0.9, 0)], [(0.2, 0.36), (0.7, 0.36)]], "D": [[(0.1, 0), (0.1, 1), (0.6, 0.9), (0.9, 0.5), (0.6, 0.08), (0.1, 0)]], "E": [[(0.85, 1), (0.1, 1), (0.1, 0), (0.88, 0)], [(0.1, 0.52), (0.7, 0.52)]]}
    for i, c in enumerate("SHADE"): [m.tube("paper:3a2a1c", [(-0.72 + i * 0.30 + x * 0.22, 2.11 + y * 0.28, 0.088) for x, y in L_], 0.018, 5) for L_ in G[c]]
    m.box(WO, (0.7, 0.08, 0.5), (0.2, 0.46, -0.9), bevel=0.02); [m.box(WO, (0.07, 0.44, 0.07), (0.2 + a, 0.22, -0.9 + b), bevel=0.01) for a in (-0.28, 0.28) for b in (-0.18, 0.18)]; m.lathe("bronze:b88a4a", [(0.10, 0), (0.16, 0.05), (0.17, 0.10), (0.14, 0.10), (0.1, 0.04), (0, 0.04)], (0.95, 0.0, 0.7), n=12); m.hit((2.1, 2.7, 0.3), base=True); return m
@model
def noon__cactus():
    m = M(22); q = np.random.default_rng(22); g = "crystal:6ec8a0"
    def arm(P, r): C = curve(P, 14); m.tube(g, C, np.r_[np.full(12, r), r * 0.8, r * 0.3], 9); [m.crystal("crystal:e8fff0", 0.22, 0.018, C[k] + d * r * 0.9, (math.degrees(math.asin(np.clip(d[2], -1, 1))) , 0, -math.degrees(math.asin(np.clip(d[0], -1, 1)))), sides=4, tip=0.9, seed=1) for k in range(1, 13) for d in [unit(V3(math.cos(a), 0.3, math.sin(a))) for a in q.random(3) * TAU]]
    arm([(0, -0.2, 0), (0, 1.5, 0), (0.05, 3.4, 0)], 0.34); arm([(0.2, 1.3, 0), (0.95, 1.4, 0.1), (1.05, 2.0, 0.1), (1.05, 2.9, 0.1)], 0.20); arm([(-0.2, 1.7, 0), (-0.8, 1.75, -0.1), (-0.9, 2.3, -0.1), (-0.88, 2.8, -0.1)], 0.18); [petal_(m, (0.05 + 0.10 * math.cos(a), 3.42, 0.10 * math.sin(a)), a) for a in np.arange(6) * TAU / 6]; m.hits = []; m.hit((0.8, 3, 0.8), base=True); return m
def petal_(m, at, a): m.push(at, (0, 90 - math.degrees(a), 0)); m.sheet("leaf:f0788a:sway=0,glow=0.1", lambda u, v: np.stack([(u - 0.5) * 0.16 * np.sin(v * math.pi * 0.9 + 0.3), v * 0.16, v * v * 0.22], -1), 4, 5, 0.008); m.pop()
@model
def noon__palm():
    """Dead of thirst, and still trying to be helpful."""
    m = M(23); q = np.random.default_rng(23); C = curve([(0, -0.4, 0), (0.3, 2.5, 0.1), (0.9, 5.0, 0.2), (1.7, 7.2, 0.2)], 26); m.tube("wood:a88458:moss=0,bumpy=1.6", C, np.interp(np.arange(26), [0, 3, 25], [0.42, 0.28, 0.2]) * (1 + 0.10 * (np.arange(26) % 2)), 10, wob=0.06)
    for i in range(15):
        a = i * TAU / 15 + q.uniform(-0.2, 0.2); L = q.uniform(2.6, 3.8); up = q.uniform(-0.2, 0.9) if i % 3 else -0.6; P = curve([C[-1], C[-1] + V3(math.cos(a) * L * 0.4, up, math.sin(a) * L * 0.4), C[-1] + V3(math.cos(a) * L * 0.85, up - 0.9, math.sin(a) * L * 0.85), C[-1] + V3(math.cos(a) * L * 0.95, up - 2.2, math.sin(a) * L * 0.95)], 14); m.tube("wood:b89a60:moss=0", P, [0.05, 0.012], 5); T = unit(np.gradient(P, axis=0)); V, F = [], []
        for k in range(2, 14):
            s0 = unit(np.cross(T[k], [0, 1, 0]))
            for s in (-1, 1): o = len(V); w = 0.75 * math.sin((k / 14) ** 0.7 * math.pi) + 0.12; d = unit(s0 * s + T[k] * 0.7 + V3(0, -0.45, 0)) * w; h = T[k] * 0.06; V += [P[k] - h, P[k] + h, P[k] + d]; F += [[o, o + 1, o + 2], [o + 2, o + 1, o]]
        m.add(("leaf:c8a858", "leaf:b0944a", "leaf:9a9a50")[i % 3], V, F, tone=q.uniform(0.3, 0.7), sway=0.2)
    [m.rock("wood:7a5230:moss=0", (0.30, 0.34, 0.30), C[-1] + V3(math.cos(a) * 0.3, -0.25, math.sin(a) * 0.3), seed=i, n=7, facet=False) for i, a in enumerate((0.4, 2.2, 4.1))]; m.hits = []; m.hit((0.7, 5, 0.7), (0.3, 0, 0), base=True); return m
@model
def noon__tea():
    """The mess of the Sunward Third: one kettle, thirty cups, no tea."""
    m = M(24); q = np.random.default_rng(24); m.box(WO, (2.6, 0.07, 1.0), (0, 0.80, 0), bevel=0.02); [m.box(WO, (0.09, 0.8, 0.09), (a, 0.4, b), bevel=0.01) for a in (-1.15, 1.15) for b in (-0.38, 0.38)]; m.sheet("linen:f0e4cc", lambda u, v: np.stack([(u - 0.5) * 2.0, 0.842 - 0.0 * v, (v - 0.5) * 0.8], -1), 4, 4, 0.006); cp = "silver:e8e4d8"
    for i in range(14): x, z = q.uniform(-1.1, 1.1), q.uniform(-0.38, 0.38); m.lathe(cp, [(0.03, 0), (0.05, 0.03), (0.055, 0.08), (0.048, 0.08), (0, 0.03)], (x, 0.84, z), n=9)
    m.lathe("bronze:c8883a:rough=0.3", [(0.16, 0), (0.24, 0.12), (0.22, 0.26), (0.10, 0.34), (0.12, 0.37), (0.03, 0.42), (0.05, 0.46), (0, 0.48)], (-0.5, 0.84, 0), n=16); m.tube("bronze:c8883a", curve([(-0.28, 0.95, 0), (-0.12, 1.0, 0), (-0.06, 1.14, 0)], 7), [0.04, 0.02], 7); m.tube(IR, curve([(-0.62, 1.18, 0), (-0.5, 1.38, 0), (-0.36, 1.18, 0)], 9), 0.016, 5)
    [m.tube(WO, [(1.9 + math.cos(a) * 0.5, 0, 0.2 + math.sin(a) * 0.5), (1.9, 1.7, 0.2)], 0.035, 6) for a in (0.3, 2.4, 4.5)]; m.tube(IR, [(1.9, 1.65, 0.2), (1.9, 0.85, 0.2)], 0.012, 4); m.lathe(IR, [(0.14, 0.5), (0.24, 0.6), (0.25, 0.8), (0.22, 0.84), (0, 0.6)], (1.9, 0, 0.2), n=14); [m.tube("wood:4a3222:moss=0", [(1.9 + math.cos(a) * 0.35, 0.05, 0.2 + math.sin(a) * 0.35), (1.9 - math.cos(a) * 0.1, 0.16, 0.2 - math.sin(a) * 0.1)], 0.05, 6) for a in np.arange(5) * TAU / 5]; m.rock("glow:ff9a40:glow=1.5", (0.3, 0.12, 0.3), (1.9, 0.08, 0.2), seed=1, n=5)
    [m.box("wood:8a6a44:moss=0", (0.7, 0.42, 0.5), p, (0, r_, 0), 0.02) for p, r_ in (((-1.9, 0.21, -0.2), 10), ((-1.85, 0.21, 0.6), -14))]; m.hits = []; m.hit((2.6, 0.9, 1.0), base=True); m.hit((0.8, 1, 0.8), (1.9, 0, 0.2), base=True); return m
@model
def noon__chest():
    """It says TEA on it."""
    m = M(25); w = "wood:a87a48:moss=0"; m.box(w, (1.15, 0.72, 0.8), (0, 0.38, 0), bevel=0.02, jitter=0.01); [m.box(IR, (1.17, 0.06, 0.82), (0, y, 0), bevel=0.008) for y in (0.08, 0.68)]; [m.box(IR, (0.06, 0.74, 0.82), (s * 0.56, 0.38, 0), bevel=0.008) for s in (-1, 1)]; bl = "paper:3a2418"
    for s_, x, y in (((0.22, 0.05, 0.02), -0.28, 0.52), ((0.05, 0.30, 0.02), -0.28, 0.38), ((0.05, 0.30, 0.02), -0.08, 0.38), ((0.18, 0.05, 0.02), 0.0, 0.52), ((0.14, 0.05, 0.02), -0.01, 0.38), ((0.18, 0.05, 0.02), 0.0, 0.25)): m.box(bl, s_, (x, y, 0.405), bevel=0.003)
    [m.box(bl, (0.05, 0.31, 0.02), (0.28 + s * 0.065, 0.38, 0.405), (0, 0, s * 22 * 1), 0.003) for s in (-1, 1)]; m.box(bl, (0.13, 0.04, 0.02), (0.28, 0.33, 0.405), bevel=0.003); m.hit((1.1, 0.7, 0.8), base=True); return m
def dome(m, at, r, mat, rib, n=16, tip=2.6):
    m.push(at); P = [(r * math.cos(a) * (1 + 0.10 * math.sin(a * 2)), r * 1.12 * math.sin(a)) for a in np.linspace(0, math.pi / 2 * 0.985, 13)]; m.lathe(mat, P, n=n * 2); [m.tube(rib, [(p[0] * math.cos(a) * 1.01, p[1], p[0] * math.sin(a) * 1.01) for p in P], 0.018 * r + 0.04, 5) for a in np.arange(n) * TAU / n]; m.lathe(rib, [(r * 1.04, -0.35), (r * 1.10, 0), (r * 1.02, 0.25)], n=n * 2); m.lathe(rib, [(r * 0.10, r * 1.10), (r * 0.16, r * 1.16), (r * 0.05, r * 1.2), (r * 0.03, r * 1.2 + tip), (0, r * 1.2 + tip + 0.2)], n=10); return m.pop()
@model
def great__sun_palace():
    """The Prince's house: mirrors outside as well as in. A hundred metres across. The door (4.4 m) stands at z = 8.6, facing +z, sill at y = 3.0."""
    m = M(26); S = dict(SUN); Y = 3.0; m.ao_min = 0.66; W0, TR, DK = SUN["wall"], SUN["trim"], SUN["dark"]; PV = "stone:f0dcb0:moss=0,bumpy=0.3"
    m.box(PV, (104, Y, 30), (0, Y / 2, -5.0), bevel=0.1); m.hit((104, Y, 30), (0, 0, -5.0), base=True); stairs(m, PV, 22.0, 18, (0, 0, 17.6), 0, Y / 18, 0.42)
    for s in (-1, 1): m.box(PV, (2.0, 3.6, 9.0), (s * 12.2, 1.8, 13.6), bevel=0.12); m.hit((2.0, 3.6, 9.0), (s * 12.2, 0, 13.6), base=True); m.push((s * 12.2, 3.6, 16.2)); m.lathe(TR, [(0.8, 0), (0.7, 0.3), (0.2, 0.5), (0.16, 2.0), (0.4, 2.3), (0, 2.5)], n=14); sunface(m, SUN, (0, 3.4, 0), 1.15); m.pop(); [m.box(TR, (40, 0.3, 0.5), (s * 32, Y - 0.1, 10.2), bevel=0.04)]
    m.push((0, Y, 0))
    # the middle: a round front with a great mirror over the door
    H0 = 17.0; m.push((0, 0, 8), (0, 90, 0)); wallface(m, S, 24.0, lambda z: H0 + 0 * z, Hole(5.0, 0, 5.4, 7.9, 0.0), 0.0, 1.8, 24); m.pop(); m.hit((9.4, H0, 2), (-7.3, 0, 7.1), base=True); m.hit((9.4, H0, 2), (7.3, 0, 7.1), base=True)
    for x in (-11.4, -8.6, -5.4, 5.4, 8.6, 11.4): m.push((x, 0, 9.7)); m.box(PV, (1.7, 0.5, 1.7), (0, 0.25, 0), bevel=0.05); m.lathe(DK if abs(x) != 8.6 else W0, [(0.74, 0.5), (0.74, 0.75), (0.60, 0.9), (0.56, 11.8), (0.60, 12.2)], n=20, flute=0); m.lathe(TR, [(0.80, 0.5), (0.82, 0.7), (0.64, 0.92)], n=20); m.lathe(TR, [(0.58, 12.0), (0.72, 12.3), (1.0, 13.0), (1.0, 13.25), (0, 13.3)], n=20); m.hit((1.4, 12, 1.4), base=True); m.pop()
    m.box(W0, (26, 1.4, 3.6), (0, 14.0, 9.0), bevel=0.06); m.box(TR, (26.4, 0.34, 4.0), (0, 14.85, 9.0), bevel=0.05); m.prism(W0, [(-13, 15.0), (13, 15.0), (0, 21.4)], 3.0, (0, 0, 8.8), bevel=0.08); [m.tube(TR, [(s * 13.3, 15.0, 10.4), (0, 21.8, 10.4)], 0.34, 7) for s in (-1, 1)]; m.push((0, 17.5, 10.45)); m.lathe(TR, [(2.35, 0), (2.35, 0.35), (1.95, 0.45), (1.95, 0.1)], rot=(90, 0, 0), n=40); m.lathe(MIRROR, [(0, 0.2), (1.95, 0.12)], rot=(90, 0, 0), n=40); [m.prism(TR, [(-0.24, 0), (0.24, 0), (0, 1.3 if i % 2 else 0.8)], 0.14, (math.sin(a) * 2.3, math.cos(a) * 2.3, 0.15), (0, 0, -math.degrees(a)), 0.02) for i, a in enumerate(np.arange(24) * TAU / 24) if abs(math.sin(a)) * 3.4 < 9 and math.cos(a) > -0.75]; m.pop()
    for k, (w, z) in enumerate(((5.0, 8.1), (6.2, 8.5), (7.4, 8.9))): m.tube(TR if k % 2 == 0 else W0, [(-w / 2, 0, z), (-w / 2, 5.4, z)] + [(u * w / 2, 5.4 + (2.5 + 0.6 * k) * math.sqrt(max(0, 1 - u * u)), z) for u in np.linspace(-0.98, 0.98, 21)] + [(w / 2, 5.4, z), (w / 2, 0, z)], 0.28, 7)
    sunface(m, SUN, (0, 10.6, 8.6), 1.1); leaf(m, S, 5.0, 5.4, 7.9, (0, 0, 6.9), 0); m.hits = m.hits[:-1]; m.hit((5, 8, 0.5), (0, 0, 6.7), base=True)
    # the great dome on its drum, and four little ones
    m.lathe(W0, [(10.4, H0 - 0.2), (10.4, H0 + 5.4)], (0, 0, -5), n=48); m.lathe(TR, [(10.4, H0 + 5.2), (11.0, H0 + 5.5), (11.0, H0 + 5.9), (10.2, H0 + 6.0)], (0, 0, -5), n=48)
    for i in range(20): a = i * TAU / 20; m.push((math.sin(a) * 10.45, H0, -5 + math.cos(a) * 10.45), (0, math.degrees(a), 0)); pane(m, S, 1.7, 3.0, 4.0, (0, 0.6, 0.02), 0, glow="glow:fff0c0:glow=%s", lit=1.0); m.lathe(DK, [(0.24, 0), (0.20, 5.1)], (1.62, 0, 0.12), n=9); m.pop()
    dome(m, (0, H0 + 6.0, -5), 10.4, "gold:f0c054:bumpy=0.15,rough=0.28", TR, 20, 5.0)
    for s in (-1, 1):
        # wings: tall mirrors between red columns
        for i in range(5):
            x = s * (15.6 + i * 6.4); m.push((x, 0, 5.0), (0, 90, 0)); wallface(m, S, 6.4, lambda z: 12.0 + 0 * z, Hole(3.8, 0.8, 7.2, 9.1, 0.0), 0.0, 0.7, 10); m.pop(); m.prism(MIRROR, [(-1.9, 0.8), (1.9, 0.8), (1.9, 7.2)] + [(1.9 * c, 7.2 + 1.9 * math.sqrt(max(0, 1 - c * c))) for c in np.linspace(0.95, -0.95, 13)] + [(-1.9, 7.2)], 0.06, (x, 0, 4.52), bevel=0.004); m.tube(TR, [(x - 2.0, 0.8, 5.08), (x - 2.0, 7.2, 5.08)] + [(x + 2.0 * u, 7.2 + 2.0 * math.sqrt(max(0, 1 - u * u)), 5.08) for u in np.linspace(-0.97, 0.97, 15)] + [(x + 2.0, 7.2, 5.08), (x + 2.0, 0.8, 5.08)], 0.17, 6); m.box(TR, (4.6, 0.24, 0.5), (x, 0.7, 5.15), bevel=0.04); [m.tube(TR, [(x - 1.9, y, 4.62), (x + 1.9, y, 4.62)], 0.05, 5) for y in (2.9, 5.0, 7.1)]; m.tube(TR, [(x, 0.8, 4.62), (x, 9.0, 4.62)], 0.05, 5)
            bx = s * (12.4 + i * 6.4); m.push((bx, 0, 5.7)); m.lathe(DK, [(0.62, 0), (0.62, 0.4), (0.44, 0.55), (0.40, 10.0)], n=16); m.lathe(TR, [(0.42, 9.9), (0.72, 10.6), (0.72, 10.85), (0, 10.9)], n=16); m.pop(); m.box(W0, (6.4, 0.9, 1.4), (x, 11.5, 5.3), bevel=0.05); m.box(TR, (6.5, 0.24, 1.7), (x, 12.05, 5.3), bevel=0.04)
            for j in range(4): bx2 = x + (j - 1.5) * 1.6; m.lathe(W0, [(0.20, 12.1), (0.12, 12.4), (0.22, 12.8), (0.10, 13.2)], (bx2, 0, 5.6), n=9)
            m.box(TR, (6.4, 0.18, 0.4), (x, 13.28, 5.6), bevel=0.03)
        m.hit((32, 12, 1.4), (s * 28.4, 0, 4.4), base=True); m.box(W0, (32.4, 0.5, 14), (s * 28.4, 11.9, -2.4), bevel=0.05)
        # corner towers
        for tx, r, h, tz in ((48.2, 4.4, 19.0, 2.0), (28.4, 3.4, 13.2, -6.0)):
            m.push((s * tx, 0, tz)); m.lathe(W0, [(r + 0.3, 0), (r + 0.3, 0.8), (r, 1.0), (r, h)], n=28); m.lathe(TR, [(r, h * 0.55), (r + 0.25, h * 0.56), (r + 0.25, h * 0.58), (r, h * 0.59)], n=28); m.lathe(TR, [(r, h - 0.4), (r + 0.5, h), (r + 0.5, h + 0.4), (r - 0.2, h + 0.5)], n=28); m.hit((r * 1.7, h, r * 1.7), base=True) if tz > 0 else None
            for i in range(8): a = i * TAU / 8 + TAU / 16; m.push((math.sin(a) * (r + 0.02), h * 0.62, math.cos(a) * (r + 0.02)), (0, math.degrees(a), 0)); pane(m, S, 1.3, 3.2, 4.0, (0, 0.4, 0.02), 0, glow="glow:fff0c0:glow=%s", lit=1.0) if h > 15 else None; m.pop()
            dome(m, (0, h + 0.5, 0), r * 0.96, "gold:f0c054:bumpy=0.15,rough=0.28", TR, 12, 2.2); m.pop()
    m.pop(); return m

if __name__ == "__main__":
    t = 0
    for k, f in ALL.items():
        if len(sys.argv) > 1 and not any(a in k for a in sys.argv[1:]): continue
        try: o = f()
        except Exception as e: import traceback; print("FAILED", k); traceback.print_exc(limit=-2); continue
        o, ex = o if isinstance(o, tuple) else (o, None); t += save(k, o, extras=ex)
    print("total", t)
