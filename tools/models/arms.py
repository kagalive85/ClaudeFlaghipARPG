"""Every weapon in the game. Origin at the main grip, +Y runs up the shaft to the tip, +Z is the cutting edge.
Usage: arms.py [name ...]"""
import sys, math, numpy as np
from solid import *
# style: steel, edge/bright, grip, trim, accent (gem or glow), dark wood
S = dict(
    iron=dict(steel="iron:8d9096", trim="iron:5b5a5c", grip="leather:4a2f1f", gem="glass:7a4a20", wood="wood:6a4a31", dark="iron:3c3c40"),
    gilded=dict(steel="steel:d8d2c4", trim="gold:dca545", grip="leather:7a2622", gem="amber:e8811a:glow=0.7", wood="wood:e8dcc0", dark="gold:b8842c"),
    winter=dict(steel="silver:cfdcec", trim="silver:9fb4cc", grip="leather:2c3c58", gem="crystal:8fd0ff:glow=1.1", wood="wood:54606e", dark="steel:5a6c84"),
    bloom=dict(steel="bronze:8fa070", trim="bronze:6a7c44", grip="leather:4a5a2a", gem="glow:ff7ab8:glow=1.6", wood="wood:5f6e3a", dark="bronze:44542e"),
    noon=dict(steel="steel:f2e6c8", trim="gold:f0c060", grip="leather:9a5a2a", gem="sunglass:ffd070:glow=1.6", wood="wood:f0e0bc", dark="gold:c08a3a"),
    dusk=dict(steel="steel:4a4854", trim="bronze:7a5230", grip="leather:221a1e", gem="glow:ffa040:glow=2.2", wood="wood:2e2426", dark="iron:26242a"))
ALL = {}
def weapon(f): ALL[f.__name__] = f; return f

def blade(m, mat, st, sharp=True, n=None, seed=0, tone=0.55):
    """st: rows (y, back z, edge z, half thickness, ridge 0..1). Double bevelled section, back may be blunt."""
    st = np.array(st, float); k = n or max(16, len(st) * 6); t = np.linspace(0, len(st) - 1, k); i = np.minimum(t.astype(int), len(st) - 2); f = (t - i)[:, None]
    P0, P1, P2, P3 = st[np.maximum(i - 1, 0)], st[i], st[i + 1], st[np.minimum(i + 2, len(st) - 1)]; s = 0.5 * (2 * P1 + (P2 - P0) * f + (2 * P0 - 5 * P1 + 4 * P2 - P3) * f * f + (3 * P1 - P0 - 3 * P2 + P3) * f ** 3)
    y, b, e, h, r = s.T; h = np.maximum(h, 0.0006); e = np.maximum(e, b + 0.0008); mid = b + (e - b) * np.clip(r, 0.05, 0.95); bt = h * (0.25 if sharp else 0.8)
    ring = [np.stack(q, -1) for q in ((bt, y, b), (h, y, mid), (0 * h + 0.0004, y, e), (-0 * h - 0.0004, y, e), (-h, y, mid), (-bt, y, b))]; V = []; F = []
    for a in range(6):
        A, B = ring[a], ring[(a + 1) % 6]; o = len(V) * 2 * k if False else sum(len(v) for v in V); V.append(np.vstack([A, B])); j = np.arange(k - 1); F += [np.stack([o + j, o + j + 1, o + k + j], -1), np.stack([o + j + 1, o + k + j + 1, o + k + j], -1)]
    V = np.vstack(V); F = np.vstack(F); c = V.mean(0); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); q = V[F].mean(1); cen = np.stack([0 * q[:, 0], q[:, 1], np.interp(q[:, 1], y if y[-1] > y[0] else y[::-1], mid if y[-1] > y[0] else mid[::-1])], -1)
    if (np.einsum("ij,ij->i", fn, q - cen) > 0).mean() < 0.5: F = F[:, ::-1]
    m.add(mat, V, F, edge=np.tile(np.r_[np.zeros(k)], 12) + (np.abs(V[:, 0]) < 0.001) * 0.9, tone=tone, crease=25); return m
