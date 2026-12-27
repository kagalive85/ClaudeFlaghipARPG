"""Models for the open world: burial ground, village, ruins, the Gilded, shrines and everything you can touch.
Usage: props.py [name ...]   (no names builds all)"""
import sys, math, numpy as np
from solid import *
ST, SD, SL = "stone:9c9186", "stone:6d655f", "stone:b5a898"; WD, WM, WL = "wood:4b3425", "wood:6d4c33", "wood:94714c"; IR, GD, BZ = "iron:46454b", "gold:dca545", "bronze:8a6236"; AM = "amber:e8811a"; GL = "glow:ffb45a"; MO = "leaf:5c6a2c"; RED, CRM = "cloth:86301f", "linen:d8c8a4"; EARTH = "earth:5a402b"
ALL = {}
def model(f): ALL[f.__name__.replace("__", "/")] = f; return f
def cs(a): return math.cos(math.radians(a)), math.sin(math.radians(a))

# ------------------------------------------------------------------ village and camp
@model
def make__campfire():
    m = M(1)
    for i in range(9): c, s = cs(i * 40); m.rock(ST if i % 3 else SD, (0.34, 0.26, 0.28), (c * 0.62, 0.08, s * 0.62), (0, i * 53, 0), seed=i, n=6)
    for i in range(5): c, s = cs(i * 72 + 10); m.tube(WD, [(c * 0.5, 0.05, s * 0.5), (c * 0.2, 0.30, s * 0.2), (-c * 0.08, 0.52, -s * 0.08)], [0.07, 0.06, 0.045], 7, 0.3, wob=0.3, seed=i)
    m.lathe("glow:ff7a22:glow=2.5", [(0.0, 0.10), (0.30, 0.07), (0.42, 0.02)], n=14, wob=0.1); return m
@model
def make__log_seat():
    """A fallen trunk by the fire, its top hewn flat to sit on (0.40 high). Lies along x."""
    m = M(6); r = np.random.default_rng(6); w = 1.86
    def trunk(u, v):
        x = (u - 0.5) * w; a = v * TAU; k = 1.0 + 0.05 * np.sin(x * 2.3 + 1) + 0.045 * np.abs(np.sin(a * 9 + np.sin(x * 3.1) * 1.4)); y = 0.20 + 0.205 * k * np.sin(a); z = 0.215 * k * np.cos(a) + 0.03 * np.sin(x * 1.7)
        return np.stack([x, np.minimum(y, 0.392 + 0.004 * np.sin(x * 9 + z * 30)), z], -1)
    m.sheet(WD, trunk, 40, 44, 0.0, 0.45, None, 0.3)
    m.sheet("wood:9a7650", lambda u, v: np.stack([(v - 0.5) * (w - 0.10) + 0.02 * np.sin(u * 40), 0.402 + 0.005 * np.sin(v * 31 + u * 5) - 0.02 * np.abs(u - 0.5) ** 2 * 4, (u - 0.5) * 0.19 * (1 + 0.12 * np.sin(v * 17)) + 0.03 * np.sin((v - 0.5) * w * 1.7)], -1), 8, 40, 0.0, 0.62)
    for sx in (-1, 1):   # sawn ends with their rings
        for k, (rr, c) in enumerate(((0.200, "wood:a47e56"), (0.150, "wood:8e6a44"), (0.100, "wood:a98459"), (0.050, "wood:86623e"))): m.lathe(c, [(0, 0.004 + k * 0.004), (rr * 0.95, 0.004 + k * 0.004), (rr, -0.004)], (sx * w / 2, 0.198, 0.03 * math.sin(sx * w / 2 * 1.7)), (0, 0, -90 * sx), n=18, tone=0.6)
    m.tube(WD, [(0.42, 0.24, -0.14), (0.47, 0.36, -0.30), (0.45, 0.47, -0.36)], [0.055, 0.042, 0.036], 8, 0.4); m.lathe("wood:a47e56", [(0, 0.0), (0.034, 0.0), (0.036, -0.01)], (0.448, 0.474, -0.363), (-28, 0, 4), n=10)
    for i in range(9): x = (r.random() - 0.5) * w * 0.9; m.rock(MO, (0.20 + 0.16 * r.random(), 0.035, 0.12), (x, 0.245 + 0.05 * r.random(), -0.19 - 0.02 * r.random()), (72, r.random() * 40, 0), seed=i, n=6)
    for x, z in ((-0.62, 0.20), (0.60, 0.21), (-0.55, -0.20), (0.66, -0.19)): m.rock(ST, (0.20, 0.15, 0.17), (x, 0.045, z), (0, x * 90, 0), seed=int(x * 100) + 200, n=6)
    m.hit((w, 0.40, 0.42), (0, 0.20, 0)); return m
@model
def make__tent():
    m = M(2)
    for x in (-1.1, 1.1): m.tube(WM, [(x * 1.05, 0, 1.6), (0, 2.35, 1.45)], 0.045); m.tube(WM, [(x * 1.05, 0, -1.6), (0, 2.35, -1.45)], 0.045)
    m.tube(WM, [(0, 2.25, 1.7), (0, 2.22, 0), (0, 2.25, -1.7)], 0.05)
    for sx in (-1, 1): m.sheet("linen:a08a62", lambda u, v, sx=sx: np.stack([sx * (0.03 + v * 1.22 + 0.12 * np.sin(v * 3.1) * np.sin(u * 9)), 2.25 - v * 2.2 - 0.10 * np.sin(v * 3.14), (u - 0.5) * 3.2], -1), 14, 8, 0.02, 0.5, lambda u, v: v * 0.15)
    m.sheet("linen:8a7550", lambda u, v: np.stack([(u - 0.5) * 2.1 * v, 2.2 - v * 2.15, -1.5 - 0.06 * np.sin(u * 7)], -1), 10, 6, 0.015); m.box("wool:6a4a36", (0.8, 0.10, 1.8), (0.35, 0.06, 0), bevel=0.04); m.box("linen:c8b48a", (0.6, 0.12, 0.35), (0.35, 0.14, -0.65), bevel=0.05); return m
@model
def make__well():
    m = M(3)
    for k in range(3):
        for i in range(10): c, s = cs(i * 36 + k * 18); m.stone(ST if (i + k) % 4 else SL, (0.62, 0.29, 0.34), (c * 0.95, 0.16 + k * 0.30, s * 0.95), (0, 90 - i * 36 - k * 18, 0), 0.02, 3)
    for i in range(12): c, s = cs(i * 30); m.stone(SL, (0.56, 0.12, 0.46), (c * 0.97, 0.99, s * 0.97), (0, 90 - i * 30, 0), 0.012, 3)
    m.lathe("glass:16323a", [(0, 0.35), (0.8, 0.35)], n=20)
    for x in (-1.0, 1.0): m.box(WD, (0.16, 2.5, 0.18), (x, 0, 0), bevel=0.02, base=True); m.box(WM, (0.10, 0.75, 0.10), (x * 0.78, 2.05, 0), (0, 0, x * 42), 0.015)
    m.tube(WM, [(-1.05, 1.75, 0), (0, 1.75, 0), (1.05, 1.75, 0)], 0.085, 10); m.tube(IR, [(1.1, 1.75, 0), (1.3, 1.75, 0), (1.3, 1.45, 0), (1.48, 1.45, 0)], 0.022)
    for i in range(6): m.tube("linen:b89a64", [(-0.25 + i * 0.09 + 0.1 * math.cos(t), 1.75 + 0.105 * math.sin(t), 0.105 * math.cos(t)) for t in np.linspace(0, TAU, 12)], 0.018, 5)
    m.tube("linen:b89a64", [(0.1, 1.7, 0.1), (0.1, 1.15, 0.1)], 0.016, 5); m.lathe(WM, [(0.0, 0), (0.15, 0.0), (0.19, 0.32), (0.17, 0.32), (0.14, 0.05)], (0.1, 0.82, 0.1), n=14); m.lathe(IR, [(0.166, 0.07), (0.172, 0.11)], (0.1, 0.82, 0.1), n=14)
    for sx in (-1, 1):
        for r in range(5):
            for i in range(7): m.box(WL if (i + r) % 3 else WM, (0.36, 0.035, 0.34), ((sx * (0.13 + r * 0.23)), 2.95 - r * 0.175, (i - 3) * 0.335 + (0.1 if r % 2 else 0)), (0, 0, -sx * 37), 0.01, jitter=0.02)
    m.box(WD, (0.12, 0.12, 2.5), (0, 3.06, 0), bevel=0.02); return m
