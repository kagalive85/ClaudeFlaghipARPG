"""What people keep round their houses: vegetable plots, flowers, firewood, washing and bees.
Usage: village.py [name ...]   (no names builds all)"""
import sys, math, numpy as np
from solid import *
from props import ST, SD, SL, WD, WM, WL, IR, MO, EARTH, cs, curve, save
ALL = {}
def model(f): ALL[f.__name__.replace("__", "/")] = f; return f
STRAW = "wood:cfa552"


def leaf(m, mat, p, yaw, L, W, up=0.7, droop=0.9, cup=0.3, n=4, tone=0.5):
    """A leaf that springs from p, rises, spreads and bends over."""
    c, s = cs(yaw)
    def f(u, v): w = W * np.sin(np.clip(v * 2.75 + 0.22, 0, math.pi)) * (0.5 - u); r = L * np.sin(v * 1.45); return np.stack([p[0] + s * r + c * w, p[1] + L * (up * np.sin(v * 1.7) - droop * 0.5 * v ** 3) + cup * np.abs(u - 0.5) * W * np.sin(v * 3.0), p[2] + c * r - s * w], -1)
    m.sheet(mat, f, 2, n, 0, tone, lambda u, v: v * 0.3)


def ridge(m, x0, x1, z, w=0.62, h=0.15, seed=0):
    """A drawn-up row of soil along x."""
    r = np.random.default_rng(seed).uniform(0, 6, 3); m.sheet(EARTH, lambda u, v: np.stack([x0 + (x1 - x0) * u, h * np.sin(v * math.pi) * (1 + 0.16 * np.sin(u * 23 + r[0]) + 0.1 * np.sin(u * 51 + v * 9 + r[1])) * np.minimum(1, np.minimum(u, 1 - u) * 14 + 0.25) - 0.015, z - (v - 0.5) * w * (1 + 0.08 * np.sin(u * 17 + r[2]))], -1), 34, 7, 0, 0.45)


def furrow(m, half=2.0, w=0.86, h=0.14, seed=0):
    """Four metres of a long row. The ends run out under the next piece, so a row of any length has no seams."""
    r = np.random.default_rng(seed).uniform(0, 6, 4); e = 0.34
    def f(u, v):
        x = -(half + e) + 2 * (half + e) * u; q = np.clip((half + e - np.abs(x)) / e, 0, 1) ** 0.6; k = np.sin(np.clip(u, 0, 1) * math.pi)
        y = h * np.sin(v * math.pi) ** 0.8 * (1 + k * (0.15 * np.sin(x * 4.9 + r[0]) + 0.12 * np.sin(x * 11 + v * 8 + r[1]))) * q - 0.02; return np.stack([x, y, -(v - 0.5) * w * (1 + k * 0.09 * np.sin(x * 3.7 + r[2]) + k * 0.05 * np.sin(x * 9 + r[3]))], -1)
    m.sheet(EARTH, f, 26, 6, 0, 0.42)


def turnip(m, p, R, r, greens=7, tint=("leaf:64843a", "leaf:7a9440", "leaf:55763a"), tilt=8, L=1.0):
    """Shoulders out of the ground, the way they come up by themselves."""
    m.push(p, (r.uniform(-tilt, tilt), r.random() * 360, r.uniform(-tilt, tilt)))
    m.lathe("leaf:8c4f78:rough=0.55", [(0, R * 0.74), (R * 0.40, R * 0.76), (R * 0.82, R * 0.52), (R, R * 0.12)], n=9, crease=70); m.lathe("leaf:e2d4c4:rough=0.6", [(R, R * 0.12), (R * 0.95, -R * 0.40), (R * 0.62, -R * 0.95)], n=9, crease=70)
    for i in range(greens): leaf(m, tint[int(r.integers(len(tint)))], (0, R * 0.66, 0), i * 360 / greens + r.uniform(-16, 16), r.uniform(0.20, 0.30) * L, r.uniform(0.10, 0.15) * L, r.uniform(1.35, 1.9), r.uniform(0.8, 1.5), 0.35, 3, 0.36 + 0.08 * (i % 4))
    m.pop()


