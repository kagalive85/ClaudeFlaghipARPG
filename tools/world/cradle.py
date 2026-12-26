"""The Cradle: warm, wet, green, and far too full."""
from deep import *
D = Deep("cradle", 7); q = np.random.default_rng(41); f = Field((-44, -34, -178), (44, 24, 12), 0.44, cave=True); P = []
A, B, C, H = (6, -5, -38), (-16, -8, -66), (4, -10.5, -92), (0, -14, -146)
T = [([(0, 0, 4), (1, -0.6, -8), (5, -2.8, -20), (6, -4.6, -30)], 3.4), ([(0, -5.4, -44), (-8, -7, -52), (-13, -8, -59)], 3.2), ([(-10, -8.6, -73), (-6, -9.6, -82), (0, -10.4, -88)], 3.2), ([(5, -11.2, -101), (3, -12.6, -111), (0, -14, -122)], 3.8), ([(13, -5.4, -42), (20, -6.6, -50), (22, -8.4, -62), (18, -10, -76), (11, -10.6, -86)], 2.5)]
for p, r in T: P += tunnel(f, p, r)
P += room(f, A, 11, 10) + room(f, B, 10, 9) + room(f, C, 11, 10) + room(f, H, 25, 28, 2.5) + room(f, (0, 0, 2), 3.8, 5.4)
f.noise(1.6, 0.10, 3, seed=4, near=8); f.noise(0.45, 0.40, 3, seed=5); f.floor(P, 0.9); D.skylight(f, (6, 3.5, -38), 9, 1.8, 5.0, "e8ffb8", 9.0, 30, (0.04, -1, -0.05), 18, 0.9); D.skylight(f, (4, -2, -92), 6, 1.6, 4.6, "d8ffb0", 8.0, 30, (0.0, -1, 0.04), 17, 0.9); D.skylight(f, (0, 11, -147), 19, 4.4, 11.0, "f0ffc8", 16.0, 50, (0.02, -1, 0.02), 25, 1.0); f.noise(0.08, 1.1, 2, seed=7); f.seal()
V, N, F = D.cave(f, "cave:bloom", 150000, lambda V, N: np.stack([np.clip(1.2 - np.min([np.hypot(V[:, 0] - p[0], V[:, 2] - p[2]) for p in [t for a, r in T for t in curve_(a, 14)]], 0) / 1.8, 0, 1) * 0.8, grain(V, N, 0.35, 5), np.clip(np.sin(V[:, 0] * 0.4) * np.sin(V[:, 2] * 0.35) - 0.5, 0, 1)], 1), col=("6a6c40", "565c48"))
fl = lambda x, z, y: f.drop(x, z, y + 1.6) or y; W = "leaf:6a8a3c:bumpy=1.2,rough=0.6,scale=0.4,sway=0"; S = M(8)
for i, (pts, r) in enumerate(T):
    C_ = curve(pts, 60) + V3(0, r * 0.55, 0); t = unit(np.gradient(C_, axis=0)); u = unit(np.cross(t, (0, 1, 0))); v = np.cross(u, t); z = np.random.default_rng(60 + i)
    for k in range(9): a = np.linspace(0, 1.4 * TAU * z.uniform(0.5, 1.4) * z.choice((-1, 1)), 60) + z.random() * TAU; e = np.abs(np.linspace(-1, 1, 60)); rr = r * (1.0 + 0.10 * np.sin(np.linspace(0, 9, 60) + k) + 1.1 * np.clip((e - 0.72) / 0.28, 0, 1) ** 1.5); X = C_ + u * (np.cos(a) * rr)[:, None] + v * (np.sin(a) * rr)[:, None]; rad = z.uniform(0.10, 0.34); X[:, 1] = np.maximum(X[:, 1], C_[:, 1] - r * 0.55 - rad * 1.5); S.tube(W, X, rad * (1 + 0.3 * np.sin(np.linspace(0, 14, 60) + k * 2)), 8, wob=0.15, seed=70 + k)
for c, r, n in ((A, 11, 9), (B, 10, 8), (C, 11, 9), (H, 25, 18)):
    for i in range(n):
        a = (i + q.uniform(-0.3, 0.3)) * TAU / n; cx, s = math.cos(a), math.sin(a); g = [math.pi / 2] if c is H else []; 
        if any(abs((a - k + math.pi) % TAU - math.pi) < 0.2 for k in g): continue
        tp = (f.drop(c[0] + cx * r * 0.36, c[2] + s * r * 0.36, c[1] + 2, True) or c[1] + 8) + 2; h = tp - c[1]; w = r * 0.028; S.tube(W, curve([(c[0] + cx * r * 0.36, tp, c[2] + s * r * 0.36), (c[0] + cx * r * 0.62, c[1] + h * 0.72, c[2] + s * r * 0.62), (c[0] + cx * r * 0.90, c[1] + h * 0.34, c[2] + s * r * 0.90), (c[0] + cx * r * 0.99, c[1] - 0.8, c[2] + s * r * 0.99)], 24), [0.4 * w, w, w * 1.1, w * 1.7], 10, wob=0.2, seed=90 + i)