def gem(m, mat, at, r=0.018, rot=None): m.push(at, rot); m.lathe(mat, [(0, r * 0.9), (r * 0.6, r * 0.62), (r, 0), (r * 0.6, -r * 0.62), (0, -r * 0.9)], n=8, crease=10); return m.pop()
def wrap(m, mat, y0, y1, r, turns=9): m.lathe(mat, [(r * 0.92, y0), (r, y0 + 0.01), (r, y1 - 0.01), (r * 0.92, y1)], n=12); t = np.linspace(0, 1, turns * 12); return m.tube(mat, np.stack([r * 1.04 * np.cos(t * turns * TAU), y0 + (y1 - y0) * t, r * 1.04 * np.sin(t * turns * TAU)], -1), r * 0.16, 4, 0.3)
def vine(m, mat, y0, y1, r, turns=2, k=0.006, thorn=None):
    t = np.linspace(0, 1, 60); P = np.stack([r * np.cos(t * turns * TAU), y0 + (y1 - y0) * t, r * np.sin(t * turns * TAU)], -1); m.tube(mat, P, [k, k * 1.2, k * 0.5], 6)
    if thorn: [m.lathe(thorn, [(k * 1.4, 0), (0, k * 5)], P[i], aim(P[i] * [1, 0, 1] + [0, 0.3 * r, 0]), 5) for i in range(5, 58, 6)]
    return m

def sword(st, kind=0):
    c = S[st]; m = M(3); L, w = 0.98, 0.030; fancy = st not in ("iron",)
    if st == "iron": blade(m, c["steel"], [(0.09, -w, w, .0062, .5), (0.45, -w * .95, w * .95, .0058, .5), (0.82, -w * .8, w * .8, .005, .5), (L, -.002, .002, .001, .5)])
    elif st == "gilded": blade(m, c["steel"], [(0.10, -.022, .024, .006, .5), (0.30, -.026, .030, .006, .45), (0.62, -.021, .034, .0055, .4), (0.88, -.004, .034, .004, .4), (1.06, .030, .034, .001, .5)]); m.tube(c["trim"], curve([(0, .12, -.024), (0, .26, -.040), (0, .36, -.028)], 14), [.006, .005, .002], 6)
    elif st == "winter": blade(m, c["steel"], [(0.09, -.034, .034, .007, .5), (0.20, -.020, .020, .007, .5), (0.55, -.026, .026, .006, .5), (0.86, -.030, .030, .005, .5), (1.05, -.001, .001, .001, .5)]); blade(m, c["gem"], [(0.13, -.007, .007, .0095, .5), (0.5, -.006, .006, .008, .5), (0.80, -.001, .001, .004, .5)])
    elif st == "bloom": blade(m, c["steel"], [(0.09, -.018, .018, .006, .5), (0.26, -.040, .040, .006, .5), (0.45, -.022, .024, .006, .5), (0.70, -.036, .036, .005, .5), (1.02, -.001, .001, .001, .5)]); vine(m, c["trim"], .08, .5, .016, 2.5, .005, c["trim"])
    elif st == "noon": blade(m, c["steel"], [(0.09, -.036, .036, .006, .5), (0.5, -.030, .030, .006, .5), (0.95, -.028, .028, .005, .5), (1.08, -.001, .001, .001, .5)]); blade(m, c["gem"], [(0.12, -.010, .010, .009, .5), (0.6, -.009, .009, .008, .5), (0.93, -.001, .001, .004, .5)])
    else: blade(m, c["steel"], [(0.09, -.030, .032, .007, .5), (0.4, -.034, .036, .0065, .5), (0.75, -.028, .036, .0055, .45), (1.0, -.006, .030, .003, .4), (1.10, .012, .016, .001, .5)]); [m.box(c["gem"], (.016, .035, .006), (0, .16 + i * .11, 0), (0, 0, 45 if i % 2 else -45), .002) for i in range(6)]
    # hilt
    if st in ("iron", "dusk"): m.box(c["trim"], (.026, .024, .20), (0, .078, 0), bevel=.007, taper=.9); [m.rock(c["trim"], (.034, .034, .034), (0, .080, z), seed=2, n=6, lump=.05, facet=False) for z in (-.10, .10)]
    elif st == "gilded": m.tube(c["trim"], curve([(0, .115, -.125), (0, .072, -.085), (0, .078, 0), (0, .072, .085), (0, .125, .13)], 26), [.004, .012, .004], 8); [m.sheet(c["trim"], lambda u, v, s=s: np.stack([(u - .5) * .02, .085 + v * .075, s * (.028 + .03 * np.sin(v * 3)) + (u - .5) * .0], -1), 2, 6, .003) for s in (-1, 1)]
    elif st == "winter": [m.crystal(c["gem"], .085, .010, (0, .078, s * .02), (s * 78, 0, 0), 6, .4, 1) for s in (-1, 1)]; m.box(c["trim"], (.03, .028, .10), (0, .076, 0), bevel=.008)
    elif st == "bloom": [m.sheet(c["trim"], lambda u, v, a=a: np.stack([.018 * np.cos(a) * (1 - v) + (u - .5) * .035 * np.sin(v * 3 + .1) * np.sin(a), .07 + .018 * np.sin(v * 3.1), (.105 * v + .01) * np.sign(np.sin(a) + .01) * 1.0], -1), 3, 8, .004) for a in (1.3, -1.3)]; gem(m, c["gem"], (0, .078, 0), .022)
    else: m.push((0, .085, 0), (0, 90, 0)); m.lathe(c["trim"], [(.03, .006), (.042, 0), (.03, -.006)], rot=(90, 0, 0), n=20); [m.prism(c["trim"], [(-.009, .036), (.009, .036), (0, .085 if i % 2 else .062)], .010, rot=(0, 0, 90 + (i - 3) * 30 if i < 7 else -90 + (i - 10) * 30), bevel=.002) for i in range(14)]; m.pop()
    wrap(m, c["grip"], -.10, .066, .0150); m.lathe(c["trim"], [(0, -.150), (.018, -.145), (.026, -.128), (.020, -.108), (.013, -.100)], n=12)
    if fancy: gem(m, c["gem"], (0, -.128, .022), .011); gem(m, c["gem"], (0, .079, .0 if st != "bloom" else .05), .017 if st != "bloom" else .008)
    return m
