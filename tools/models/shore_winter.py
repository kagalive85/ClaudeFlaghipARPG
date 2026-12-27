"""Landmarks of the Stillwater (Death's harbour) and the Waiting (Winter's court).
Usage: shore_winter.py [name ...]"""
import sys
from build import *
from carve import *
from halls import ICE, gothic, pier, pane, leaf, pane_poly, sunface, wallface, Hole, moulding
ALL = {}
def model(f): ALL[f.__name__.replace("__", "/", 1)] = f; return f
GW, GS, GD_ = "wood:85847e:moss=0.1,rough=0.85", "stone:7c808a:moss=0.35", "stone:5c606a:moss=0.2"
TAR = "wood:2c2a30:moss=0,rough=0.45"; SIL = "silver:b8c4d0"; COLD = "glow:bfe0ff:glow=3.0"

# ================================================================ the Stillwater
def deckbeams(m, w, L, step=2.7, mat=GW):
    for z in np.arange(-L / 2 + step / 2, L / 2, step):
        m.box(mat, (w + 0.5, 0.24, 0.24), (0, -0.22, z), bevel=0.03, jitter=0.02)
        for sx in (-1, 1): m.tube(mat, [(sx * (w / 2 + 0.06), -7.0, z), (sx * (w / 2 + 0.02), -2, z), (sx * (w / 2 + 0.06), 0.62, z)], [0.19, 0.17, 0.15], 9, wob=0.12, seed=int(z * 7 + sx + 40)); m.tube("iron:4a4c50", [(sx * (w / 2 + 0.05) + math.cos(a) * 0.17, 0.50, z + math.sin(a) * 0.17) for a in np.linspace(0, TAU, 11)], 0.022, 5)
@model
def still__jetty():
    """Eight metres of jetty along z, deck at y = 0."""
    m = M(1); planks(m, GW, 3.4, 8.0, (0, 0, 0), along="x", pw=0.27, t=0.075, seed=3, gap=0.022); deckbeams(m, 3.4, 8.0)
    for sx in (-1, 1): m.box(GW, (0.18, 0.22, 8.0), (sx * 1.5, -0.14, 0), bevel=0.02); [m.rope("felt:9a8f7a", (sx * 1.74, 0.5, z), (sx * 1.74, 0.5, z + 2.7), 0.22, 0.028, 10) for z in (-2.65, 0.05)]
    m.hits = []; m.hit((3.6, 0.4, 8.02), (0, -0.2, 0)); return m
@model
def still__jetty_end():
    """The square at the end, where the ferry used to come in."""
    m = M(2); planks(m, GW, 9.0, 9.0, (0, 0, 0), along="x", pw=0.28, t=0.08, seed=5, gap=0.022); deckbeams(m, 9.0, 9.0, 2.9); [m.box(GW, (0.2, 0.24, 9.0), (x, -0.16, 0), bevel=0.02) for x in (-4.2, -1.4, 1.4, 4.2)]
    for x, z in ((-4.3, -4.3), (4.3, -4.3)):
        m.tube(TAR, [(x, 0, z), (x, 2.9, z)], [0.12, 0.09], 9); m.tube("iron:3a3c42", curve([(x, 2.8, z), (x, 3.3, z), (x * 0.90, 3.5, z), (x * 0.84, 3.25, z)], 9), 0.03, 6); m.push((x * 0.84, 2.62, z)); m.lathe("iron:3a3c42", [(0.02, 0.62), (0.05, 0.56), (0.20, 0.46), (0.17, 0.42)], n=8); m.lathe(COLD, [(0, 0.02), (0.10, 0.06), (0.12, 0.3), (0, 0.42)], n=8); m.lathe("iron:3a3c42", [(0.17, 0.04), (0.19, 0), (0.05, -0.06), (0, -0.07)], n=8); [m.tube("iron:3a3c42", [(math.cos(a) * 0.17, 0.02, math.sin(a) * 0.17), (math.cos(a) * 0.17, 0.45, math.sin(a) * 0.17)], 0.012, 4) for a in np.arange(4) * TAU / 4 + 0.4]; m.pop()
    m.push((3.4, 0, 1.2), (0, -90, 0)); [m.box(GW, (1.9, 0.05, 0.13), (0, 0.46, z), bevel=0.012, jitter=0.01) for z in (-0.16, 0, 0.16)]; [m.box(GW, (1.9, 0.12, 0.04), (0, y, -0.27 - y * 0.05), (-8, 0, 0), 0.012, jitter=0.01) for y in (0.66, 0.84)]; [m.box("iron:3a3c42", (0.06, 0.9 if z < 0 else 0.46, 0.06), (s * 0.8, 0.45 if z < 0 else 0.23, z), bevel=0.01) for s in (-1, 1) for z in (-0.26, 0.18)]; m.pop(); m.hits = []; m.hit((9.1, 0.4, 9.1), (0, -0.2, 0)); m.hit((0.6, 0.9, 1.9), (3.4, 0, 1.2), base=True); return m

def hull(m, L, W, D, mat, inner, sheer=0.35, rise=0.0, thick=0.05, ribs=7, seats=(), prow=0.0, trim=None):
    """An open boat along z, keel at y = 0."""
    def f(u, v, k=1.0):
        t = u * 2 - 1; w = W / 2 * np.maximum(1 - np.abs(t) ** 2.6, 0) ** 0.62 * k; a = (v - 0.5) * math.pi; top = D + sheer * np.abs(t) ** 2.4 + prow * np.maximum(np.abs(t) - 0.72, 0) ** 1.4 * 9; bot = rise * t * t + (top - rise * t * t) * np.abs(t) ** 9; x = np.sin(a) * w * (1 - 0.12 * np.cos(a)); y = bot + (top - bot) * (1 - np.cos(a) ** 0.7 * 1.0) ** 0.9 if False else bot + (top - bot) * np.abs(np.sin(a)) ** 1.9; return np.stack([x, y, t * L / 2 * (1 + 0.04 * np.abs(np.sin(a)))], -1)
    m.sheet(mat, lambda u, v: f(u, v), 30, 14, 0, 0.5, crease=60); m.sheet(inner, lambda u, v: f(u, 1 - v, 0.93) + [0, thick, 0], 30, 14, 0, 0.4, crease=60)
    for v in (0.0, 1.0): u = np.linspace(0.01, 0.99, 26); m.tube(trim or mat, f(u, np.full(26, v)), 0.055, 6)
    for q in (0.16, 0.30): [m.tube(trim or mat, f(np.linspace(0.04, 0.96, 24), np.full(24, v)), 0.022, 4, caps=False) for v in (q, 1 - q)]
    for i in range(ribs): u = 0.14 + 0.72 * i / (ribs - 1); m.tube(inner, f(np.full(9, u), np.linspace(0.06, 0.94, 9), 0.90) + [0, thick * 1.4, 0], 0.035, 5)
    for u in seats: q = f(np.array([u, u]), np.array([0.13, 0.87]), 0.92); m.box(inner, (abs(q[1][0] - q[0][0]) + 0.05, 0.05, 0.30), (0, q[0][1] + 0.02, q[0][2]), bevel=0.012, jitter=0.01)
    return f
@model
def still__boat():
    m = M(3); hull(m, 5.2, 1.7, 0.62, GW, "wood:6e6c68:moss=0.1", 0.30, 0.05, seats=(0.28, 0.52, 0.78), trim="wood:4a4a4c"); [m.tube(GW, [(s * 0.42, 0.50, -1.6), (s * 0.55, 0.62, 0.4), (s * 0.60, 0.60, 1.3)], 0.028, 6) for s in (-1, 1)]; [m.box(GW, (0.16, 0.02, 0.6), (s * 0.61, 0.60, 1.5), bevel=0.008) for s in (-1, 1)]; m.rope("felt:9a8f7a", (0, 0.8, 2.6), (0.4, -0.2, 3.9), 0.1, 0.022); m.hits = []; m.hit((1.3, 0.7, 4.4), base=True); return m
@model
def still__ferry():
    """The last ferry: black lacquer, silver at the stem, a lamp nobody has let go out."""
    m = M(4); f = hull(m, 13.5, 3.0, 0.95, TAR, "wood:3a3436:moss=0,rough=0.5", 0.75, 0.10, 0.06, 13, (0.24, 0.40, 0.62, 0.78), 0.55, SIL)
    for s in (-1, 1): z = s * 6.9; m.tube(TAR, curve([(0, 0.6, s * 5.6), (0, 2.1, s * 6.7), (0, 3.5, s * 7.1), (0, 4.4, s * 6.6), (0, 4.5, s * 6.05), (0, 4.1, s * 5.9)], 22), [0.24, 0.17, 0.13, 0.09, 0.05], 10); m.tube(SIL, curve([(0.0, 1.6, s * 6.65), (0, 3.4, s * 7.24), (0, 4.5, s * 6.7)], 14), 0.045, 5)
    m.tube("iron:2a2c34", [(0, 4.12, 5.9), (0, 3.7, 5.9)], 0.015, 5); m.push((0, 3.05, 5.9)); m.lathe(SIL, [(0.03, 0.66), (0.08, 0.58), (0.24, 0.46), (0.20, 0.42)], n=8); m.lathe("glow:ffe2a8:glow=5", [(0, 0.02), (0.11, 0.06), (0.13, 0.3), (0, 0.42)], n=8); m.lathe(SIL, [(0.20, 0.04), (0.23, 0), (0.06, -0.08), (0, -0.10)], n=8); [m.tube(SIL, [(math.cos(a) * 0.20, 0.02, math.sin(a) * 0.20), (math.cos(a) * 0.20, 0.45, math.sin(a) * 0.20)], 0.013, 4) for a in np.arange(6) * TAU / 6]; m.pop()
    for z in (-1.9, 0.9):
        for s in (-1, 1): m.tube(SIL, [(s * 1.25, 0.8, z), (s * 1.25, 2.9, z)], 0.04, 6)
    m.sheet("velvet:2a2434", lambda u, v: np.stack([(u - 0.5) * 3.0, 2.95 + 0.55 * np.sin(u * math.pi) - 0.10 * np.sin(v * math.pi), -2.2 + v * 3.4], -1), 14, 8, 0.02, 0.5, lambda u, v: np.abs(u - 0.5) * 0.4); [m.cloth("velvet:2a2434", 3.4, 0.42, (s * 1.5, 2.97, -0.5), (0, 90, 0), 9, 0.04, cut="torn", trim="silver:b8c4d0", seed=5 + s) for s in (-1, 1)]
    m.push((0, 0.35, -3.6)); [m.box("wood:3a3030:moss=0", (0.62, 0.06, 0.56), (0, 0.5, 0), bevel=0.02), m.box("velvet:4a4a62", (0.54, 0.08, 0.5), (0, 0.56, 0), bevel=0.03), m.box("wood:3a3030:moss=0", (0.62, 0.9, 0.07), (0, 0.95, -0.27), (-7, 0, 0), 0.02)]; m.pop(); m.tube(GW, [(1.6, 1.0, -5.4), (1.9, 3.9, -4.6)], 0.045, 7); m.hits = []; m.hit((2.4, 1.2, 11.5), base=True); return m
@model
def still__quay():
    """Eight metres of harbour wall; walkway level with y = 0, water side towards -z. The slabs reach two metres inland: there the ground begins to fall away."""
    m = M(5); [m.wall(GS if i % 2 else GD_, 8.0, 1.5, 0.8, (0, -4.5 + i * 1.5, 0.0), (0, 0, 0), 0.5, seed=i + 2, rough=0.03) for i in range(3)]; r = np.random.default_rng(5); x = -4.0
    while x < 3.95: w = min(r.uniform(0.9, 1.7), 4.0 - x); m.stone(GS, (w - 0.02, 0.36, 2.24), (x + w / 2, -0.10, 0.62), (r.uniform(-0.5, 0.5), 0, r.uniform(-1, 1)), 0.02, 4, round_=0.25); x += w
    for X in (-2.4, 2.2): m.lathe("iron:46484e", [(0.20, 0.05), (0.22, 0.10), (0.13, 0.18), (0.12, 0.42), (0.24, 0.55), (0.22, 0.66), (0, 0.70)], (X, 0.02, -0.1), n=12)
    m.hits = []; m.hit((8, 4.6, 2.24), (0, -4.52, 0.62), base=True); return m
