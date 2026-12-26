"""The Evergold: the Queen's palace, its gate, and a garden where one afternoon has been kept for three hundred and eleven years.
Usage: gold.py [name ...]"""
import sys
from build import *
from carve import *
from halls import SUN, gothic, pane, leaf, pane_poly, wallface, Hole
from great import leaves
import statue
ALL = {}
def model(f): ALL[f.__name__.replace("__", "/", 1)] = f; return f
WL, TR, DK, BRK = "stone:dcb684:moss=0,bumpy=0.45,rough=0.62", "gold:e8b24a:bumpy=0.3", "stone:7e3524:moss=0,bumpy=0.4", "gold:b98434:bumpy=1.1,rough=0.42"
PAV = "stone:e8d0a0:moss=0,bumpy=0.3"; MAR = "stone:efe4cc:moss=0,bumpy=0.2,rough=0.45"; VEL = "velvet:8e2a22"; HEDGE = "leaf:9a7226:sway=0,bumpy=1.8,scale=1.6"
TILE = ["stone:b2452a:moss=0,bumpy=0.5", "stone:c86430:moss=0,bumpy=0.5", "stone:93321f:moss=0,bumpy=0.5", "stone:d8883a:moss=0,bumpy=0.5"]
AUT = dict(SUN, wall=WL, web=WL, trim=TR, rib=TR, dark=DK, glow="glow:ffb850:glow=%s", lead="gold:a87830", frame=TR, k=0.62, lit=1.35)

def trunk(m, at, h, r=0.5, seed=1, n=6, spread=2.6, arms=7, twist=1.6, mat=BRK, flat=False):
    """A gilded tree used as a column: strands winding round one another, opening into branches at the top. flat: branches only sideways, against a wall."""
    q = np.random.default_rng(seed); m.push(at)
    for i in range(n):
        a = i * TAU / n; P = []
        for t in np.linspace(0, 1, 14): b = a + t * twist; R = r * (1.9 - 5 * t if t < 0.14 else 0.92 + 0.25 * abs(t - 0.5)) if t < 0.2 else r * (0.86 + 0.3 * (t - 0.5) ** 2); P.append((math.cos(b) * R, -0.1 + t * h, math.sin(b) * R))
        b = a + twist; c, s = math.cos(b), math.sin(b) * (0.25 if flat else 1); P += [(c * r * 1.6, h + 0.5, s * r * 1.6), (c * spread * 0.55, h + spread * 0.42, s * spread * 0.55), (c * spread, h + spread * 0.62, s * spread)]
        m.tube(mat, curve(P, 26), [r * 0.62, r * 0.5, r * 0.46, r * 0.42, r * 0.34, r * 0.10], 7, wob=0.10, seed=seed * 9 + i)
    for i in range(arms): a = q.random() * TAU; d = q.uniform(0.35, 0.8) * spread; p = V3(math.cos(a) * d, h + d * 0.6, math.sin(a) * d * (0.25 if flat else 1)); e = p + V3(math.cos(a + 0.5) * spread * 0.4, spread * 0.24, math.sin(a + 0.5) * spread * (0.1 if flat else 0.4)); m.tube(mat, [p, (p + e) / 2 + [0, 0.12, 0], e], [r * 0.15, r * 0.04], 5)
    return m.pop()
def leafy(m, at, k, seed): q = np.random.default_rng(seed); return [V3(*at) + V3(*q.uniform(-1, 1, 3)) * k for _ in range(1)]
def finial(m, at, k=1.0, mat=TR):
    """A gold leaf-bud on a stalk."""
    m.push(at, None, k); m.lathe(mat, [(0.16, 0), (0.24, 0.12), (0.10, 0.3), (0.08, 0.7), (0.20, 0.86), (0.06, 1.0)], n=10); [m.sheet(mat, lambda u, v, a=a: np.stack([math.sin(a) * (0.30 * np.sin(u * math.pi) ** 0.8 * 0.9 + 0.02) + math.cos(a) * (v - 0.5) * 0.44 * np.sin(np.clip(u, 0.02, 0.98) * math.pi) ** 0.8, 0.95 + u * 1.5, math.cos(a) * (0.30 * np.sin(u * math.pi) ** 0.8 * 0.9 + 0.02) - math.sin(a) * (v - 0.5) * 0.44 * np.sin(np.clip(u, 0.02, 0.98) * math.pi) ** 0.8], -1), 7, 4, 0.02, 0.6) for a in np.arange(5) * TAU / 5]; return m.pop()
def spire(m, at, r, h, n=8, seed=1):
    m.push(at); cone_roof(m, TILE, r, h, (0, 0, 0), 0.3, max(8, int(h / 0.75)), seed, sw=0.5); [m.tube(TR, [(math.sin(a) * r * (1 - t) * 1.04, h * t, math.cos(a) * r * (1 - t) * 1.04) for t in np.linspace(0, 1, 6)], [0.12, 0.05], 5) for a in np.arange(n) * TAU / n]; finial(m, (0, h - 0.3, 0), 1.0 + r * 0.16); return m.pop()
def tower(m, at, r, h, floors=4, n=8, top=10.0, seed=1, hit=True):
    m.push(at); q = np.random.default_rng(seed); ch = 2 * r * math.sin(math.pi / n); ap = r * math.cos(math.pi / n); fh = h / floors
    for i in range(n):
        a = i * TAU / n; m.push((0, 0, 0), (0, math.degrees(a), 0)); m.box(WL, (ch, h, 0.5), (0, h / 2, ap - 0.25), bevel=0.03, tone=q.uniform(0.35, 0.65))
        for k in range(floors):
            y = k * fh; m.box(TR if k else PAV, (ch + 0.12, 0.24, 0.22), (0, y + 0.12, ap + 0.04), bevel=0.04)
            if (i + k) % 2 == 0: w = ch * 0.44; P = pane_poly(w, fh * 0.42, fh * 0.64, 0.62); m.prism("glow:ffb850:glow=1.5", P, 0.05, (0, y + fh * 0.2, ap + 0.01), bevel=0.01); m.tube(TR, [(x, yy + y + fh * 0.2, ap + 0.04) for x, yy in P[1:] + [P[0]]], 0.09, 5); m.box(PAV, (w + 0.4, 0.14, 0.24), (0, y + fh * 0.18, ap + 0.08), bevel=0.03); m.box("gold:a87830", (0.05, fh * 0.5, 0.05), (0, y + fh * 0.45, ap + 0.05), bevel=0.01)
        m.pop(); b = a + math.pi / n; m.tube(BRK, [(math.sin(b) * r + 0.05 * math.sin(t * 9), h * t, math.cos(b) * r + 0.05 * math.cos(t * 9)) for t in np.linspace(0, 1, 9)], [0.30, 0.20, 0.17], 7, wob=0.10, seed=i)
        m.tube(BRK, curve([(math.sin(b) * r, h * 0.86, math.cos(b) * r), (math.sin(b) * r * 1.10, h * 0.95, math.cos(b) * r * 1.10), (math.sin(b) * r * 1.24, h + 0.05, math.cos(b) * r * 1.24)], 7), [0.16, 0.07], 5)
    m.lathe(PAV, [(r, h - 0.6), (r * 1.20, h - 0.05), (r * 1.20, h + 0.16), (r * 1.08, h + 0.16)], n=n * 2, crease=30); m.lathe(TR, [(r * 1.22, h - 0.02), (r * 1.25, h + 0.05), (r * 1.22, h + 0.12)], n=n * 2, crease=30)
    for i in range(n * 2): a = (i + 0.5) * TAU / (n * 2); m.push((math.sin(a) * r * 1.13, h + 0.12, math.cos(a) * r * 1.13), (0, math.degrees(a), 0)); m.prism(TR, [(-r * 0.15, 0), (r * 0.15, 0), (r * 0.10, 0.62), (0, 1.05), (-r * 0.10, 0.62)], 0.14, bevel=0.02); m.pop()
    spire(m, (0, h + 0.15, 0), r * 0.98, top, n, seed); (m.hit((r * 1.8, h, r * 1.8), base=True) if hit else None); return m.pop()