def great(st):
    c = S[st]; m = M(5)
    if st == "iron":  # the family gravespade
        m.tube(c["wood"], [(0, -.62, 0), (.004, 0, 0), (0, .70, 0)], .0185, 10, wob=.12); m.tube(c["wood"], [(-.0, -.655, -.085), (0, -.66, 0), (0, -.655, .085)], .017, 8); m.box(c["trim"], (.04, .05, .06), (0, -.635, 0), bevel=.01); m.sheet(c["steel"], lambda u, v: np.stack([.022 * np.cos((u - .5) * 3) - .012 - .02 * v, .66 + v * .38, (u - .5) * .25 * (1 - .10 * v - .75 * np.clip((v - .72) / .28, 0, 1) ** 2.2)], -1), 14, 16, .007); m.lathe(c["trim"], [(.021, .52), (.024, .55), (.024, .70), (.014, .80)], n=12); m.box(c["trim"], (.010, .03, .24), (.008, .655, 0), bevel=.004); [m.lathe(c["trim"], [(.021, y), (.0245, y + .01), (.021, y + .02)], n=12) for y in (-.30, .10)]; wrap(m, c["grip"], -.12, .09, .0205, 10); return m
    L = 1.42; wrap(m, c["grip"], -.36, .10, .0185, 18); m.lathe(c["trim"], [(0, -.44), (.022, -.43), (.034, -.40), (.026, -.37), (.017, -.36)], n=12); m.lathe(c["trim"], [(.021, -.14), (.026, -.13), (.021, -.12)], n=12)
    if st == "gilded": blade(m, c["steel"], [(.14, -.05, .055, .010, .5), (.35, -.045, .080, .010, .45), (.80, -.030, .095, .009, .4), (1.18, .000, .105, .007, .4), (L, .085, .092, .001, .5)]); [m.tube(c["trim"], curve([(0, .16, s * .05), (0, .30, s * .12), (0, .42, s * .10), (0, .38, s * .075)], 16), [.010, .007, .002], 7) for s in (-1, 1)]
    elif st == "winter": [m.crystal(c["gem"], h, r, (x, .10, z), (a, 0, 0), 6, .5, i) for i, (h, r, x, z, a) in enumerate(((1.28, .060, 0, .01, 1), (.72, .034, .015, .05, 7), (.60, .030, -.015, -.045, -8), (.38, .024, .0, .075, 14)))]; blade(m, c["steel"], [(.12, -.075, .085, .024, .5), (.26, -.06, .075, .020, .5), (.42, -.01, .02, .012, .5)])
    elif st == "bloom": blade(m, c["steel"], [(.13, -.03, .03, .012, .5), (.38, -.085, .10, .011, .5), (.62, -.05, .06, .011, .5), (.95, -.075, .085, .009, .5), (L, -.002, .002, .001, .5)]); vine(m, c["trim"], .10, 1.0, .05, 3, .009, c["trim"]); gem(m, c["gem"], (0, .40, .0), .040)
    elif st == "noon": blade(m, c["steel"], [(.13, -.085, .085, .010, .5), (.7, -.075, .075, .010, .5), (1.25, -.080, .080, .008, .5), (L, -.002, .002, .001, .5)]); blade(m, c["gem"], [(.18, -.030, .030, .016, .5), (.8, -.024, .024, .014, .5), (1.20, -.002, .002, .006, .5)])
    else: blade(m, c["steel"], [(.13, -.07, .08, .013, .5), (.6, -.075, .095, .012, .5), (1.1, -.06, .11, .010, .45), (L, .04, .07, .002, .5)]); [m.box(c["gem"], (.030, .06, .009), (0, .26 + i * .16, .005), (0, 0, 45 if i % 2 else -45), .003) for i in range(6)]
    m.box(c["trim"], (.045, .05, .24), (0, .115, 0), bevel=.013); [m.lathe(c["trim"], [(0, -.022), (.020, -.012), (.022, .008), (.006, .040), (0, .06)], (0, .118, s * .12), (s * 90, 0, 0), 10) for s in (-1, 1)]; gem(m, c["gem"], (.026, .118, 0), .018); gem(m, c["gem"], (-.026, .118, 0), .018); return m