PATCH = ["wool:b07a34", "wool:58662e", "wool:9c3a26", "wool:3e4e62", "wool:c89a54", "wool:7a4a58"]
@model
def make__bed_square():
    m = M(4)
    for x in (-0.95, 0.95):
        for z, h in ((-1.25, 1.55), (1.25, 0.95)): m.lathe(WD, [(0.0, 0), (0.075, 0), (0.085, 0.12), (0.055, 0.2), (0.075, 0.5), (0.06, h - 0.2), (0.09, h - 0.12), (0.05, h - 0.05), (0.07, h), (0, h + 0.05)], (x, 0, z), n=12)
        m.box(WM, (0.08, 0.28, 2.45), (x, 0.5, 0), bevel=0.02)
    m.box(WM, (1.9, 0.75, 0.08), (0, 0.95, -1.25), bevel=0.02); m.box(WM, (1.9, 0.42, 0.08), (0, 0.6, 1.25), bevel=0.02); m.prism(WM, [(-0.95, 0), (0.95, 0), (0.5, 0.25), (0, 0.33), (-0.5, 0.25)], 0.08, (0, 1.3, -1.25)); m.box(CRM, (1.78, 0.28, 2.35), (0, 0.62, 0), bevel=0.1)
    def quilt(up, x0=0.0, x1=1.0, z0=0.0, z1=1.0):
        def f(v, u): U = x0 + u * (x1 - x0); V = z0 + v * (z1 - z0); return np.stack([(U - 0.5) * (2.15 + up), 0.875 + up - 0.42 * smooths(np.abs(U - 0.5) * 2, 0.82, 1.0) + 0.03 * np.sin(U * 23) * np.sin(V * 17) + 0.04 * np.exp(-((U - 0.5) / 0.22) ** 2), -0.35 + V * 1.65], -1)
        return f
    m.sheet("wool:7d4630:shelter=0.9", quilt(0.0), 18, 28, 0.03); r = np.random.default_rng(3); last = -1
    for i in range(9):
        for j in range(6):
            k = (i * 2 + j * 3 + int(r.integers(0, 2))) % 6; k = (k + 1) % 6 if k == last else k; last = k; m.sheet(PATCH[k] + ":shelter=0.9", quilt(0.009, i / 9 + 0.004, (i + 1) / 9 - 0.004, 0.11 + j * 0.148 + 0.005, 0.11 + (j + 1) * 0.148 - 0.005), 5, 6, 0, r.uniform(0.35, 0.65))
    m.sheet("linen:efe6cf:shelter=0.9", quilt(0.014, 0, 1, -0.01, 0.105), 4, 28, 0.02)
    for x in (-0.42, 0.42): m.rock("linen:e4d8bc:shelter=0.9", (0.72, 0.24, 0.46), (x, 0.88, -0.9), (18, x * 20, 0), seed=int(x * 10) + 9, n=8, lump=0.15, facet=False)
    m.box(WD, (0.5, 0.62, 0.42), (1.35, 0, -0.9), bevel=0.02, base=True); m.lathe("linen:efe6cf", [(0, 0), (0.035, 0), (0.03, 0.16), (0, 0.17)], (1.3, 0.62, -0.85), n=8); m.crystal("glow:ffc070:glow=5", 0.06, 0.014, (1.3, 0.79, -0.85)); m.lathe(BZ, [(0, 0), (0.07, 0), (0.09, 0.09), (0.08, 0.1), (0.05, 0.02)], (1.45, 0.62, -1.0), n=12); return m
