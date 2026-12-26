"""Small things that live under the ground: glowing caps, hanging roots, webs, bones.
Usage: depths.py [name ...]"""
import sys
from build import *
ALL = {}
def model(f): ALL[f.__name__.replace("__", "/")] = f; return f

def cap(m, at, h, r, col, stem="bone:cfc4a8", lean=0.0, seed=0, glow=2.2):
    """A mushroom: a painted cap with darker ribs and a pale lip, and gills that hold the light."""
    q = np.random.default_rng(seed); top = V3(at[0] + lean * h * 0.4, at[1] + h, at[2] + q.uniform(-0.1, 0.1) * h); m.tube(stem, curve([at, (V3(*at) + top) / 2 + V3(lean * h * -0.12, 0, 0), top], 7), [r * 0.22, r * 0.13, r * 0.17], 9, wob=0.15, seed=seed); m.push(top, (q.uniform(-10, 10), q.random() * 360, -lean * 28)); n = 28; prof = curve([(0.0, 0.60), (0.26, 0.55), (0.55, 0.40), (0.82, 0.17), (1.0, -0.07), (0.95, -0.13)], 11); c = [int(col[k:k + 2], 16) / 255 for k in (0, 2, 4)]; mix = lambda a, b, t: "".join("%02x" % int(255 * np.clip(x * (1 - t) + y * t, 0, 1)) for x, y in zip(a, b))
    A = np.arange(n + 1) * TAU / n; wv = 1 + 0.05 * np.sin(A * 3 + seed) + 0.03 * np.sin(A * 7 + seed * 2); wv[-1] = wv[0]; V = np.array([(math.cos(a) * p[0] * r * w, (p[1] - 0.05 * (i % 2) * p[0]) * r + (0.10 * r * math.sin(a * 2 + seed) if p[0] > 0.7 else 0) * (p[0] - 0.7) * 3, math.sin(a) * p[0] * r * w) for p in prof for i, (a, w) in enumerate(zip(A, wv))]); F = [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(len(prof) - 1) for i in range(n)]; F = [f[::-1] for f in F]
    T = np.array([np.clip(0.30 + 0.45 * p[0] ** 1.5 + (0.10 if i % 2 else -0.08) * p[0] + q.uniform(-0.04, 0.04), 0, 1) for p in prof for i in range(n + 1)]); m.add("leaf:%s:glow=%.2f,rough=0.42,scale=0.6,bumpy=0.5,sway=0,wear=0.2" % (mix(c, (0.45, 0.12, 0.38), 0.18), glow * 0.10), V, F, tone=T, crease=80)
    G = np.array([(math.cos(a) * d * r * w, y * r, math.sin(a) * d * r * w) for d, y in ((0.95, -0.13), (0.55, 0.05), (0.15, 0.06)) for a, w in zip(A, wv)]); m.add("glow:%s:glow=%.2f" % (mix(c, (1, 1, 1), 0.25), glow * 0.17), G, [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1][::-1] for j in range(2) for i in range(n)], tone=np.array([0.35 + 0.4 * (i % 2) for _ in range(3) for i in range(n + 1)]), crease=80)
    for i in range(11): a = q.random() * TAU; d = q.uniform(0.12, 0.84); y = np.interp(d, prof[:, 0][:9], prof[:, 1][:9]); m.rock("bone:f4ecd0", (r * q.uniform(0.05, 0.12),) * 3, (math.cos(a) * d * r, y * r - r * 0.02, math.sin(a) * d * r), seed=i, n=3, facet=False)
    return m.pop()

@model
def deep__shroom():
    m = M(1); q = np.random.default_rng(1)
    for i, (x, z, h, r) in enumerate([(0, 0, 0.62, 0.30), (0.34, 0.16, 0.40, 0.20), (-0.30, 0.22, 0.34, 0.18), (0.12, -0.34, 0.46, 0.21), (-0.24, -0.22, 0.22, 0.12), (0.48, -0.14, 0.20, 0.10)]): cap(m, (x, -0.04, z), h, r, "5affc0", lean=q.uniform(-0.6, 0.6), seed=i)
    return m
