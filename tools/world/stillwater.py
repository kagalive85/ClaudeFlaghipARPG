"""The Stillwater: a harbour at the end of everything, with nobody to ferry. Grey water north, a drowned town south."""
from land import *
from build_kit import *
L = Land("stillwater", 512, seed=21); L.fields = {}; L.sea = 0.0; Q = 2.0  # quay level
# ---------------------------------------------------------------- lie of the land
n1, n2 = L.noise(120, 4, 1), L.noise(38, 4, 2); X, Z = L.X, L.Z
coast = np.where(X < -28, 14 + 9 * np.sin((X + 28) * 0.045) + n1 * 9, 0) + np.where(X > 66, (X - 66) * 0.16 + n1 * 14 * smooth(66, 100, X), 0)          # z of the waterline
d = Z - coast; land = 2.0 + n2 * 0.5 + smooth(20, 170, d) * 15 + smooth(60, 200, d) * n1 * 11; sea = -1.2 - smooth(0, 60, -d) * 9 + n2 * 0.6; soft = smooth(-34, 26, d); L.H = np.where(X < -28, sea * (1 - soft) + land * soft, np.where(d > 0, land, sea - 3.6))
L.rim(205, 60, 34, 0.7) if False else None
edge = np.maximum(np.abs(X), Z) + n1 * 22; L.H += smooth(196, 250, edge) * (30 + 14 * L.noise(70, 5, 7, ridged=True)) * smooth(-40, 40, d)
# a headland to the west, bare and flat on top, where the door stands
hx, hz = -122, -34; crag = 1 - smooth(16, 40, np.hypot((X - hx) * 1.0, (Z - hz + 26) * 0.62 - 12) + n2 * 9); neck = 1 - smooth(9, 30, np.abs(X - hx - n1 * 8)) ; neck = neck * smooth(-60, -20, Z) * (1 - smooth(60, 120, Z)); L.H = np.maximum(L.H, L.H * (1 - np.maximum(crag, neck * 0.8)) + 8.4 * np.maximum(crag, neck * 0.8)); L.rock = np.maximum(L.rock, smooth(0.05, 0.4, crag) * (1 - smooth(0.92, 1.0, crag)))
L.erode(40, 0.5); L.crags(5.0, 20)
# the quay is dead level, and drops straight into deep water
m = smooth(-1.2, 0.8, Z - 0.4) * (1 - smooth(30, 52, Z)) * smooth(-40, -27.5, X) * (1 - smooth(67, 84, X)); L.H = np.where(Z > 0.4, L.H * (1 - m) + Q * m, L.H); L.keep = np.maximum(L.keep, m); L.H = np.where((Z <= 0.4) & (X > -27.6) & (X < 67.6), np.minimum(L.H, -4.6), L.H)
L.flat(hx, hz, 11, h=8.6, fall=10); L.flat(60, -139, 10, h=0.7, fall=16); L.flat(28, 24, 17, h=Q, fall=10)
# ---------------------------------------------------------------- ways
L.road([(-58, 40), (-48, 34), (-36, 22), (-24, 12), (-8, 8), (0, 6)], 3.6, level=0.7, shoulder=5, name="the Strand")
L.road([(0, 6), (14, 10), (28, 14), (28, 30), (24, 52), (28, 84), (20, 120), (24, 158)], 5.0, level=0.5, shoulder=5, name="Ferry Street")
L.road([(-48, 34), (-74, 40), (-98, 34), (-114, 14), (-120, -8), (-122, -28)], 2.6, level=0.6, shoulder=5, name="the Headland")
pav = (1 - smooth(0, 3, np.maximum(np.abs(X - 20) - 45, 0) + np.maximum(np.abs(Z - 9) - 7.5, 0))); L.path = np.maximum(L.path, np.maximum(pav, L.blob(28, 24, 14, 4))); L.zonepave = np.maximum(pav, L.blob(28, 24, 15, 5)); L.grass *= 1 - L.zonepave; L.wet = np.maximum(L.wet, 1 - smooth(-2, 12, d)); L.grass *= smooth(7, 24, d) * 0.85; L.litter = np.clip(smooth(0.35, 0.9, n2) * 0.55 * smooth(14, 40, d), 0, 1) * (1 - L.path)
# ---------------------------------------------------------------- the harbour
for i in range(12): L.over("still/quay", -24 + 8 * i, 0.35, Q, 0)
for i in range(8): L.over("still/jetty", 0, -4 - 8 * i, Q, 0)
JZ = -68.5; L.over("still/jetty_end", 0, JZ, Q, 0); L.mark_at("shore_jetty", 0, JZ, Q, 0)
for z, sx in ((-12, 1), (-28, -1), (-44, 1), (-58, -1)): L.over("still/lamp", sx * 1.52, z, Q, -90 * sx)
L.over("still/ferry", 7.4, -66, -0.35, 176); L.over("still/steps", 44, -0.6, Q, 0)
for x, z, y, s in ((-3.0, -20, 95 - 90, 1.0), (3.2, -36, 184, 1.0), (-3.3, -50, 8, 0.95), (12, -4.2, 82, 1.0), (22, -5.0, 100, 0.9), (52, -3.8, 88, 1.0), (-14, -9, 60, 1.0), (33, -17, 33, 1.0), (-22, -34, 140, 1.0), (24, -46, 200, 0.95), (60, -24, 300, 1.0), (-38, -14, 20, 0.9)): L.over("still/boat", x, z, -0.22, y, s)
for x, z, y in ((-52, 22, 40), (-66, 24, 200), (-88, 22, 80)): L.put("still/boat", x, z, y, 1.0, 0.0, block=2)
L.put("still/wreck", -80, 9, 330, 1.0, 0.3, block=8); L.over("still/tower", -46, -66, -1.4, 20); L.over("great/ferryman", 60, -139, 0.5, 320, 1.0, id="ferryman")
for x, z, y in ((-20, 4.6, 0), (12, 4.6, 0), (52, 4.8, 0), (36, 4.8, 0)): L.put("still/lamp", x, z, y, block=1)
L.put("still/house", -13, 13.5, 20, block=5); L.put("still/board", -3.6, 13.4, 350, block=2); L.put("play/lore", -5.6, 11.2, 190, id="lore_timetable"); L.put("still/bench", 6.4, 12.6, 180, block=1); L.put("still/bench", 10.2, 13.0, 176, block=1)
# everything people were told they could not take with them, and six things worth taking back
L.mark("shore_stands", 28, 24, 0)
for i, (fam, w, nm) in enumerate((("sword", "sword_iron", "the Soldier's Sword"), ("great", "great_iron", "the Greatspade"), ("sickle", "sickle_iron", "the Harvester's Pair"), ("bow", "bow_iron", "the Poacher's Bow"), ("staff", "staff_iron", "the Hedge-Witch's Staff"), ("ring", "ring_iron", "the Harvest Rings"))):
    a = math.radians(-62 + i * 24.8); x, z = 28 + 12.2 * math.sin(a), 22 + 12.2 * math.cos(a); L.put("play/stand", x, z, math.degrees(a) + 180, 1.0, id="stand_" + fam, fam=fam, w=w, name=nm, block=1.5)