def window(m, w, sp, top, at, lit=1.4, n=2):
    """A tall pointed window, amber behind gold branches that fork instead of running straight."""
    m.push(at); P = pane_poly(w, sp, top, 0.62); m.prism("glow:ffb850:glow=%s" % lit, P, 0.05, (0, 0, 0), bevel=0.01); m.tube(TR, [(x, y, 0.06) for x, y in P[1:] + [P[0], P[1]]], 0.13, 6); m.box(PAV, (w + 0.7, 0.24, 0.5), (0, -0.12, 0.1), bevel=0.04)
    for s in (-1, 0, 1): x = s * w * 0.22; m.tube(BRK, curve([(x * 0.7, 0, 0.07), (x, sp * 0.5, 0.07), (x * 1.3, sp, 0.07), (x * 1.0, top * 0.93 - abs(s) * w * 0.28, 0.07)], 10), [0.075, 0.03], 5); m.tube(BRK, curve([(x, sp * 0.62, 0.07), (x + w * 0.10, sp * 0.86, 0.07), (x + w * 0.20 * (1 if s <= 0 else 0.4), sp * 1.02, 0.07)], 7), [0.04, 0.015], 5)
    m.box("gold:a87830", (w, 0.06, 0.06), (0, sp * 0.36, 0.05), bevel=0.01); return m.pop()

@model
def great__gold_palace():
    """The palace of the Queen of Autumn, built round the first tree that ever turned. 112 m across. The door (4.6 m wide) stands at z = 11.2, facing +z, sill at y = 2.4; steps down to z = 20.5."""
    m = M(3); m.ao_min = 0.62; Y = 2.4; H0 = 19.0
    m.box(PAV, (112, Y, 34), (0, Y / 2, -6.0), bevel=0.12); m.hit((112, Y, 34), (0, 0, -6.0), base=True); m.box(TR, (112.3, 0.22, 34.3), (0, Y - 0.16, -6.0), bevel=0.03); stairs(m, PAV, 24.0, 14, (0, 0, 17.2), 0, Y / 14, 0.46)
    for s in (-1, 1): m.box(PAV, (2.2, 3.2, 7.4), (s * 13.2, 1.6, 14.2), bevel=0.12); m.hit((2.2, 3.2, 7.4), (s * 13.2, 0, 14.2), base=True); m.lathe(PAV, [(0.5, 3.2), (0.42, 3.5), (0.9, 4.1), (1.0, 4.5), (0.84, 4.5), (0.3, 4.2), (0, 4.2)], (s * 13.2, 0, 16.4), n=18); trunk(m, (s * 13.2, 4.2, 16.4), 1.2, 0.18, 20 + s, 4, 0.9, 4)
    m.push((0, Y, 0))
    # the middle: a gable with the Wheel of the Year in it, over a door like a parting in branches
    m.push((0, 0, 10), (0, 90, 0)); wallface(m, AUT, 26.0, lambda z: H0 + 12.5 * (1 - abs(z) / 13.0), Hole(6.0, 0, 5.6, 10.2, 0.62), 0.0, 1.8, 30); m.pop(); m.hit((10, H0, 2), (-8.0, 0, 9.1), base=True); m.hit((10, H0, 2), (8.0, 0, 9.1), base=True); m.box(WL, (25.6, H0, 0.5), (0, H0 / 2, 5.0), bevel=0.02)
    for s in (-1, 1): m.tube(TR, [(s * 13.6, H0 - 0.7, 10.6), (0, H0 + 13.1, 10.6)], 0.36, 7); m.box(TILE[0], (17.6, 0.6, 14.0), (s * 6.5, H0 + 6.35, 3.4), (0, 0, -s * 43.9), 0.05); [m.box(TILE[k % 4], (17.4, 0.12, 0.95), (s * 6.62, H0 + 6.70, -3.0 + k * 1.0), (0, 0, -s * 43.9), 0.03) for k in range(14)]
    [finial(m, (s * (13.2 - 2.2 * k), H0 + 0.4 + 2.12 * k, 10.7), 0.62) for s in (-1, 1) for k in range(1, 6)]; finial(m, (0, H0 + 12.9, 10.6), 2.2)
    m.push((0, H0 + 2.6, 10.05)); R = 4.3; m.lathe(PAV, [(R + 0.7, 0), (R + 0.7, 0.4), (R, 0.55), (R, 0)], rot=(90, 0, 0), n=48); m.lathe(TR, [(R + 0.28, 0.45), (R + 0.36, 0.56), (R + 0.10, 0.62)], rot=(90, 0, 0), n=48)
    for i, c in enumerate(("7cc0ff", "ff9cc0", "ffe08a", "ff6a2a")):
        a0 = i * math.pi / 2; P = [(0, 0)] + [(math.sin(a0 + t) * R, math.cos(a0 + t) * R) for t in np.linspace(math.pi / 2, 0, 15)]; m.prism("glow:%s:glow=1.6" % c, P, 0.06, (0, 0, 0.10), bevel=0.005)
    for i in range(12): a = i * TAU / 12; m.tube(BRK, curve([(0, 0, 0.2), (math.sin(a + 0.12) * R * 0.5, math.cos(a + 0.12) * R * 0.5, 0.24), (math.sin(a) * R, math.cos(a) * R, 0.2)], 8), [0.14, 0.07], 5); m.tube(BRK, [(math.sin(a + 0.1) * R * 0.55, math.cos(a + 0.1) * R * 0.55, 0.22), (math.sin(a + 0.26) * R, math.cos(a + 0.26) * R, 0.2)], [0.06, 0.03], 5)
    m.lathe(TR, [(0, 0.5), (0.5, 0.42), (0.72, 0.2), (0.72, 0)], rot=(90, 0, 0), n=20); m.pop()
    for k, (w, z) in enumerate(((6.0, 10.2), (7.3, 10.7), (8.6, 11.2))):
        P = pane_poly(w, 5.6, 10.2 + k * 0.7, 0.62); P = P[2:] + [P[0]]; P = [(w / 2, 0)] + P; m.tube((TR, BRK, TR)[k], [(x, y, z) for x, y in P], (0.24, 0.30, 0.22)[k], 7, wob=0.10 if k == 1 else 0, seed=k)
    leaf(m, AUT, 6.0, 5.6, 10.2, (0, 0, 8.9), 0); m.hit((6, 10, 0.5), (0, 0, 8.8), base=True)
    for s in (-1, 1): trunk(m, (s * 6.4, 0, 11.4), 12.0, 0.62, 5 + s, 6, 3.4, 9, flat=True); m.hit((1.6, 12, 1.4), (s * 6.4, 0, 11.4), base=True); m.cloth(VEL, 2.2, 9.0, (s * 9.6, 16.6, 10.35), None, 5, 0.10, cut="swallow", trim="gold:e8b24a", seed=9 + s); window(m, 1.8, 3.2, 5.0, (s * 9.6, 1.6, 10.04))
    for s in (-1, 1): tower(m, (s * 15.6, 0, 7.0), 3.9, 31.0, 5, 8, 17.0, 11 + s)
    # wings: seven tall windows each, a gilded tree between every two, copper-leaf roof with dormers
    for s in (-1, 1):
        for i in range(6):
            x = s * (22.6 + i * 5.4); m.push((x, 0, 5.4), (0, 90, 0)); wallface(m, AUT, 5.4, lambda z: 13.4 + 0 * z, None, 0.0, 0.8, 8); m.pop(); window(m, 2.9, 6.2, 9.4, (x, 1.5, 5.46)); trunk(m, (s * (19.9 + i * 5.4), 0, 6.0), 9.2, 0.36, 40 + i, 5, 2.4, 5, flat=True); m.box(PAV, (5.4, 0.7, 1.4), (x, 13.2, 5.6), bevel=0.05); m.box(TR, (5.44, 0.22, 1.7), (x, 13.62, 5.6), bevel=0.04)
            if i % 2 == 1: m.push((x, 14.6, 4.6)); m.box(WL, (2.2, 2.6, 1.6), (0, 1.0, 0), bevel=0.03); window(m, 1.1, 1.0, 1.9, (0, 0.2, 0.84), 1.6); gable(m, TILE, 2.6, 2.2, 1.9, (0, 2.3, 0), 0, 0.2, seed=i, inside=False); m.pop()
        L = 33.2; cx = s * 36.2; slope(m, TILE, L, 8.6, 8.2, (cx, 21.9, -2.2), 0, None, 0.62, 0.07, 3 + s); m.box(TILE[2], (L, 0.4, 11.6), (cx, 17.4, -6.0), (43, 0, 0), 0.04); m.tube(TR, [(cx - L / 2, 21.95, -2.2), (cx + L / 2, 21.95, -2.2)], 0.22, 6); [finial(m, (cx + (j - 3) * 4.6, 21.9, -2.2), 0.55) for j in range(7)]; m.box(WL, (L, 13.4, 0.6), (cx, 6.7, -11.5), bevel=0.03); m.hit((L, 13, 1.6), (cx, 0, 5.0), base=True)
        tower(m, (s * 54.0, 0, 2.0), 4.8, 20.0, 3, 10, 15.0, 21 + s)
        # balustrade along the terrace
        for k in range(16): x = s * (16.5 + k * 2.5); m.lathe(PAV, [(0.16, 0), (0.09, 0.2), (0.17, 0.5), (0.08, 0.8), (0.14, 0.92)], (x, 0, 10.4), n=9); m.lathe(PAV, [(0.16, 0), (0.09, 0.2), (0.17, 0.5), (0.08, 0.8), (0.14, 0.92)], (x + 1.25 * s, 0, 10.4), n=9)
        m.box(PAV, (40.0, 0.2, 0.42), (s * 35.4, 1.02, 10.4), bevel=0.04); m.box(PAV, (40.0, 0.14, 0.42), (s * 35.4, 0.07, 10.4), bevel=0.03); m.hit((40, 1.1, 0.5), (s * 35.4, 0, 10.4), base=True); [m.box(PAV, (0.9, 1.35, 0.9), (s * (15.4 + j * 10), 0.67, 10.4), bevel=0.05) or finial(m, (s * (15.4 + j * 10), 1.35, 10.4), 0.6) for j in range(5)]
    # the tree the house was built round
    m.push((0, 0, -16)); q = np.random.default_rng(8); tips = []
    for i in range(9): a = i * TAU / 9; m.tube(BRK, curve([(math.cos(a) * 7.5, -2.4, math.sin(a) * 7.5), (math.cos(a + 0.3) * 3.6, 5, math.sin(a + 0.3) * 3.6), (math.cos(a + 0.8) * 2.6, 20, math.sin(a + 0.8) * 2.6), (math.cos(a + 1.3) * 2.4, 34, math.sin(a + 1.3) * 2.4), (math.cos(a + 1.5) * 7.0, 43, math.sin(a + 1.5) * 7.0), (math.cos(a + 1.7) * 17.0, 51 + 3 * (i % 3), math.sin(a + 1.7) * 14.0), (math.cos(a + 1.8) * 25.0, 54 + 5 * (i % 2), math.sin(a + 1.8) * 19.0)], 34), [2.3, 1.9, 1.7, 1.5, 1.1, 0.7, 0.2], 10, wob=0.10, seed=i)
    for i in range(24): a = q.random() * TAU; d = q.uniform(5, 17); p = V3(math.cos(a) * d, 41 + d * 0.62, math.sin(a) * d * 0.8); e = p + V3(math.cos(a + q.uniform(-0.7, 0.7)) * q.uniform(6, 11), q.uniform(3, 11), math.sin(a + q.uniform(-0.7, 0.7)) * q.uniform(5, 9)); m.tube(BRK, curve([p, (p + e) / 2 + [0, 1.4, 0], e], 8), [0.6, 0.12], 6); tips.append(e)
    c = tips + [V3(math.cos(a) * d, 47 + d * 0.30 + q.uniform(-3, 6) + (24 - d) * 0.42, math.sin(a) * d * 0.8) for a, d in zip(q.random(30) * TAU, q.uniform(2, 25, 30))]; leaves(m, "LeavesGold", "TwistedTree_3", [(p, q.uniform(1.3, 2.0)) for p in c], 5, 0.34); m.pop()
    m.pop(); return m