@model
def deep__shroom_warm():
    m = M(2); q = np.random.default_rng(2)
    for i, (x, z, h, r) in enumerate([(0, 0, 0.5, 0.34), (0.40, 0.10, 0.30, 0.22), (-0.32, 0.20, 0.26, 0.20), (0.1, -0.36, 0.38, 0.2)]): cap(m, (x, -0.04, z), h, r, "ffa040", "bone:b89a78", q.uniform(-0.6, 0.6), i)
    return m
@model
def deep__shroom_tall():
    """Taller than a man. Stands in the Cradle and under the Oak."""
    m = M(3); q = np.random.default_rng(5); cap(m, (0, -0.1, 0), 3.4, 1.7, "ff7ac0", "bone:d8c0b0", 0.25, 1, 1.3); cap(m, (1.5, -0.1, 0.5), 2.0, 0.95, "ff9ad0", "bone:d8c0b0", 0.5, 2, 1.3); cap(m, (-1.0, -0.1, 0.9), 1.3, 0.7, "ff7ac0", "bone:d8c0b0", -0.5, 3, 1.3); m.hit((0.8, 3.4, 0.8), base=True); m.hit((0.5, 2, 0.5), (1.5, 0, 0.5), base=True); return m
@model
def deep__hang():
    """A curtain of rootlets. Hangs from the origin."""
    m = M(4); q = np.random.default_rng(6)
    for i in range(15): x, z = q.uniform(-1.1, 1.1), q.uniform(-0.3, 0.3); L = q.uniform(0.8, 2.9); m.tube("wood:6a4c34:moss=0.5,sway=0.12", [(x, 0.15, z), (x + q.uniform(-0.15, 0.15), -L * 0.35, z + q.uniform(-0.1, 0.1)), (x + q.uniform(-0.25, 0.25), -L * 0.7, z + q.uniform(-0.15, 0.15)), (x + q.uniform(-0.3, 0.3), -L, z)], [q.uniform(0.03, 0.07), 0.03, 0.006], 5, sway=0.0)
    return m
@model
def deep__bones():
    m = M(5); q = np.random.default_rng(7)
    for i in range(16): a = q.random() * TAU; d = q.uniform(0.1, 0.9); p = V3(math.cos(a) * d, 0.05 + 0.12 * (1 - d), math.sin(a) * d); b = q.random() * TAU; l = q.uniform(0.15, 0.34); e = V3(math.cos(b) * l, q.uniform(-0.03, 0.05), math.sin(b) * l); m.tube("bone:cfc0a0", [p - e, p, p + e], [0.030, 0.016, 0.030], 6); m.rock("bone:cfc0a0", (0.07, 0.05, 0.06), p + e, seed=i, n=4, facet=False)
    for i in range(2): x = (-0.25, 0.4)[i]; m.push((x, 0.12, 0.1 * i), (10, 40 - 130 * i, 8)); m.rock("bone:d8caa8", (0.17, 0.19, 0.22), (0, 0, 0), seed=3 + i, n=8, lump=0.10, facet=False); m.box("bone:d0c09c", (0.10, 0.07, 0.10), (0, -0.10, 0.06), bevel=0.02); [m.lathe("stone:1a1410", [(0, 0.012), (0.028, 0.008), (0.03, 0)], (s * 0.042, 0.0, 0.105), (80, 0, 0), n=8) for s in (-1, 1)]; m.pop()
    return m
@model
def deep__stones():
    m = M(6); rubble(m, ["stone:7a6a5a", "stone:6a5c4e", "stone:857462"], 16, (1.6, 1.3), size=0.55, seed=4); return m
