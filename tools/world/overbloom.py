"""The Overbloom: a valley where spring was asked to stay for one night and has not been able to leave. Flowers like towers, a hill that was a hedgehog."""
from land import *
from build_kit import *
L = Land("overbloom", 1024, seed=47); L.fields = {}; X, Z = L.X, L.Z
def pt(x, z, yaw, r=0.0, f=0.0): a = math.radians(yaw); return x + r * math.cos(a) + f * math.sin(a), z - r * math.sin(a) + f * math.cos(a)
def face(x, z, tx, tz): return math.degrees(math.atan2(tx - x, tz - z))
CX, CZ = 214, -262; GX, GZ = -446, 66; NX, NZ = -300, 96; MX, MZ = -168, -268; JX, JZ = -52, 252; HX, HZ = 190, 236
# ---------------------------------------------------------------- lie of the land
n1 = L.noise(360, 5, 1); L.H = 34 + n1 * 15 + L.noise(120, 5, 2, warp=26) * 9 + smooth(0.05, 0.9, L.noise(200, 3, 3) + 0.15) * (L.noise(110, 5, 4, ridged=True) + 0.3) * 34
val = np.exp(-((Z - 40) / 170) ** 2) * smooth(-470, -300, X); L.H = L.H * (1 - 0.62 * val) + 24 * 0.62 * val; L.H += smooth(-330, -450, X) * 26; crag = smooth(0.25, 0.65, L.noise(170, 3, 12)); L.terrace(9, 0.72, crag * 0.85); L.rim(398, 108, 92, 0.85)
L.raise_(CX, CZ, 34, 20, 84); L.raise_(MX, MZ, 12, 34, 74); L.erode(70, 0.9); L.crags(6.5, 24)
R, rh = L.river([(-512, -372), (-420, -330), (-330, -214), (-250, -96), (-150, -40), (-40, -34), (70, 4), (150, 74), (262, 76), (352, 20), (430, -10), (512, 4)], width=9, depth=1.8, bank=20, name="the Laggard")
lv = float(np.interp(0.45, np.linspace(0, 1, len(rh)), rh)); L.lake(-40, -30, 46, level=L.at(-40, -34) + 1.55, depth=3.2, bank=24); L.lake(262, 82, 34, level=L.at(262, 76) + 1.5, depth=3.0, bank=20); L.lake(-240, 262, 30, level=L.at(-240, 262) - 0.8, depth=3, bank=20)
for x, z, r, h, f in ((GX, GZ, 16, 62, 44), (NX, NZ, 17, None, 30), (MX, MZ, 13, None, 18), (-122, 118, 19, None, 30), (62, -196, 20, None, 30), (HX, HZ, 20, None, 30), (52, 116, 34, None, 34), (316, 168, 18, None, 28), (366, 352, 24, None, 34), (-352, -40, 14, None, 24), (-330, 330, 18, None, 28), (386, -190, 18, None, 28), (-20, -352, 16, None, 26), (-330, -350, 16, None, 26)): L.flat(x, z, r, h=h, fall=f)
L.flat(JX, JZ, 0, square=(40, 34), fall=26); L.flat(CX, CZ, 40, fall=26); cy = face(CX, CZ, 62, -120)
# ---------------------------------------------------------------- roads
A = lambda *p, w=3.6, n=None, **k: L.road(list(p), w, name=n, **k)
A((GX, GZ), (GX + 14, GZ + 2), (-404, 84), (-352, 104), (-318, 110), (-298, 111), (-274, 104), (-240, 94), (-176, 110), (-122, 118), (-60, 118), (0, 112), (52, 116), w=4.2, n="the Gardeners' Way"); A((52, 116), (60, 70), (52, 44), (40, 8), (34, -40), (44, -110), (62, -196), (110, -214), pt(CX, CZ, cy, 0, 60), pt(CX, CZ, cy, 0, 46), pt(CX, CZ, cy, 0, 33), w=4.2, n="May's Lane")
A((52, 116), (30, 168), (0, 212), (JX + 26, JZ - 30), (JX, JZ - 32), n="Joss's Walk"); A((52, 116), (110, 152), (156, 206), (HX, HZ), (236, 262), (300, 306), (352, 342), n="the Orchard Row"); A((110, 152), (180, 150), (250, 138), (316, 168), n="the Bee Road")
A((-312, 92), (-322, 40), (-352, -40), (-340, -120), (-296, -190), (-232, -238), pt(MX, MZ, 20, 0, 12), n="the Asking Path", w=3.0); A((62, -196), (10, -238), (-60, -262), (-118, -262), pt(MX, MZ, 60, 0, 13), n="the Asking Path", w=3.0); A((-60, -262), (-34, -310), (-20, -352), w=2.6, n="Foxglove Rise")
A((-176, 110), (-214, 178), (-262, 226), (-300, 290), (-330, 330), w=2.8, n="the Snail Path"); webbed = A((250, 138), (286, 137), (318, 110), (336, 66), (354, 14), (368, -40), (384, -120), (386, -190), w=2.8, n="the Webbed Mile"); near = min((math.hypot(p[0] - q[0], p[1] - q[1]), i) for i, p in enumerate(webbed) for q in R)[1]
# ---------------------------------------------------------------- ground cover
f1 = L.noise(90, 4, 20) * 0.5 + 0.5; f2 = L.noise(36, 4, 21) * 0.5 + 0.5; road = smooth(3, 10, L.near_roads()); spots = ((GX, GZ, 14), (NX, NZ, 17), (MX, MZ, 14), (-122, 118, 20), (62, -196, 20), (HX, HZ, 20), (52, 116, 36), (316, 168, 18), (366, 352, 24), (JX, JZ, 46), (CX, CZ, 42), (-352, -40, 13), (-330, 330, 17), (386, -190, 17), (-20, -352, 15), (-330, -350, 15)); plate = np.maximum.reduce([L.blob(x, z, r, 9) for x, z, r in spots])
rv = L.dist(R)[0]; wet = 1 - smooth(6, 26, rv); dry = smooth(9, 18, rv) * (np.hypot(X + 40, Z + 30) > 58) * (np.hypot(X - 262, Z - 82) > 45) * (np.hypot(X + 240, Z - 262) > 40)
wood = smooth(0.42, 0.70, f1 + 0.24 * (f2 - 0.5)) * (1 - plate) * road * dry; L.litter = np.clip(wood * 0.8 + smooth(0.62, 0.9, f2) * 0.5 + L.blob(CX, CZ, 60, 40) * 0.6, 0, 1) * (1 - L.path); L.grass *= 1 - 0.25 * wood
gx, gz = np.abs(X - JX), np.abs(Z - JZ); bed = ((gx % 13 < 2.2) | (gz % 13 < 2.2)) & (gx < 40) & (gz < 33); L.path = np.maximum(L.path, nd.gaussian_filter(bed.astype(float), 0.8) * 0.9); L.grass *= 1 - 0.8 * bed; L.zonepave = L.blob(JX, JZ, 6.5, 2)
# ---------------------------------------------------------------- the gate, and the last sane woman in the Overbloom
yg = face(GX, GZ, NX, NZ); L.put("play/gate", GX, GZ, yg, id="gate_amberwold", to="amberwold", name="The Amberwold", block=6); x, z = pt(GX, GZ, yg, 0, 7); L.mark("from_amberwold", x, z, yg); L.mark("start", x, z, yg)
for r, f, k, s in ((-9, 5, "lily", 0.8), (9.5, 8, "foxglove", 0.75), (-13, 15, "foxglove", 0.9), (14, 20, "daisy", 1.0), (-7, 22, "poppy", 0.8)): x, z = pt(GX, GZ, yg, r, f); L.put("bloom/" + k, x, z, r * 37, s, block=1.5)
cyaw = face(NX, NZ, GX, GZ) ; L.mark("bloom_camp", NX, NZ, cyaw); x, z = pt(NX, NZ, cyaw, 0.0, -4.4); L.put("bloom/camp", x, z, cyaw, block=4); x, z = pt(NX, NZ, cyaw, 0, -0.4); L.put("play/npc", x, z, cyaw, who="nettle"); x, z = pt(NX, NZ, cyaw, -3.6, 1.0); L.put("make/campfire", x, z, id="nettle_fire", block=1.5)
for r, f, k, s in ((5.4, -1.6, "still/trunk", 0.9), (-5.2, -3.2, "props/Barrel", 1), (4.6, 2.6, "props/Crate_Wooden", 1)): x, z = pt(NX, NZ, cyaw, r, f); L.put(k, x, z, r * 50, s, block=1)
for i, (r, f, k, s) in enumerate(((-9, -8, "mushroom", 0.8), (10, -7, "bell", 1.2), (7.6, 6.4, "bell", 1.0), (-8.4, 6, "bell", 1.1), (13, 3, "poppy", 0.7), (-14, 1, "lily", 0.7))): x, z = pt(NX, NZ, cyaw, r, f); L.put("bloom/" + k, x, z, i * 71, s, block=2)
L.put("great/hedgehog", -196, 176, 118, 1.0, -0.8, block=17)
# ---------------------------------------------------------------- three heartblooms, big as barns
for i, (x, z, foes, lv) in enumerate(((-122, 118, ["sporeling"] * 4 + ["mawflower"], 9), (62, -196, ["mawflower", "mawflower", "rot_brute"], 10), (HX, HZ, ["loomspider", "loomspider", "sporeling", "sporeling", "mawflower"], 10))):
    L.put("play/heartbloom", x, z, face(x, z, 52, 40), 1.5, id="heart_%d" % (i + 1), block=6); camp(L, "b_heart%d" % (i + 1), *pt(x, z, face(x, z, 52, 40), 0, 9), 21, foes, lv, fire=False)
    for k, a in enumerate((35, 80, 130, 175, 225, 285, 325)): d = 19 + 3 * math.sin(k * 2.1 + i); L.put("bloom/" + ("lily", "poppy", "daisy", "root", "foxglove", "pitcher", "mushroom")[(k + i * 2) % 7], x + d * math.sin(math.radians(a)), z + d * math.cos(math.radians(a)), a * 3, 0.85 + 0.12 * ((k * 5 + i) % 4), block=3) if L.near_roads()[int(z + d * math.cos(math.radians(a)) + 512), int(x + d * math.sin(math.radians(a)) + 512)] > 4 else None
    for k in range(9): a = k * 40 + 11; d = 8.2 + 2.2 * (k % 3); L.put("deep/vines" if k % 3 == 0 else "bloom/bell", x + d * math.sin(math.radians(a)), z + d * math.cos(math.radians(a)), a, 0.7 + 0.15 * (k % 3), block=1)