def pulled(m, p, R, r):
    """One that somebody had out of the ground and thought better of."""
    m.push(p, (r.uniform(62, 86), r.random() * 360, 0)); m.lathe("leaf:8c4f78:rough=0.55", [(0, R * 0.74), (R * 0.40, R * 0.76), (R * 0.82, R * 0.52), (R, R * 0.12)], n=9, crease=70)
    m.lathe("leaf:e2d4c4:rough=0.6", [(R, R * 0.12), (R * 0.92, -R * 0.42), (R * 0.40, -R * 0.95), (R * 0.10, -R * 1.5), (0, -R * 2.3)], n=9, crease=70)
    for i in range(5): leaf(m, "leaf:8a8a3c", (0, R * 0.66, 0), i * 72 + r.uniform(-16, 16), r.uniform(0.12, 0.17), 0.10, 2.0, 0.6, 0.3, 3, 0.4)
    m.pop()


@model
def make__turnip_row_1():
    """Four metres along x, as the farmer would like it."""
    m = M(211); r = np.random.default_rng(31); furrow(m, seed=1)
    for i in range(11): turnip(m, (-1.82 + i * 0.364 + r.uniform(-0.05, 0.05), 0.105, r.uniform(-0.04, 0.04)), r.uniform(0.062, 0.088), r, int(r.integers(6, 9)), L=r.uniform(0.85, 1.2))
    return m


@model
def make__turnip_row_2():
    """Four metres along x with gaps, some of it going yellow."""
    m = M(212); r = np.random.default_rng(32); furrow(m, seed=2)
    for i in range(11):
        if i in (3, 7, 8): continue
        turnip(m, (-1.82 + i * 0.364 + r.uniform(-0.06, 0.06), 0.105, r.uniform(-0.05, 0.05)), r.uniform(0.055, 0.092), r, int(r.integers(5, 8)), ("leaf:64843a", "leaf:9a9a42", "leaf:b8953c") if i in (0, 5, 9) else ("leaf:64843a", "leaf:7a9440"), 12, r.uniform(0.7, 1.15))
    pulled(m, (0.92, 0.12, 0.30), 0.075, r); m.rock(EARTH, (0.16, 0.10, 0.14), (-0.70, 0.10, 0.06), seed=3, n=5, lump=0.2, facet=False)
    return m


@model
def make__turnip_row_3():
    """Four metres along x that something has been through."""
    m = M(213); r = np.random.default_rng(33); furrow(m, h=0.10, w=1.0, seed=3)
    for x in (-1.45, 0.35, 1.72): turnip(m, (x, 0.08, r.uniform(-0.05, 0.05)), r.uniform(0.055, 0.08), r, 5, ("leaf:64843a", "leaf:9a9a42"), 22, r.uniform(0.6, 0.9))
    for x, z in ((-0.85, 0.34), (0.95, -0.30), (0.10, 0.42)): pulled(m, (x, 0.07, z), r.uniform(0.06, 0.085), r)
    for i in range(9): k = r.uniform(0.07, 0.17); m.rock(EARTH, (k, k * 0.7, k * 0.9), (r.uniform(-1.9, 1.9), 0.03 + k * 0.25, r.uniform(-0.55, 0.55)), (0, r.random() * 360, 0), seed=i, n=5, lump=0.22, facet=False)
    for i in range(7): x, z, a = r.uniform(-1.8, 1.8), r.uniform(-0.6, 0.6), r.random() * TAU; m.tube(STRAW, [(x, 0.07, z), (x + 0.16 * math.cos(a), 0.085, z + 0.16 * math.sin(a))], 0.006, 3, caps=False)
    return m


def cabbage(m, p, R, tint, r):
    m.rock(tint, (R * 1.25, R * 1.15, R * 1.25), (p[0], p[1] + R * 0.55, p[2]), (0, r.random() * 360, 0), seed=int(r.integers(99)), n=7, lump=0.12, facet=False, tone=0.75)
    for i in range(9): leaf(m, tint, p, i * 40 + r.uniform(-9, 9) + (i > 5) * 20, R * r.uniform(1.15, 1.45) * (0.8 if i > 5 else 1), R * 1.15, 0.85 if i > 5 else 0.55, 0.7, 0.35, 4, 0.35 + 0.1 * (i % 3))