@model
def deep__cocoon():
    """Somebody the spiders were saving."""
    m = M(7); m.lathe("linen:dcd6c8", [(0.02, 0.1), (0.16, 0.16), (0.30, 0.5), (0.32, 0.95), (0.24, 1.45), (0.13, 1.75), (0.03, 2.0)], n=14, wob=0.06); q = np.random.default_rng(8)
    for i in range(16): a = i * TAU / 16; m.tube("silk:f0ece0", [(math.cos(a) * 0.3, 0.3 + 0.08 * i, math.sin(a) * 0.3), (math.cos(a + 0.6) * 0.34, 0.5 + 0.08 * i, math.sin(a + 0.6) * 0.34), (math.cos(a + 1.3) * 0.28, 0.6 + 0.08 * i, math.sin(a + 1.3) * 0.28)], 0.012, 4)
    for i in range(6): a = i * TAU / 6; m.tube("silk:f0ece0", [(0.02 * math.cos(a), 1.95, 0.02 * math.sin(a)), (math.cos(a) * 0.5, 2.8, math.sin(a) * 0.5), (math.cos(a) * 1.3, 3.7, math.sin(a) * 1.3)], 0.010, 4)
    m.hit((0.6, 1.9, 0.6), base=True); return m

@model
def deep__coffin():
    m = M(8); S = "stone:9a948a:moss=0.5"; m.stone(S, (1.0, 0.75, 2.3), (0, 0.375, 0), None, 0.02, 5, round_=0.15); m.push((0.10, 0.80, 0.05), (0, 5, 1.5)); m.stone(S, (1.12, 0.16, 2.42), (0, 0, 0), None, 0.02, 5, round_=0.3); m.box("stone:b4aca0:moss=0.2", (0.10, 0.05, 1.5), (0, 0.09, 0), bevel=0.02); m.box("stone:b4aca0:moss=0.2", (0.56, 0.05, 0.10), (0, 0.09, -0.35), bevel=0.02); m.pop(); m.hit((1.1, 0.9, 2.4), base=True); return m
@model
def deep__urns():
    m = M(9); q = np.random.default_rng(3)
    for i, (x, z, k) in enumerate([(0, 0, 1.0), (0.42, 0.12, 0.7), (-0.36, 0.18, 0.8), (0.12, 0.42, 0.55)]): m.push((x, 0, z), (0, i * 50, 0), k); m.lathe(["stone:a8724a:moss=0.2", "stone:8a6a52:moss=0.2", "stone:b88a60:moss=0.2"][i % 3], [(0.12, 0), (0.16, 0.03), (0.27, 0.28), (0.24, 0.46), (0.13, 0.58), (0.12, 0.64), (0.17, 0.69), (0.14, 0.69), (0.09, 0.6)], n=18, wob=0.02); m.tube("stone:5a4032", [(math.cos(a) * 0.268, 0.33 + 0.02 * math.sin(a * 6), math.sin(a) * 0.268) for a in np.linspace(0, TAU, 25)], 0.010, 4, caps=False); m.pop()
    m.hit((1.0, 0.6, 0.7), base=True); return m
@model
def deep__trilith():
    """Two old stones and a third across them."""
    m = M(10); S = "stone:8f8a80:moss=0.6"; m.stone(S, (0.85, 3.3, 0.75), (-1.75, 1.5, 0), (0, 4, 2), 0.05, 6, round_=0.35); m.stone(S, (0.80, 3.2, 0.8), (1.75, 1.45, 0), (0, -6, -2), 0.05, 6, round_=0.35); m.stone(S, (4.9, 0.8, 0.95), (0, 3.35, 0), (0, 0, 1.2), 0.05, 7, round_=0.35); [m.hit((0.85, 3.2, 0.8), (x, 0, 0), base=True) for x in (-1.75, 1.75)]; m.hit((4.9, 0.8, 0.9), (0, 3.0, 0), base=True)
    for i in range(5): a = np.linspace(0, TAU * 1.8, 26); x = -1.4 + i * 0.7; m.tube("stone:cfc8b8", [(x + math.cos(t) * 0.02 * t, 3.35 + math.sin(t) * 0.02 * t, 0.46) for t in a], 0.014, 4) if i % 2 == 0 else None
    return m