# ---------------------------------------------------------------- the Cradle
L.put("great/cradle", CX, CZ, cy, 1.0, id="cradle_dome", block=46); x, z = pt(CX, CZ, cy, 0, 38); L.mark("cradle_door", x, z, cy); x, z = pt(CX, CZ, cy, 0, 27.4); L.put("play/door", x, z, cy, 1.0, 0.6, id="cradle_door", to="cradle", name="The Cradle", lock="q:mother_of_may>=4", shut="The roots will not part while a Heartbloom still beats.")
for i, (r, f) in enumerate(((-9, 37), (9, 37), (-10, 48), (10, 48), (-9, 59), (9, 59))): x, z = pt(CX, CZ, cy, r, f); L.put("bloom/bell", x, z, i * 77, 1.5, block=1.5)
for i in range(3): x, z = pt(CX, CZ, cy, 0, 44 + 12 * i); L.put("bloom/vine_arch", x, z, cy, 1.15, block=3.5)
for i in range(16):
    a = cy + 40 + i * 280 / 15; d = 50 + 7 * math.sin(i * 2.3); x, z = pt(CX, CZ, a, 0, d); L.put("bloom/" + ("lily", "foxglove", "daisy", "poppy")[i % 4], x, z, i * 67, 1.0 + 0.3 * math.sin(i * 1.7), block=3)