@model
def still__steps():
    """Weed-green steps from the quay down to the water, going down towards -z."""
    m = M(6); m.push((0, -2.38, 0), (0, 0, 0)); stairs(m, "stone:6e7672:moss=0.8", 3.2, 14, (0, 0, -4.6), 180, 0.17, 0.33); m.pop(); return m
@model
def still__lamp():
    m = M(7); m.lathe("iron:3c3e46", [(0.24, 0), (0.24, 0.12), (0.12, 0.22), (0.07, 0.5), (0.055, 3.0), (0.09, 3.06), (0.05, 3.12)], n=12); m.tube("iron:3c3e46", curve([(0, 3.0, 0), (0, 3.55, 0.08), (0, 3.62, 0.45), (0, 3.42, 0.55)], 9), 0.028, 6); m.push((0, 2.78, 0.55)); m.lathe("iron:3c3e46", [(0.02, 0.64), (0.05, 0.58), (0.22, 0.47), (0.18, 0.43)], n=6); m.lathe(COLD, [(0, 0.02), (0.11, 0.06), (0.13, 0.3), (0, 0.42)], n=8); m.lathe("iron:3c3e46", [(0.18, 0.04), (0.20, 0), (0.05, -0.07), (0, -0.08)], n=6); m.pop(); m.hits = []; m.hit((0.3, 3, 0.3), base=True); return m
def case(m, at, yaw, size, col, tilt=0):
    m.push(at, (0, yaw, tilt)); w, h, d = size; m.box("leather:" + col, size, (0, h / 2, 0), bevel=0.035, jitter=0.01); [m.box("leather:3a2a1e", (0.05, h + 0.012, d + 0.012), (s * w * 0.28, h / 2, 0), bevel=0.008) for s in (-1, 1)]; [m.box("bronze:a88848", (0.055, 0.055, 0.055), (s * (w / 2 - 0.02), y, z * (d / 2 - 0.02)), bevel=0.012) for s in (-1, 1) for y in (0.02, h - 0.02) for z in (-1, 1)]; m.tube("leather:3a2a1e", [(math.cos(a) * 0.10, h + math.sin(a) * 0.07, 0) for a in np.linspace(0, math.pi, 8)], 0.014, 5); m.pop()
@model
def still__luggage():
    """Everything people were told they could not take with them."""
    m = M(8); r = np.random.default_rng(8); cols = ["6a4a32", "4a4a5a", "7a5a3a", "5a3a3a", "46584a", "8a7a5a"]
    for i, (x, y, z, a, w, h, d) in enumerate([(0, 0, 0, 5, 1.1, 0.62, 0.62), (0.05, 0.62, 0.02, -9, 0.86, 0.34, 0.52), (-0.02, 0.96, 0, 14, 0.62, 0.24, 0.42), (1.0, 0, 0.3, -32, 0.72, 0.46, 0.28), (-0.95, 0, 0.25, 40, 0.66, 0.42, 0.26), (0.55, 0, 0.85, 72, 0.56, 0.36, 0.22), (-0.6, 0, 0.9, -15, 0.5, 0.3, 0.36), (1.65, 0, -0.1, 12, 0.6, 0.52, 0.3)]): case(m, (x, y, z), a, (w, h, d), cols[i % 6])
    m.lathe("felt:8a7a6a", [(0, 0.30), (0.17, 0.29), (0.17, 0.02), (0, 0)], (-0.55, 0.32, 0.9), n=16); m.lathe("felt:4a4048", [(0.26, 0.0), (0.25, 0.03), (0.14, 0.05), (0.13, 0.20), (0, 0.22)], (0.05, 1.2, 0), n=16)
    m.push((1.05, 0.46, 0.35), (-14, 20, 0)); m.rock("fur:a8845a", (0.24, 0.28, 0.20), (0, 0.14, 0), seed=1, n=8, lump=0.05, facet=False); m.rock("fur:a8845a", (0.20, 0.19, 0.18), (0, 0.35, 0.01), seed=2, n=8, lump=0.05, facet=False); [m.rock("fur:a8845a", (0.08, 0.08, 0.05), (s * 0.08, 0.44, 0), seed=3, n=5, facet=False) for s in (-1, 1)]; [m.rock("fur:a8845a", (0.09, 0.09, 0.20), (s * 0.08, 0.05, 0.13), seed=4, n=5, facet=False) for s in (-1, 1)]; [m.lathe("stone:1a1410", [(0, 0.012), (0.014, 0)], (s * 0.04, 0.37, 0.10), (90, 0, 0), n=6) for s in (-1, 1)]; m.pop()
    m.tube("silk:3a4a5a", [(1.9, 0.02, 0.55), (1.5, 0.75, 0.25)], [0.02, 0.05], 7); m.tube("wood:4a3424", curve([(1.5, 0.75, 0.25), (1.44, 0.88, 0.2), (1.38, 0.86, 0.16), (1.38, 0.80, 0.16)], 7), 0.013, 5); [m.box("leather:3a2c22", (0.10, 0.09, 0.27), (-1.35 + 0.15 * i, 0.045, 0.75), (0, 8 * i, 0), 0.02) for i in range(2)]; [m.lathe("leather:3a2c22", [(0.055, 0), (0.06, 0.2), (0.05, 0.22)], (-1.35 + 0.15 * i, 0.06, 0.68), n=9) for i in range(2)]
    m.push((-0.95, 0.43, 0.25), (0, 30, 0)); m.box("wood:5a3c28", (0.20, 0.30, 0.13), (0, 0.15, 0), bevel=0.02); m.lathe("bone:efe6d0", [(0, 0.012), (0.075, 0.008), (0.08, 0)], (0, 0.19, 0.065), (90, 0, 0), n=16); m.box("iron:1a1a1a", (0.008, 0.05, 0.004), (0, 0.21, 0.08), bevel=0.001); m.pop(); m.hits = []; m.hit((2.6, 0.9, 1.4), (0.2, 0, 0.3), base=True); return m
@model
def still__trunk():
    m = M(9); case(m, (0, 0, 0), 0, (1.3, 0.72, 0.7), "5a4638"); case(m, (0.1, 0.72, 0), 20, (0.7, 0.26, 0.46), "4a5260"); case(m, (-0.95, 0, 0.2), 66, (0.6, 0.4, 0.24), "7a4a3a"); m.lathe("silk:b04a4a", [(0.02, 0.0), (0.15, 0.03), (0.17, 0.10), (0.15, 0.17), (0, 0.19)], (0.75, 0.0, 0.62), n=14); m.hits = []; m.hit((1.6, 0.8, 0.8), base=True); return m
@model
def still__bench():
    m = M(10); [m.box(GW, (2.4, 0.055, 0.14), (0, 0.46, z), bevel=0.012, jitter=0.01) for z in (-0.18, 0, 0.18)]; [m.box(GW, (2.4, 0.13, 0.045), (0, y, -0.28 - y * 0.05), (-8, 0, 0), 0.012, jitter=0.01) for y in (0.66, 0.86)]
    for s in (-1, 0, 1): m.tube("iron:3a3c42", curve([(s * 1.05, 0, 0.26), (s * 1.05, 0.30, 0.20), (s * 1.05, 0.44, 0.24), (s * 1.05, 0.44, -0.22), (s * 1.05, 0.98, -0.36)], 14), 0.028, 6); m.tube("iron:3a3c42", [(s * 1.05, 0.42, -0.2), (s * 1.05, 0, -0.34)], 0.028, 6)
    m.hits = []; m.hit((2.4, 0.9, 0.6), base=True); return m
@model
def still__house():
    """The ticket office. Faces +z."""
    m = M(11); W, D, H = 5.2, 3.6, 3.0; wd, dk = "wood:7a8088:moss=0.1", "wood:3c4048:moss=0"; m.stone(GS, (W + 0.9, 0.4, D + 0.9), (0, 0.2, 0), None, 0.02, 5, round_=0.2)
    m.push((0, 0.4, 0))
    for s in (-1, 1): planks(m, wd, H, D, (s * W / 2, H / 2, 0), along="z", pw=0.22, t=0.07, seed=4, rot=(0, 0, 90))
    planks(m, wd, W, H, (0, H / 2, -D / 2), along="x", pw=0.22, t=0.07, seed=5, rot=(90, 0, 0)); [planks(m, wd, w, H, (x, H / 2, D / 2), along="x", pw=0.22, t=0.07, seed=6, rot=(90, 0, 0)) for x, w in ((-2.25, 0.7), (0.35, 0.5), (2.3, 0.6))]; planks(m, wd, 3.0, 0.9, (1.3, 0.45, D / 2), along="x", pw=0.22, t=0.07, seed=7, rot=(90, 0, 0)); planks(m, wd, W, 0.7, (0, H - 0.35, D / 2), along="x", pw=0.22, t=0.07, seed=8, rot=(90, 0, 0))
    [m.box(dk, (0.2, H, 0.2), (x, H / 2, z), bevel=0.02) for x in (-W / 2, W / 2, 0.1) for z in (-D / 2, D / 2)]; [m.box(dk, (W + 0.3, 0.2, 0.2), (0, y, D / 2 + 0.02), bevel=0.02) for y in (0.1, H)]; m.box(dk, (1.3, 0.12, 0.5), (1.3, 0.98, D / 2 + 0.1), bevel=0.02); m.box("glow:ffd8a0:glow=1.6", (1.36, 1.2, 0.02), (1.32, 1.66, D / 2 - 0.06), bevel=0.004); [m.box(dk, (0.05, 1.3, 0.06), (0.72 + 0.3 * i, 1.65, D / 2 - 0.02), bevel=0.008) for i in range(5)]
    m.box(dk, (1.35, 2.3, 0.08), (-1.15, 1.18, D / 2 - 0.02), bevel=0.02); [m.box("wood:4c525c:moss=0", (0.46, 0.8, 0.03), (-1.15 + s * 0.3, y, D / 2 + 0.03), bevel=0.02) for s in (-1, 1) for y in (0.62, 1.62)]; m.lathe("bronze:a88848", [(0, 0.09), (0.045, 0.07), (0.03, 0)], (-0.62, 1.15, D / 2 + 0.02), (90, 0, 0), n=10)
    gable(m, ["stone:565c68:moss=0.4", "stone:666c78:moss=0.3", "stone:4a505c:moss=0.5"], W, D, 1.7, (0, H, 0), 90, 0.5, "wood:3c4048", seed=3, sw=0.3); m.box(dk, (3.4, 0.62, 0.08), (0, H + 0.55, D / 2 + 0.62), (-6, 0, 0), 0.03); m.box("bone:d8d0ba", (3.2, 0.44, 0.03), (0, H + 0.55, D / 2 + 0.67), (-6, 0, 0), 0.01)
    for i, w in enumerate((0.3, 0.2, 0.36, 0.16, 0.3, 0.26, 0.2)): m.box("wood:2a2a30:moss=0", (w, 0.10, 0.012), (-1.25 + sum((0.3, 0.2, 0.36, 0.16, 0.3, 0.26, 0.2)[:i]) + 0.09 * i + w / 2, H + 0.56, D / 2 + 0.695), (-6, 0, 0), 0.004)
    m.pop(); m.hits = []; m.hit((W, 4, D), base=True); m.hit((W + 0.9, 0.4, D + 0.9), base=True); return m