def sickle(st):
    c = S[st]; m = M(7); a = np.radians(np.linspace(-141, 82, 34)); R = .190; k = np.linspace(0, 1, 34); cz, cy = .200, .300
    wd = .040 * np.sin(np.clip(k * 1.05 + .16, 0, 1) * math.pi * .94) ** .8 * (1.25 if st in ("gilded", "dusk") else 1.0) + .002; V = []; F = []
    for sgn in (1, -1):
        for off, th in ((0, .0045), (.55, .0050), (1, .0004)):
            V.append(np.stack([0 * a + sgn * th * np.clip(1.2 - k, .15, 1), cy + (R - wd * off) * np.cos(a), cz - (R - wd * off) * np.sin(a) * -1 - .10], -1))
    n = len(a); q = lambda A, B, fl: [np.stack([A * n + j, (A * n + j + 1), B * n + j], -1)[:, ::fl] for j in [np.arange(n - 1)]] + [np.stack([A * n + j + 1, B * n + j + 1, B * n + j], -1)[:, ::fl] for j in [np.arange(n - 1)]]
    F = q(0, 1, 1) + q(1, 2, 1) + q(3, 4, -1) + q(4, 5, -1) + q(0, 3, -1); V = np.vstack(V); m.add(c["steel"], V, np.vstack(F), edge=np.repeat([0, 0, 1, 0, 0, 1], n) * .8, crease=30)
    m.tube(c["wood"] if st == "iron" else c["trim"], curve([(0, -.10, 0), (0, .02, 0), (0, .11, -.004), (0, .165, -.03)], 14), [.0155, .0135, .011], 9); wrap(m, c["grip"], -.085, .055, .0160, 8); m.lathe(c["trim"], [(0, -.125), (.017, -.118), (.020, -.105), (.014, -.092)], n=10); m.lathe(c["trim"], [(.016, .10), (.021, .115), (.014, .15)], n=10)
    if st != "iron": gem(m, c["gem"], (0, .125, .018), .012)
    if st == "bloom": vine(m, c["trim"], -.05, .15, .019, 2, .004, c["trim"])
    if st == "winter": [m.crystal(c["gem"], .07 - i * .008, .009, (0, .30 + .188 * math.cos(math.radians(-70 + i * 42)), .10 + .188 * math.sin(math.radians(-70 + i * 42))), (-70 + i * 42, 0, 0), 5, .5, i) for i in range(4)]
    return m
def bow(st):
    c = S[st]; m = M(9); H = .62
    limb = lambda s: curve([(0, s * .07, .010), (0, s * .24, .055 if st != "winter" else .075), (0, s * .44, .010), (0, s * (H - .02), -.095), (0, s * (H + .05), -.080 if st in ("gilded", "bloom", "dusk") else -.105)], 26)
    for s in (1, -1): m.tube(c["wood"], limb(s), [.0165, .013, .0065], 9, flat=.7)
    wrap(m, c["grip"], -.075, .075, .0185, 9); m.tube("linen:e8e0cc", [(0, -H, -.098), (0, 0, -.100), (0, H, -.098)], .0016, 4)
    for s in (1, -1): m.lathe(c["trim"], [(.0195, s * .080), (.0225, s * .095), (.0175, s * .115)][::s], n=10); m.lathe(c["trim"], [(.006, s * (H - .04)), (.011, s * (H - .02)), (.006, s * H)][::s], (0, 0, -.092), n=8)
    if st == "gilded": [m.sheet(c["trim"], lambda u, v, s=s, k=k: np.stack([(u - .5) * .03 * np.sin(v * 3 + .1), s * (.12 + k * .11 + v * .11), .045 + .05 * np.sin(v * 2.2) - k * .015], -1), 3, 8, .003) for s in (1, -1) for k in range(3)]
    if st == "winter": [m.crystal(c["gem"], .12 - k * .02, .010, (0, s * (.18 + k * .11), .05 - k * .03), (s * 0 + (50 if s > 0 else 130), 0, 0), 6, .5, k) for s in (1, -1) for k in range(3)]
    if st == "bloom": [vine(m.push((0, 0, .030)), c["trim"], s * .10, s * .46, .020, 3, .004, c["trim"]).pop() for s in (1, -1)]; [gem(m, c["gem"], (0, s * .30, .055), .014) for s in (1, -1)]
    if st == "noon": [m.prism(c["trim"], [(-.012, 0), (.012, 0), (0, .10 - k * .02)], .008, (0, s * (.14 + k * .09), .045 - k * .012), (0, 90, 0), .002) for s in (1, -1) for k in range(4)]
    if st != "iron": gem(m, c["gem"], (0, .0, .026), .014)
    return m