# ---------------------------------------------------------------- the hill where people came to ask
sy = face(MX, MZ, -20, -60); L.put("bloom/mercy_shrine", MX, MZ, sy, 1.0, block=5); x, z = pt(MX, MZ, sy, 0, 3.6); L.mark("mercy_shrine", x, z, sy); x, z = pt(MX, MZ, sy, 3.9, 2.2); L.put("play/lore", x, z, sy, id="lore_mercies")
for i in range(9): a = sy + 60 + i * 30; x, z = pt(MX, MZ, a, 0, 9.6 + math.sin(i * 1.9)); L.put("make/standing_stone" if i % 3 == 1 else "bloom/bell", x, z, i * 50, 0.7 + 0.1 * (i % 4), block=1.2)
# ---------------------------------------------------------------- Joss's garden: beds in rows, and the rows long since stopped listening
for i in range(-2, 3):
    for k in (-1, 1):
        if abs(i) == 0: continue
        L.put("bloom/hedge", JX + i * 13 - 3.6 * np.sign(i), JZ + k * 11, 90 if i % 2 else 0, 1.0, block=2); L.put("bloom/hedge", JX + i * 13 - 3.6 * np.sign(i), JZ + k * 24, 0 if i % 2 else 90, 1.0, block=2)
for sx in (-1, 1): [L.put("bloom/hedge", JX + sx * 43, JZ - 30 + 4 * i, 90, 1.0, block=1.5) for i in range(16)]; [L.put("bloom/hedge", JX + sx * (8 + 4 * i), JZ - 35, 0, 1.0, block=1.5) for i in range(9)]
[L.put("bloom/trellis", JX - 40 + 3.1 * i, JZ + 35, 0, 1.0, block=1) for i in range(27) if abs(i - 13) > 2]; L.put("bloom/vine_arch", JX, JZ - 35, 0, 1.1, block=4); L.put("bloom/vine_arch", JX, JZ + 35, 0, 1.1, block=4); L.put("bloom/statue", JX, JZ, 180, 1.1, block=2.5)
x, z = JX + 5.6, JZ - 8.6; L.put("play/npc", x, z, 200, who="gardener"); L.put("play/lore", JX + 9.4, JZ - 6.6, 200, id="lore_daybook"); L.put("props/Bucket_Wooden_1", x + 1.4, z + 0.8, 0)
for i in range(5): L.put("still/bench", JX + (-7.4 if i % 2 else 7.4), JZ + 6 - 3 * i, 90 if i % 2 else 270, 1.0, block=1) if i in (0, 1) else None
r = random.Random(4)
for i in range(30): x, z = JX + r.uniform(-38, 38), JZ + r.uniform(-30, 31); L.put("bloom/" + r.choice(("poppy", "daisy", "bell", "bell", "lily")), x, z, r.random() * 360, r.uniform(0.32, 0.62), block=1.0) if abs(x - JX) > 6 and math.hypot(x - JX, z - JZ) > 11 else None
# ... and the glasshouse, and in the glasshouse, what he put down
gx_, gz_ = JX - 6, JZ + 74; L.flat(gx_, gz_, 0, square=(9, 7), fall=18); L.put("bloom/glasshouse", gx_, gz_, 180, 1.35, block=9); L.put("play/key", gx_ + 1.6, gz_ + 1.4, 30, 1.0, 0.65, id="prune_knife", quest="gardeners_apology", step=2, name="the Queen's pruning knife", item="knife"); camp(L, "b_glass", gx_, gz_ - 17, 13, ["loomspider", "loomspider", "mawflower"], 10, fire=False); L.road([(JX, JZ + 35), (JX - 2, JZ + 50), (gx_, gz_ - 9)], 2.6, name="Joss's Walk")
# ---------------------------------------------------------------- Maybury, which had a flower show
for a in ((34, 92, 70, 6, 8, 2, "bloom_inn", 0.0), (28, 132, 100, 4, 6, 2, None, 0.5), (78, 94, 290, 6, 6, 2, None, 0.55), (84, 128, 250, 6, 8, 2, None, 0.0), (58, 148, 190, 4, 6, 1, None, 0.6), (70, 74, 340, 4, 6, 2, None, 0.0)): house(L, a[0], a[1], a[2], a[3], a[4], a[5], seed=int(a[0] + a[1] * 2), name=a[6], ruin=a[7], lights=False, chimney=a[7] == 0)
for x, z, y, s in ((38, 104, 20, 0.7), (72, 108, 80, 0.62), (46, 136, 140, 0.6), (66, 88, 30, 0.7)): L.put("bloom/root", x, z, y, s, block=2)
for k, x, z, s in (("lily", 44, 84, 0.9), ("daisy", 90, 112, 1.1), ("foxglove", 20, 112, 1.0), ("poppy", 66, 138, 0.8), ("mushroom", 96, 142, 0.9), ("pitcher", 40, 150, 0.9)): L.put("bloom/" + k, x, z, x * 7, s, block=2)
L.put("make/well", 56, 112, 0, block=2.5); L.put("make/market", 62, 122, 200, block=3); L.put("make/market", 46, 119, 30, block=3); clutter(L, 60, 118, 9, ["props/Barrel", "props/Crate_Wooden", "props/Bucket_Wooden_1"], 7, 6); camp(L, "b_maybury", 58, 110, 22, ["linger", "linger_f", "linger", "sporeling", "sporeling"], 9, chest=2, fire=False)
# ---------------------------------------------------------------- the beekeeper, who has had no news
bx, bz = 316, 168; [L.put("bloom/hives", x, z, y, 1.0, block=2.5) for x, z, y in ((bx - 5, bz - 7, 10), (bx + 2.5, bz - 9, 350), (bx + 9, bz - 5, 320))]; L.put("play/npc", bx + 1.0, bz - 4.6, 185, who="beekeeper"); L.put("play/lore", bx - 7.6, bz - 2.0, 40, id="lore_hive"); L.put("make/tent", bx + 11, bz + 6, 240, block=3); [L.put("bloom/daisy", bx + 15 * math.sin(i * 1.05), bz + 15 * math.cos(i * 1.05), i * 60, 0.5 + 0.1 * (i % 3), block=1.5) for i in range(6)]
# ---------------------------------------------------------------- water, and things to walk on it by
yb = face(52, 44, 40, 8); hb = 0.0
for (x, z), d in (((47.2, 27), (52, 44, 40, 8)), ((-300, -178), (-340, -120, -296, -190)), (tuple(webbed[near]), (*webbed[near - 2], *webbed[near + 2]))): L.put("make/bridge", x, z, face(*d) + 90, 1.15, 0.0, block=6)
r = random.Random(8)
for cx, cz, R_, n in ((-40, -30, 40, 15), (262, 82, 28, 9), (-240, 262, 24, 8)):
    lvl = [w for w in L.water if w.get("x") == cx][0]["level"]
    for i in range(n): a = i * 2.4; d = R_ * math.sqrt((i + 0.7) / n); L.over("bloom/lilypad", cx + d * math.cos(a), cz + d * math.sin(a), lvl - 0.02, r.random() * 360, r.uniform(0.6, 1.25))
