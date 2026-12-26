"""The Hall of Mirrors: the Prince receives at noon, and it is always noon."""
from deep import *
D = Deep("mirrors", 8); q = np.random.default_rng(51); L = 7.0; zc = lambda i: -3.5 - 7 * i; G = "fff0c0"; n = 13
def bay(i, r, l, z=None): D.bay(zc(i) if z is None else z, "sun_" + r, "sun_" + l, "sun_floor", hw=5.5, sp=5.6, glow=G, e=2.2)
R = ["mirror", "window", "mirror", "window", "mirror", "gap", "mirror", "window", "mirror", "window", "mirror", "window", "mirror"]; Lf = ["window", "mirror", "window", "mirror", "gap", "mirror", "window", "mirror", "window", "mirror", "window", "mirror", "window"]
for i in range(n):
    bay(i, R[i], Lf[i])
    for k, sx in ((R[i], 1), (Lf[i], -1)):
        if k == "window": D.light(sx * 5.4, 6.8, zc(i), "ffe2a4", 7.0, 16, aim=(-sx * 0.75, -1.0, 0.1), cone=26, fog=0.6); D.shaft((sx * 5.5, 7.2, zc(i)), (-sx * 1.6, 0, zc(i) + 0.8), 1.4, 2.4, "ffe4a0", 0.6)
    if i % 2 == 1: D.put("hall/chandelier_sun", 0, 10.8, zc(i), i * 20); D.light(0, 7.4, zc(i), "ffd890", 2.4, 12)
    for sx in (-1, 1): D.put("hall/lamp_sun" if (i + sx) % 3 else "hall/plinth_vase", sx * 4.4, 0, zc(i) + 3.4, 0, block=1)
D.put("hall/sun_end_shut", 0, 0, 0, 180); D.put("hall/sun_end", 0, 0, -91, 0)
# two side galleries that lead nowhere anybody needs, as they do in palaces
def side(sx, z, name):
    for j in range(3): D.put("hall/sun_" + ("mirror" if j != 1 else "window"), sx * (12.6 + 7 * j - 0.0), 0, z, 90); D.put("hall/sun_mirror", sx * (12.6 + 7 * j), 0, z, 270); D.put("hall/sun_floor", sx * (12.6 + 7 * j), 0, z, 90); D.light(sx * (12.6 + 7 * j), 6.5, z, "ffd8a0", 2.2, 11)
    D.put("hall/sun_end_shut", sx * 30.1, 0, z, -90 * sx); m = M(4); [m.box("stone:e4cc9e:moss=0,bumpy=0.2,rough=0.5", (3.6, 11.4, 4.2), (sx * 7.7, 5.7, z + s * 3.9)) for s in (-1, 1)]; m.box("stone:e4cc9e:moss=0,bumpy=0.2,rough=0.5", (3.6, 6, 4.0), (sx * 7.7, 8.4, z)); m.box("stone:e6cc98:moss=0,bumpy=0.08,rough=0.12", (3.6, 0.3, 4.0), (sx * 7.7, -0.15, z)); D.solid(m)
side(1, zc(5), "a"); side(-1, zc(4), "b")
# steps down, and the court under the dome
m = M(5); S = "stone:e2c894:moss=0,bumpy=0.2,rough=0.4"; m.box(S, (6.4, 0.3, 5), (0, -0.16, -93.4)); [m.box("stone:e4cc9e:moss=0,bumpy=0.2,rough=0.5", (1.6, 8, 5.2), (sx * 3.4, 4, -93.5)) for sx in (-1, 1)]; m.box("stone:e4cc9e:moss=0,bumpy=0.2,rough=0.5", (8.4, 1.4, 5.2), (0, 7.4, -93.5)); D.solid(m)
Z = -(95.4 + 18 * math.cos(math.pi / 14)); D.put("hall/sun_court", 0, 0, Z, 0); D.put("hall/sun_disc", 0, 15.0, Z, 0, 1.0); D.light(0, 11.4, Z, "ffecb8", 5.0, 30, shadow=True, fog=0.0); D.shaft((0, 13, Z), (0, 0, Z), 2.4, 7.5, "fff0c0", 0.5)
# balustrade before the open arches, and the end of the world beyond
m = M(6); r = 17.0
for i in range(41):
    a = math.pi - 1.12 + i * 2.24 / 40; m.lathe(S, [(0.10, 0), (0.13, 0.1), (0.07, 0.3), (0.12, 0.55), (0.07, 0.75), (0.12, 0.85)], (math.sin(a) * 19.2, 0.0, Z + math.cos(a) * 19.2), n=8)
m.tube(S, [(math.sin(a) * 19.2, 0.92, Z + math.cos(a) * 19.2) for a in np.linspace(math.pi - 1.16, math.pi + 1.16, 40)], 0.16, 7); D.solid(m)
D.mark("halcyon_court", 0, 0, Z - 2.0, 0)
D.put("play/door", 0, 0, -0.8, 180, id="way_out", to="back", name="the Hall of Mirrors", out=True, model="hall/way_out"); D.mark("start", 0, 0, -3.0, 180); D.mark("from_glassnoon", 0, 0, -3.0, 180)
D.zone("mirrors_a", 0, 0, -24, 4.5, ["legionary", "acolyte", "legionary"], 11); D.zone("mirrors_b", 0, 0, -52, 4.5, ["legionary", "legionary", "acolyte", "glass_scarab"], 12); D.zone("mirrors_c", 0, 0, -78, 4.5, ["legionary", "legionary", "acolyte", "acolyte"], 12, "great"); D.zone("mirrors_side", 22, 0, zc(5), 4.5, ["glass_scarab", "glass_scarab", "glass_scarab"], 12)
for x, z, yaw, s in ((3.0, -14, 215, 1.0), (-3.2, -34, 40, 1.0), (3.2, -63, 230, 1.05), (-2.8, -70, 60, 0.95), (17, zc(5) + 2.8, 180, 1.0), (-18, zc(4) - 2.6, 10, 1.0)): D.put("hall/broken_mirror", x, 0, z, yaw, s, block=1)
D.put("play/chest", 28.4, 0, zc(5), 270, id="mirrors_chest1", loot=3); D.put("play/chest", -28.4, 0, zc(4), 90, id="mirrors_chest2", loot=2); D.put("play/lore", -24, 0, zc(4) + 2.6, 180, id="lore_mirror"); D.put("play/chest", 4.2, 0, -88.6, 270, id="mirrors_chest3", loot=2); D.put("play/waystone", -3.6, 0, -87, 90, id="way_mirrors", name="the Prince's Door"); D.mark("way_mirrors", -1.8, 0, -87, 270)
for i in range(0, n, 2): D.probe(0, 5, zc(i), 13, 12, 15)
D.probe(0, 7, Z, 38, 16, 38); D.probe(19, 5, zc(5), 23, 12, 13); D.probe(-19, 5, zc(4), 23, 12, 13)
D.save(dict(title="The Hall of Mirrors", start="start"), cell=0.36, gap=1.5, amb="8c9cd0", ambe=0.16, sky="9cc0ec", skye=0.6, rays=128, bounces=3, lift=0.3, gain=0.95)
