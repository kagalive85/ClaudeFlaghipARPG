"""The Glassnoon: a desert where it has been midday for three hundred and eleven years. Two regiments, one ridge, one dry well, and a palace full of mirrors."""
from land import *
from build_kit import *
L = Land("glassnoon", 1024, seed=63); L.fields = {}; X, Z = L.X, L.Z
def pt(x, z, yaw, r=0.0, f=0.0): a = math.radians(yaw); return x + r * math.cos(a) + f * math.sin(a), z - r * math.sin(a) + f * math.cos(a)
def face(x, z, tx, tz): return math.degrees(math.atan2(tx - x, tz - z))
GX, GZ = -398, -404; TX, TZ = -132, -18; RX, RZ = 30, 6; BX, BZ = 194, 42; WX, WZ = 74, -262; PX, PZ = 268, 336; HX, HZ = -214, 236; DX, DZ = -342, 60; SX, SZ = -252, -208; CX, CZ = 356, -346; YX, YZ = 372, -92; MX, MZ = 96, 210; FX, FZ = -30, 372
# ---------------------------------------------------------------- lie of the land: dunes combed by a wind that has since stopped, and red tables of rock
n1 = L.noise(380, 5, 1); L.H = 30 + n1 * 13; w = L.noise(170, 3, 9) * 60; u = (X * 0.82 + Z * 0.57 + w) / 46; dune = (np.abs(((u + 0.2 * np.sin(Z * 0.02)) % 1) - 0.62) / 0.62); dune = np.where((u % 1) < 0.62, (u % 1) / 0.62, 1 - ((u % 1) - 0.62) / 0.38); L.H += nd.gaussian_filter(dune, 1.7) * 7.5 * (0.36 + 0.64 * smooth(-0.35, 0.5, L.noise(210, 3, 10) + 0.15))
mesa = smooth(0.22, 0.30, L.noise(190, 4, 4, warp=30)) ; far = smooth(170, 300, np.hypot(X, Z)); L.H += mesa * far * (24 + 12 * L.noise(90, 3, 5)); L.terrace(8, 0.78, mesa * far * 0.9); L.rim(396, 110, 96, 0.8)
# the ridge everybody wants: a long hog's back running north-south, with a camp in the lee of either side
rd = np.abs(X - RX - 14 * np.sin(Z * 0.018)); L.H += (1 - smooth(6, 62, rd)) * 15 * (1 - smooth(130, 190, np.abs(Z - 10))); L.erode(26, 0.4); L.crags(8.0, 30, ledge=7.5)
for x, z, r, h, f in ((GX, GZ, 15, 44, 40), (TX, TZ, 20, 24, 34), (RX, RZ, 17, None, 22), (BX, BZ, 24, 24, 34), (WX, WZ, 17, 30, 40), (HX, HZ, 20, None, 34), (DX, DZ, 16, None, 30), (SX, SZ, 13, None, 28), (CX, CZ, 26, None, 36), (YX, YZ, 27, 26, 36), (MX, MZ, 24, 16, 34), (FX, FZ, 44, 14, 40), (-398, 330, 17, None, 28), (-60, 262, 16, None, 28), (230, -210, 16, None, 28), (400, 190, 16, None, 28), (-190, -372, 16, None, 28)): L.flat(x, z, r, h=h, fall=f)
py = face(PX, PZ, MX, MZ); L.flat(PX, PZ, 0, square=(58, 40), h=46, fall=34, yaw=py)
# ---------------------------------------------------------------- roads
A = lambda *p, w=3.8, n=None, **k: L.road(list(p), w, name=n, **k); av = [pt(PX, PZ, py, 0, f) for f in (120, 92, 64, 40)]
A((GX, GZ), (GX + 16, GZ + 18), (-346, -330), (-300, -262), pt(SX, SZ, 110, 0, 8), (-206, -146), (-166, -82), (TX, TZ), w=4.4, n="the Noonday Road"); A((TX, TZ), (-84, -6), (-34, 2), (RX, RZ), (92, 12), (146, 32), (BX, BZ), w=4.4, n="the Line of Advance")
A(pt(SX, SZ, 110, 0, 8), (-176, -236), (-96, -262), (-10, -250), (WX, WZ), pt(WX, WZ, face(WX, WZ, -10, -250), -2, -9), pt(WX, WZ, face(WX, WZ, -10, -250), -2, -17), pt(WX, WZ, face(WX, WZ, -10, -250), -2, -27), (150, -292), (238, -316), (320, -344), n="the Well Road", w=3.2); A((BX, BZ), (262, 4), (320, -46), (YX - 26, YZ + 12), n="the Bone Road", w=3.2)
A((BX, BZ), (196, 110), (160, 168), (MX + 24, MZ), n="the Mirage Track", w=3.2); A((160, 168), av[0], av[1], av[2], av[3], w=7.0, level=0.8, shoulder=14, n="the Avenue of Looking"); A((TX - 5, TZ + 5), (-144, -3), (-156, 2), (-206, 16), (-270, 48), (DX + 5, DZ), n="the Sundial Track", w=3.0); A((DX + 5, DZ + 4), (-318, 130), (-262, 200), (HX + 6, HZ - 14), n="the Prince's Progress", w=3.0)
A((HX + 10, HZ + 6), (-140, 262), (-60, 262), (0, 236), (MX - 24, MZ + 4), n="the Scarab Dunes", w=2.8); A((-60, 262), (-44, 310), (FX, FZ - 40), n="the Looking Flat", w=2.8)
L.zonepave = np.maximum(np.maximum(L.blob(FX, FZ, 40, 12), L.dist(av)[0] < 3.6), L.blob(*pt(PX, PZ, py, 0, 30), 24, 8)); L.zonepave = np.maximum(L.zonepave, np.maximum.reduce([L.blob(x, z, r, 4) * (L.noise(9, 2, 40 + i) > -0.12) for i, (x, z, r) in enumerate(((-20, -44, 9), (52, 48, 8), (78, -40, 10), (-60, 40, 7), (4, 70, 11), (120, -14, 7), (-96, -70, 6), (40, -96, 9), (356, -346, 20), (-190, -372, 10)))]))
# ---------------------------------------------------------------- ground cover
f1 = L.noise(90, 4, 20) * 0.5 + 0.5; f2 = L.noise(36, 4, 21) * 0.5 + 0.5; road = smooth(3, 10, L.near_roads()); spots = ((GX, GZ, 14), (TX, TZ, 30), (RX, RZ, 22), (BX, BZ, 32), (WX, WZ, 17), (HX, HZ, 20), (DX, DZ, 15), (SX, SZ, 12), (CX, CZ, 27), (YX, YZ, 30), (MX, MZ, 24), (FX, FZ, 48), (-398, 330, 16), (-60, 262, 16), (230, -210, 16), (400, 190, 16), (-190, -372, 16), (PX, PZ, 74))
plate = np.maximum.reduce([L.blob(x, z, r, 9) for x, z, r in spots]); war = np.exp(-((X - 30) / 130) ** 2 - ((Z - 6) / 110) ** 2); L.litter = np.clip(war * 0.9 + smooth(0.6, 0.85, f2) * 0.6, 0, 1) * (1 - L.path); L.grass *= smooth(0.48, 0.74, f1) * 0.5 * (1 - war) * (1 - plate)
# ---------------------------------------------------------------- the gate, and a man who sells shade
yg = face(GX, GZ, -346, -330); L.put("play/gate", GX, GZ, yg, id="gate_amberwold", to="amberwold", name="The Amberwold", block=6); x, z = pt(GX, GZ, yg, 0, 7); L.mark("from_amberwold", x, z, yg); L.mark("start", x, z, yg)
for r, f, k in ((-7.5, 3, "noon/pillar"), (7.5, 3, "noon/pillar_broken"), (-8.5, 13, "noon/pillar_broken"), (8.5, 13, "noon/pillar")): x, z = pt(GX, GZ, yg, r, f); L.put(k, x, z, yg + r * 5, 1.0, block=2)
sy = 110; L.put("noon/stall", SX, SZ, sy, 1.0, block=2); x, z = pt(SX, SZ, sy, 0.4, 1.5); L.put("play/npc", x, z, sy, who="sabbas"); [L.put("noon/palm", *pt(SX, SZ, sy, r, f), r * 40, s, block=1.5) for r, f, s in ((-6, -5, 1.0), (7, -7, 0.85), (-9, 3, 0.75))]; L.put("props/Barrel", *pt(SX, SZ, sy, -2.2, -0.6), 0)
# ---------------------------------------------------------------- the Sunward Third
ty = face(TX, TZ, SX, SZ); L.mark("noon_trench", TX, TZ, ty); x, z = pt(TX, TZ, ty, 0, 0); L.put("play/npc", x, z, ty, who="isaura"); x, z = pt(TX, TZ, ty, 0, -5.6); L.put("noon/dugout", x, z, ty, block=5); x, z = pt(TX, TZ, ty, 4.4, -2.6); L.put("play/lore", x, z, ty + 20, id="lore_casualty")
def line(cx, cz, yaw, n, skip=()):   # a parapet facing the enemy
    for i in range(n):
        if i in skip: continue
        L.put("noon/bags", *pt(cx, cz, yaw, (i - (n - 1) / 2) * 3.9, 0.8 * math.sin(i * 1.7)), yaw + 180 + 6 * math.sin(i * 2.3), 1.0, block=1.5)
