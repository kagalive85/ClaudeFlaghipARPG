"""The Waiting: a snow country stuck in the blue hour, with a palace at the top of it and a great many people in the queue."""
from land import *
from build_kit import *
L = Land("waiting", 1024, seed=31); L.fields = {}; X, Z = L.X, L.Z
def pt(x, z, yaw, r=0.0, f=0.0): a = math.radians(yaw); return x + r * math.cos(a) + f * math.sin(a), z - r * math.sin(a) + f * math.cos(a)   # r to the right, f forwards (+z of a model)
# ---------------------------------------------------------------- lie of the land
n1 = L.noise(400, 5, 1); L.H = 40 + n1 * 14 + L.noise(140, 5, 2, warp=30) * 11 + smooth(0.0, 0.9, L.noise(220, 3, 3) + 0.2) * (L.noise(120, 6, 4, ridged=True) + 0.25) * 46
bowl = np.exp(-((X - 40) / 210) ** 2 - ((Z - 130) / 120) ** 2); L.H = L.H * (1 - 0.8 * bowl) + 30 * 0.8 * bowl; L.H += smooth(-170, -470, Z) * 16; crag = smooth(0.3, 0.7, L.noise(190, 3, 12)); L.terrace(13, 0.74, crag * 0.8); L.rim(392, 112, 104, 0.95)
L.H += np.exp(-((X + 60) / 210) ** 2) * smooth(-374, -470, Z) * 95; L.erode(70, 0.9); L.crags(7.0, 28)
for x, z, r, h, f in ((30, 120, 60, 30.5, 60), (280, 304, 15, 31, 34), (-60, -44, 17, 49, 40), (-60, -160, 17, 50, 36), (-60, -322, 40, 57, 52), (-268, 60, 26, 43, 36), (-128, 152, 15, 33, 26), (352, 132, 26, 40, 32), (330, -34, 24, 46, 30), (-150, 312, 16, 58, 30), (-392, 236, 18, 46, 28), (392, 412, 14, 27, 26), (206, -26, 20, 44, 26), (-300, -250, 20, 62, 28)): L.flat(x, z, r, h=h, fall=f)
for X_ in range(-60, -59): L.flat(-60, -240, 0, square=(11, 86), h=53.5, fall=24)
L.flat(-60, -352, 0, square=(52, 24), h=57, fall=18); ice = L.lake(30, 120, 58, level=30.4, depth=0.0, bank=30, kind="ice", skin=0.03)
# the gorge, right across the country, with one way over it
G = [(-512, -70), (-400, -84), (-290, -66), (-180, -92), (-60, -102), (60, -96), (190, -122), (320, -150), (420, -132), (512, -150)]; L.chasm(G, 60, 50, 7, 4, floor=-3)
for x, z, h in ((-60, -57, 49), (-60, -147, 50)): L.flat(x, z, 0, square=(7, 9), h=h, fall=5)
# ---------------------------------------------------------------- roads
L.road([(392, 412), (372, 384), (330, 352), (300, 330), (280, 304), (262, 280), (226, 248), (178, 214), (138, 187), (119, 160), (111, 134)], 4.6, name="the Petitioners' Road"); L.road([(111, 134), (100, 96), (62, 46), (8, 14), (-34, -4), (-56, -28), (-60, -50)], 4.6, name="the Petitioners' Road")
L.road([(-60, -154), (-60, -200), (-60, -262), (-60, -320), (-60, -340)], 8.0, level=0.3, name="the King's Mile"); L.road([(-34, -4), (-92, 22), (-150, 44), (-206, 58), (-262, 62)], 3.6, name="the Kitchen Path"); L.road([(-206, 58), (-176, 104), (-142, 140), (-108, 176), (-60, 200)], 3.0, name="Lakeside Walk")
L.road([(262, 280), (300, 236), (334, 184), (350, 138)], 3.4, name="Midwinter Lane"); L.road([(-108, 176), (-128, 240), (-142, 300)], 2.8, name="Watchman's Climb"); L.road([(-250, 63), (-254, 80), (-274, 88), (-318, 112), (-342, 146), (-362, 176), (-390, 230)], 3.0, name="the Pinewood Track"); L.road([(100, 96), (160, 52), (206, -20), (270, -26), (326, -34)], 3.0, name="the Glacier Track")
L.road([(-60, -262), (-130, -270), (-210, -262), (-296, -250)], 3.0, name="the Physic Walk")
L.flat(-60, -318, 7.5, h=55.0, fall=6)   # a level terrace for the fountain, half way up to the palace
pav = np.maximum(L.blob(-60, -322, 32, 6), 1 - smooth(0, 4, np.maximum(np.abs(X + 60) - 7.5, 0) + np.maximum(np.abs(Z + 240) - 88, 0))); L.zonepave = pav; L.path = np.maximum(L.path, pav)
# ---------------------------------------------------------------- ground cover: snow lies over everything, stone shows on the steeps
f1 = L.noise(95, 4, 20) * 0.5 + 0.5; f2 = L.noise(40, 4, 21) * 0.5 + 0.5; road = smooth(3, 12, L.near_roads()); gd = L.dist(G)[0]; off = smooth(33, 46, gd); plate = np.maximum.reduce([L.blob(x, z, r, 10) for x, z, r in ((280, 304, 16), (-60, -44, 16), (-60, -330, 62), (-268, 60, 26), (-128, 152, 14), (352, 132, 24), (330, -34, 22), (-150, 312, 13), (-392, 236, 16), (206, -26, 20), (-300, -250, 18), (30, 120, 74))])
wood = smooth(0.40, 0.70, f1 + 0.22 * (f2 - 0.5)) * (1 - plate) * road * off; L.litter = np.clip(wood * 0.9 + smooth(0.62, 0.9, f2) * 0.4, 0, 1) * (1 - L.path); L.grass *= (1 - 0.6 * wood) * 0.6 * (1 - plate * 0.5); high = smooth(78, 118, L.H)
# ---------------------------------------------------------------- the gate, and Mister Finch
yg = 218; L.put("play/gate", 392, 412, yg, id="gate_amberwold", to="amberwold", name="The Amberwold", block=6); x, z = pt(392, 412, yg, 0, 7); L.mark("from_amberwold", x, z, yg); L.mark("start", x, z, yg)
gy = 38.4; L.put("wait/gatehouse", 280, 304, gy, block=9); x, z = pt(280, 304, gy, 0, 8.6); L.mark("waiting_gatehouse", x, z, gy); fx, fz = pt(x, z, gy, 0, -0.6); L.put("play/npc", fx, fz, gy, who="finch")
for r, f, k, yw, s in ((5.2, 8.4, "wait/sign", 0, 1), (-6.4, 7.2, "wait/snowman", 20, 1), (6.6, 6.2, "still/bench", 0, 1), (-7.4, 11.4, "wait/lamp", 0, 1), (7.4, 12.6, "wait/lamp", 0, 1), (-4.6, 12.8, "still/luggage", 40, 0.8), (9.6, 4.6, "props/Barrel", 0, 1), (9.4, 6.0, "props/Crate_Wooden", 20, 1)): x, z = pt(280, 304, gy, r, f); L.put(k, x, z, gy + yw, s, block=1.5)
x, z = pt(280, 304, gy, -9.2, 3.0); L.put("play/lore", x, z, gy + 30, id="lore_courtesy")
# ---------------------------------------------------------------- the queue: everybody who ever wanted a word with the King, in order, and quite frozen
Q = L.line([(236, 256), (204, 233), (178, 214)], step=2.6); r = random.Random(5)
for i, (x, z) in enumerate(Q[:22]):
    a = math.degrees(math.atan2(-58, -42)); X_, Z_ = pt(x, z, a, 3.6 + r.uniform(-0.25, 0.25), 0)
    if i in (0, 2, 3, 5, 8, 9, 12, 14, 17, 19): L.put("play/npc", X_, Z_, a + r.uniform(-14, 14), who="guest", model=("courtier_m", "courtier_f", "folk_m1", "folk_f1", "folk_m2", "courtier_f", "folk_f2", "courtier_m", "folk_m3", "folk_f3")[(0, 2, 3, 5, 8, 9, 12, 14, 17, 19).index(i)], pose=("idle", "fold_arms", "talk", "idle", "sit_ground", "fold_arms", "idle", "talk", "idle", "fold_arms")[(0, 2, 3, 5, 8, 9, 12, 14, 17, 19).index(i)], freeze=round(0.3 + r.random() * 2, 2), g="!hour:orrin")
    elif i in (4, 10, 16): L.put("still/trunk", X_, Z_, r.random() * 360, 0.9, block=1)
    elif i in (7, 15): L.put("still/bench", X_ + 0.6, Z_ + 0.4, a - 90, block=1)