def staff(st):
    c = S[st]; m = M(11); m.tube(c["wood"], [(0, -.78, 0), (.006, -.3, .004), (-.004, .3, -.004), (0, .86, 0)], [.014, .0165, .0150], 10, wob=.12 if st in ("iron", "bloom", "dusk") else 0); wrap(m, c["grip"], -.14, .12, .0185, 12); m.lathe(c["trim"], [(0, -.84), (.012, -.82), (.020, -.78), (.016, -.74)], n=10)
    if st == "iron": [m.tube(c["wood"], curve([(0, .82, 0), (.05 * math.cos(a), .90, .05 * math.sin(a)), (.065 * math.cos(a), 1.0, .065 * math.sin(a)), (.012 * math.cos(a), 1.10, .012 * math.sin(a))], 14), [.013, .009, .004], 7, wob=.15, seed=i) for i, a in enumerate((0, 2.1, 4.2))]; gem(m, "glow:ffb050:glow=1.8", (0, .98, 0), .032)
    elif st == "gilded": [m.tube(c["trim"], curve([(0, .84, 0), (0, .90, s * .09), (0, 1.06, s * .13), (0, 1.17, s * .05), (0, 1.12, s * .02)], 20), [.012, .009, .003], 8) for s in (1, -1)]; m.crystal(c["gem"], .17, .032, (0, .93, 0), None, 7, .4, 2); [m.sheet(c["trim"], lambda u, v, a=a: np.stack([math.cos(a) * (.02 + .05 * np.sin(v * 2.5)) - math.sin(a) * (u - .5) * .05 * np.sin(v * 3 + .1), .82 + v * .12, math.sin(a) * (.02 + .05 * np.sin(v * 2.5)) + math.cos(a) * (u - .5) * .05 * np.sin(v * 3 + .1)], -1), 3, 6, .003) for a in np.arange(5) * 1.257]
    elif st == "winter": [m.crystal(c["gem"], h, r, (x, .82, z), (z * 420, 0, -x * 420), 6, .5, i) for i, (h, r, x, z) in enumerate(((.34, .032, 0, 0), (.22, .020, .02, .02), (.20, .018, -.03, .01), (.18, .018, .01, -.035), (.13, .014, .035, -.01), (.12, .014, -.02, .035)))]; m.lathe(c["trim"], [(.018, .76), (.030, .80), (.036, .84), (.028, .86)], n=6, crease=10)
    elif st == "bloom": [m.sheet("silk:e87ab0" if i % 2 else "silk:f4a8cc", lambda u, v, a=i * 1.047 + (.5 if i > 5 else 0), w=1 - (i > 5) * .35: np.stack([math.cos(a) * (.012 + .10 * w * np.sin(v * 1.9)) - math.sin(a) * (u - .5) * .09 * w * np.sin(v * 2.8 + .2), .88 + .12 * v * (1.2 if w < 1 else 1) + .02 * np.cos((u - .5) * 3), math.sin(a) * (.012 + .10 * w * np.sin(v * 1.9)) + math.cos(a) * (u - .5) * .09 * w * np.sin(v * 2.8 + .2)], -1), 5, 8, .002, .6) for i in range(12)]; gem(m, c["gem"], (0, .95, 0), .030); vine(m, c["trim"], .15, .85, .020, 4, .005, c["trim"])
    elif st == "noon": m.push((0, 1.0, 0), (0, 90, 0)); m.lathe(c["trim"], [(.085, .008), (.100, 0), (.085, -.008), (.078, 0), (.085, .008)], rot=(90, 0, 0), n=36); [m.prism(c["trim"], [(-.012, .098), (.012, .098), (0, .165 if i % 2 else .135)], .010, rot=(0, 0, i * 30), bevel=.002) for i in range(12) if i != 6]; gem(m, c["gem"], (0, 0, 0), .050); m.pop(); m.lathe(c["trim"], [(.016, .80), (.026, .84), (.014, .90)], n=10)
    else: m.tube(c["steel"], curve([(0, .80, 0), (0, .92, -.05), (0, 1.08, .0), (0, 1.12, .12), (0, 1.02, .17), (0, .94, .11)], 30), [.015, .012, .003], 8); m.tube(c["trim"], [(0, 1.085, .075), (0, 1.03, .075)], .003, 4); m.lathe(c["trim"], [(0, .06), (.012, .055), (.024, .035), (.020, .03), (.022, -.03), (0, -.035)], (0, .975, .075), n=6, crease=15); m.lathe(c["gem"], [(0, .028), (.016, .02), (.016, -.02), (0, -.028)], (0, .975, .075), n=6)
    return m