@model
def great__gold_gate():
    """The way in. Eight metres of golden branches, standing open, and two knights who did not get out of the way in time. Passage along z; 44 m across."""
    m = M(5); m.ao_min = 0.62; r = np.random.default_rng(5)
    for s in (-1, 1):
        m.push((s * 6.2, 0, 0)); m.box(PAV, (4.2, 1.4, 4.2), (0, 0.7, 0), bevel=0.10); m.box(WL, (3.4, 11.4, 3.4), (0, 7.0, 0), bevel=0.06, taper=0.94); m.box(PAV, (4.0, 0.6, 4.0), (0, 12.9, 0), bevel=0.08); m.box(TR, (4.2, 0.2, 4.2), (0, 13.25, 0), bevel=0.04); m.hit((4.0, 13, 4.0), base=True)
        [trunk(m, (x * 1.7, 1.4, z * 1.7), 9.6, 0.22, int(3 + x + 2 * z), 4, 1.3, 3) for x in (-1, 1) for z in (-1, 1)]; m.push((0, 13.3, 0)); m.lathe(TR, [(0.5, 0), (0.42, 0.4), (1.1, 1.1), (1.2, 1.5), (1.0, 1.5), (0.3, 1.2), (0, 1.2)], n=20); m.rock("glow:ffb040:glow=5", (0.9, 1.3, 0.9), (0, 2.0, 0), seed=3, n=8, lump=0.3, facet=False); m.pop()
        for z in (-1, 1): m.prism("stone:8a5a3a:moss=0", pane_poly(1.9, 3.0, 4.2, 0.62), 0.1, (0, 1.9, z * 1.70), (0, 0 if z > 0 else 180, 0), 0.01); m.tube(TR, [(x, y + 1.9, z * 1.78) for x, y in pane_poly(2.0, 3.0, 4.3, 0.62)[1:]], 0.09, 5)
        m.push((0, 1.4, 1.95)); m.box(PAV, (1.7, 0.6, 1.0), (0, 0.3, 0.2), bevel=0.04); m.push((0, 0.6, 0.1), None, 1.45); statue.put(m, "knight", 9000, stone=lambda t: MAR if not t.startswith("gold") else TR); m.pop(); m.pop()
        [m.cloth(VEL, 1.5, 5.6, (0, 12.4, z * 1.82), (0, 0 if z > 0 else 180, 0), 4, 0.06, cut="swallow", trim="gold:e8b24a", seed=6) for z in (1, -1)]; m.pop()
        # the leaves of the gate, swung back
        m.push((s * 4.15, 0.12, 0.2), (0, -s * 68, 0)); W = 3.9; d = -s
        m.tube(TR, [(0, 0, 0), (0, 8.4, 0)], 0.11, 8); m.tube(TR, [(d * W, 0, 0), (d * W, 9.6, 0)], 0.09, 8); m.tube(TR, [(0, 0.35, 0), (d * W, 0.35, 0)], 0.08, 7); m.tube(TR, curve([(0, 8.4, 0), (d * W * 0.5, 8.5, 0), (d * W, 9.6, 0)], 10), 0.08, 7); m.tube(TR, [(0, 2.6, 0), (d * W, 2.6, 0)], 0.05, 6)
        for k in range(1, 9): x = d * W * k / 9; m.tube(TR, [(x, 0.35, 0), (x, 2.6, 0)], 0.028, 5); m.prism(TR, [(-0.07, 0), (0.07, 0), (0, 0.3)], 0.03, (x, 2.6, 0), bevel=0.004)
        m.tube(BRK, curve([(d * W * 0.55, 0.4, 0), (d * W * 0.45, 3.4, 0.05), (d * W * 0.58, 6.0, 0), (d * W * 0.50, 8.4, 0)], 18), [0.14, 0.05], 7)
        for k in range(13): y = r.uniform(3.0, 7.6); x0 = d * W * (0.5 + 0.06 * math.sin(y)); x1 = d * W * r.uniform(0.08, 0.94); y1 = min(y + r.uniform(0.5, 1.5), 8.3); m.tube(BRK, curve([(x0, y, 0), ((x0 + x1) / 2, y + 0.2, 0.04), (x1, y1, 0)], 8), [0.05, 0.018], 5); [m.prism(TR, [(-0.10, 0), (0, -0.05), (0.10, 0), (0, 0.32)], 0.02, (x1 + r.uniform(-0.3, 0.3), y1 + r.uniform(-0.4, 0.2), r.uniform(-0.03, 0.03)), (0, 0, r.uniform(-70, 70)), 0.004) for _ in range(4)]
        m.hit((3.9, 8, 0.3), (d * W / 2, 0, 0), base=True); m.pop()
        # wall running away to either side
        m.push((s * 15.1, 0, 0)); m.box(PAV, (14.0, 1.0, 1.7), (0, 0.5, 0), bevel=0.06); m.box(WL, (14.0, 4.6, 1.2), (0, 3.2, 0), bevel=0.04); m.box(PAV, (14.2, 0.4, 1.8), (0, 5.6, 0), bevel=0.05); m.box(TR, (14.2, 0.14, 1.9), (0, 5.86, 0), bevel=0.03)
        for k in range(12): x = -6.4 + k * 1.16; m.tube(TR, [(x, 5.9, 0), (x, 7.7, 0)], 0.045, 6); m.prism(TR, [(-0.13, 0), (0.13, 0), (0, 0.5)], 0.05, (x, 7.6, 0), bevel=0.01)
        m.box(TR, (13.6, 0.08, 0.08), (0, 7.1, 0), bevel=0.01); [trunk(m, (x, 1.0, z * 0.75), 3.0, 0.20, int(8 + x), 4, 1.5, 4, flat=True) for x in (-4.6, 0, 4.6) for z in (-1, 1)]; m.hit((14.2, 6, 1.8), base=True); m.box(WL, (2.2, 7.0, 2.2), (s * 7.4, 3.5, 0), bevel=0.06); m.box(PAV, (2.6, 0.4, 2.6), (s * 7.4, 7.1, 0), bevel=0.05); finial(m, (s * 7.4, 7.3, 0), 1.3); m.hit((2.4, 7, 2.4), (s * 7.4, 0, 0), base=True); m.pop()
    # over the top: two trees leaning together, holding the crown of the year
    for s in (-1, 1): m.tube(BRK, curve([(s * 6.2, 12.0, 0), (s * 5.0, 14.6, 0.1), (s * 3.0, 16.0, 0), (s * 1.1, 16.6, 0)], 14), [0.42, 0.30, 0.16], 8, wob=0.12, seed=4 + s); [m.tube(BRK, curve([(s * x, y, 0), (s * (x - 0.5), y + 1.1, 0.2 * j), (s * (x - 1.3), y + 1.8, 0.5 * j)], 7), [0.12, 0.03], 5) for x, y in ((5.2, 14.3), (3.6, 15.6), (2.2, 16.2)) for j in (-1, 1)]
    leaves(m, "LeavesGold", "TwistedTree_3", [(V3(s * x, y, z), k) for s in (-1, 1) for x, y, z, k in ((5.8, 15.0, 0.4, 0.42), (4.4, 16.3, -0.3, 0.46), (2.9, 17.2, 0.3, 0.40), (6.6, 14.6, -0.6, 0.34))], 7, 0.34)
    m.push((0, 17.0, 0)); m.lathe(TR, [(1.55, -0.12), (1.75, 0), (1.55, 0.12)], rot=(90, 0, 0), n=36); [m.prism("glow:%s:glow=1.8" % c, [(0, 0)] + [(math.sin(i * math.pi / 2 + t) * 1.5, math.cos(i * math.pi / 2 + t) * 1.5) for t in np.linspace(math.pi / 2, 0, 9)], 0.08, bevel=0.01) for i, c in enumerate(("7cc0ff", "ff9cc0", "ffe08a", "ff6a2a"))]; [m.box(TR, (0.10, 3.2, 0.2), (0, 0, 0), (0, 0, a), 0.02) for a in (0, 90)]; m.pop(); return m

