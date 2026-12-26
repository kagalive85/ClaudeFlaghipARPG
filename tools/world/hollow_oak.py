"""The Hollow Oak: root tunnels under the oldest tree, down to the hollow where Hern sleeps."""
from deep import *
D = Deep("hollow_oak", 3); q = np.random.default_rng(12)
f = Field((-46, -36, -206), (48, 24, 12), 0.42, cave=True); P = []
A, B, Cc, E, H = (7, -7, -46), (-25, -9.5, -58), (15, -12, -92), (-2, -15.5, -131), (0, -19, -182)
T = [([(0, 0, 4), (0, 0, -6), (-3, -2.2, -18), (3, -5, -31), (6, -7, -42)], 3.4), ([(0, -7.2, -50), (-10, -8.5, -51), (-20, -9.4, -56)], 2.6), ([(12, -7.4, -52), (17, -9, -62), (13, -11.4, -72), (14, -12, -80)], 3.2), ([(15, -12, -106), (13, -13, -114), (4, -15, -123), (-1, -15.5, -128)], 3.3), ([(-5, -15.7, -138), (-7, -17, -147), (-3, -18.6, -157), (0, -19, -166)], 3.7), ([(-30, -9.7, -64), (-33, -11, -74), (-26, -12.6, -84), (-14, -14, -88), (-4, -16, -92)], 2.3)]
for pts, r in T: P += tunnel(f, pts, r)
P += room(f, A, 12.5, 10) + room(f, B, 8.5, 7.5) + room(f, E, (13, 12), 11) + room(f, H, 25, 27, 2.5) + room(f, (0, 0, 2), 3.6, 5)
P += room(f, (15, -12, -78), 5, 7) + room(f, (15, -12, -108), 5, 7)
f.noise(1.5, 0.11, 3, seed=1, near=8); f.noise(0.55, 0.42, 3, ridge=True, seed=2); f.floor(P, 0.8)
# the drop: an open well with a root across it and a way back up at the bottom
g = Field((-46, -36, -206), (48, 24, 12), 0.42, cave=True); g.ball((15, -14, -93), (13.5, 15, 15.5), None, 1.5); g.ball((10, -3, -92), (8, 14, 9), None, 2); g.noise(1.8, 0.13, 3, seed=5, near=8); g.noise(0.5, 0.45, 3, ridge=True, seed=6); G = [(15, -27, -93, 9), (8, -26.4, -92, 3), (2, -23, -93, 2.5), (-4, -16.4, -92, 2.4)]; tunnel(g, [(8, -26.4, -92), (1, -22.6, -93), (-4, -16, -92)], 2.4); g.floor(G, 0.8); union(f, g, 0.8)
spots = [(H[0] + math.cos(a) * d, H[2] + math.sin(a) * d) for a, d in zip(q.random(26) * TAU, q.uniform(8, 21, 26))] + [(A[0] + math.cos(a) * d, A[2] + math.sin(a) * d) for a, d in zip(q.random(9) * TAU, q.uniform(3, 9, 9))]; spikes(f, spots, True, 0.32, 3); f.noise(0.07, 1.3, 2, seed=7); D.skylight(f, (9, 7, -91), 14, 2.2, 6.5, "ffd9a0", 10.0, 46, (0.10, -1, -0.03), 17); D.skylight(f, (-0.5, 5, -181), 15, 3.2, 10.0, "ffcf8a", 15.0, 46, (0.02, -1, -0.03), 24, 1.2); f.seal()
V, N, F = D.cave(f, "cave:oak", 150000, lambda V, N: np.stack([np.clip(1.25 - np.min([np.hypot(V[:, 0] - p[0], V[:, 2] - p[2]) for p in [t for pts, r in T for t in curve_(pts, 14)]], 0) / 1.7, 0, 1), grain(V, N, 0.35, 5), np.clip((-24.5 - V[:, 1]) / 2.0, 0, 1) * 0.8], 1), col=("8a7650", "8c7458"))
fl = lambda x, z, y=None: f.drop(x, z, y)
# ---- roots: thick ones bear weight, thin ones hang
W = "wood:8a7058:bumpy=1.5,moss=0.6,scale=0.35"; R = M(7); S = M(8)
R.tube(W, curve([(15, -13.4, -74), (15.4, -12.9, -80), (14.4, -12.4, -87), (15.6, -12.3, -93), (14.6, -12.5, -100), (15, -13.0, -106), (15.2, -13.8, -112)], 40), [2.5, 2.0, 1.75, 1.7, 1.8, 2.0, 2.5], 18, flat=0.45, wob=0.22, seed=3)
for i in range(7): a = 0.2 + i * 0.9; z = -82 - i * 3.4; s = 1 if i % 2 else -1; R.tube(W, curve([(15 + s * 0.8, -12.7, z), (15 + s * 4, -13.8 - i % 3, z - 1.5), (15 + s * 9, -11 + (i % 3) * 2, z - 2.5), (15 + s * 14.5, -9 + (i % 4) * 2.4, z - 2)], 18), [0.62, 0.45, 0.6, 0.9], 10, wob=0.2, seed=i)
def wrap(pts, r, turns, n, rad, m, seed):
    """Roots that wind round a passage, in and out of its walls."""
    C = curve(pts, 60) + V3(0, r * 0.55, 0); t = unit(np.gradient(C, axis=0)); u = unit(np.cross(t, (0, 1, 0))); v = np.cross(u, t); z = np.random.default_rng(seed)
    for k in range(n): a = np.linspace(0, turns * TAU * z.uniform(0.6, 1.4) * z.choice((-1, 1)), 60) + z.random() * TAU; e = np.abs(np.linspace(-1, 1, 60)); rr = r * (1.02 + 0.10 * np.sin(np.linspace(0, 9, 60) + k) + 1.1 * np.clip((e - 0.72) / 0.28, 0, 1) ** 1.5); X = C + u * (np.cos(a) * rr)[:, None] + v * (np.sin(a) * rr)[:, None]; X[:, 1] = np.maximum(X[:, 1], C[:, 1] - r * 0.55 - rad * 1.5); m.tube(W, X, rad * z.uniform(0.6, 1.25) * (1 + 0.3 * np.sin(np.linspace(0, 14, 60) + k * 2)), 9, wob=0.25, seed=seed + k)
