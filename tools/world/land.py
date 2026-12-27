"""Landscape kit: sculpts a region's height, ground cover, water and placement lists. Units are metres, x east, z south.

A region script draws with this, then save() writes everything the game needs:
  height (uint16), cover (RGBA8: path, litter, rock, wet), tint + density maps, placements and markers (JSON), and a painted map.
"""
import numpy as np, json, os, zlib, math
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")


def smooth(a, b, x): x = np.clip((x - a) / (b - a + 1e-9), 0, 1); return x * x * (3 - 2 * x)


_feet = {}
def foot(k):
    """Ground plan of a model: x0, x1, z0, z1 of everything it is made of."""
    if k not in _feet:
        import struct; _feet[k] = None
        for d in ("models", "kits"):
            f = f"{ROOT}/assets/{d}/{k}.glb"
            if os.path.exists(f):
                b = open(f, "rb").read(200000 + os.path.getsize(f) * 0); n = struct.unpack("<I", b[12:16])[0]; b = open(f, "rb").read(20 + n); j = json.loads(b[20:]); A = [j["accessors"][p["attributes"]["POSITION"]] for m in j["meshes"] for p in m["primitives"]]
                if A and all("min" in a for a in A): _feet[k] = (min(a["min"][0] for a in A), max(a["max"][0] for a in A), min(a["min"][2] for a in A), max(a["max"][2] for a in A))
                break
    return _feet[k]