for x, z, y, s in ((13.2, 25, 60, 1.0), (15, 36, 20, 1.15), (24, 40.5, 340, 1.0), (35, 40, 80, 1.2), (43, 33, 200, 1.0), (44.5, 24, 130, 1.1), (47, 40, 40, 1.3)): L.put("still/luggage", x, z, y, s, block=3)
for x, z, y in ((18.6, 38.6, 30), (40.2, 37.4, 100), (12.4, 30.8, 250), (4.4, 15.2, 40), (45.8, 14.2, 200)): L.put("still/trunk", x, z, y, block=1.5)
L.put("play/lore", 40.6, 28.8, 240, id="lore_luggage")
# the headland, and the way home
L.put("great/lone_door", hx, hz, 0, 1.0, id="shore_door", block=3); L.mark("shore_door", hx, hz, 0)
for x, z, y in ((-128, -27, 60), (-115, -26, 200), (-131, -42, 10), (-112, -44, 100)): L.put("still/stones", x, z, y, 1.0, block=3)
for X_, Z_, a in ring(5, 8.2, hx, hz, 36): L.put("make/standing_stone", X_, Z_, a, 0.62 + 0.08 * (int(X_ * 7) % 4), block=1.2) if Z_ > hz - 7 else None
# ---------------------------------------------------------------- the town that waited with them
for a in ((8, 40, 96, 6, 8, 2, 0.0), (10, 58, 88, 4, 6, 2, 0.45), (8, 76, 92, 6, 8, 2, 0.0), (12, 98, 100, 4, 6, 2, 0.6), (46, 56, 268, 6, 8, 2, 0.0), (45, 76, 272, 4, 6, 3, 0.0), (46, 96, 262, 6, 6, 2, 0.5), (40, 118, 280, 4, 6, 2, 0.0), (62, 24, 270, 6, 8, 2, 0.0), (66, 44, 200, 4, 6, 2, 0.5), (-14, 34, 160, 6, 6, 2, 0.0), (-28, 46, 140, 4, 6, 1, 0.55), (-12, 58, 170, 4, 6, 2, 0.0), (6, 130, 60, 6, 8, 2, 0.4), (74, 74, 240, 6, 8, 2, 0.0)): house(L, a[0], a[1], a[2], a[3], a[4], a[5], seed=int(a[1] * 3 + a[0]), ruin=a[6], lights=False, chimney=False)
for x, z, y in ((20, 48, 90), (34, 66, 270), (20, 88, 90), (32, 108, 270)): L.put("still/lamp", x, z, y, block=1)
clutter(L, 58, 12, 6, ["props/Barrel", "props/Crate_Wooden", "props/Bucket_Wooden_1", "still/trunk"], 8, 3); clutter(L, -20, 20, 6, ["props/Barrel", "props/Crate_Wooden", "still/trunk"], 6, 4); clutter(L, 24, 70, 9, ["props/Crate_Wooden", "still/trunk", "props/Barrel"], 7, 5)
# ---------------------------------------------------------------- where he wakes
L.mark("shore_wake", -60, 33, 0); L.mark("start", -60, 33, 0); L.clear(-60, 33, 7)
for nm, x, z, t in (("quay", 4, 8, "The Quay"),): L.mark("way_" + nm, x, z, 0)
# ---------------------------------------------------------------- dead trees, stones, grey grass
far = smooth(2, 9, L.near_roads()) * (1 - L.zonepave); dry = smooth(8, 26, d); wood = smooth(0.45, 0.75, L.noise(60, 4, 20) * 0.5 + 0.55) * dry * far
L.scatter({"nature/DeadTree_1": 3, "nature/DeadTree_2": 3, "nature/DeadTree_3": 2, "nature/DeadTree_4": 2, "nature/DeadTree_5": 2, "nature/TwistedTree_3": 1}, wood * 0.9, 8.5, (0.8, 1.35), 0.8, seed=1)
L.scatter({"nature/Rock_Medium_1": 1, "nature/Rock_Medium_2": 1, "nature/Rock_Medium_3": 1}, (0.12 + 0.5 * smooth(-16, 0, d) * (1 - smooth(0, 22, d))) * far * (1 - pav), 7.0, (0.5, 1.5), 0.8, seed=2, sink=0.2)
L.scatter({"nature/Pebble_Round_1": 1, "nature/Pebble_Round_2": 1, "nature/Pebble_Square_1": 1, "nature/Pebble_Square_2": 1}, smooth(-9, 0, d) * (1 - smooth(8, 26, d)) * (1 - pav), 1.7, (0.8, 2.0), 1.0, seed=3)
L.scatter({"nature/Bush_Common": 1, "nature/Fern_1": 1}, dry * far * 0.35, 6.0, (0.6, 1.0), 0.8, seed=4)
L.save(dict(title="The Stillwater", ground="stillwater", music="stillwater", start="start", places=[["The Quay", 4, 10], ["The Long Jetty", 0, -60], ["The Headland", hx, hz], ["Ferry Street", 26, 84]], waterlook=dict(shallow="93a2ab", deep="42525f", foam_col="eef2f4", clear=0.4, chop=0.9)), dict(base="a4a8a6", litter="8e9090", path="c8c8c2", rock="7c808a", water="6a7c88", tree="5e6468"))