@model
def still__board():
    """Departures. Every one of them delayed."""
    m = M(12); dk = "wood:34383e:moss=0"; [m.tube(dk, [(s * 1.5, 0, 0), (s * 1.5, 3.5, 0)], 0.07, 8) for s in (-1, 1)]; m.box(dk, (3.4, 2.1, 0.12), (0, 2.45, 0), bevel=0.03); r = np.random.default_rng(12)
    for i in range(7):
        y = 3.2 - i * 0.25; m.box("wood:1e2024:moss=0", (3.1, 0.19, 0.03), (0, y, 0.07), bevel=0.008); x = -1.45
        while x < 0.4: w = r.uniform(0.10, 0.34); m.box("bone:d8d0ba:glow=0.15", (w, 0.07, 0.008), (x + w / 2, y, 0.09), bevel=0.002); x += w + 0.06
        m.box("glow:ffb860:glow=0.9" if i else "bone:d8d0ba", (0.72, 0.07, 0.008), (1.05, y, 0.09), bevel=0.002)
    m.prism(dk, [(-1.9, 0), (1.9, 0), (0, 0.55)], 0.5, (0, 3.52, 0), bevel=0.02); m.lathe("bone:efe6d0", [(0, 0.03), (0.19, 0.02), (0.20, 0)], (0, 3.72, 0.26), (90, 0, 0), n=18); m.box("iron:1a1a1a", (0.016, 0.13, 0.008), (0, 3.77, 0.30), bevel=0.002); m.hits = []; m.hit((3.4, 3.4, 0.3), base=True); return m
@model
def still__wreck():
    """What is left of one that tried to leave without waiting."""
    m = M(13); g = "wood:6a6862:moss=0.5,bumpy=1.4"; r = np.random.default_rng(13); m.tube(g, curve([(0, -0.6, -9), (0, 0.1, -4), (0.2, 0.0, 3), (0.3, 1.2, 8), (0.2, 4.2, 10.4)], 24), [0.30, 0.34, 0.32, 0.26, 0.16], 9, wob=0.1)
    for i in range(12):
        z = -8 + i * 1.35; h = 3.4 - 0.05 * (i - 5) ** 2; w = 2.7 - 0.045 * (i - 5) ** 2
        for s in (-1, 1): q = r.uniform(0.35, 1.0); P = curve([(0, 0.0, z), (s * w * 0.6, 0.35, z), (s * w, h * 0.5, z), (s * w * 1.02, h, z + 0.1)], 14); m.tube(g, P[: max(5, int(14 * q))], [0.17, 0.11], 7, wob=0.15, seed=i)
        if i % 3 != 0 and i < 11: [m.box(g, (0.05, 0.26, 1.7), (s * w * (0.94 if y > 0.7 else 0.75), y, z + 0.6), (r.uniform(-6, 6), 0, s * (-16 if y > 0.7 else -48)), 0.01, jitter=0.03) for s in (-1, 1) for y in (0.55, 1.2) if r.random() < 0.6]
    m.hits = []; [m.hit((0.8, 2.2, 14), (s * 2.3, 0, 0), base=True) for s in (-1, 1)]; return m
@model
def still__tower():
    """A bell tower that has been sinking politely for three hundred years."""
    m = M(14); m.push((0, -1.6, 0), (4.5, 20, -5.5)); W, H = 5.4, 19.0
    for i, yaw in enumerate((0, 90, 180, 270)):
        a = math.radians(yaw); at = (math.sin(a) * (W / 2 - 0.4), 0, math.cos(a) * (W / 2 - 0.4)); op = lambda x, y: (abs(x) < 1.1 and 13.2 < y < 16.4 + math.sqrt(max(0, 1.21 - x * x))) or (abs(x) < 0.4 and 7.2 < y < 9.0) or (i == 0 and abs(x) < 0.85 and y < 3.4); m.wall(GS if i % 2 else "stone:747a84:moss=0.4", W, H, 0.8, at, (0, yaw, 0), 0.52, 0.0, i + 3, op, 0.03); m.box(GD_, (W + 0.7, 0.35, 0.5), (at[0] * 1.12, 12.4, at[2] * 1.12), (0, yaw, 0), 0.05); m.box(GD_, (W + 0.7, 0.4, 0.5), (at[0] * 1.12, 18.8, at[2] * 1.12), (0, yaw, 0), 0.05)
    cone_roof(m, ["stone:4a505c:moss=0.4", "stone:565c68:moss=0.3", "stone:3e444e:moss=0.5"], 3.5, 5.2, (0, 19.0, 0), 0.5, 11, 4, holes=0.16); m.lathe("bronze:7a7a5a:moss=0.4", [(0.95, 0), (0.88, 0.12), (0.72, 0.4), (0.62, 1.0), (0.40, 1.4), (0.12, 1.52), (0, 1.55)], (0, 13.9, 0), n=24); m.lathe("bronze:5a5a40", [(0, -0.22), (0.12, -0.12), (0.05, 0.1), (0.04, 0.8)], (0, 13.9, 0), n=10); m.tube("wood:4a4a4c", [(-2.6, 15.6, 0), (2.6, 15.6, 0)], 0.16, 8); m.pop(); return m
@model
def still__stones():
    m = M(15); r = np.random.default_rng(15); [m.rock(GD_ if i % 2 else GS, (r.uniform(0.8, 2.6), r.uniform(0.6, 1.7), r.uniform(0.8, 2.4)), (r.uniform(-2.4, 2.4), r.uniform(-0.1, 0.35), r.uniform(-2.4, 2.4)), (r.uniform(-20, 20), r.random() * 360, r.uniform(-20, 20)), i + 3, 9) for i in range(7)]; m.hits = []; m.hit((3.6, 1.1, 3.6), base=True); return m
@model
def great__ferryman():
    """The harbour light: Death as the first masons imagined him, forty metres of stone and one lamp."""
    m = M(16); st = "stone:6c7480:moss=0.45,bumpy=1.5,scale=0.3"; dk = "stone:4e5560:moss=0.3,bumpy=1.4,scale=0.3"; m.ao_min = 0.25
    Yk, Rk = [-4, 0, 5, 11, 17, 22, 25.4, 27.4, 28.8], [11.0, 9.4, 7.5, 6.2, 5.3, 4.9, 5.0, 4.3, 2.9]
    def robe(u, v):
        a = u * TAU; y = -4 + 32.8 * v; R = np.interp(y, Yk, Rk); w = np.clip(1 - (y + 4) / 27, 0, 1); f = np.abs(np.sin(a * 8.5 + 0.6 * np.sin(y * 0.16) + 0.5 * np.sin(a * 2))) ** 0.75; g = np.abs(np.sin(a * 13 + 1.3 + 0.10 * y)) ** 0.8; R = R * (1 + 0.20 * w ** 0.8 * (f - 0.6) + 0.07 * (0.35 + w) * (g - 0.5)); door = np.exp(-(((a + math.pi) % TAU - math.pi) / 0.30) ** 2) * np.clip((6.4 - y) / 2.5, 0, 1); R = R * (1 - 0.10 * door); return np.stack([np.sin(a) * R * (1.0 + 0.10 * np.clip((y - 20) / 5, 0, 1)), y, np.cos(a) * R * (1 - 0.16 * np.clip((y - 18) / 7, 0, 1)) + 0.02 * np.clip(y - 14, 0, 99) ** 1.4], -1)
    m.sheet(st, robe, 220, 44, 0, 0.5, edge=0, crease=50)
    def sleeve(pts, rad, seed, tail):
        P = curve(pts, 22); T = unit(np.gradient(P, axis=0)); U = unit(np.cross(T, V3(0.2, 0.1, 1))); W = np.cross(T, U); R = np.interp(np.linspace(0, 1, 22), np.linspace(0, 1, len(rad)), rad)
        def f(u, v): i = v * 21; k = np.clip(i.astype(int), 0, 20); t = (i - k)[:, None]; c = P[k] * (1 - t) + P[k + 1] * t; r = np.interp(i, np.arange(22), R) * (1 + 0.10 * np.abs(np.sin(u * TAU * 5 + seed + v * 2)) - 0.05); a = u * TAU; q = c + (np.cos(a) * r)[:, None] * U[k] + (np.sin(a) * r)[:, None] * W[k]; q[:, 1] -= tail * np.clip(v - 0.45, 0, 1) ** 1.5 * np.clip(-(q - c)[:, 1] / r, 0, 1) ** 1.4; return q
        m.sheet(st, f, 40, 24, 0, 0.5, edge=0, crease=55); m.sheet("stone:22252c:moss=0", lambda u, v: f(u, np.full_like(v, 0.99)) * (1 - v[:, None] * 0.98) + (P[-1] - T[-1] * 0.4) * v[:, None] * 0.98, 40, 3, 0, 0.3, edge=0)
    sleeve([(4.0, 25.6, 0.6), (6.4, 24.2, 3.8), (6.0, 24.8, 8.6)], [2.3, 2.1, 2.0], 1, 7.5); sleeve([(-4.0, 25.4, 0.6), (-6.4, 20.4, 3.0), (-3.4, 18.2, 6.6)], [2.3, 2.1, 1.7], 2, 6.0)
    hand = "bone:c4c4c0:moss=0.1,bumpy=1.2"
    for sx, w, d in ((1, V3(6.0, 25.0, 9.2), V3(-0.05, 0.10, 1)), (-1, V3(-3.0, 18.2, 7.2), V3(0.7, 0.05, 0.7))):
        d = unit(d); up = unit(np.cross(np.cross(d, (0, 1, 0)), d)); sd = np.cross(up, d); m.tube(hand, [w - d * 1.6, w, w + d * 0.9], [0.62, 0.52, 0.66], 9)
        for k in range(4): b = w + d * 0.9 + sd * (k - 1.5) * 0.30; m.tube(hand, curve([b, b + d * 0.9 + up * 0.12, b + d * 1.35 - up * 0.45, b + d * 0.95 - up * 0.95], 9), [0.20, 0.17, 0.11], 7)
        m.tube(hand, curve([w + d * 0.4 + sd * 0.55 * sx, w + d * 0.9 + sd * 0.85 * sx - up * 0.3, w + d * 1.3 + sd * 0.45 * sx - up * 0.8], 7), [0.22, 0.13], 7)
    # the cowl: an almond opening with a deep rim, the mask inside
    c = V3(0, 31.6, 1.4); f = Field((-7, 25, -6), (7, 39, 9), 0.24); f.ball((0, 31.4, 0.6), (3.1, 3.9, 3.3), None, 0.4); f.path([(0, 27.0, 0.4), (0, 30, 0.4)], [4.1, 3.0], 1.2); f.path(curve([(0, 34.2, 0.2), (0, 36.2, -0.6), (0, 37.0, -2.0)], 6), [2.0, 1.2, 0.5], 1.0); f.path(curve([(-2.1, 28.8, 3.2), (-2.35, 31.4, 3.9), (-1.5, 34.2, 3.7), (0, 35.5, 3.4), (1.5, 34.2, 3.7), (2.35, 31.4, 3.9), (2.1, 28.8, 3.2)], 26), 0.62, 0.6); f.ball((0, 31.3, 4.0), (1.85, 3.0, 2.6), None, 0.35, cut=True); [f.path(curve([(s * 3.0, 30.8, 2.2), (s * 3.6, 28.4, 2.4), (s * 4.4, 26.4, 2.2)], 7), [0.4, 0.5, 0.3], 0.5) for s in (-1, 1)]; f.noise(0.10, 0.9, 3, seed=5); V, F = f.mesh(9000); n = smooth_n(V, F); m.add(st, V, F, edge=np.clip(0.2 + n[:, 1] * 0.3, 0, 1), tone=grain(V, None, 0.5, 3), crease=55)
    def mask(u, v): a = (u - 0.5) * 2.5; y = (v - 0.5) * 2; w = 1.32 * np.sqrt(np.maximum(1 - (0.92 * y) ** 2, 0.02)) * (1 - 0.20 * np.clip(-y, 0, 1)); x = np.sin(a) * w; z = np.cos(a) * w * 0.9 - 0.55 * y * y; q = lambda cx, cy, rx, ry, d: d * np.exp(-(((x - cx) / rx) ** 2 + ((y * 1.95 - cy) / ry) ** 2) ** 2); z = z - q(-0.50, 0.42, 0.34, 0.24, 0.55) - q(0.50, 0.42, 0.34, 0.24, 0.55) + q(0, 0.10, 0.16, 0.55, 0.22) - q(0, -0.92, 0.42, 0.07, 0.16); return np.stack([x, y * 2.15, z], -1)
    m.push((0, 31.35, 1.75)); m.sheet("bone:d8d6cc:moss=0.1,bumpy=0.8,rough=0.6", mask, 44, 48, 0, 0.6, edge=0, crease=80); [m.rock("stone:101218:moss=0", (0.66, 0.42, 0.3), (s * 0.50, 0.46, 0.68), (0, 0, s * -10), seed=3, n=8, facet=False) for s in (-1, 1)]; m.tube("stone:2a2c32:moss=0", [(0.42, 1.95, 0.55), (0.30, 1.5, 0.95), (0.44, 1.15, 1.02), (0.34, 0.85, 1.05)], [0.05, 0.035, 0.015], 4); m.pop()
    # twelve candle spikes, unlit, but for one
    for i in range(9): a = (i - 4) * 0.33; x, z = math.sin(a) * 3.0, math.cos(a) * 3.0 * 0.4 + 0.6; y = 34.2 + 1.1 * math.cos(a * 1.2); m.lathe("iron:5a6068:moss=0.2", [(0.34, 0), (0.40, 0.10), (0.18, 0.16), (0.15, 1.2 + 0.7 * math.cos(a)), (0, 1.3 + 0.7 * math.cos(a))], (x, y, z), n=8); m.crystal("glow:ffd890:glow=6", 0.7, 0.14, (x, y + 1.2 + 0.7 * math.cos(a), z)) if i == 4 else None
    m.tube("iron:5a6068", [(5.9, 24.3, 10.4), (5.9, 22.9, 10.5)], 0.14, 6); m.push((5.9, 17.7, 10.5)); ir = "bronze:6a7068:moss=0.3"; m.lathe(ir, [(0.1, 5.3), (0.35, 4.9), (1.9, 3.9), (2.0, 3.7), (1.6, 3.6)], n=8); m.lathe("glow:d8ecff:glow=7", [(0, 0.35), (0.95, 0.5), (1.1, 1.9), (0.8, 3.3), (0, 3.6)], n=12); m.lathe(ir, [(1.6, 0.4), (1.9, 0.25), (1.8, 0), (0.5, -0.5), (0, -0.6)], n=8); [m.tube(ir, [(math.cos(a) * 1.65, 0.3, math.sin(a) * 1.65), (math.cos(a) * 1.65, 3.7, math.sin(a) * 1.65)], 0.09, 5) for a in np.arange(8) * TAU / 8]; m.pop()
    m.push((0, 0, 8.7), (-6, 0, 0)); m.arch(GD_, 3.2, 3.0, 0.7, 1.6, pointed=0.5, seed=4); m.prism("wood:3a3e46:moss=0.2", pane_poly(3.2, 3.0, 5.0, 0.5), 0.2, (0, 0, -0.1), bevel=0.04); [m.box("iron:3a3c42", (2.9, 0.16, 0.05), (0, y, 0.03), bevel=0.02) for y in (0.8, 2.4)]; m.pop(); m.hits = []; [m.hit((13 - 0.0, 14, 13), (0, -3, 0), (0, a, 0), base=True) for a in (0, 45)]; return m