def ring(st):
    c = S[st]; m = M(13); R = .20; n = {"iron": 6, "gilded": 5, "winter": 8, "bloom": 7, "noon": 12, "dusk": 4}[st]; m.push((0, R - .01, 0), (0, 90, 0))
    m.lathe(c["steel"], [(R - .020, .007), (R + .012, .0045), (R + .030, 0), (R + .012, -.0045), (R - .020, -.007), (R - .020, .007)], rot=(90, 0, 0), n=48, crease=25)
    for i in range(n):
        a = i * 360 / n + 180 / n; m.push((0, 0, 0), (0, 0, a))
        if st in ("gilded", "dusk", "iron"): m.prism(c["steel"], [(-.05, R + .010), (.035, R + .012), (.075, R + .075), (.01, R + .045)], .009, bevel=.0035)
        elif st == "winter": m.crystal(c["gem"], .085, .013, (0, R + .01, 0), None, 6, .6, i)
        elif st == "bloom": m.prism(c["trim"], [(-.022, R + .01), (.022, R + .01), (.006, R + .07)], .012, bevel=.004)
        else: m.prism(c["trim"], [(-.020, R + .015), (.020, R + .015), (0, R + (.075 if i % 2 else .050))], .009, bevel=.003)
        m.pop()
    m.pop(); m.tube(c["trim"], [(0, .19, -(R - .02)), (0, .19, (R - .02))], .006, 6) if st in ("noon",) else None; m.push((0, 0, 0), (90, 0, 0)); wrap(m, c["grip"], -.055, .055, .0165, 7); m.pop(); [gem(m, c["gem"], (0, .012, z), .013) for z in (-.075, .075)] if st != "iron" else None; return m
