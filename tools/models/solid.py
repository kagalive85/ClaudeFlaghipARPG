"""Hard-surface modelling in plain numpy: bevelled blocks, lathes, tubes, cloth, rocks, crystals. Saves GLB with painted vertex channels.

Units metres, +y up, +z front. Vertex colour: r occlusion, g edge wear, b tone, a 1 - cloth sway.
Material names are "kind:rrggbb[:switch=value,...]" and are painted by the game's shaders.
"""
import json, math, os, struct, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../world")); import bake
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); TAU = math.tau; V3 = lambda *a: np.array(a, float)


def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def euler(x=0, y=0, z=0):
    a, b, c = [math.radians(t) for t in (x, y, z)]; X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return Y @ X @ Z


def aim(d, up=(0, 1, 0)):
    """Rotation taking +y to direction d."""
    y = unit(d); u = np.asarray(up, float); u = V3(1, 0, 0) if abs(y @ unit(u)) > 0.98 else u; x = unit(np.cross(u, y)); z = np.cross(x, y); return np.stack([x, y, z], 1)


def fbm(p, f=1.0, oct=3, seed=0):
    """Smooth value noise -1..1 for points (n,3)."""
    p = np.asarray(p, float) * f; out = np.zeros(len(p)); a, t = 1.0, 0.0
    for o in range(oct):
        q = p * 2 ** o + seed * 17.13 + o * 5.7; i = np.floor(q).astype(np.int64); u = q - i; u = u * u * (3 - 2 * u); s = np.zeros(len(p))
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): h = ((i[:, 0] + dx) * 374761393 + (i[:, 1] + dy) * 668265263 + (i[:, 2] + dz) * 2147483647) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; v = ((h ^ (h >> 16)) & 0xffff) / 32767.5 - 1; s += v * np.where(dx, u[:, 0], 1 - u[:, 0]) * np.where(dy, u[:, 1], 1 - u[:, 1]) * np.where(dz, u[:, 2], 1 - u[:, 2])
        out += a * s; t += a; a *= 0.5
    return out / t


def curve(P, n=24):
    """Catmull-Rom through points, n samples evenly spaced."""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, 16, endpoint=False): o.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    o.append(P[-1]); o = np.array(o); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; u = np.linspace(0, s[-1], n); return np.stack([np.interp(u, s, o[:, k]) for k in range(P.shape[1])], 1)


def normals(V, F, crease=38):
    """Splits triangles into smooth groups by crease angle. Returns (corner normals)."""
    V = np.asarray(V); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; fn = np.cross(b - a, c - a); ar = np.linalg.norm(fn, axis=1, keepdims=True); un = fn / np.maximum(ar, 1e-12); key = np.round(V * 2e4).astype(np.int64); _, w = np.unique(key, axis=0, return_inverse=True); w = w.reshape(-1); W = w[F]; m = W.reshape(-1); fi = np.repeat(np.arange(len(F)), 3); o = np.argsort(m, kind="stable"); ms, fs = m[o], fi[o]; st = np.searchsorted(ms, np.arange(ms.max() + 2)); cnt = np.diff(st); out = np.zeros((len(m), 3)); co = math.cos(math.radians(crease)); mx = int(cnt.max())
    for k in range(mx): j = st[m] + k; ok = k < cnt[m]; g = fs[np.minimum(j, len(fs) - 1)]; d = (un[fi] * un[g]).sum(1); ok &= d > co; out += np.where(ok[:, None], fn[g], 0)
    return unit(out).reshape(-1, 3, 3)


