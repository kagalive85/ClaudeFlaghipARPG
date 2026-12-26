"""Places under a roof. Caves are carved from a field, halls are put together from parts, and bounced light is worked out ahead of time.

    D = Deep("hollow_oak"); D.cave(field, "cave:oak", 90000); D.put("play/chest", x, y, z, yaw); D.light(x, y, z, "ffb060", 3, 10); D.save(dict(...))
Writes assets/world/<name>/{region.json, light.bin} and assets/models/deep/<name>.glb. light.bin holds one small ambient cube per metre or so of open space.
"""
import os, sys, math, json, zlib, struct, numpy as np, numba as nb
from scipy import ndimage as nd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); sys.path.insert(0, ROOT + "/tools/models")
from build import *
from carve import *
import solid, bake

lin = lambda h: np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)])
AX = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)

@nb.njit(fastmath=True)
def _tap(C, x, y, z):
    n = C.shape; x = min(max(x, 0.0), n[0] - 1.001); y = min(max(y, 0.0), n[1] - 1.001); z = min(max(z, 0.0), n[2] - 1.001); i, j, k = int(x), int(y), int(z); u, v, w = x - i, y - j, z - k
    a = C[i, j, k] * (1 - u) + C[i + 1, j, k] * u; b = C[i, j + 1, k] * (1 - u) + C[i + 1, j + 1, k] * u; c = C[i, j, k + 1] * (1 - u) + C[i + 1, j, k + 1] * u; d = C[i, j + 1, k + 1] * (1 - u) + C[i + 1, j + 1, k + 1] * u; return (a * (1 - v) + b * v) * (1 - w) + (c * (1 - v) + d * v) * w

@nb.njit(fastmath=True)
def _see(C, lo, cell, p, d, L, soft):
    """How much of a light at distance L along d can be seen from p."""
    t = cell * 1.6; r = 1.0
    while t < L - cell * 1.2:
        h = _tap(C, (p[0] + d[0] * t - lo[0]) / cell, (p[1] + d[1] * t - lo[1]) / cell, (p[2] + d[2] * t - lo[2]) / cell)
        if h < cell * 0.35: return 0.0
        r = min(r, (h - cell * 0.35) * soft / t + 0.05); t += max(h * 0.8, cell * 0.5)
    return min(r, 1.0)

@nb.njit(fastmath=True)
def _hit(C, lo, cell, p, d, far):
    t = cell * 1.2
    while t < far:
        h = _tap(C, (p[0] + d[0] * t - lo[0]) / cell, (p[1] + d[1] * t - lo[1]) / cell, (p[2] + d[2] * t - lo[2]) / cell)
        if h < cell * 0.45: return t
        t += max(h * 0.9, cell * 0.45)
    return -1.0

@nb.njit(fastmath=True, parallel=True)
def _direct(P, N, L, C, lo, cell, all_dirs):
    """Light arriving at points. L rows: x y z r g b range dx dy dz cone(cos, -2 for all round) size. all_dirs: six faces instead of one normal."""
    n = len(P); out = np.zeros((n, 6 if all_dirs else 1, 3), np.float32); A = np.array([(1.0, 0, 0), (-1.0, 0, 0), (0, 1.0, 0), (0, -1.0, 0), (0, 0, 1.0), (0, 0, -1.0)])
    for i in nb.prange(n):
        d = np.zeros(3)
        for q in range(len(L)):
            l = L[q]; d[0], d[1], d[2] = l[0] - P[i, 0], l[1] - P[i, 1], l[2] - P[i, 2]; D = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) + 1e-6
            if D > l[6]: continue
            d /= D; c = 1.0
            if not all_dirs:
                c = N[i, 0] * d[0] + N[i, 1] * d[1] + N[i, 2] * d[2]
                if c <= 0.0: continue
            if l[10] > -1.5:
                s = -(d[0] * l[7] + d[1] * l[8] + d[2] * l[9])
                if s <= l[10]: continue
                c *= min(1.0, (s - l[10]) / (1.0 - l[10]) * 2.5)
            f = (D / l[6]) ** 4; f = max(1 - f, 0.0) ** 2 / max(D, 0.7); v = _see(C, lo, cell, P[i], d, D, 9.0) if D > cell * 3 else 1.0
            if v <= 0: continue
            for a in range(out.shape[1]):
                k = c * f * v
                if all_dirs: k *= max(0.0, A[a, 0] * d[0] + A[a, 1] * d[1] + A[a, 2] * d[2])
                out[i, a, 0] += l[3] * k; out[i, a, 1] += l[4] * k; out[i, a, 2] += l[5] * k
    return out