# ---------------------------------------------------------------- fights
camp(L, "b_path", -372, 98, 15, ["sporeling"] * 3, 8, fire=False); camp(L, "b_ford", 36, -70, 17, ["mawflower", "sporeling", "sporeling", "sporeling"], 9, fire=False); camp(L, "b_shade", -352, -40, 15, ["rot_brute", "sporeling", "sporeling"], 10, chest=2, fire=False); camp(L, "b_snail", -330, 330, 18, ["rot_brute", "rot_brute"], 11, tier="great", chest=3, fire=False)
camp(L, "b_web", 386, -190, 18, ["loomspider"] * 4, 11, tier="great", chest=3, fire=False); camp(L, "b_rise", -20, -352, 16, ["mawflower", "mawflower", "loomspider"], 11, chest=2, fire=False); camp(L, "b_far", -330, -350, 17, ["rootboar", "rootboar", "rot_brute"], 11, tier="great", chest=3, tents=2); camp(L, "b_orchard", 292, 300, 16, ["rootboar", "rootboar", "sporeling", "sporeling"], 10, fire=False)
camp(L, "b_lane", *pt(CX, CZ, cy, 0, 74), 16, ["rot_brute", "mawflower", "sporeling", "sporeling"], 11, fire=False); camp(L, "b_first", 366, 352, 23, ["firstborn"], 14, tier="elite", chest=3, fire=False)
for i in range(11): a = i * 360 / 11 + 8; x, z = 366 + 27 * math.sin(math.radians(a)), 352 + 27 * math.cos(math.radians(a)); L.put("bloom/" + ("pitcher", "root", "lily", "mushroom")[i % 4], x, z, a, 1.0 + 0.2 * (i % 3), block=3) if L.near_roads()[int(z + 512), int(x + 512)] > 5 else None
# ---------------------------------------------------------------- waystones and secrets
for nm, x, z, t in (("nettle", NX + 12, NZ + 12, "Nettle's Leaf"), ("maybury", 42, 124, "Maybury"), ("garden", JX + 6, JZ - 42, "Joss's Garden"), ("asking", MX + 16, MZ + 15, "The Asking Hill"), ("cradle", *pt(CX, CZ, cy, 14, 66), "May's Lane")): L.put("play/waystone", x, z, 0, id="way_" + nm, name=t, block=2); L.mark("way_" + nm, x + 1.8, z + 1.8, 45)
for i, (x, z) in enumerate(((-214, 206), (-6, -88), (-250, -290), (344, 214), (130, -330))): L.put("play/whisperstone", x, z, i * 70, id="whisper_o%d" % (i + 1), block=1.5)
for i, (x, z) in enumerate(((-390, 130), (-270, 20), (-90, 60), (110, 60), (10, 300), (250, 200), (-120, -330), (300, -330), (410, 90), (-400, -210))): L.put("play/dig", x, z, i * 40, id="dig_o%d" % i)
for i, (x, z, t, u) in enumerate(((-342, 128, 1, None), (-226, 60, 1, None), (92, 104, 2, None), (JX - 34, JZ + 28, 2, "motherwort"), (-268, 286, 2, None), (-420, -110, 2, None), (140, -150, 2, None), (300, -262, 3, None), (424, 250, 2, None), (232, 330, 3, None), (-60, -190, 2, None), (-410, 280, 3, None), (30, 384, 3, None))): L.put("play/chest", x, z, i * 77, id="chest_o%d" % i, loot=t, block=1.5, **({"uniq": u} if u else {}))
for i, (k, x, z) in enumerate((("honeydew", -262, 118), ("honeydew", -20, 140), ("honeydew", 300, 190), ("honeydew", 120, 180), ("glowspore", -80, -60), ("glowspore", 20, -140), ("glowspore", -360, -60), ("glowspore", -340, 300), ("glowspore", 150, -200), ("mourncap", -100, 200), ("mourncap", 260, 30), ("ironroot", -200, -160), ("ironroot", 380, -150), ("snowbell", MX - 10, MZ - 12), ("wailvine", 340, 330), ("wailvine", -20, -330), ("wailvine", 100, 280))): L.put("play/herb", x, z, i * 31, kind=k, id="herb_o%d" % i)
L.put("play/lucan_letter", -350, -26, 140, id="letter_3")
# ---------------------------------------------------------------- flowers like towers, and woods the wrong colours
tall = np.clip(smooth(0.50, 0.85, L.noise(70, 3, 40) * 0.5 + 0.5), 0, 1) * (1 - plate) * road * dry; q = np.random.default_rng(6); P = []
for i in range(4000):
    x, z = q.uniform(-440, 440, 2)
    if q.random() > tall[int(z + 512), int(x + 512)] or L.slope()[int(z + 512), int(x + 512)] > 0.8 if i == 0 else q.random() > tall[int(z + 512), int(x + 512)]: continue
    if any((x - a) ** 2 + (z - b) ** 2 < 15 ** 2 for a, b in P): continue
    P.append((x, z))
    if len(P) >= 150: break