# ================================================================ the garden
def hedge(seed, L, H, D, n):
    m = M(seed); q = np.random.default_rng(seed); m.box(HEDGE, (L - 0.08, H - 0.1, D - 0.16), (0, (H - 0.1) / 2, 0), bevel=0.12, jitter=0.02); sp = []
    for y in np.arange(0.4, H, 0.78): sp += [(V3(x + q.uniform(-0.2, 0.2), y + q.uniform(-0.15, 0.15), s * (D / 2 - 0.12)), q.uniform(0.11, 0.16)) for x in np.linspace(-L / 2 + 0.3, L / 2 - 0.3, n) for s in (-1, 1)]
    sp += [(V3(x + q.uniform(-0.2, 0.2), H - 0.1, 0), q.uniform(0.12, 0.17)) for x in np.linspace(-L / 2 + 0.3, L / 2 - 0.3, n)]; leaves(m, "Leaves_NormalTree", "CommonTree_2", sp, seed, 0.17); m.hit((L, H, D), base=True); return m
@model
def gold__hedge(): return hedge(1, 4.0, 1.2, 0.9, 5)
@model
def gold__hedge_tall():
    """Four metres of maze."""
    return hedge(2, 4.0, 3.4, 1.1, 5)
@model
def gold__hedge_arch():
    m = M(3); q = np.random.default_rng(3); sp = []
    for s in (-1, 1): m.box(HEDGE, (1.0, 3.4, 1.0), (s * 1.9, 1.7, 0), bevel=0.12); m.hit((1.1, 3.4, 1.1), (s * 1.9, 0, 0), base=True); sp += [(V3(s * 1.9 + q.uniform(-0.4, 0.4), y, z), q.uniform(0.12, 0.17)) for y in np.arange(0.4, 3.6, 0.7) for z in (-0.4, 0.4)]
    P = [V3(math.cos(a) * 1.9, 3.3 + math.sin(a) * 1.7, 0) for a in np.linspace(0, math.pi, 9)]; m.tube(HEDGE, P, 0.46, 8); sp += [(p + V3(0, 0, z), 0.16) for p in P for z in (-0.35, 0.35)]; leaves(m, "Leaves_NormalTree", "CommonTree_2", sp, 3, 0.32); return m
@model
def gold__topiary_spiral():
    m = M(4); q = np.random.default_rng(4); m.lathe(PAV, [(0.0, 0.0), (0.62, 0.0), (0.62, 0.10), (0.50, 0.14), (0.58, 0.60), (0.68, 0.72), (0.56, 0.74), (0, 0.66)], n=20); t = np.linspace(0, 1, 60); m.tube(HEDGE, np.stack([np.cos(t * 22) * 0.62 * (1 - t) ** 0.8, 0.95 + t * 3.1, np.sin(t * 22) * 0.62 * (1 - t) ** 0.8], 1), [0.30, 0.24, 0.16, 0.06], 8, wob=0.06); m.tube(BRK, [(0, 0.6, 0), (0, 3.6, 0)], [0.09, 0.03], 6)
    leaves(m, "Leaves_NormalTree", "CommonTree_2", [(V3(math.cos(k * 22) * 0.64 * (1 - k) ** 0.8, 0.95 + k * 3.1, math.sin(k * 22) * 0.64 * (1 - k) ** 0.8), 0.075 * (1.4 - k)) for k in np.linspace(0, 0.97, 34)], 4, 0.28); m.hit((1.2, 3, 1.2), base=True); return m
