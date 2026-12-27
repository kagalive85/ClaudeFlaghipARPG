"""The Evergold: one afternoon, kept. A lane of golden trees, a gate with a man in it, a garden party nobody has been allowed to leave, and the Queen's house."""
from land import *
from build_kit import *
L = Land("evergold", 768, seed=77); L.fields = {}; X, Z = L.X, L.Z; HALF = 384
def pt(x, z, yaw, r=0.0, f=0.0): a = math.radians(yaw); return x + r * math.cos(a) + f * math.sin(a), z - r * math.sin(a) + f * math.cos(a)
def face(x, z, tx, tz): return math.degrees(math.atan2(tx - x, tz - z))
AZ, GZ, CZ, PZ = 306, 92, 8, -186       # arrival, gate, court, palace
MX, MZ = -158, -46; TX, TZ = 150, 6; NX, NZ = 176, -140; LX, LZ = -176, 190; OX, OZ = 186, 196; WX, WZ = -196, -190
# ---------------------------------------------------------------- lie of the land: a wooded valley climbing to a garden on a shelf
n1 = L.noise(300, 5, 1); L.H = 25 + n1 * 9 + L.noise(110, 4, 2, warp=20) * 6 + smooth(260, 110, Z) * 5; edge = 98 + L.noise(60, 3, 8) * 9 * smooth(26, 70, np.abs(X)); shelf = smooth(edge + 3.2, edge - 3.2, Z)
L.H = L.H * (1 - shelf) + (40 + n1 * 3.0 + L.noise(90, 3, 6) * 2.4 + smooth(-60, -260, Z) * 5) * shelf; L.H += shelf * smooth(236, 270, np.abs(X)) * (14 + 10 * L.noise(70, 4, 7)); L.H += smooth(-232, -300, Z) * 42 * smooth(40, 120, np.abs(X) + 60); L.rim(292, 84, 92, 0.8); L.erode(20, 0.5); L.crags(6.0, 24)
for x, z, r, h, f in ((0, AZ, 20, 25, 34), (0, GZ + 4, 24, 39.5, 14), (0, CZ, 46, 40.5, 30), (MX, MZ, 42, 41, 24), (TX, TZ, 40, 41, 26), (NX, NZ, 27, 45, 28), (OX, OZ, 28, None, 30), (WX, WZ, 24, 46, 30), (-84, 236, 14, None, 24), (96, 252, 14, None, 24), (-268, 92, 15, None, 24), (262, 96, 15, None, 24), (256, -44, 14, None, 22)): L.flat(x, z, r, h=h, fall=f)
L.flat(0, PZ + 2, 0, square=(64, 34), h=44, fall=26); L.flat(0, -84, 0, square=(16, 60), h=42, fall=30); L.flat(LX, LZ, 46, h=28, fall=26); lake = L.lake(LX, LZ, 34, level=27.4, depth=2.2, bank=26)
# ---------------------------------------------------------------- roads
road = lambda *p, w=3.6, n=None, **k: L.road(list(p), w, name=n, **k)
road((0, AZ + 6), (0, 270), (0, 220), (0, 170), (0, 132), (0, GZ + 8), (0, 66), w=9.0, level=0.95, shoulder=15, n="the Golden Mile"); road((0, 66), (0, CZ), (0, -40), (0, -90), (0, -150), w=9.0, level=0.4, shoulder=8, n="the Golden Mile")
road((0, 238), (-60, 232), (-118, 216), (LX + 40, LZ + 10), w=3.0, n="Lakeside"); road((0, 238), (62, 250), (120, 232), (OX - 20, OZ + 8), w=3.0, n="the Orchard Walk"); road((LX - 30, LZ - 34), (-240, 128), (-268, 92), w=2.6, n="the Wood Walk"); road((OX + 14, OZ - 24), (238, 134), (262, 96), w=2.6, n="the Bee Walk")
road((0, CZ), (-60, 0), (-104, -20), (MX + 34, MZ), w=4.0, n="the Hedge Walk"); road((0, CZ), (56, 8), (TX - 36, TZ), w=4.0, n="the Party Lawn"); road((TX + 10, TZ - 34), (170, -70), (NX, NZ + 26), w=3.2, n="the Nursery Walk"); road((MX - 6, MZ - 40), (-184, -128), (WX + 4, WZ + 22), w=3.2, n="the Wilderness"); road((TX + 38, TZ), (222, -10), (256, -44), w=2.6, n="the Bee Walk")
sq = lambda x, z, w, d, e=2.0: 1 - smooth(0, e, np.maximum(np.maximum(np.abs(X - x) - w, 0), np.maximum(np.abs(Z - z) - d, 0)))
pave = np.maximum.reduce([sq(0, 180, 3.6, 124), sq(0, GZ - 2, 13, 15), L.blob(0, CZ, 19, 2), sq(0, -70, 4.2, 74), sq(0, -152, 34, 13), L.blob(TX - 20, TZ - 18, 9, 2), L.blob(NX, NZ, 9, 3)]); L.zonepave = pave; L.path = np.maximum(L.path, smooth(0.05, 0.5, pave))
# ---------------------------------------------------------------- ground cover: mown inside, golden and deep without
f1 = L.noise(80, 4, 20) * 0.5 + 0.5; f2 = L.noise(34, 4, 21) * 0.5 + 0.5; near = smooth(3, 11, L.near_roads()); spots = ((0, AZ, 22), (0, GZ, 26), (0, CZ, 48), (MX, MZ, 46), (TX, TZ, 46), (NX, NZ, 32), (LX, LZ, 46), (OX, OZ, 34), (WX, WZ, 26), (-84, 236, 14), (96, 252, 14), (-268, 92, 15), (262, 96, 15), (256, -44, 14), (0, PZ, 80), (0, -100, 34), (0, -50, 34))
plate = np.maximum.reduce([L.blob(x, z, r, 10) for x, z, r in spots]); aven = 1 - smooth(9, 14, np.abs(X)); aven = aven * smooth(-170, -160, Z); mown = smooth(edge + 2, edge - 8, Z) * smooth(250, 226, np.abs(X)) * smooth(-226, -206, Z); wood = smooth(0.36, 0.66, f1 + 0.24 * (f2 - 0.5)) * (1 - plate) * near * (1 - aven) * (1 - 0.88 * mown)
L.litter = np.clip(wood * 0.9 + smooth(0.6, 0.85, f2) * 0.35 * (1 - mown), 0, 1) * (1 - L.path); L.grass *= (1 - 0.45 * wood) * np.where(mown > 0.5, 0.42, 0.85)
# ---------------------------------------------------------------- arriving
L.put("play/gate", 0, AZ + 9, 180, id="gate_amberwold", to="amberwold", name="The Amberwold", block=6); L.mark("from_amberwold", 0, AZ + 1, 180); L.mark("start", 0, AZ + 1, 180)
for z in range(118, 296, 22):
    for s in (-1, 1): L.put("gold/lamp", s * 6.4, z, 0, 1.15, block=1); L.put("gold/urn" if (z // 22) % 2 else "gold/topiary_spiral", s * 6.6, z + 11, 0, 1.0, block=1.2)
r = random.Random(1)
for z in np.arange(112, 300, 13.0):
    for s in (-1, 1): L.put("nature/TwistedTree_%d" % (1 + (int(z) // 13 + (s > 0)) % 5), s * 13.5 + r.uniform(-0.6, 0.6), z + r.uniform(-1, 1), r.random() * 360, r.uniform(0.95, 1.15), tint=r.random(), block=1.5)
for z, y, k in ((276, 60, "fae/statue"), (232, 60, "fae/statue"), (188, 60, "fae/statue"), (144, 60, "fae/statue")): [L.put(k, s * 10.6, z, -s * 90, 1.0, block=2) for s in (-1, 1)]
# ---------------------------------------------------------------- the gate, and Ser Lucan
L.put("great/gold_gate", 0, GZ, 0, 1.0, id="gold_gate", block=24); L.mark("evergold_gate", 0, GZ + 9, 0)
for s in (-1, 1): [L.put("gold/hedge_tall", s * (25 + i * 4), GZ + 0.8 * math.sin(i), 4 * math.sin(i * 2.1), 1.0, block=2) for i in range(4)]; L.put("fae/banner", s * 13, GZ + 7, 0, 1.0, block=1); L.put("fae/lamp", s * 5.6, GZ + 12, 0, 1.0, block=1); L.put("fae/tent", s * 19.5, GZ + 15, 180, 1.0, block=4)
# ---------------------------------------------------------------- the court: a fountain that has not landed, and the reason for all of it
L.put("gold/fountain", 0, CZ, 0, 1.25, id="fountain", block=8); L.put("gold/statue_queen", 0, -62, 0, 1.15, id="statue_queen", block=4)
for sx in (-1, 1):
    for i, z in enumerate((40, 24, -12, -28, -44, -78, -94, -110)): L.put("gold/lamp" if i % 2 else "gold/urn", sx * 6.4, z, 0, 1.1, block=1)
    for x, z, w, d in ((15, 40, 3, 2), (15, -30, 3, 4), (15, -90, 3, 4)):       # clipped beds, each with somebody clipped out of box in the middle
        for i in range(w): [L.put("gold/hedge", sx * (x + 2 + i * 4), z + e * d * 2, 0, 1.0, block=1) for e in (-1, 1)]
        for j in range(d): [L.put("gold/hedge", sx * (x + e * w * 4), z + (j - (d - 1) / 2) * 4, 90, 1.0, block=1) for e in (0, 1)]
    for x, z, k, y in ((21, 40, "topiary_ball", 0), (21, -34, "topiary_lady", 30), (21, -26, "topiary_gent", 210), (21, -96, "topiary_gent", 20), (21, -84, "topiary_lady", 200)): L.put("gold/" + k, sx * x, z, y * sx, 1.0, block=1.4)
    for z in (28, -4): L.put("gold/bench", sx * 20.5, z, -sx * 90, 1.0, block=1); L.put("gold/topiary_ball", sx * 17, z + 5, 0, 0.9, block=1)
    [L.put("nature/CommonTree_%d" % (1 + i % 5), sx * 37, z, i * 70, 1.0, tint=0.3 + 0.1 * i, block=1.5) for i, z in enumerate((52, 34, -26, -46, -66, -86, -106, -126))]
# ---------------------------------------------------------------- the Queen's house
L.put("great/gold_palace", 0, PZ, 0, 1.0, id="gold_palace", block=66); L.mark("throne_door", 0, PZ + 26, 0); L.put("play/door", 0, PZ + 10.6, 0, 1.0, 2.4, id="throne_door", to="throne", name="The Autumn Throne", lock="q:the_long_autumn>=4", shut="Ser Lucan has the gate.", model="none")
for sx in (-1, 1): L.put("fae/banner", sx * 17, PZ + 24, 0, 1.2, block=1); L.put("hall/lamp_sun", sx * 9, PZ + 23, 0, 1.2, block=1); [L.put("gold/urn", sx * (22 + 9 * i), PZ + 17, 0, 1.1, block=1) for i in range(4)]; [L.put("gold/topiary_spiral", sx * (26.5 + 9 * i), PZ + 17, 0, 1.0, block=1) for i in range(3)]; L.put("fae/statue", sx * 13, PZ + 30, 0, 1.2, block=2)
# ---------------------------------------------------------------- the party lawn: a birthday, seven years old
L.mark("party_lawn", TX, TZ, 180); L.put("gold/cake", TX, TZ - 4, 0, 1.0, id="cake", block=2); x, z = TX + 2.6, TZ - 3.0; L.put("play/npc", x, z, 24, who="footman"); L.put("gold/pavilion", TX + 22, TZ - 18, 0, 1.0, block=6); L.put("gold/harp", TX - 20, TZ - 18, 40, 1.0, block=2); L.put("play/lore", TX - 4.2, TZ - 2.2, -20, id="lore_guests"); L.put("play/lore", TX + 5.4, TZ - 6.2, 30, id="lore_cake")
for i, (dx, dz) in enumerate(((-13, 6), (-5, 13), (6, 13), (14, 6), (-22, 0), (24, 2), (0, 24), (-16, 20), (16, 20))): L.put("gold/table", TX + dx, TZ + dz, i * 40, 1.0, block=1.5)
for i in range(12): a = math.radians(i * 30 + 15); L.put("gold/lamp" if i % 2 else "fae/banner", TX + 34 * math.sin(a), TZ + 34 * math.cos(a), i * 30, 1.0, block=1) if L.near_roads()[int(TZ + 34 * math.cos(a) + HALF), int(TX + 34 * math.sin(a) + HALF)] > 4 else None
gs = [("dance", 0, -9, 5, "f"), ("dance", 180, -9, 6.3, "m"), ("dance", 60, 9, 5, "f"), ("dance", 240, 10, 6, "m"), ("talk", 90, -12, 9.4, "f"), ("nod", -90, -10.6, 9.4, "m"), ("cheer", 180, -2, 3.2, "m"), ("cheer", 200, 1.4, 3.6, "f"), ("fold_arms", 150, 5.2, 1.0, "m"), ("talk", 30, 15, 9.6, "f"), ("sit_ground", 0, 0, 18.6, "f"), ("talk", -120, 20, -10, "m")]
for i, (p, y, dx, dz, k) in enumerate(gs): L.put("play/npc", TX + dx, TZ + dz, y, who="guest", id="guest%d" % i, model="courtier_" + k, pose=p, dye="evergold")
# ---------------------------------------------------------------- her corner of it: the swing, the little house, the portrait, the calendar
L.mark("nursery", NX, NZ + 8, 180); L.put("gold/playhouse", NX - 9, NZ - 9, 40, 1.0, block=3); L.put("gold/swing", NX + 9, NZ - 6, -20, 1.0, block=2); L.put("gold/easel", NX - 11, NZ + 5, 70, 1.0, block=1); L.put("play/lore", NX - 10.2, NZ + 7.4, 70, id="lore_portrait"); L.put("gold/calendar", NX + 13, NZ + 8, -110, 1.0, block=1.5); L.put("play/lore", NX + 11.4, NZ + 9.8, -110, id="lore_calendar"); L.put("gold/bench", NX, NZ - 14, 0, 1.0, block=1)
for i in range(11): a = math.radians(i * 30 + 40); L.put("gold/hedge", NX + 23 * math.sin(a), NZ + 23 * math.cos(a), i * 30 + 40, 1.0, block=1)
# ---------------------------------------------------------------- the maze. There is a chair in the middle, and a leaf
S = 6.0; n = 11; cells = [[0] * n for _ in range(n)]; rr = random.Random(9); wall = {}
for i in range(n):
    for j in range(n): wall[(i, j, "e")] = wall[(i, j, "s")] = True
for i in range(n): wall[(i, -1, "s")] = True; wall[(-1, i, "e")] = True
st = [(n // 2, n // 2)]; seen = {st[0]}
while st:
    i, j = st[-1]; nb = [(a, b) for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)) if 0 <= a < n and 0 <= b < n and (a, b) not in seen]
    if not nb: st.pop(); continue
    a, b = rr.choice(nb); seen.add((a, b)); st.append((a, b))
    if a > i: wall[(i, j, "e")] = False
    elif a < i: wall[(a, j, "e")] = False
    elif b > j: wall[(i, j, "s")] = False
    else: wall[(i, b, "s")] = False
for k in ((n - 1, n // 2, "e"), (n // 2 - 1, -1, "s")): wall[k] = False
wall[(n // 2, n // 2, "e")] = wall[(n // 2 - 1, n // 2, "e")] = False; o = -(n - 1) / 2 * S
for (i, j, d), on in wall.items():
    if not on: continue
    x, z, y = (MX + o + i * S + S / 2, MZ + o + j * S, 90) if d == "e" else (MX + o + i * S, MZ + o + j * S + S / 2, 0); L.put("gold/hedge_tall", x, z, y, 1.55, block=2.5)
L.put("gold/hedge_arch", MX + o + n * S - S / 2 + 0.2, MZ, 90, 1.3); L.put("gold/hedge_arch", MX - S, MZ + o - S / 2, 0, 1.3); L.put("hall/watch_chair", MX, MZ - 1.4, 0, 1.0, block=1); L.put("play/chest", MX + 1.6, MZ + 0.6, 210, id="maze_chest", loot=4, uniq="ysmeres_leaf", block=1); L.mark("maze", MX, MZ, 90)
# ---------------------------------------------------------------- the lake, the orchard, the wilderness
L.put("gold/pavilion", LX + 40, LZ - 20, 30, 1.0, block=6); L.put("still/boat", LX + 27, LZ + 14, 60, 1.0, 0.35, block=2); L.put("make/bridge", LX, LZ - 60, 0, 1.0) if False else None; [L.put("gold/bench", LX + 41 * math.sin(a), LZ + 41 * math.cos(a), math.degrees(a) + 180, 1.0, block=1) for a in (0.7, 2.3, 4.0)]
for i in range(5):
    for j in range(5): L.put("nature/CommonTree_%d" % (1 + (i * 3 + j) % 5), OX - 22 + i * 11 + r.uniform(-1, 1), OZ - 22 + j * 11 + r.uniform(-1, 1), r.random() * 360, r.uniform(0.6, 0.75), tint=r.random(), block=1.2) if (i, j) not in ((2, 2), (2, 1), (1, 2)) else None
L.put("fae/arch", WX + 4, WZ + 20, face(WX + 4, WZ + 20, WX + 4, WZ + 60), 1.0, block=3); [L.put("fae/amber_spire", WX + d * math.sin(a), WZ + d * math.cos(a), a * 57, s, block=2) for a, d, s in ((0.8, 19, 1.0), (2.2, 21, 1.3), (3.6, 18, 0.9), (5.0, 22, 1.2))]
# ---------------------------------------------------------------- fights: the last of the Gilded, who have been told nobody is to come in
camp(L, "e_mile", 0, 210, 17, ["sentinel", "duellist", "gilded_archer", "sentinel"], 20, fire=False); camp(L, "e_mile2", 0, 150, 17, ["duellist", "duellist", "enchanter", "sentinel"], 20, fire=False)
camp(L, "e_lake", LX + 44, LZ + 34, 16, ["gilded_archer", "gilded_archer", "duellist", "enchanter"], 20, chest=3, fire=False); camp(L, "e_orchard", OX, OZ, 22, ["sentinel", "sentinel", "gilded_archer", "enchanter"], 20, chest=3, fire=False); camp(L, "e_glade", -84, 236, 14, ["duellist", "gilded_archer", "duellist"], 20, chest=2, fire=False); camp(L, "e_glade2", 96, 252, 14, ["sentinel", "enchanter", "gilded_archer"], 20, chest=2, fire=False)
camp(L, "e_wood", -268, 92, 15, ["bark_ogre", "shaman", "russet_hound", "russet_hound"], 21, tier="great", chest=3) if False else camp(L, "e_wood", -268, 92, 15, ["bark_ogre", "hound", "hound", "hound"], 21, tier="great", chest=3, fire=False); camp(L, "e_bees", 262, 96, 15, ["enchanter", "sentinel", "sentinel", "duellist", "gilded_archer"], 21, tier="great", chest=3, fire=False)
camp(L, "e_court", 0, -30, 26, ["sentinel", "sentinel", "duellist", "enchanter", "gilded_archer"], 21, g="q:the_long_autumn>=4", fire=False); camp(L, "e_steps", 0, -134, 20, ["duellist", "duellist", "sentinel", "sentinel", "enchanter"], 22, g="q:the_long_autumn>=4", tier="great", fire=False); camp(L, "e_maze1", MX - 12, MZ - 18, 8, ["duellist"], 21, fire=False); camp(L, "e_maze2", MX + 18, MZ + 12, 8, ["duellist"], 21, fire=False); camp(L, "e_maze3", MX - 18, MZ + 18, 8, ["sentinel"], 21, fire=False)
camp(L, "e_wild", WX, WZ, 20, ["sentinel", "duellist", "enchanter", "enchanter", "gilded_archer"], 22, tier="great", chest=4, fire=False); camp(L, "e_walk", 256, -44, 14, ["gilded_archer", "duellist", "duellist"], 21, chest=3, fire=False)
# ---------------------------------------------------------------- waystones and secrets
for nm, x, z, t in (("mile", 8.6, AZ - 14, "The Golden Mile"), ("gate", 15, GZ - 13, "The Palace Gate"), ("party", TX - 33, TZ + 12, "The Party Lawn"), ("steps", -24, PZ + 36, "The Queen's Steps")): L.put("play/waystone", x, z, 0, id="way_" + nm, name=t, block=2); L.mark("way_" + nm, x + 1.8, z + 1.8, 45)
for i, (x, z) in enumerate(((NX + 4, NZ + 14), (LX - 34, LZ + 18), (WX - 14, WZ - 10), (MX - 24, MZ + 24), (-15, GZ + 12))): L.put("play/whisperstone", x, z, i * 70, id="whisper_b%d" % (i + 1), block=1.5)
for i, (x, z) in enumerate(((-40, 276), (52, 200), (-220, 140), (228, 160), (LX - 8, LZ + 48), (OX + 34, OZ + 10), (-232, -60), (228, -100), (-90, -140), (96, -110))): L.put("play/dig", x, z, i * 40, id="dig_e%d" % i)
for i, (x, z, t) in enumerate(((-30, 262, 2), (34, 128, 3), (LX - 30, LZ - 30, 3), (OX - 30, OZ + 26, 3), (-222, 30, 3), (TX + 38, TZ + 28, 3), (NX + 22, NZ - 20, 4), (WX - 24, WZ + 14, 4), (-84, PZ + 30, 4), (84, PZ + 30, 4), (0, PZ - 36, 4), (-110, 118, 2))): L.put("play/chest", x, z, i * 77, id="chest_e%d" % i, loot=t, block=1.5)
for i, (k, x, z) in enumerate((("emberbloom", -36, 220), ("emberbloom", 40, 176), ("emberbloom", 120, 210), ("honeydew", OX - 8, OZ - 8), ("honeydew", OX + 14, OZ + 12), ("honeydew", 246, 110), ("ironroot", -250, 110), ("ironroot", -210, -150), ("mourncap", -120, 170), ("mourncap", LX - 20, LZ + 40), ("snowbell", NX + 16, NZ + 14), ("wailvine", WX + 10, WZ - 14), ("sunthistle", 220, 20), ("honeydew", TX - 30, TZ - 24))): L.put("play/herb", x, z, i * 31, kind=k, id="herb_e%d" % i)
L.put("play/lucan_letter", -20.5, GZ + 20, 40, id="letter_5"); L.put("play/lucan_letter", LX + 38.4, LZ - 18.2, 200, id="letter_6")
# ---------------------------------------------------------------- the wood
L.scatter({"nature/TwistedTree_1": 1, "nature/TwistedTree_2": 1, "nature/TwistedTree_3": 1, "nature/CommonTree_1": 1, "nature/CommonTree_2": 1, "nature/CommonTree_3": 1, "nature/CommonTree_4": 1, "nature/CommonTree_5": 1}, np.clip(wood * 0.95 + 0.03 * (1 - plate) * near, 0, 1), 7.0, (0.75, 1.5), 0.72, seed=2)
L.scatter({"nature/Bush_Common": 2, "nature/Bush_Common_Flowers": 2, "nature/Fern_1": 1, "nature/Plant_7_Big": 1}, np.clip(wood * 0.55 + 0.10 * (1 - mown), 0, 1) * (1 - plate) * near * (1 - aven), 4.0, (0.7, 1.3), 0.8, seed=5); L.scatter({"nature/Flower_3_Group": 2, "nature/Flower_4_Group": 2, "nature/Flower_3_Single": 1, "nature/Clover_1": 1}, np.clip(smooth(0.55, 0.8, f2) * 0.7, 0, 1) * near * (1 - aven) * (1 - 0.6 * mown), 2.6, (0.8, 1.3), 0.7, seed=6)
L.scatter({"nature/Rock_Medium_1": 1, "nature/Rock_Medium_2": 1, "nature/Rock_Medium_3": 1}, np.clip(0.05 + 0.5 * smooth(0.45, 0.9, L.slope()), 0, 0.55) * (1 - plate) * near * (1 - aven) * (1 - 0.8 * mown), 9, (0.6, 2.2), 1.7, seed=7, sink=-0.3)
L.save(dict(title="The Evergold", ground="evergold", music="evergold", start="start", places=[["The Golden Mile", 0, 214], ["The Palace Gate", 0, GZ], ["The Fountain", 0, CZ], ["The Party Lawn", TX, TZ], ["The Nursery Garden", NX, NZ], ["The Queen's Maze", MX, MZ], ["The Wilderness", WX, WZ], ["The Boating Lake", LX, LZ], ["The Orchard", OX, OZ], ["The Queen's House", 0, PZ], ["The Amberwold", 0, AZ + 14]]), dict(base="e0c27a", litter="d89a4a", path="f6e8c0", rock="c0a078", water="7fb0b8", tree="d88a2a"))