x, z = pt(238, 258, 236, 5.0, 0); L.put("wait/sign", x, z, 60, block=1); [L.put("wait/lamp", *pt(q[0], q[1], 236, -4.4, 0), 236, block=1) for q in Q[2:22:7]]
# ---------------------------------------------------------------- the frozen lake
L.mark("frozen_lake", 30, 120, 54); L.put("wait/pavilion", -10, 74, 150, block=5); L.put("wait/carriage", 74, 170, 200, block=3); L.put("wait/choir", -84, 146, 96, 1.0, 0.0, block=5); L.put("play/npc", -73.4, 144.8, 278, who="mistress"); L.put("play/lore", -70.6, 150.6, 250, id="lore_programme")
for i, (x, z) in enumerate(((-96, 206), (116, 172), (82, 40), (-52, 66))): L.put("play/bell", x, z, i * 90 + 20, id="ice_bell_%d" % i, n=i, block=1.5)
for i, (x, z, s) in enumerate(((60, 88, 0.6), (-2, 160, 0.5), (12, 92, 0.45), (66, 134, 0.7), (-16, 122, 0.55), (44, 158, 0.4))): L.put("wait/ice_a" if i % 2 else "wait/ice_b", x, z, i * 70, s, block=2)
for x, z, y in ((92, 128, 80), (86, 78, 40), (-34, 170, 190), (20, 190, 260)): L.put("wait/railing", x, z, y, block=1)
# ---------------------------------------------------------------- the ice kitchen, and four fires that must burn together
ky = 82; kx, kz = -268, 60; L.put("wait/kitchen", kx, kz, ky, block=9); L.mark("ice_kitchen", kx, kz, ky); L.put("play/npc", kx, kz, ky, who="cupbearer"); x, z = pt(kx, kz, ky, 8.6, 2.0); L.put("play/lore", x, z, ky, id="lore_kitchen")
for i, (r_, f) in enumerate(((-15, 8), (15, 9), (21, -14), (-20, -15))): x, z = pt(kx, kz, ky, r_, f); L.put("play/lantern_post", x, z, ky, id="brazier_%d" % i, group="brazier", secs=26, g="flag:braziers", block=1.5)
for r_, f, k, y, s in ((-9.4, 4, "props/Barrel", 0, 1), (-9.8, 2.6, "props/Barrel", 40, 1), (9.4, -3, "props/Crate_Wooden", 10, 1.2), (9.8, -4.6, "props/Crate_Wooden", 50, 1), (-9.2, -4, "wait/lamp", 90, 1), (10.4, 5.4, "wait/lamp", 90, 1)): x, z = pt(kx, kz, ky, r_, f); L.put(k, x, z, ky + y, s, block=1)
# ---------------------------------------------------------------- the Long Bridge and the King's Mile
for i in range(7): L.over("wait/bridge", -60, -66 - 12 * i, 49.35, 180)
for i in range(7):
    for sx in (-1, 1): L.over("wait/bridge_statue", -60 + sx * 3.5, -60 - 12 * i, 50.65, 90 * -sx, 0.72) if i % 2 == 0 else None