class M:
    def __init__(s, seed=1): s.d, s.r = {}, np.random.default_rng(seed); s.xf = [(np.eye(3), np.zeros(3))]; s.hits = []; s.colm = []; s.ao_min = 0.0

    def hit(s, size, at=(0, 0, 0), rot=None, base=False):
        """A plain block that stands in for the detailed mesh when things collide with it. A model with any of these collides with nothing else."""
        R, o = s.xf[-1]; Q = np.eye(3) if rot is None else euler(*rot) if isinstance(rot, tuple) else rot; sz = np.asarray(size, float); c = np.asarray(at, float) + ([0, sz[1] / 2, 0] if base else 0); V = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * sz / 2; s.hits.append((V @ Q.T + c) @ R.T + o); return s

    # ---- transform stack, so assemblies can be built in place
    def push(s, at=(0, 0, 0), rot=None, sc=1.0): R, o = s.xf[-1]; Q = (euler(*rot) if isinstance(rot, tuple) else np.eye(3) if rot is None else rot) * sc; s.xf.append((R @ Q, R @ np.asarray(at, float) + o)); return s

    def pop(s): s.xf.pop(); return s

    def add(s, mat, V, F, edge=0.0, tone=0.5, sway=0.0, crease=38, uv=None, at=(0, 0, 0), rot=None):
        V = np.asarray(V, float); F = np.asarray(F, int)
        if F.shape[1] == 4: F = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
        a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; F = F[np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-10]
        if rot is not None: V = V @ (euler(*rot) if isinstance(rot, tuple) else rot).T
        V = V + np.asarray(at, float); R, o = s.xf[-1]; V = V @ R.T + o; n = len(V); E, T, S = [np.broadcast_to(np.asarray(q, float), (n,)) for q in (edge, tone, sway)]; N = normals(V, F, crease); f = F.reshape(-1); C = np.stack([np.ones(len(f)), E[f], T[f], 1 - S[f]], 1); U = (np.zeros((n, 2)) if uv is None else np.asarray(uv, float))[f]; s.d.setdefault(mat, []).append((V[f], N.reshape(-1, 3), U, C)); return s

    # ---- primitives
    def box(s, mat, size, at=(0, 0, 0), rot=None, bevel=0.02, tone=None, jitter=0.0, base=False, taper=1.0):
        """Chamfered box centred on at (base=True: sits on at)."""
        x, y, z = [q / 2 for q in size]; b = min(bevel, x * 0.9, y * 0.9, z * 0.9); V, idx = [], {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    for ax in range(3): p = np.array([sx * (x - (0 if ax == 0 else b)), sy * (y - (0 if ax == 1 else b)), sz * (z - (0 if ax == 2 else b))]); k = taper if sy > 0 else 1; idx[(sx, sy, sz, ax)] = len(V); V.append(p * [k, 1, k])
        F = []; q = lambda *k: F.append([idx[i] for i in k])
        for ax in range(3):
            o = [a for a in range(3) if a != ax]
            for g in (-1, 1):
                c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; ks = []
                for u, v in c: t = [0, 0, 0]; t[ax] = g; t[o[0]] = u; t[o[1]] = v; ks.append((*t, ax))
                q(*(ks if (g > 0) == (ax != 1) else ks[::-1]))
        for ax in range(3):
            o = [a for a in range(3) if a != ax]
            for u in (-1, 1):
                for v in (-1, 1):
                    def k(e, face): t = [0, 0, 0]; t[ax] = e; t[o[0]] = u; t[o[1]] = v; return (*t, face)
                    f = [k(-1, o[0]), k(1, o[0]), k(1, o[1]), k(-1, o[1])]; q(*(f if (u * v > 0) == (ax != 1) else f[::-1]))
        T = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1): t = [idx[(sx, sy, sz, a)] for a in range(3)]; T.append(t if sx * sy * sz > 0 else t[::-1])
        V = np.array(V)
        if jitter: V = V + (s.r.random((len(V), 3)) - 0.5) * jitter * 0.0 + np.repeat((s.r.random((8, 3)) - 0.5) * jitter, 3, 0)
        if base: V = V + [0, y, 0]
        FF = np.array(F); FF = np.vstack([FF[:, [0, 1, 2]], FF[:, [0, 2, 3]], np.array(T)]); A = V[FF]; bad = (np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * (A.mean(1) - V.mean(0))).sum(1) < 0; FF[bad] = FF[bad][:, ::-1]; return s.add(mat, V, FF, edge=0.85, tone=s.r.uniform(0.3, 0.7) if tone is None else tone, crease=25, at=at, rot=rot)

    def stone(s, mat, size, at=(0, 0, 0), rot=None, rough=0.02, n=4, tone=None, seed=None, round_=0.35, base=False):
        """A dressed or weathered block: subdivided, rounded, gently lumpy."""
        P, F = [], []; sz = np.asarray(size, float) / 2; g = np.linspace(-1, 1, n + 1)
        for ax in range(3):
            for sg in (-1, 1):
                o = [a for a in range(3) if a != ax]; b = len(P) * (n + 1) ** 2; u, v = np.meshgrid(g, g, indexing="ij"); q = np.zeros(((n + 1) ** 2, 3)); q[:, ax] = sg; q[:, o[0]] = u.ravel(); q[:, o[1]] = v.ravel(); P.append(q); i, j = np.meshgrid(np.arange(n), np.arange(n), indexing="ij"); a = b + i * (n + 1) + j; f = np.stack([a, a + n + 1, a + n + 2, a + 1], -1).reshape(-1, 4); F.append(f if (sg > 0) == (ax != 1) else f[:, ::-1])
        P = np.vstack(P); F = np.vstack(F); rr = min(sz) * round_; core = P * sz; inner = np.clip(core, -(sz - rr), sz - rr); d = core - inner; L = np.linalg.norm(d, axis=1, keepdims=True); V = np.where(L > 1e-9, inner + d / np.maximum(L, 1e-9) * rr, core); sd = s.r.integers(1 << 20) if seed is None else seed; V = V + unit(V) * (fbm(V, 2.2 / max(sz.max(), 0.05), 3, sd) * rough * 2.4)[:, None]; ed = np.clip((np.sort(np.abs(P), 1)[:, 1] - 0.55) * 2.2, 0, 1)
        if base: V = V + [0, sz[1], 0]
        return s.add(mat, V, F, edge=ed * 0.9, tone=s.r.uniform(0.25, 0.75) if tone is None else tone, crease=50, at=at, rot=rot)

    def lathe(s, mat, prof, at=(0, 0, 0), rot=None, n=20, tone=0.5, crease=40, sweep=TAU, wob=0.0, edge=None, flute=0):
        prof = np.asarray(prof, float); a = np.linspace(0, sweep, n, endpoint=sweep < TAU - 1e-6); cl = sweep >= TAU - 1e-6; r = prof[:, None, 0] * (1 + wob * np.sin(a * 3 + prof[:, None, 1] * 2)) * (1 - (0.06 * (np.cos(a * flute) > 0.2) if flute else 0)); V = np.stack([r * np.sin(a), prof[:, None, 1] * np.ones(len(a)), r * np.cos(a)], -1).reshape(-1, 3); m, k = len(prof), len(a); i, j = np.meshgrid(np.arange(m - 1), np.arange(k if cl else k - 1), indexing="ij"); a0 = i * k + j; a1 = i * k + (j + 1) % k; F = np.stack([a0, a1, a1 + k, a0 + k], -1).reshape(-1, 4)
        q = ((prof[1:, 0] ** 2 + prof[1:, 0] * prof[:-1, 0] + prof[:-1, 0] ** 2) * np.diff(prof[:, 1])).sum(); F = F[:, ::-1] if q < -1e-7 or (abs(q) <= 1e-7 and prof[-1, 0] > prof[0, 0]) else F
        d1 = unit(np.diff(prof, axis=0)); bend = np.zeros(m); bend[1:-1] = np.clip(1 - (d1[1:] * d1[:-1]).sum(1), 0, 1); E = np.repeat(np.clip(bend * 2.5, 0, 0.9) if edge is None else np.full(m, edge), k); return s.add(mat, V, F, edge=E, tone=tone, crease=crease, at=at, rot=rot)

    def tube(s, mat, pts, rad, n=8, tone=0.5, flat=1.0, caps=True, edge=0.15, crease=60, wob=0.0, sway=0.0, seed=0):
        P = np.asarray(pts, float); m = len(P); r = np.broadcast_to(np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(rad)), rad) if np.ndim(rad) else rad, (m,)); T = unit(np.gradient(P, axis=0)); u = unit(np.cross(T[0], V3(0.13, 0.97, 0.21))); U = [u]
        for i in range(1, m): u = U[-1] - T[i] * (U[-1] @ T[i]); U.append(unit(u))
        U = np.array(U); W = np.cross(T, U); a = np.linspace(0, TAU, n, endpoint=False); V = P[:, None] + (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None] * flat) * r[:, None, None]; V = V.reshape(-1, 3)
        if wob: V = V + unit(V - np.repeat(P, n, 0)) * (fbm(V, 3.0, 2, seed) * wob * np.repeat(r, n))[:, None]
        i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing="ij"); a0 = i * n + j; a1 = i * n + (j + 1) % n; F = np.stack([a0, a1, a1 + n, a0 + n], -1).reshape(-1, 4); F = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
        if caps: V = np.vstack([V, P[0], P[-1]]); c = m * n; k = np.arange(n); F = np.vstack([F, np.stack([np.full(n, c), (k + 1) % n, k], 1), np.stack([np.full(n, c + 1), (m - 1) * n + k, (m - 1) * n + (k + 1) % n], 1)])
        return s.add(mat, V, F, edge=edge, tone=tone, crease=crease, sway=sway)

    def sheet(s, mat, fn, nu=12, nv=12, thick=0.0, tone=0.5, sway=None, edge=0.2, crease=70):
        """fn(u,v) -> (n,3) for u,v in 0..1. sway: fn(u,v)."""
        u, v = [q.ravel() for q in np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij")]; V = fn(u, v); i, j = np.meshgrid(np.arange(nu), np.arange(nv), indexing="ij"); a = i * (nv + 1) + j; F = np.stack([a, a + nv + 1, a + nv + 2, a + 1], -1).reshape(-1, 4); sw = 0 if sway is None else sway(u, v); e = np.maximum.reduce([u < 1e-6, u > 1 - 1e-6, v < 1e-6, v > 1 - 1e-6]) * 0.8 if edge else 0
        if thick: V2 = V - thick * vnorm(V, F); s.add(mat, V2, F[:, ::-1], tone=tone, sway=sw, crease=crease)
        return s.add(mat, V, F, tone=tone, sway=sw, edge=e, crease=crease)

    def prism(s, mat, poly, depth, at=(0, 0, 0), rot=None, bevel=0.015, tone=None):
        """Extrudes a convex or star-shaped outline (x,y, counter-clockwise) along z, chamfered."""
        P = np.asarray(poly, float); P = P if (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() > 0 else P[::-1]; n = len(P); c = P.mean(0); e1 = unit(P - np.roll(P, 1, 0)); e2 = unit(np.roll(P, -1, 0) - P); nn = unit(np.stack([e1[:, 1] + e2[:, 1], -(e1[:, 0] + e2[:, 0])], 1)); I = P - nn * bevel; d = depth / 2; L = [np.c_[I, np.full(n, d)], np.c_[P, np.full(n, d - bevel)], np.c_[P, np.full(n, -d + bevel)], np.c_[I, np.full(n, -d)]]; V = np.vstack(L + [np.array([[*c, d], [*c, -d]])]); F = []; k = np.arange(n); k2 = (k + 1) % n
        for a in range(3): F += [np.stack([a * n + k2, a * n + k, (a + 1) * n + k], 1), np.stack([a * n + k2, (a + 1) * n + k, (a + 1) * n + k2], 1)]
        F += [np.stack([np.full(n, 4 * n), k, k2], 1), np.stack([np.full(n, 4 * n + 1), 3 * n + k2, 3 * n + k], 1)]; ed = np.r_[np.full(4 * n, 0.8), 0, 0]; return s.add(mat, V, np.vstack(F), edge=ed, tone=s.r.uniform(0.35, 0.65) if tone is None else tone, crease=28, at=at, rot=rot)

    def rock(s, mat, size, at=(0, 0, 0), rot=None, seed=0, n=10, lump=0.35, facet=True, tone=0.5):
        th = np.linspace(0, math.pi, n + 1); ph = np.linspace(0, TAU, n * 2, endpoint=False); T, H = np.meshgrid(th, ph, indexing="ij"); D = np.stack([np.sin(T) * np.cos(H), np.cos(T), np.sin(T) * np.sin(H)], -1).reshape(-1, 3); r = 1 + lump * fbm(D, 1.6, 4, seed); r = np.minimum.reduce([r] + [0.92 / np.maximum((D @ unit(np.random.default_rng(seed * 31 + k).normal(size=3))), 0.2) for k in range(9)]) if facet else r; V = D * r[:, None] * (np.asarray(size, float) / 2); m = n * 2; i, j = np.meshgrid(np.arange(n), np.arange(m), indexing="ij"); a = i * m + j; b = i * m + (j + 1) % m; F = np.stack([a, b, b + m, a + m], -1).reshape(-1, 4); return s.add(mat, V, F, edge=0.35, tone=tone, crease=24 if facet else 70, at=at, rot=rot)

    def crystal(s, mat, h, r, at=(0, 0, 0), rot=None, sides=6, tip=0.35, seed=0):
        q = np.random.default_rng(seed); a = np.linspace(0, TAU, sides, endpoint=False) + q.random(sides) * 0.35; w = r * (0.8 + 0.4 * q.random(sides)); lo = np.stack([np.cos(a) * w * 0.72, np.zeros(sides), np.sin(a) * w * 0.72], 1); mid = np.stack([np.cos(a) * w, h * (1 - tip) * (0.85 + 0.25 * q.random(sides)), np.sin(a) * w], 1); V = np.vstack([lo, mid, [[(q.random() - 0.5) * r * 0.6, h, (q.random() - 0.5) * r * 0.6]], [[0, 0, 0]]]); k = np.arange(sides); k2 = (k + 1) % sides; F = np.vstack([np.stack([k2, k, sides + k], 1), np.stack([k2, sides + k, sides + k2], 1), np.stack([sides + k2, sides + k, np.full(sides, 2 * sides)], 1)]); return s.add(mat, V, F, edge=0.6, crease=5, at=at, rot=rot)

    # ---- assemblies
    def wall(s, mat, w, h, t=0.4, at=(0, 0, 0), rot=None, course=0.34, broken=0.0, seed=0, skip=None, rough=0.02):
        """Coursed masonry with staggered joints. broken 0..1 eats the top. skip(x,y) leaves openings."""
        r = np.random.default_rng(seed); s.push(at, rot); y = 0; row = 0
        while y < h - 0.02:
            c = min(course * r.uniform(0.85, 1.15), h - y); x = -w / 2 - (r.random() * 0.3 if row % 2 else 0)
            while x < w / 2 - 0.03:
                L = r.uniform(1.2, 2.3) * course; x2 = min(x + L, w / 2); x1 = max(x, -w / 2); x += L; top = h * (1 - broken * (0.45 + 0.55 * math.sin(x1 * 1.9 + seed) + r.random() * 0.35))
                if x2 - x1 < 0.06 or (broken and y + c * 0.6 > top) or (skip and skip((x1 + x2) / 2, y + c / 2)): continue
                s.stone(mat, (x2 - x1 - 0.014, c - 0.014, t * r.uniform(0.94, 1.05)), ((x1 + x2) / 2, y + c / 2, r.uniform(-0.012, 0.012)), None, rough, 3)
            y += c; row += 1
        s._mortar(mat, w, h, t, broken, seed, skip)
        k = max(1, round(w / 0.34)); dx = w / k; last = None; run = 0
        for i in range(k + 1):
            iv = None
            if i < k:
                x = -w / 2 + (i + 0.5) * dx; top = h * (1 - broken * (0.45 + 0.55 * math.sin(x * 1.9 + seed) + 0.17)); iv = []; a = None
                for yy in np.arange(0.075, h, 0.15):
                    ok = yy < top + 0.1 and not (skip and skip(x, yy))
                    if ok and a is None: a = yy - 0.075
                    if not ok and a is not None: iv.append((round(a, 2), round(yy - 0.075, 2))); a = None
                if a is not None: iv.append((round(a, 2), round(h if top >= h else min(top, h), 2) if not broken else round(yy + 0.075, 2)))
                iv = tuple(iv)
            if iv != last:
                if last: x0, x1 = -w / 2 + run * dx, -w / 2 + i * dx; [s.hit((x1 - x0, b - a, t), ((x0 + x1) / 2, (a + b) / 2, 0)) for a, b in last if b - a > 0.1]
                last, run = iv, i
        return s.pop()

    def _mortar(s, mat, w, h, t, broken, seed, skip):
        """What lies between the stones of a wall, a little behind their faces: without it daylight shows through the joints."""
        keep = s.r.bit_generator.state; e = 0.03; k = max(1, round(w / (0.12 if skip else 0.34))); dx = w / k; d = max(t * 0.94 - 0.13, t * 0.4); last = None; run = 0
        def solid(x, y): return not (skip and any(skip(x + a, y + b) for a, b in ((0, 0), (0.17, 0), (-0.17, 0), (0, 0.17), (0, -0.17), (0.12, 0.12), (-0.12, 0.12), (0.12, -0.12), (-0.12, -0.12))))
        for i in range(k + 1):
            iv = None
            if i < k:
                x = -w / 2 + (i + 0.5) * dx; top = h - e
                if broken: top = min(h * (1 - broken * (0.45 + 0.55 * math.sin(q * 1.9 + seed) + 0.36)) for q in (x - dx, x, x + dx)) - 0.12
                iv = []; a = None; Y = np.arange(0.05, max(top, 0.0), 0.10)
                for y in Y:
                    ok = solid(x, y)
                    if ok and a is None: a = y - 0.05
                    if not ok and a is not None: iv.append((round(a, 2), round(y - 0.05, 2))); a = None
                if a is not None: iv.append((round(a, 2), round(float(top) if not broken else math.floor(top / 0.12) * 0.12, 2)))
                iv = tuple(iv)
            if iv != last:
                if last:
                    x0, x1 = -w / 2 + max(run * dx, e), -w / 2 + min(i * dx, w - e)
                    for a, b in last:
                        if b - a > 0.1: s.box(mat, (x1 - x0, b - a, d), ((x0 + x1) / 2, (a + b) / 2, 0), bevel=0.006, tone=0.5)
                last, run = iv, i
        s.r.bit_generator.state = keep

    def arch(s, mat, span, spring, t=0.5, depth=0.5, at=(0, 0, 0), rot=None, pointed=0.0, n=11, seed=0, legs=True, key=None):
        """Voussoir arch. spring: height of the legs. pointed 0 round, 1 gothic."""
        s.push(at, rot); R = span / 2; r = np.random.default_rng(seed); A = np.linspace(0, math.pi, n + 1)

        def pt(a, rad):
            if pointed <= 0: return np.array([-math.cos(a) * rad, math.sin(a) * rad])
            off = R * pointed; q = rad + off; c = off if a < math.pi / 2 else -off; lim = math.acos(off / q); b = (a / (math.pi / 2)) * (lim) if a <= math.pi / 2 else ((math.pi - a) / (math.pi / 2)) * lim; x = c - math.cos(b) * q; return np.array([x if a <= math.pi / 2 else c + math.cos(b) * q, math.sin(b) * q])
        for i in range(n):
            g = 0.012 / R; a, b = A[i] + g, A[i + 1] - g; P = [pt(a, R), pt(b, R), pt(b, R + t), pt(a, R + t)]; m = key if key and i == n // 2 else mat; k = 1.12 if key and i == n // 2 else 1; P = np.array(P[::-1]) + [0, spring]; s.prism(m, P, depth * k * r.uniform(0.96, 1.04), bevel=0.02)
        if legs:
            for sx in (-1, 1):
                y = 0; i = 0
                while y < spring - 0.05: c = min(r.uniform(0.32, 0.5), spring - y); s.stone(mat, (t * 1.02, c - 0.012, depth), (sx * (R + t / 2), y + c / 2, 0), None, 0.015, 3); y += c
        return s.pop()

    def column(s, mat, h, r, at=(0, 0, 0), style="round", n=20, trim=None):
        trim = trim or mat; s.push(at); s.box(trim, (r * 3.0, r * 0.7, r * 3.0), (0, r * 0.35, 0), bevel=r * 0.12); s.lathe(trim, [(r * 1.42, r * 0.7), (r * 1.46, r * 0.9), (r * 1.3, r * 1.05), (r * 1.12, r * 1.15), (r * 1.2, r * 1.3), (r * 1.02, r * 1.45)], n=n); s.lathe(mat, [(r, r * 1.4), (r * 1.02, h * 0.35), (r * 0.88, h - r * 2.2)], n=n * (2 if style == "fluted" else 1), flute=12 if style == "fluted" else 0, crease=30 if style == "fluted" else 50); s.lathe(trim, [(r * 0.9, h - r * 2.2), (r * 1.05, h - r * 2.05), (r * 0.95, h - r * 1.9), (r * 1.15, h - r * 1.4), (r * 1.55, h - r * 0.75)], n=n); s.box(trim, (r * 3.2, r * 0.75, r * 3.2), (0, h - r * 0.375, 0), bevel=r * 0.12); return s.pop()

    def cloth(s, mat, w, h, at=(0, 0, 0), rot=None, folds=5, depth=0.05, taper=0.0, seed=0, cut="flat", trim=None, tone=0.5, sway=1.0):
        """Hanging cloth from its top edge, falling towards -y."""
        ph = seed * 1.7; s.push(at, rot)
        def f(u, v): k = 1 - taper * v; x = (u - 0.5) * w * k; bot = {"flat": 0 * u, "swallow": 0.16 * h * (1 - np.abs(u - 0.5) * 2), "point": -0.16 * h * (1 - np.abs(u - 0.5) * 2), "torn": 0.10 * h * np.abs(np.sin(u * 17 + ph) * np.sin(u * 7 + ph))}[cut]; return np.stack([x, -v * (h - bot * v), np.sin(u * TAU * folds + ph + v) * depth * (0.25 + v) + np.sin(v * 3 + ph) * depth], -1)
        s.sheet(mat, f, 6 * folds, 10, 0.008, tone, lambda u, v: v * sway)
        if trim:
            for q in (0.03, 0.97): s.sheet(trim, lambda u, v, q=q: f(np.clip(q + (u - 0.5) * 0.05, 0, 1), v) + [0, 0, 0.006], 1, 10, 0, 0.6, lambda u, v: v * sway)
            s.sheet(trim, lambda u, v: f(u, 0.93 + v * 0.05) + [0, 0, 0.007], 6 * folds, 1, 0, 0.6, lambda u, v: 0.95 * sway + 0 * u)
        return s.pop()

    def rope(s, mat, a, b, sag=0.2, r=0.015, n=12): t = np.linspace(0, 1, n)[:, None]; P = np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t; P[:, 1] -= sag * 4 * t[:, 0] * (1 - t[:, 0]); return s.tube(mat, P, r, 6)

    def join(s, o, at=(0, 0, 0), rot=None, sc=1.0):
        R = (euler(*rot) if isinstance(rot, tuple) else np.eye(3) if rot is None else rot); Q, t = s.xf[-1]; q = np.cbrt(np.linalg.det(Q)); f = lambda V: (V @ (R * sc).T + np.asarray(at, float)) @ Q.T + t
        for m, L in o.d.items():
            for V, N, U, C in L: s.d.setdefault(m, []).append((f(V), N @ R.T @ (Q / q).T, U, C))
        s.hits += [f(V) for V in o.hits]; s.colm += [(f(V), F) for V, F in o.colm]; return s

    def merged(s): return {m: [np.vstack([q[i] for q in L]) for i in range(4)] for m, L in s.d.items()}


def vnorm(V, F):
    t = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F; n = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]); o = np.zeros_like(V)
    for k in range(3): np.add.at(o, t[:, k], n)
    return unit(o)