@model
def gold__topiary_ball():
    m = M(5); m.lathe(PAV, [(0.0, 0.0), (0.62, 0.0), (0.62, 0.10), (0.50, 0.14), (0.58, 0.60), (0.68, 0.72), (0.56, 0.74), (0, 0.66)], n=20); m.tube(BRK, [(0, 0.6, 0), (0.03, 2.0, 0), (0, 3.8, 0)], [0.09, 0.07, 0.04], 7); q = np.random.default_rng(5); sp = []
    for y, r in ((1.45, 0.62), (2.62, 0.47), (3.55, 0.32)): m.rock(HEDGE, (r * 1.9, r * 1.9, r * 1.9), (0, y, 0), seed=int(y * 9), n=12, lump=0.04, facet=False); sp += [(V3(0, y, 0) + unit(q.normal(size=3)) * r * 0.92, 0.10 + r * 0.05) for _ in range(int(9 + r * 14))]
    leaves(m, "Leaves_NormalTree", "CommonTree_2", sp, 5, 0.30); m.hit((1.2, 3.6, 1.2), base=True); return m
def topi(seed, name, base, yaw=0, k=1.6):
    """Somebody clipped out of box. Whoever does the clipping has had time to get good at it."""
    m = M(seed); m.box(HEDGE, (1.8 * base, 0.7, 1.8), (0, 0.35, 0), bevel=0.12); q = np.random.default_rng(seed); m.push((0, 0.65, 0), (0, yaw, 0), k); V = []
    for t, (P, F) in statue.person(name, 6000, stone=lambda t: HEDGE).items(): m.add(t, P + unit(P - P.mean(0)) * 0.0, F, crease=80); V = P[q.integers(0, len(P), 130)]
    m.pop(); R = euler(0, yaw, 0) * k; leaves(m, "Leaves_NormalTree", "CommonTree_2", [(p @ R.T + V3(0, 0.65, 0), 0.045) for p in V] + [(V3(x, 0.6, z), 0.13) for x in np.linspace(-0.8 * base, 0.8 * base, 4) for z in (-0.8, 0, 0.8)], seed, 0.16); m.hit((1.7 * base, 3.6, 1.7), base=True); return m
@model
def gold__topiary_lady(): return topi(6, "dance_f", 1.0, 20)
@model
def gold__topiary_gent(): return topi(7, "dance_m", 1.0, -20)
@model
def gold__statue_queen():
    """The Queen and her foundling. The inscription says the year. It has only ever needed the one."""
    m = M(8); m.box(PAV, (3.6, 0.4, 3.0), (0, 0.2, 0), bevel=0.08); m.box(PAV, (3.0, 1.3, 2.4), (0, 1.0, 0), bevel=0.06); m.box(TR, (3.1, 0.12, 2.5), (0, 1.62, 0), bevel=0.03); m.box(TR, (1.5, 0.6, 0.06), (0, 1.0, 1.22), bevel=0.02); q = lambda t: TR if t.startswith(("gold", "amber")) else MAR
    m.push((-0.35, 1.68, -0.1), (0, 14, 0), 1.9); statue.put(m, "queen_offer", 15000, stone=q); m.pop(); m.push((0.95, 1.68, 0.42), (0, -28, 0), 1.75); statue.put(m, "child", 7000, stone=q); m.pop(); m.hit((3.2, 5, 2.6), base=True); return m
@model
def gold__fountain():
    """Three basins and a great deal of water, none of which has landed yet."""
    m = M(9); q = np.random.default_rng(9); wt = "sunglass:ffe2a0:glow=0.5"; m.lathe(PAV, [(5.0, 0), (5.0, 0.5), (4.8, 0.62), (5.05, 0.72), (5.05, 0.92), (4.55, 0.92), (4.5, 0.3), (0, 0.3)], n=48); m.lathe(TR, [(5.06, 0.70), (5.12, 0.76), (5.06, 0.82)], n=48); m.lathe("sunglass:ffcf80:glow=0.3,rough=0.05", [(0, 0.72), (4.52, 0.72)], n=48)
    m.lathe(PAV, [(1.1, 0.3), (0.8, 0.7), (0.55, 1.4), (0.62, 1.9), (2.3, 2.45), (2.45, 2.7), (2.2, 2.7), (0.5, 2.35), (0.36, 3.2), (0.42, 3.6), (1.35, 3.95), (1.42, 4.15), (1.25, 4.15), (0.3, 3.9), (0.2, 4.6)], n=32); m.lathe(TR, [(2.46, 2.62), (2.54, 2.68), (2.46, 2.74)], n=32); m.lathe(TR, [(1.43, 4.08), (1.50, 4.13), (1.43, 4.18)], n=32); finial(m, (0, 4.4, 0), 0.9)
    for n, R, y0, y1, out in ((18, 2.45, 2.68, 0.75, 1.25), (12, 1.42, 4.12, 2.72, 0.55), (8, 0.15, 5.9, 4.2, 0.9)):
        for i in range(n):
            a = i * TAU / n; t = np.linspace(0, 1, 9); x = R + out * t; y = y0 + 0.10 * np.sin(t * math.pi) - (y0 - y1) * t ** 2; cut = q.uniform(0.55, 0.9); K = t <= cut; m.tube(wt, np.stack([np.cos(a) * x[K], y[K], np.sin(a) * x[K]], 1), [0.07, 0.03], 5)
            for k in range(4): s = cut + (1 - cut) * q.random(); p = V3(math.cos(a + q.uniform(-0.06, 0.06)) * (R + out * s), y0 - (y0 - y1) * s * s + q.uniform(0, 0.25), math.sin(a + q.uniform(-0.06, 0.06)) * (R + out * s)); m.rock(wt, (0.09, 0.13, 0.09), p, seed=i + k, n=5, lump=0.05, facet=False)
    for i in range(6): a = i * TAU / 6; m.push((math.cos(a) * 3.6, 0.72, math.sin(a) * 3.6), (0, 90 - math.degrees(a), 0)); m.lathe(wt, [(0.36, 0.0), (0.30, 0.18), (0.40, 0.30)], n=12); m.pop()
    m.hit((9.4, 1.0, 9.4), base=True); m.hit((2, 4, 2), base=True); return m
@model
def gold__balustrade():
    m = M(10); [m.lathe(PAV, [(0.13, 0.12), (0.08, 0.26), (0.15, 0.5), (0.07, 0.76), (0.12, 0.86)], (x, 0, 0), n=10) for x in np.arange(-1.7, 1.71, 0.425)]; m.box(PAV, (4.0, 0.14, 0.36), (0, 0.07, 0), bevel=0.03); m.box(PAV, (4.0, 0.16, 0.38), (0, 0.94, 0), bevel=0.04); [m.box(PAV, (0.44, 1.12, 0.44), (s * 1.98, 0.56, 0), bevel=0.04) for s in (-1, 1)]; m.hit((4.0, 1.05, 0.4), base=True); return m