e = 84; line(-92, -14, e, 12, (5, 6)); line(-64, 4, e, 9, (4,)); line(146, 30, e + 180, 12, (5, 6)); line(116, 10, e + 180, 9, (4,))
for x, z, y, k, s in ((-150, 10, 40, "tent_red", 1), (-162, -6, 120, "tent_red", 1), (-142, -46, 200, "tent_red", 1), (-118, 18, 60, "tent_red", 0.85), (216, 60, 250, "tent_blue", 1), (222, 38, 280, "tent_blue", 1), (206, 18, 300, "tent_blue", 1), (190, 70, 200, "tent_blue", 0.85)): L.put("noon/" + k, x, z, y, s, block=5)
for i, (x, z) in enumerate(((-90, -38), (-88, 12), (-64, -14), (-120, -40), (-154, -26), (-60, 24))): L.put("noon/banner_red", x, z, e + 180 + i * 9, 1, block=1)
for i, (x, z) in enumerate(((148, 6), (144, 54), (118, -10), (176, 24), (210, 30), (114, 30))): L.put("noon/banner_blue", x, z, e + i * 9, 1, block=1)
for x, z, y, k in ((-100, -28, e, "noon/ballista"), (-98, 6, e, "noon/ballista"), (156, 14, e + 180, "noon/ballista"), (154, 48, e + 180, "noon/ballista")): L.put(k, x, z, y, 1.1, block=3)
L.put("noon/tea", -146, -22, 70, 1.0, block=3); L.put("play/npc", -143.4, -20.2, 70, who="tibb"); L.put("make/campfire", -138, -32, block=2, id="noon_fire"); L.put("play/lore", 200, 34, 300, id="lore_articles"); L.put("play/npc", 192.5, 36.5, 250, who="corvane", g="flag:peace"); clutter(L, -154, -14, 7, ["props/Barrel", "props/Crate_Wooden", "props/Bucket_Wooden_1"], 8, 4); clutter(L, 208, 46, 8, ["props/Barrel", "props/Crate_Wooden", "make/shield_ground", "make/spears"], 9, 5)
# the ridge itself: eleven thousand assaults' worth of what is left behind
L.mark("noon_ridge", RX, RZ, 6); r = random.Random(3)
for i in range(74):
    x, z = 28 + r.gauss(0, 44), 6 + r.gauss(0, 52); k = r.choice(("make/spears", "make/spears", "make/shield_ground", "make/war_banner", "arms/spear_noon", "arms/shield_noon", "props/Barrel", "noon/shard_c", "make/drywall"))
    if math.hypot(x - RX, z - RZ) > 14 and L.near_roads()[int(z + 512), int(x + 512)] > 3: L.put(k, x, z, r.random() * 360, r.uniform(0.8, 1.15) * (0.35 if "shard" in k else 1), 0.0 if not k.startswith("arms") else 0.12, block=1.2)
