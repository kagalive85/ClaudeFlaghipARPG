"""The Quiet Barrow: three chambers, four lanterns, and somebody who only wants to know why nobody visits."""
from deep import *
D = Deep("barrow", 5); q = np.random.default_rng(21); f = Field((-26, -20, -88), (30, 10, 10), 0.36, cave=True); P = []
T = [([(0, 0, 4), (0, -0.4, -4), (0.5, -2.6, -13)], 2.1), ([(-1, -3.2, -25), (-3, -4.4, -32), (-2, -5, -36)], 2.0), ([(-2, -5.2, -50), (0, -6.6, -56), (0, -8, -61)], 2.1), ([(7, -5, -42), (12, -4.8, -40), (15, -4.6, -39)], 1.8), ([(-11, -5, -44), (-15, -6, -47), (-18, -6.4, -53)], 1.7)]
for p, r in T: P += tunnel(f, p, r, 0.6)
R = [((0, -3, -19), 7.2, 6.4), ((-2, -5, -43), 10.5, 9.5), ((0, -8, -71), 11, 10), ((18, -4.6, -38), 4.0, 4.2), ((-18, -6.4, -56), 3.8, 4.2)]
for c, r, h in R: P += room(f, c, r, h, 1.0)
f.noise(0.7, 0.16, 3, seed=2, near=6); f.noise(0.30, 0.6, 3, ridge=True, seed=3); f.floor(P, 0.4); D.skylight(f, (-2, 2.5, -43), 7, 0.9, 3.6, "c8dcf0", 7.0, 24, (0.05, -1, 0.02), 17, 1.0); D.skylight(f, (0, 0.5, -72), 6, 0.6, 2.6, "ffe0b0", 6.0, 24, (0.0, -1, 0.02), 13, 0.9); f.noise(0.05, 1.6, 2, seed=5); f.seal()
V, N, F = D.cave(f, "cave:barrow", 90000, lambda V, N: np.stack([np.clip(1.2 - np.min([np.hypot(V[:, 0] - p[0], V[:, 2] - p[2]) for p in [t for a, r in T for t in curve_(a, 12)]], 0) / 1.6, 0, 1), grain(V, N, 0.4, 3), np.clip((-6.4 - V[:, 1]) / 2.5, 0, 1) * 0.5], 1), col=("857a6a", "8f8c84"))
fl = lambda x, z, y: f.drop(x, z, y + 1.4) or y; S = "stone:9a948a:moss=0.6"; m = M(3)
# passage stones: uprights with a lintel over every pair
for pts, r in T:
    C = curve_(pts, 60); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; k = max(2, int(L[-1] / 2.6))
    for i in range(k):
        s = (i + 0.5) / k * L[-1]; p = np.array([np.interp(s, L, C[:, a]) for a in range(3)]); t = unit(np.array([np.interp(min(s + 0.4, L[-1]), L, C[:, a]) for a in range(3)]) - p); yaw = math.degrees(math.atan2(t[0], t[2])); m.push(p, (0, yaw, 0)); h = r * 1.25; w = r * 0.92
        for sx in (-1, 1): m.stone(S, (0.42, h + 0.7, q.uniform(0.8, 1.3)), (sx * w, h / 2 - 0.2, q.uniform(-0.1, 0.1)), (q.uniform(-3, 3), q.uniform(-8, 8), sx * q.uniform(0, 5)), 0.05, 5, round_=0.35)
        m.stone(S, (w * 2 + 0.9, 0.42, q.uniform(0.9, 1.3)), (0, h + 0.18, 0), (q.uniform(-2, 2), q.uniform(-5, 5), q.uniform(-2, 2)), 0.05, 5, round_=0.35); m.pop()
def ring(c, r, n, h, gap):
    for i in range(n):
        a = i * TAU / n
        if any(abs((a - g + math.pi) % TAU - math.pi) < w for g, w in gap): continue
        x, z = c[0] + math.sin(a) * r, c[2] + math.cos(a) * r; m.stone(S, (q.uniform(1.0, 1.5), h * q.uniform(0.85, 1.15) + 0.6, 0.5), (x, c[1] + h / 2 - 0.3, z), (-6, math.degrees(a), q.uniform(-3, 3)), 0.05, 5, round_=0.35)