@model
def make__plot_cabbage():
    """Three rows: cabbages, leeks, red cabbages. 3.8 m by 2.7 m."""
    m = M(201); r = np.random.default_rng(21); m.hit((3.6, 0.12, 2.4), (0, 0, 0), base=True)
    for i, z in enumerate((-0.9, 0.0, 0.9)): ridge(m, -1.9, 1.9, z, seed=i)
    for z, t in ((-0.9, "leaf:7f9a4a"), (0.9, "leaf:6a5470")):
        for i in range(7):
            if (i, z) == (4, 0.9): continue   # somebody had soup
            cabbage(m, (-1.62 + i * 0.54 + r.uniform(-0.04, 0.04), 0.10, z + r.uniform(-0.04, 0.04)), r.uniform(0.17, 0.225), t, r)
    for i in range(15):
        x = -1.72 + i * 0.245; m.tube("leaf:dfe6c4", [(x, 0.08, 0), (x, 0.24, 0)], [0.026, 0.022], 6, 0.8)
        for k in range(5): leaf(m, "leaf:5a7a48", (x, 0.22, 0), r.random() * 360, r.uniform(0.30, 0.42), 0.055, 1.25, 1.1, 0.5, 4, 0.4 + 0.06 * k)
    return m


@model
def make__plot_pumpkin():
    """A heap with its pumpkins and their wandering vines."""
    m = M(202); r = np.random.default_rng(22); m.rock(EARTH, (3.6, 0.36, 2.6), (0, 0.0, 0), seed=5, n=16, lump=0.16, facet=False)
    P = [(-1.05, 0.55, 0.40), (0.05, -0.55, 0.47), (1.15, 0.35, 0.34), (-0.35, 0.95, 0.26), (0.85, 1.0, 0.30), (-1.3, -0.45, 0.28), (1.25, -0.6, 0.22), (0.45, 0.35, 0.2)]
    for i, (x, z, R) in enumerate(P):
        col = ("leaf:c4590f:rough=0.5", "leaf:b0430c:rough=0.5", "leaf:cc7218:rough=0.5", "leaf:76883a:rough=0.55")[(i * 3) % 4 if i != 1 else 0]; y = 0.10 + 0.05 * (1 - abs(x) / 1.6); q = r.random() * 6
        def f(u, v, R=R, x=x, z=z, y=y, q=q): a = u * TAU; b = v * math.pi; k = 1 - 0.13 * (1 - np.abs(np.cos(a * 5 + q))) ** 1.6 * np.sin(b) ** 0.5; s = np.sin(b) * R * k; return np.stack([x + s * np.sin(a), y + 0.74 * R * (1 - np.cos(b)) + 0.10 * R * np.sin(b) ** 6 - 0.20 * R * np.exp(-((b - math.pi) / 0.42) ** 2), z + s * np.cos(a)], -1)
        m.sheet(col, f, 40, 12, 0, 0.6, None, 0.0); t = 1.30 * R + y; m.tube("leaf:7a7a42", [(x, t - 0.04, z), (x + 0.02, t + R * 0.16, z + 0.01), (x + R * 0.16, t + R * 0.30, z + R * 0.1)], [R * 0.15, R * 0.09, R * 0.10], 6, 0.5); m.hit((R * 1.5, R * 1.3, R * 1.5), (x, y, z), base=True)
    for i in range(7):
        a = i * 51 + 12; L = [(0.1 + 0.32 * k * math.sin(math.radians(a + 22 * math.sin(k * 1.1 + i))), 0.0, 0.32 * k * math.cos(math.radians(a + 22 * math.sin(k * 1.1 + i))) * 0.72) for k in range(1, 7)]; Q = [(x, 0.155 * max(0.0, 1 - (x / 1.95) ** 2 - (z / 1.42) ** 2) + 0.045, z) for x, _, z in L]; m.tube("leaf:6c7a34", curve(Q, 18), 0.014, 5)
        for k, p in enumerate(Q[1:]):
            for q in (-1, 1):
                if r.random() < 0.72: b = a + q * r.uniform(45, 95); leaf(m, ("leaf:5f7a30", "leaf:7a8a34", "leaf:b0903a")[int(r.integers(3))], p, b, r.uniform(0.24, 0.40), r.uniform(0.26, 0.38), 0.85, 0.7, 0.18, 4, r.uniform(0.35, 0.6))
    return m