@model
def deep__slab():
    """A sealing stone, cut with a lantern."""
    m = M(11); m.stone("stone:9c968a:moss=0.4", (3.4, 3.7, 0.55), (0, 1.75, 0), None, 0.03, 7, round_=0.2); g = "glow:ffb048:glow=0.9"; m.tube(g, [(0.42 * math.sin(a), 1.9 + 0.55 * math.cos(a), 0.29) for a in np.linspace(0, TAU, 29)], 0.025, 5, caps=False); m.tube(g, [(0, 2.45, 0.29), (0, 2.75, 0.29)], 0.022, 5); m.tube(g, [(-0.2, 1.72, 0.29), (0, 2.18, 0.29), (0.2, 1.72, 0.29), (-0.2, 1.72, 0.29)], 0.022, 5); m.hit((3.4, 3.7, 0.55), base=True); return m
@model
def deep__cairn():
    m = M(12); r = np.random.default_rng(5); y = 0.0
    for i in range(7): k = 0.62 - i * 0.075; m.stone(["stone:8a8478:moss=0.6", "stone:98907f:moss=0.5"][i % 2], (k * 1.3, 0.24, k * 1.1), (r.uniform(-0.04, 0.04), y + 0.11, r.uniform(-0.04, 0.04)), (r.uniform(-4, 4), r.random() * 360, r.uniform(-4, 4)), 0.05, 4, round_=0.6); y += 0.21
    m.hit((0.7, 1.4, 0.7), base=True); return m
@model
def deep__bier():
    """Where he was put, and where he got up from."""
    m = M(13); [m.stone("stone:8f8a80:moss=0.3", (3.0 - i * 0.5, 0.3, 4.0 - i * 0.5), (0, 0.15 + i * 0.28, 0), None, 0.03, 6, round_=0.2) for i in range(3)]; m.sheet("wool:5a2a2a", lambda u, v: np.stack([(u - 0.5) * 1.5, 0.92 + 0.02 * np.sin(u * 12 + v * 7) - 0.5 * np.maximum(np.abs(u - 0.5) * 2 - 0.75, 0), (v - 0.5) * 2.9], -1), 16, 16, 0.02); r = np.random.default_rng(4)
    for i in range(30): a = r.random() * TAU; d = r.uniform(0.9, 1.9); m.lathe("gold:d8a440", [(0, 0.012), (0.03, 0.012), (0.03, 0)], (math.cos(a) * d, 0.34 if d < 1.4 else 0.02, math.sin(a) * d * 1.2), (r.uniform(-20, 20), 0, r.uniform(-20, 20)), n=8)
    [m.lathe("bone:efe4c8", [(0.05, 0), (0.05, h), (0, h + 0.01)], (x, 0.62, z), n=8) for x, z, h in ((-1.0, 1.5, 0.24), (1.0, 1.5, 0.15), (-1.0, -1.5, 0.10), (1.0, -1.5, 0.30))]; m.hit((3.0, 0.9, 4.0), base=True); return m

# ---- the Cradle
def petal(m, mat, L, W, bend, yaw, at=(0, 0, 0), cup=0.35, lift=0.0, vein=None, tip=0.25):
    """One big petal growing from at, leaning outwards by bend degrees at its tip."""
    m.push(at, (0, yaw, 0)); b = math.radians(bend)
    def f(u, v): t = v * b + lift; w = W * np.sin(np.clip(v * 0.94 + 0.06, 0, 1) * math.pi) ** 0.6 * (1 - tip * v); x = (u - 0.5) * w; r = v * L; return np.stack([x, np.sin(math.pi / 2 - t * 0.9) * r + cup * L * 0.3 * ((u - 0.5) * 2) ** 2 * np.cos(t), np.cos(math.pi / 2 - t * 0.9) * r - cup * L * 0.25 * ((u - 0.5) * 2) ** 2 * np.sin(v * math.pi) + 0.03 * L * np.sin(u * 9 + v * 5) * v], -1)
    nu, nv = (12, 14) if L > 2.4 else (8, 9) if L > 0.9 else (4, 5)
    m.sheet(mat, f, nu, nv, 0.03 * L / 4, 0.5, lambda u, v: v * 0.25)
    if vein: [m.tube(vein, f(np.full(9, 0.5 + q), np.linspace(0.04, 0.9, 9)) + [0, 0.012, 0.02], [0.02 * L / 4, 0.005], 4, caps=False) for q in (-0.22, 0, 0.22)]
    return m.pop()