for x, z, y in ((4, -66, 20), (62, 76, 200), (-8, 60, 100), (84, -58, 300)): L.put("noon/ballista", x, z, y, 1.0, 0.0, block=3)
x, z = -40, 96; L.put("play/npc", x, z, 120, who="private"); L.put("make/tent", x - 3.4, z + 2, 200, block=3); L.put("noon/bags", x + 2.6, z - 1.8, 130, block=1.5)
# ---------------------------------------------------------------- the well
wy = face(WX, WZ, -10, -250) ; L.mark("dry_well", WX, WZ, wy); x, z = pt(WX, WZ, wy, 0, -1.4); L.put("noon/well", x, z, wy + 20, 1.0, block=2.5); x, z = pt(WX, WZ, wy, -2, -17); L.put("noon/split_rock", x, z, wy + 8, 1.0, block=9); [L.put("noon/palm", *pt(WX, WZ, wy, r_, f_), r_ * 31, s_, block=1.5) for r_, f_, s_ in ((-8, -2, 1.1), (9.5, -4, 0.95), (10.5, 2, 0.8), (-10, 6, 0.9))]
# ---------------------------------------------------------------- the sundial, the Prince's opinion of himself, and the Looking Flat
L.put("noon/sundial", DX, DZ, 0, 1.0, block=7); L.put("play/lore", DX + 7.4, DZ - 3, 300, id="lore_sundial"); hy = face(HX, HZ, -270, 140); L.put("great/halcyon_head", HX, HZ, hy, 1.0, -0.5, block=12); [L.put("noon/pillar_broken", *pt(HX, HZ, hy, r_, f_), r_ * 21, 1.1, block=3) for r_, f_ in ((-15, 9), (16, 6), (-13, -10))]
for i in range(12): a = i * 30 + 12; L.put("noon/" + ("shard_a", "shard_c", "shard_b", "wave")[i % 4], FX + (46 + 5 * (i % 3)) * math.sin(math.radians(a)), FZ + (46 + 5 * (i % 3)) * math.cos(math.radians(a)), a + 180, 0.9 + 0.25 * (i % 3), -0.2, block=5)
# ---------------------------------------------------------------- the palace
L.put("great/sun_palace", PX, PZ, py, 1.0, id="sun_palace", block=62); x, z = pt(PX, PZ, py, 0, 19.6); L.mark("mirror_door", x, z, py); x, z = pt(PX, PZ, py, 0, 8.9); L.put("play/door", x, z, py, 1.0, 3.0, id="mirror_door", to="mirrors", name="The Hall of Mirrors", model="none", lock="q:the_noon_prince>=3", shut="It is hard to knock over the noise of a war.")
for i in range(5):
    for sx in (-1, 1): L.put("noon/obelisk" if i % 2 == 0 else "hall/lamp_sun", *pt(PX, PZ, py, sx * 9.5, 40 + 18 * i), py, 1.0 if i % 2 == 0 else 1.3, block=2)