@model
def make__plot_beans():
    """Three tents of bean poles, nearly picked over."""
    m = M(203); r = np.random.default_rng(23); m.hit((3.0, 0.12, 1.2), (0, 0, 0), base=True); ridge(m, -1.9, 1.9, -0.36, 0.7, seed=7); ridge(m, -1.9, 1.9, 0.36, 0.7, seed=8)
    for j, x in enumerate((-1.25, 0.0, 1.25)):
        top = V3(x + 0.03, 1.95, 0.0); m.hit((0.5, 1.9, 0.5), (x, 0, 0), base=True)
        for i in range(6):
            c, s = cs(i * 60 + j * 17); b = V3(x + s * 0.50, 0.03, c * 0.50); e = top + (top - b) * 0.12; m.tube(WL if i % 2 else WM, [b, (b + top) / 2 + V3(r.uniform(-0.02, 0.02), 0, r.uniform(-0.02, 0.02)), e], [0.018, 0.012], 5, wob=0.2, seed=i)
            T = np.linspace(0.02, 0.98 - 0.25 * r.random(), 16); V = [b + (top - b) * t + V3(math.sin(t * 34) * 0.035, 0, math.cos(t * 34) * 0.035) for t in T]; m.tube("leaf:6c7a34", V, 0.008, 4)
            for k, p in enumerate(V[1:]):
                if r.random() < 0.85: leaf(m, ("leaf:6a8a34", "leaf:8a9a3a", "leaf:c49a3a")[int(min(2, r.integers(4)))], p, r.random() * 360, r.uniform(0.12, 0.19), r.uniform(0.11, 0.16), 0.5, 1.3, 0.2, 3, r.uniform(0.35, 0.65))
                if r.random() < 0.16: m.lathe("leaf:c8402a", [(0, 0.045), (0.028, 0.02), (0.012, 0)], p + V3(0, 0.03, 0.03), (r.uniform(-60, 60), 0, 0), n=6)
                if r.random() < 0.18: m.tube("leaf:a8a24a", [p, p + V3(0.01, -0.09, 0.02), p + V3(0.03, -0.17, 0.02)], [0.011, 0.005], 5, 0.7)
        m.tube("linen:b89a64", [top + V3(0.045 * math.cos(a), 0.012 * a - 0.03, 0.045 * math.sin(a)) for a in np.linspace(0, TAU * 2, 20)], 0.008, 4)
    return m