for i, (pts, r) in enumerate(T): wrap(pts, r, 1.3, 7, 0.26, S, 40 + i); wrap(pts, r * 1.03, 0.6, 3, 0.5, S, 60 + i)
def columns(c, r, h, n, m, seed, w=0.8, gap=None):
    """Great roots coming down round a chamber like the pillars of a church."""
    z = np.random.default_rng(seed)
    for i in range(n):
        a = (i + z.uniform(-0.25, 0.25)) * TAU / n
        if gap and any(abs((a - g + math.pi) % TAU - math.pi) < w_ for g, w_ in gap): continue
        cx, s = math.cos(a), math.sin(a); top = f.drop(c[0] + cx * r * 0.45, c[2] + s * r * 0.45, c[1] + 2, True) or c[1] + h; tp = max(top, f.drop(c[0] + cx * r * 0.32, c[2] + s * r * 0.32, c[1] + 2, True) or top) + 2.5; e = a + z.uniform(-0.25, 0.25); m.tube(W, curve([(c[0] + cx * r * 0.32, tp, c[2] + s * r * 0.32), (c[0] + cx * r * 0.58, top - 0.2, c[2] + s * r * 0.62), (c[0] + cx * r * 0.86, c[1] + h * 0.42, c[2] + s * r * 0.86), (c[0] + math.cos(e) * r * 0.88, c[1] + 1.2, c[2] + math.sin(e) * r * 0.88), (c[0] + math.cos(e) * r * 0.99, c[1] - 0.8, c[2] + math.sin(e) * r * 0.99)], 26), [0.5 * w, 0.8 * w, w * 0.9, w, w * 1.5], 12, wob=0.22, seed=seed + i)