L.put("wait/bridge_gate", -60, -56.5, 0, block=6); L.put("wait/bridge_gate", -60, -147.5, 180, block=6); L.mark("long_bridge", -60, -47, 0); L.put("play/npc", -60, -47, 0, who="chamberlain"); L.put("play/lore", -54.6, -45.2, 330, id="lore_rota")
for i in range(9):
    for sx in (-1, 1): L.put("wait/lamp" if i % 2 == 0 else "wait/bridge_statue", -60 + sx * 8.8, -166 - 17 * i, 90 * -sx if i % 2 else 0, 1.0, block=1.5)
L.put("wait/fountain", -60, -318, 0, block=6); L.put("great/winter_palace", -60, -366, 0, 1.0, block=40); L.mark("gallery_door", -60, -347, 0); L.put("play/door", -60, -360.2, 0, 1.0, 2.4, id="gallery_door", to="gallery", name="The Long Gallery", g="q:the_patient_king>=4", model="hall/way_out") if False else L.put("play/door", -60, -360.6, 0, 1.0, 2.4, id="gallery_door", to="gallery", name="The Long Gallery", model="none", lock="q:the_patient_king>=4", shut="Three seals, and not a draught between them.")
for sx in (-1, 1): L.put("wait/carriage", -60 + sx * 27, -318, 90 * sx, block=3); [L.put("wait/railing", -60 + sx * (14 + 3 * i), -291, 0, block=1) for i in range(8)]; L.put("wait/pavilion", -60 + sx * 40, -338, 0, block=5); L.put("wait/lamp", -60 + sx * 13, -330, 0, block=1); L.put("wait/lamp", -60 + sx * 13, -304, 0, block=1)
# ---------------------------------------------------------------- Midwinter, a village that was going to have a bonfire
for a in ((336, 112, 60, 6, 8, 2, "wait_inn", 0), (372, 116, 300, 4, 6, 2, None, 0), (378, 142, 262, 6, 6, 2, None, 0), (330, 148, 118, 4, 6, 1, None, 0), (366, 164, 206, 6, 8, 2, None, 0.4), (344, 170, 160, 4, 6, 2, None, 0)): house(L, a[0], a[1], a[2], a[3], a[4], a[5], seed=int(a[0] + a[1]), name=a[6], ruin=a[7], lights=a[6] is not None)
L.put("play/npc", 354.6, 136.2, 240, who="lovers"); L.put("make/haybale", 351, 131, 40, 1.0, block=2); [L.put("make/spears", 351 + math.sin(i * 1.3) * 1.6, 131 + math.cos(i * 1.3) * 1.6, i * 75, 0.9) for i in range(5)]; L.put("props/Bench", 347, 136, 120, block=1); L.put("props/Bench", 358, 130, 280, block=1); L.put("wait/snowman", 361, 139, 230, 0.9, block=1); clutter(L, 341, 124, 5, ["props/Barrel", "props/Crate_Wooden", "props/Bucket_Wooden_1"], 6, 3)
[L.put("wait/lamp", x, z, 0, block=1) for x, z in ((346, 146), (362, 124))]
# ---------------------------------------------------------------- people who were left standing
x, z = 316, 214; L.put("play/npc", x, z, 200, who="ines"); L.put("props/Crate_Wooden", x + 1.5, z + 0.8, 20, 0.7); L.put("play/npc", -150, 309, 160, who="watchman"); L.put("make/campfire", -147, 312, block=2, id="watch_fire", g="rite:watchman"); [L.put("make/standing_stone", a, b, c, 0.8, block=1.5) for a, b, c in ((-158, 318, 20), (-143, 321, 200), (-161, 306, 100))]; L.put("make/tent", -154, 316, 140, block=3)
# ---------------------------------------------------------------- ice
r = random.Random(9)
for i in range(46):
    t = r.random() * (len(G) - 1); k = int(t); u = t - k; x = G[k][0] * (1 - u) + G[k + 1][0] * u + r.uniform(-14, 14); z = G[k][1] * (1 - u) + G[k + 1][1] * u + r.choice((-1, 1)) * r.uniform(40, 64)
    if abs(x + 60) < 34 or abs(x) > 480: continue
    L.put("wait/ice_a" if r.random() < 0.6 else "wait/ice_b", x, z, r.random() * 360, r.uniform(0.7, 1.7), -0.3, block=4)
