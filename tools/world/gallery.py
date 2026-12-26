"""The Long Gallery: a hundred and twenty metres of guests who were told the King would not be long."""
from deep import *
D = Deep("gallery", 6); q = np.random.default_rng(31); L = 8.0; n = 15; zc = lambda i: -4 - 8 * i; GLOW = "5ea0f0"
R = ["window", "portrait", "window", "portrait3", "window", "portrait2", "window", "portrait4", "ruin", "ruin", "window", "portrait3", "window", "portrait", "window"]; Lf = ["portrait2", "window", "portrait4", "window", "portrait", "window", "side_door", "gap", "ruin", "window", "ruin", "window", "portrait4", "window", "portrait2"]
for i in range(n):
    fl_ = "ice_floor_broken" if i in (8, 9) else "ice_floor_bare" if i in (7, 10) else "ice_floor"; D.bay(zc(i), "ice_" + R[i], "ice_" + Lf[i], fl_, glow=GLOW, e=1.7)
    for k, sx in ((R[i], 1), (Lf[i], -1)):
        if k == "window" and i % 2 == 0: D.light(sx * 6.0, 8.2, zc(i), "9cc8ff", 7.0, 17, aim=(-sx * 0.8, -1.05, 0.12), cone=24, fog=0.7); D.shaft((sx * 6.0, 8.6, zc(i)), (-sx * 1.6, 0, zc(i) + 1.2), 1.5, 2.6, "8cbcff", 0.55)
    if i % 2 == 1 and i not in (9,): D.put("hall/chandelier_ice", 0, 13.7, zc(i), i * 17); D.light(0, 9.4, zc(i), "a8d0ff", 1.5, 13)
D.put("hall/ice_end_shut", 0, 0, 0.0, 180); D.put("hall/ice_end", 0, 0, -120, 0)
# tables, half-finished
for i in (1, 2, 3, 4, 5, 11, 12, 13):
    s = 1 if i % 2 else -1; D.put("hall/ice_table", s * 3.6, 0, zc(i), 0 if s > 0 else 180, 0.92, block=1); D.light(s * 3.6, 1.75, zc(i), "ffb060", 3.2, 7.5)
for i, sx in ((0, 1), (0, -1), (6, 1), (10, -1), (14, 1), (14, -1), (7, 1)): D.put("hall/statue_wait", sx * 4.7, 0, zc(i), -90 * sx, block=1)
for i, sx in ((0, 1), (0, -1), (3, -1), (5, 1), (7, 1), (10, 1), (12, 1), (14, 1), (14, -1)): D.put("hall/lamp_ice", sx * 4.6, 0, zc(i) + 3.4, 0, block=1); D.light(sx * 4.6, 2.5, zc(i) + 3.4, "6ab8ff", 1.8, 7, fog=0.3)
for x, z, y, s in ((-2, -66, 11.8, 1.3), (3, -73, 11.5, 1.6), (-3.5, -79, 10.5, 1.2), (1, -86, 12.4, 1.0), (4.4, -69, 9.8, 1.0)): D.put("hall/icicles", x, y, z, q.random() * 360, s)
for x, z, s in ((5.0, -65, 0.9), (-5.2, -83.4, 1.1), (5.0, -84, 0.8), (-4.8, -108, 0.7)): D.put("hall/shards", x, 0, z, q.random() * 360, s, block=1)
# where the floor gave way: blue ice below, and a path that climbs back to the side door
f = Field((-26, -26, -98), (15, -0.05, -44), 0.42, cave=True); f.ball((0, -11, -72), (6.6, 14, 8.2), None, 1, kind=1); f.ball((0, -16, -72), (12, 8, 15), None, 2.0); T = [(-6, -19, -78), (-13, -15.6, -85), (-19.5, -11, -80), (-20, -6.6, -70), (-16, -2.4, -62.5), (-11.5, -0.2, -60), (-7, 0, -60)]; P = tunnel(f, T, 2.4, 0.8); P = [p for p in P]; P += [(0, -20, -72, 9), (4, -20, -80, 4), (-4, -20, -64, 4)]; f.noise(0.8, 0.14, 3, seed=8, near=6); f.noise(0.5, 0.5, 2, ridge=True, seed=9); f.floor(P, 0.6); f.D[:, -1, :] = np.minimum(f.D[:, -1, :], f.D[:, -2, :])
V, N, F = D.cave(f, "cave:ice", 60000, lambda V, N: np.stack([0 * V[:, 0], grain(V, N, 0.3, 2)], 1), col=("a8c4e0", "5a88c0")); fl = lambda x, z, y: f.drop(x, z, y + 1.4) or y
for x, z, s in ((-7, -66, 1.5), (6, -80, 1.3), (7.4, -68, 1.1), (-8, -82, 0.8), (-21, -76, 0.6)): D.put("hall/shards", x, fl(x, z, -20 if x > -15 else -8), z, x * 40, s, block=1)
for x, z in ((1, -70), (-3, -75), (4, -74)): D.put("hall/block", x, fl(x, z, -20), z, x * 30, 1.0, block=1)
D.light(0, -13, -72, "5aa8ff", 5.0, 18); D.light(-6, -16.5, -80, "8cd0ff", 3.0, 11); D.light(-19, -7, -77, "7cc0ff", 3.0, 10); D.light(-16, -1.0, -64, "9cd0ff", 2.6, 9); D.light(7, -18, -66, "4c98ff", 3.0, 10)
D.put("play/chest", 7.6, fl(7.6, -76, -20), -76, 250, id="gallery_chest1", loot=3); D.put("play/dig", -8.5, fl(-8.5, -73, -20), -73, 0, id="gallery_dig"); D.zone("gallery_under", 0, -20, -71, 7, ["frost_hound", "frost_hound", "wraith"], 12)
# the steps and the round room
m = M(3); S = "stone:dfeaf6:moss=0,bumpy=0.35,rough=0.45"; stairs(m, S, 7.0, 14, (0, 0, -120.9), 0, 0.17, 0.42); [m.stone(S, (0.8, 1.2, 6.8), (sx * 3.95, 0.9, -123.9), (20.5, 0, 0), 0.02, 5) for sx in (-1, 1)]; [m.stone("ice:6d9bd0:bumpy=0.5,rough=0.32", (2.2, 9, 7.4), (sx * 5.2, 4.4, -124.2), None, 0.03, 5, round_=0.05) for sx in (-1, 1)]; m.stone("ice:6d9bd0:bumpy=0.5,rough=0.32", (12.6, 1.6, 7.4), (0, 8.9, -124.2), None, 0.03, 5, round_=0.05); [m.hit((2.2, 9, 7.4), (sx * 5.2, 4.4, -124.2)) for sx in (-1, 1)]; D.solid(m)
Y = 2.38; Z = -(126.9 + 17 * math.cos(math.pi / 12)); D.put("hall/ice_rotunda", 0, Y, Z, 0)
for i in range(12):
    if i in (0, 6): continue
    a = i * TAU / 12; r = 16.6; D.panel((math.sin(a) * r, Y + 5.5, Z + math.cos(a) * r), (-math.sin(a), 0, -math.cos(a)), 5.0, 6.5, GLOW, 1.5)
    if i % 3 == 0 or i in (4, 8): D.light(math.sin(a) * 15.8, Y + 9.5, Z + math.cos(a) * 15.8, "9cc8ff", 8.0, 24, aim=(-math.sin(a), -0.95, -math.cos(a)), cone=20, fog=0.7); D.shaft((math.sin(a) * 16, Y + 9.6, Z + math.cos(a) * 16), (math.sin(a) * 3, Y, Z + math.cos(a) * 3), 1.4, 3.0, "8cbcff", 0.55)