columns(H, 25, 24, 17, R, 5, 1.25, gap=[(math.pi / 2, 0.16)]); columns(A, 12.5, 9, 9, R, 6, 0.6, gap=[(math.pi / 2, 0.3), (-0.9, 0.35), (math.pi + 0.3, 0.3)]); columns(E, 12.5, 10, 9, R, 7, 0.65, gap=[(0.95, 0.35), (-2.0, 0.35)]); columns(B, 8.5, 7, 6, R, 8, 0.45, gap=[(0.4, 0.4), (-2.3, 0.45)])
D.solid(R); D.solid(S, hit=False)
for c, r, n in ((A, 9, 7), (E, 9, 6), (H, 19, 16), (B, 6, 4), (Cc, 9, 8)):
    for i in range(n):
        a = q.random() * TAU; d = r * math.sqrt(q.random()); x, z = c[0] + math.cos(a) * d, c[2] + math.sin(a) * d; y = f.drop(x, z, c[1] + 2, True)
        if y: D.put("deep/hang", x, y, z, q.random() * 360, q.uniform(0.8, 1.7))
# ---- light
lx = [("amber", 3.4, -4.0, -28, 1.0), ("amber", -4.6, -1.4, -14, 0.8), ("amber", 13.6, -6.8, -40, 1.5), ("amber", -1.4, -6.9, -54, 1.2), ("amber", 20, -8.6, -62, 0.9), ("amber", 9.8, -11.6, -72, 0.8), ("amber", 24.5, -26.4, -96, 2.0), ("amber", 6, -26.4, -100, 1.4), ("amber", 8.4, -14.4, -121, 1.0), ("amber", -11.4, -15.4, -126, 1.6), ("amber", 7.6, -15.4, -138, 1.1), ("amber", -10.4, -16.6, -146, 0.8)]
for k, x, y, z, s in lx: y = fl(x, z, y + 1.5) or y; D.put("make/amber_growth", x, y - 0.1, z, q.random() * 360, s); D.light(x, y + 1.0 * s, z, "ffab45", 3.6 * s, 8 + 5 * s, fog=0.5)
def caps(c, r, n, k="deep/shroom", col="6affc4", e=1.5):
    for i in range(n):
        a = q.random() * TAU; d = r * q.uniform(0.72, 0.98); x, z = c[0] + math.cos(a) * d, c[2] + math.sin(a) * d; y = fl(x, z, c[1] + 1.5)
        if y is None or f.at((x, y + 0.4, z)) > -0.2: continue
        D.put(k, x, y, z, q.random() * 360, q.uniform(0.8, 1.8)); D.light(x, y + 0.6, z, col, e, 5, real=i % 3 == 0)