@model
def gold__pavilion():
    """Tea for twelve under a roof of copper leaves."""
    m = M(11); R = 4.4; m.lathe(PAV, [(5.3, 0), (5.3, 0.18), (5.0, 0.2), (5.0, 0.38), (0, 0.38)], n=32); [trunk(m, (math.sin(a) * R, 0.38, math.cos(a) * R), 2.9, 0.17, i, 4, 1.7, 5) for i, a in enumerate((np.arange(8) + 0.5) * TAU / 8)]; [m.hit((0.5, 3, 0.5), (math.sin(a) * R, 0, math.cos(a) * R), base=True) for a in (np.arange(8) + 0.5) * TAU / 8]
    m.lathe(TR, [(5.0, 4.1), (5.2, 4.2), (5.0, 4.32)], n=32); cone_roof(m, TILE, 4.9, 3.4, (0, 4.2, 0), 0.4, 9, 3, sw=0.42); m.lathe("wood:8a5a34:moss=0", [(4.8, 4.24), (0.2, 7.2)], n=24); finial(m, (0, 7.4, 0), 1.1); [m.cloth(VEL, 1.6, 0.55, (math.sin(a) * 4.95, 4.2, math.cos(a) * 4.95), (0, math.degrees(a), 0), 4, 0.05, cut="swallow", trim="gold:e8b24a", seed=i) for i, a in enumerate(np.arange(16) * TAU / 16)]
    m.lathe("linen:f6ead0:sway=0", [(0, 1.16), (1.25, 1.16), (1.30, 1.10), (1.36, 0.72)], n=30, flute=10); m.lathe(BRK, [(0.5, 0.38), (0.12, 0.6), (0.1, 1.1)], n=10); q = np.random.default_rng(11)
    for i in range(6): a = i * TAU / 6 + 0.3; m.push((math.sin(a) * 0.95, 1.17, math.cos(a) * 0.95)); m.lathe("stone:fbf6ea:moss=0,rough=0.2", [(0.10, 0), (0.11, 0.01), (0.04, 0.02), (0.055, 0.08), (0.05, 0.08), (0.03, 0.03)], n=12); m.pop(); m.push((math.sin(a) * 2.1, 0.38, math.cos(a) * 2.1), (0, math.degrees(a) + 180, 0)); [m.tube(TR, [(x * 0.2, 0, z * 0.2), (x * 0.18, 0.45, z * 0.18)], 0.02, 5) for x in (-1, 1) for z in (-1, 1)]; m.box(VEL, (0.44, 0.08, 0.42), (0, 0.48, 0), bevel=0.03); m.tube(TR, curve([(-0.2, 0.46, -0.2), (-0.22, 1.0, -0.26), (0, 1.18, -0.28), (0.22, 1.0, -0.26), (0.2, 0.46, -0.2)], 14), 0.022, 5); m.pop()
    m.lathe("silver:e4e0d4", [(0, 1.17), (0.12, 1.17), (0.16, 1.28), (0.10, 1.40), (0, 1.44)], n=14); m.hits = [h for h in m.hits]; m.hit((2.4, 1.2, 2.4), base=True); m.hit((9, 0.36, 9), base=True); return m
@model
def gold__swing():
    """A tree with a swing in it. The ropes have been replaced every year, on the same day, for three hundred and eleven years. It is still that day."""
    m = M(12); q = np.random.default_rng(12); tips = []
    for i in range(6): a = i * TAU / 6; m.tube(BRK, curve([(math.cos(a) * 1.5, -0.2, math.sin(a) * 1.3), (math.cos(a) * 0.62, 0.8, math.sin(a) * 0.62), (math.cos(a + 0.6) * 0.42, 3.6, math.sin(a + 0.6) * 0.42), (math.cos(a + 0.9) * 0.9, 5.6, math.sin(a + 0.9) * 0.9), (math.cos(a + 1.0) * 3.0, 7.4 + (i % 3) * 0.5, math.sin(a + 1.0) * 3.0), (math.cos(a + 1.1) * 4.8, 8.4 + (i % 2), math.sin(a + 1.1) * 4.6)], 24), [0.46, 0.40, 0.34, 0.26, 0.14, 0.04], 9, wob=0.12, seed=i); tips.append(V3(math.cos(a + 1.1) * 4.6, 8.6 + (i % 2), math.sin(a + 1.1) * 4.4))
    m.tube(BRK, curve([(0.2, 4.4, 0), (1.6, 5.2, 0.1), (3.4, 5.3, 0), (5.4, 5.1, 0.1), (6.6, 5.5, 0)], 18), [0.34, 0.26, 0.19, 0.12, 0.04], 9, wob=0.12, seed=9); tips += [V3(6.4, 5.9, 0), V3(5.0, 6.0, 0.7), V3(4.0, 6.3, -0.8)]
    m.push((4.0, 5.15, 0), (9, 0, 0)); [m.tube("felt:c8a878:sway=0", [(x, 0.1, 0), (x, -4.45, 0)], 0.022, 6) for x in (-0.32, 0.32)]; m.box("wood:9a5a34:moss=0", (0.84, 0.05, 0.28), (0, -4.46, 0), bevel=0.015)
    for x in (-0.32, 0.32): [m.rock("leaf:%s:sway=0" % ("f8d070", "e86a3a", "fff0d0")[k % 3], (0.09, 0.07, 0.09), (x + math.cos(k * 2.4) * 0.04, -4.2 + k * 0.30, math.sin(k * 2.4) * 0.04), seed=k, n=5) for k in range(14)]
    m.pop(); [m.rock("leather:6a3420", (0.10, 0.09, 0.22), (3.4 + k * 0.17, 0.05, 0.9 + k * 0.05), (0, 20 + k * 25, 0), seed=k, n=7, lump=0.06, facet=False) for k in range(2)]
    c = tips + [V3(math.cos(a) * d, 7.8 + (4.6 - d) * 0.6 + q.uniform(-0.5, 1.4), math.sin(a) * d) for a, d in zip(q.random(18) * TAU, q.uniform(0.6, 4.8, 18))]; leaves(m, "LeavesGold", "TwistedTree_3", [(p, q.uniform(0.40, 0.58)) for p in c], 12, 0.36); m.hit((1.1, 7, 1.1), base=True); return m
@model
def gold__playhouse():
    """A house for one, seven years old. The door is a hundred and twenty centimetres high."""
    m = M(13); W, D, H = 2.8, 2.4, 1.7; wd = "wood:c88a5a:moss=0"; m.box(PAV, (3.4, 0.16, 3.0), (0, 0.08, 0), bevel=0.04)
    for s in (-1, 1): m.box("wood:f0dcb0:moss=0", (0.08, H, D), (s * W / 2, 0.16 + H / 2, 0), bevel=0.02); [m.box(wd, (0.10, H, 0.10), (s * W / 2, 0.16 + H / 2, z), bevel=0.02) for z in (-D / 2, D / 2)]; m.box("wood:f0dcb0:moss=0", ((W - 0.8) / 2, H, 0.08), (s * (0.4 + (W - 0.8) / 4), 0.16 + H / 2, D / 2), bevel=0.02); m.prism("glow:ffc870:glow=1.5", pane_poly(0.46, 0.4, 0.62, 0.0), 0.03, (s * 0.90, 0.72, D / 2 + 0.05), bevel=0.01); m.box(wd, (0.6, 0.06, 0.12), (s * 0.90, 0.68, D / 2 + 0.07), bevel=0.01); [m.box("leaf:c84a3a:sway=0", (0.07, 0.10, 0.07), (s * 0.90 + x, 0.78, D / 2 + 0.10), bevel=0.02) for x in (-0.2, 0, 0.2)]
    m.box("wood:f0dcb0:moss=0", (W, H, 0.08), (0, 0.16 + H / 2, -D / 2), bevel=0.02); m.box("wood:f0dcb0:moss=0", (0.8, H - 1.25, 0.08), (0, 0.16 + 1.25 + (H - 1.25) / 2, D / 2), bevel=0.02); m.push((-0.38, 0.18, D / 2 + 0.02), (0, -58, 0)); m.box("wood:a83a2a:moss=0", (0.76, 1.2, 0.05), (0.38, 0.6, 0), bevel=0.015); m.lathe(TR, [(0.03, 0), (0.05, 0.03), (0, 0.06)], (0.66, 0.6, 0.03), (90, 0, 0), n=8); m.pop()
    gable(m, TILE, W, D, 1.3, (0, 0.16 + H, 0), 0, 0.35, seed=4, sw=0.26); m.box(PAV, (0.3, 0.9, 0.3), (0.8, 2.9, -0.4), bevel=0.03); m.push((0, 1.62, D / 2 + 0.06)); m.lathe("leaf:f0b030:sway=0", [(0, 0.05), (0.10, 0.03), (0.11, 0)], rot=(90, 0, 0), n=12); [m.prism("leaf:f8d060:sway=0", [(-0.05, 0.09), (0.05, 0.09), (0, 0.24)], 0.02, rot=(0, 0, k * 30), bevel=0.004) for k in range(12)]; m.pop()
    # her things, where she left them
    m.push((1.9, 0, 1.9), (0, 30, 0)); m.lathe(wd, [(0, 0.42), (0.36, 0.42), (0.36, 0.38), (0, 0.38)], n=18); m.tube(wd, [(0, 0, 0), (0, 0.4, 0)], 0.05, 7); [m.lathe("stone:fbf6ea:moss=0,rough=0.2", [(0.04, 0.42), (0.045, 0.43), (0.03, 0.49)], (math.cos(k * 1.6) * 0.2, 0, math.sin(k * 1.6) * 0.2), n=9) for k in range(4)]; m.pop()
    m.push((-1.9, 0, 2.0), (0, -24, 0)); [m.tube("wood:a86a3a:moss=0", curve([(x * 0.16, 0.06, -0.42), (x * 0.16, 0.0, 0), (x * 0.16, 0.08, 0.44)], 9), 0.022, 5) for x in (-1, 1)]; [m.tube(wd, [(x * 0.15, 0.04, z), (x * 0.09, 0.36, z * 0.8)], 0.02, 5) for x in (-1, 1) for z in (-0.25, 0.25)]; m.rock("wood:e8c89a:moss=0", (0.24, 0.24, 0.62), (0, 0.44, 0), seed=3, n=9, lump=0.04, facet=False); m.rock("wood:e8c89a:moss=0", (0.13, 0.34, 0.17), (0, 0.64, 0.28), (28, 0, 0), seed=4, n=8, lump=0.04, facet=False); m.rock("wood:e8c89a:moss=0", (0.11, 0.13, 0.26), (0, 0.78, 0.42), (24, 0, 0), seed=5, n=8, lump=0.04, facet=False); m.box(VEL, (0.26, 0.03, 0.22), (0, 0.57, -0.02), bevel=0.01); m.pop()
    m.hit((2.9, 3, 0.2), (0, 0, -D / 2), base=True); [m.hit((0.2, 2.4, D), (s * W / 2, 0, 0), base=True) for s in (-1, 1)]; [m.hit((1.0, 2.4, 0.2), (s * 0.9, 0, D / 2), base=True) for s in (-1, 1)]; return m
