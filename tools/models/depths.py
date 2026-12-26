"""Small things that live under the ground: glowing caps, hanging roots, webs, bones.
Usage: depths.py [name ...]"""
import sys
from build import *
ALL = {}
def model(f): ALL[f.__name__.replace("__", "/")] = f; return f

def cap(m, at, h, r, col, stem="bone:cfc4a8", lean=0.0, seed=0, glow=2.2):
    q = np.random.default_rng(seed); top = V3(at[0] + lean * h * 0.4, at[1] + h, at[2] + q.uniform(-0.1, 0.1) * h); m.tube(stem, curve([at, (V3(*at) + top) / 2 + V3(lean * h * -0.12, 0, 0), top], 7), [r * 0.20, r * 0.13, r * 0.16], 8, wob=0.15, seed=seed); m.push(top, (q.uniform(-10, 10), q.random() * 360, -lean * 28)); m.lathe("glow:%s:glow=%s" % (col, glow * 0.45), [(0, r * 0.52), (r * 0.42, r * 0.46), (r * 0.80, r * 0.22), (r, -r * 0.06), (r * 0.93, -r * 0.10)], n=16, wob=0.05, tone=0.6); m.lathe("glow:%s:glow=%s" % (col, glow), [(r * 0.93, -r * 0.10), (r * 0.5, r * 0.04), (r * 0.12, r * 0.02)], n=16, tone=0.8)
    for i in range(9): a = q.random() * TAU; d = q.uniform(0.25, 0.8) * r; m.rock("bone:f4ecd0:glow=0.3", (r * 0.13,) * 3, (math.cos(a) * d, r * (0.52 - 0.62 * (d / r) ** 2.2), math.sin(a) * d), seed=i, n=3, facet=False)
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

if __name__ == "__main__":
    t = 0
    for k, f in ALL.items():
        if len(sys.argv) > 1 and not any(a in k for a in sys.argv[1:]): continue
        t += save(k, f())
    print("total", t)