D.solid(S, hit=False)
def around(c, r0, r1, n, k, y, s0=0.8, s1=1.4, light=None, **kw):
    for i in range(n):
        a = q.random() * TAU; d = q.uniform(r0, r1); x, z = c[0] + math.cos(a) * d, c[2] + math.sin(a) * d; yy = f.drop(x, z, y + 1.6)
        if yy is None or f.at((x, yy + 0.5, z)) > -0.3: continue
        s = q.uniform(s0, s1); D.put(k, x, yy, z, q.random() * 360, s, **kw)
        if light and i % light[3] == 0: D.light(x, yy + light[4] * s, z, light[0], light[1], light[2])
for c, r in ((A, 9.6), (B, 8.6), (C, 9.6)): around(c, r * 0.72, r, 5, "deep/shroom_tall", c[1], 0.7, 1.15, ("ff9ad0", 2.4, 9, 2, 2.6), block=1); around(c, r * 0.5, r, 7, "deep/pod", c[1], 0.6, 1.0, ("ffc0e0", 1.2, 5, 3, 1.4), block=1); around(c, r * 0.4, r, 10, "deep/shroom", c[1], 0.8, 1.6, ("58d8c0", 1.6, 6, 4, 0.6))
around(H, 18, 22.5, 12, "deep/shroom_tall", H[1], 1.0, 2.0, ("ff9ad0", 3.4, 12, 2, 3.0), block=1); around(H, 17, 22, 12, "deep/pod", H[1], 0.8, 1.6, ("ffc0e0", 1.6, 7, 3, 1.6), block=1); around(H, 12, 22, 22, "deep/shroom", H[1], 0.8, 1.8, ("58d8c0", 1.6, 7, 4, 0.6))
for c, r, n in ((A, 7, 6), (B, 6, 5), (C, 7, 6), (H, 18, 14)):
    for i in range(n):
        a = q.random() * TAU; d = r * math.sqrt(q.random()); x, z = c[0] + math.cos(a) * d, c[2] + math.sin(a) * d; y = f.drop(x, z, c[1] + 2, True)
        if y: D.put("deep/vines", x, y + 0.2, z, q.random() * 360, q.uniform(0.7, 1.3))
for x, z, y, yaw in ((5.6, -28.5, -4.4, 5), (-1.6, -45, -5.4, 50), (3.4, -103.5, -11.6, 0), (0, -121.5, -14, 0)): D.put("deep/root_arch", x, fl(x, z, y) - 0.1, z, yaw, 0.95 if y > -14 else 1.15, block=1)
for x, y, z in ((0, 2.4, -6), (4, 0.6, -18), (-6, -3.6, -50), (-7, -6, -80), (4, -8.6, -108), (21, -3.6, -56), (17, -6.6, -78)): D.light(x, y, z, "ffe0b0", 2.2, 12)
for i in range(6): a = i * TAU / 6 + 0.2; D.light(H[0] + math.cos(a) * 17, H[1] + 4, H[2] + math.sin(a) * 17, "ffd0c0" if i % 2 else "9cb4ff", 3.0, 15)
D.put("great/cradle_flower", 0, fl(0, -161, -14) - 0.4, -161, 0, 1.25, block=1); D.light(0, -8.5, -159, "ff9ac8", 5.0, 16, fog=0.3); y0 = fl(0, 2, 0); D.put("play/door", 0, y0, 4.4, 180, id="way_out", to="back", name="the Cradle", out=True); D.mark("start", 0, y0, 0.8, 180); D.mark("from_overbloom", 0, y0, 0.8, 180); D.mark("maelis_cradle", 0, fl(0, -146, -14), -146, 0)
D.zone("cradle_a", *A, 7, ["sporeling", "sporeling", "sporeling", "mawflower"], 11); D.zone("cradle_b", *B, 6.5, ["loomspider", "loomspider", "sporeling"], 11); D.zone("cradle_c", *C, 7, ["rot_brute", "mawflower", "sporeling", "sporeling"], 12, "great"); D.zone("cradle_side", 21, -7.4, -56, 4, ["loomspider", "loomspider"], 12)
D.put("play/chest", -22.6, fl(-22.6, -68, -8), -68, 80, id="cradle_chest1", loot=2); D.put("play/chest", 22.6, fl(22.6, -66, -9), -66, 250, id="cradle_chest2", loot=3); D.put("play/lore", 12.4, fl(12.4, -34, -5), -34, 240, id="lore_lullaby"); D.put("play/dig", 9.4, fl(9.4, -97, -10.6), -97, 0, id="cradle_dig"); D.put("play/waystone", -3.6, fl(-3.6, -114, -13), -114, 70, id="way_cradle", name="the Cradle's Edge"); D.mark("way_cradle", -1.8, fl(-1.8, -114, -13), -114, 200)
for i, (x, z, y, k) in enumerate([(2, -33, -5, "glowspore"), (-20, -61, -8, "glowspore"), (8, -86, -10, "wailvine"), (19, -72, -9, "wailvine")]): D.put("play/herb", x, fl(x, z, y), z, i * 70, kind=k, id="cradle_herb%d" % i)
D.probe(0, -2, -146, 50, 26, 50); D.probe(*[A[0], A[1] + 4, A[2]], 24, 12, 24); D.probe(*[C[0], C[1] + 4, C[2]], 24, 12, 24)
D.save(dict(title="The Cradle", start="start"), cell=0.44, gap=1.6, amb="8894d8", ambe=0.24)