for sx in (-1, 1): L.put("noon/palm", *pt(PX, PZ, py, sx * 26, 30), sx * 40, 1.2, block=1.5); L.put("noon/palm", *pt(PX, PZ, py, sx * 38, 26), sx * 90, 1.05, block=1.5); L.put("hall/lamp_sun", *pt(PX, PZ, py, sx * 15, 24), py, 1.2, block=1); L.put("hall/broken_mirror", *pt(PX, PZ, py, sx * 20, 40), py + sx * 24, 1.2, block=3)
# ---------------------------------------------------------------- bones, a dry oasis, arches and glass
L.put("great/wyrm_bones", YX, YZ, face(YX, YZ, 320, -46) + 20, 1.15, -0.6, block=16); [L.put("noon/palm", MX + d * math.sin(a), MZ + d * math.cos(a), a * 57, s, block=1.5) for a, d, s in ((0.3, 17, 1.1), (1.1, 20, 0.9), (2.0, 16, 1.2), (2.9, 21, 1.0), (3.8, 18, 0.85), (5.2, 19, 1.15))]; [L.put("noon/cactus", MX + d * math.sin(a), MZ + d * math.cos(a), a * 77, s, block=1) for a, d, s in ((0.7, 13, 1.0), (2.5, 12, 0.8), (4.4, 14, 1.2))]; L.put("still/boat", MX + 3, MZ - 2, 50, 1.0, 0.2, block=3)
for x, z, y, s in ((-296, -120, 60, 1.0), (-20, -330, 20, 1.2), (330, 60, 110, 1.1), (-120, 340, 150, 1.0)): L.put("noon/arch", x, z, y, s, -0.4, block=10)
r = random.Random(12)
for i in range(62):
    x, z = r.uniform(-430, 430), r.uniform(-430, 430)
    if plate[int(z + 512), int(x + 512)] > 0.05 or L.near_roads()[int(z + 512), int(x + 512)] < 8 or war[int(z + 512), int(x + 512)] > 0.5: continue
    L.put("noon/" + r.choice(("shard_a", "shard_b", "shard_c", "wave", "wave", "shard_c")), x, z, r.random() * 360, r.uniform(0.7, 1.6), -0.4, block=5)
