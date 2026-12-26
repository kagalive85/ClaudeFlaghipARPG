"""The Autumn Throne: a round room with trees for pillars and no roof but the leaves."""
from deep import *
D = Deep("throne", 9); q = np.random.default_rng(61); R = 27.0; D.put("hall/gold_floor", 0, 0, 0, 0, 1.3)
for i in range(18):
    a = (i + 0.5) * TAU / 18; w = {4: "winter", 7: "spring", 10: "summer", 13: "autumn"}.get(i)
    if i in (0, 17): continue
    D.put("hall/throne_wall", math.sin(a) * R, 0, math.cos(a) * R, math.degrees(a) + 180, block=1)
for k, a in (("winter", 66), ("spring", 122), ("summer", 238), ("autumn", 294)):
    b = math.radians(a); D.put("hall/window_" + k, math.sin(b) * (R - 1.6), 0, math.cos(b) * (R - 1.6), a + 180, block=1); c = {"winter": "8cb8ff", "spring": "ffa8d0", "summer": "ffc850", "autumn": "ff8a40"}[k]; D.panel((math.sin(b) * (R - 2.2), 5, math.cos(b) * (R - 2.2)), (-math.sin(b), 0, -math.cos(b)), 4.6, 9, c, 2.6); D.light(math.sin(b) * (R - 2.5), 8.6, math.cos(b) * (R - 2.5), c, 9.0, 26, aim=(-math.sin(b), -0.72, -math.cos(b)), cone=22, fog=0.8); D.shaft((math.sin(b) * (R - 1.8), 8.8, math.cos(b) * (R - 1.8)), (math.sin(b) * 9, 0, math.cos(b) * 9), 2.0, 3.6, c, 0.65)
for i in range(10): a = (i + 0.5) * TAU / 10; D.put("hall/gold_tree", math.sin(a) * 20.5, 0, math.cos(a) * 20.5, i * 47, 1.12, block=1)
# the way in: a short walk between hedges
m = M(4); S = "stone:dcc08c:moss=0,bumpy=0.2,rough=0.4"; m.box(S, (8.6, 0.3, 18), (0, -0.15, R + 8.2)); D.solid(m)
for j in range(2):
    for sx in (-1, 1): D.put("hall/throne_wall", sx * 4.7, 0, R + 4.6 + j * 9.2, -90 * sx, block=1)
D.put("hall/sun_end_shut", 0, 0, R + 14.4, 180, 0.95); D.put("play/door", 0, 0, R + 13.6, 180, id="way_out", to="back", name="the Autumn Throne", out=True, model="hall/way_out"); D.mark("start", 0, 0, R + 11.4, 180); D.mark("from_evergold", 0, 0, R + 11.4, 180); D.mark("throne_hall", 0, 0, 0, 0)
D.put("hall/throne", 0, 0, -13.5, 0, block=1); D.put("hall/day_bed", 0, 0, -6, 0, block=1); D.light(0, 6.5, -12, "ffd890", 3.6, 16)
for i in range(8): a = (i + 0.5) * TAU / 8; x, z = math.sin(a) * 16.8, math.cos(a) * 16.8; D.put("hall/lamp_sun", x, 0, z, 0, block=1); D.light(x, 2.6, z, "ffc870", 2.4, 8, fog=0.2)
D.light(0, 13, 0, "ffe0a8", 3.6, 30, shadow=True); D.shaft((3, 18, -4), (0, 0, -7), 2.6, 5.5, "ffe8b0", 0.6); D.light(0, 4.5, R + 8, "ffe0b0", 3.0, 13)
D.probe(0, 8, 0, 56, 20, 56); D.probe(0, 4, R + 8, 9, 9, 18)
D.save(dict(title="The Autumn Throne", start="start"), cell=0.42, gap=1.8, amb="8c84b8", ambe=0.18, sky="e8b868", skye=0.6, rays=128, bounces=3, lift=0.3, gain=0.95)