ring(R[0][0], 6.3, 15, 2.6, [(0, 0.4), (math.pi + 0.15, 0.4)]); ring(R[1][0], 9.4, 21, 3.4, [(0, 0.3), (math.pi, 0.32), (math.pi / 2, 0.3), (-math.pi / 2 - 0.1, 0.3)]); ring(R[2][0], 9.8, 20, 3.4, [(0, 0.35)]); D.solid(m)
y0 = fl(0, 2.5, 0); D.put("play/door", 0, y0, 4.2, 180, id="way_out", to="back", name="the barrow", out=True); D.mark("start", 0, y0, 1.2, 180); D.mark("from_amberwold", 0, y0, 1.2, 180); D.put("play/lore", 1.3, fl(1.3, -0.4, 0), -0.4, 250, id="lore_barrow")
# niches with the quiet dead
for c, r, n, g in ((R[0][0], 5.2, 7, 0.6), (R[1][0], 8.2, 10, 0.5), (R[2][0], 8.6, 10, 0.5)):
    for i in range(n):
        a = (i + 0.5) * TAU / n
        if min(abs((a - k + math.pi) % TAU - math.pi) for k in (0, math.pi)) < g: continue
        x, z = c[0] + math.sin(a) * r, c[2] + math.cos(a) * r; D.put(["deep/coffin", "deep/urns", "deep/coffin", "deep/bones"][(i + int(c[2])) % 4], x, fl(x, z, c[1]), z, math.degrees(a) + 90, 0.9, block=1)
for i, (x, z) in enumerate([(-7, -37.5), (3.4, -37.2), (4.6, -48.6), (-8.4, -48.8)]): D.put("play/lantern_post", x, fl(x, z, -5), z, i * 90, id="barrow_lamp%d" % i, group="barrow")
D.put("deep/trilith", -2, fl(-2, -52.4, -5), -52.4, 0, 1.0, block=1); D.put("deep/slab", -2.0, fl(-2, -52.8, -5) - 0.1, -52.8, 0, 0.92, id="barrow_slab", g="!flag:open_barrow", block=1)
D.put("deep/bier", 0, fl(0, -74, -8), -74, 0, block=1); D.put("play/chest", 0, fl(0, -78.4, -8), -78.4, 0, id="barrow_chest", loot=3, uniq="ninth_spade"); D.put("play/chest", 20.2, fl(20.2, -38, -4.6), -38, 270, id="barrow_chest2", loot=2); D.put("play/dig", -19, fl(-19, -57, -6.4), -57, 20, id="barrow_dig")
D.zone("barrow_a", 0, -3, -19, 5, ["linger", "linger_f", "linger"], 6); D.zone("barrow_b", -2, -5, -43, 7.5, ["linger_soldier", "linger_soldier", "linger_archer", "wraith"], 7); D.zone("barrow_king", 0, -8, -70, 6, ["linger_brute", "wraith", "linger_soldier"], 8, "great")
for x, z, y, k in ((-3, -13.6, -3, "ironroot"), (15.6, -41, -4.6, "mourncap"), (-16.4, -54, -6.4, "mourncap"), (6.6, -66, -8, "ironroot")): D.put("play/herb", x, fl(x, z, y), z, x * 33, kind=k, id="barrow_herb_%d" % int(abs(z)))
def candles(x, z, y): D.fire(x, fl(x, z, y) + 1.5, z, "ffb060", 2.6, 9)
for x, z, y in ((-4.6, -17, -3), (4.8, -21, -3), (0.6, -7, -1.4), (-2.6, -31, -4.2), (12, -40, -4.8), (-15.4, -48, -6)): y1 = fl(x, z, y); D.put("make/lamp_hand", x, y1 + 0.42, z, 0); D.fire(x, y1 + 0.9, z, "ffb060", 2.4, 8.5)
for i in range(4): a = (i + 0.5) * TAU / 4; D.fire(R[2][0][0] + math.sin(a) * 6.5, -6.4, R[2][0][2] + math.cos(a) * 6.5, "ff9a50", 2.0, 9); x, z = R[2][0][0] + math.sin(a) * 6.5, R[2][0][2] + math.cos(a) * 6.5; D.put("hall/brazier", x, fl(x, z, -8), z, 0, 0.9, block=1)
for i in range(12): c, r, h = R[i % 3]; a = q.random() * TAU; d = r * 0.6 * math.sqrt(q.random()); x, z = c[0] + math.cos(a) * d, c[2] + math.sin(a) * d; y = f.drop(x, z, c[1] + 2, True); D.put("deep/hang", x, y, z, q.random() * 360, q.uniform(0.6, 1.1)) if y else None
for x, z, y in ((3, -15, -3), (-6, -40, -5), (5, -74, -8), (-5, -66, -8)): D.put("deep/stones", x, fl(x, z, y), z, z * 30, 0.8)
D.light(0, 1.6, 2, "ffe0bc", 3.0, 9); D.probe(-2, -1.5, -43, 21, 10, 21); D.probe(0, -4, -71, 23, 11, 23)
D.save(dict(title="The Quiet Barrow", start="start"), cell=0.36, gap=1.25, amb="8c9cb8", ambe=0.13)
