"""Ashgrove's buildings, ruined and restored, and the remaining things that can be used in the world.
Usage: places.py [name ...]"""
import sys
from build import *
from props import ST, SD, SL, WD, WM, WL, IR, GD, BZ, AM, MO, EARTH, FW, cs, lantern, finial, filigree, blade, make__forge
ALL = {}
def model(f): ALL[f.__name__.replace("__", "/")] = f; return f
def both(f):
    k = f.__name__.replace("__", "/"); ALL[k] = lambda: f(False); ALL[k + "_ruin"] = lambda: f(True); return f
ROOF = ["wood:6d4c33", "wood:7f5a3c", "wood:94714c", "wood:5c3f2b"]; SLATE = ["stone:5f6470", "stone:6b6f78", "stone:545a66", "stone:767a80"]; COP = "bronze:b8683a:rough=0.35"; CHAR = "wood:1c1512"

# ------------------------------------------------------------------ Ashgrove
def anvil(m, at, yaw=0):
    m.push(at, (0, yaw, 0)); m.hit((0.6, 0.85, 0.5), base=True); m.lathe(WD, [(0, 0), (0.27, 0), (0.25, 0.5), (0, 0.5)], n=14, wob=0.04); m.prism(IR, [(-0.16, 0), (0.16, 0), (0.12, 0.08), (0.07, 0.12), (0.07, 0.18), (0.2, 0.24), (0.2, 0.33), (-0.2, 0.33), (-0.2, 0.24), (-0.07, 0.18), (-0.07, 0.12), (-0.12, 0.08)], 0.16, (0, 0.5, 0), bevel=0.012); m.lathe(IR, [(0.07, 0), (0.055, 0.12), (0, 0.28)], (0.2, 0.78, 0), (0, 0, -90), 10); return m.pop()
def barrel(m, at, h=0.85, r=0.33, water=False):
    m.push(at); m.hit((r * 1.8, h, r * 1.8), base=True); m.lathe(WM, [(0, 0), (r * 0.82, 0), (r, h * 0.35), (r, h * 0.65), (r * 0.85, h)] + ([(r * 0.78, h), (r * 0.76, h * 0.86)] if water else [(0, h - 0.02)]), n=16); [m.lathe(IR, [(r * k + 0.004, y - 0.03), (r * k + 0.018, y - 0.03), (r * k + 0.018, y + 0.03), (r * k + 0.004, y + 0.03)], n=16) for y, k in ((h * 0.14, 0.9), (h * 0.35, 1.0), (h * 0.65, 1.0), (h * 0.87, 0.91))]
    if water: m.lathe("glass:16323a", [(0, h * 0.86), (r * 0.78, h * 0.86)], n=16)
    return m.pop()
@both
def sanct__forge(ruin):
    m = M(60); flags(m, [ST, SD], 6.4, 5.4, (0, 0.06, 0), 0.9, seed=1, broken=0.18 if ruin else 0); m.wall(ST, 6.2, 2.7, 0.42, (0, 0.05, -2.45), broken=0.75 if ruin else 0, seed=4, rough=0.035 if ruin else 0.02); m.wall(ST, 3.0 if ruin else 4.6, 2.7, 0.42, (-2.95, 0.05, -0.6), (0, 90, 0), broken=0.85 if ruin else 0, seed=6)
    f = make__forge(); m.join(f, (-1.3, 0.05, -1.35)); (m.box(ST, (0.98, 2.3, 0.98), (-1.3, 3.55, -1.45), bevel=0.05, base=True), m.box(SL, (1.14, 0.16, 1.14), (-1.3, 5.8, -1.45), bevel=0.03, base=True)) if not ruin else None; m.hit((2.4, 3.0, 1.7), (-1.3, 0, -1.4), base=True)
    if ruin:
        rubble(m, [ST, SD], 18, (3.4, 2.9), seed=3, avoid=0.6); beam(m, (-2.9, 0, 2.3), (-2.9, 1.9, 2.3), 0.2, CHAR); beam(m, (2.9, 0, 2.3), (2.75, 1.1, 2.35), 0.2, CHAR); beam(m, (-2.6, 2.5, -2.3), (1.4, 0.2, 1.9), 0.2, CHAR); beam(m, (0.4, 0.25, -1.9), (3.1, 0.3, 1.4), 0.18, CHAR); beam(m, (1.9, 0, -2.1), (2.9, 2.3, -2.3), 0.16, CHAR); weeds(m, 26, (3.4, 2.9), seed=2); return m
    frame(m, 6.0, 4.9, 2.8, (0, 0.05, 0), 2, 2, skip=(1,)); gable(m, ROOF, 6.0, 4.9, 1.9, (0, 2.95, 0), over=0.5, seed=1); anvil(m, (0.75, 0.05, -0.35), 20); barrel(m, (2.2, 0.05, -1.7), water=True); barrel(m, (2.3, 0.05, 0.9))
    m.hit((1.9, 0.9, 0.62), (1.6, 0, -2.0), base=True); m.box(WM, (1.9, 0.1, 0.62), (1.6, 0.86, -2.0), bevel=0.02); [m.box(WD, (0.1, 0.84, 0.1), (x, 0, -2.0 + z), bevel=0.012, base=True) for x in (0.8, 2.4) for z in (-0.2, 0.2)]; m.box(WD, (2.1, 0.09, 0.09), (1.6, 1.95, -2.2), bevel=0.015)
    for i in range(7): x = 0.75 + i * 0.28; m.tube(WL, [(x, 1.92, -2.14), (x, 1.5, -2.14)], 0.014, 5); (m.box(IR, (0.13, 0.07, 0.06), (x, 1.48, -2.14), bevel=0.01) if i % 3 == 0 else m.tube(IR, [(x - 0.02, 1.6, -2.14), (x - 0.04, 1.35, -2.13), (x + 0.02, 1.22, -2.13)], 0.012, 5) if i % 3 == 1 else m.prism(IR, [(-0.05, 0), (0.05, 0), (0.02, 0.2), (-0.02, 0.2)], 0.02, (x, 1.3, -2.14), bevel=0.004))
    m.lathe(SL, [(0.0, 0.07), (0.34, 0.07), (0.36, 0.04), (0.36, -0.04), (0.34, -0.07), (0, -0.07)], (2.3, 0.75, -0.4), (90, 0, 0), 26); [beam(m, (2.3 + s * 0.3, 0.06, -0.4 + z), (2.3, 0.78, -0.4 + z), 0.07, WM) for s in (-1, 1) for z in (-0.16, 0.16)]
    m.tube(IR, [(3.0, 2.55, 2.45), (3.75, 2.55, 2.45)], 0.022, 6); [m.tube(IR, [(3.2 + k, 2.54, 2.45), (3.2 + k, 2.4, 2.45)], 0.008, 4) for k in (0, 0.42)]; m.prism(WL, [(-0.34, -0.26), (0.34, -0.26), (0.34, 0.2), (-0.34, 0.2)], 0.05, (3.41, 2.18, 2.45)); m.prism(IR, [(-0.18, 0.02), (0.2, 0.02), (0.2, 0.1), (0.05, 0.13), (-0.18, 0.13)], 0.03, (3.41, 2.12, 2.49), bevel=0.005); lantern(m, (-2.4, 2.05, 2.45)); lantern(m, (0.0, 2.05, 2.3)); return m