class Land:
    def __init__(s, name, size=1024, seed=1):
        s.name, s.size, s.n, s.seed = name, size, size + 1, seed; s.fields = {}; c = np.arange(s.n) - size / 2; s.X, s.Z = np.meshgrid(c, c); s.H = np.zeros((s.n, s.n)); s.path = np.zeros_like(s.H); s.litter = np.zeros_like(s.H); s.rock = np.zeros_like(s.H); s.wet = np.zeros_like(s.H); s.grass = np.ones_like(s.H); s.keep = np.zeros_like(s.H)
        s.items, s.marks, s.water, s.zones, s.houses, s.paths, s.rng = [], {}, [], [], [], [], np.random.default_rng(seed); s.taken = []; s.sea = None

    # ---- noise and base shape
    def noise(s, scale, octaves=5, seed=0, ridged=False, gain=0.5, warp=0.0):
        r = np.random.default_rng(s.seed * 1000 + seed); out = np.zeros((s.n, s.n)); amp, tot = 1.0, 0.0; X, Z = s.X, s.Z
        if warp: X, Z = X + warp * s.noise(scale * 0.7, 2, seed + 501), Z + warp * s.noise(scale * 0.7, 2, seed + 502)
        for o in range(octaves):
            f = 2 ** o / scale; m = int(math.ceil(s.size * f)) + 8; g = nd.gaussian_filter(r.standard_normal((m, m)), 0.6, mode="wrap"); g /= g.std(); v = nd.map_coordinates(g, [(Z + s.size / 2) * f + 3, (X + s.size / 2) * f + 3], order=3, mode="wrap", prefilter=True)
            out += amp * ((1 - np.abs(v) * 1.2) if ridged else v * 0.55); tot += amp; amp *= gain
        return out / tot

    def blob(s, x, z, r, fall=None):
        """1 inside radius r, easing to 0 over fall metres, with a wobbly edge."""
        fall = fall or r * 0.6; d = np.hypot(s.X - x, s.Z - z); return 1 - smooth(r, r + fall, d)

    def erode(s, it=90, amount=1.0, coarse=2):
        """Grid hydraulic erosion: rain runs downhill, cuts valleys and fills their floors."""
        H = nd.zoom(s.H, 1 / coarse, order=1); W = np.zeros_like(H); S = np.zeros_like(H); r = np.random.default_rng(s.seed + 7); k = [(0, 1), (0, -1), (1, 0), (-1, 0)]; H0 = H.copy()
        for i in range(it):
            W += 0.012 * (0.6 + 0.8 * r.random(H.shape)); L = H + W; F = [np.maximum(0, L - np.roll(L, d, (0, 1))) for d in k]; T = sum(F) + 1e-9; out = np.minimum(W, T * 0.24); flow = [f / T * out for f in F]; vel = np.sqrt(T) * out * 40; cap = np.clip(vel * 0.16, 0, 0.9); dig = np.clip((cap - S) * 0.32, -0.35, 0.30) * amount; dig = np.minimum(dig, T * 0.18 + 0.01); H -= dig; S += dig; fr = out / (W + 1e-9); mv = [S * fr * f / T for f in F]; W -= out; S -= sum(mv)
            for d, f, m in zip(k, flow, mv): W += np.roll(f, (-d[0], -d[1]), (0, 1)); S += np.roll(m, (-d[0], -d[1]), (0, 1))
            W *= 0.96
        D = nd.zoom(nd.gaussian_filter(H - H0, 1.15), (s.n / H.shape[0], s.n / H.shape[1]), order=1); s.H = s.H + D * (1 - s.keep); s.wear_map = D; return s

    def terrace(s, step, sharp=0.75, mask=1.0): q = s.H / step; f = q - np.floor(q); t = (np.floor(q) + smooth(sharp, 1.0, f) + f * 0.08) * step; s.H = s.H * (1 - mask) + t * mask

    def crags(s, amp=6.5, wave=26, lo=0.62, hi=1.25, ledge=6.0, seed=300):
        """Buttresses, gullies and ledges: every steep face is pushed in and out along its length, so that no cliff is a plain wall. Level ground is left alone."""
        gz, gx = np.gradient(nd.gaussian_filter(s.H, 3.0)); sl = np.hypot(gx, gz); m = nd.gaussian_filter(smooth(lo, hi, sl), 4.0); ux, uz = gx / (sl + 1e-6), gz / (sl + 1e-6)
        push = (s.noise(wave, 4, seed, ridged=True) - 0.1) * amp + s.noise(wave * 0.42, 3, seed + 1) * amp * 0.45; push -= nd.gaussian_filter(push, wave * 1.5); push *= m; a = np.arange(s.n, dtype=float); Z, X = np.meshgrid(a, a, indexing="ij")
        s.H = nd.map_coordinates(s.H, [Z + uz * push, X + ux * push], order=1, mode="nearest"); q = (s.H + s.noise(60, 3, seed + 2) * 5.0) / ledge; f = q - np.floor(q); s.H += (smooth(0.30, 0.95, f) - f) * ledge * 0.62 * m; return m

    # ---- sculpting
    def at(s, x, z): i, k = np.clip(z + s.size / 2, 0, s.size - 1.001), np.clip(x + s.size / 2, 0, s.size - 1.001); a, b = int(i), int(k); u, v = i - a, k - b; H = s.H; return float((H[a, b] * (1 - v) + H[a, b + 1] * v) * (1 - u) + (H[a + 1, b] * (1 - v) + H[a + 1, b + 1] * v) * u)

    def flat(s, x, z, r, h=None, fall=None, keep=True, square=None, yaw=0):
        h = s.at(x, z) if h is None else h
        if square:
            c, w = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); u = (s.X - x) * c - (s.Z - z) * w; v = (s.X - x) * w + (s.Z - z) * c; d = np.hypot(np.maximum(np.abs(u) - square[0], 0), np.maximum(np.abs(v) - square[1], 0)); m = 1 - smooth(0, fall or 14, d)
        else: m = s.blob(x, z, r, fall or r * 0.7)
        s.H = s.H * (1 - m) + h * m
        if keep: s.keep = np.maximum(s.keep, m)
        return h

    def raise_(s, x, z, r, h, fall=None): s.H += h * s.blob(x, z, r, fall)

    def line(s, pts, closed=False, step=3.0):
        """Smooth curve through points as dense samples."""
        P = np.array(pts, float); Q = np.vstack([P[-1], P, P[0], P[1]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
        for i in range(1, len(Q) - 2):
            a, b, c, d = Q[i - 1:i + 3]; m = max(2, int(np.linalg.norm(c - b) / step)); t = np.linspace(0, 1, m, endpoint=False)[:, None]; out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
        out.append(Q[-2][None]); return np.vstack(out)

    def dist(s, pts):
        """Distance to a polyline and the index of the nearest sample, everywhere."""
        L = pts if len(pts) > 40 else s.line(pts); M = np.ones((s.n, s.n), bool); I = np.zeros((s.n, s.n), int); a = np.clip(np.round(L + s.size / 2).astype(int), 0, s.size)
        for i in range(len(a) - 1):
            m = int(max(abs(a[i + 1] - a[i]).max(), 1)); q = np.round(np.linspace(a[i], a[i + 1], m + 1)).astype(int); M[q[:, 1], q[:, 0]] = False; I[q[:, 1], q[:, 0]] = i
        d, (iy, ix) = nd.distance_transform_edt(M, return_indices=True); return d, I[iy, ix], L

    def along(s, v, I, L):
        """Values given at the samples of a line, read everywhere at the nearest point ON the line, so that a sloping road is a ramp and not a flight of stairs."""
        best = np.full(I.shape, 1e9); out = np.zeros(I.shape)
        for k in (-1, 0, 1):
            i = np.clip(I + k, 0, len(L) - 2); a, b = L[i], L[i + 1]; ab = b - a; t = np.clip(((s.X - a[..., 0]) * ab[..., 0] + (s.Z - a[..., 1]) * ab[..., 1]) / np.maximum((ab ** 2).sum(-1), 1e-6), 0, 1)
            q = (a[..., 0] + ab[..., 0] * t - s.X) ** 2 + (a[..., 1] + ab[..., 1] * t - s.Z) ** 2; m = q < best; best = np.where(m, q, best); out = np.where(m, v[i] * (1 - t) + v[i + 1] * t, out)
        return out

    def saddle(s, pts, floor, width=11, side=0.85, seed=66):
        """A notch through the mountains: along the line the ground is no higher than the given floor heights, and it climbs away on both sides."""
        d, I, L = s.dist(pts); k = np.linspace(0, len(floor) - 1, len(L)); f = s.along(np.interp(k, np.arange(len(floor)), floor), I, L); up = np.maximum(d - width * (1 + 0.5 * s.noise(40, 3, seed)), 0); top = f + up * side * (1 + 0.55 * s.noise(34, 4, seed + 1)) + up ** 2 * 0.006
        k = 5.0; h = np.clip(0.5 + 0.5 * (s.H - top) / k, 0, 1); s.H = np.minimum(s.H, s.H * (1 - h) + top * h - k * h * (1 - h))

    def road(s, pts, width=4.0, level=0.75, shoulder=9.0, paint=1.0, sink=0.12, name=None, bridge=None, grade=0.44):
        """A path that is graded into the hillside and painted. Where the hill is steeper than the grade allows, the road is cut into it."""
        d, I, L = s.dist(pts); hh = np.array([s.at(*p) for p in L]); hh = nd.gaussian_filter1d(hh, 6, mode="nearest"); go = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; low = np.min(hh[None] + grade * np.abs(go[:, None] - go[None]), axis=1); cut = nd.gaussian_filter1d(hh - low, 2, mode="nearest"); hh = low
        if cut.max() > 1.5: j = int(np.argmax(cut)); print("  road %s cut %.1f m deep at (%.0f, %.0f), at its ends %.1f and %.1f" % (name, cut.max(), L[j][0], L[j][1], cut[0], cut[-1]))
        cw = s.along(cut, I, L); level = np.maximum(level, np.maximum(smooth(0.3, 3.0, cw), 0 if level < 0.5 else 1 - smooth(width * 0.5, width * 0.5 + 4, d))); shoulder = shoulder + 1.45 * cw; m = (1 - smooth(width * 0.5, width * 0.5 + shoulder, d)) * level
        old = getattr(s, "way", 0.0); core = 1 - smooth(width * 0.5, width * 0.5 + 2.5, d); bed = getattr(s, "bed", 0.0); m = np.maximum(m * (1 - old), core * m) * (1 - bed); s.way = np.maximum(old, 1 - smooth(width * 0.5 + 1, width * 0.5 + 7, d)); s.bed = np.maximum(bed, 1 - smooth(width * 0.35, width * 0.65, d))   # a side road does not tilt the road it leaves
        s.H = s.H * (1 - m) + (s.along(hh, I, L) - sink) * m; w = width * 0.5 + s.noise(14, 2, 77) * 0.9; s.path = np.maximum(s.path, (1 - smooth(w * 0.55, w + 0.8, d)) * paint); s.grass *= smooth(w * 0.6, w + 1.5, d); s.keep = np.maximum(s.keep, m); s.paths.append(dict(pts=L[::2].round(1).tolist(), w=width, name=name)); return L

    def near_roads(s): return np.minimum.reduce([s.dist(np.array(p["pts"]))[0] for p in s.paths])

    def river(s, pts, width=9, depth=2.2, bank=16, flow=1.0, drop=0.6, name="river"):
        """Cuts a channel that always runs downhill and lays a water ribbon in it."""
        d, I, L = s.dist(pts); h = np.array([s.at(*p) for p in L]); h = np.minimum.accumulate(nd.gaussian_filter1d(h, 5, mode="nearest")) - drop; w = width * 0.5 * (1 + 0.25 * s.noise(30, 2, 88)); hl = s.along(h, I, L); bed = hl - depth * (1 - smooth(0, 1, d / np.maximum(w, 0.1))) * 1.0; m = 1 - smooth(w, w + bank, d); tgt = np.where(d < w, bed, hl + (d - w) * 0.22); s.H = np.where(m > 0, np.minimum(s.H, s.H * (1 - m) + tgt * m), s.H); s.wet = np.maximum(s.wet, 1 - smooth(w, w + 4, d)); s.grass *= smooth(w - 0.5, w + 1.2, d); s.rock = np.maximum(s.rock, (1 - smooth(w * 0.6, w + 1.5, d)) * 0.7); s.keep = np.maximum(s.keep, m); s.water.append(dict(kind="ribbon", pts=np.c_[L, h].round(2).tolist(), w=width + 3.0, flow=flow, name=name)); return L, h

    def chasm(s, pts, width, depth, wall=5.0, jag=5.0, floor=None):
        """A sheer-sided gorge. Whoever falls in is the game's problem, not the landscape's."""
        d, I, L = s.dist(pts); w = width * 0.5 + s.noise(34, 4, 91) * jag; t = smooth(w - wall, w, d); b = (s.H - depth if floor is None else np.full_like(s.H, floor)) + s.noise(22, 4, 92) * 2.5; s.H = s.H * t + np.minimum(b, s.H) * (1 - t); m = 1 - smooth(w - 1, w + 3, d); s.rock = np.maximum(s.rock, m); s.grass *= 1 - m; s.keep = np.maximum(s.keep, m); return d, L

    def lake(s, x, z, r, level=None, depth=5, bank=14, shape=None, kind="water", skin=0.25):
        th = np.arctan2(s.Z - z, s.X - x); rr = r * (1 + 0.16 * np.sin(th * 2 + 1) + 0.09 * np.sin(th * 3 + 2.4) + 0.05 * np.sin(th * 5)); d = np.hypot(s.X - x, s.Z - z) - rr; level = s.at(x, z) - 0.5 if level is None else level; bed = level - depth * smooth(0, r * 0.7, -d) - skin; m = 1 - smooth(0, bank, d); shore = level + 0.35 + np.maximum(d, 0) * 0.08; s.H = np.where(d < 0, np.minimum(bed, s.H), s.H * (1 - m) + np.maximum(np.minimum(s.H, shore), level + 0.2) * m); s.wet = np.maximum(s.wet, 1 - smooth(0, 5, d)); s.grass *= smooth(-0.5, 2, d); s.water.append(dict(kind=kind, x=x, z=z, r=float(r * 1.35), level=round(float(level), 2))); s.keep = np.maximum(s.keep, (d < 4) * 1.0); return level

    def rim(s, inner, width, height, jag=0.35, seed=60):
        """Mountains round the edge so the world never shows its border."""
        d = np.maximum(np.abs(s.X), np.abs(s.Z)) * 0.55 + np.hypot(s.X, s.Z) * 0.45; k = smooth(inner, inner + width, d + s.noise(120, 3, seed) * 40); s.H += k * height * (1 + jag * s.noise(90, 5, seed + 1, ridged=True)); return k

    # ---- placing things
    def put(s, mdl, x, z, yaw=0.0, scale=1.0, dy=0.0, block=0.0, **kw): s.items.append(dict(k=mdl, x=round(float(x), 2), z=round(float(z), 2), r=round(float(yaw), 1), s=round(float(scale), 3), y=round(float(dy), 2), **kw)); s.taken.append((x, z, block)) if block else None; return s.items[-1]

    def over(s, mdl, x, z, Y, yaw=0.0, scale=1.0, block=0.0, **kw):
        """Like put, but at a height above the sea rather than above the ground: decks, boats, bridges."""
        it = s.put(mdl, x, z, yaw, scale, 0.0, block, **kw); it["_Y"] = float(Y); return it

    def mark(s, name, x, z, yaw=0.0, dy=0.0, **kw): s.marks[name] = dict(x=round(float(x), 2), z=round(float(z), 2), yaw=round(float(yaw), 1), dy=dy, **kw)

    def mark_at(s, name, x, z, Y, yaw=0.0, **kw): s.mark(name, x, z, yaw, **kw); s.marks[name]["_Y"] = float(Y)

    def clear(s, x, z, r): s.taken.append((x, z, r)); s.grass *= 1 - s.blob(x, z, r * 0.8, r * 0.35)

    def yard(s, x, z, r, fall=2.5, paint=0.95):
        """Ground worn bare by work."""
        s.path = np.maximum(s.path, np.clip(s.blob(x, z, r, fall) * (1.0 + 0.45 * s.noise(7, 3, 412)), 0, 1) * paint)

    def till(s, x, z, hw, hd, yaw):
        """A ploughed field: bare earth to its headlands, which wander a little."""
        c, w = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); u = (s.X - x) * c + (s.Z - z) * w; v = -(s.X - x) * w + (s.Z - z) * c; e = 0.8 * s.noise(9, 2, 416) + 0.5 * s.noise(3.5, 2, 417)
        d = np.maximum(np.abs(u) - hw, np.abs(v) - hd) + e; s.path = np.maximum(s.path, (1 - smooth(-0.9, 1.1, d)) * 0.96)

    def cobble(s, rounds=(), lanes=()):
        """Cobbles laid by people, not by compasses: round places (x, z, r) and lanes (points, width) that run into each other, with an edge the grass has been nibbling at."""
        e = 1.5 * s.noise(9, 2, 414) + 0.9 * s.noise(3.5, 2, 415); k = np.zeros_like(s.H); q = np.zeros_like(s.H)
        for x, z, r in rounds: d = np.hypot(s.X - x, s.Z - z) + e; k = np.maximum(k, 1 - smooth(r - 0.4, r + 1.0, d)); q = np.maximum(q, 1 - smooth(r + 0.9, r + 3.0, d))
        for pts, w in lanes: d = s.dist(pts)[0] + e * 0.45; k = np.maximum(k, 1 - smooth(w * 0.5 - 0.3, w * 0.5 + 0.9, d)); q = np.maximum(q, 1 - smooth(w * 0.5 + 0.4, w * 0.5 + 1.9, d))
        s.zonepave = np.maximum(getattr(s, "zonepave", 0 * s.H), k); s.path = np.maximum(s.path, np.maximum(k, q)); s.lanes = getattr(s, "lanes", []) + [dict(pts=list(p), w=w) for p, w in lanes]

    def trod(s, x, z, dx, dz, w=1.5, reach=34.0):
        """The way from a house door to the nearest road, worn into the grass by three hundred years of the same feet. dx, dz: straight out of the door."""
        s.yard(x + dx * 0.9, z + dz * 0.9, 0.9, 1.5, 0.9); best = None
        for p in s.paths:
            P = np.array(p["pts"]); v = P - [x, z]; d = np.hypot(v[:, 0], v[:, 1]); d = np.where(v @ [dx, dz] > 1.0, d, 1e9); i = int(d.argmin())
            if best is None or d[i] < best[0]: best = (d[i], P[i])
        if best is None or best[0] > reach or best[0] < 3.0: return
        a, b = np.array([x, z]), best[1]; c = a + np.array([dx, dz]) * min(best[0] * 0.55, 6.0); t = np.linspace(0, 1, 9)[:, None]; L = a * (1 - t) ** 2 + 2 * c * t * (1 - t) + b * t ** 2
        d = s.dist([tuple(q) for q in L])[0]; k = np.maximum(w * 0.5 + 0.35 * s.noise(9, 2, 413), 0.3); s.path = np.maximum(s.path, (1 - smooth(k * 0.6, k + 0.9, d)) * 0.85)

    def slope(s): gy, gx = np.gradient(nd.gaussian_filter(s.H, 0.8)); return np.hypot(gx, gy)

    def scatter(s, kinds, density, spacing, scale=(0.85, 1.25), slope=0.75, mask=None, seed=0, sink=0.0, border=0.0, collide=None, align=0.0):
        """Poisson-ish scatter. density: array 0..1. kinds: names or {name: weight}. Returns count."""
        r = np.random.default_rng(s.seed * 77 + seed + 13); names = list(kinds); w = np.array([kinds[k] for k in names], float) if isinstance(kinds, dict) else np.ones(len(names)); w /= w.sum(); cell = spacing; m = int(s.size / cell); gx, gz = np.meshgrid(np.arange(m), np.arange(m)); x = ((gx + 0.5 + (r.random((m, m)) - 0.5) * 0.95) * cell - s.size / 2).ravel(); z = ((gz + 0.5 + (r.random((m, m)) - 0.5) * 0.95) * cell - s.size / 2).ravel(); i, k = np.clip((z + s.size / 2).astype(int), 0, s.size), np.clip((x + s.size / 2).astype(int), 0, s.size); D = density * (1.0 if mask is None else mask); ok = (r.random(len(x)) < D[i, k]) & (s.slope()[i, k] < slope) & (s.path[i, k] < 0.12) & (s.wet[i, k] < 0.35) & (np.maximum(np.abs(x), np.abs(z)) < s.size / 2 - 4 - border); x, z = x[ok], z[ok]
        for tx, tz, tr in s.taken: q = np.hypot(x - tx, z - tz) > tr; x, z = x[q], z[q]
        kd = r.choice(len(names), len(x), p=w); sc = scale[0] + (scale[1] - scale[0]) * r.random(len(x)) ** 1.4; ya = r.random(len(x)) * 360; tn = r.random(len(x))
        for j, nm in enumerate(names):
            q = kd == j
            if q.any(): s.fields.setdefault(nm, []).append(np.stack([x[q], z[q], ya[q], sc[q], tn[q], np.full(q.sum(), sink)], 1))
        return len(x)

    def boulders(s, mask, scale=(0.5, 2.4), seed=6, strewn=0.04, fallen=0.62, sink=-0.35):
        """Fallen rock. It gathers where a steep face runs out into easier ground, and a little lies about elsewhere. Nothing rests on the face itself."""
        near = nd.gaussian_filter(nd.maximum_filter(smooth(0.80, 1.20, s.slope()), 11), 3.0); foot = near * smooth(0.10, 1.40, nd.gaussian_filter(s.H, 7.0) - s.H)
        n = s.scatter({"nature/Rock_Medium_1": 1, "nature/Rock_Medium_2": 1, "nature/Rock_Medium_3": 1}, np.clip(strewn + fallen * foot, 0, 0.75) * mask, 7.0, scale, 0.72, seed=seed, sink=sink); d = s.near_roads(); cut = 0
        for k, r in (("nature/Rock_Medium_1", 1.9), ("nature/Rock_Medium_2", 1.9), ("nature/Rock_Medium_3", 2.65)):      # the big ones keep their whole width off the road
            v = s.fields[k][-1]; q = d[np.clip((v[:, 1] + s.size / 2).astype(int), 0, s.size), np.clip((v[:, 0] + s.size / 2).astype(int), 0, s.size)] > v[:, 3] * r + 2.4; s.fields[k][-1] = v[q]; cut += int((~q).sum())
        print(f"  boulders {n - cut}, {cut} too wide for the roadside"); return n - cut

    # ---- output
    LOOSE = {"make/lamp": .35, "make/market": 1.9, "make/haybale": 1.1, "make/signpost": .35, "make/standing_stone": .9, "make/ruin_wall": 1.8, "make/tent": 1.9, "make/war_banner": .4, "make/spears": .8, "make/shield_ground": .6, "make/amber_growth": 1.2, "make/scarecrow": .5, "fae/statue": 1.1, "fae/amber_spire": 1.4, "fae/banner": .4, "fae/tent": 2.4, "fae/lamp": .4, "still/luggage": 1.2, "still/trunk": .7, "still/bench": 1.0, "still/lamp": .4, "still/stones": 1.0, "wait/sign": .5, "wait/snowman": .7, "wait/lamp": .4, "wait/carriage": 1.9, "wait/ice_a": 1.0, "wait/ice_b": 1.0, "wait/ice_c": 1.2, "bloom/foxglove": .9, "bloom/mushroom": 1.0, "bloom/root": 1.7, "bloom/pitcher": .9, "bloom/bell": .5, "bloom/hives": 1.2, "noon/pillar": 1.0, "noon/pillar_broken": 1.1, "noon/palm": .5, "noon/bags": 1.7, "noon/tent_red": 2.6, "noon/tent_blue": 2.6, "noon/banner_red": .5, "noon/banner_blue": .5, "noon/ballista": 1.6, "noon/shard_a": 1.0, "noon/shard_b": 1.0, "noon/shard_c": 1.0, "noon/wave": 1.6, "noon/cactus": .6, "noon/obelisk": 1.1, "hall/lamp_sun": .5, "hall/broken_mirror": 1.0, "gold/lamp": .4, "gold/urn": .6, "gold/topiary_spiral": .9, "gold/topiary_ball": .9, "gold/topiary_lady": .9, "gold/topiary_gent": .9, "gold/bench": 1.0, "gold/table": 1.3, "play/waystone": 1.1, "play/chest": .8, "play/herb": .4, "play/lore": .6, "play/whisperstone": .9, "play/dig": .8, "play/lantern_post": .5}
    FENCES = ("village/Prop_WoodenFence", "make/drywall", "bloom/trellis")

    def tidy(s):
        """Nothing loose stands in the middle of a road: it is moved to the verge, and fences leave a gap."""
        A, B, W = [], [], []
        for p in s.paths + getattr(s, "lanes", []): P = np.array(p["pts"], float); A.append(P[:-1]); B.append(P[1:]); W.append(np.full(len(P) - 1, p["w"] * 0.5))
        if not A: return
        A, B, W = np.vstack(A), np.vstack(B), np.concatenate(W); ab = B - A; ll = np.maximum((ab ** 2).sum(1), 1e-6); ends = np.array([q for p in s.paths for q in (p["pts"][0], p["pts"][-1])]); gone, moved = [], []
        def close(x, z): t = np.clip(((x - A[:, 0]) * ab[:, 0] + (z - A[:, 1]) * ab[:, 1]) / ll, 0, 1); q = A + ab * t[:, None]; d = np.hypot(q[:, 0] - x, q[:, 1] - z) - W; j = int(np.argmin(d)); return d[j], q[j], ab[j] / math.sqrt(ll[j]), W[j]
        for it in s.items:
            k = it["k"]; r = next((0.9 for f in s.FENCES if k.startswith(f)), None) or s.LOOSE.get(k) or (0.6 if k.startswith("props/") else 0.9 if k.startswith("village/Prop_") else 0.8 if k.startswith("nature/") else 0.6 if k.startswith("make/headstone") else None)
            if r is None or "_Y" in it or abs(it.get("y", 0)) > 0.3: continue
            r = r * max(it.get("s", 1.0), 0.8); x, z = it["x"], it["z"]; d, q, u, w = close(x, z)
            if d >= r + 0.25 - (0.3 if k.startswith("nature/") else 0): continue
            if k.startswith(s.FENCES): gone.append(it); continue
            if k.startswith("play/") and np.hypot(ends[:, 0] - x, ends[:, 1] - z).min() < 5.0 and it.get("id", "").startswith("lore"): continue
            for step in range(8):
                n = np.array([-u[1], u[0]]); side = 1.0 if (x - q[0]) * n[0] + (z - q[1]) * n[1] >= 0 else -1.0; x, z = q + n * side * (w + r + 0.35 + 0.1 * step); d, q, u, w = close(x, z)
                if d >= r + 0.2: break
            else:
                if not k.startswith("play/"): gone.append(it); continue
            dx, dz = x - it["x"], z - it["z"]; moved.append((k, round(math.hypot(dx, dz), 1))); m = s.marks.get(it.get("id", "-")); it["x"], it["z"] = round(float(x), 2), round(float(z), 2)
            if m: m["x"], m["z"] = round(m["x"] + float(dx), 2), round(m["z"] + float(dz), 2)
        s.items = [i for i in s.items if not any(i is g for g in gone)]; print("  roads cleared: moved", moved, "| taken away", [g["k"] for g in gone])

    def save(s, meta=None, palette=None):
        s.tidy()
        built = {id(q) for q in s.items if "_Y" in q}                # decks, boats, bridges: their height is given
        for q in [*s.items, *[m for m in s.marks.values() if isinstance(m, dict)]]:
            if "_Y" in q: q["y" if "k" in q else "dy"] = round(q.pop("_Y") - s.at(q["x"], q["z"]), 3)
        import settle; settle.items(s.items, s.H, built)
        d = os.path.join(ROOT, "assets/world", s.name); os.makedirs(d, exist_ok=True); lo, hi = float(s.H.min()), float(s.H.max()); q = ((s.H - lo) / (hi - lo) * 65535).round().astype("<u2"); open(f"{d}/height.bin", "wb").write(zlib.compress(q.tobytes(), 9)); sl = s.slope(); rock = np.clip(np.maximum(s.rock, smooth(0.70, 1.25, sl + s.noise(9, 2, 301) * 0.12)), 0, 1)
        pv = np.clip(getattr(s, "zonepave", 0) * np.ones_like(s.path), 0, 1)
        for x, z, r in (meta or {}).pop("paved", []): pv = np.maximum(pv, 1 - smooth(r - 2.5, r + 1.5, np.hypot(s.X - x, s.Z - z) + s.noise(14, 3, 320) * 1.6))
        s.path = np.maximum(s.path, smooth(0.05, 0.5, pv)); cov = np.stack([s.path * 0.5 + pv * 0.5, s.litter, rock, s.wet], -1)   # red: up to one half a trodden path, above it paving
        Image.fromarray((np.clip(cov, 0, 1)[:-1, :-1] * 255).astype(np.uint8), "RGBA").save(f"{d}/cover.dat", "PNG"); g = np.clip(s.grass * (1 - smooth(0.55, 0.95, sl)) * (1 - rock) * (1 - s.path), 0, 1); tn = s.noise(46, 4, 310) * 0.5 + 0.5; t2 = s.noise(17, 3, 311) * 0.5 + 0.5; ao = np.clip(0.5 + (nd.gaussian_filter(s.H, 1) - nd.gaussian_filter(s.H, 14)) * 0.10, 0, 1); Image.fromarray((np.clip(np.stack([g, tn, t2, ao], -1), 0, 1)[:-1, :-1] * 255).astype(np.uint8), "RGBA").save(f"{d}/growth.dat", "PNG")
        fl = settle.fields({k: np.vstack(v) for k, v in (s.fields or {}).items()}, s.H); blob = b""; head = {}
        for k, a in fl.items(): head[k] = [len(blob) // 4, len(a)]; blob += a.astype("<f4").tobytes()
        open(f"{d}/fields.bin", "wb").write(zlib.compress(blob, 9)); import bake; recs, rawlen = bake.write(s.houses, f"{d}/houses.bin"); json.dump(dict(house_raw=rawlen, name=s.name, size=s.size, lo=round(lo, 3), hi=round(hi, 3), sea=s.sea, fields=head, items=s.items, houses=recs, marks=s.marks, water=s.water, zones=s.zones, paths=s.paths, **(meta or {})), open(f"{d}/region.json", "w"), separators=(",", ":")); s.paint_map(f"{d}/map.jpg", palette or {}, sl, rock); print(s.name, f"height {lo:.0f}..{hi:.0f}", {k: len(v) for k, v in fl.items()}, len(s.items), "items", len(s.marks), "marks"); return s

    def paint_map(s, path, pal, sl, rock):
        """A hand-inked looking map, also used in the game's map screen."""
        c = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float); base, lit, pth, cl, wat, tree = [c(pal.get(k, v)) for k, v in (("base", "c9a35a"), ("litter", "b8743a"), ("path", "e2cfa0"), ("rock", "8a7f78"), ("water", "5f8795"), ("tree", "a4522a"))]; H = nd.gaussian_filter(s.H, 1.2); gy, gx = np.gradient(H); sh = np.clip(0.62 + (-gx * 0.7 - gy * 0.7) * 0.55, 0.25, 1.25); im = base[None, None] * np.ones((s.n, s.n, 1)); f = lambda m, col: im * (1 - m[..., None]) + col * m[..., None]; im = f(np.clip(s.litter, 0, 1) * 0.8, lit); im = f(np.clip(rock, 0, 1) * 0.9, cl); im = im * (0.86 + 0.2 * (s.noise(30, 4, 400)[..., None] * 0.5 + 0.5)) * sh[..., None]; im = f(np.clip(s.path, 0, 1), pth); W = np.zeros((s.n, s.n))
        for w in s.water:
            if w["kind"] == "ribbon": dd, _, _ = s.dist(np.array(w["pts"])[:, :2]); W = np.maximum(W, 1 - smooth(w["w"] * 0.42, w["w"] * 0.5, dd))
            else: W = np.maximum(W, (np.hypot(s.X - w["x"], s.Z - w["z"]) < w["r"]) & (s.H < w["level"]))
        if s.sea is not None: W = np.maximum(W, s.H < s.sea)
        im = f(W, wat); lev = np.abs(((H / 6) % 1) - 0.5) < (0.03 * (0.4 + np.hypot(gx, gy))); im *= (1 - 0.10 * lev)[..., None]; I = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((2048, 2048), Image.BICUBIC); D = ImageDraw.Draw(I); k = 2048 / s.n; o = s.size / 2
        for nm, a in ((n, np.vstack(v)) for n, v in (s.fields or {}).items()):
            if not any(t in nm for t in ("Tree", "Pine", "tree", "coral", "spire")): continue
            tc = tuple(int(x) for x in tree)
            for x, z, _, sc, tn, _ in a[np.argsort(a[:, 1])]: X, Y, R = (x + o) * k, (z + o) * k, 3.4 * sc * (1.5 if "Twisted" in nm else 1); q = 0.72 + 0.5 * tn; D.ellipse((X - R, Y - R * 1.3, X + R, Y + R * 0.7), fill=tuple(int(min(255, v * q)) for v in tc), outline=tuple(int(v * 0.45) for v in tc))
        for h in s.houses: X, Y = (h["x"] + o) * k, (h["z"] + o) * k; a = math.radians(-h["r"]); w, l = h["w"] * k * 0.55, h["l"] * k * 0.55; D.polygon([(X + u * w * math.cos(a) - v * l * math.sin(a), Y + u * w * math.sin(a) + v * l * math.cos(a)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fill=(122, 58, 42), outline=(50, 26, 20))
        for q in sorted(s.items, key=lambda q: q["k"].startswith("great/")):
            t = q["k"].split("/")[0]; B = None if t in ("nature", "play", "arms") else foot(q["k"]); S = q.get("s", 1.0)
            if B is None or min(B[1] - B[0], B[3] - B[2]) * S < 0.7 or max(B[1] - B[0], B[3] - B[2]) * S < 1.8: continue
            a = math.radians(q.get("r", 0)); X, Y = (q["x"] + o) * k, (q["z"] + o) * k; C, W_ = math.cos(a), math.sin(a); g = "hedge" in q["k"] or t == "bloom"; P = [(X + (u * C + v * W_) * S * k, Y + (-u * W_ + v * C) * S * k) for u, v in ((B[0], B[2]), (B[1], B[2]), (B[1], B[3]), (B[0], B[3]))]
            fill = tuple(int(v * 0.62) for v in c(pal.get("tree", "a4522a"))) if g else (122, 58, 42) if t == "great" else (150, 120, 92); D.polygon(P, fill=fill, outline=(50, 26, 20))
        I = I.filter(ImageFilter.MedianFilter(3)); I.save(path, quality=88)