@model
def great__lone_door():
    """A door, a frame, a little step. Nothing behind it but the shore; something else through it. Faces +z."""
    m = M(17); st = "stone:9298a2:moss=0.2"; [m.stone(st, (3.8 - i * 0.7, 0.24, 2.6 - i * 0.6), (0, 0.12 + i * 0.24, 0), None, 0.02, 4, round_=0.2) for i in range(2)]; m.push((0, 0.48, 0)); m.arch(st, 1.9, 2.3, 0.42, 0.62, pointed=0.35, seed=3, key="silver:c0ccd8"); g = "glow:fff0d0:glow=2.4"; m.prism(g, pane_poly(1.86, 2.3, 3.55, 0.35), 0.03, (0, 0, -0.16), bevel=0.004); m.push((-0.93, 0, 0.02), (0, -62, 0)); P = [(0, 0), (0.92, 0)] + [(0.93 + 0.93 * u, 2.3 + 1.25 * float(gothic(u, 0.35))) for u in np.linspace(0.0, -0.98, 7)]; m.prism("wood:6a4a34:moss=0", P, 0.09, (0, 0, 0), bevel=0.02); [m.box("iron:3a3c42", (0.8, 0.09, 0.03), (0.42, y, 0.06), bevel=0.01) for y in (0.5, 1.9)]; m.pop(); m.push((0.93, 0, 0.02), (0, 24, 0)); P = [(-0.92, 0), (0, 0)] + [(-0.93 + 0.93 * u, 2.3 + 1.25 * float(gothic(u, 0.35))) for u in np.linspace(0.98, 0.0, 7)]; m.prism("wood:6a4a34:moss=0", P, 0.09, bevel=0.02); [m.box("iron:3a3c42", (0.8, 0.09, 0.03), (-0.42, y, 0.06), bevel=0.01) for y in (0.5, 1.9)]; m.pop(); m.pop()
    m.push((1.55, 0.24, 0.9)); m.lathe("linen:efe6cf", [(0, 0), (0.05, 0), (0.045, 0.24), (0, 0.25)], n=8); m.crystal("glow:ffd890:glow=6", 0.10, 0.02, (0, 0.26, 0)); m.pop(); m.hits = []; [m.hit((0.5, 3.6, 0.6), (s * 1.18, 0.4, 0), base=True) for s in (-1, 1)]; m.hit((3.8, 0.24, 2.6), base=True); m.hit((3.1, 0.48, 2.0), base=True); return m

# ================================================================ the Waiting
WS, WT, WD_ = ICE["wall"], ICE["trim"], "stone:a8b8cc:moss=0,bumpy=0.6"; SLATE = ["stone:4a628a:moss=0", "stone:587298:moss=0", "stone:40567c:moss=0"]; IRW = "iron:3a4254"
def spire(m, at, r, h, n=8, mats=None):
    """A steep roof with crockets and a finial."""
    m.push(at); cone_roof(m, mats or SLATE, r, h, (0, 0, 0), 0.25, max(8, int(h / 0.7)), 3, sw=0.42)
    for i in range(n): a = i * TAU / n; m.tube(WT, [(math.sin(a) * r * (1 - t) * 1.03, h * t, math.cos(a) * r * (1 - t) * 1.03) for t in np.linspace(0, 1, 6)], [0.13, 0.06], 5); [m.rock(WT, (0.28, 0.34, 0.28), (math.sin(a) * r * (1 - t) * 1.12, h * t + 0.1, math.cos(a) * r * (1 - t) * 1.12), seed=i, n=4) for t in (0.2, 0.42, 0.64, 0.84)]
    m.lathe(ICE["frame"], [(0.10, h - 0.2), (0.22, h + 0.2), (0.08, h + 0.5), (0.14, h + 0.8), (0.03, h + 1.0), (0.02, h + 2.6), (0, h + 2.7)], n=8); m.pop()
def tower(m, at, r, h, floors=4, n=8, top=9.0, glow="glow:7cc0ff:glow=1.3", seed=1):
    """An eight-sided tower with lancets on each floor, a gallery and a spire."""
    m.push(at); q = np.random.default_rng(seed); ch = 2 * r * math.sin(math.pi / n); ap = r * math.cos(math.pi / n); fh = h / floors
    for i in range(n):
        a = i * TAU / n; m.push((0, 0, 0), (0, math.degrees(a), 0)); m.box(WS, (ch, h, 0.5), (0, h / 2, ap - 0.25), bevel=0.03, tone=q.uniform(0.35, 0.65))
        for k in range(floors):
            y = k * fh; m.box(WT, (ch + 0.12, 0.26, 0.24), (0, y + 0.13, ap + 0.04), bevel=0.04)
            if (i + k) % 2 == 0: w = ch * 0.42; P = pane_poly(w, fh * 0.42, fh * 0.62, 0.62); m.prism(glow, P, 0.05, (0, y + fh * 0.2, ap + 0.01), bevel=0.01); m.tube(WT, [(x, yy + y + fh * 0.2, ap + 0.04) for x, yy in P[1:] + [P[0]]], 0.10, 5); m.box(WT, (w + 0.4, 0.14, 0.24), (0, y + fh * 0.18, ap + 0.08), bevel=0.03); m.box(ICE["lead"], (0.05, fh * 0.5, 0.05), (0, y + fh * 0.45, ap + 0.05), bevel=0.01)
        m.pop(); b = a + math.pi / n; m.tube(WT, [(math.sin(b) * r, 0, math.cos(b) * r), (math.sin(b) * r, h, math.cos(b) * r)], 0.20, 7)
    m.lathe(WT, [(r, h - 0.7), (r * 1.18, h - 0.1), (r * 1.18, h + 0.12), (r * 1.10, h + 0.12)], n=n * 2, crease=30)
    for i in range(n * 2): a = (i + 0.5) * TAU / (n * 2); m.push((math.sin(a) * r * 1.14, h + 0.1, math.cos(a) * r * 1.14), (0, math.degrees(a), 0)); m.box(WT, (r * 0.26, 0.9, 0.22), (0, 0.45, 0), bevel=0.03); m.prism(WT, [(-r * 0.13, 0), (r * 0.13, 0), (0, 0.5)], 0.2, (0, 0.9, 0), bevel=0.02); m.pop()
    spire(m, (0, h + 0.15, 0), r * 0.98, top, n); m.hit((r * 1.8, h, r * 1.8), base=True); return m.pop()
def drips(m, x0, x1, y, z, seed=1, k=1.0, step=0.42):
    r = np.random.default_rng(seed)
    for x in np.arange(x0, x1, step): L = (0.4 + 1.8 * r.random() ** 2.4) * k; m.crystal("ice:b0d4f4:rough=0.15", L, 0.10 * k ** 0.5 + 0.03 * L, (x + r.uniform(-0.15, 0.15), y, z + r.uniform(-0.12, 0.12)), (180, r.random() * 360, 0), 5, 0.8, int(r.integers(99)))