@both
def sanct__chapel(ruin):
    m = M(61); W, D, H = 5.2, 8.0, 3.3; b = 0.72 if ruin else 0; rg = 0.035 if ruin else 0.018; flags(m, [ST, SD, SL], W, D, (0, 0.10, 0), 0.85, seed=3, broken=0.2 if ruin else 0); m.box(SD, (W + 0.7, 0.12, D + 0.7), (0, 0, 0), bevel=0.03)
    hole = lambda x, y: any(abs(x - c) < 0.42 and 0.8 < y < 2.7 for c in (-2.0, 0.2, 2.3)); door = lambda x, y: abs(x) < 0.98 and y < 2.75
    for s in (-1, 1):
        m.wall(ST, D, H, 0.5, (s * W / 2, 0.1, 0), (0, 90, 0), broken=b * (0.9 if s > 0 else 0.6), seed=7 + s, skip=hole, rough=rg)
        for z in (-3.3, -0.9, 1.15, 3.5): m.stone(SL, (0.55, 2.3 if not ruin else 1.2, 0.5), (s * (W / 2 + 0.42), 1.1 if not ruin else 0.55, z), None, 0.02, 4); m.stone(SL, (0.62, 0.3, 0.56), (s * (W / 2 + 0.34), 2.35 if not ruin else 1.2, z), (0, 0, -s * 32), 0.015, 3)
        if not ruin: [lancet(m, 0.72, 1.75, (s * W / 2, 0.92, -c if s > 0 else -c), 90, seed=int(c * 7 + s * 3) + 20, glow=("ffb45a", "ff8a3a", "ffd890", "8fb6ff", "c84a3a")) for c in (-2.0, 0.2, 2.3)]
    m.wall(ST, W, H, 0.5, (0, 0.1, -D / 2), broken=b * 0.5, seed=12, skip=(lambda x, y: abs(x) < 0.8 and 1.1 < y < 3.4), rough=rg); m.wall(ST, W, H, 0.5, (0, 0.1, D / 2), broken=b, seed=13, skip=door, rough=rg); m.arch(SL, 1.7, 1.9, 0.26, 0.62, (0, 0.1, D / 2), pointed=0.5, n=9, seed=2)
    if ruin: rubble(m, [ST, SD], 26, (3.2, 4.6), seed=8, avoid=0.5); beam(m, (-2.3, 2.6, -2.5), (1.8, 0.2, -0.8), 0.2, CHAR); beam(m, (2.3, 1.8, 1.0), (-1.2, 0.2, 2.2), 0.2, CHAR); beam(m, (-1.5, 0.2, -3), (1.2, 0.3, 0.6), 0.16, CHAR); weeds(m, 34, (3.2, 4.4), seed=5); m.join(bell_m(0.55), (1.0, 0.35, 0.9), (68, 30, 20)); return m
    lancet(m, 1.45, 2.7, (0, 1.05, -D / 2), 0, seed=77, glow=("ffb45a", "ff8a3a", "ffe0a0", "c84a3a", "e8a03a"), lit=2.0); R = 3.1; C = []
    for z in (-D / 2, D / 2):
        y = H + 0.1; k = 0
        while y < H + R - 0.2:
            w = W * max(0.04, 1 - (y + 0.30 - H) / (R + 0.02)); n = max(1, round(w / 0.62)); [m.stone(ST, (w / n - 0.014, 0.33, 0.5), (-w / 2 + (i + 0.5) * w / n, y + 0.17, z), None, 0.018, 3) for i in range(n)]; y += 0.345; k += 1
    gable(m, SLATE, D, W, R, (0, H + 0.12, 0), 90, over=0.35, seed=4, sw=0.30); m.push((0, H + R + 0.05, D / 2 - 0.6)); m.wall(SL, 1.0, 0.5, 0.95, course=0.25, seed=3)
    for x in (-0.38, 0.38):
        for z in (-0.35, 0.35): m.box(WD, (0.12, 1.25, 0.12), (x, 0.5, z), bevel=0.015, base=True)
    m.push((0, 1.78, 0)); [slope(m, SLATE, 1.25, 0.72, 0.95, (0, 0.95, 0), a, seed=a, sw=0.25) for a in (0, 90, 180, 270)] if False else cone_roof(m, SLATE, 0.62, 1.15, over=0.18, rows=6, seed=9, sw=0.24); m.pop(); m.join(bell_m(0.42), (0, 1.12, 0)); m.pop()
    m.hit((1.9, 1.0, 0.75), (0, 0.1, -D / 2 + 1.0), base=True); m.box(SL, (1.9, 0.9, 0.75), (0, 0.1, -D / 2 + 1.0), bevel=0.03, base=True); m.box("linen:e4d8bc", (1.5, 0.02, 0.8), (0, 1.02, -D / 2 + 1.0), bevel=0.005); [m.lathe("linen:efe6cf", [(0, 0), (0.035, 0), (0.03, h), (0, h + 0.01)], (x, 1.03, -D / 2 + 1.0), n=8) or m.crystal("glow:ffc070:glow=6", 0.07, 0.014, (x, 1.04 + h, -D / 2 + 1.0)) for x, h in ((-0.7, 0.2), (-0.5, 0.3), (0.5, 0.26), (0.68, 0.16), (0, 0.36))]
    for z in (-0.6, 0.9, 2.3):
        for s in (-1, 1): m.hit((1.7, 0.55, 0.42), (s * 1.35, 0, z), base=True); m.box(WM, (1.7, 0.07, 0.36), (s * 1.35, 0.52, z), bevel=0.015); m.box(WM, (1.7, 0.42, 0.06), (s * 1.35, 0.82, z + 0.19), (-6, 0, 0), 0.012); [m.box(WD, (0.07, 0.5, 0.36), (s * 1.35 + q, 0.0, z), bevel=0.01, base=True) for q in (-0.78, 0.78)]
    for s in (-1, 1): m.push((s * 0.85, 0.1, D / 2 + 0.1), (0, s * 62, 0)); m.prism(WD, [(0, 0), (-s * 0.86, 0), (-s * 0.86, 2.0 + 0.7), (-s * 0.6, 2.35), (0, 1.95)] if False else [(0, 0), (-s * 0.84, 0), (-s * 0.84, 2.75), (-s * 0.4, 2.45), (0, 1.9)], 0.07, bevel=0.015); [m.box(IR, (0.66, 0.06, 0.09), (-s * 0.36, y, 0), bevel=0.01) for y in (0.5, 1.5)]; m.pop()
    lantern(m, (-1.45, 2.0, D / 2 + 0.45)); lantern(m, (1.45, 2.0, D / 2 + 0.45)); [m.tube(IR, [(x, 2.6, D / 2 + 0.2), (x, 2.6, D / 2 + 0.45)], 0.018, 5) for x in (-1.45, 1.45)]; return m
def bell_m(k=1.0, mat=BZ):
    b = M(5); b.push((0, 0, 0), None, k); b.lathe(mat, [(0.0, 1.0), (0.12, 0.98), (0.3, 0.86), (0.36, 0.62), (0.42, 0.34), (0.56, 0.1), (0.62, 0.0), (0.56, 0.01), (0.46, 0.14), (0.34, 0.5), (0.2, 0.8), (0, 0.86)], n=24, crease=30); b.lathe(mat, [(0.40, 0.42), (0.425, 0.44), (0.41, 0.47)], n=24); b.tube(mat, [(0.1 * math.cos(t), 1.03 + 0.1 * math.sin(t), 0) for t in np.linspace(0, TAU, 14)], 0.035, 6); b.tube(IR, [(0, 0.85, 0), (0, 0.12, 0)], 0.025, 6); b.rock(IR, (0.16, 0.18, 0.16), (0, 0.06, 0), seed=1, n=7, lump=0.03, facet=False); b.pop(); return b
def ringwall(m, mat, r, h, gap=0.0, course=0.33, t=0.42, seed=0, broken=0.0, holes=(), at=(0, 0, 0)):
    """Round wall. gap: half angle of the doorway at +z. holes: [(angle, half angle, y0, y1)]."""
    q = np.random.default_rng(seed); y = 0; row = 0; m.push(at)
    while y < h - 0.02:
        c = min(course * q.uniform(0.9, 1.1), h - y); n = max(8, round(TAU * r / 0.62)); top = h
        for i in range(n):
            a = ((i + 0.5 * (row % 2)) / n * 360 + 180) % 360 - 180; tp = h * (1 - broken * (0.5 + 0.5 * math.sin(math.radians(a * 2) + seed) + q.random() * 0.2))
            if (abs(a) < gap and y < 2.3) or y + c * 0.5 > tp or any(abs((a - ha + 180) % 360 - 180) < hw and lo < y + c / 2 < hi for ha, hw, lo, hi in holes): continue
            s, k = math.sin(math.radians(a)), math.cos(math.radians(a)); m.stone(mat if isinstance(mat, str) else mat[q.integers(len(mat))], (TAU * r / n - 0.015, c - 0.014, t), (s * r, y + c / 2, k * r), (0, a, 0), 0.02, 3)
        y += c; row += 1
    n = 24
    for i in range(n):
        a = (i / n * 360 + 180) % 360 - 180; hh = h * (1 - broken * (0.6 + 0.5 * math.sin(math.radians(a * 2) + seed)))
        if abs(a) >= gap + 2 and hh > 0.3: m.hit((TAU * r / n * 1.05, hh, t), (math.sin(math.radians(a)) * r, 0, math.cos(math.radians(a)) * r), (0, a, 0), base=True)
    return m.pop()