@model
def make__flowerbed():
    """Two metres of autumn flowers for the foot of a house wall. The wall is on the side of -z."""
    m = M(204); r = np.random.default_rng(24); m.sheet(EARTH, lambda u, v: np.stack([(u - 0.5) * 2.1, 0.09 * np.sin(np.minimum(v * 1.35, 1) * math.pi * 0.5 + (v > 0.74) * 0) * np.minimum(1, np.minimum(u, 1 - u) * 12) + 0.012 * np.sin(u * 40), 0.52 - v * 0.52], -1), 22, 6, 0, 0.45)
    for i in range(9): m.rock(ST if i % 2 else SD, (0.27, 0.15, 0.16), (-1.0 + i * 0.25, 0.04, 0.53 + r.uniform(-0.02, 0.02)), (0, r.random() * 60, 0), seed=i, n=5)
    for i in range(17):
        x, z = -0.94 + (i % 9) * 0.235 + r.uniform(-0.05, 0.05), 0.17 + 0.20 * (i // 9) + r.uniform(-0.04, 0.04); k = i % 4; h = (0.52, 0.34, 0.62, 0.40)[k] * r.uniform(0.85, 1.12) * (1.15 if i < 9 else 0.8); col = ("leaf:7a5aa0", "leaf:e0922a", "leaf:b8402c", "leaf:eee2c8")[k]
        for q in range(5): leaf(m, "leaf:5a7434" if q % 2 else "leaf:6f8438", (x, 0.06, z), r.random() * 360, r.uniform(0.14, 0.24), 0.07, 1.0, 0.9, 0.3, 3, r.uniform(0.35, 0.55))
        for q in range(3 if k != 2 else 2):
            a = r.random() * 360; c, s = cs(a); e = V3(x + s * 0.07 * (q + 0.5), h * (1 - 0.13 * q), z + c * 0.07 * (q + 0.5)); m.tube("leaf:5f7436", [(x, 0.06, z), (x + s * 0.02, h * 0.55, z + c * 0.02), e], 0.006, 4); R = 0.058 if k != 2 else 0.072; m.push(e, (r.uniform(-25, 40), r.uniform(-40, 40), 0)); m.lathe(col, [(R, 0.012), (R * 0.62, 0.022), (0.016, 0.004), (0, 0.0)], n=9, crease=20, tone=0.7); m.lathe("leaf:c98a2a" if k != 1 else "leaf:7a4a22", [(0.021, 0.008), (0.016, 0.024), (0, 0.028)], n=7); m.pop()
    return m


@model
def make__woodpile():
    """Firewood under a lean-to roof, for the side of a house. The wall is on the side of -z."""
    m = M(205); r = np.random.default_rng(25); m.hit((2.7, 1.7, 0.95), (0, 0, 0.45), base=True); m.hit((0.55, 0.55, 0.55), (2.05, 0, 0.75), base=True)
    for x in (-1.3, 1.3): m.box(WD, (0.10, 1.52, 0.10), (x, 0, 0.86), bevel=0.012, base=True); m.box(WD, (0.10, 1.80, 0.10), (x, 0, 0.08), bevel=0.012, base=True); m.box(WD, (0.08, 0.08, 0.95), (x, 0.06, 0.47), bevel=0.012)
    m.box(WM, (2.7, 0.05, 0.05), (0, 0.055, 0.2), bevel=0.01); m.box(WM, (2.7, 0.05, 0.05), (0, 0.055, 0.74), bevel=0.01); y = 0.17
    for j in range(7):
        x = -1.18 + (j % 2) * 0.09
        while x < 1.16 - (j == 6) * 0.9:
            R = r.uniform(0.078, 0.108); q = x + R; z0, z1 = r.uniform(0.10, 0.16), r.uniform(0.78, 0.86); n = 7 if r.random() < 0.6 else 3; a = r.random() * TAU; m.tube((WD, WM, "wood:5a4636")[int(r.integers(3))], [(q, y, z0), (q, y + r.uniform(-0.012, 0.012), z1)], R * (1.0 if n > 3 else 1.12), n, 0.4, wob=0.10, seed=int(r.integers(99)))
            d = m.lathe("wood:c79a62", [(R * 0.90, 0), (R * 0.45, 0.004), (0, 0.006)], (q, y, z1 + 0.002), (90, 0, r.random() * 90), n=max(n, 7), tone=r.uniform(0.35, 0.75)) if n > 3 else None; x += R * 1.95
        y += 0.165
    m.push((0, 1.70, 0.50), (17, 0, 0))
    for i in range(9): m.box(WL if i % 3 else WM, (0.315, 0.035, 1.30), (-1.30 + i * 0.325, 0.012 * (i % 2), 0), (0, r.uniform(-1.2, 1.2), 0), 0.008, jitter=0.02)
    for q in (-1.0, 0.7): m.rock(MO, (0.6, 0.06, 0.45), (q, 0.03, -0.2 + 0.3 * q), seed=3, n=7, lump=0.3, facet=False)
    m.pop(); m.lathe(WD, [(0.30, 0), (0.27, 0.12), (0.255, 0.46), (0.24, 0.48)], (2.05, 0, 0.75), n=14, wob=0.05); m.lathe("wood:b58a58", [(0.24, 0.48), (0.12, 0.485), (0, 0.487)], (2.05, 0, 0.75), n=14, tone=0.6)
    m.tube(WM, [(2.02, 0.50, 0.70), (1.72, 1.02, 0.52)], [0.018, 0.022], 7); m.push((2.03, 0.52, 0.71), (0, 30, -30)); m.prism(IR, [(-0.05, -0.05), (0.06, -0.09), (0.06, 0.07), (-0.05, 0.04)], 0.035, bevel=0.006); m.pop()
    for i in range(7): m.tube("wood:c79a62", [(1.75 + r.uniform(-0.3, 0.6), 0.03, 1.15 + r.uniform(-0.25, 0.4)), (1.75 + r.uniform(-0.3, 0.6), 0.05, 1.25 + r.uniform(-0.25, 0.4))], 0.03, 3, 0.6)
    return m


@model
def make__washing():
    """A line of washing that has been nearly dry for three hundred years."""
    m = M(206); [m.hit((0.16, 2.2, 0.16), (x, 0, 0), base=True) for x in (-2.35, 2.35)]
    for s in (-1, 1): m.tube(WM, [(2.35 * s, -0.05, 0), (2.36 * s, 1.2, 0.01), (2.40 * s, 2.25, 0)], [0.055, 0.045], 7, wob=0.18, seed=s + 2); m.box(WD, (0.07, 0.07, 0.62), (2.39 * s, 2.12, 0), bevel=0.012); m.tube("linen:b89a64", [(2.39 * s, 2.12, 0.25), (2.95 * s, 0.02, 0.45)], 0.009, 4); m.box(WD, (0.05, 0.22, 0.05), (2.95 * s, 0.05, 0.45), (0, 0, 20 * s), 0.008)
    y = lambda x: 2.13 - 0.16 * (1 - (x / 2.39) ** 2); [m.rope("linen:b89a64", (-2.39, 2.13, z), (2.39, 2.13, z), 0.16, 0.009, 20) for z in (-0.25, 0.25)]
    def hang(mat, x, w, h, z, seed, folds=3, taper=0.0): m.cloth(mat, w, h, (x, y(x) + 0.012, z), None, folds, 0.022, taper, seed, sway=0.0); [m.box(WL, (0.018, 0.075, 0.03), (x + q * w * 0.42, y(x) + 0.012, z), bevel=0.004) for q in (-1, 1)]
    hang("linen:efe7d6", -1.42, 1.35, 1.22, 0.25, 1, 4); hang("linen:b9c7cf", 0.18, 0.95, 0.80, 0.25, 2); hang("cloth:8e4a32", 1.42, 1.05, 1.02, 0.25, 5); hang("linen:e8dcc0", -0.55, 0.85, 0.62, -0.25, 3); hang("wool:55663a", 1.0, 0.8, 0.95, -0.25, 4)
    x = -1.72; m.push((x, y(x) - 0.02, -0.25)); m.prism("linen:d9cdb0", [(-0.24, 0.0), (-0.12, 0.03), (0.12, 0.03), (0.24, 0.0), (0.50, -0.34), (0.38, -0.44), (0.235, -0.26), (0.26, -0.82), (-0.26, -0.82), (-0.235, -0.26), (-0.38, -0.44), (-0.50, -0.34)], 0.035, bevel=0.012); m.pop()
    for k, x in enumerate((-0.02, 0.17, 1.62, 1.80)): m.push((x, y(x), -0.25)); m.prism("wool:a8432e" if k < 2 else "wool:c8b070", [(-0.05, 0.0), (0.05, 0.0), (0.05, -0.24), (0.15, -0.31), (0.13, -0.37), (-0.03, -0.35), (-0.05, -0.28)], 0.03, bevel=0.01); m.pop()
    m.lathe("wood:b58c58", [(0.0, 0.02), (0.24, 0.02), (0.30, 0.26), (0.32, 0.27), (0.30, 0.29), (0.26, 0.24)], (0.9, 0, 0.85), n=18, wob=0.03); m.rock("linen:e8dfca", (0.46, 0.26, 0.46), (0.9, 0.20, 0.85), seed=4, n=8, lump=0.4, facet=False); return m


@model
def make__skeps():
    """Three straw hives on a bench."""
    m = M(207); m.hit((2.2, 0.95, 0.6), (0, 0, 0), base=True); m.box(WM, (2.3, 0.07, 0.62), (0, 0.42, 0), bevel=0.012); [m.box(WD, (0.12, 0.42, 0.50), (x, 0, 0), bevel=0.015, base=True) for x in (-0.95, 0.95)]
    for i, x in enumerate((-0.74, 0.02, 0.76)):
        R, H = (0.29, 0.27, 0.28)[i], (0.46, 0.50, 0.43)[i]; n = 10; pr = []
        for k in range(n * 4 + 1): t = k / (n * 4); pr.append((max(0.0, R * math.sqrt(max(0.0, 1 - t ** 2.6)) + 0.012 * abs(math.sin(k * math.pi / 4)) * (t < 0.97)), t * H))
        m.lathe(STRAW, pr, (x, 0.455, 0), n=22, crease=60, wob=0.02, tone=0.45 + 0.1 * i); m.lathe(STRAW, [(0.05, 0), (0.035, 0.05), (0, 0.06)], (x, 0.455 + H - 0.01, 0), n=8); m.lathe("wood:241a12", [(0.055, 0.0), (0.045, 0.004), (0, 0.005)], (x, 0.52, R * 0.97), (82, 0, 0), n=10); m.box(WL, (0.2, 0.02, 0.14), (x, 0.466, R + 0.03), bevel=0.004)
    return m


if __name__ == "__main__":
    t = 0
    for k, f in ALL.items():
        if len(sys.argv) > 1 and not any(a in k for a in sys.argv[1:]): continue
        t += save(k, f())
    print("total", t)