@model
def great__winter_palace():
    """The palace front, ninety metres across. The door (4.4 m wide) stands at z = 6.6, facing +z, sill at y = 2.4."""
    m = M(20); S = dict(ICE); Y = 2.4; m.ao_min = 0.62
    # terrace and the great steps
    m.box("stone:c8d6e6:moss=0,bumpy=0.4", (94, Y, 20), (0, Y / 2, -3.6), bevel=0.08); m.hit((94, Y, 20), (0, 0, -3.6), base=True); stairs(m, "stone:d4e0ee:moss=0,bumpy=0.4", 17.0, 14, (0, 0, 12.3), 0, Y / 14, 0.42)
    for s in (-1, 1): m.box(WT, (1.5, 3.4, 7.2), (s * 9.4, 1.7, 9.6), bevel=0.1); m.hit((1.5, 3.4, 7.2), (s * 9.4, 0, 9.6), base=True); m.push((s * 9.4, 3.4, 11.8)); m.lathe(IRW, [(0.5, 0), (0.42, 0.2), (0.12, 0.35), (0.10, 1.5), (0.5, 1.8), (0.62, 2.1), (0.58, 2.14), (0.4, 1.95)], n=12); [m.crystal("glow:9cd4ff:glow=4", 0.9 + 0.3 * i, 0.16, ((i - 1) * 0.2, 1.9, 0.1 * (i % 2)), (0, i * 50, (1 - i) * 14), seed=i) for i in range(3)]; m.pop()
    m.push((0, Y, 0))
    # the middle: a gabled front with portal and rose
    top = lambda z: 23.0 + 0 * z; m.push((0, 0, 6), (0, 90, 0)); hole = Hole(5.0, 0, 5.0, 8.6, 0.62); wallface(m, S, 22.0, top, hole, -0.0, 1.6, 22); m.pop()
    gp = lambda x: 23.0 + 11.0 * max(0, 1 - abs(x) / 11.0); X = np.linspace(-11, 11, 23)
    for a, b in zip(X[:-1], X[1:]): m.add(WS, [(a, 23, 6), (b, 23, 6), (b, gp(b), 6), (a, gp(a), 6)], [[0, 1, 2, 3]], tone=0.5)
    for s in (-1, 1):
        for i in range(12): t = i / 11.5; x = s * 11 * (1 - t); m.rock(WT, (0.5, 0.7, 0.5), (x, gp(x) + 0.55, 6.1), seed=i, n=5)
        m.tube(WT, [(s * 11.3, 22.8, 6.2), (0, 34.3, 6.2)], 0.42, 7)
    m.lathe(ICE["frame"], [(0.35, 34), (0.6, 34.6), (0.2, 35), (0.12, 38.6), (0, 38.8)], (0, 0, 6.1), n=8); m.prism(ICE["frame"], [(math.sin(a) * (1.2 if i % 2 else 0.35), math.cos(a) * (1.2 if i % 2 else 0.35)) for i, a in enumerate(np.linspace(0, TAU, 12, endpoint=False))], 0.12, (0, 38.4, 6.1), bevel=0.02)
    for k, (w, sp, hi, z) in enumerate(((5.2, 5.0, 8.7, 6.10), (6.3, 5.1, 9.6, 6.45), (7.4, 5.2, 10.5, 6.8), (8.6, 5.3, 11.4, 7.2))):
        m.tube(WT if k % 2 else ICE["frame"], [(-w / 2, 0, z), (-w / 2, sp, z)] + [(u * w / 2, sp + (hi - sp) * float(gothic(u, 0.62)), z) for u in np.linspace(-0.97, 0.97, 21)] + [(w / 2, sp, z), (w / 2, 0, z)], 0.30, 7)
        if k: [m.push((s * (w / 2 + 0.05), 1.1, z + 0.25)) and None or (m.lathe(WT, [(0.30, 0), (0.24, 0.3), (0.30, 1.4), (0.24, 2.2), (0.13, 2.45), (0.17, 2.7), (0, 3.0)], n=9), m.pop()) for s in (-1, 1)]
    m.prism(WT, [(-5.0, 11.3), (5.0, 11.3), (0, 17.2)], 0.5, (0, 0, 7.0), bevel=0.05); m.push((0, 13.3, 7.3)); m.lathe(ICE["frame"], [(1.05, 0), (1.05, 0.14), (0.86, 0.18), (0.86, 0.04)], rot=(90, 0, 0), n=20); m.crystal("glow:bfe6ff:glow=2.5", 1.5, 0.36, (0, -0.75, 0.1)); m.pop()
    # rose window
    m.push((0, 19.6, 6.1)); g = "glow:7cc0ff:glow=1.7"; R = 3.4; m.lathe(g, [(0, 0.06), (R, 0.0)], rot=(90, 0, 0), n=36); m.lathe(WT, [(R + 0.75, 0.0), (R + 0.7, 0.35), (R + 0.3, 0.5), (R, 0.3), (R, 0)], rot=(90, 0, 0), n=36)
    for i in range(12): a = i * TAU / 12; m.tube(WT, [(math.sin(a) * 0.8, math.cos(a) * 0.8, 0.12), (math.sin(a) * R, math.cos(a) * R, 0.12)], 0.09, 5); m.tube(WT, [(math.sin(a + 0.26 + q * 0.26) * R * 0.78 + 0, math.cos(a + 0.26 + q * 0.26) * R * 0.78 + 0, 0.12 + 0 * q) for q in np.linspace(-1, 1, 5)], 0.06, 5)
    m.tube(WT, [(math.sin(a) * 0.8, math.cos(a) * 0.8, 0.14) for a in np.linspace(0, TAU, 17)], 0.12, 6); m.tube(WT, [(math.sin(a) * 2.0, math.cos(a) * 2.0, 0.14) for a in np.linspace(0, TAU, 25)], 0.07, 6); m.pop()
    leaf(m, S, 5.0, 5.0, 8.6, (0, 0, 4.7), 0); m.hits = m.hits[:-1]; m.hit((22, 23, 1.6), (0, 0, 5.2), base=True)
    m.box(SLATE[0], (1.2, 1, 1), (0, -60, 0)) if False else None
    for s in (-1, 1): m.push((s * 5.9, 22.9 + 5.6, -4), (0, 0, s * -45.2)); [m.box(SLATE[(i + j) % 3], (1.02, 0.14, 1.05), (((j) - 7.3) * 1.0, 0.12 * (i % 2) * 0, i * 1.02 - 9.0), (0, 0, 2.0), 0.02, jitter=0.02) for i in range(19) for j in range(16)]; m.pop()
    # flanking towers, wings and buttresses
    for s in (-1, 1):
        tower(m, (s * 13.4, 0, 5.4), 3.5, 31, 5, 8, 14.5, seed=3 + s); tower(m, (s * 42.5, 0, 2.6), 4.3, 21, 3, 8, 12.0, seed=7 + s)
        for i in range(4):
            x = s * (20.0 + i * 5.6); W = 5.6; m.push((x, 0, 3.0), (0, 90, 0)); h = Hole(3.0, 2.2, 7.6, 10.4, 0.62); wallface(m, S, W, lambda z: 15.0 + 0 * z, h, 0.0, 0.8, 8); m.pop(); pane(m, S, 3.0, 5.4, 8.2, (x, 2.2, 2.5), 0, glow="glow:7cc0ff:glow=%s", lit=1.3); m.tube(WT, [(x + u * 1.62, 7.6 + 2.95 * float(gothic(u, 0.62)), 3.05) for u in np.linspace(-1, 1, 15)], 0.18, 6); m.box(WT, (3.6, 0.3, 0.6), (x, 2.05, 3.15), bevel=0.05); m.box(WT, (W, 0.42, 0.5), (x, 14.9, 3.1), bevel=0.06); m.box(WT, (W, 0.5, 0.4), (x, 0.25, 3.15), bevel=0.06)
            bx = s * (17.2 + i * 5.6); m.box(WD_, (1.0, 10.5, 2.4), (bx, 5.25, 4.0), bevel=0.06); m.box(WT, (1.2, 0.3, 2.6), (bx, 7.0, 4.0), bevel=0.05); m.box(WD_, (0.9, 5.0, 1.3), (bx, 12.8, 3.4), bevel=0.05); m.prism(WT, [(-0.6, 0), (0.6, 0), (0, 2.6)], 1.2, (bx, 15.2, 3.4), bevel=0.04); m.hit((1.0, 10, 2.4), (bx, 0, 4.0), base=True)
            for j in range(4): m.push((x - s * 0 + (j - 1.5) * 1.4, 15.1, 3.1)); m.box(WT, (0.9, 0.9, 0.24), (0, 0.45, 0), bevel=0.03); m.prism(WT, [(-0.45, 0), (0.45, 0), (0, 0.6)], 0.22, (0, 0.9, 0), bevel=0.02); m.pop()
        m.hit((25, 15, 1.4), (s * 28.4, 0, 2.4), base=True)
        # wing roofs
        for i in range(14):
            for j in range(23): m.box(SLATE[(i * 5 + j * 3) % 3], (1.06, 0.12, 0.92), (s * (17.6 + j * 1.0), 15.3 + i * 0.56, 2.2 - i * 0.62), (42, 0, 0), 0.015, jitter=0.015)
        drips(m, s * 28 - 11, s * 28 + 11, 14.6, 3.5, 5 + s, 1.5, 0.5)
    drips(m, -4.4, 4.4, 11.2, 7.4, 9, 1.0, 0.5)
    for i, (x, z, k) in enumerate([(-17, 8.5, 1.0), (18, 9.0, 1.2), (-31, 7.8, 1.5), (33, 8.0, 1.2), (-44, 9.0, 1.7), (46, 8.6, 1.6)]):
        for j in range(5): m.crystal("ice:8cbce8:rough=0.2", k * (2.4 - 0.4 * j), k * 0.42, (x + (j - 2) * 0.55 * k, -Y - 0.2, z + (j % 2) * 0.5), ((j - 2) * 6, j * 60, (2 - j) * 11), seed=i * 7 + j)
    m.pop(); return m