@both
def sanct__still(ruin):
    m = M(62); R = 2.35; m.lathe(SD, [(0, 0.08), (R + 0.35, 0.08), (R + 0.4, 0)], n=28); flags(m, [ST, SD], R * 2, R * 2, (0, 0.16, 0), 0.75, seed=5, disc=R * 0.92, broken=0.15 if ruin else 0); ringwall(m, [ST, SD, ST], R, 3.1, 24, seed=2, broken=0.8 if ruin else 0, holes=((95, 11, 1.1, 2.3), (-95, 11, 1.1, 2.3), (180, 11, 1.1, 2.3)), at=(0, 0.1, 0))
    if ruin: rubble(m, [ST, SD], 20, (3.0, 3.0), seed=6, avoid=0.4); beam(m, (-1.2, 2.2, -1.5), (1.4, 0.2, 1.2), 0.16, CHAR); weeds(m, 24, (3, 3), seed=7); m.lathe("bronze:5a6a58", [(0, 0), (0.6, 0.02), (0.72, 0.3), (0.5, 0.62), (0.2, 0.7)], (1.3, 0.25, 2.6), (55, 20, 0), 18, wob=0.05); return m
    m.arch(SL, 1.5, 1.75, 0.22, 0.6, (0, 0.1, R + 0.02), n=9, seed=4); cone_roof(m, SLATE, R + 0.1, 2.7, (0, 3.2, 0), 0.45, 12, seed=3, sw=0.32)
    for a in (95, -95, 180): s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); lancet(m, 0.62, 1.2, (s * R, 1.2, c * R), a, seed=a + 200, glow=("a8f07a", "ffd890", "78d8a0", "ffb45a"), depth=0.5)
    for a in (55, -55, 140, -140): shelf(m, 1.25, 1.9, (math.sin(math.radians(a)) * (R - 0.45), 0.16, math.cos(math.radians(a)) * (R - 0.45)), a + 180, 4, seed=a + 150, load="bottles")
    m.push((2.95, 0, 1.55), (0, 30, 0)); m.wall(ST, 1.2, 0.55, 1.2, course=0.27, seed=8); m.lathe(COP, [(0, 0), (0.52, 0.0), (0.66, 0.16), (0.68, 0.42), (0.5, 0.72), (0.26, 0.86), (0.2, 1.0), (0.24, 1.16), (0.12, 1.32), (0.06, 1.36)], (0, 0.56, 0), n=26); m.tube(COP, curve([(0, 1.85, 0), (0.1, 2.15, 0), (0.55, 2.2, 0.05), (1.05, 1.8, 0.1), (1.2, 1.25, 0.12)], 24), [0.09, 0.05], 10); barrel(m, (1.25, 0, 0.12), 1.0, 0.42, True); [m.rock("glow:ff6a1c:glow=3", (0.14, 0.1, 0.12), (x * 0.18, 0.06, 0.55 + 0.06 * (i % 2)), seed=i, n=4) for i, x in enumerate((-2, -1, 0, 1, 2))]
    m.tube(COP, [(1.25 + 0.27 * math.cos(t), 1.15 - t * 0.035, 0.12 + 0.27 * math.sin(t)) for t in np.linspace(0, 22, 90)], 0.03, 6); m.pop(); m.box(WM, (1.3, 0.08, 0.7), (0, 0.98, -0.2), bevel=0.02); [m.box(WD, (0.09, 0.82, 0.09), (x, 0.16, -0.2 + z), bevel=0.01, base=True) for x in (-0.55, 0.55) for z in (-0.25, 0.25)]; bottle(m, (-0.4, 1.02, -0.1), 1.6, "78b43a", 1); bottle(m, (-0.15, 1.02, -0.3), 1.4, "c8402a", 0); m.lathe(SL, [(0, 0.02), (0.1, 0), (0.15, 0.12), (0.13, 0.12), (0.08, 0.04), (0, 0.04)], (0.25, 1.02, -0.15), n=14); m.tube(SL, [(0.27, 1.08, -0.15), (0.38, 1.28, -0.1)], 0.02, 6)
    for i in range(6): a = i * 60 + 20; x, z = math.sin(math.radians(a)) * 1.5, math.cos(math.radians(a)) * 1.5; m.tube("linen:b89a64", [(x, 3.1, z), (x, 2.75, z)], 0.008, 4); weeds(m, 2, (0.05, 0.05), (x, 2.4, z), seed=i, h=0.32, cols=("leaf:7a7a34", "leaf:a87a3a", "leaf:8a6a8a"))
    lantern(m, (-1.15, 2.0, R + 0.4)); m.tube(IR, [(-1.15, 2.6, R - 0.1), (-1.15, 2.6, R + 0.4)], 0.018, 5); return m
@both
def sanct__library(ruin):
    m = M(63); W, D = 7.0, 5.0; m.box(SD, (W + 0.6, 0.18, D + 0.6), (0, 0, 0), bevel=0.04); (flags(m, [ST, SD], W, D, (0, 0.22, 0), 0.85, seed=2, broken=0.25) if ruin else planks(m, [WM, WL, "wood:7f5a3c"], W, D, (0, 0.20, 0), "x", seed=3)); m.wall(ST, W, 3.0, 0.42, (0, 0.15, -D / 2), broken=0.7 if ruin else 0, seed=5)
    for s in (-1, 1): m.wall(ST, D, 3.0, 0.42, (s * W / 2, 0.15, 0), (0, 90, 0), broken=0.8 if ruin else 0, seed=8 + s, skip=(lambda x, y: abs(x) < 0.5 and 1.0 < y < 2.5))
    if ruin: rubble(m, [ST, SD], 22, (3.8, 3.0), seed=4, avoid=0.4); beam(m, (-3, 2.4, -2.1), (0.8, 0.3, 1.8), 0.18, CHAR); beam(m, (3.2, 2.0, -1.8), (1.2, 0.3, 1.5), 0.18, CHAR); weeds(m, 28, (3.6, 2.8), seed=9); [books(m, 0.7, (x, 0.24, z), a, seed=i, fill=0.6) for i, (x, z, a) in enumerate(((-1.2, 0.8, 20), (1.6, -0.5, 100), (0.2, 1.7, 200)))]; m.arch(SL, 1.7, 1.55, 0.24, 0.5, (-2.2, 0.15, D / 2), n=9, seed=3); return m
    for x in (-2.25, 0, 2.25): m.arch(SL, 1.75, 1.55, 0.25, 0.52, (x, 0.15, D / 2), n=9, seed=int(x) + 5, legs=False, key=GD)
    for x in (-3.37, -1.125, 1.125, 3.37): m.column(SL, 1.72, 0.15, (x, 0.15, D / 2), n=14)
    for i, x in enumerate(np.linspace(-W / 2, W / 2, 12)): m.stone(ST, (W / 11 - 0.01, 0.34, 0.46), (x * 0.955, 3.0, D / 2), None, 0.012, 3)
    for s in (-1, 1): lancet(m, 0.9, 1.5, (s * W / 2, 1.1, 0), 90, seed=33 + s, glow=("ffb45a", "8fb6ff", "ffd890", "a8c8ff"), depth=0.5)
    gable(m, SLATE, W, D, 2.4, (0, 3.2, 0), over=0.45, seed=6, sw=0.32)
    for z, s in ((-D / 2 + 0.4, 0),): [shelf(m, 1.55, 2.5, (x, 0.22, z), 0, 6, seed=int(x * 3) + 40) for x in (-2.55, -0.85, 0.85, 2.55)]
    for s in (-1, 1): shelf(m, 1.3, 2.5, (s * (W / 2 - 0.4), 0.22, -1.35), -s * 90, 6, seed=60 + s)
    for x, y in ((-W / 2 + 0.05, 0),): pass
    for s in (-1, 1):   # gable ends
        y = 3.2; k = 0
        while y < 5.4: w = D * max(0.04, 1 - (y + 0.24 - 3.2) / 2.42); n = max(1, round(w / 0.62)); [m.stone(ST, (0.42, 0.33, w / n - 0.014), (s * W / 2, y + 0.17, -w / 2 + (i + 0.5) * w / n), None, 0.018, 3) for i in range(n)]; y += 0.345
    m.hit((2.1, 0.85, 1.0), (0.2, 0.2, 0.55), base=True); [m.hit((0.36, 2.0, 0.36), (x, 0.15, D / 2), base=True) for x in (-3.37, -1.125, 1.125, 3.37)]; m.hit((W, 0.9, 0.5), (0, 2.75, D / 2)); m.box(WM, (2.1, 0.09, 1.0), (0.2, 0.98, 0.55), bevel=0.02); [m.lathe(WD, [(0, 0), (0.06, 0), (0.04, 0.12), (0.065, 0.4), (0.04, 0.72), (0.06, 0.76)], (0.2 + x, 0.2, 0.55 + z), n=10) for x in (-0.9, 0.9) for z in (-0.36, 0.36)]
    for i, (x, z, a) in enumerate(((-0.55, 0.5, 14), (0.3, 0.7, -20), (0.95, 0.4, 40))): m.push((0.2 + x, 1.05, z), (0, a, 0)); [m.box("leather:" + c, (0.34 - j * 0.02, 0.06, 0.26), (0.01 * j, j * 0.062, 0), (0, j * 9, 0), 0.008) for j, c in enumerate(("6b2f22", "7a5a2a", "2f3a4e")[: 3 - i % 2])]; m.pop()
    m.push((-0.05, 1.03, 0.55)); m.lathe(GD, [(0, 0.03), (0.12, 0.02), (0.14, 0)], n=14); m.tube(GD, [(0, 0.02, 0), (0, 0.16, 0)], 0.014, 6); [m.tube(GD, [((0.17 * math.cos(t)) * math.cos(a), 0.33 + 0.17 * math.sin(t), 0.17 * math.cos(t) * math.sin(a)) for t in np.linspace(0, TAU, 24)], 0.007, 4) for a in (0.2, 1.3, 2.3)]; m.rock("glow:ffb45a:glow=2", (0.08, 0.08, 0.08), (0, 0.33, 0), seed=1, n=6, lump=0, facet=False); m.pop()
    for x in (-1.9, 2.0): m.tube(IR, [(x, 4.3, 0), (x, 2.75, 0)], 0.01, 4); lantern(m, (x, 2.2, 0), 1.1)
    return m