@nb.njit(fastmath=True, parallel=True)
def _gather(P, dirs, C, lo, cell, R, rcell, sky, far):
    """Average glow of whatever each probe sees, weighted towards six directions."""
    n = len(P); out = np.zeros((n, 6, 3), np.float32); A = np.array([(1.0, 0, 0), (-1.0, 0, 0), (0, 1.0, 0), (0, -1.0, 0), (0, 0, 1.0), (0, 0, -1.0)]); W = np.zeros(6)
    for a in range(6):
        for k in range(len(dirs)): W[a] += max(0.0, A[a, 0] * dirs[k, 0] + A[a, 1] * dirs[k, 1] + A[a, 2] * dirs[k, 2])
    for i in nb.prange(n):
        c = np.zeros(3)
        for k in range(len(dirs)):
            t = _hit(C, lo, cell, P[i], dirs[k], far)
            if t < 0: c[:] = sky
            else:
                x, y, z = int((P[i, 0] + dirs[k, 0] * t - lo[0]) / rcell), int((P[i, 1] + dirs[k, 1] * t - lo[1]) / rcell), int((P[i, 2] + dirs[k, 2] * t - lo[2]) / rcell); s = 0.0; c[:] = 0.0
                for r in range(2):
                    for u in range(-r, r + 1):
                        for v in range(-r, r + 1):
                            for w in range(-r, r + 1):
                                X, Y, Z = x + u, y + v, z + w
                                if 0 <= X < R.shape[0] and 0 <= Y < R.shape[1] and 0 <= Z < R.shape[2] and R[X, Y, Z, 3] > 0: s += R[X, Y, Z, 3]; c[0] += R[X, Y, Z, 0]; c[1] += R[X, Y, Z, 1]; c[2] += R[X, Y, Z, 2]
                    if s > 0: break
                if s > 0: c /= s
            for a in range(6): q = A[a, 0] * dirs[k, 0] + A[a, 1] * dirs[k, 1] + A[a, 2] * dirs[k, 2]; q = max(q, 0.0) / W[a]; out[i, a, 0] += c[0] * q; out[i, a, 1] += c[1] * q; out[i, a, 2] += c[2] * q
    return out

def ball_dirs(n): i = np.arange(n) + 0.5; z = 1 - 2 * i / n; a = i * 2.399963; r = np.sqrt(1 - z * z); return np.stack([np.cos(a) * r, z, np.sin(a) * r], 1)

def tint(mat):
    """Albedo and own light of a material name."""
    if ":" not in mat: return np.array([0.30, 0.22, 0.16]), np.zeros(3)
    k = mat.split(":"); c = lin(k[1]) if len(k[1]) == 6 and k[0] != "pic" else np.array([0.2, 0.18, 0.15]); g = 0.0
    for s in (k[2].split(",") if len(k) > 2 else []):
        if s.startswith("glow="): g = float(s[5:])
    if k[0] in ("glow", "crystal", "amber") and g == 0: g = 0.6 if k[0] == "glow" else 0.12
    return np.clip(c * 0.95, 0.02, 0.85), c * g