@model
def wait__gatehouse():
    """Finch's gatehouse. The road passes under it along z; the study is the lit room on the +x side."""
    m = M(21); st = WD_; W, D, H = 5.0, 5.4, 6.4
    for s in (-1, 1):
        op = (lambda x, y: abs(x) < 0.7 and y < 2.4) if s > 0 else None
        for sz, yaw in ((1, 0), (-1, 180)): m.wall(st, 3.2, H, 0.55, (s * 4.4, 0, sz * (D / 2 - 0.28)), (0, yaw, 0), 0.46, 0, 3 + s, (lambda x, y: abs(x) < 0.55 and 1.2 < y < 3.1) if sz > 0 else None, 0.02)
        m.wall(st, D, H, 0.55, (s * 5.75, 0, 0), (0, 90, 0), 0.46, 0, 5 + s, (lambda x, y: abs(x) < 0.6 and 1.3 < y < 3.2) if s > 0 else None, 0.02); m.wall(st, D, H, 0.55, (s * 3.05, 0, 0), (0, 90, 0), 0.46, 0, 8 + s, op, 0.02)
        for sz in (-1, 1): m.lathe(WT, [(1.15, 0), (1.05, 0.5), (0.95, 0.7), (0.95, H + 2.6), (1.25, H + 3.1), (1.25, H + 3.5), (1.0, H + 3.5)], (s * 5.9, 0, sz * D / 2), n=12, crease=30); spire(m, (s * 5.9, H + 3.5, sz * D / 2), 1.15, 4.2, 6); m.hit((1.9, 9, 1.9), (s * 5.9, 0, sz * D / 2), base=True)
    for sz in (-1, 1): m.arch(WT, W + 0.6, 3.4, 0.7, 0.75, (0, 0, sz * (D / 2 - 0.2)), None, 0.45, 15, 3, key=ICE["frame"]); m.wall(st, 6.4, 2.6, 0.5, (0, 7.1, sz * (D / 2 - 0.3)), None, 0.44, 0, 12, (lambda x, y: abs(abs(x) - 1.4) < 0.42 and 0.7 < y < 2.0), 0.02); [m.prism("glow:ffc878:glow=1.5", pane_poly(0.84, 0.8, 1.35, 0.5), 0.04, (x, 7.75, sz * (D / 2 - 0.36)), bevel=0.01) for x in (-1.4, 1.4)]; m.box(WT, (13.4, 0.36, 0.5), (0, 9.8, sz * D / 2), bevel=0.06)
    for sz in (-1, 1): m.prism(st, [(-6.2, 0), (6.2, 0), (0, 4.0)], 0.4, (0, 9.7, sz * (D / 2 - 0.25)), bevel=0.04); m.push((0, 11.1, sz * (D / 2 - 0.02)), (0, 0 if sz > 0 else 180, 0)); m.lathe("glow:ffc878:glow=1.5", [(0, 0.03), (0.62, 0)], rot=(90, 0, 0), n=18); m.lathe(WT, [(0.86, 0), (0.84, 0.14), (0.62, 0.12), (0.62, 0)], rot=(90, 0, 0), n=18); [m.box(ICE["lead"], (1.2, 0.05, 0.05), (0, 0, 0.05), (0, 0, q), 0.01) for q in (0, 60, 120)]; m.pop(); [m.wall(st, 1.5, 3.4, 0.5, (q * 3.95, 6.4, sz * (D / 2 - 0.3)), None, 0.44, 0, 15) for q in (-1, 1)]
    gable(m, SLATE, D + 0.4, 12.0, 4.0, (0, 9.8, 0), 90, 0.45, "wood:4a5468", 4, 0, 0.4, False); m.box("wood:5a6478:moss=0", (6.0, 0.24, D - 0.4), (0, 6.95, 0), bevel=0.03)
    [m.prism("glow:ffc878:glow=1.6", pane_poly(1.1, 1.1, 1.85, 0.5), 0.05, (4.4, 1.25, sz * (D / 2 - 0.30)), bevel=0.01) for sz in (1,)]; m.push((5.75, 1.35, 0), (0, 90, 0)); m.prism("glow:ffc878:glow=1.6", pane_poly(1.2, 1.1, 1.85, 0.5), 0.05, bevel=0.01); m.pop()
    # the study
    m.box("wood:6a4a34:moss=0", (2.4, 0.1, D - 1.1), (4.4, 0.06, 0), bevel=0.01); shelf(m, 2.2, 2.6, (5.36, 0.1, -1.0), -90, 5, 4); m.push((4.3, 0.1, 1.2)); m.box("wood:5a3a26:moss=0", (1.6, 0.08, 0.8), (0, 0.78, 0), bevel=0.02); [m.box("wood:4a2e1e:moss=0", (0.08, 0.78, 0.08), (sx * 0.7, 0.39, z * 0.3), bevel=0.01) for sx in (-1, 1) for z in (-1, 1)]; books(m, 0.7, (-0.3, 0.82, 0.18), 0, 5); m.lathe("linen:efe6cf", [(0, 0), (0.04, 0), (0.035, 0.2), (0, 0.21)], (0.55, 0.82, 0.1), n=8); m.crystal("glow:ffc070:glow=6", 0.09, 0.02, (0.55, 1.03, 0.1)); m.box("paper:e8dcc0", (0.32, 0.03, 0.42), (0.12, 0.84, -0.12), (0, 12, 0), 0.006); m.pop()
    drips(m, -3, 3, 9.6, D / 2 + 0.2, 3, 0.9); drips(m, -3, 3, 9.6, -D / 2 - 0.2, 4, 0.9); m.lathe(IRW, [(0.02, 0.62), (0.05, 0.56), (0.24, 0.46), (0.20, 0.42)], (0, 4.6, 0), n=6); m.lathe("glow:ffcf90:glow=4", [(0, 0.02), (0.12, 0.06), (0.14, 0.3), (0, 0.42)], (0, 4.6, 0), n=8); m.tube(IRW, [(0, 5.2, 0), (0, 6.9, 0)], 0.015, 4); return m
def rail(m, L, at=(0, 0, 0), yaw=0, h=1.05, n=None):
    """A balustrade of carved ice along x."""
    m.push(at, (0, yaw, 0)); n = n or max(2, int(L / 0.62)); m.box(WT, (L, 0.2, 0.44), (0, 0.10, 0), bevel=0.04); m.box(WT, (L, 0.18, 0.40), (0, h - 0.09, 0), bevel=0.05); [m.lathe("ice:a8d0f0:rough=0.2,bumpy=0.2", [(0.13, 0.2), (0.15, 0.28), (0.08, 0.36), (0.14, 0.55), (0.07, 0.78), (0.12, h - 0.18)], ((i + 0.5) / n * L - L / 2, 0, 0), n=8) for i in range(n)]; m.hit((L, h, 0.4), base=True); return m.pop()
@model
def wait__bridge():
    """Twelve metres of the Long Bridge along z; roadway at y = 0, a pier and arch beneath."""
    m = M(22); r = np.random.default_rng(22); flags(m, "stone:c4d2e2:moss=0,bumpy=0.4", 6.6, 12.0, (0, 0, 0), 0.95, 0.2, 5); m.box(WD_, (7.4, 0.9, 12.0), (0, -0.66, 0), bevel=0.05)
    for s in (-1, 1):
        rail(m, 9.6, (s * 3.45, 0, 0), 90); m.push((s * 3.6, 0, 6.0)); m.pop()
        for z in (-6.0, 6.0):
            m.push((s * 3.5, 0, z)); m.box(WT, (1.15, 1.35, 1.15), (0, 0.67, 0), bevel=0.06) if z < 0 else None; m.pop()
        A = np.linspace(-1, 1, 25); Y = lambda u: -9.6 + 8.0 * math.sqrt(max(0, 1 - u * u)); m.tube(WT, [(s * 3.5, Y(u), u * 4.9) for u in A], 0.34, 7)
        for a, b in zip(A[:-1], A[1:]): P = [(s * 3.5, Y(a), a * 4.9), (s * 3.5, Y(b), b * 4.9), (s * 3.5, -1.0, b * 4.9), (s * 3.5, -1.0, a * 4.9)]; m.add(WD_, P if s < 0 else P[::-1], [[0, 1, 2, 3]], tone=r.uniform(0.4, 0.6))
        P = [(s * 3.5, -40, -6), (s * 3.5, -40, -4.9), (s * 3.5, -1.0, -4.9), (s * 3.5, -1.0, -6)]
    A = np.linspace(-1, 1, 21); m.sheet(WD_, lambda u, v: np.stack([(v - 0.5) * 7.0, -9.6 + 8.0 * np.sqrt(np.maximum(0, 1 - (u * 2 - 1) ** 2)), (u * 2 - 1) * 4.9], -1), 24, 3, 0, 0.35, edge=0)
    m.box(WD_, (7.6, 36, 2.3), (0, -18.9, -6.0), bevel=0.1, taper=0.92); m.box(WT, (8.2, 0.6, 2.8), (0, -9.6, -6.0), bevel=0.1); [m.prism(WD_, [(-1.15, 0), (1.15, 0), (0, 1.6)], 30, (s * 3.8, -22, -6.0), (90, 0, 0) if False else (-90, 0, 90 * s), 0.05) for s in (-1, 1)]; drips(m, -3.4, 3.4, -1.2, 4.6, 6, 1.6, 0.6)
    m.hits = [h for h in m.hits]; m.hit((7.4, 1.0, 12.02), (0, -0.5, 0)); return m
@model
def wait__bridge_statue():
    """A courtier on a plinth at the side of the bridge, holding a lamp. Faces +z."""
    m = M(23); m.box(WT, (1.3, 1.5, 1.3), (0, 0.75, 0), bevel=0.07); m.box(WT, (1.5, 0.24, 1.5), (0, 1.55, 0), bevel=0.05); q = "ice:9cc4ec:rough=0.25,bumpy=0.5"; m.lathe(q, [(0.62, 1.66), (0.52, 2.2), (0.36, 2.9), (0.30, 3.25), (0.38, 3.6), (0.34, 3.9), (0.12, 4.05), (0.11, 4.15)], n=20, wob=0.05, flute=9); m.rock(q, (0.36, 0.46, 0.38), (0, 4.36, 0.03), seed=2, n=9, lump=0.05, facet=False); m.lathe(q, [(0.24, 4.44), (0.40, 4.40), (0.30, 4.62), (0.16, 4.86), (0.04, 5.25), (0, 5.28)], n=12); m.tube(q, curve([(0.34, 3.75, 0), (0.52, 3.35, 0.24), (0.36, 3.3, 0.66)], 9), [0.13, 0.10, 0.07], 8); m.tube(q, curve([(-0.34, 3.75, 0), (-0.50, 3.2, 0.10), (-0.28, 2.9, 0.34)], 9), [0.13, 0.10, 0.07], 8); m.push((0.36, 2.75, 0.72)); m.lathe(IRW, [(0.02, 0.52), (0.05, 0.46), (0.17, 0.38), (0.14, 0.35)], n=6); m.lathe("glow:9cd4ff:glow=4", [(0, 0.02), (0.08, 0.05), (0.10, 0.24), (0, 0.34)], n=8); m.lathe(IRW, [(0.14, 0.03), (0.16, 0), (0.04, -0.05), (0, -0.06)], n=6); m.pop(); m.hits = []; m.hit((1.3, 4.4, 1.3), base=True); return m
@model
def wait__bridge_gate():
    """Twin pylons where the bridge meets the rock. Passage along z."""
    m = M(24)
    for s in (-1, 1): m.box(WD_, (2.4, 9.0, 3.0), (s * 4.7, 4.5, 0), bevel=0.1, taper=0.9); m.box(WT, (2.8, 0.5, 3.4), (s * 4.7, 0.25, 0), bevel=0.08); m.box(WT, (2.6, 0.4, 3.2), (s * 4.7, 6.2, 0), bevel=0.08); m.box(WT, (2.7, 0.5, 3.2), (s * 4.7, 9.1, 0), bevel=0.08); spire(m, (s * 4.7, 9.3, 0), 1.35, 4.6, 4); m.prism("glow:7cc0ff:glow=1.5", pane_poly(0.8, 1.8, 2.7, 0.62), 0.06, (s * 4.7, 2.2, 1.44), bevel=0.01); m.hit((2.6, 9, 3.2), (s * 4.7, 0, 0), base=True)
    m.arch(WT, 7.0, 4.2, 0.6, 1.2, pointed=0.55, n=17, seed=4, legs=False, key=ICE["frame"]); drips(m, -3.2, 3.2, 7.6, 0, 7, 1.0); m.tube(ICE["frame"], [(u * 3.5, 4.2 + 3.6 * float(gothic(u, 0.55)), 0.62) for u in np.linspace(-0.98, 0.98, 21)], 0.10, 6); return m
@model
def wait__fountain():
    """It stopped in mid-air."""
    m = M(25); m.lathe(WT, [(4.2, 0), (4.2, 0.18), (3.9, 0.24), (3.8, 0.75), (4.05, 0.85), (4.05, 1.0), (3.5, 1.0), (3.45, 0.55), (0, 0.5)], n=40); m.lathe("ice:86bce8:rough=0.08,bumpy=0.2", [(3.5, 0.82), (0, 0.86)], n=36); m.lathe(WT, [(0.8, 0.5), (0.6, 1.0), (0.42, 1.4), (0.5, 2.2), (1.9, 2.75), (2.0, 2.95), (1.7, 2.95), (0.4, 2.7), (0.30, 3.6), (0.34, 4.0), (1.0, 4.35), (1.05, 4.5), (0.2, 4.45)], n=28); r = np.random.default_rng(25)
    for k, (R0, y0, up, R1, n) in enumerate(((0.05, 4.5, 2.6, 1.5, 12), (1.9, 2.95, 0.15, 2.7, 22), (0.98, 4.5, 0.1, 1.55, 14))):
        for i in range(n): a = (i + r.uniform(-0.2, 0.2)) * TAU / n; c, s = math.cos(a), math.sin(a); yb = 2.9 if k != 1 else 0.86; P = [(c * (R0 + (R1 - R0) * t), y0 + up * 4 * t * (1 - t) * (1 if k == 0 else 1) - (y0 - yb) * t ** 2.2, s * (R0 + (R1 - R0) * t)) for t in np.linspace(0, 1, 10)]; m.tube("ice:c8e6fc:rough=0.06,bumpy=0.3", P, [0.10, 0.07, 0.05, 0.12], 6, wob=0.3, seed=i)
    drips(m, -1.8, 1.8, 2.75, 1.0, 3, 0.7, 0.3); drips(m, -1.8, 1.8, 2.75, -1.0, 4, 0.7, 0.3); m.hits = []; m.hit((7.4, 1.0, 7.4), base=True); m.hit((2.0, 4.4, 2.0), base=True); return m