@both
def sanct__hall(ruin):
    m = M(64); W, D = 6.4, 8.4; stairs(m, SL, W + 1.2, 2, (0, 0, D / 2 + 0.95), rise=0.16, tread=0.4); m.box(SL, (W + 0.9, 0.32, D + 0.5), (0, 0, 0), bevel=0.04, base=True); flags(m, [ST, SL], W, D, (0, 0.36, 0), 1.0, seed=8, broken=0.12 if ruin else 0); zs = np.linspace(-D / 2 + 0.4, D / 2 - 0.4, 5)
    for s in (-1, 1):
        for i, z in enumerate(zs):
            h = 3.3 if not ruin else [3.3, 1.1, 2.4, 0.6, 1.7][(i + (s > 0) * 2) % 5]; m.hit((0.5, h, 0.5), (s * (W / 2 - 0.3), 0.34, z), base=True)
            if not ruin: m.column(SL, h, 0.21, (s * (W / 2 - 0.3), 0.34, z), "fluted")
            else: m.lathe(ST, [(0.3, 0), (0.3, 0.2), (0.21, 0.3), (0.2, h - 0.1), (0.08, h), (0, h - 0.05)], (s * (W / 2 - 0.3), 0.34, z), n=18, flute=12)
    m.wall(ST, W, 3.5, 0.45, (0, 0.34, -D / 2 + 0.2), broken=0.7 if ruin else 0, seed=5, skip=(lambda x, y: abs(x) < 0.85 and y < 1.45))
    if ruin: rubble(m, [SL, ST], 18, (3.4, 4.4), (0, 0.34, 0), 0.45, seed=4, avoid=0.5); m.lathe(ST, [(0.2, 0), (0.2, 2.6), (0, 2.6)], (-1.4, 0.55, 1.4), (90, 0, 62), 18, flute=12); m.lathe(ST, [(0.2, 0), (0.2, 1.7), (0, 1.7)], (0.6, 0.55, -1.0), (90, 0, -30), 18, flute=12); weeds(m, 24, (3.2, 4.2), (0, 0.34, 0), seed=9); return m
    m.arch(SL, 1.6, 0.8, 0.28, 0.75, (0, 0.34, -D / 2 + 0.35), n=9, seed=6, key=GD); m.box("iron:1a1614", (1.5, 1.4, 0.05), (0, 1.0, -D / 2 + 0.02)); [m.tube(WD, [(-0.45 + i * 0.12, 0.42 + (i % 2) * 0.1, -D / 2 + 0.3), (0.45 - i * 0.1, 0.5 + (i % 3) * 0.06, -D / 2 + 0.45)], 0.07, 7) for i in range(4)]; [m.rock("glow:ff6a1c:glow=4", (0.18, 0.12, 0.14), (-0.4 + i * 0.13, 0.42, -D / 2 + 0.42), seed=i, n=4) for i in range(7)]
    for s in (-1, 1): m.box(WD, (0.3, 0.3, D), (s * (W / 2 - 0.3), 3.78, 0), bevel=0.03)
    for z in zs: m.box(WD, (W, 0.24, 0.22), (0, 4.0, z), bevel=0.03); m.box(WD, (0.18, 1.6, 0.18), (0, 4.1, z), bevel=0.02, base=True); [beam(m, (s * 0.2, 4.4, z), (s * 1.4, 4.85, z) if False else (s * 1.5, 4.12, z), 0.12, WM) for s in (-1, 1)]
    gable(m, ROOF, D, W - 0.4, 2.0, (0, 3.98, 0), 90, over=0.55, seed=7)
    for s in (-1, 1):
        for i, z in enumerate((zs[:-1] + zs[1:]) / 2): m.hit((0.62, 0.84, 0.62), (s * (W / 2 - 1.1), 0.36, z), base=True); m.box(SL, (0.62, 0.8, 0.62), (s * (W / 2 - 1.1), 0.36, z), bevel=0.04, base=True); m.box(GD, (0.66, 0.05, 0.66), (s * (W / 2 - 1.1), 1.14, z), bevel=0.012); m.cloth(["cloth:86301f", "cloth:3b4a68", "cloth:5a6a34", "cloth:b8862e"][i], 0.95, 2.1, (s * (W / 2 - 0.3), 3.5, z), (0, 90, 0), 3, 0.05, cut="swallow", seed=i, trim="cloth:dcb45a", sway=0.6)
    for x in (-1.6, 1.6): lantern(m, (x, 2.5, D / 2 - 0.4), 1.2); m.tube(IR, [(x, 3.15, D / 2 - 0.4), (x, 3.9, D / 2 - 0.4)], 0.01, 4)
    return m
@both
def sanct__ring(ruin):
    m = M(65); R = 6.2; n = 12; flags(m, [ST, SD, SL], 11.4, 11.4, (0, 0.10, 0), 1.0, seed=6, disc=5.4, broken=0.3 if ruin else 0)
    if not ruin: m.lathe(GD, [(3.62, 0.12), (3.64, 0.135), (3.76, 0.135), (3.78, 0.12)], n=60); m.lathe(GD, [(1.2, 0.12), (1.22, 0.135), (1.30, 0.135), (1.32, 0.12)], n=40); [m.box(GD, (0.09, 0.03, 1.9), (math.sin(a) * 2.45, 0.12, math.cos(a) * 2.45), (0, math.degrees(a), 0), 0.006) for a in np.arange(12) * TAU / 12]
    for i in range(n):
        a = (i + 0.5) * 360 / n; s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        m.hit((1.05, 2.6, 0.6), (s * R, 0, c * R), (0, a, 0), base=True)
        if min(a, 360 - a) < 20: h = 3.4
        else: h = 2.6 + 0.3 * (i % 3)
        if ruin and i % 3 == 1: m.stone(SD, (1.0, h, 0.55), (s * (R + 0.8), 0.25, c * (R + 0.8)), (82, a, 0), 0.05, 6, round_=0.55); continue
        m.stone(SD if i % 2 else ST, (1.05, h, 0.6), (s * R, h / 2 - 0.15, c * R), (3 if not ruin else 9 * (-1) ** i, a, 0), 0.05, 6, round_=0.5)
        if not ruin: m.tube("glow:ff8a4a:glow=1.8", curve([(s * (R - 0.33) + c * x, y, c * (R - 0.33) - s * x) for x, y in ((-0.2, 1.1), (0, 1.5), (0.2, 1.1), (0, 0.8), (0, 1.9))], 30), 0.018, 5)
    if ruin: rubble(m, [SD, ST], 14, (6.2, 6.2), seed=2, avoid=2.0); weeds(m, 40, (6, 6), seed=3); return m
    for i in range(n):
        if i == n - 1: continue
        a, b = (i + 0.5) * TAU / n, (i + 1.5) * TAU / n; m.rope(IR, (math.sin(a) * R, 1.5, math.cos(a) * R), (math.sin(b) * R, 1.5, math.cos(b) * R), 0.45, 0.035, 14)
    m.push((0, 0, -R - 1.3)); [m.box(WD, (0.26, 3.6, 0.26), (x, 0, 0), bevel=0.03, base=True) for x in (-1.0, 1.0)]; m.box(WD, (2.9, 0.28, 0.3), (0, 3.6, 0), bevel=0.03); [m.tube(WM, curve([(s * 0.95, 2.6, 0), (s * 0.7, 3.2, 0), (s * 0.3, 3.5, 0)], 8), 0.07, 6) for s in (-1, 1)]; m.join(bell_m(0.95), (0, 2.35, 0)); m.pop(); return m