class Deep:
    def __init__(s, name, seed=1): s.name = name; s.items, s.marks, s.zones, s.lights, s.probes, s.shafts, s.shell, s.panels = [], {}, [], [], [], [], [], []; s.r = np.random.default_rng(seed); s.floor = None; s.under = None

    # ---- placing
    def put(s, mdl, x, y, z, yaw=0.0, scale=1.0, **kw): s.items.append(dict(k=mdl, x=round(float(x), 2), z=round(float(z), 2), r=round(float(yaw), 1), s=round(float(scale), 3), y=round(float(y), 2), **kw)); return s.items[-1]
    def mark(s, name, x, y, z, yaw=0.0, **kw): s.marks[name] = dict(x=round(float(x), 2), z=round(float(z), 2), yaw=round(float(yaw), 1), dy=round(float(y), 2), **kw)
    def zone(s, id, x, y, z, r, foes, lv, tier="camp", **kw): s.zones.append(dict(id=id, x=round(float(x), 2), y=round(float(y), 2), z=round(float(z), 2), r=r, foes=foes, lv=lv, tier=tier, **kw))
    def light(s, x, y, z, col="ffb060", e=2.5, r=10.0, real=True, flick=0.0, shadow=False, aim=None, cone=35.0, fog=None):
        """real lights also shine in the game; the others only colour the air and walls around them. aim makes a spotlight."""
        fog = (0.0 if aim is None else 1.0) if fog is None else fog; s.lights.append(dict(x=round(float(x), 2), y=round(float(y), 2), z=round(float(z), 2), c=col, e=round(float(e), 2), r=round(float(r), 1), f=flick, sh=int(shadow), fog=fog, real=int(real), **(dict(d=[round(float(v), 3) for v in unit(aim)], a=cone) if aim is not None else {})))
    def panel(s, at, n, w, h, col, e): s.panels.append((np.array(at, float), unit(n), w, h, lin(col) * e))
    def shaft(s, top, bottom, r0, r1, col="ffe0a0", k=1.0): s.shafts.append(dict(a=[round(float(v), 2) for v in top], b=[round(float(v), 2) for v in bottom], r0=r0, r1=r1, c=col, k=k))
    def skylight(s, f, at, top, r, r1, col="ffd9a0", e=7.0, reach=42.0, aim=(0.03, -1, -0.02), cone=20.0, k=1.0):
        """A hole to the day above: a chimney cut upwards from at, bright at its mouth, with a beam falling to the floor. Call before f.mesh."""
        x, y, z = at; f.cap((x, y - 2, z), (x, top + 1, z), r * 1.1, r, 0.8); m = M(5); m.lathe("glow:%s:glow=5" % col, [(0, 0), (r * 1.6, 0.05)], (x, top, z), (180, 0, 0), n=20, wob=0.1); s.shell.append((None, m, False, None, None, None)); a = unit(aim); s.light(x, top - 0.6, z, col, e, reach, aim=aim, cone=cone, shadow=True, fog=2.0); g = V3(x, top - 1.0, z); s.shaft(g, g + a * reach * 0.8, r * 0.75, r1, col, k); return m
    def probe(s, x, y, z, w, h, d): s.probes.append([round(float(v), 2) for v in (x, y, z, w, h, d)])

    def cave(s, f, mat, tris=90000, chan=None, wet=None, col=("5a4636", "4a3c2e")):
        """Turns open space into walls. chan(V, N) may return path and tone columns."""
        V, F = f.mesh(tris); N = smooth_n(V, F); s.field = f; s.shell.append((mat, V, N, F, chan(V, N) if chan else None, col)); return V, N, F
    def solid(s, m, hit=True): s.shell.append((None, m, hit, None, None, None)); return m
    def fire(s, x, y, z, col="ff9a48", e=2.4, r=11.0): s.light(x, y, z, col, e, r, flick=0.35)

    def bay(s, z, right, left, floor, pre="hall/", hw=6.0, sp=7.6, glow="7cc0ff", e=3.2, x0=0.0, y=0.0):
        """One bay of a palace hall centred on z, running along z. Windows also shine into the baked light."""
        for k, yaw, sx in ((right, 0, 1), (left, 180, -1)):
            if k is None: continue
            s.put(pre + k, x0, y, z, yaw)
            if "window" in k: s.panel((x0 + sx * (hw + 0.1), y + sp * 0.75, z), (-sx, 0, 0), 4.6, sp * 0.95, glow, e)
        if floor: s.put(pre + floor, x0, y, z, 0)

    # ---- everything that stops light, as triangles with colours
    def _tris(s):
        out = []; cache = {}
        for mat, V, N, F, ch, col in s.shell:
            if mat is None:
                for k, (P, Nn, U, Cc) in V.merged().items(): a, e = tint(k); out.append((P.reshape(-1, 3, 3), Nn.reshape(-1, 3, 3), a, e))
            else: up = N[F].mean(1)[:, 1] > 0.5; T, Nn = V[F], N[F]; out += [(T[up], Nn[up], lin(col[0]), np.zeros(3)), (T[~up], Nn[~up], lin(col[1]), np.zeros(3))]
        for it in s.items:
            k = it["k"]
            if k.startswith(("play/npc", "play/herb", "props/", "play/letter", "play/dig", "nature/")): continue
            if k not in cache:
                f = f"{ROOT}/assets/kits/{k}.glb"; f = f if os.path.exists(f) else f"{ROOT}/assets/models/{k}.glb"; cache[k] = [p for p in bake.read(f) if "N" in p and p["mat"] != "stone:ff00ff"] if os.path.exists(f) else []
            R = bake.turn(it["r"], it["s"]); o = np.array([it["x"], it["y"], it["z"]])
            for p in cache[k]: I = np.asarray(p["I"]).reshape(-1, 3).astype(int); a, e = tint(p["mat"]); out.append(((p["P"] @ R.T + o)[I], (p["N"] @ (R / it["s"]).T)[I], a, e))
        return out

    def bake(s, cell=0.3, gap=1.25, rays=160, sky="000000", skye=0.0, bounces=4, pad=1.0, amb="a098b0", ambe=0.17, lift=0.55, gain=1.6):
        """amb: a little light that is always there, so nothing goes black. lift: how much paler than painted the walls count when light bounces."""
        T = s._tris(); lo = np.min([t[0].reshape(-1, 3).min(0) for t in T if len(t[0])], 0) - pad; hi = np.max([t[0].reshape(-1, 3).max(0) for t in T if len(t[0])], 0) + pad; dim = np.ceil((hi - lo) / cell).astype(int) + 1; G = np.zeros(dim, bool); SP, SN, SA, SE = [], [], [], []; r = np.random.default_rng(4)
        for t, n, a, e in T:
            if not len(t): continue
            ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; m = np.clip((ar / (cell * cell) * 4).astype(int), 1, 6000); ix = np.repeat(np.arange(len(t)), m); u, v = r.random(len(ix)), r.random(len(ix)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; w = np.stack([1 - u - v, u, v], 1); p = (t[ix] * w[:, :, None]).sum(1); q = ((p - lo) / cell).astype(int); G[q[:, 0], q[:, 1], q[:, 2]] = True; k = r.random(len(ix)) < min(1.0, 0.22 / max(cell, 0.01) * 0.3); p, nn = p[k], unit((n[ix[k]] * w[k][:, :, None]).sum(1)); SP.append(p); SN.append(nn); SA.append(np.broadcast_to(a, p.shape)); SE.append(np.broadcast_to(e, p.shape))
        SP, SN, SA, SE = [np.concatenate(q).astype(np.float64) for q in (SP, SN, SA, SE)]; SA = SA ** (1 - lift) * 0.85; C = (nd.distance_transform_edt(~G) * cell).astype(np.float32); s.C, s.lo, s.cell = C, lo, cell
        rows = [[l["x"], l["y"], l["z"], *(lin(l["c"]) * l["e"]), l["r"], *(l.get("d", (0, -1, 0))), math.cos(math.radians(l["a"])) if "a" in l else -2.0, 0.1] for l in s.lights]; soft = [q for q, l in zip(rows, s.lights) if not l["real"]]
        for c, n, w, h, e in s.panels:
            u = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < 0.9 else (1, 0, 0))); v = np.cross(u, n); a, b = max(1, round(w / 1.6)), max(1, round(h / 1.6))
            for i in range(a):
                for j in range(b): p = c + u * ((i + 0.5) / a - 0.5) * w + v * ((j + 0.5) / b - 0.5) * h + n * cell * 1.8; q = [*p, *(e / (a * b)), 30.0, *n, 0.0, 0.1]; rows.append(q); soft.append(q)
        L = np.array(rows, float).reshape(-1, 12); D1 = _direct(SP + SN * cell * 1.1, SN, L, C, lo, cell, False)[:, 0]; rc = 0.75; rd = np.ceil((hi - lo) / rc).astype(int) + 1; ci = ((SP - lo) / rc).astype(int); fi = np.ravel_multi_index(ci.T, rd)
        pd = np.maximum(2, np.ceil((hi - lo) / gap).astype(int) + 1); g = np.stack(np.meshgrid(*[np.arange(q) for q in pd], indexing="ij"), -1).reshape(-1, 3); PP = lo + g * gap; cl = nd.map_coordinates(C, ((PP - lo) / cell).T, order=1, mode="nearest"); ok = cl > cell * 0.8
        if s.under is not None: ok &= np.array([s.under(p) for p in PP])
        P = PP[ok]; E = np.zeros((len(P), 6, 3), np.float32); base = _direct(P, P, np.array(soft, float).reshape(-1, 12), C, lo, cell, True) if soft else 0; dirs = ball_dirs(rays); sk = lin(sky) * skye
        for b in range(bounces):
            inc = D1 if b == 0 else D1 + s._read(E, ok, pd, lo, gap, SP, SN); val = SA * inc + SE; R = np.zeros((int(np.prod(rd)), 4), np.float32); [R.__setitem__((slice(None), k), np.bincount(fi, val[:, k], len(R))) for k in range(3)]; R[:, 3] = np.bincount(fi, minlength=len(R)); E = _gather(P, dirs, C, lo, cell, R.reshape(*rd, 4), rc, sk, 60.0) + base
        E = E * gain + (lin(amb) * ambe * 6)[None, None, :] * np.array([0.85, 0.85, 1.25, 0.6, 0.85, 0.85])[None, :, None]; near = nd.map_coordinates(s.C, ((P - lo) / cell).T, order=1, mode="nearest") < 3.0; s.E, s.ok, s.pd, s.gap = E.astype(np.float32), ok, pd, gap; print(f"  light: {len(SP)} surface points, {len(P)} of {len(PP)} probes, mean {E.mean():.3f} median by the walls {np.median(E[near].mean((1, 2))):.3f} max {E.max():.2f}"); return s

    def _fill(s, E, ok, pd):
        A = np.zeros((*pd, 6, 3), np.float32); A.reshape(-1, 6, 3)[ok] = E; W = ok.reshape(pd).astype(np.float32)
        for _ in range(5):
            if W.min() > 0: break
            S = nd.uniform_filter(W, 3, mode="nearest"); B = np.stack([nd.uniform_filter(A[..., i, j] * W, 3, mode="nearest") for i in range(6) for j in range(3)], -1).reshape(A.shape); new = (W == 0) & (S > 1e-6); A[new] = B[new] / S[new][:, None, None]; W[new] = 1
        return A
    def _read(s, E, ok, pd, lo, gap, P, N):
        A = s._fill(E, ok, pd); q = np.clip((P + N * gap * 0.6 - lo) / gap, 0, np.array(pd) - 1.001).T; out = np.zeros_like(P)
        for a in range(3):
            for sg in (0, 1): f = 2 * a + sg; w = N[:, a] ** 2 * ((N[:, a] > 0) if sg == 0 else (N[:, a] <= 0)); out += np.stack([nd.map_coordinates(A[..., f, c], q, order=1) for c in range(3)], 1) * w[:, None]
        return out

    def _ao(s, V, N, k=1.0):
        """Creases and corners, from the distance field."""
        o = np.zeros(len(V))
        for i, d in enumerate((0.4, 0.9, 1.7, 3.0)): h = nd.map_coordinates(s.C, ((V + N * d - s.lo) / s.cell).T, order=1, mode="nearest"); o += np.clip((d - h) / d, 0, 1) * (0.34, 0.28, 0.22, 0.16)[i]
        return np.clip(1 - o * 1.25 * k, 0.08, 1)

    def save(s, meta, chunk=24.0, **kw):
        d = f"{ROOT}/assets/world/{s.name}"; os.makedirs(d, exist_ok=True); s.bake(**kw); objs = {}
        for mat, V, N, F, ch, col in s.shell:
            if mat is None:
                for k, (P, Nn, U, Cc) in V.merged().items():
                    c = P.reshape(-1, 3, 3).mean(1); key = np.floor(c / chunk).astype(int)[:, [0, 2]]
                    for q in np.unique(key, axis=0): w = np.repeat((key == q).all(1), 3); m = objs.setdefault(("p_%d_%d" if N else "n_%d_%d") % tuple(q), M()); C2 = Cc[w].copy(); C2[:, 0] *= s._ao(P[w], Nn[w], 0.8); m.d.setdefault(k, []).append((P[w], Nn[w], U[w], C2))
            else:
                ao = s._ao(V, N); ch = np.zeros((len(V), 2)) + [0, 0.5] if ch is None else ch; col4 = np.stack([ao, ch[:, 0], ch[:, 1], ch[:, 2] if ch.shape[1] > 2 else np.zeros(len(V))], 1); key = np.floor(V[F].mean(1) / chunk).astype(int)[:, [0, 2]]
                for q in np.unique(key, axis=0): f = F[(key == q).all(1)].reshape(-1); objs.setdefault("c_%d_%d" % tuple(q), M()).d.setdefault(mat, []).append((V[f], N[f], np.zeros((len(f), 2)), col4[f]))
        tot = solid.save("deep/" + s.name, objs, ao=False) if objs else 0; A = s._fill(s.E, s.ok, s.pd); A = np.clip(A, 0, 60); X = np.moveaxis(A, 3, 0).transpose(0, 3, 2, 1, 4)  # face, z, y, x, rgb
        m = X.max(-1); ex = np.clip(np.floor(np.log2(np.maximum(m, 1e-9))) + 1, -15, 16).astype(int); q = np.clip(np.round(X / (2.0 ** (ex - 9))[..., None]), 0, 511).astype(np.uint32); raw = (q[..., 0] | (q[..., 1] << 9) | (q[..., 2] << 18) | ((ex + 15).astype(np.uint32) << 27)).astype("<u4"); open(f"{d}/light.bin", "wb").write(zlib.compress(raw.tobytes(), 9))
        J = dict(name=s.name, size=float(max(s.C.shape) * s.cell), indoor=1, floor=0.0, lo=0, hi=1, sea=None, fields={}, houses=[], water=[], paths=[], items=s.items, marks=s.marks, zones=s.zones, lights=[{k: v for k, v in l.items() if k != "real"} for l in s.lights if l["real"]], shafts=s.shafts, probes=s.probes, shell="deep/" + s.name if objs else "", air=dict(lo=[round(float(v), 3) for v in s.lo], dim=[int(v) for v in s.pd], gap=s.gap), **meta)
        json.dump(J, open(f"{d}/region.json", "w"), separators=(",", ":")); print(s.name, tot, "triangles", len(s.items), "items", len(J["lights"]), "lights", "air", s.pd, "%.2f MB" % (os.path.getsize(f"{d}/light.bin") / 1e6)); return s