@model
def gold__harp():
    m = M(14); m.push((0, 0, 0)); m.tube(TR, curve([(0, 0.12, -0.42), (0, 0.9, -0.05), (0, 1.62, 0.22)], 12), [0.13, 0.10, 0.05], 9); m.tube(TR, curve([(0, 1.62, 0.22), (0, 1.86, 0.0), (0, 1.80, -0.36), (0, 2.02, -0.62), (0, 1.94, -0.76)], 16), [0.05, 0.05, 0.045, 0.02], 8); m.tube(TR, [(0, 0.06, -0.60), (0, 1.96, -0.68)], 0.045, 9); m.lathe(TR, [(0.24, 0), (0.22, 0.10), (0.14, 0.16)], (0, 0, -0.52), n=12)
    for k in range(18): t = (k + 1) / 20; a = V3(0, 0.12, -0.42) * (1 - t) + V3(0, 1.62, 0.22) * t; b = V3(0, 1.80 + 0.10 * math.sin(t * 7), -0.62 + t * 0.80); m.tube("silver:f0ece0", [a, b], 0.004, 3, caps=False)
    finial(m, (0, 1.9, -0.68), 0.16); m.pop(); m.push((0.0, 0, 0.75)); m.lathe(VEL, [(0, 0.50), (0.22, 0.50), (0.24, 0.44), (0, 0.42)], n=16); [m.tube(TR, [(math.cos(a) * 0.12, 0.42, math.sin(a) * 0.12), (math.cos(a) * 0.22, 0, math.sin(a) * 0.22)], 0.018, 5) for a in np.arange(3) * TAU / 3]; m.pop()
    for x, a in ((-1.5, 24), (1.5, -24)): m.push((x, 0, 0.5), (0, a, 0)); m.tube(TR, [(0, 0, 0), (0, 1.05, 0)], 0.018, 6); m.box(TR, (0.5, 0.34, 0.02), (0, 1.2, 0.02), (-20, 0, 0), 0.01); m.box("paper:f4ead0", (0.42, 0.27, 0.01), (0, 1.21, 0.045), (-20, 0, 0), 0.003); [m.tube(TR, [(0, 0.1, 0), (math.cos(q) * 0.24, 0, math.sin(q) * 0.24)], 0.014, 5) for q in np.arange(3) * TAU / 3]; m.pop()
    m.hit((0.8, 1.9, 1.2), base=True); return m
@model
def gold__cake():
    """Her birthday cake. Seven tiers, seven candles, still burning, still waiting for somebody to blow."""
    m = M(15); m.lathe("linen:f6ead0:sway=0", [(0, 0.80), (1.35, 0.80), (1.40, 0.74), (1.52, 0.06)], n=36, flute=12); m.lathe(TR, [(0, 0.86), (1.05, 0.86), (1.08, 0.82), (0, 0.80)], n=30); y = 0.86; ic = ("stone:fff2dc:moss=0,bumpy=0.1,rough=0.5", "stone:f8c8a0:moss=0,bumpy=0.1,rough=0.5")
    for i in range(7):
        r, h = 0.92 - 0.125 * i, 0.30 - 0.012 * i; m.lathe(ic[i % 2], [(0, y + h), (r - 0.03, y + h), (r, y + h - 0.03), (r, y), (0, y)], n=32); n = int(r * 26); [m.rock("stone:fffaf0:moss=0,rough=0.4", (0.06, 0.05, 0.06), (math.cos(a) * r, y + 0.02, math.sin(a) * r), seed=k, n=4) for k, a in enumerate(np.arange(n) * TAU / n)]; m.tube("leaf:%s:sway=0" % ("d8562a", "e8a030")[i % 2], [(math.cos(a) * (r + 0.012), y + h * 0.72 - 0.07 * abs(math.sin(a * (8 - i))), math.sin(a) * (r + 0.012)) for a in np.linspace(0, TAU, 90)], 0.016, 4, caps=False)
        for k in range(3): a = i * 1.1 + k * TAU / 3; m.push((math.cos(a) * r * 1.0, y + h * 0.4, math.sin(a) * r), (0, 90 - math.degrees(a), 0)); [m.prism("leaf:%s:sway=0" % ("e8703a", "f0b040", "c23a24")[q % 3], [(-0.035, 0), (0, -0.02), (0.035, 0), (0, 0.10)], 0.012, (0, 0, 0.03), (0, 0, q * 72), 0.003) for q in range(5)]; m.pop()
        y += h
    for k in range(7): a = k * TAU / 7; p = (math.cos(a) * 0.11, y, math.sin(a) * 0.11); m.tube("stone:fff4e0:moss=0", [p, (p[0], y + 0.16, p[2])], 0.012, 6); m.rock("glow:ffd070:glow=7", (0.028, 0.06, 0.028), (p[0], y + 0.20, p[2]), seed=k, n=5, facet=False)
    m.hit((2.6, 0.9, 2.6), base=True); m.hit((1.6, 3, 1.6), base=True); return m
@model
def gold__easel():
    """The portrait, set out on the lawn to catch the light. It has been catching it for some time."""
    m = M(16); [m.tube("wood:8a5a34:moss=0", [(s * 0.62, 0, 0.26), (s * 0.14, 2.3, -0.10)], 0.03, 6) for s in (-1, 1)]; m.tube("wood:8a5a34:moss=0", [(0, 0, -0.75), (0, 2.1, -0.12)], 0.03, 6); m.box("wood:8a5a34:moss=0", (1.5, 0.06, 0.14), (0, 0.72, 0.18), bevel=0.01); m.push((0, 1.35, 0.13), (-9, 0, 0)); W, H = 1.62, 0.92
    [m.box(TR, (W + 0.20, 0.11, 0.09), (0, s * (H / 2 + 0.05), 0), bevel=0.02) for s in (-1, 1)]; [m.box(TR, (0.11, H + 0.2, 0.09), (s * (W / 2 + 0.05), 0, 0), bevel=0.02) for s in (-1, 1)]; m.box("wood:5a3a24:moss=0", (W, H, 0.03), (0, 0, -0.02), bevel=0.004)
    m.add("pic:queen_and_foundling", np.array([[-W / 2, -H / 2, 0.02], [W / 2, -H / 2, 0.02], [W / 2, H / 2, 0.02], [-W / 2, H / 2, 0.02]]), np.array([[0, 1, 2], [0, 2, 3]]), uv=np.array([[0, 1], [1, 1], [1, 0], [0, 0]], float)); m.pop(); m.hit((1.3, 2.0, 0.8), base=True); return m