def weld(V, N, U, C):
    k = np.round(np.hstack([V * 4000, N * 60, U * 400, C * 120])).astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); return V[i], N[i], U[i], C[i], inv.reshape(-1)


def save(path, objs, ao=True, floor=True, cell=None, reach=None, extras=None):
    """objs: M, or {name: M} for several nodes (lids, doors) sharing one occlusion pass."""
    objs = {os.path.basename(path): objs} if isinstance(objs, M) else objs; J = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[]); blob = bytearray(); mats = {}; parts = []; tot = 0
    for name, m in objs.items():
        for mat, (V, N, U, C) in m.merged().items(): parts.append([name, mat, *weld(V, N, U, C)])
    if ao:
        V = np.vstack([p[2] for p in parts]); N = np.vstack([p[3] for p in parts]); o = 0; T = []
        for p in parts: T.append(p[6].reshape(-1, 3) + o); o += len(p[2])
        ext = float((V.max(0) - V.min(0)).max()); a = bake.occlusion(V, N, np.vstack(T), cell=cell or max(0.02, min(0.16, ext / 60)), reach=reach or max(0.25, min(2.6, ext * 0.28)), floor=floor and V[:, 1].min() > -0.3); o = 0
        for p in parts: p[5] = p[5].copy(); lo = objs[p[0]].ao_min; p[5][:, 0] *= lo + (1 - lo) * a[o:o + len(p[2])]; o += len(p[2])

    def put(a, ct, ty, tgt=None, norm=False, mm=False):
        while len(blob) % 4: blob.append(0)
        J["bufferViews"].append({**dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes), **({"target": tgt} if tgt else {})}); blob.extend(a.tobytes()); A = dict(bufferView=len(J["bufferViews"]) - 1, componentType=ct, count=len(a), type=ty)
        if norm: A["normalized"] = True
        if mm: A["min"] = a.min(0).tolist(); A["max"] = a.max(0).tolist()
        J["accessors"].append(A); return len(J["accessors"]) - 1
    for name in objs:
        pr = []
        for nm, mat, V, N, U, C, I in parts:
            if nm != name: continue
            if mat not in mats: mats[mat] = len(J["materials"]); J["materials"].append(dict(name=mat, pbrMetallicRoughness=dict(baseColorFactor=[0.6, 0.6, 0.6, 1])))
            c = C.copy(); c[:, :3] = np.clip(c[:, :3], 0, 1) ** 2.2; pr.append(dict(attributes=dict(POSITION=put(V.astype("<f4"), 5126, "VEC3", 34962, mm=True), NORMAL=put(N.astype("<f4"), 5126, "VEC3", 34962), TEXCOORD_0=put(U.astype("<f4"), 5126, "VEC2", 34962), COLOR_0=put((np.clip(c, 0, 1) * 65535).astype("<u2"), 5123, "VEC4", 34962, norm=True)), indices=put(I.astype("<u4"), 5125, "SCALAR", 34963), material=mats[mat])); tot += len(I) // 3
        J["meshes"].append(dict(name=name, primitives=pr)); J["nodes"].append(dict(name=name, mesh=len(J["meshes"]) - 1, **({"translation": [float(v) for v in extras[name]]} if extras and name in extras else {}))); J["scenes"][0]["nodes"].append(len(J["nodes"]) - 1)
    H = [h for m in objs.values() for h in m.hits]; K = [c for m in objs.values() for c in m.colm]
    if H or K:
        V = np.array(H).reshape(-1, 3); q = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]]); I = (q[None] + (np.arange(len(H)) * 8)[:, None, None]).reshape(-1, 1)
        for v, f in K: I = np.vstack([I, np.asarray(f).reshape(-1, 1) + len(V)]); V = np.vstack([V, v])
        J["materials"].append(dict(name="stone:ff00ff")); J["meshes"].append(dict(name="hitbox", primitives=[dict(attributes=dict(POSITION=put(V.astype("<f4"), 5126, "VEC3", 34962, mm=True)), indices=put(I.astype("<u4"), 5125, "SCALAR", 34963), material=len(J["materials"]) - 1)])); J["nodes"].append(dict(name="hitbox", mesh=len(J["meshes"]) - 1)); J["scenes"][0]["nodes"].append(len(J["nodes"]) - 1)
    while len(blob) % 4: blob.append(0)
    J["buffers"].append(dict(byteLength=len(blob))); js = json.dumps(J, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4); os.makedirs(os.path.dirname(f"{ROOT}/assets/models/{path}.glb"), exist_ok=True); open(f"{ROOT}/assets/models/{path}.glb", "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + bytes(blob)); print(f"{path:28s} {tot:6d} tris"); return tot