for x, z, y, s in ((236, -78, 30, 1.0), (300, -84, 200, 0.8), (372, -80, 120, 1.1), (-330, -20, 60, 0.9), (-210, -160, 100, 1.0), (120, -170, 10, 0.9), (420, 40, 80, 1.0), (-440, 60, 40, 1.0), (60, -230, 220, 0.9)): L.put("wait/ice_c", x, z, y, s, -0.6, block=9)
L.put("wait/arch", 154, 58, 130, block=5); L.put("wait/arch", -342, 146, -35, 1.1, block=5); L.put("wait/arch", 276, -28, 88, 1.2, block=5)
# ---------------------------------------------------------------- fights
camp(L, "w_wolves", 338, 356, 15, ["frost_hound"] * 3, 9, fire=False); camp(L, "w_queue", 150, 196, 14, ["courtier", "courtess"], 9, fire=False); camp(L, "w_shore", 104, 84, 15, ["frost_hound", "frost_hound", "wraith"], 9, chest=2, fire=False); camp(L, "w_midwinter", 352, 142, 20, ["linger_soldier", "linger_soldier", "wraith", "courtess"], 10, chest=2, fire=False)
camp(L, "w_kitchens", -196, 66, 16, ["courtier", "courtier", "courtess"], 10, fire=False); camp(L, "w_walk", -128, 152, 15, ["wraith", "wraith"], 10, fire=False); camp(L, "w_watch", -136, 268, 16, ["frost_hound"] * 4 + ["wraith"], 10, chest=2, fire=False); camp(L, "w_glacier", 330, -34, 22, ["old_rime"], 13, tier="elite", chest=3, fire=False)
camp(L, "w_ice", 206, -26, 19, ["troll", "wraith"], 11, tier="great", chest=2, fire=False); camp(L, "w_pines", -392, 236, 18, ["troll", "frost_hound", "frost_hound"], 11, tier="great", chest=3, tents=2); camp(L, "w_mile", -60, -214, 15, ["courtier", "courtess", "courtier"], 11, fire=False); camp(L, "w_court", -60, -300, 20, ["courtier", "courtier", "courtess", "courtess", "troll"], 12, tier="great", fire=False); camp(L, "w_physic", -300, -250, 18, ["wraith", "wraith", "courtess", "courtess"], 12, tier="great", chest=3, fire=False)
# ---------------------------------------------------------------- waystones and secrets
for nm, x, z, t in (("finch", 268, 288, "The Gatehouse"), ("lakeshore", 96, 126, "The Skating Shore"), ("kitchens", -236, 70, "The Ice Kitchens"), ("bridge", -46, -40, "The Long Bridge"), ("palace", -78, -286, "The King's Mile")): L.put("play/waystone", x, z, 0, id="way_" + nm, name=t, block=2); L.mark("way_" + nm, x + 1.8, z + 1.8, 45)
for i, (x, z) in enumerate(((312, 268), (-22, 214), (-318, 34), (-110, -190), (404, 72))): L.put("play/whisperstone", x, z, i * 70, id="whisper_w%d" % (i + 1), block=1.5)
for i, (x, z) in enumerate(((240, 330), (60, 236), (-60, 254), (-230, 130), (-420, 180), (150, 20), (296, 40), (430, 210), (-180, -210), (40, -190))): L.put("play/dig", x, z, i * 40, id="dig_w%d" % i)
for i, (x, z, t) in enumerate(((258, 318, 1), (196, 262, 1), (30, 196, 2), (-40, 28, 2), (-300, 90, 2), (-440, 262, 2), (398, 120, 2), (-12, 238, 2), (380, -60, 3), (-150, -300, 3), (40, -290, 3), (-356, -236, 3))): L.put("play/chest", x, z, i * 77, id="chest_w%d" % i, loot=t, block=1.5)
for i, (k, x, z) in enumerate((("frostfern", 300, 340), ("frostfern", 214, 226), ("frostfern", -20, 200), ("frostfern", -170, 88), ("frostfern", -350, 150), ("frostfern", 130, 30), ("frostfern", -90, -230), ("snowbell", 330, 200), ("snowbell", 90, 210), ("snowbell", -110, 120), ("snowbell", -240, 30), ("snowbell", -140, 330), ("snowbell", 240, -10), ("snowbell", -20, -260), ("mourncap", -400, 220), ("ironroot", 380, 90))): L.put("play/herb", x, z, i * 31, kind=k, id="herb_w%d" % i)
L.put("play/lucan_letter", 72, 26, 200, id="letter_2")
# ---------------------------------------------------------------- the pines
L.scatter({"nature/Pine_1": 2, "nature/Pine_2": 2, "nature/Pine_3": 2, "nature/Pine_4": 2, "nature/Pine_5": 1}, np.clip(wood * 0.85 + 0.05 * road * off * (1 - plate), 0, 1) * (1 - 0.6 * high), 8.0, (1.0, 2.1), 0.85, seed=1); L.scatter({"nature/DeadTree_1": 1, "nature/DeadTree_2": 1, "nature/DeadTree_3": 1, "nature/DeadTree_4": 1}, np.clip(0.10 + wood * 0.2, 0, 1) * (1 - plate) * road * off, 15, (0.8, 1.5), 0.7, seed=2)
L.scatter({"nature/Bush_Common": 1}, np.clip(wood * 0.3 + 0.05, 0, 1) * (1 - plate) * road * off, 6.0, (0.7, 1.4), 0.8, seed=5, sink=-0.24); L.scatter({"nature/Rock_Medium_1": 1, "nature/Rock_Medium_2": 1, "nature/Rock_Medium_3": 1}, np.clip(0.06 + 0.5 * smooth(0.5, 0.9, L.slope()), 0, 0.55) * (1 - plate) * road, 9, (0.5, 2.6), 1.7, seed=6, sink=-0.35)
L.save(dict(title="The Waiting", pit=14, ground="waiting", music="waiting", start="start", places=[["Finch's Gatehouse", 280, 304], ["The Queue", 205, 234], ["The Skating Lake", 30, 120], ["The Ice Kitchens", kx, kz], ["The Long Bridge", -60, -102], ["The Winter Palace", -60, -350], ["Midwinter", 352, 134], ["The Watch", -150, 312], ["Old Rime's Glacier", 330, -34], ["The Pinewood", -392, 236], ["The Physic Garden", -300, -250], ["The Amberwold", 392, 430]], waterlook=dict(shallow="9cc8e0", deep="27486a", foam_col="e8f2fa")), dict(base="dfe8f0", litter="b8c8d4", path="8fa0b4", rock="6c7c92", water="9cc4e0", tree="4a6272"))