def singer(m, at, yaw, k, mouth, seed):
    r = np.random.default_rng(seed); m.push(at, (0, yaw, 0), k); c = ["velvet:3a2a5a", "velvet:2a3a6a", "velvet:4a2a4a"][seed % 3]; m.lathe(c, [(0.42, 0), (0.36, 0.5), (0.25, 1.05), (0.29, 1.32), (0.20, 1.46), (0.08, 1.50)], n=16, wob=0.05, flute=8); m.rock("linen:d8b8a0", (0.21, 0.27, 0.23), (0, 1.62, 0.03), seed=1, n=9, lump=0.04, facet=False); m.lathe(c, [(0.13, 1.42), (0.18, 1.58), (0.16, 1.74), (0.08, 1.84), (0, 1.86)], (0, 0, -0.05), n=12); m.rock("stone:2a1a1a", (0.05, 0.05 + 0.04 * mouth, 0.05), (0, 1.555, 0.125), seed=2, n=5, facet=False); [m.box("stone:3a2a22", (0.035, 0.008, 0.01), (s * 0.045, 1.635, 0.14), bevel=0.002) for s in (-1, 1)]; [m.tube(c, curve([(s * 0.24, 1.36, 0), (s * 0.28, 1.08, 0.12), (s * 0.08, 1.12, 0.30)], 7), [0.085, 0.075, 0.06], 7) for s in (-1, 1)]; m.box("paper:efe4c8", (0.30, 0.02, 0.22), (0, 1.16, 0.34), (28, 0, 0), 0.004); m.pop()
@model
def wait__choir():
    """Twelve voices, one note, and the ice that closed over them. Faces +z."""
    m = M(26); r = np.random.default_rng(26)
    for i in range(3): m.box(WT, (7.4 + 1.2 * i, 0.4 + 0.4 * i, 1.1), (0, (0.4 + 0.4 * i) / 2, -i * 1.1), bevel=0.05)
    k = 0
    for row, n in enumerate((4, 4, 4)):
        for i in range(n): x = (i - (n - 1) / 2) * (1.55 + 0.12 * row) + (0.35 if row == 1 else 0); singer(m, (x, 0.4 + 0.4 * row, -row * 1.1), -x * 5, r.uniform(0.92, 1.06), r.random(), k); k += 1
    f = Field((-5.6, -0.4, -4.4), (5.6, 5.4, 2.4), 0.24); f.box((0, 1.6, -1.1), (4.4, 1.9, 1.7), k=0.6); f.ball((-2.4, 3.2, -1.4), (2.0, 1.5, 1.2), None, 0.8); f.ball((1.8, 3.6, -1.6), (2.2, 1.4, 1.2), None, 0.8); f.ball((4.0, 0.6, 0.2), (1.2, 1.4, 1.4), None, 0.8); f.ball((-4.0, 0.4, 0.4), (1.2, 1.2, 1.3), None, 0.8); f.noise(0.22, 0.6, 3, ridge=True, seed=3); V, F = f.mesh(5200); m.add("icewall:a8d8fa", V, F, edge=0.4, crease=40); [m.crystal("ice:b8dcf8:rough=0.15", r.uniform(0.8, 2.4), r.uniform(0.18, 0.36), (x, -0.2, z), (r.uniform(-14, 14), r.random() * 360, -x * 3.4), seed=i) for i, (x, z) in enumerate([(-4.9, 0.8), (-4.4, 1.6), (4.8, 1.0), (4.2, 1.8), (-5.3, -1.4), (5.3, -1.2), (2.9, 2.0), (-3.0, 2.0)])]; m.hits = []; m.hit((9.6, 4.4, 4.2), (0, 0, -1), base=True); return m
@model
def wait__carriage():
    """It was going to be the first in the queue."""
    m = M(27); b, g = "wood:2e4470:moss=0,rough=0.35", ICE["frame"]; r = np.random.default_rng(27); m.push((0, 0.0, 0)); m.sheet(b, lambda u, v: np.stack([np.sin((v - 0.5) * math.pi * 1.0) * (0.86 + 0.16 * np.sin(u * math.pi)), 1.0 + 0.62 * (1 - np.cos((v - 0.5) * math.pi)) * 1.0 + 0.30 * np.abs(u * 2 - 1) ** 3, (u - 0.5) * 2.7], -1), 16, 14, 0.05, 0.5)
    for z in (-1.3, 1.3): m.prism(b, [(-0.92, 1.5), (0.92, 1.5), (0.98, 2.2), (0.90, 2.9), (-0.90, 2.9), (-0.98, 2.2)], 0.08, (0, 0, z), bevel=0.03); m.prism("glow:7cc0ff:glow=0.8", [(-0.55, 2.0), (0.55, 2.0), (0.5, 2.7), (-0.5, 2.7)], 0.02, (0, 0, z + (0.05 if z > 0 else -0.05)), bevel=0.004)
    for s in (-1, 1): m.box(b, (0.07, 1.0, 2.6), (s * 0.94, 1.95, 0), bevel=0.02); m.box("glow:7cc0ff:glow=0.8", (0.02, 0.62, 0.8), (s * 0.985, 2.42, 0), bevel=0.005); [m.box(b, (0.07, 0.75, 0.55), (s * 0.94, 2.5, z), bevel=0.02) for z in (-1.0, 1.0)]; m.tube(g, [(s * 1.0, 2.05, -0.42), (s * 1.0, 2.05, 0.42), (s * 1.0, 2.78, 0.42), (s * 1.0, 2.78, -0.42), (s * 1.0, 2.05, -0.42)], 0.03, 5); m.tube(g, [(s * 1.0, 1.5, -1.3), (s * 1.0, 1.5, 1.3)], 0.035, 5)
    m.sheet(b, lambda u, v: np.stack([(u - 0.5) * 2.15, 2.9 + 0.36 * np.sin(u * math.pi), (v - 0.5) * 3.0], -1), 12, 4, 0.05); [m.lathe(g, [(0.10, 0), (0.05, 0.12), (0.12, 0.26), (0, 0.42)], (x, 3.0, z), n=8) for x in (-0.95, 0.95) for z in (-1.35, 1.35)]; m.lathe(g, [(0.24, 0), (0.12, 0.10), (0.26, 0.26), (0.22, 0.42), (0, 0.44)], (0, 3.24, 0), n=12); m.pop()
    for x, z, R in ((-1.15, 1.75, 0.55), (1.15, 1.75, 0.55), (-1.2, -1.6, 0.78), (1.2, -1.6, 0.78)): m.push((x, R - 0.04, z), (0, 0, 90)); m.lathe("wood:c8b480:moss=0", [(R, -0.05), (R, 0.05), (R - 0.10, 0.05), (R - 0.10, -0.05), (R, -0.05)], n=22); m.lathe(g, [(0.13, -0.12), (0.13, 0.12), (0, 0.14)], n=10); [m.tube("wood:c8b480:moss=0", [(0, 0, 0), (math.cos(a) * (R - 0.08), 0, math.sin(a) * (R - 0.08))], 0.028, 5) for a in np.arange(10) * TAU / 10]; m.pop()
    m.tube("wood:2e3c5a", curve([(0, 0.95, -1.9), (0, 0.7, 0), (0, 0.8, 1.9), (0, 0.9, 4.4)], 12), 0.06, 6); m.box(b, (1.3, 0.12, 0.7), (0, 1.75, 1.85), bevel=0.03); drips(m, -1, 1, 2.9, 1.5, 3, 0.4, 0.2); [m.crystal("ice:a8d0f0:rough=0.15", r.uniform(0.5, 1.3), 0.2, (x, -0.1, z), (r.uniform(-20, 20), 0, r.uniform(-20, 20)), seed=i) for i, (x, z) in enumerate([(-1.7, 1.6), (1.8, -1.4), (-1.7, -2.2), (1.6, 2.4), (0.4, -2.4)])]; m.hits = []; m.hit((2.2, 3.0, 4.2), base=True); return m
def icefield(name, seed, spec):
    def f():
        m = M(seed); r = np.random.default_rng(seed)
        for i, (x, z, h, w, lean) in enumerate(spec): m.crystal("ice:%s:rough=0.18,bumpy=0.35" % ["7cb0e4", "94c2ee", "689cd8"][i % 3], h, w, (x, -0.6, z), (z * lean, r.random() * 360, -x * lean), 6, r.uniform(0.25, 0.5), seed * 9 + i)
        [m.rock("stone:d4e2f0:moss=0", (r.uniform(0.5, 1.4), r.uniform(0.3, 0.7), r.uniform(0.5, 1.4)), (r.uniform(-1, 1) * spec[0][3] * 3, 0.05, r.uniform(-1, 1) * spec[0][3] * 3), seed=i, n=7) for i in range(6)]; m.hits = []; [m.hit((w * 1.5, h * 0.8, w * 1.5), (x, 0, z), base=True) for x, z, h, w, _ in spec if w > 0.5]; return m
    f.__name__ = name; return model(f)
icefield("wait__ice_a", 28, [(0, 0, 9.0, 1.4, 5), (1.9, 0.6, 6.2, 1.0, 9), (-1.7, 0.9, 5.4, 0.9, 10), (0.6, -1.8, 4.6, 0.9, 11), (-1.2, -1.6, 3.2, 0.7, 13), (2.6, -1.4, 2.6, 0.5, 14), (-2.8, -0.6, 2.2, 0.5, 14), (0.8, 2.3, 2.8, 0.55, 12)])
icefield("wait__ice_b", 29, [(0, 0, 3.6, 0.7, 9), (0.9, 0.4, 2.4, 0.5, 15), (-0.9, 0.3, 2.0, 0.45, 16), (0.2, -0.9, 1.6, 0.4, 18), (-0.5, 0.9, 1.3, 0.3, 20)])
icefield("wait__ice_c", 30, [(0, 0, 21.0, 2.7, 2), (4.0, 1.5, 14.0, 2.0, 4), (-3.6, 1.4, 12.0, 1.8, 5), (1.2, -3.8, 10.5, 1.7, 5), (-2.8, -3.2, 7.0, 1.2, 6), (5.8, -2.4, 6.0, 1.1, 6), (-6.2, -0.6, 5.0, 1.0, 6), (2.2, 5.0, 6.4, 1.1, 6)])
@model
def wait__arch():
    """A gateway the wind made."""
    f = Field((-9, -2, -4), (9, 11, 4), 0.34); f.path(curve([(-6.4, -2, 0), (-6.0, 3.6, 0.4), (-2.6, 7.6, 0), (2.2, 7.9, -0.4), (5.8, 4.2, 0), (6.6, -2, 0.3)], 26), [1.9, 1.35, 1.0, 1.0, 1.4, 2.0], 0.8); f.noise(0.5, 0.35, 3, ridge=True, stretch=(1, 0.6, 1), seed=6); V, F = f.mesh(9000); m = M(31); m.add("ice:8cbcec:rough=0.2,bumpy=0.5", V, F, edge=0.4, crease=40); m.colm = [f.mesh(1800)]; drips(m, -4, 4, 6.8, 0, 6, 1.4); return m