@both
def sanct__garden(ruin):
    m = M(66); r = np.random.default_rng(4)
    for i, (x, z) in enumerate(((-2.6, 1.6), (0.0, 1.6), (2.6, 1.6), (-2.6, -1.4))):
        w, d = 2.1, 2.4; m.hit((w, 0.42 if not ruin else 0.2, d), (x, 0, z), base=True)
        if ruin: [m.box(CHAR if (i + k) % 2 else WD, (w, 0.3, 0.09), (x + r.uniform(-0.1, 0.1), 0.12, z + s * d / 2), (r.uniform(-14, 14), r.uniform(-9, 9), r.uniform(-7, 7)), 0.012) for k, s in enumerate((-1, 1))]; m.rock(EARTH, (w, 0.34, d), (x, 0, z), seed=i, n=9, lump=0.25, facet=False); weeds(m, 12, (w / 2, d / 2), (x, 0.05, z), seed=i, h=0.8); continue
        for s in (-1, 1): m.box(WM, (w + 0.1, 0.42, 0.09), (x, 0, z + s * d / 2), bevel=0.015, base=True); m.box(WM, (0.09, 0.42, d), (x + s * w / 2, 0, z), bevel=0.015, base=True); [m.box(WD, (0.13, 0.55, 0.13), (x + s * w / 2, 0, z + q * d / 2), bevel=0.015, base=True) for q in (-1, 1)]
        m.sheet(EARTH, lambda u, v: np.stack([x + (u - 0.5) * (w - 0.08), 0.33 + 0.05 * np.sin(u * 19) + 0.02 * np.sin(v * 31), z - (v - 0.5) * (d - 0.08)], -1), 24, 8)
        for a in range(4):
            for b in range(5):
                px, pz = x - 0.75 + a * 0.5, z - 0.95 + b * 0.47; col = ["ffb04a", "c8a0ff", "ff7a8a", "e8f0ff"][i]; g = ["leaf:5f7d2e", "leaf:4d6a34", "leaf:7a8a34", "leaf:56705a"][i]; [m.sheet(g, lambda u, v, t=t: np.stack([px + math.cos(t) * v * 0.2 - math.sin(t) * (u - 0.5) * 0.09 * np.sin(v * 3 + 0.1), 0.34 + 0.24 * np.sin(v * 1.9), pz + math.sin(t) * v * 0.2 + math.cos(t) * (u - 0.5) * 0.09 * np.sin(v * 3 + 0.1)], -1), 1, 4, 0, 0.5, lambda u, v: v * 0.4) for t in np.arange(5) * 1.257 + a + b]
                if (a + b) % 2 == 0: m.lathe("glow:%s:glow=0.5" % col, [(0, 0.05), (0.06, 0.04), (0.02, 0)], (px, 0.60, pz), n=6)
    m.push((2.0, 0, -1.7)); W, D = 3.4, 2.6
    if ruin:
        m.wall(SL, W, 0.5, 0.25, (0, 0, D / 2), course=0.25, broken=0.4, seed=2); m.wall(SL, W, 0.5, 0.25, (0, 0, -D / 2), course=0.25, seed=3); [m.tube(IR, curve([(x, 0.4, -D / 2), (x + 0.1, 1.9, -D / 2 + 0.2), (x + r.uniform(-0.4, 0.4), 2.6 - 0.3 * i, r.uniform(-0.3, 0.5))], 10), 0.03, 6) for i, x in enumerate((-1.6, -0.5, 0.7, 1.6))]; [m.prism("icewall:b8c8b8", [(0, 0), (0.4, 0.1), (0.2, 0.5)], 0.01, (r.uniform(-1.5, 1.5), 0.05, r.uniform(-1.8, 1.8)), (80, r.random() * 360, 0), 0.003) for i in range(9)]; m.pop(); return m
    m.hit((W, 2.4, 0.1), (0, 0, -D / 2), base=True); [m.hit((0.1, 2.4, D), (q * W / 2, 0, 0), base=True) for q in (-1, 1)]
    for z in (-D / 2, D / 2): m.wall(SL, W, 0.55, 0.22, (0, 0, z), course=0.27, seed=int(z * 3) + 9, skip=(lambda x, y: z > 0 and abs(x) < 0.5))
    for x in (-W / 2, W / 2): m.wall(SL, D, 0.55, 0.22, (x, 0, 0), (0, 90, 0), course=0.27, seed=int(x) + 5)
    prof = lambda t: (D / 2 * math.cos(t), 0.55 + (0 if t in (0, math.pi) else 0) + 1.15 * min(1, 2.2 * min(t, math.pi - t)) + 1.0 * math.sin(t)); T = np.linspace(0, math.pi, 13)
    for x in np.linspace(-W / 2, W / 2, 6): m.tube("iron:3a4a44", [(x, prof(t)[1], prof(t)[0]) for t in T], 0.028, 6)
    for t in T[1:-1:2]: m.tube("iron:3a4a44", [(-W / 2, prof(t)[1], prof(t)[0]), (W / 2, prof(t)[1], prof(t)[0])], 0.018, 5)
    for a, b in zip(T, T[1:]): m.add("icewall:cfe4d4", [(-W / 2, prof(a)[1], prof(a)[0]), (W / 2, prof(a)[1], prof(a)[0]), (W / 2, prof(b)[1], prof(b)[0]), (-W / 2, prof(b)[1], prof(b)[0])], [[0, 1, 2, 3]])
    for i in range(5): weeds(m, 3, (0.22, 0.4), (-1.3 + i * 0.65, 0.3, 0.0), seed=i, h=0.9, cols=("leaf:4d7a34", "leaf:6a9a3a", "leaf:a85a7a"))
    lantern(m, (0, 1.7, 0)); m.pop(); m.push((-3.9, 0, -0.2), (0, 80, 0)); m.tube(WM, curve([(-0.9, 0, 0), (-0.9, 1.9, 0), (0, 2.7, 0), (0.9, 1.9, 0), (0.9, 0, 0)], 26), 0.05, 6); m.tube(WM, curve([(-0.9, 0, 0.6), (-0.9, 1.9, 0.6), (0, 2.7, 0.6), (0.9, 1.9, 0.6), (0.9, 0, 0.6)], 26), 0.05, 6)
    for i in range(9): t = i / 8; q = curve([(-0.9, 0.2, 0), (-0.9, 1.9, 0), (0, 2.7, 0), (0.9, 1.9, 0), (0.9, 0.2, 0)], 9)[i]; m.tube(WM, [q, q + [0, 0, 0.6]], 0.02, 5); weeds(m, 5, (0.2, 0.3), q + [0, -0.1, 0.3], seed=i, h=0.35, cols=("leaf:7a8a34", "leaf:c85a3a", "leaf:b8862e"))
    m.pop(); m.push((0.3, 0, 3.4), (0, 60, 0)); m.prism(WM, [(-0.45, 0.35), (0.35, 0.35), (0.6, 0.75), (-0.6, 0.75)], 0.6, bevel=0.02); m.lathe(WD, [(0, 0.05), (0.2, 0.05), (0.22, 0), (0.2, -0.05), (0, -0.05)], (0.75, 0.22, 0), (90, 0, 0), 16); [beam(m, (-1.3, 0.62, s * 0.26), (0.7, 0.3, s * 0.2), 0.05, WD) for s in (-1, 1)]; m.rock(EARTH, (0.95, 0.4, 0.5), (0, 0.72, 0), seed=2, n=8, facet=False); return m.pop()