@model
def great__cradle_flower():
    """The bloom she sleeps in. Faces +z, open."""
    m = M(41); r = np.random.default_rng(3)
    for i in range(9): petal(m, "leaf:c83a78:rough=0.4,glow=0.10", 8.4, 4.6, 78, i * 40 + 12, (0, 0.5, 0), 0.4, 0.55, "leaf:f07ab0:glow=0.25")
    for i in range(7): petal(m, "leaf:e8609a:rough=0.4,glow=0.14", 6.6, 3.6, 44, i * 51 + 5, (0, 0.8, 0), 0.5, 0.35, "leaf:ffa8cc:glow=0.3")
    for i in range(6):
        if i == 0: continue
        petal(m, "leaf:f490b8:rough=0.4,glow=0.18", 5.0, 2.8, 16, i * 60, (0, 1.0, 0), 0.6, 0.2, "leaf:ffd0e0:glow=0.35")
    m.lathe("leaf:6a8a34", [(3.2, -0.4), (2.8, 0.2), (1.6, 0.9), (0.9, 1.1), (0, 1.1)], n=22, wob=0.06)
    for i in range(40): a = r.random() * TAU; d = r.uniform(0.2, 1.4); h = r.uniform(1.2, 2.6); m.tube("leaf:f0d070:glow=0.2", curve([(math.cos(a) * d, 1.0, math.sin(a) * d), (math.cos(a) * d * 1.2, 1.0 + h * 0.6, math.sin(a) * d * 1.2), (math.cos(a) * d * 1.7, 1.0 + h, math.sin(a) * d * 1.7)], 6), 0.03, 5); m.rock("glow:ffd860:glow=1.6", (0.16, 0.10, 0.16), (math.cos(a) * d * 1.7, 1.0 + h, math.sin(a) * d * 1.7), seed=i, n=4)
    m.hit((3.4, 1.4, 3.4), base=True); return m
@model
def deep__pod():
    """Something that should have hatched and been done with: a bud as tall as a man, split down one side, with the light still on."""
    m = M(42); r = np.random.default_rng(4); m.lathe("glow:ffa8cc:glow=0.55,pulse=0.5", [(0.05, 0.35), (0.40, 0.6), (0.52, 1.05), (0.42, 1.6), (0.16, 2.0), (0, 2.1)], n=18, wob=0.05)
    for i in range(5):
        a0 = i * 72 + 36 + 20
        def husk(u, v, a0=a0, i=i):
            y = 0.10 + 2.25 * v; p = np.interp(v, [0, 0.12, 0.38, 0.65, 0.88, 1.0], [0.20, 0.52, 0.74, 0.60, 0.26, 0.05]); w = 40 * np.interp(v, [0, 0.2, 0.7, 1.0], [1.0, 0.98, 0.78, 0.2]); a = np.radians(a0 + (u - 0.5) * 2 * w); k = p * (1 + 0.10 * np.sin(u * math.pi) + 0.015 * np.sin(u * 40)) + 0.16 * np.clip(v - 0.72, 0, 1) * (1 + i % 2); return np.stack([np.cos(a) * k, y + 0.05 * np.sin(u * math.pi), np.sin(a) * k], -1)
        m.sheet("leaf:%s:sway=0,scale=0.6,bumpy=0.8" % ["7c9444", "8aa04c", "6e8840"][i % 3], husk, 12, 16, 0.03, tone=0.45, crease=80)
    [petal(m, "leaf:5c7434:sway=0", 1.25, 0.62, 78, i * 51 + 10, (0, 0.02, 0), 0.35, 0.22) for i in range(7)]
    for i in range(6): a = i * TAU / 6 + 0.3; k = r.uniform(0.8, 1.25); m.tube("leaf:8a9c50:sway=0.1", curve([(math.cos(a) * 0.08, 2.2, math.sin(a) * 0.08), (math.cos(a) * 0.35 * k, 2.8, math.sin(a) * 0.35 * k), (math.cos(a + 0.4) * 0.75 * k, 3.05 * k, math.sin(a + 0.4) * 0.75 * k), (math.cos(a + 0.7) * 0.95 * k, 2.75 * k, math.sin(a + 0.7) * 0.95 * k)], 12), [0.045, 0.012], 5); m.rock("glow:ffd8a0:glow=1.2", (0.07,) * 3, (math.cos(a + 0.7) * 0.95 * k, 2.72 * k, math.sin(a + 0.7) * 0.95 * k), seed=i, n=3, facet=False)
    m.hit((1.2, 2.0, 1.2), base=True); return m