ZM = Z - 6.6; D.mark("orrin_hall", 0, Y, ZM, 0); D.put("great/dawn_door", 0, Y, Z - 16.2, 0, id="dawn_door", block=1); D.put("hall/watch_chair", 0, Y, ZM - 1.5, 0); D.put("hall/sickbed", -2.6, Y, ZM - 2.6, 20, block=1); D.light(0, Y + 13, Z, "a8ccff", 2.6, 26, shadow=True); D.light(0, Y + 3.0, Z - 14.6, "ffc070", 3.4, 10)
for i in (1, 5, 7, 11): a = (i + 0.0) * TAU / 12; x, z = math.sin(a) * 13.8, Z + math.cos(a) * 13.8; D.put("hall/lamp_ice", x, Y, z, 0, block=1); D.light(x, Y + 2.5, z, "6ab8ff", 2.2, 8, fog=0.3)
D.put("hall/chandelier_ice", 0, Y + 16.2, Z, 0, 1.5)
# who is still here
D.put("play/door", 0, 0, -0.8, 180, id="way_out", to="back", name="the Long Gallery", out=True, model="hall/way_out"); D.mark("start", 0, 0, -3.2, 180); D.mark("from_waiting", 0, 0, -3.2, 180); D.mark("gallery_mid", 0, 0, -88, 180)
D.zone("gallery_a", 0, 0, -28, 6, ["courtier", "courtess", "courtier"], 11); D.zone("gallery_b", 0, 0, -52, 6, ["frost_hound", "frost_hound", "courtier", "courtess"], 11); D.zone("gallery_c", 0, 0, -100, 6, ["courtier", "courtier", "courtess", "wraith"], 12, "great")
D.put("play/chest", -4.9, 0, -50.2, 90, id="gallery_chest2", loot=2); D.put("play/chest", 4.9, 0, -117, 270, id="gallery_chest3", loot=2); D.put("play/lore", 4.6, 0, -44, 250, id="lore_speech"); D.put("play/waystone", -4.4, 0, -115.5, 90, id="way_gallery", name="the King's Stair"); D.mark("way_gallery", -2.6, 0, -115.5, 270)
GU = [(2.0, -13.0, 250, "courtier_m", "talk"), (0.9, -13.6, 70, "courtier_f", "fold_arms"), (-2.3, -37, 80, "courtier_f", "receive"), (2.1, -36, 280, "courtier_m", "salute"), (-2.0, -94, 60, "courtier_m", "cough"), (2.4, -110, 300, "courtier_f", "talk"), (1.3, -111, 120, "courtier_m", "nod")]
for i, (x, z, w, md, ps) in enumerate(GU): D.put("play/npc", x, 0, z, w, who="guest", model=md, pose=ps, freeze=round(float(q.uniform(0.2, 0.8)), 2), id="guest_g%d" % i, g="!hour:orrin")
for i in range(1, n, 2): D.probe(0, 6.5, zc(i), 14, 15, 18)
D.probe(0, Y + 7, Z, 36, 18, 36)
D.save(dict(title="The Long Gallery", start="start"), cell=0.36, gap=1.5, amb="4a70c0", ambe=0.13, rays=128, bounces=3, lift=0.25, gain=1.25)