@model
def wait__lamp():
    m = M(32); m.lathe(IRW, [(0.28, 0), (0.26, 0.14), (0.14, 0.24), (0.08, 0.6), (0.06, 3.3), (0.11, 3.36), (0.05, 3.44)], n=12); [m.tube(IRW, curve([(0, 2.8, 0), (s * 0.35, 3.0, 0), (s * 0.62, 3.35, 0), (s * 0.62, 3.05, 0)], 9), 0.026, 6) for s in (-1, 1)]; m.lathe(ICE["frame"], [(0.05, 3.4), (0.10, 3.5), (0, 3.95)], n=6)
    for s in (-1, 1): m.push((s * 0.62, 2.42, 0)); m.lathe(IRW, [(0.02, 0.64), (0.05, 0.58), (0.20, 0.47), (0.17, 0.43)], n=6); m.lathe("glow:9cd4ff:glow=4", [(0, 0.02), (0.10, 0.06), (0.12, 0.3), (0, 0.42)], n=8); m.lathe(IRW, [(0.17, 0.04), (0.19, 0), (0.05, -0.07), (0, -0.08)], n=6); m.pop()
    m.hits = []; m.hit((0.3, 3.3, 0.3), base=True); return m
@model
def wait__railing():
    """Three metres of iron fence along x."""
    m = M(33); [m.box(IRW, (3.0, 0.06, 0.06), (0, y, 0), bevel=0.012) for y in (0.25, 1.25)]; [m.tube(IRW, [(x, 0, 0), (x, 1.5, 0)], 0.022, 5) for x in np.linspace(-1.35, 1.35, 10)]; [m.lathe(ICE["frame"], [(0.02, 1.48), (0.045, 1.54), (0, 1.70)], (x, 0, 0), n=5) for x in np.linspace(-1.35, 1.35, 10)]; m.box(IRW, (0.14, 1.75, 0.14), (-1.5, 0.87, 0), bevel=0.02); m.lathe(ICE["frame"], [(0.10, 1.75), (0.12, 1.85), (0, 2.02)], (-1.5, 0, 0), n=8); m.hits = []; m.hit((3.0, 1.7, 0.2), base=True); return m
@model
def wait__kitchen():
    """The palace kitchens, open to the sky: hearth wall at the back (-z), low walls round a tiled floor. 14 x 11 m."""
    m = M(34); st = "stone:98a8bc:moss=0"; flags(m, "stone:a8b8c8:moss=0,bumpy=0.4", 13.6, 10.6, (0, 0.02, 0), 0.9, 0.18, 4, 0.12); m.hit((13.6, 0.3, 10.6), (0, -0.14, 0)); m.wall(st, 14.0, 6.2, 0.7, (0, 0, -5.4), None, 0.46, 0.35, 3, lambda x, y: abs(x) < 1.9 and y < 2.6 + 0.5 * math.sqrt(max(0, 1 - (x / 1.9) ** 2))); m.wall(st, 11, 4.4, 0.65, (-6.9, 0, 0), (0, 90, 0), 0.46, 0.6, 4, lambda x, y: abs(x - 1.5) < 0.9 and 1.2 < y < 3.2); m.wall(st, 11, 4.0, 0.65, (6.9, 0, 0), (0, 90, 0), 0.46, 0.7, 5); [m.wall(st, 4.6, 2.6, 0.65, (s * 4.7, 0, 5.4), None, 0.46, 0.55, 6 + s) for s in (-1, 1)]
    m.arch(WT, 3.8, 2.3, 0.6, 0.95, (0, 0, -5.25), None, 0, 13, 3, key=ICE["frame"]); m.push((0, 0, -6.4)); m.box("stone:3a4250:moss=0", (4.4, 4.0, 0.3), (0, 2, -0.7), bevel=0.03); [m.box("stone:3a4250:moss=0", (0.3, 4, 1.4), (s * 2.1, 2, 0), bevel=0.03) for s in (-1, 1)]; m.box("stone:98a8bc:moss=0", (3.0, 6.0, 1.7), (0, 6.6, 0), bevel=0.08, taper=0.8); r = np.random.default_rng(34)
    for i in range(9): m.tube("wood:4a3a34", [(r.uniform(-1.2, 1.2), 0.15 + 0.1 * (i % 3), -0.4), (r.uniform(-1.2, 1.2), 0.2 + 0.1 * (i % 3), 0.5)], 0.09, 7)
    [m.crystal("ice:9cd0f8:rough=0.1,glow=0.2", r.uniform(0.6, 1.5), r.uniform(0.12, 0.22), (r.uniform(-1.1, 1.1), 0.3, r.uniform(-0.3, 0.3)), (r.uniform(-15, 15), 0, r.uniform(-15, 15)), seed=i) for i in range(11)]; m.pop(); m.tube("iron:3a3c42", [(-1.7, 2.0, -5.9), (1.7, 2.0, -5.9)], 0.05, 6); m.lathe("iron:33353b", [(0, 0.0), (0.42, 0.08), (0.55, 0.4), (0.48, 0.72), (0.54, 0.76), (0.46, 0.74), (0.40, 0.55)], (0.3, 0.9, -5.7), n=18); m.tube("iron:3a3c42", curve([(-0.18, 1.6, -5.7), (0.3, 2.0, -5.8), (0.78, 1.6, -5.7)], 9), 0.02, 5)
    for x, z, a in ((-3.2, 0.4, 0), (3.4, -0.6, 90)): m.push((x, 0, z), (0, a, 0)); m.box("wood:6a5a50:moss=0", (3.2, 0.12, 1.1), (0, 0.92, 0), bevel=0.02); [m.box("wood:5a4a42:moss=0", (0.14, 0.9, 0.14), (sx * 1.4, 0.45, sz * 0.42), bevel=0.02) for sx in (-1, 1) for sz in (-1, 1)]; [m.lathe(["bronze:9a7048", "silver:c0ccd8", "stone:c8b8a0"][i % 3], [(0, 0), (0.12, 0.01), (0.17, 0.12), (0.12, 0.26), (0.14, 0.28)], (-1.2 + i * 0.55, 0.98, r.uniform(-0.3, 0.3)), n=12) for i in range(5)]; m.rock("bone:d8b070", (0.34, 0.18, 0.24), (0.6, 1.06, 0.1), seed=3, n=7, facet=False); m.hit((3.2, 1.0, 1.1), base=True); m.pop()
    m.box(IRW, (3.6, 0.06, 0.06), (0, 3.4, -4.9), bevel=0.01); [m.push((-1.5 + i * 0.6, 3.36, -4.86)) and None or (m.tube("iron:46484e", [(0, 0, 0), (0, -0.5, 0)], 0.012, 4), m.lathe("bronze:a87048", [(0.02, -0.5), (0.18, -0.55), (0.17, -0.72), (0, -0.74)], n=12), m.pop()) for i in range(6)]; drips(m, -6, 6, 5.6, -5.0, 4, 1.1, 0.6); return m
@model
def wait__pavilion():
    """A bandstand for an orchestra that is still tuning."""
    m = M(35); R = 4.2; m.lathe("stone:c8d6e6:moss=0,bumpy=0.4", [(R + 0.9, 0), (R + 0.9, 0.2), (R + 0.5, 0.2), (R + 0.5, 0.4), (0, 0.42)], n=8, crease=20)
    for i in range(8): a = (i + 0.5) * TAU / 8; c, s = math.sin(a), math.cos(a); m.push((c * R, 0.4, s * R)); m.lathe(WT, [(0.26, 0), (0.24, 0.3), (0.13, 0.45), (0.11, 3.4), (0.22, 3.7), (0.24, 3.9)], n=10); m.hit((0.4, 3.8, 0.4), base=True); m.pop(); b = a + TAU / 8; m.tube(ICE["frame"], curve([(c * R, 4.1, s * R), ((c + math.sin(b)) / 2 * R * 1.0, 3.5, (s + math.cos(b)) / 2 * R), (math.sin(b) * R, 4.1, math.cos(b) * R)], 9), 0.06, 5)
    m.lathe(WT, [(R + 0.2, 4.2), (R + 0.5, 4.3), (R + 0.5, 4.55), (R + 0.3, 4.6)], n=8, crease=20); spire(m, (0, 4.6, 0), R + 0.5, 3.8, 8); [m.push((math.sin(a) * 2.2, 0.42, math.cos(a) * 2.2), (0, math.degrees(a) + 180, 0)) and None or (m.tube(IRW, [(0, 0, 0), (0, 1.1, 0)], 0.02, 5), m.box("paper:efe4c8", (0.42, 0.02, 0.30), (0, 1.16, 0.05), (55, 0, 0), 0.004), m.pop()) for a in np.linspace(-1.2, 1.2, 4)]; m.hits.append(m.hits[0]) if False else None; m.hit((8.8, 0.42, 8.8), base=True); return m
@model
def wait__sign():
    """Please take a number."""
    m = M(36); m.tube("wood:4a5468:moss=0", [(0, 0, 0), (0, 2.1, 0)], 0.06, 8); m.box("wood:3a4666:moss=0", (1.5, 0.8, 0.08), (0, 1.75, 0.05), bevel=0.03); m.box("bone:e8e4d8", (1.36, 0.66, 0.02), (0, 1.75, 0.10), bevel=0.006); [m.box("wood:2a3048:moss=0", (w, 0.07, 0.01), (x, y, 0.115), bevel=0.002) for x, y, w in ((-0.36, 1.93, 0.4), (0.18, 1.93, 0.52), (-0.28, 1.78, 0.6), (0.36, 1.78, 0.36), (0, 1.60, 0.24))]; m.box(ICE["frame"], (0.3, 0.34, 0.2), (0.55, 1.15, 0.12), bevel=0.03); m.box("paper:efe4c8", (0.12, 0.18, 0.01), (0.55, 0.96, 0.20), (10, 0, 4), 0.002); m.hits = []; m.hit((0.6, 2, 0.3), base=True); return m
@model
def wait__snowman():
    """Somebody got bored. In three hundred years, somebody was bound to."""
    m = M(37); s = "stone:f0f6fc:moss=0,bumpy=0.7,rough=0.9"; [m.rock(s, (d, d * 0.92, d), (0.02 * i, y, 0), seed=i + 1, n=12, lump=0.05, facet=False) for i, (d, y) in enumerate(((1.15, 0.42), (0.82, 1.18), (0.56, 1.72)))]; [m.rock("stone:16181c:moss=0", (0.05, 0.05, 0.04), p, seed=3, n=4) for p in ((-0.10, 1.80, 0.26), (0.10, 1.80, 0.26), (0, 1.40, 0.40), (0, 1.22, 0.42), (0, 1.04, 0.41))]; m.lathe("leaf:e8822a", [(0.045, 0), (0.03, 0.16), (0, 0.30)], (0.02, 1.72, 0.26), (84, 0, 0), n=8); [m.tube("wood:4a3a30", curve([(q * 0.36, 1.25, 0), (q * 0.75, 1.45, 0.05), (q * 1.0, 1.75, 0.02)], 6), [0.03, 0.012], 5) for q in (-1, 1)]; m.lathe("gold:d8b04a", [(0.24, 0), (0.24, 0.12), (0.22, 0.12), (0.22, 0.0)], (0.02, 1.90, 0), (6, 0, 5), n=14); [m.prism("gold:d8b04a", [(-0.05, 0), (0.05, 0), (0, 0.14)], 0.02, (0.02 + math.sin(a) * 0.23, 2.0, math.cos(a) * 0.23), (0, math.degrees(a), 0), 0.004) for a in np.arange(7) * TAU / 7]; m.tube("silk:8a2a3a", [(math.sin(a) * 0.32, 1.52 + 0.02 * math.sin(a * 3), math.cos(a) * 0.32) for a in np.linspace(0, TAU, 15)], 0.06, 6); m.hits = []; m.hit((0.9, 1.9, 0.9), base=True); return m

if __name__ == "__main__":
    t = 0
    for k, f in ALL.items():
        if len(sys.argv) > 1 and not any(a in k for a in sys.argv[1:]): continue
        o = f(); o, ex = o if isinstance(o, tuple) else (o, None); t += save(k, o, extras=ex)
    print("total", t)