for i in range(46):
    x, z = r.uniform(-420, 420), r.uniform(-420, 420)
    if plate[int(z + 512), int(x + 512)] > 0.05 or L.near_roads()[int(z + 512), int(x + 512)] < 5: continue
    L.put("noon/" + r.choice(("cactus", "cactus", "palm")), x, z, r.random() * 360, r.uniform(0.7, 1.25), -0.1, block=1.5)
# ---------------------------------------------------------------- fights. The battle zones hold both regiments, who hate each other slightly more than you
wr = dict(g="!flag:peace", war=True)
for i, (x, z, r_, L_, lv) in enumerate(((-24, -46, 24, ["legionary", "legionary", "legionary", "acolyte"], 10), (70, 50, 24, ["legionary", "legionary", "legionary", "acolyte"], 10), (66, -70, 22, ["legionary", "legionary", "acolyte", "acolyte"], 11), (-18, 76, 22, ["legionary", "legionary", "legionary"], 10))): camp(L, "battle_%d" % (i + 1), x, z, r_, L_, lv, fire=False, **wr)
camp(L, "g_road", -322, -300, 15, ["glass_scarab", "glass_scarab"], 9, fire=False); camp(L, "g_shade", -180, -110, 15, ["glass_scarab"] * 3, 10, fire=False); camp(L, "g_well", WX - 34, WZ + 12, 16, ["sand_wyrm", "glass_scarab"], 10, chest=2, fire=False); camp(L, "g_dial", DX + 26, DZ - 26, 15, ["glass_scarab", "glass_scarab", "acolyte"], 10, fire=False)
camp(L, "g_tea", -60, 262, 17, ["glass_scarab"] * 5, 11, fire=False); camp(L, "g_bones", YX, YZ, 25, ["sand_wyrm", "sand_wyrm"], 12, tier="great", chest=3, fire=False); camp(L, "g_flat", FX, FZ, 30, ["sand_wyrm", "glass_scarab", "glass_scarab", "glass_scarab"], 12, tier="great", chest=3, fire=False); camp(L, "g_mirage", MX, MZ, 18, ["legionary", "legionary", "acolyte", "legionary"], 11, chest=2, fire=False)
camp(L, "g_table", -398, 330, 17, ["acolyte", "acolyte", "legionary", "legionary", "legionary"], 12, tier="great", chest=3, tents=0, fire=False); camp(L, "g_north", -190, -372, 16, ["sand_wyrm", "sand_wyrm"], 11, chest=2, fire=False); camp(L, "g_south", 400, 190, 16, ["glass_scarab", "glass_scarab", "glass_scarab", "sand_wyrm"], 12, tier="great", chest=3, fire=False); camp(L, "g_break", 230, -210, 16, ["legionary", "legionary", "acolyte"], 11, chest=2, fire=False)
camp(L, "g_avenue", *pt(PX, PZ, py, 0, 84), 18, ["legionary", "legionary", "acolyte", "acolyte"], 12, tier="great", fire=False); camp(L, "g_colossus", CX, CZ, 25, ["glass_colossus"], 15, tier="elite", chest=3, fire=False)
for i in range(9): a = i * 40 + 20; x, z = CX + 29 * math.sin(math.radians(a)), CZ + 29 * math.cos(math.radians(a)); L.put("noon/" + ("shard_a", "shard_b", "wave")[i % 3], x, z, a, 1.0 + 0.2 * (i % 4), -0.3, block=4) if L.near_roads()[int(z + 512), int(x + 512)] > 6 else None
L.put("play/key", -60, 262, 30, 1.0, id="tea_chest", quest="tea_at_battle", step=2, name="the last of the tea", item="tea", model="noon/chest")
# ---------------------------------------------------------------- waystones and secrets
for nm, x, z, t in (("shade", SX - 8, SZ - 9, "The Only Shade"), ("sunward", -128, -52, "The Sunward Third"), ("well", WX - 13, WZ + 9, "The Dry Well"), ("sundial", DX + 12, DZ + 9, "The Sundial"), ("mirage", MX + 16, MZ - 15, "The Mirage"), ("palace", *pt(PX, PZ, py, 22, 58), "The Avenue of Looking")): L.put("play/waystone", x, z, 0, id="way_" + nm, name=t, block=2); L.mark("way_" + nm, x + 1.8, z + 1.8, 45)
for i, (x, z) in enumerate(((-296, -112), (130, -330), (-380, 200), (300, -160), (60, 330))): L.put("play/whisperstone", x, z, i * 70, id="whisper_g%d" % (i + 1), block=1.5)
for i, (x, z) in enumerate(((-370, -260), (-250, -60), (-10, -180), (260, -90), (-300, 280), (-120, 150), (180, 270), (420, 40), (430, -230), (-80, -390))): L.put("play/dig", x, z, i * 40, id="dig_g%d" % i)
for i, (x, z, t) in enumerate(((-352, -374, 1), (-226, -260, 2), (-60, -230, 2), (-196, -40, 2), (HX - 9, HZ - 13, 2), (240, 90, 2), (-420, 30, 3), (310, -290, 3), (-150, 400, 3), (420, 330, 3), (-10, 160, 2), (170, -170, 2))): L.put("play/chest", x, z, i * 77, id="chest_g%d" % i, loot=t, block=1.5)
for i, (k, x, z) in enumerate((("sunthistle", -330, -290), ("sunthistle", -210, -170), ("sunthistle", -20, -280), ("sunthistle", 130, -240), ("sunthistle", -300, 90), ("sunthistle", 150, 230), ("sunthistle", 280, 60), ("glasswort", -240, 180), ("glasswort", -10, 330), ("glasswort", 60, 380), ("glasswort", 330, -140), ("glasswort", 300, -330), ("glasswort", -370, 120), ("emberbloom", 210, -30), ("emberbloom", -150, 60), ("ironroot", -120, -320))): L.put("play/herb", x, z, i * 31, kind=k, id="herb_g%d" % i)
L.put("play/lucan_letter", 118, -208, 40, id="letter_4")
# ---------------------------------------------------------------- what little will grow
L.boulders((1 - plate) * road, (0.5, 2.8), strewn=0.05); L.scatter({"nature/Pebble_Square_1": 1, "nature/Pebble_Square_2": 1, "nature/Pebble_Round_1": 1}, np.clip(0.20 + war * 0.4, 0, 1) * road, 3.6, (0.9, 2.4), 1.2, seed=7)
# what the sun has made of the sand: splinters of glass, thickest where the fighting was; and the dry grass that has given up waiting for evening
glint = smooth(0.52, 0.78, L.noise(64, 4, 31) * 0.5 + 0.5); L.scatter({"noon/shard_a": 2, "noon/shard_b": 3, "noon/shard_c": 3}, np.clip(0.015 + 0.26 * glint + 0.10 * war, 0, 1) * (1 - plate) * road, 6.5, (0.07, 0.26), 0.6, seed=11, sink=-0.1)
L.scatter({"nature/Grass_Wispy_Tall": 2, "nature/Grass_Wispy_Short": 3, "nature/Plant_7": 1}, np.clip(smooth(0.40, 0.70, f1) * 0.5 + 0.03, 0, 1) * (1 - plate * 0.8) * (1 - 0.7 * war) * smooth(2.4, 5, L.near_roads()), 3.4, (0.7, 1.5), 0.7, seed=12)
L.scatter({"nature/DeadTree_1": 1, "nature/DeadTree_3": 1, "nature/DeadTree_5": 1}, 0.10 * (1 - plate) * road, 16, (0.7, 1.2), 0.7, seed=2); L.scatter({"nature/Bush_Common": 2, "nature/Plant_7_Big": 1, "nature/Plant_1_Big": 1}, np.clip(smooth(0.5, 0.8, f1) * 0.35, 0, 1) * (1 - plate) * road, 7.0, (0.6, 1.2), 0.8, seed=5, sink=-0.2)
L.save(dict(title="The Glassnoon", ground="glassnoon", music="glassnoon", start="start", places=[["The Only Shade", SX, SZ], ["The Sunward Third", TX, TZ], ["The Endless Battle", RX, RZ], ["The Meridian Guard", BX + 10, BZ], ["The Dry Well", WX, WZ], ["The Sundial", DX, DZ], ["The Prince, Fallen", HX, HZ], ["The Looking Flat", FX, FZ], ["The Mirage", MX, MZ], ["The Wyrm's Rest", YX, YZ], ["The Last Shadow", CX, CZ], ["The Palace of the Sun", PX, PZ], ["The Amberwold", GX - 10, GZ - 14]]), dict(base="e8cc94", litter="d8a86c", path="f4e4bc", rock="c08458", water="7fc4c0", tree="a89a50"))