def scythe():
    c = S["dusk"]; m = M(15); m.tube(c["wood"], curve([(0, -.95, .02), (0, -.4, -.015), (0, .2, .0), (0, .75, -.02), (0, .98, .03)], 40), [.017, .018, .016], 10, wob=.08); wrap(m, c["grip"], -.10, .10, .0205, 9); wrap(m, c["grip"], -.52, -.36, .0205, 8); k = np.linspace(0, 1, 40); V = []; n = 40
    spz = .02 + 1.02 * np.sin(k * 1.35) / math.sin(1.35); spy = 1.02 - .40 * (1 - np.cos(k * 1.9)) / (1 - math.cos(1.9)) + .10 * np.sin(k * 3.1); w = .125 * (1 - k ** 2.4) * np.clip(.55 + k * 2.2, 0, 1) + .002; d = np.gradient(np.stack([spz, spy], -1), axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nz, ny = d[:, 1], -d[:, 0]
    for sg in (1, -1):
        for off, th in ((0, .008), (.45, .0085), (1, .0004)): V.append(np.stack([0 * k + sg * th * (1.15 - k), spy + ny * w * off, spz + nz * w * off], -1))
    q = lambda A, B, fl: [np.stack([A * n + j, A * n + j + 1, B * n + j], -1)[:, ::fl] for j in [np.arange(n - 1)]] + [np.stack([A * n + j + 1, B * n + j + 1, B * n + j], -1)[:, ::fl] for j in [np.arange(n - 1)]]
    m.add("steel:6a6876:glow=0", np.vstack(V), np.vstack(q(0, 1, -1) + q(1, 2, -1) + q(3, 4, 1) + q(4, 5, 1) + q(0, 3, 1)), edge=np.repeat([0, .1, 1, 0, .1, 1], n), crease=30)
    m.tube("glow:ffb050:glow=3", np.stack([0 * k[2:30], (spy + ny * w * .32)[2:30], (spz + nz * w * .32)[2:30]], -1), .0092, 5); m.lathe(c["trim"], [(.018, .86), (.030, .90), (.034, .97), (.022, 1.06), (0, 1.12)], (0, 0, .015), n=8, crease=20); [m.lathe("bone:d8ccb4", [(0, .0), (.012, .0), (.013, .05), (0, .052)], (0, 1.05, -.03 - i * .0), (-60 + i * 25, 0, 0), 8) for i in range(3)]; m.tube(c["trim"], [(0, .80, -.02), (0, .70, -.06), (0, .56, -.055)], .003, 4); m.lathe(c["gem"], [(0, .024), (.014, .016), (.014, -.016), (0, -.024)], (0, .54, -.055), n=6); return m
for st in S:
    for k, f in (("sword", sword), ("great", great), ("sickle", sickle), ("bow", bow), ("staff", staff), ("ring", ring)): ALL[f"{k}_{st}"] = (lambda f=f, st=st: f(st))
ALL["scythe"] = scythe
@weapon
def spade(): return great("iron")
@weapon
def arrow(): m = M(1); m.tube("wood:a88a5a", [(0, -.36, 0), (0, .36, 0)], .0042, 6); m.prism("steel:c8ccd4", [(-.011, 0), (.011, 0), (0, .05)], .004, (0, .35, 0), bevel=.001); [m.prism("felt:d8c8a8", [(0, -.35), (.022, -.36), (.022, -.27), (0, -.24)], .0012, rot=(0, a, 0), bevel=.0003) for a in (0, 120, 240)]; return m
@weapon
def arrow_gold(): m = M(1); m.tube("gold:dca545", [(0, -.42, 0), (0, .42, 0)], .005, 6); m.crystal("amber:e8811a:glow=1.5", .10, .012, (0, .38, 0), None, 6, .7); [m.prism("silk:8e1f1c", [(0, -.40), (.030, -.42), (.024, -.30), (0, -.26)], .0014, rot=(0, a, 0), bevel=.0003) for a in (0, 120, 240)]; return m
@weapon
def halberd():
    c = S["gilded"]; m = M(17); m.tube(c["wood"], [(0, -.95, 0), (0, 1.15, 0)], .0175, 10); wrap(m, c["grip"], -.12, .10, .0200, 9); wrap(m, c["grip"], -.55, -.38, .0200, 8); blade(m, c["steel"], [(1.10, -.03, .03, .008, .5), (1.28, -.034, .034, .008, .5), (1.62, -.001, .001, .001, .5)]); m.lathe(c["trim"], [(.020, .90), (.032, .94), (.030, 1.08), (.020, 1.13)], n=10)
    m.push((0, 1.0, 0)); [m.sheet(c["steel"], lambda u, v: np.stack([0 * u, (v - .5) * .66 * (.30 + .70 * u) + .06 * u, .02 + u * .30 + .08 * np.cos((v - .5) * 3.0) * u], -1), 8, 14, .009)]; m.tube(c["trim"], curve([(0, .06, -.02), (0, .10, -.12), (0, .02, -.19), (0, -.03, -.13)], 18), [.012, .008, .002], 7); m.pop(); gem(m, c["gem"], (0, 1.01, 0), .034); m.lathe(c["trim"], [(0, -1.06), (.010, -1.03), (.022, -.97), (.018, -.92)], n=8); return m
@weapon
def lance():
    c = S["winter"]; m = M(19); m.tube(c["wood"], [(0, -.8, 0), (0, .9, 0)], .0175, 10); wrap(m, c["grip"], -.12, .10, .0200, 9); [m.crystal(c["gem"], h, r, (x, .82, z), (z * 300, 0, -x * 300), 6, .6, i) for i, (h, r, x, z) in enumerate(((.75, .038, 0, 0), (.30, .022, .02, .02), (.28, .02, -.025, .012), (.24, .02, 0, -.03)))]; m.lathe(c["trim"], [(.020, .72), (.036, .80), (.040, .86), (.026, .90)], n=6, crease=10); return m
@weapon
def spear_noon():
    c = S["noon"]; m = M(21); m.tube(c["wood"], [(0, -.95, 0), (0, 1.0, 0)], .0165, 10); wrap(m, c["grip"], -.12, .10, .0190, 9); blade(m, c["steel"], [(1.02, -.02, .02, .007, .5), (1.14, -.055, .055, .008, .5), (1.52, -.001, .001, .001, .5)]); blade(m, c["gem"], [(1.05, -.010, .010, .011, .5), (1.16, -.018, .018, .011, .5), (1.40, -.001, .001, .003, .5)]); [m.prism(c["trim"], [(-.014, 0), (.014, 0), (0, .11)], .010, (0, 1.02, 0), (a, 90, 0) if False else (0, 90, a), .002) for a in (70, -70, 110, -110)]; m.lathe(c["trim"], [(.017, .90), (.030, .96), (.024, 1.04)], n=10); m.cloth("silk:d8622a", .16, .30, (.02, .93, 0), None, 2, .02, .5, 3, "swallow", None); return m
@weapon
def shield_gilded(): c = S["gilded"]; m = M(23); m.push((-.05, 0, .0), (0, -90, 0)); m.sheet(c["steel"], lambda u, v: np.stack([(u - .5) * .52 * np.sin(np.clip(v * .9 + .12, 0, 1) * 2.9) ** .6, .42 - v * .92, .10 - .30 * (u - .5) ** 2 - .10 * (v - .4) ** 2], -1), 14, 18, .012); m.tube(c["trim"], [((s - .5) * 0 + .27 * math.sin(a) * (1 - .25 * max(0, -math.cos(a))), -.04 + .47 * math.cos(a), .045) for a in np.linspace(0, TAU, 40) for s in (0,)], .013, 6); gem(m, c["gem"], (0, .02, .11), .060); [m.prism(c["trim"], [(-.02, .07), (.02, .07), (0, .20)], .02, (0, .02, .085), (0, 0, a), .004) for a in range(0, 360, 45)]; m.pop(); return m
@weapon
def shield_noon(): c = S["noon"]; m = M(25); m.push((-.05, 0, .0), (0, -90, 0)); m.lathe(c["steel"], [(0, .10), (.14, .085), (.28, .035), (.33, 0), (.32, -.01), (0, .07)], rot=(90, 0, 0), n=32); m.lathe(c["trim"], [(.31, .015), (.345, .01), (.345, -.015), (.31, -.015)], rot=(90, 0, 0), n=32); gem(m, c["gem"], (0, 0, .10), .060); [m.prism(c["trim"], [(-.022, .08), (.022, .08), (0, .24 if i % 2 else .17)], .018, (0, 0, .070), (0, 0, i * 30), .004) for i in range(12)]; m.pop(); return m
@weapon
def club(): m = M(27); m.tube("wood:5a4030", [(0, -.35, 0), (.02, .1, 0), (0, .55, 0), (.02, .95, 0)], [.03, .045, .10, .085], 10, wob=.35); [m.rock("stone:7a7068", (.14, .13, .13), (.085 * math.cos(i * 2.2), .62 + i * .055, .085 * math.sin(i * 2.2)), (0, i * 60, 0), seed=i, n=5) for i in range(7)]; return m
@weapon
def hatchet(): m = M(29); m.tube("wood:6a4a31", [(0, -.28, 0), (.004, .1, 0), (0, .38, 0)], .015, 8, wob=.15); m.push((0, .33, 0)); m.sheet("iron:7d7a78", lambda u, v: np.stack([0 * u, (v - .5) * (.07 + .11 * u ** 1.6), -.03 + u * .17 + .02 * np.cos((v - .5) * 3) * u], -1), 7, 9, .012); m.box("iron:5b5a5c", (.034, .08, .05), (0, 0, -.01), bevel=.008); m.pop(); return m
@weapon
def rusty_sword(): m = M(31); blade(m, "iron:6e5a4a", [(.09, -.026, .026, .006, .5), (.4, -.024, .026, .0055, .5), (.70, -.022, .018, .005, .5), (.80, -.018, .004, .003, .5)]); m.box("iron:4e443c", (.024, .022, .17), (0, .078, 0), bevel=.006); wrap(m, "leather:3a2a1e", -.09, .066, .0145, 7); m.lathe("iron:4e443c", [(0, -.135), (.018, -.125), (.020, -.11), (.013, -.095)], n=10); return m
@weapon
def scissors():  # Nettle's and Maelis's shears
    c = S["bloom"]; m = M(33)
    for s in (1, -1): m.push((s * .006, .10, 0), (s * 11, 0, 0)); blade(m, "steel:b8c4a8", [(0, -.012, .014, .004, .5), (.2, -.010, .022, .004, .5), (.52, -.001, .002, .001, .5)]); m.tube(c["trim"], curve([(0, 0, 0), (0, -.10, -s * .035), (0, -.22, -s * .055), (0, -.25, -s * .01), (0, -.16, -s * .012)], 22), .009, 7); m.pop()
    gem(m, c["gem"], (0, .10, 0), .016); return m
if __name__ == "__main__":
    t = 0
    for k, f in ALL.items():
        if len(sys.argv) > 1 and not any(a in k for a in sys.argv[1:]): continue
        t += save("arms/" + k, f(), floor=False)
    print("total", t)