def smooths(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
@model
def make__quilt_lap():
    """A patchwork quilt over somebody small who sits up against her pillows. Lies on make/bed_square; she sits at x 0.30."""
    m = M(12); r = np.random.default_rng(5); Z0, Z1, W, X = -0.50, 1.34, 2.20, 0.30
    def top(x, z):
        U = np.clip(x / 2.15 + 0.5, 0, 1); own = 0.875 + 0.03 * np.sin(U * 23) * np.sin((z + 0.35) / 1.65 * 17) * (z > -0.35) + 0.04 * np.exp(-((U - 0.5) / 0.22) ** 2)   # the bed's own quilt lies beneath
        wide = 0.26 + 0.15 * smooths(-z, -0.02, 0.26); y = own + 0.034 + 0.008 * np.sin(x * 9 + z * 4) * np.sin(z * 8); lap = np.exp(-(np.abs((x - X) / wide) ** 3.4)); k = 0.0
        for cz, h, rz in ((-0.50, 0.20, 0.30), (-0.30, 0.235, 0.26), (0.02, 0.15, 0.24)): k = np.maximum(k, h * np.exp(-(np.abs((z - cz) / rz) ** 2.2) * 0.8))
        y = y + k * lap - 0.028 * np.exp(-((x - X) / 0.045) ** 2) * np.exp(-((z + 0.10) / 0.24) ** 2) + 0.016 * np.sin((x - X) * 26 + z * 7) * np.exp(-((z + 0.30) / 0.22) ** 2) * lap
        side = np.clip((np.abs(x) - 0.90) / 0.20, 0, 1); return y - 0.46 * side ** 2 * (3 - 2 * side) * (0.92 + 0.08 * np.sin(z * 11))
    def bit(u0, u1, v0, v1, up):   # (v, u) so that the good side is on top
        def f(v, u):
            U = u0 + u * (u1 - u0); V = v0 + v * (v1 - v0); x = (U - 0.5) * W; z = Z0 + V * (Z1 - Z0) - 0.17 * (1 - V) ** 3 * smooths(np.abs(x - X), 0.16, 0.36); out = np.clip((np.abs(x) - 0.92) / 0.2, 0, 1) * np.sign(x) * 0.015
            return np.stack([np.clip(x, -1.075, 1.075) + out * (1 + 40 * up), top(x, z) + up, z], -1)
        return f
    m.sheet("wool:7d4630:shelter=0.9", bit(0, 1, 0, 1, 0.0), 40, 44, 0.03); C = PATCH; nx, nz = 9, 7; last = -1
    for i in range(nx):
        for j in range(nz):
            k = (i * 2 + j * 3 + int(r.integers(0, 2))) % 6; k = (k + 1) % 6 if k == last else k; last = k; g = 0.004; m.sheet(C[k] + ":shelter=0.9", bit(i / nx + g, (i + 1) / nx - g, 0.10 + j * 0.9 / nz + g, 0.10 + (j + 1) * 0.9 / nz - g, 0.009), 6, 6, 0, r.uniform(0.35, 0.65))
    m.sheet("linen:efe6cf:shelter=0.9", bit(0, 1, -0.012, 0.105, 0.016), 4, 44, 0.02)
    for (x, y, z), s, tilt, turn, sd in (((X + 0.02, 1.02, -0.99), (0.74, 0.22, 0.50), 42, 4, 21), ((X - 0.03, 1.20, -1.08), (0.70, 0.20, 0.48), 63, -6, 22), ((X - 0.06, 1.00, -0.90), (0.62, 0.17, 0.40), 30, -12, 23)): m.rock("linen:e4d8bc:shelter=0.9", s, (x, y, z), (tilt, turn, 0), seed=sd, n=10, lump=0.12, facet=False)
    return m
@model
def make__market():
    m = M(5)
    for x in (-1.5, 1.5):
        for z in (-0.8, 0.8): m.box(WD, (0.11, 2.5 if z > 0 else 2.15, 0.11), (x, 0, z), bevel=0.015, base=True)
    m.box(WM, (3.1, 0.07, 1.25), (0, 0.92, 0.15), bevel=0.015)
    for i in range(9): m.box(WL if i % 2 else WM, (0.33, 0.78, 0.05), (-1.36 + i * 0.34, 0.5, 0.74), bevel=0.012, jitter=0.02)
    for i in range(8): m.sheet("cloth:9a3a22" if i % 2 else "linen:d9c89c", lambda u, v, i=i: np.stack([(-1.72 + (i + u) * 0.43), 2.55 - v * 0.55 + 0.05 * np.cos((u - 0.5) * 3.1) * np.sin(v * 3.1) - 0.13 * (v > 0.93) * np.sin(u * 3.14), 1.15 - v * 2.2], -1), 5, 10, 0.012, 0.5, lambda u, v: 0.2 * np.abs(v - 0.5))
    r = np.random.default_rng(5)
    for b, (x, col, sz) in enumerate(((-1.1, "leaf:b8642a:rough=0.5", 0.07), (-0.35, "leaf:8c9a3c:rough=0.6", 0.08), (0.4, "leaf:a5352a:rough=0.4", 0.065), (1.1, "wood:d6a860", 0.11))):
        m.box(WD, (0.66, 0.14, 0.7), (x, 1.02, 0.18), (-12, 0, 0), 0.015)
        for i in range(16 if b < 3 else 7): m.rock(col, (sz * 2, sz * 1.8 if b < 3 else sz * 1.1, sz * 2), (x + r.uniform(-0.25, 0.25), 1.13 + (i > 9) * 0.07, 0.18 + r.uniform(-0.25, 0.25)), (0, r.random() * 360, 0), seed=i, n=5, lump=0.08, facet=False)
    for i in range(3): m.rope("linen:b89a64", (-1.2 + i * 1.1, 2.4, 0.9), (-1.2 + i * 1.1 + 0.02, 1.95, 0.9), 0, 0.01, 4); m.lathe("bronze:a87238", [(0, 0), (0.08, 0.02), (0.11, 0.12), (0.05, 0.2), (0.06, 0.24)], (-1.18 + i * 1.1, 1.72, 0.9), n=10)
    return m
@model
def make__lamp():
    m = M(6); m.box(SD, (0.42, 0.35, 0.42), (0, 0, 0), bevel=0.04, base=True); m.tube(WD, [(0, 0.3, 0), (0.02, 1.6, 0), (0, 2.9, 0)], [0.075, 0.06, 0.055], 8, wob=0.15); m.tube(IR, curve([(0, 2.75, 0), (0.25, 3.0, 0), (0.55, 2.95, 0), (0.62, 2.78, 0)], 14), 0.02, 6); m.tube(IR, curve([(0, 2.35, 0), (0.2, 2.45, 0), (0.33, 2.7, 0), (0.28, 2.93, 0)], 12), 0.014, 5); lantern(m, (0.62, 2.28, 0)); return m
def lantern(m, at, k=1.0, metal=IR, glow="glow:ffb45a:glow=5"):
    m.push(at, None, k); m.lathe(metal, [(0, 0.0), (0.12, 0.0), (0.13, 0.03), (0.10, 0.05), (0, 0.05)], n=6, crease=20); m.lathe(metal, [(0.0, 0.50), (0.03, 0.44), (0.10, 0.38), (0.155, 0.33), (0.14, 0.31), (0, 0.31)], n=6, crease=20); m.lathe(glow, [(0.0, 0.07), (0.075, 0.07), (0.085, 0.18), (0.06, 0.29), (0, 0.30)], n=6, crease=10)
    for i in range(6): c, s = cs(i * 60); m.tube(metal, [(s * 0.115, 0.04, c * 0.115), (s * 0.12, 0.33, c * 0.12)], 0.009, 4)
    m.tube(metal, [(0.045 * math.cos(t), 0.53 + 0.045 * math.sin(t), 0) for t in np.linspace(0, TAU, 12)], 0.008, 4); return m.pop()
@model
def make__forge():
    m = M(7); m.wall(ST, 2.2, 0.95, 1.4, (0, 0, 0), course=0.3, seed=3); m.box(SD, (2.3, 0.12, 1.5), (0, 1.0, 0), bevel=0.03); m.wall(ST, 2.2, 1.3, 0.35, (0, 1.05, -0.55), course=0.3, seed=5)
    for x in (-0.95, 0.95): m.wall(ST, 0.35, 1.3, 1.1, (x, 1.05, -0.1), course=0.3, seed=int(x * 9) + 11)
    m.lathe(SD, [(1.07, 2.31), (1.15, 2.3), (1.18, 2.42), (0.62, 3.1), (0.42, 3.9), (0.42, 4.6), (0.5, 4.62), (0.5, 4.75), (0.3, 4.75), (0.3, 3.95), (0.5, 3.05), (1.07, 2.38), (1.07, 2.31)], (0, 0, -0.1), (0, 45, 0), 4, crease=20); r = np.random.default_rng(3)
    for i in range(26): m.rock("glow:ff5a14:glow=3" if i % 2 else SD, (0.16, 0.12, 0.15), (r.uniform(-0.65, 0.65), 1.1 + r.random() * 0.06, r.uniform(-0.3, 0.45)), (0, i * 40, 0), seed=i, n=4)
    m.sheet("leather:5a3a24", lambda u, v: np.stack([1.45 + 0.35 * np.cos(u * TAU), 0.65 + 0.28 * np.sin(u * TAU) * (1 - 0.6 * v), -0.5 + v * 1.0], -1), 16, 6); m.box(WD, (0.1, 1.1, 0.1), (1.9, 0, 0), bevel=0.01, base=True); return m
@model
def make__waterwheel():
    m = M(8); R = 1.9
    for z in (-0.42, 0.42):
        m.tube(WD, [(R * math.sin(a), R * math.cos(a), z) for a in np.linspace(0, TAU, 33)], 0.075, 6); m.tube(WD, [(R * 0.62 * math.sin(a), R * 0.62 * math.cos(a), z) for a in np.linspace(0, TAU, 33)], 0.05, 6)
        for i in range(8): c, s = cs(i * 45); m.tube(WM, [(s * 0.1, c * 0.1, z), (s * R, c * R, z)], 0.05, 6)
    for i in range(16): c, s = cs(i * 22.5); m.box(WL, (0.05, 0.62, 0.86), (s * (R - 0.12), c * (R - 0.12), 0), (0, 0, -i * 22.5), 0.01)
    m.tube(IR, [(0, 0, -0.9), (0, 0, 0.7)], 0.09, 10); return m
@model
def make__haybale():
    """A haycock: hay heaped round a pole in shaggy layers, tied down with straw rope. 1.6 m high."""
    m = M(9); r = np.random.default_rng(1); H = 1.46; prof = lambda t: 0.86 * np.power(np.clip(1 - np.power(np.clip(t, 0, 1), 1.75), 0, 1), 0.62) * (1 - 0.10 * np.exp(-t * 9)) + 0.045; COL = ("wood:9c6c26", "wood:ab7a2c", "wood:8c5e20", "wood:b58634")
    m.tube(WM, [(0.02, 1.2, 0), (0.05, 1.95, 0.02)], [0.035, 0.025], 6, wob=0.2)
    for k in range(9):
        t1 = k / 9 - 0.02; t0 = min(1.0, t1 + 0.24); ph = r.uniform(0, 9)
        def skirt(u, v, t0=t0, t1=t1, ph=ph, k=k):
            a = (1 - u) * TAU; rag = 0.055 * np.sin(a * 13 + ph) + 0.045 * np.sin(a * 29 + ph * 2) + 0.03 * np.sin(a * 53 + ph); t = t0 + (t1 - t0) * v + rag * v * v; R = prof(t) * (1 + 0.035 * np.sin(a * 3 + ph) + 0.02 * np.sin(a * 7 + v * 5)) + 0.035 * v; return np.stack([np.sin(a) * R + 0.03 * t, np.maximum(t * H, 0.005), np.cos(a) * R], -1)
        m.sheet(COL[k % 4], skirt, 64, 4, 0, 0.35 + 0.08 * (k % 5), None, 0.5)
    n = 620; a = r.uniform(0, TAU, n); t = r.uniform(0.0, 0.97, n) ** 0.9; R = prof(t) + 0.045; L = r.uniform(0.12, 0.30, n); w = r.uniform(0.006, 0.012, n); sk = r.normal(0, 0.35, n)
    P = np.stack([np.sin(a) * R + 0.03 * t, t * H + 0.02, np.cos(a) * R], -1); out = np.stack([np.sin(a), 0 * a, np.cos(a)], -1); side = np.stack([np.cos(a), 0 * a, -np.sin(a)], -1); d = unit(side * sk[:, None] + np.array([0, -1.0, 0]) * (0.35 + 0.65 * (1 - t))[:, None] + out * r.uniform(0.05, 0.75, n)[:, None]); q = unit(np.cross(d, out)) * w[:, None]; E = P + d * L[:, None]; E[:, 1] = np.maximum(E[:, 1], 0.01)
    for c in range(3): s_ = np.arange(n) % 3 == c; V = np.concatenate([P[s_] - q[s_], P[s_] + q[s_], E[s_]]); g = int(s_.sum()); I = np.arange(g); m.add(("wood:c0923c", "wood:a27226", "wood:cda651")[c], V, np.stack([I, I + g, I + 2 * g], 1), tone=0.6, crease=10)
    for k in range(26): b = r.uniform(0, TAU); c = r.uniform(0.92, 1.35); e = r.uniform(0, TAU); l = r.uniform(0.12, 0.3); y = r.uniform(0.012, 0.03); m.tube("wood:cfa552", [(math.sin(b) * c, y, math.cos(b) * c), (math.sin(b) * c + math.sin(e) * l, y + 0.01, math.cos(b) * c + math.cos(e) * l)], 0.006, 3, 0.6, caps=False)
    for t_, ph in ((0.40, 0.0), (0.68, 1.0)): m.tube("wood:8f6a2c", [(math.sin(b) * (prof(t_ + 0.05 * math.sin(b * 2 + ph)) + 0.05) + 0.012, (t_ + 0.05 * math.sin(b * 2 + ph)) * H + 0.03, math.cos(b) * (prof(t_ + 0.05 * math.sin(b * 2 + ph)) + 0.05)) for b in np.linspace(0, TAU, 41)], 0.017, 5, wob=0.3)
    m.hit((1.25, 1.35, 1.25), (0, 0, 0), base=True); return m
@model
def make__scarecrow():
    m = M(10); m.tube(WD, [(0, 0, 0), (0.03, 1.2, 0), (0, 2.1, 0)], 0.045, 7, wob=0.2); m.tube(WD, [(-0.85, 1.55, 0), (0, 1.6, 0), (0.85, 1.5, 0)], 0.035, 7, wob=0.2); m.rock("linen:b89a68", (0.34, 0.4, 0.32), (0, 2.2, 0.02), seed=4, n=9, lump=0.12, facet=False)
    m.lathe("felt:4a3426", [(0.42, 0), (0.44, 0.02), (0.2, 0.06), (0.17, 0.22), (0.06, 0.3), (0, 0.3)], (0, 2.34, 0), (8, 0, 6), 18, wob=0.06); m.sheet("wool:6a4632", lambda u, v: np.stack([(0.20 + 0.14 * v) * np.sin(u * TAU) * 1.2, 1.95 - v * 0.95 + 0.05 * np.sin(u * 40) * v, (0.13 + 0.12 * v) * np.cos(u * TAU)], -1), 26, 8, 0.01, 0.4, lambda u, v: v * 0.6)
    for s in (-1, 1): m.sheet("wool:6a4632", lambda u, v, s=s: np.stack([s * (0.15 + v * 0.62), 1.62 - v * 0.05 + (0.12 + 0.05 * v) * np.sin(u * TAU) - 0.10 * v * (np.sin(u * TAU) < 0), (0.10 + 0.04 * v) * np.cos(u * TAU)], -1), 14, 6, 0.01, 0.4, lambda u, v: v * 0.5)
    for x in (-0.07, 0.07): m.rock(IR, (0.05, 0.05, 0.03), (x, 2.23, 0.17), seed=1, n=4)
    r = np.random.default_rng(2)
    for i in range(30): s = 1 if i % 2 else -1; p = V3(s * 0.78, 1.55 + r.uniform(-0.06, 0.06), r.uniform(-0.06, 0.06)); m.tube("wood:d0aa58", [p, p + [s * r.uniform(0.08, 0.2), r.uniform(-0.12, 0.05), r.uniform(-0.08, 0.08)]], 0.006, 3, caps=False)
    return m
@model
def make__turnip():
    m = M(11); m.lathe("leaf:d8c4cf:rough=0.6", [(0, 0.17), (0.05, 0.17), (0.12, 0.12), (0.14, 0.05), (0.10, -0.05), (0, -0.1)], n=12, crease=70)
    for i in range(7): c, s = cs(i * 51); m.sheet("leaf:5f7d2e", lambda u, v, c=c, s=s, i=i: np.stack([s * v * 0.24 + c * (u - 0.5) * 0.13 * np.sin(v * 3.0 + 0.1), 0.15 + 0.42 * np.sin(v * 1.9) + 0.02 * np.cos(u * 6), c * v * 0.24 - s * (u - 0.5) * 0.13 * np.sin(v * 3.0 + 0.1)], -1), 2, 5, 0, 0.4 + 0.1 * (i % 3), lambda u, v: v * 0.3)
    return m
@model
def make__drywall():
    m = M(12); r = np.random.default_rng(4)
    for row in range(4):
        x = -1.55 + (0.2 if row % 2 else 0)
        while x < 1.45: w = r.uniform(0.25, 0.55); m.stone([ST, SD, SL][r.integers(3)], (w, 0.21, 0.42 - row * 0.04), (x + w / 2, 0.02 + row * 0.20 + 0.1, r.uniform(-0.03, 0.03)), (r.uniform(-3, 3), r.uniform(-5, 5), r.uniform(-3, 3)), 0.03, 3, round_=0.5); x += w * 0.97
    for i in range(7): m.stone(SD, (0.16, 0.30, 0.42), (-1.35 + i * 0.44, 0.93, 0), (0, r.uniform(-8, 8), r.uniform(8, 22)), 0.03, 3, round_=0.5)
    return m
@model
def make__lychgate():
    m = M(13)
    for x in (-1.6, 1.6):
        m.wall(ST, 0.7, 0.8, 1.9, (x, 0, 0), course=0.28, seed=int(x * 3) + 9); m.box(SL, (0.8, 0.10, 2.0), (x, 0.83, 0), bevel=0.02)
        for z in (-0.75, 0.75): m.box(WD, (0.2, 2.2, 0.2), (x, 0.85, z), bevel=0.025, base=True); m.box(WM, (0.12, 1.0, 0.12), (x - np.sign(x) * 0.38, 2.6, z), (0, 0, -np.sign(x) * 45), 0.015)
        m.box(WD, (0.22, 0.22, 2.3), (x, 3.1, 0), bevel=0.025)
    for z in (-0.75, 0.75): m.box(WD, (3.9, 0.22, 0.2), (0, 3.0, z), bevel=0.025); m.box(WM, (0.14, 1.35, 0.14), (0, 3.1, z), bevel=0.02, base=True)
    for sx in (-1, 1):
        for r_ in range(8):
            for i in range(9): m.box([WM, WL, "wood:7f5a3c"][(i * 5 + r_ * 3) % 3], (0.40, 0.045, 0.31), (sx * (0.16 + r_ * 0.285), 4.62 - r_ * 0.205, (i - 4) * 0.305 + (0.12 if r_ % 2 else 0)), (0, 0, -sx * 36), 0.012, jitter=0.025)
    m.box(WD, (0.18, 0.16, 3.0), (0, 4.76, 0), bevel=0.025); m.push((0, 3.55, 0.88)); m.lathe(IR, [(0, 0), (0.05, 0.02), (0.06, 0.05), (0, 0.06)], rot=(90, 0, 0), n=10); m.pop(); lantern(m, (0, 2.36, 0.75)); lantern(m, (0, 2.36, -0.75))
    for i in range(11): m.stone(SL, (0.36, 0.07, 0.5), (-1.3 + i * 0.26, 0.02, 0.2 * math.sin(i * 2.1)), (0, i * 7, 0), 0.02, 2)
    return m
@model
def make__year_wheel():
    m = M(14); R = 2.6; m.stone(SD, (3.6, 0.4, 2.2), (0, 0.2, 0), n=5); m.stone(ST, (2.6, 0.4, 1.6), (0, 0.6, 0), n=5); m.push((0, 3.55, 0))
    for i in range(24): c, s = cs(i * 15 + 7.5); m.prism([ST, SL][i % 2], [(-0.33, R - 0.32), (0.33, R - 0.32), (0.38, R + 0.14), (-0.38, R + 0.14)], 0.5, rot=(0, 0, -i * 15 - 7.5), bevel=0.02)
    m.lathe(GD, [(R - 0.36, -0.10), (R - 0.44, -0.06), (R - 0.44, 0.06), (R - 0.36, 0.10)], rot=(90, 0, 0), n=48)
    for i in range(4): c, s = cs(i * 90 + 45); m.prism(ST, [(-0.16, 0.3), (0.16, 0.3), (0.12, R - 0.3), (-0.12, R - 0.3)], 0.34, rot=(0, 0, -i * 90 - 45), bevel=0.03)
    m.lathe(ST, [(0, 0.32), (0.42, 0.32), (0.5, 0.24), (0.5, -0.24), (0.42, -0.32), (0, -0.32)], rot=(90, 0, 0), n=24); m.lathe(GD, [(0, 0.38), (0.26, 0.36), (0.3, 0.3)], rot=(90, 0, 0), n=24)
    for i, k in enumerate(("leaf", "snow", "bloom", "sun")):
        m.push((0, 0, 0), (0, 0, -i * 90)); m.push((0, R - 0.1, 0.27))
        if k == "leaf": [m.sheet(GD, lambda u, v, a=a: np.stack([(u - 0.5) * 0.24 * np.sin(v * 3.1) * math.cos(a) + v * 0.36 * math.sin(a), v * 0.36 * math.cos(a) - (u - 0.5) * 0.24 * np.sin(v * 3.1) * math.sin(a) - 0.12, 0.05 + 0.02 * np.cos(u * 6)], -1), 3, 6, 0.02) for a in (-0.7, 0, 0.7)]
        elif k == "snow": [m.box(GD, (0.045, 0.52, 0.05), (0, 0, 0.03), (0, 0, a), 0.01) for a in (0, 60, 120)]; [m.box(GD, (0.035, 0.16, 0.04), (0.17 * cs(a)[1], 0.17 * cs(a)[0], 0.03), (0, 0, -a + b), 0.008) for a in range(0, 360, 60) for b in (45, -45)]
        elif k == "bloom": [m.rock(GD, (0.15, 0.24, 0.06), (0.14 * cs(a)[1], 0.14 * cs(a)[0], 0.04), (0, 0, -a), seed=2, n=6, lump=0.1, facet=False) for a in range(0, 360, 60)]; m.rock(GD, (0.13, 0.13, 0.12), (0, 0, 0.05), seed=1, n=6, lump=0.05, facet=False)
        else: m.lathe(GD, [(0, 0.09), (0.12, 0.07), (0.15, 0)], rot=(90, 0, 0), n=16); [m.prism(GD, [(-0.04, 0.17), (0.04, 0.17), (0, 0.33)], 0.05, (0, 0, 0.03), (0, 0, -a), 0.006) for a in range(0, 360, 30)]
        m.pop().pop()
    return m.pop()
def head(i):
    m = M(20 + i); s = [ST, SD, SL, "stone:877f78", "stone:a19a90"][i]
    if i == 0: m.stone(s, (0.72, 1.0, 0.2), (0, 0.5, 0), (-4, 0, 1), n=6); m.lathe(s, [(0, 0.1), (0.35, 0.1), (0.36, 0.05), (0.36, -0.05), (0.35, -0.1), (0, -0.1)], (0, 0.98, 0.04), (86, 0, 0), 22); m.box(s, (0.5, 0.42, 0.02), (0, 0.66, 0.105), (-4, 0, 0), 0.01)
    elif i == 1: m.stone(s, (0.8, 0.22, 0.45), (0, 0.1, 0)); m.stone(s, (0.2, 1.25, 0.18), (0, 0.8, 0), (0, 0, -2), n=5); m.stone(s, (0.74, 0.2, 0.18), (0, 1.08, 0), (0, 0, -2), n=4); m.lathe(s, [(0.23, -0.06), (0.30, -0.06), (0.30, 0.06), (0.23, 0.06), (0.23, -0.06)], (0, 1.08, 0), (90, 0, 0), 22)
    elif i == 2: m.prism(s, [(-0.38, 0), (0.38, 0), (0.40, 0.85), (0.22, 1.05), (0, 1.15), (-0.22, 1.05), (-0.40, 0.85)], 0.17, (0, 0, 0), (-7, 0, -3), 0.03); m.lathe(s, [(0, 0.02), (0.13, 0.02), (0.15, 0)], (0, 0.86, 0.19), (83, 0, 0), 16)
    elif i == 3: m.stone(s, (0.62, 0.85, 0.24), (0, 0.4, 0), (5, 0, 4), 0.04, n=6, round_=0.6)
    else: m.box(s, (0.7, 0.2, 0.7), (0, 0, 0), bevel=0.03, base=True); m.box(s, (0.52, 0.16, 0.52), (0, 0.2, 0), bevel=0.03, base=True); m.box(s, (0.36, 1.15, 0.36), (0, 0.36, 0), bevel=0.03, base=True, taper=0.72); m.lathe(s, [(0, 0.36), (0.05, 0.3), (0.13, 0.2), (0.14, 0.1), (0.07, 0.03), (0.1, 0)], (0, 1.5, 0), n=12)
    m.rock(EARTH, (0.95, 0.24, 1.9), (0, 0.0, 1.1), seed=i, n=9, lump=0.25, facet=False, tone=0.4)
    if i % 2 == 0:
        for k in range(5): m.lathe("leaf:c88a3a", [(0, 0.03), (0.05, 0.02), (0, 0)], (-0.16 + k * 0.08, 0.16, 0.45 + 0.05 * (k % 2)), n=6); m.tube(MO, [(-0.16 + k * 0.08, 0.05, 0.45), (-0.16 + k * 0.08, 0.16, 0.45)], 0.008, 4)
    return m
for i in range(5): ALL["make/headstone_%d" % (i + 1)] = (lambda i=i: head(i))
@model
def make__standing_stone(): m = M(30); m.stone(SD, (0.95, 2.7, 0.6), (0, 1.25, 0), (3, 0, 4), 0.05, 8, round_=0.55); [m.tube("glow:ffb860:glow=1.6", curve([(0.22 * math.cos(a * 1.0) * (1 - a / 14), 1.7 + 0.22 * math.sin(a) * (1 - a / 14), 0.335 + 0.0 * a) for a in np.linspace(0, 11, 16)], 40), 0.016, 5)]; m.rock(MO, (1.3, 0.25, 0.9), (0, 0, 0), seed=3, n=8, facet=False); return m
@model
def make__ruin_arch(): m = M(31); m.arch(ST, 2.4, 2.4, 0.5, 0.75, pointed=0.35, n=9, seed=2, key=SL); m.wall(ST, 1.6, 2.0, 0.7, (2.4, 0, 0), broken=0.7, seed=4, rough=0.035); m.wall(ST, 1.2, 1.3, 0.7, (-2.2, 0, 0), broken=0.6, seed=7, rough=0.035); [m.stone(SD, (0.5, 0.3, 0.45), (x, 0.12, z), (8, x * 60, 5), 0.04, 3) for x, z in ((-1.0, 0.9), (1.3, 1.1), (0.6, -1.0), (2.8, 0.9))]; return m
@model
def make__ruin_wall(): m = M(32); m.wall(ST, 4.2, 2.3, 0.7, broken=0.85, seed=9, rough=0.04); [m.stone(SD, (0.55, 0.32, 0.5), (x, 0.13, z), (6, x * 50, 9), 0.04, 3) for x, z in ((-1.6, 0.8), (0.3, 0.95), (1.7, 0.7), (-0.6, -0.8), (1.1, -0.9))]; m.rock(MO, (3.6, 0.3, 1.5), (0, 0, 0), seed=5, n=9, facet=False); return m
@model
def make__bridge():
    m = M(33); S = 7.0
    f = lambda x: 1.15 * (1 - (x / S) ** 2)
    for i in range(29): x = -S + (i + 0.5) * 2 * S / 29; a = math.degrees(math.atan(-2 * 1.15 * x / S / S)); m.stone([ST, SL, SD][i % 3], (2 * S / 29 - 0.02, 0.34, 4.0), (x, f(x) - 0.12, 0), (0, 0, a), 0.02, 4)
    for z in (-1.95, 1.95):
        for i in range(15): x = -S + (i + 0.5) * 2 * S / 15; a = math.degrees(math.atan(-2 * 1.15 * x / S / S)); m.stone(ST, (0.9, 0.62, 0.34), (x, f(x) + 0.32, z), (0, 0, a), 0.025, 3); m.stone(SL, (0.95, 0.14, 0.44), (x, f(x) + 0.70, z), (0, 0, a), 0.012, 3)
        for x in (-S, S): m.stone(ST, (0.65, 1.5, 0.65), (x, 0.5, z), n=4); m.stone(SL, (0.8, 0.18, 0.8), (x, 1.3, z), n=3); m.rock(SL, (0.5, 0.45, 0.5), (x, 1.6, z), seed=2, n=8, lump=0.05, facet=False)
    for z in (-1.8, 1.8): m.arch(SD, 6.4, 0.0, 0.5, 0.5, (0, -2.35, z), None, n=17, seed=3, legs=False)
    m.sheet(SD, lambda u, v: np.stack([-3.2 * np.cos(u * math.pi), -2.35 + 3.2 * np.sin(u * math.pi), (v - 0.5) * 3.6], -1), 20, 2, 0, 0.3)
    for sx in (-1, 1): m.wall(SD, 3.6, 3.4, 3.9, (sx * 5.2, -3.0, 0), course=0.45, seed=5)
    return m
@model
def make__barrow():
    m = M(34); m.rock("leaf:6a6a30:bumpy=1.4,moss=1", (15, 7.6, 14), (0, 0.2, -6.2), seed=5, n=16, lump=0.12, facet=False)
    for x in (-1.5, 1.5): m.stone(SD, (0.9, 3.0, 1.3), (x, 1.4, 0.7), (2, x * 3, -x * 1.5), 0.05, 6, round_=0.5)
    m.stone(SD, (4.4, 0.8, 1.6), (0, 3.15, 0.6), (0, 0, 1), 0.05, 7, round_=0.5); [m.stone(ST, (0.8, h, 0.9), (x, h / 2 - 0.1, 0.9 + abs(x) * -0.12), (3, x * 5, x), 0.05, 5, round_=0.55) for x, h in ((-2.7, 2.1), (2.7, 2.0), (-3.6, 1.4), (3.6, 1.5))]; return m
@model
def make__war_banner(): m = M(35); m.tube(WD, [(0, 0, 0), (0.05, 1.6, 0), (0, 3.3, 0)], 0.035, 7, wob=0.15); m.tube(WD, [(-0.6, 3.05, 0), (0.6, 3.1, 0)], 0.022, 6); m.cloth("cloth:4d5b6e", 1.05, 1.7, (0, 3.04, 0.03), folds=3, depth=0.05, cut="torn", seed=2, trim="cloth:a89a72"); m.lathe(IR, [(0, 0.3), (0.05, 0.1), (0.03, 0)], (0, 3.3, 0), n=6, crease=10); return m
@model
def make__spears():
    m = M(36)
    for i in range(5): x = (i - 2) * 0.32; t = (i * 37 % 11 - 5) * 3; m.push((x, 0, (i % 2) * 0.3), (i * 7 - 12, 0, t)); m.tube(WM, [(0, -0.3, 0), (0, 2.1, 0)], 0.02, 6); m.prism(IR, [(-0.05, 0), (0.05, 0), (0.07, 0.1), (0, 0.36), (-0.07, 0.1)], 0.03, (0, 2.08, 0), bevel=0.008); m.pop()
    return m
@model
def make__shield_ground(): m = M(37); m.push((0, 0.32, 0), (-62, 20, 0)); m.lathe("wood:5b3f2a", [(0, 0.05), (0.3, 0.035), (0.46, 0)], rot=(90, 0, 0), n=24); m.lathe(IR, [(0.44, 0.02), (0.49, 0.02), (0.49, -0.02), (0.44, -0.02)], rot=(90, 0, 0), n=24); m.lathe(IR, [(0, 0.14), (0.08, 0.12), (0.12, 0.05)], rot=(90, 0, 0), n=16); m.pop(); m.rock(IR, (0.3, 0.32, 0.36), (0.75, 0.12, 0.2), (30, 40, 0), seed=4, n=9, lump=0.05, facet=False); return m
@model
def make__amber_growth():
    m = M(38); r = np.random.default_rng(7)
    for i in range(17): a = r.random() * TAU; d = r.random() ** 0.7 * 0.85; h = (1.5 - d) * r.uniform(0.55, 1.1); m.crystal(AM, h, 0.10 + 0.13 * r.random() * (1.4 - d), (math.cos(a) * d, -0.12, math.sin(a) * d), (math.sin(a) * d * 34, 0, -math.cos(a) * d * 34), 6, 0.3, i)
    return m
@model
def make__signpost():
    m = M(39); m.tube(WD, [(0, 0, 0), (0.03, 1.3, 0), (0, 2.5, 0)], [0.09, 0.07, 0.06], 8, wob=0.2)
    for y, a, l in ((2.15, 20, 0.95), (1.82, 205, 0.85), (1.5, 110, 0.75)): m.push((0, y, 0), (0, a, 0)); m.prism(WL, [(0.05, -0.1), (l, -0.1), (l + 0.14, 0), (l, 0.1), (0.05, 0.1)], 0.045, (0, 0, 0.07), (0, 0, a * 0.02), 0.01); m.pop()
    return m
@model
def make__cart_grave(): m = M(40); m.rock(EARTH, (1.5, 0.75, 1.6), (0, 0.05, 0), seed=8, n=11, lump=0.3, facet=False); return m

# ------------------------------------------------------------------ the Gilded
FW, FC = "stone:efe2c4", "silk:8e1f1c"
def finial(m, at, k=1.0): m.push(at, None, k); m.lathe(GD, [(0.10, 0), (0.12, 0.04), (0.05, 0.08), (0.10, 0.16), (0.11, 0.22), (0.03, 0.36), (0, 0.55)], n=10); m.pop()
def filigree(m, pts, r=0.02, n=30): m.tube(GD, curve(pts, n), [r, r * 0.8, r * 0.3], 6, 0.6)
@model
def fae__amber_spire():
    m = M(50); r = np.random.default_rng(11); m.crystal(AM, 9.5, 1.15, (0, -0.4, 0), (2, 0, 3), 7, 0.45, 3)
    for i in range(15): a = i * 2.4; d = 0.9 + r.random() * 1.0; h = 5.2 * r.uniform(0.25, 1) * (2.3 - d) / 1.3; m.crystal(AM, h, 0.25 + 0.3 * r.random(), (math.cos(a) * d, -0.3, math.sin(a) * d), (math.sin(a) * (14 + d * 12), 0, -math.cos(a) * (14 + d * 12)), 6, 0.35, i)
    for i in range(3): m.tube(GD, [(math.cos(a) * (1.5 - i * 0.18), 1.2 + i * 1.9 + 0.35 * math.sin(a * 2 + i), math.sin(a) * (1.5 - i * 0.18)) for a in np.linspace(0, TAU, 40)], 0.075 - i * 0.012, 8, 0.6)
    return m
@model
def fae__arch():
    m = M(51); R = 1.6
    for x in (-R, R): m.box(FW, (0.7, 0.35, 0.7), (x, 0, 0), bevel=0.05, base=True); m.lathe(FW, [(0.24, 0.35), (0.2, 0.6), (0.19, 3.0), (0.24, 3.15)], (x, 0, 0), n=20, flute=8); m.lathe(GD, [(0.27, 0.35), (0.3, 0.42), (0.23, 0.55)], (x, 0, 0), n=20); m.lathe(GD, [(0.22, 3.0), (0.3, 3.2), (0.24, 3.3)], (x, 0, 0), n=20); finial(m, (x, 3.3, 0), 1.2)
    m.tube(FW, [(R * -math.cos(a), 3.2 + 2.0 * math.sin(a) ** 0.8, 0) for a in np.linspace(0.02, math.pi - 0.02, 40)], [0.17, 0.12, 0.17], 12); m.tube(GD, [((R - 0.2) * -math.cos(a), 3.15 + 1.78 * math.sin(a) ** 0.8, 0) for a in np.linspace(0.05, math.pi - 0.05, 40)], 0.03, 6)
    for s in (-1, 1): filigree(m, [(s * 1.35, 3.4, 0), (s * 1.0, 3.9, 0.02), (s * 0.55, 3.75, 0), (s * 0.6, 3.45, 0), (s * 0.85, 3.55, 0)]); filigree(m, [(s * 1.05, 4.2, 0), (s * 0.6, 4.55, 0), (s * 0.2, 4.35, 0), (s * 0.3, 4.1, 0), (s * 0.45, 4.2, 0)])
    m.push((0, 5.2, 0)); m.lathe(GD, [(0, 0.05), (0.2, 0.04), (0.24, 0)], rot=(90, 0, 0), n=20); [m.prism(GD, [(-0.05, 0.25), (0.05, 0.25), (0, 0.55 if i % 2 else 0.42)], 0.05, rot=(0, 0, -i * 30), bevel=0.008) for i in range(12)]; m.pop(); return m
@model
def fae__banner(): m = M(52); m.lathe(FW, [(0, 0), (0.3, 0), (0.28, 0.14), (0.1, 0.24), (0, 0.24)], n=16); m.tube(GD, [(0, 0.2, 0), (0, 4.2, 0)], 0.04, 8); finial(m, (0, 4.2, 0)); m.tube(GD, curve([(0, 3.95, 0), (0.4, 4.1, 0), (0.85, 3.98, 0), (0.95, 3.85, 0)], 16), 0.025, 6); m.cloth(FC, 0.86, 2.9, (0.5, 3.94, 0), folds=2, depth=0.05, cut="swallow", trim=GD, seed=1); m.push((0.5, 2.9, 0.09)); [m.prism(GD, [(-0.03, 0.05), (0.03, 0.05), (0.05, 0.16), (0, 0.26), (-0.05, 0.16)], 0.02, rot=(0, 0, -i * 45), bevel=0.004) for i in range(8)]; m.pop(); return m
@model
def fae__lamp(): m = M(53); m.lathe(FW, [(0, 0), (0.28, 0), (0.26, 0.12), (0.1, 0.2), (0, 0.2)], n=16); m.tube(GD, curve([(0, 0.15, 0), (0.03, 1.0, 0), (-0.03, 1.9, 0), (0, 2.7, 0)], 24), [0.05, 0.035, 0.03], 8); [filigree(m, [(0, 1.5 + k * 0.3, 0), (0.18 * c, 1.8 + k * 0.3, 0.18 * s), (0.24 * c, 1.6 + k * 0.3, 0.24 * s), (0.14 * c, 1.55 + k * 0.3, 0.14 * s)], 0.013, 18) for k in range(3) for c, s in (cs(k * 120), cs(k * 120 + 180))]; m.lathe("glow:ffcf7a:glow=5", [(0, 0), (0.12, 0.06), (0.16, 0.18), (0.1, 0.32), (0, 0.42)], (0, 2.75, 0), n=12); [m.tube(GD, curve([(0, 2.7, 0), (0.22 * c, 2.85, 0.22 * s), (0.18 * c, 3.1, 0.18 * s), (0.02 * c, 3.3, 0.02 * s)], 14), 0.014, 5) for c, s in (cs(i * 72) for i in range(5))]; return m
@model
def fae__tent():
    m = M(54); R, n = 2.6, 8
    for i in range(n): c, s = cs(i * 45 + 22.5); m.tube(GD, [(c * R, 0, s * R), (c * R, 2.3, s * R)], 0.045, 6); finial(m, (c * R, 2.3, s * R), 0.6)
    for i in range(n):
        if i == 2: continue
        a0, a1 = math.radians(i * 45 - 22.5), math.radians(i * 45 + 22.5); m.sheet(FC if i % 2 else "silk:e9d9b0", lambda u, v, a0=a0, a1=a1: np.stack([(np.cos(a0) * (1 - u) + np.cos(a1) * u) * R * (1 + 0.03 * np.sin(u * 15) * v), 2.3 - v * 2.25, (np.sin(a0) * (1 - u) + np.sin(a1) * u) * R * (1 + 0.03 * np.sin(u * 15) * v)], -1), 10, 5, 0.012, 0.5, lambda u, v: 0.3 * v)
    for i in range(n): a0, a1 = math.radians(i * 45 - 22.5), math.radians(i * 45 + 22.5); m.sheet("silk:e9d9b0" if i % 2 else FC, lambda u, v, a0=a0, a1=a1: np.stack([(np.cos(a0) * (1 - u) + np.cos(a1) * u) * R * 1.12 * (1 - v), 2.2 + 2.0 * v ** 1.6 - 0.12 * np.sin(u * 3.14) * (1 - v), (np.sin(a0) * (1 - u) + np.sin(a1) * u) * R * 1.12 * (1 - v)], -1), 6, 9, 0.012, 0.5); m.sheet(GD, lambda u, v, a0=a0, a1=a1: np.stack([(np.cos(a0) * (1 - u) + np.cos(a1) * u) * R * 1.13, 2.22 - 0.28 * v * (0.55 + 0.45 * np.abs(np.sin(u * 9.42))) - 0.12 * np.sin(u * 3.14), (np.sin(a0) * (1 - u) + np.sin(a1) * u) * R * 1.13], -1), 12, 2, 0, 0.5, lambda u, v: 0.3 * v)
    finial(m, (0, 4.15, 0), 1.6); return m
def drape(m, mat, r0, r1, y0, y1, at=(0, 0, 0), n=9, seed=0, amp=0.12):
    """A robe's skirt. The angle runs backwards so that the outside of the cloth faces outwards."""
    def f(u, v): a = -u * TAU; r = (r0 + (r1 - r0) * v ** 1.3) * (1 + amp * v * np.sin(a * n + seed)); return np.stack([r * np.sin(a), y0 + (y1 - y0) * v, r * np.cos(a)], -1)
    m.push(at); m.sheet(mat, f, n * 8, 12); m.pop()
def figure(m, mat, robe, h=2.6, pose="sword", gold=GD):
    """A robed statue, abstract enough to read as carved."""
    k = h / 2.6; m.push((0, 0, 0), None, k); drape(m, robe, 0.24, 0.52, 1.55, 0, n=8); m.lathe(mat, [(0.24, 1.5), (0.23, 1.62), (0.29, 1.85), (0.31, 2.02), (0.20, 2.14), (0.08, 2.2), (0.075, 2.28)], n=20, crease=80); m.rock(mat, (0.26, 0.34, 0.29), (0, 2.42, 0.02), seed=2, n=12, lump=0.05, facet=False); m.lathe(gold, [(0.15, 0), (0.17, 0.02), (0.145, 0.06)], (0, 2.48, 0.01), n=16); [m.prism(gold, [(-0.025, 0), (0.025, 0), (0, 0.16 if i % 2 else 0.1)], 0.015, (0.15 * cs(i * 36)[1], 2.53, 0.01 + 0.15 * cs(i * 36)[0]), (0, i * 36, 0), 0.003) for i in range(10)]
    if pose == "sword": [m.tube(robe, curve([(s * 0.30, 2.0, 0), (s * 0.40, 1.65, 0.10), (s * 0.05, 1.42, 0.36)], 12), [0.12, 0.10, 0.065], 9) for s in (-1, 1)]; m.box(gold, (0.36, 0.05, 0.06), (0, 1.36, 0.38), bevel=0.012); m.prism(mat, [(-0.05, -1.3), (0, -1.38), (0.05, -1.3), (0.05, 0), (-0.05, 0)], 0.03, (0, 1.36, 0.38), bevel=0.01); m.tube(gold, [(0, 1.38, 0.38), (0, 1.62, 0.38)], 0.025, 8)
    elif pose == "lamp": m.tube(robe, curve([(0.30, 2.0, 0), (0.45, 1.8, 0.15), (0.40, 2.05, 0.42)], 12), [0.12, 0.10, 0.065], 9); m.tube(robe, curve([(-0.30, 2.0, 0), (-0.40, 1.65, 0.05), (-0.15, 1.45, 0.28)], 12), [0.12, 0.10, 0.065], 9); lantern(m, (0.40, 1.55, 0.44), 1.0, gold)
    else: [m.tube(robe, curve([(s * 0.30, 2.0, 0), (s * 0.40, 1.65, 0.06), (s * 0.06, 1.55, 0.30)], 12), [0.12, 0.10, 0.06], 9) for s in (-1, 1)]
    m.pop()
@model
def fae__statue(): m = M(55); m.box(FW, (1.3, 0.3, 1.3), (0, 0, 0), bevel=0.05, base=True); m.box(FW, (1.05, 0.7, 1.05), (0, 0.3, 0), bevel=0.04, base=True); m.box(GD, (1.12, 0.08, 1.12), (0, 0.98, 0), bevel=0.02, base=True); m.push((0, 1.06, 0)); figure(m, FW, FW, 2.7); m.pop(); return m

# ------------------------------------------------------------------ things you can touch
@model
def play__chest():
    b = M(60); b.box(WM, (1.0, 0.5, 0.62), (0, 0.04, 0), bevel=0.03, base=True)
    for x in (-0.42, 0, 0.42): b.box(IR, (0.09, 0.53, 0.66), (x, 0.03, 0), bevel=0.012, base=True)
    for x in (-0.44, 0.44): [b.box(IR, (0.12, 0.07, 0.12), (x, 0, z), bevel=0.012, base=True) for z in (-0.25, 0.25)]
    b.box("gold:e0b050", (0.84, 0.05, 0.46), (0, 0.50, 0), bevel=0.02); r = np.random.default_rng(1); [b.lathe(GD, [(0, 0.012), (0.045, 0.012), (0.05, 0)], (r.uniform(-0.36, 0.36), 0.535 + r.random() * 0.03, r.uniform(-0.18, 0.18)), (r.uniform(-35, 35), 0, r.uniform(-35, 35)), 8) for i in range(26)]
    l = M(61); l.sheet(WM, lambda u, v: np.stack([(u - 0.5) * 1.0, 0.27 * np.sin(v * math.pi), 0.31 * (1 - np.cos(v * math.pi))], -1), 6, 10, 0.05); [l.sheet(IR, lambda u, v, x=x: np.stack([x + (u - 0.5) * 0.10, 0.295 * np.sin(v * math.pi), 0.31 - 0.332 * np.cos(v * math.pi)], -1), 1, 10, 0.02) for x in (-0.42, 0, 0.42)]; [l.prism(WM, [(0.31 * math.cos(a), 0.27 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], 0.05, (x, 0, 0.31), (0, 90, 0), 0.01) for x in (-0.475, 0.475)]; l.box(GD, (0.16, 0.18, 0.05), (0, 0.0, 0.645), bevel=0.015); return dict(base=b, lid=l), dict(lid=(0, 0.55, -0.31))
@model
def play__shrine():
    m = M(62); m.lathe(SD, [(0, 0.22), (2.3, 0.22), (2.4, 0.15), (2.45, 0)], n=8, crease=20); m.lathe(ST, [(0, 0.5), (1.5, 0.5), (1.6, 0.42), (1.65, 0.2)], n=8, crease=20); m.lathe(ST, [(0.62, 0.5), (0.5, 0.75), (0.34, 1.0), (0.3, 1.9), (0.42, 2.1), (0.75, 2.3), (0.8, 2.42), (0.6, 2.45), (0.4, 2.35), (0, 2.35)], n=8, crease=20)
    for i in range(4): c, s = cs(i * 90 + 45); m.tube(ST, curve([(c * 1.25, 0.45, s * 1.25), (c * 1.3, 2.2, s * 1.3), (c * 1.0, 3.6, s * 1.0), (c * 0.12, 4.5, s * 0.12)], 26), [0.17, 0.13, 0.09], 6, crease=20); m.lathe(IR, [(0, 0), (0.12, 0.03), (0.15, 0.1), (0.12, 0.1)], (c * 1.32, 1.6, s * 1.32), n=8)
    m.lathe(GD, [(0.12, 4.3), (0.2, 4.45), (0.1, 4.62), (0.14, 4.75), (0, 5.2)], n=8, crease=20); [m.tube(IR, [(0, 4.35 - i * 0.12, 0), (0, 4.28 - i * 0.12, 0)], 0.02, 5) for i in range(5)]
    for i in range(8): c, s = cs(i * 45); m.box(GD, (0.5, 0.05, 0.03), (s * 1.56, 0.34, c * 1.56), (0, i * 45, 0), 0.008)
    lantern(m, (0, 3.02, 0), 1.5, BZ, "glass:3a3a40"); return m
@model
def play__waystone():
    m = M(63); m.lathe(SD, [(0, 0.15), (0.95, 0.15), (1.0, 0.08), (1.02, 0)], n=9, crease=20); m.stone(ST, (0.62, 2.5, 0.44), (0, 1.3, 0), (0, 0, 0), 0.03, 8, round_=0.4); m.lathe(GD, [(0.23, -0.03), (0.28, -0.03), (0.28, 0.03), (0.23, 0.03), (0.23, -0.03)], (0, 2.0, 0.22), (90, 0, 0), 24); [m.box(GD, (0.03, 0.42, 0.03), (0, 2.0, 0.23), (0, 0, a), 0.006) for a in (45, 135)]; m.tube("glow:ffca7a:glow=1.4", [(0.02 * math.sin(y * 9), y, 0.232) for y in np.linspace(0.5, 1.62, 22)], 0.014, 5); [m.box("glow:ffca7a:glow=1.4", (0.2 - 0.03 * i, 0.018, 0.012), (0, 0.65 + i * 0.22, 0.236), (0, 0, 20 if i % 2 else -20), 0.003) for i in range(5)]; return m
@model
def play__whisperstone(): m = M(64); m.stone("stone:7c8494", (0.5, 0.95, 0.4), (0, 0.42, 0), (4, 0, -5), 0.03, 7, round_=0.7); m.tube("glow:9fd0ff:glow=2.2", curve([(0.13 * math.cos(a) * (0.3 + a / 9), 0.52 + 0.13 * math.sin(a) * (0.3 + a / 9), 0.215 - 0.02 * a / 9) for a in np.linspace(0, 9, 14)], 34), 0.009, 5); [m.rock(SD, (0.3, 0.2, 0.26), (x, 0.03, z), (0, x * 90, 0), seed=int(x * 9 + 20), n=5) for x, z in ((-0.4, 0.2), (0.4, 0.1), (0.1, 0.42), (-0.2, -0.35))]; return m
@model
def play__dig(): m = M(65); m.rock(EARTH, (1.5, 0.30, 1.1), (0, 0.0, 0), seed=3, n=11, lump=0.4, facet=False); [m.rock(EARTH, (0.2, 0.15, 0.2), (0.7 * cs(i * 51)[0], 0.05, 0.55 * cs(i * 51)[1]), seed=i, n=5) for i in range(7)]; m.tube(WM, [(0.1, 0.05, 0.05), (0.14, 0.5, 0.03)], 0.02, 6); m.sheet("cloth:8a3426", lambda u, v: np.stack([0.13 + u * 0.2, 0.47 - v * 0.12, 0.03 + 0.02 * np.sin(u * 6)], -1), 4, 2, 0, 0.5, lambda u, v: u); return m
@model
def play__lore(): m = M(66); m.box(SD, (0.6, 0.12, 0.5), (0, 0, 0), bevel=0.03, base=True); m.lathe(ST, [(0.16, 0.12), (0.12, 0.3), (0.11, 0.85), (0.2, 1.0)], n=10); m.push((0, 1.08, 0), (24, 0, 0)); m.box(ST, (0.68, 0.09, 0.5), bevel=0.02); [m.sheet("paper:e6d6ae", lambda u, v, s=s: np.stack([s * u * 0.27, 0.065 + 0.035 * np.sin(u * 2.8), (v - 0.5) * 0.38], -1), 6, 2, 0.012) for s in (1, -1)]; [m.box("leather:4a2c1c", (0.10, 0.004, 0.012), (s * 0.14, 0.108, -0.12 + i * 0.045), bevel=0.001) for s in (1, -1) for i in range(6)]; m.pop(); return m
@model
def play__door():
    f = M(67); f.arch(ST, 2.4, 2.1, 0.45, 0.8, pointed=0.3, n=11, key=SL); f.box(SD, (3.6, 0.14, 1.2), (0, 0, 0.1), bevel=0.03, base=True)
    out = dict(frame=f); ex = {}
    for s, n in ((-1, "left"), (1, "right")):
        d = M(68); w = 1.17
        for i in range(5): x = (i + 0.5) * w / 5; h = 2.15 + 1.55 * math.sqrt(max(0, 1 - ((w - x) / 1.22) ** 2 * 0.92)) * 0.95; d.box([WD, WM][i % 2], (w / 5 - 0.012, h, 0.10), (-s * x, 0, 0), bevel=0.012, base=True)
        for y in (0.5, 1.9): d.box(IR, (w * 0.92, 0.12, 0.13), (-s * w * 0.48, y, 0), bevel=0.015); [d.lathe(IR, [(0, 0.04), (0.03, 0.03), (0.035, 0)], (-s * x, y, 0.065), (90, 0, 0), 8) for x in (0.2, 0.55, 0.9)]
        d.tube(IR, [(-s * (w - 0.2) + 0.09 * math.cos(t), 1.25 + 0.09 * math.sin(t), 0.09) for t in np.linspace(0, TAU, 14)], 0.014, 5); out[n] = d; ex[n] = (s * 1.18, 0.14, 0)
    return out, ex
@model
def play__gate():
    m = M(69)
    for x in (-3.1, 3.1): m.wall(ST, 1.7, 5.2, 1.7, (x, 0, 0), course=0.42, seed=int(x) + 5); m.box(SL, (2.0, 0.3, 2.0), (x, 5.3, 0), bevel=0.05); m.box(SL, (2.1, 0.5, 2.1), (x, 0, 0), bevel=0.06, base=True); m.push((x, 5.45, 0)); figure(m, ST, ST, 2.6, "lamp", BZ); m.pop()
    m.arch(ST, 4.5, 3.6, 0.65, 1.0, pointed=0.25, n=15, key=GD, legs=False, seed=4); [m.box(GD, (0.5, 0.5, 0.06), (x, 3.0, 0.88), (0, 0, 45), 0.02) for x in (-3.1, 3.1)]
    m.sheet("sunglass:ffd890:glow=0.8,see=0.7", lambda u, v: np.stack([(u - 0.5) * 4.5, v * (3.6 + 2.4 * np.sin(np.clip(u, 0.03, 0.97) * math.pi) ** 0.62), 0 * u], -1), 24, 12) if False else None; return m
@model
def play__first_grave():
    """An open grave: the hole, the heap beside it, and crumbs of earth all round."""
    m = M(70); r = np.random.default_rng(70); m.rock(EARTH, (1.7, 0.62, 2.3), (1.45, 0.02, 0.1), seed=12, n=15, lump=0.42, facet=False)
    for i in range(46): a = r.uniform(0, TAU); e = r.uniform(0.0, 0.34) ** 1.2; x, z = (0.60 + e) * math.cos(a) / max(abs(math.cos(a)), 0.62 * abs(math.sin(a)) + 1e-6), (1.16 + e) * math.sin(a) / max(abs(math.sin(a)), 0.62 * abs(math.cos(a)) + 1e-6); x, z = np.clip(x, -0.60 - e, 0.60 + e), np.clip(z, -1.16 - e, 1.16 + e); q = r.uniform(0.07, 0.24); m.rock(EARTH, (q * r.uniform(1.0, 1.7), q * 0.75, q * r.uniform(1.0, 1.5)), (x, 0.0, z), (0, r.uniform(0, 360), 0), seed=i, n=6, lump=0.35, facet=False)
    for i in range(16): a = r.uniform(0, TAU); d = r.uniform(0.9, 1.35); q = r.uniform(0.05, 0.13); m.rock(EARTH, (q, q * 0.7, q), (1.45 + d * math.cos(a), 0.0, 0.1 + 1.25 * d * math.sin(a)), seed=100 + i, n=5, lump=0.3, facet=False)
    m.sheet("earth:3b291c", lambda u, v: np.stack([(u - 0.5) * 1.5, 0.018 + 0 * u, (v - 0.5) * 2.6], -1), 2, 2); m.box("earth:0d0806", (1.05, 0.03, 2.12), (0, 0.016, 0), bevel=0.008); return m
@model
def play__letter(): m = M(71); m.box("paper:e4d4a8", (0.34, 0.012, 0.22), (0, 0.05, 0), (6, 25, 4), 0.003); m.lathe("silk:9c1f1c", [(0, 0.014), (0.028, 0.012), (0.034, 0)], (0.0, 0.055, 0), (6, 0, 4), 12); m.stone(SD, (0.5, 0.1, 0.4), (0, 0, 0), None, 0.03, 3); return m
HERB = dict(emberbloom=("e8632a", "glow:ff8a3a:glow=1.4"), mourncap=("6f6a86", "leaf:a79ac8"), ironroot=("7a6a4a", "iron:7a6a5a"), honeydew=("6f8a3a", "glow:ffd05a:glow=0.9"), frostfern=("8fb4c0", "crystal:bfe6ff"), snowbell=("6f8a80", "linen:f2f6ff"), wailvine=("4a7a3a", "leaf:c05a90"), glowspore=("4f7a4a", "glow:a8ff8a:glow=1.2"), sunthistle=("a89a4a", "glow:ffe07a:glow=1.2"), glasswort=("b8a878", "sunglass:ffe6b0"))
def herb(k):
    m = M(80); st, fl = HERB[k]; g = "leaf:" + (st if k not in ("emberbloom", "honeydew") else "5c6e2c"); r = np.random.default_rng(len(k) * 7)
    if k == "mourncap":
        for i in range(6): a = i * 1.9; d = 0.07 + 0.05 * i; h = 0.18 + 0.05 * (i % 3); p = (math.cos(a) * d, 0, math.sin(a) * d); m.lathe("bone:cfc6c0", [(0.025, 0), (0.018, h)], p, n=7); m.lathe(fl, [(0, 0.09), (0.05, 0.075), (0.085, 0.02), (0.08, 0), (0, 0.015)], (p[0], h - 0.01, p[2]), (8, i * 60, 0), 12)
    elif k == "ironroot": [m.tube(fl if i % 2 else "wood:6a5236", curve([(0, 0.02, 0), (0.12 * c, 0.16, 0.12 * s), (0.24 * c, 0.10, 0.24 * s), (0.34 * c, -0.05, 0.34 * s)], 12), [0.04, 0.03, 0.012], 6, wob=0.2) for i, (c, s) in enumerate(cs(i * 60) for i in range(6))]; [blade(m, g, i * 72, 0.3, 0.06) for i in range(5)]
    elif k in ("frostfern", "wailvine"): [blade(m, g if k == "wailvine" else fl if i % 3 == 0 else g, i * 40, 0.42, 0.07, 0.7) for i in range(9)]; [m.crystal(fl, 0.12, 0.02, (0.16 * cs(i * 72)[0], 0.22, 0.16 * cs(i * 72)[1]), seed=i) if k == "frostfern" else m.rock(fl, (0.07, 0.09, 0.07), (0.16 * cs(i * 72)[0], 0.26, 0.16 * cs(i * 72)[1]), seed=i, n=6, facet=False) for i in range(5)]
    else:
        [blade(m, g, i * 60, 0.26, 0.06, 0.6) for i in range(6)]
        for i in range(5):
            a = i * 2.2; d = 0.05 + 0.03 * i; h = 0.32 + 0.06 * (i % 3); x, z = math.cos(a) * d, math.sin(a) * d; m.tube(g, curve([(x * 0.3, 0, z * 0.3), (x, h * 0.6, z), (x * 1.5, h, z * 1.5)], 8), 0.009, 5)
            if k == "glasswort": m.crystal(fl, 0.13, 0.03, (x * 1.5, h - 0.03, z * 1.5), seed=i)
            else: [m.sheet(fl, lambda u, v, t=t: np.stack([x * 1.5 + math.cos(t) * v * 0.07 - math.sin(t) * (u - 0.5) * 0.05 * np.sin(v * 3 + 0.1), h + 0.05 * np.sin(v * 2.2), z * 1.5 + math.sin(t) * v * 0.07 + math.cos(t) * (u - 0.5) * 0.05 * np.sin(v * 3 + 0.1)], -1), 2, 3) for t in np.arange(6) * 1.047]
    return m
def blade(m, mat, a, l, w, lift=0.8): c, s = cs(a); m.sheet(mat, lambda u, v: np.stack([c * v * l * 0.7 - s * (u - 0.5) * w * np.sin(v * 2.9 + 0.15), l * lift * np.sin(v * 2.0) * 0.8 + 0.01 * np.cos(u * 6), s * v * l * 0.7 + c * (u - 0.5) * w * np.sin(v * 2.9 + 0.15)], -1), 2, 6, 0, 0.5, lambda u, v: v * 0.3)
for k in HERB: ALL["play/herb_" + k] = (lambda k=k: herb(k))

if __name__ == "__main__":
    t = 0
    for k, f in ALL.items():
        if len(sys.argv) > 1 and not any(a in k for a in sys.argv[1:]): continue
        o = f(); o, ex = o if isinstance(o, tuple) else (o, None); t += save(k, o, extras=ex)
    print("total", t)