@both
def sanct__gate(ruin):
    m = M(67)
    for s in (-1, 1):
        x = s * 2.3; h = 2.9 if not (ruin and s > 0) else 1.3; m.wall(ST, 0.95, h, 0.95, (x, 0, 0), course=0.32, seed=3 + s, rough=0.03 if ruin else 0.018, broken=0.35 if ruin else 0); m.wall(ST, 2.6, 1.5, 0.5, (x + s * 1.75, 0, 0), course=0.3, seed=9 + s, broken=0.7 if ruin else 0)
        if not ruin: m.stone(SL, (1.2, 0.16, 1.2), (x, h + 0.06, 0), None, 0.012, 3); m.stone(SL, (0.9, 0.16, 0.9), (x, h + 0.2, 0), None, 0.012, 3)
        if ruin: continue
        m.stone(SL, (2.7, 0.13, 0.65), (x + s * 1.75, 1.55, 0), None, 0.012, 3); lantern(m, (x, h + 0.3, 0), 1.5); m.push((s * 1.8, 0.12, 0.1), (0, s * 58, 0)); w = 1.75; m.hit((w, 1.9, 0.1), (-s * w / 2, 0, 0), base=True)
        for i in range(8): q = -s * (0.1 + i * w / 7.6); t = i / 7; ht = 1.7 + 0.75 * t; m.tube("iron:2c2a2e", [(q, 0, 0), (q, ht, 0)], 0.017, 5); m.prism("iron:2c2a2e", [(-0.03, 0), (0.03, 0), (0.045, 0.05), (0, 0.17), (-0.045, 0.05)], 0.02, (q, ht, 0), bevel=0.004)
        for y in (0.15, 1.25): m.box("iron:2c2a2e", (w, 0.05, 0.03), (-s * w / 2, y, 0), bevel=0.008)
        m.tube("iron:2c2a2e", curve([(-s * 0.05, 1.68, 0), (-s * 0.9, 1.95, 0), (-s * w, 2.42, 0)], 14), 0.02, 5); m.tube(GD, curve([(-s * (0.9 + 0.3 * math.cos(t) * (1 - t / 12)), 0.7 + 0.3 * math.sin(t) * (1 - t / 12), 0.02) for t in np.linspace(0, 10, 20)], 50), 0.014, 5); m.pop()
    if ruin: m.push((0.6, 0.12, 0.6), (84, 25, 0)); [m.tube("iron:4a3226", [(i * 0.23 - 0.8, 0, 0), (i * 0.23 - 0.8 + 0.04 * (i % 3), 1.7 + 0.09 * i, 0)], 0.017, 5) for i in range(8)]; [m.box("iron:4a3226", (1.75, 0.05, 0.03), (0, y, 0), bevel=0.008) for y in (0.15, 1.25)]; m.pop(); rubble(m, [ST, SD], 14, (3.6, 1.6), seed=5, avoid=0.4); weeds(m, 22, (4, 1.6), seed=6); return m
    A = curve([(-2.25, 3.2, 0), (-1.3, 4.05, 0), (0, 4.4, 0), (1.3, 4.05, 0), (2.25, 3.2, 0)], 30); m.tube("iron:2c2a2e", A, 0.035, 6); m.tube("iron:2c2a2e", A + [0, 0.42, 0], 0.03, 6); [m.tube("iron:2c2a2e", [A[i], A[i] + [0, 0.42, 0]], 0.012, 4) for i in range(0, 30, 2)]
    for i, k in enumerate((-9, -6, -3, 0, 3, 6, 9)): p = A[int(14.5 + k * 1.2)]; [m.sheet(GD, lambda u, v, a=a, p=p: np.stack([p[0] + (u - 0.5) * 0.13 * np.sin(v * 3.1) * math.cos(a) + v * 0.24 * math.sin(a), p[1] + 0.12 + v * 0.24 * math.cos(a) - (u - 0.5) * 0.13 * np.sin(v * 3.1) * math.sin(a), 0.04 + 0.01 * np.cos(u * 6)], -1), 2, 5, 0.012) for a in (-0.7, 0, 0.7)]
    return m

# ------------------------------------------------------------------ things to use
@model
def play__stand():
    m = M(70); r = np.random.default_rng(3)
    for i in range(26): a = i * 2.4; d = 0.08 + 0.52 * (i / 26); s = 0.34 - 0.16 * i / 26; m.rock(["stone:6d7078", "stone:85888e", "stone:585b62"][i % 3], (s * 1.3, s * 0.8, s * 1.1), (math.cos(a) * d, 0.42 * (1 - d / 0.62) ** 0.8 * 1.15 + 0.03, math.sin(a) * d), (r.uniform(-20, 20), r.random() * 360, r.uniform(-20, 20)), seed=i, n=6, lump=0.18)
    return m
@model
def play__lantern_post():
    m = M(71); m.stone(SD, (0.95, 0.24, 0.95), (0, 0.1, 0), None, 0.03, 4); m.stone(ST, (0.42, 1.15, 0.42), (0, 0.75, 0), (0, 12, 0), 0.03, 5, round_=0.3); m.stone(SL, (0.62, 0.16, 0.62), (0, 1.36, 0), None, 0.02, 3); m.lathe(IR, [(0.05, 0), (0.12, 0.05), (0.34, 0.2), (0.4, 0.42), (0.36, 0.42), (0.3, 0.24), (0, 0.12)], (0, 1.42, 0), n=14, crease=20); [m.tube(IR, [(math.cos(a) * 0.38, 1.82, math.sin(a) * 0.38), (math.cos(a) * 0.42, 1.98, math.sin(a) * 0.42), (math.cos(a) * 0.36, 2.04, math.sin(a) * 0.36)], 0.018, 5) for a in np.arange(7) * TAU / 7]; [m.rock("wood:2a211c", (0.16, 0.13, 0.15), (math.cos(i * 2.4) * 0.14, 1.68 + 0.03 * (i % 3), math.sin(i * 2.4) * 0.14), seed=i, n=5) for i in range(9)]; return m
@model
def play__dug():
    m = M(72); m.lathe("stone:2a1f18", [(0, 0.02), (0.5, 0.03), (0.62, 0.06)], n=16, wob=0.08); r = np.random.default_rng(2)
    for i in range(22): a = i * TAU / 22 + r.uniform(-0.1, 0.1); d = r.uniform(0.62, 0.9); m.rock(EARTH, (0.34, 0.2, 0.3), (math.cos(a) * d, 0.04, math.sin(a) * d), (0, r.random() * 360, 0), seed=i, n=6, lump=0.35, facet=False)
    m.rock(EARTH, (1.1, 0.55, 0.9), (1.05, 0.06, 0.35), seed=30, n=9, lump=0.3, facet=False); return m
@model
def play__bundle():
    m = M(73); m.box("linen:b89a68", (0.52, 0.24, 0.34), (0, 0.13, 0), (0, 14, 0), 0.06); m.push((0, 0.13, 0), (0, 14, 0)); [m.tube("linen:6a4a2a", [(a * math.cos(t) if False else x, 0.128 * math.sin(t) / max(abs(math.sin(t)), abs(math.cos(t))), 0.176 * math.cos(t) / max(abs(math.sin(t)), abs(math.cos(t)))) for t in np.linspace(0, TAU, 25)], 0.012, 5) for a, x in ((0, -0.12), (0, 0.13))]; m.tube("linen:6a4a2a", [(0.268 * math.cos(t) / max(abs(math.sin(t)), abs(math.cos(t))), 0.128 * math.sin(t) / max(abs(math.sin(t)), abs(math.cos(t))), 0.02) for t in np.linspace(0, TAU, 25)], 0.012, 5); m.pop(); m.tube("linen:6a4a2a", curve([(0, 0.26, 0), (0.09, 0.33, 0.04), (0.13, 0.27, 0.08), (0, 0.26, 0), (-0.1, 0.32, 0.03), (-0.12, 0.27, 0.07)], 24), 0.01, 5); m.lathe("glow:c8402a:glow=0.3", [(0, 0.02), (0.05, 0.015), (0.055, 0)], (0.0, 0.252, 0.07), n=12); return m