@model
def deep__vines():
    """A tangle that climbs a wall. Hangs from the origin, five metres tall."""
    m = M(43); r = np.random.default_rng(6)
    for i in range(9):
        x = r.uniform(-1.6, 1.6); P = curve([(x, 0.2, 0), (x + r.uniform(-0.5, 0.5), -1.6, r.uniform(0.05, 0.3)), (x + r.uniform(-0.6, 0.6), -3.2, r.uniform(0.05, 0.3)), (x + r.uniform(-0.6, 0.6), -r.uniform(4, 5.4), 0.1)], 16); m.tube("leaf:5a7a34:sway=0.05", P, [0.07, 0.03], 5)
        for j in range(2, 16): a = r.random() * 360; q = P[j]; m.push(q, (r.uniform(-30, 60), a, r.uniform(-30, 30))); k = r.uniform(0.18, 0.36); m.add("leaf:%s" % ["6f9c36", "86b244", "5a8230"][r.integers(3)], [(0, 0, 0), (k * 0.45, k * 0.1, k * 0.5), (0, 0, k * 1.25), (-k * 0.45, k * 0.1, k * 0.5)], [[0, 1, 2, 3], [3, 2, 1, 0]], sway=0.2, tone=r.uniform(0.3, 0.7)); m.pop()
        if i % 2 == 0: q = P[r.integers(5, 14)]; [petal(m, "leaf:f08ab8:glow=0.2", 0.30, 0.18, 60, a, q, 0.3, 0.4) for a in range(0, 360, 72)]
    return m
@model
def deep__root_arch():
    m = M(44); [m.tube("wood:7a7048:bumpy=1.4,moss=0.9,scale=0.4", curve([(s * 3.4, -0.6, dz), (s * 3.0, 2.0, dz * 0.6), (s * 1.6, 4.4, -dz * 0.4), (0, 5.2 + d, dz * 0.3)], 18), [0.62 - 0.1 * i, 0.42 - 0.08 * i, 0.30], 10, wob=0.2, seed=i) for i, (dz, d) in enumerate(((0, 0), (0.7, 0.35), (-0.6, -0.3))) for s in (-1, 1)]; [petal(m, "leaf:f08ab8:glow=0.25", 0.55, 0.34, 62, a, (x, y, 0.5), 0.3, 0.4) for x, y in ((-1.9, 4.0), (0.4, 5.2), (2.5, 3.0)) for a in range(0, 360, 60)]; [m.hit((0.9, 4, 1.2), (s * 3.1, 0, 0), base=True) for s in (-1, 1)]; return m

if __name__ == "__main__":
    t = 0
    for k, f in ALL.items():
        if len(sys.argv) > 1 and not any(a in k for a in sys.argv[1:]): continue
        t += save(k, f())
    print("total", t)