@model
def gold__calendar():
    """A calendar the height of a man, carved in marble, with three hundred and sixty-five days on it. All of them are the same one."""
    m = M(17); m.box(PAV, (2.4, 0.3, 1.0), (0, 0.15, 0), bevel=0.05); m.prism(MAR, pane_poly(1.9, 2.1, 2.9, 0.4), 0.28, (0, 0.3, 0), bevel=0.03); m.tube(TR, [(x, y + 0.3, 0.16) for x, y in pane_poly(1.9, 2.1, 2.9, 0.4)[1:]], 0.05, 6)
    for i in range(7):
        for j in range(8): m.box("paper:7a4a24", (0.15, 0.012, 0.02), ((i - 3) * 0.235, 0.62 + j * 0.225, 0.15), bevel=0.002); m.box("paper:7a4a24", (0.03, 0.10, 0.02), ((i - 3) * 0.235 - 0.035, 0.70 + j * 0.225, 0.15), bevel=0.003); m.box("paper:7a4a24", (0.03, 0.10, 0.02), ((i - 3) * 0.235 + 0.035, 0.70 + j * 0.225, 0.15), bevel=0.003)
    m.lathe(TR, [(0, 0.05), (0.16, 0.04), (0.18, 0)], (0, 2.72, 0.14), (90, 0, 0), n=20); m.hit((2.0, 3.0, 0.5), base=True); return m
@model
def gold__lamp():
    m = M(18); trunk(m, (0, 0, 0), 2.3, 0.07, 18, 4, 0.55, 3); m.lathe(TR, [(0.24, 0), (0.22, 0.12), (0.10, 0.2)], n=12)
    for s in (-1, 1): m.push((s * 0.42, 2.0, 0)); m.tube(TR, [(0, 0.55, 0), (0, 0.36, 0)], 0.01, 4); m.lathe(TR, [(0, 0.40), (0.13, 0.30), (0.14, 0.27)], n=10); m.lathe("glow:ffc060:glow=5", [(0, 0), (0.08, 0.04), (0.10, 0.15), (0.07, 0.26), (0, 0.28)], n=10); m.lathe(TR, [(0.05, 0.0), (0.07, 0.03), (0, -0.05)], n=8); m.pop()
    m.hit((0.5, 2.6, 0.5), base=True); return m
@model
def gold__bench():
    m = M(19); [m.box(PAV, (0.22, 0.46, 0.5), (s * 0.8, 0.23, 0), bevel=0.04) for s in (-1, 1)]; m.box(PAV, (2.1, 0.12, 0.56), (0, 0.5, 0), bevel=0.04); m.tube(BRK, curve([(-1.0, 0.5, -0.24), (-0.95, 1.0, -0.32), (-0.4, 0.92, -0.32), (0, 1.12, -0.33), (0.4, 0.92, -0.32), (0.95, 1.0, -0.32), (1.0, 0.5, -0.24)], 26), 0.035, 6); [m.tube(BRK, curve([(x, 0.55, -0.25), (x * 0.8 + 0.08, 0.8, -0.31), (x * 0.9, 0.96, -0.32)], 6), 0.018, 5) for x in (-0.7, -0.35, 0, 0.35, 0.7)]; m.hit((2.1, 0.6, 0.6), base=True); return m
@model
def gold__table():
    """A garden table laid for four, and a sunshade."""
    m = M(20); m.tube(TR, [(0, 0, 0), (0, 2.7, 0)], 0.03, 7); [m.sheet(("cloth:a8342a", "cloth:f0d89a")[k % 2], lambda u, v, k=k: np.stack([np.sin((k + v) * TAU / 10) * u * 1.55, 2.78 - 0.52 * u ** 1.6 - 0.05 * np.sin(v * math.pi) * u, np.cos((k + v) * TAU / 10) * u * 1.55], -1), 6, 5, 0.012, 0.5) for k in range(10)]; [m.cloth(("cloth:a8342a", "cloth:f0d89a")[k % 2], 0.95, 0.20, (math.sin((k + 0.5) * TAU / 10) * 1.48, 2.27, math.cos((k + 0.5) * TAU / 10) * 1.48), (0, (k + 0.5) * 36, 0), 3, 0.02, cut="point", seed=k) for k in range(10)]; m.lathe("linen:f6ead0:sway=0", [(0, 0.78), (0.72, 0.78), (0.75, 0.72), (0.80, 0.36)], n=26, flute=9); m.lathe(TR, [(0.3, 0), (0.06, 0.08), (0.05, 0.7)], n=10); finial(m, (0, 2.72, 0), 0.22)
    for i in range(4): a = i * TAU / 4 + 0.5; m.push((math.sin(a) * 1.2, 0, math.cos(a) * 1.2), (0, math.degrees(a) + 180, 0)); [m.tube(TR, [(x * 0.2, 0, z * 0.2), (x * 0.18, 0.45, z * 0.18)], 0.018, 5) for x in (-1, 1) for z in (-1, 1)]; m.box(VEL, (0.42, 0.07, 0.40), (0, 0.48, 0), bevel=0.03); m.tube(TR, curve([(-0.19, 0.46, -0.19), (-0.21, 0.95, -0.24), (0, 1.1, -0.26), (0.21, 0.95, -0.24), (0.19, 0.46, -0.19)], 12), 0.02, 5); m.pop(); m.push((math.sin(a) * 0.5, 0.785, math.cos(a) * 0.5)); m.lathe("stone:fbf6ea:moss=0,rough=0.2", [(0.12, 0), (0.13, 0.012), (0, 0.01)], n=14); m.lathe("glass:ffe0a0", [(0.03, 0), (0.008, 0.02), (0.008, 0.10), (0.04, 0.14), (0.035, 0.2)], (0.13, 0, 0.05), n=9); m.pop()
    m.rock("leaf:e8a030:sway=0", (0.16, 0.12, 0.14), (0.12, 0.84, 0.1), seed=1, n=7); m.rock("leaf:c8402a:sway=0", (0.11, 0.11, 0.11), (-0.12, 0.84, 0.14), seed=2, n=7); m.hit((1.5, 0.8, 1.5), base=True); return m
@model
def gold__urn():
    m = M(21); m.box(PAV, (0.9, 0.9, 0.9), (0, 0.45, 0), bevel=0.05); m.box(TR, (0.96, 0.08, 0.96), (0, 0.88, 0), bevel=0.02); m.lathe(PAV, [(0.24, 0.9), (0.14, 1.02), (0.20, 1.10), (0.46, 1.36), (0.52, 1.62), (0.60, 1.68), (0.50, 1.70), (0, 1.60)], n=22); q = np.random.default_rng(21); [m.tube(BRK, curve([(q.uniform(-0.2, 0.2), 1.6, q.uniform(-0.2, 0.2)), (math.cos(a) * 0.3, 2.0, math.sin(a) * 0.3), (math.cos(a) * 0.7, q.uniform(1.9, 2.5), math.sin(a) * 0.7)], 7), [0.025, 0.01], 4) for a in np.arange(7) * TAU / 7]; leaves(m, "Leaves_TwistedTree", "TwistedTree_3", [(V3(math.cos(a) * 0.45, 2.1 + 0.2 * (i % 2), math.sin(a) * 0.45), 0.10) for i, a in enumerate(np.arange(6) * TAU / 6)], 21, 0.3); m.hit((0.95, 1.7, 0.95), base=True); return m

if __name__ == "__main__":
    t = 0
    for k, f in ALL.items():
        if len(sys.argv) > 1 and not any(a in k for a in sys.argv[1:]): continue
        try: o = f()
        except Exception as e: import traceback; print("FAILED", k); traceback.print_exc(limit=-2); continue
        o, ex = o if isinstance(o, tuple) else (o, None); t += save(k, o, extras=ex)
    print("total", t)