@model
def play__bell():
    m = M(74); m.stone(SL, (2.3, 0.26, 1.5), (0, 0.1, 0), None, 0.02, 5); m.arch(ST, 1.5, 1.5, 0.3, 0.42, (0, 0.22, 0), pointed=0.4, n=9, seed=3, key=GD); m.join(bell_m(0.9), (0, 0.78, 0)); m.tube(IR, [(0, 1.75, 0), (0, 2.5, 0)], 0.03, 6); [m.lathe(GD, [(0.02, 0), (0.05, 0.05), (0, 0.18)], (x, 2.02, 0.0), n=8) for x in (-1.08, 1.08)]; [m.tube("glow:9ad8ff:glow=2", curve([(0.52 * math.sin(a), 1.12, 0.52 * math.cos(a)) for a in np.linspace(0, TAU, 16)], 40), 0.008, 4)]; return m
@model
def play__ward():
    m = M(75); m.lathe(FW, [(1.05, 0), (1.05, 0.12), (0.9, 0.2), (0.8, 0.2), (0.75, 0.36), (0.5, 0.42), (0, 0.42)], n=8, crease=20); m.lathe(GD, [(0.92, 0.2), (0.96, 0.23), (0.9, 0.26)], n=8, crease=20); m.crystal(AM, 1.9, 0.34, (0, 0.85, 0), None, 6, 0.4, 4); m.push((0, 0.9, 0), (180, 0, 0)); m.crystal(AM, 0.6, 0.3, (0, 0, 0), None, 6, 0.8, 4); m.pop()
    for i in range(5): a = i * TAU / 5; c, s = math.cos(a), math.sin(a); filigree(m, [(c * 0.7, 0.35, s * 0.7), (c * 0.95, 0.95, s * 0.95), (c * 0.62, 1.7, s * 0.62), (c * 0.40, 2.35, s * 0.40), (c * 0.7, 2.75, s * 0.7), (c * 0.86, 2.55, s * 0.86)], 0.05); filigree(m, [(c * 0.92, 1.0, s * 0.92), (c * 1.25, 1.2, s * 1.25 + 0.1), (c * 1.2, 1.5, s * 1.2 + 0.12), (c * 1.02, 1.42, s * 1.02 + 0.08)], 0.028)
    m.lathe(GD, [(0.72, -0.03), (0.76, 0), (0.72, 0.03)], (0, 1.35, 0), (18, 0, 8), 40); m.lathe(GD, [(0.60, -0.025), (0.64, 0), (0.60, 0.025)], (0, 1.75, 0), (-14, 0, 12), 36); return m
@model
def play__super():
    m = M(76); B = "stone:34303a"; m.stone(B, (3.4, 0.35, 2.6), (0, 0.12, 0.2), None, 0.03, 6); m.stone(B, (2.8, 0.3, 1.9), (0, 0.42, 0.0), None, 0.03, 6); m.stone(B, (1.7, 3.0, 0.5), (0, 1.95, -0.35), (-3, 0, 0), 0.04, 8, round_=0.3); m.box(IR, (0.36, 0.36, 0.08), (0, 2.1, -0.06), (-3, 0, 45), 0.02); m.rock(IR, (0.3, 0.34, 0.24), (0, 2.13, 0.0), seed=3, n=9, lump=0.1, facet=False); m.tube(IR, [(0.26 * math.sin(t), 1.9 - 0.26 * math.cos(t) - 0.06, 0.12) for t in np.linspace(-2.7, 2.7, 24)], 0.034, 8)
    m.tube("glow:ff6a3a:glow=2.2", curve([(-0.6, 2.9, -0.13), (-0.68, 1.6, -0.07), (-0.6, 0.8, -0.03)], 14), 0.014, 5); m.tube("glow:ff6a3a:glow=2.2", curve([(0.6, 2.9, -0.13), (0.68, 1.6, -0.07), (0.6, 0.8, -0.03)], 14), 0.014, 5); [m.lathe("linen:d8ccb0", [(0, 0), (0.06, 0), (0.05, h), (0, h + 0.01)], (x, 0.55, z), n=8) or m.crystal("glow:ff8a4a:glow=6", 0.09, 0.018, (x, 0.56 + h, z)) for x, z, h in ((-1.15, 0.5, 0.3), (-0.95, 0.75, 0.18), (1.15, 0.5, 0.24), (0.9, 0.72, 0.34), (-1.2, 0.8, 0.12), (1.25, 0.78, 0.14))]; [m.rock("stone:cfc4ac", (0.2, 0.22, 0.24), (x, 0.66, z), (0, a, 0), seed=5, n=9, lump=0.08, facet=False) for x, z, a in ((-0.55, 0.72, 20), (0.5, 0.78, -30), (0.05, 0.85, 5))]; return m
@model
def play__heartbloom():
    m = M(77); m.ao_min = 0.62; m.hit((1.9, 2.6, 1.9), base=True); r = np.random.default_rng(6); G, P1, P2, TH = "leaf:3f5a2a:rough=0.5", "leaf:c23a72:rough=0.35", "leaf:e46a98:rough=0.35", "leaf:6a8a34"
    for i in range(9):
        a = i * TAU / 9 + r.uniform(-0.15, 0.15); c, s = math.cos(a), math.sin(a); L = r.uniform(3.0, 4.6); P = curve([(c * 0.3, 0.7, s * 0.3), (c * 1.1, 0.55 + r.random() * 0.5, s * 1.1), (c * L * 0.6, 0.22, s * L * 0.6 + r.uniform(-0.6, 0.6)), (c * L, -0.12, s * L + r.uniform(-0.8, 0.8))], 24); m.tube(G, P, [0.26, 0.17, 0.05], 9, 0.5, wob=0.12, seed=i); [m.lathe("wood:c8b48a", [(0.035, 0), (0.02, 0.09), (0, 0.2)], P[k] + [0, 0.10, 0], (r.uniform(-50, 50), 0, r.uniform(-50, 50)), 6) for k in range(4, 22, 3)]
    m.lathe(G, [(0.45, 0.2), (0.7, 0.5), (0.85, 0.95), (0.62, 1.35), (0.4, 1.5)], n=20, wob=0.08, crease=70)
    def petal(mat, a, tilt, l, w, y0, curl):
        c, s = math.cos(a), math.sin(a)
        def f(u, v): x = (u - 0.5) * 2; ww = w * np.sin(np.clip(v * 2.75 + 0.2, 0, math.pi)) ** 0.75; ang = tilt + curl * v; rr = 0.28 + l * (np.cos(tilt) * v + 0.12 * np.sin(v * 3)); y = y0 + l * np.sin(ang) * v; o = x * ww; bow = 0.16 * (1 - x * x) * np.sin(v * 3.1); R = rr - bow; return np.stack([c * R - s * o, y - 0.10 * x * x * v, s * R + c * o], -1)
        m.sheet(mat, f, 8, 12, 0.02, 0.5, lambda u, v: v * 0.25, crease=80)
    for i in range(7): petal(P1, i * TAU / 7, 0.55, 2.1, 0.75, 1.25, -0.5)
    for i in range(7): petal(P2, (i + 0.5) * TAU / 7, 0.95, 1.75, 0.6, 1.35, -0.25)
    for i in range(6): petal(P1, i * TAU / 6 + 0.2, 1.25, 1.35, 0.42, 1.45, 0.15)
    m.rock("glow:ff6a9a:glow=1.6,pulse=0.6", (0.95, 1.15, 0.95), (0, 2.0, 0), seed=8, n=14, lump=0.12, facet=False); [m.tube("glow:ffd070:glow=2", curve([(math.cos(a) * 0.25, 2.3, math.sin(a) * 0.25), (math.cos(a) * 0.5, 2.9, math.sin(a) * 0.5), (math.cos(a) * 0.85, 3.05 + 0.15 * (i % 3), math.sin(a) * 0.85)], 10), [0.03, 0.018], 5, sway=0.2) or m.rock("glow:ffe08a:glow=3", (0.12, 0.12, 0.12), (math.cos(a) * 0.86, 3.07 + 0.15 * (i % 3), math.sin(a) * 0.86), seed=i, n=5, facet=False) for i, a in enumerate(np.arange(11) * TAU / 11)]
    for i in range(7): a = i * TAU / 7 + 0.3; c, s = math.cos(a), math.sin(a); m.sheet(TH, lambda u, v: np.stack([c * (0.5 + v * 2.2) - s * (u - 0.5) * 1.1 * np.sin(v * 2.9 + 0.15), 0.8 + 0.7 * np.sin(v * 2.4) - 0.5 * v + 0.12 * np.cos((u - 0.5) * 5), s * (0.5 + v * 2.2) + c * (u - 0.5) * 1.1 * np.sin(v * 2.9 + 0.15)], -1), 6, 10, 0.015, 0.5, lambda u, v: v * 0.25, crease=80)
    return m