caps(B, 8, 11); caps(Cc[:1] + (-26,) + Cc[2:], 11, 14); caps((-29, -11, -74), 4, 5); caps(E, 12, 5); caps(A, 12, 4); caps((0, -4, -20), 3.2, 4, "deep/shroom_warm", "ffa850", 1.2)
for a in range(6): t = a * TAU / 6 + 0.3; D.light(H[0] + math.cos(t) * 19, H[1] + 1.6, H[2] + math.sin(t) * 18, "ffa048", 3.4, 14); x, z = H[0] + math.cos(t) * 20, H[2] + math.sin(t) * 20; D.put("make/amber_growth", x, (fl(x, z, H[1] + 1.5) or H[1]) - 0.1, z, a * 70, 1.3)
D.light(0, 3.4, 1.5, "ffe0bc", 3.4, 13); [D.light(x, y, z, "ffc484", 2.2, 13) for x, y, z in ((0, 1.6, -9), (-3, 0.4, -20), (3.4, -2.0, -33), (6, -2.6, -45), (14, -8.6, -62), (13, -10, -113), (2, -10.6, -130), (-6, -13, -147), (-1.5, -15, -160))]; D.light(-22, -4, -57, "b8ffd8", 0.9, 11, real=False)
# ---- things
y0 = fl(0, 2, 1); D.put("play/door", 0, y0, 3.6, 180, id="way_out", to="back", name="the Hollow Oak", out=True); D.mark("start", 0, y0, 0.4, 180); D.mark("from_amberwold", 0, y0, 0.4, 180)
def at(x, z, y): return fl(x, z, y + 1.6) or y
D.put("fae/lamp", 1.5, at(1.5, -41, -7), -41, 0); D.put("fae/lamp", 13.4, at(13.4, -50, -7), -50, 0); D.put("fae/lamp", 3.0, at(3, -127, -15), -127, 0); D.put("fae/banner", 2.6, at(2.6, -42.2, -7), -42.2, 160); D.put("fae/banner", 6.6, at(6.6, -124, -15), -124, 200)
D.zone("oak_cellar", 7, -7, -46, 9, ["sentinel", "duellist", "gilded_archer"], 5); D.zone("oak_side", -25, -9.5, -58, 6.5, ["huskling"] * 4 + ["shaman"], 5); D.zone("oak_well", 15, -27, -94, 8, ["hound", "hound", "hound"], 5); D.zone("oak_stair", -2, -15.5, -131, 9.5, ["enchanter", "sentinel", "sentinel", "gilded_archer"], 6, "great")
D.put("play/chest", -30.5, at(-30.5, -55, -9.5), -55, 75, id="oak_chest1", loot=2); D.put("play/chest", 21, at(21, -88, -27), -88, 250, id="oak_chest2", loot=3); D.put("play/chest", 6.6, at(6.6, -127, -15.5), -127, 230, id="oak_chest3", loot=2); D.put("play/lore", -8.0, at(-8, -52, -8.4), -52, 90, id="lore_roots"); D.put("play/dig", -33, at(-33, -73, -11), -73, 30, id="oak_dig")
for i, (k, x, z, y) in enumerate([("mourncap", -22, -62, -9.5), ("mourncap", 12, -99, -27), ("mourncap", -28, -83, -12), ("ironroot", 1.6, -36, -6)]): D.put("play/herb", x, at(x, z, y), z, i * 50, kind=k, id="oak_herb%d" % i)
D.put("play/waystone", -4.6, at(-4.6, -153, -18), -153, 60, id="way_oakheart", name="the Oak's Heart"); D.put("play/lore", 4.4, at(4.4, -156, -18), -156, 300, id="lore_hern"); D.mark("way_oakheart", -3.0, at(-3, -153, -18), -153, 200)
for i in range(9): a = i * TAU / 9 + 0.25; x, z = H[0] + math.cos(a) * 14.5, H[2] + math.sin(a) * 14.5; D.put("make/standing_stone", x, at(x, z, H[1]) - 0.1, z, 90 - math.degrees(a), 0.9 + (i % 3) * 0.12)
for x, z, y in ((9, -88, -27), (18, -99, -27), (-20, -53, -9.5), (6, -136, -15.5)): D.put("deep/bones", x, at(x, z, y), z, x * 40)
for x, z, y in ((12, -56, -7), (-32, -68, -10), (24, -86, -27), (4, -98, -27), (-9, -135, -15.5)): D.put("deep/stones", x, at(x, z, y), z, z * 30)
D.mark("hern_arena", 0, at(0, -182, H[1]), -182, 0); D.probe(0, -8, -182, 50, 24, 50); D.probe(7, -3, -46, 26, 11, 26); D.probe(15, -12, -93, 30, 32, 32)
D.save(dict(title="The Hollow Oak", start="start"), cell=0.42, gap=1.5)