[L.put("bloom/" + ("lily", "poppy", "daisy", "foxglove", "lily", "mushroom", "fern", "poppy", "root", "pitcher")[i % 10], x, z, i * 83, 0.8 + 0.7 * q.random(), -0.15, block=2.5) for i, (x, z) in enumerate(P)]
L.scatter({"nature/CommonTree_1": 2, "nature/CommonTree_2": 2, "nature/CommonTree_3": 2, "nature/TwistedTree_1": 1, "nature/TwistedTree_2": 1, "nature/TwistedTree_4": 1}, np.clip(wood * 0.8 + 0.03 * road * dry * (1 - plate), 0, 1), 9.5, (0.9, 1.9), 0.8, seed=1)
L.scatter({"bloom/fern": 1}, np.clip(wood * 0.45 + 0.10 * wet, 0, 1) * (1 - plate) * road * dry, 10.0, (0.45, 1.0), 0.8, seed=2); L.scatter({"nature/Bush_Common": 2, "nature/Bush_Common_Flowers": 3, "nature/Plant_1_Big": 1, "nature/Plant_7_Big": 1}, np.clip(wood * 0.5 + 0.16, 0, 1) * (1 - plate) * road * dry, 5.0, (0.8, 1.7), 0.8, seed=3)
L.scatter({"nature/Flower_3_Group": 1, "nature/Flower_4_Group": 1, "nature/Clover_1": 1, "nature/Fern_1": 1}, np.clip(0.35 + 0.4 * f2, 0, 1) * (1 - 0.6 * plate) * road * dry, 3.4, (0.9, 1.6), 0.8, seed=4); L.scatter({"nature/Rock_Medium_1": 1, "nature/Rock_Medium_2": 1, "nature/Rock_Medium_3": 1}, np.clip(0.04 + 0.4 * smooth(0.5, 0.9, L.slope()), 0, 0.5) * (1 - plate) * road, 9, (0.5, 2.4), 1.7, seed=6, sink=-0.35)
L.scatter({"nature/Mushroom_Common": 2, "nature/Mushroom_Laetiporus": 1}, wood * 0.4 * (1 - plate), 5.0, (1.0, 2.6), 0.8, seed=7)
L.save(dict(title="The Overbloom", ground="overbloom", music="overbloom", start="start", places=[["Nettle's Leaf", NX, NZ], ["The Hedgehog", -196, 176], ["Maybury", 56, 112], ["Joss's Garden", JX, JZ], ["The Glasshouse", gx_, gz_], ["The Asking Hill", MX, MZ], ["Lily Mere", -40, -30], ["The Cradle", CX, CZ], ["The Hives", bx, bz], ["The Webbed Mile", 380, -110], ["Foxglove Rise", -20, -352], ["The Firstborn's Bed", 366, 352], ["The Amberwold", GX - 12, GZ]], sward=[["blade", 0.35, 200, 34.0, 0.0, 0.52, 0.18, 0.0, 1.0], ["clump", 0.92, 210, 96.0, 32.0, 0.62, 0.26, 0.0, 1.0], ["leaf", 0.55, 110, 30.0, 0.0, 0.18, 0.30, 1.0, 0.7], ["flower", 0.95, 100, 56.0, 0.0, 0.56, 0.42, 0.0, 0.36]], waterlook=dict(shallow="5f9a78", deep="123a38", foam_col="f0f4dc")), dict(base="8fae58", litter="c88aa0", path="d8c89a", rock="8a907c", water="5f9a92", tree="c85a88"))