@model
def make__lamp_hand(): m = M(78); lantern(m, (0, -0.575, 0), 1.0, BZ, "glow:ffb45a:glow=7"); return m

@model
def make__book_wren():
    """Wren's book of last words: fat with loose pages, strapped shut. Built to be held: y along the spine, the spine in the palm, x its thickness."""
    m = M(97); q = np.random.default_rng(5); L = "leather:7a4223:wear=0.14"; D = "leather:3d2415:wear=0.2"; B = "bronze:c89a4c"
    m.box("paper:eadfc4", (0.034, 0.188, 0.130), (0, 0, 0.068), bevel=0.003)
    for i in range(9): h = q.uniform(0.15, 0.19); m.box("paper:" + ["efe6cf", "d8c69c", "e6d6b2", "cdb788"][i % 4], (0.0013, h, 0.128), (-0.014 + 0.0035 * i, q.uniform(-0.008, 0.012), 0.068 + q.uniform(0.004, 0.017)), (q.uniform(-4, 4), 0, 0), bevel=0.0004)
    for sx in (-1, 1): m.box(L, (0.0055, 0.206, 0.146), (sx * 0.0205, 0, 0.071), bevel=0.002)
    y = np.linspace(-0.103, 0.103, 41); r = 0.0225 + 0.0032 * np.max([np.exp(-((y - c) / 0.0045) ** 2) for c in (-0.066, -0.024, 0.024, 0.066)], axis=0); a = np.linspace(-np.pi / 2, np.pi / 2, 13)
    m.sheet(L, lambda u, v: np.stack([np.sin((u - 0.5) * np.pi) * np.interp(v, np.linspace(0, 1, 41), r), -0.103 + 0.206 * v, 0.004 - np.cos((u - 0.5) * np.pi) * 0.62 * np.interp(v, np.linspace(0, 1, 41), r)], 1), 14, 40, thick=0.004)
    for sx in (-1, 1):
        for sy in (-1, 1): m.box(B, (0.0035, 0.024, 0.024), (sx * 0.0238, sy * 0.092, 0.133), bevel=0.0012); m.lathe(B, [(0.0045, 0), (0.0042, 0.002), (0.0018, 0.0036), (0, 0.004)], (sx * 0.0250, sy * 0.089, 0.130), (0, 0, -90 * sx), n=8)
        m.box(D, (0.0022, 0.017, 0.152), (sx * 0.0242, -0.004, 0.071), bevel=0.0008)
    m.box(D, (0.050, 0.017, 0.0026), (0, -0.004, 0.1485), bevel=0.0008); m.box(B, (0.0040, 0.025, 0.021), (0.0252, -0.004, 0.104), bevel=0.0014); m.box(D, (0.0046, 0.014, 0.009), (0.0256, -0.004, 0.104), bevel=0.0008)
    t = np.linspace(0, 1, 9); w = 0.0165 * np.sin(np.pi * t ** 0.8) + 0.0006; leaf = np.concatenate([np.stack([w, t * 0.052], 1), np.stack([-w, t * 0.052], 1)[::-1][1:-1]]); m.prism("gold:e6b04a", leaf, 0.0018, (0.0236, 0.028, 0.071), (0, 90, 0), bevel=0.0005)
    m.sheet("cloth:2f9a98", lambda u, v: np.stack([0.004 + 0.004 * np.sin(v * 5), -0.092 - 0.066 * v, 0.040 + 0.008 * u + 0.010 * np.sin(v * 3)], 1), 1, 8, sway=lambda u, v: v * 0.4)
    m.sheet("cloth:2f9a98", lambda u, v: np.stack([0.004 + 0.004 * np.sin(v * 5), -0.092 - 0.066 * v, 0.048 - 0.008 * u + 0.010 * np.sin(v * 3)], 1), 1, 8, sway=lambda u, v: v * 0.4)
    return m

@model
def make__book_open():
    """The same book, open on a palm: y along the spine, pages to both sides (z), what is written faces +x."""
    m = M(98); q = np.random.default_rng(6); L = "leather:7a4223:wear=0.14"; B = "bronze:c89a4c"; P = "paper:eadfc4"; I = "paper:4a3a30"
    m.push((0.020, 0, 0))   # clear of the hand underneath
    top = lambda w: 0.006 + 0.022 * np.clip(w / 0.030, 0, 1) ** 0.6 - 0.010 * np.clip((w - 0.03) / 0.105, 0, 1) ** 1.3    # how high the page lies, going out from the spine
    for sz in (-1, 1):
        m.box(L, (0.005, 0.206, 0.146), (-0.0005, 0, sz * 0.078), (0, -sz * 2.0, 0), bevel=0.002)
        for sy in (-1, 1): m.box(B, (0.0070, 0.022, 0.022), (-0.0005, sy * 0.093, sz * 0.141), bevel=0.0012)
        f = lambda u, v, sz=sz: np.stack([top(u * 0.134), (v - 0.5) * 0.188, sz * (0.001 + u * 0.134)], 1)
        m.sheet(P, f if sz < 0 else (lambda u, v, f=f: f(v, u)), 14 if sz < 0 else 2, 2 if sz < 0 else 14)
        for k in range(3): m.box("paper:" + ["d8c69c", "e6d6b2", "cdb788"][k], (0.0045, 0.186 - 0.004 * k, 0.004), (0.0045 + 0.0045 * k, 0, sz * (0.134 - 0.0015 * k)), bevel=0.0006)
        for sy in (-1, 1): e = np.array([[0.002, 0.004], [0.002, 0.133], [top(0.133) - 0.0008, 0.133], [top(0.08) - 0.0008, 0.08], [top(0.03) - 0.0008, 0.03], [top(0.012) - 0.0008, 0.012]]); V = np.stack([e[:, 0], np.full(6, sy * 0.0935), sz * e[:, 1]], 1); T = np.array([[0, i, i + 1] for i in range(1, 5)]); m.add("paper:d8c69c", V, T if sy * sz < 0 else T[:, ::-1])
        for r in range(11):   # what they said, a line or two each
            y = 0.078 - 0.0145 * r; w = 0.016
            if sz > 0 and r > 6: break
            while w < 0.118:
                d = q.uniform(0.007, 0.020); e = min(w + d, 0.120); c = (w + e) / 2; g = (top(e) - top(w)) / (e - w); m.box(I, (0.0007, 0.0024, e - w), (top(c) + 0.0004, y + q.uniform(-0.0006, 0.0006), sz * c), (0, np.degrees(np.arctan(g)) * sz, 0), bevel=0.0002); w = e + 0.0045
                if q.random() < 0.10: break
    m.tube(L, [(-0.0035, y, 0) for y in np.linspace(-0.103, 0.103, 5)], 0.0072, 8)
    m.sheet("cloth:2f9a98", lambda u, v: np.stack([0.010 + 0.002 * u - 0.03 * v ** 2, -0.06 - 0.10 * v, 0.004 + 0.008 * u + 0.012 * v], 1), 1, 8, sway=lambda u, v: v * 0.4)
    return m
@model
def make__quill():
    """A goose quill, nib down: y along the shaft, held a hand's breadth above the nib."""
    m = M(99); y = np.linspace(-0.095, 0.165, 14); bend = lambda t: 0.018 * (t + 0.095) ** 2 / 0.0676
    m.tube("bone:efe4c8", np.stack([bend(y), y, 0 * y], 1), [0.0008, 0.0019, 0.0021, 0.0017, 0.0008], 7); m.tube("paper:2a2420", [(0.0, -0.103, 0), (0.0001, -0.093, 0)], [0.0004, 0.0012], 6)
    for s in (-1, 1): m.sheet("cloth:e9e2d2:sway=0", lambda u, v, s=s: np.stack([bend(0.02 + 0.148 * v) + 0.004 * u, 0.02 + 0.148 * v + 0.022 * u, s * u * (0.021 if s > 0 else 0.013) * np.sin(np.pi * np.clip(v * 0.93 + 0.07, 0, 1)) ** 0.55 * (1 - 0.10 * (np.abs(np.sin(v * 21)) > 0.95))], 1), 4, 26)
    return m

if __name__ == "__main__":
    t = 0
    for k, f in ALL.items():
        if len(sys.argv) > 1 and not any(a in k for a in sys.argv[1:]): continue
        o = f(); o, ex = o if isinstance(o, tuple) else (o, None); t += save(k, o, extras=ex)
    print("total", t)
