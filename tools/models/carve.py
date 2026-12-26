"""Smooth solids and hollows on a grid: giant trees, cliffs, caves. A Field is negative inside the material.
    f = Field(lo, hi, cell); f.cap(a, b, ra, rb, k); f.ball(c, r, rot, k); f.box(...); f.noise(...); V, F = f.mesh(tris)
A cave is a Field of open space turned inside out: Field(..., cave=True) keeps faces looking inwards."""
import math, numpy as np, numba as nb, fast_simplification
from skimage.measure import marching_cubes
from solid import euler, unit, V3

_N = None
def _noise():
    global _N
    if _N is None:
        r = np.random.default_rng(9); n = 64; q = np.fft.fftn(r.normal(size=(n, n, n))); f = np.sqrt(sum(np.minimum(np.arange(n), n - np.arange(n)).reshape([-1 if i == a else 1 for i in range(3)]) ** 2.0 for a in range(3))); q *= np.exp(-((f - 5.0) / 3.2) ** 2); v = np.real(np.fft.ifftn(q)); _N = (v / np.abs(v).max() * 1.25).astype(np.float32)
    return _N

@nb.njit(fastmath=True, cache=True, parallel=True)
def _cap(D, lo, cell, a, b, ra, rb, k, fl, cut, i0, i1):
    d = b - a; L = max(d[0] ** 2 + d[1] ** 2 + d[2] ** 2, 1e-9)
    for i in nb.prange(i0[0], i1[0]):
        x = lo[0] + i * cell - a[0]
        for j in range(i0[1], i1[1]):
            y = lo[1] + j * cell - a[1]
            for q in range(i0[2], i1[2]):
                z = lo[2] + q * cell - a[2]; t = (x * d[0] + y * d[1] + z * d[2]) / L; t = min(1.0, max(0.0, t)); X, Y, Z = x - d[0] * t, (y - d[1] * t) * fl, z - d[2] * t; v = math.sqrt(X * X + Y * Y + Z * Z) - (ra + (rb - ra) * t); o = D[i, j, q]
                if cut: v = -v; h = min(1.0, max(0.0, 0.5 - 0.5 * (o - v) / k)); D[i, j, q] = o * (1 - h) + v * h + k * h * (1 - h)
                else: h = min(1.0, max(0.0, 0.5 + 0.5 * (o - v) / k)); D[i, j, q] = o * (1 - h) + v * h - k * h * (1 - h)

@nb.njit(fastmath=True, cache=True, parallel=True)
def _ball(D, lo, cell, c, r, R, k, kind, cut, i0, i1):
    for i in nb.prange(i0[0], i1[0]):
        for j in range(i0[1], i1[1]):
            for q in range(i0[2], i1[2]):
                x, y, z = lo[0] + i * cell - c[0], lo[1] + j * cell - c[1], lo[2] + q * cell - c[2]; X = x * R[0, 0] + y * R[1, 0] + z * R[2, 0]; Y = x * R[0, 1] + y * R[1, 1] + z * R[2, 1]; Z = x * R[0, 2] + y * R[1, 2] + z * R[2, 2]
                if kind == 0: k0 = math.sqrt((X / r[0]) ** 2 + (Y / r[1]) ** 2 + (Z / r[2]) ** 2); k1 = math.sqrt((X / r[0] ** 2) ** 2 + (Y / r[1] ** 2) ** 2 + (Z / r[2] ** 2) ** 2) + 1e-9; v = k0 * (k0 - 1) / k1
                elif kind == 1: a, b, e = abs(X) - r[0], abs(Y) - r[1], abs(Z) - r[2]; v = math.sqrt(max(a, 0) ** 2 + max(b, 0) ** 2 + max(e, 0) ** 2) + min(max(a, max(b, e)), 0.0)
                else: a, b = math.sqrt(X * X + Z * Z) - r[0], abs(Y) - r[1]; v = math.sqrt(max(a, 0) ** 2 + max(b, 0) ** 2) + min(max(a, b), 0.0)
                o = D[i, j, q]
                if cut: v = -v; h = min(1.0, max(0.0, 0.5 - 0.5 * (o - v) / k)); D[i, j, q] = o * (1 - h) + v * h + k * h * (1 - h)
                else: h = min(1.0, max(0.0, 0.5 + 0.5 * (o - v) / k)); D[i, j, q] = o * (1 - h) + v * h - k * h * (1 - h)

@nb.njit(fastmath=True, cache=True, parallel=True)
def _nz(D, lo, cell, N, amp, fx, fy, fz, oct, ridge, ox, near):
    n = N.shape[0]
    for i in nb.prange(D.shape[0]):
        for j in range(D.shape[1]):
            for q in range(D.shape[2]):
                if abs(D[i, j, q]) > near: continue
                s, am, f, t = 0.0, 1.0, 1.0, 0.0
                for o in range(oct):
                    x, y, z = (lo[0] + i * cell) * fx * f + ox + o * 7.3, (lo[1] + j * cell) * fy * f + o * 3.1, (lo[2] + q * cell) * fz * f + o * 11.7; X, Y, Z = math.floor(x), math.floor(y), math.floor(z); u, v, w = x - X, y - Y, z - Z; a, b, c = int(X) % n, int(Y) % n, int(Z) % n; a1, b1, c1 = (a + 1) % n, (b + 1) % n, (c + 1) % n
                    e = (N[a, b, c] * (1 - u) + N[a1, b, c] * u) * (1 - v) * (1 - w) + (N[a, b1, c] * (1 - u) + N[a1, b1, c] * u) * v * (1 - w) + (N[a, b, c1] * (1 - u) + N[a1, b, c1] * u) * (1 - v) * w + (N[a, b1, c1] * (1 - u) + N[a1, b1, c1] * u) * v * w
                    s += am * ((1 - 2 * abs(e)) if ridge else e); t += am; am *= 0.5; f *= 2.03
                D[i, j, q] -= amp * s / t

@nb.njit(fastmath=True, cache=True, parallel=True)
def _floor(D, lo, cell, P, k, soft):
    """Fills open space below a floor that follows the given points (x, y, z, radius). Used on caves."""
    for i in nb.prange(D.shape[0]):
        x = lo[0] + i * cell
        for q in range(D.shape[2]):
            z = lo[2] + q * cell; s = w = 0.0; near = 1e9
            for p in range(P.shape[0]):
                dx, dz = x - P[p, 0], z - P[p, 2]; d = math.sqrt(dx * dx + dz * dz); near = min(near, d - P[p, 3]); e = max(d - P[p, 3], 0.0) + 0.6; g = 1.0 / (e * e * e * e); s += g * P[p, 1]; w += g
            y0 = s / w
            for j in range(D.shape[1]): y = lo[1] + j * cell; v = y0 - y; o = D[i, j, q]; h = min(1.0, max(0.0, 0.5 - 0.5 * (o - v) / k)); D[i, j, q] = o * (1 - h) + v * h + k * h * (1 - h)

class Field:
    def __init__(s, lo, hi, cell, cave=False): s.lo = np.array(lo, float); s.cell = float(cell); s.n = np.ceil((np.array(hi, float) - s.lo) / cell).astype(int) + 1; s.D = np.full(s.n, 50.0, np.float32); s.cave = cave; s.pts = []
    def _w(s, a, b, pad): return np.clip(((a - pad - s.lo) / s.cell).astype(int), 0, s.n), np.clip(((b + pad - s.lo) / s.cell).astype(int) + 2, 0, s.n)
    def cap(s, a, b, ra, rb=None, k=0.5, flat=1.0, cut=False):
        rb = ra if rb is None else rb; a, b = np.array(a, float), np.array(b, float); r = max(ra, rb); i0, i1 = s._w(np.minimum(a, b) - r, np.maximum(a, b) + r, k * 1.6 + 1.5); _cap(s.D, s.lo, s.cell, a, b, float(ra), float(rb), float(k), 1.0 / flat, cut, i0, i1); return s
    def path(s, pts, rad, k=0.5, flat=1.0, cut=False):
        P = np.asarray(pts, float); R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(rad)), rad) if np.ndim(rad) else np.full(len(P), rad)
        for i in range(len(P) - 1): s.cap(P[i], P[i + 1], R[i], R[i + 1], k, flat, cut)
        return s
    def ball(s, c, r, rot=None, k=0.5, cut=False, kind=0): c = np.array(c, float); r = np.array([r] * 3 if np.isscalar(r) else r, float); R = np.eye(3) if rot is None else euler(*rot); m = np.linalg.norm(r) if kind else r.max(); i0, i1 = s._w(c - m, c + m, k * 1.6 + 1.5); _ball(s.D, s.lo, s.cell, c, r, R, float(k), kind, cut, i0, i1); return s
    def box(s, c, half, rot=None, k=0.3, cut=False): return s.ball(c, half, rot, k, cut, 1)
    def drum(s, c, r, half, rot=None, k=0.3, cut=False): return s.ball(c, (r, half, r), rot, k, cut, 2)
    def noise(s, amp, freq, oct=3, ridge=False, seed=0, stretch=(1, 1, 1), near=None): _nz(s.D, s.lo, s.cell, _noise(), float(amp), freq * stretch[0], freq * stretch[1], freq * stretch[2], oct, ridge, seed * 13.7, near or amp * 3 + s.cell * 4); return s
    def floor(s, P, k=0.5): _floor(s.D, s.lo, s.cell, np.array(P, float), float(k), 0.0); s.pts += list(P); return s
    def seal(s, v=2.0):
        for a in range(3): w = [slice(None)] * 3; w[a] = 0; s.D[tuple(w)] = v; w[a] = -1; s.D[tuple(w)] = v
        return s
    def at(s, p):
        """Distance at a point."""
        q = np.clip((np.asarray(p, float) - s.lo) / s.cell, 0, np.array(s.n) - 1.001); i = q.astype(int); f = q - i; r = 0.0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): r += s.D[i[0] + a, i[1] + b, i[2] + c] * (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if c else 1 - f[2])
        return float(r)
    def drop(s, x, z, y=None, up=False):
        """Height of the floor (or ceiling) of open space over x,z, starting from y."""
        i, q = int(round((x - s.lo[0]) / s.cell)), int(round((z - s.lo[2]) / s.cell)); i = min(max(i, 0), s.n[0] - 1); q = min(max(q, 0), s.n[2] - 1); col = s.D[i, :, q]; j = int(np.argmin(col)) if y is None else min(max(int((y - s.lo[1]) / s.cell), 0), s.n[1] - 1)
        if col[j] > 0: return None
        st = 1 if up else -1
        while 0 < j < s.n[1] - 1 and col[j] <= 0: j += st
        a, b = col[j], col[j - st]; t = a / (a - b) if a != b else 0; return s.lo[1] + (j - st * t) * s.cell
    def mesh(s, tris=60000, agg=5):
        V, F, _, _ = marching_cubes(s.D, 0, spacing=(s.cell,) * 3); V = V + s.lo
        if len(F) > tris: V, F = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), target_count=int(tris), agg=agg); V = V.astype(float)
        V, F = np.asarray(V, float), np.asarray(F, int); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); c = V[F].mean(1); g = np.array([s.at(c[i] + unit(fn[i]) * s.cell * 0.7) - s.at(c[i] - unit(fn[i]) * s.cell * 0.7) for i in range(0, len(F), max(1, len(F) // 400))])
        if (g.mean() < 0) != s.cave: F = F[:, ::-1]
        return V, F
def smooth_n(V, F):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, i], fn) for i in range(3)]; return unit(N)
def grain(V, N, f=0.6, seed=0):
    from solid import fbm
    return 0.5 + 0.5 * fbm(V, f, 3, seed)

# ---- helpers for whole caves
def union(f, g, k=1.0):
    """Joins another field of the same size into this one, with a soft seam."""
    h = np.clip(0.5 + 0.5 * (f.D - g.D) / k, 0, 1); f.D = (f.D * (1 - h) + g.D * h - k * h * (1 - h)).astype(np.float32); return f
def tunnel(f, pts, r, k=0.9, n=None, high=0.62, flat=1.0):
    """pts follow the FLOOR. Opens a passage of radius r above it and returns floor points for Field.floor()."""
    P = curve_(pts, n or max(8, int(np.linalg.norm(np.diff(np.asarray(pts, float), axis=0), axis=1).sum() / 1.6))); R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r) if np.ndim(r) else np.full(len(P), float(r)); f.path(P + np.stack([0 * R, R * high, 0 * R], 1), R, k, flat); return [(p[0], p[1], p[2], q * 0.85) for p, q in zip(P, R)]
def curve_(p, n):
    from solid import curve
    return curve(p, n)
def room(f, at, r, h, k=1.6, yaw=0):
    """An opened chamber standing on its floor. r radius or (rx, rz)."""
    rx, rz = (r, r) if np.isscalar(r) else r; f.ball((at[0], at[1] + h * 0.30, at[2]), (rx, h * 0.72, rz), (0, yaw, 0), k); return [(at[0], at[1], at[2], min(rx, rz) * 0.86)] + [(at[0] + math.cos(a) * rx * 0.55, at[1], at[2] + math.sin(a) * rz * 0.55, min(rx, rz) * 0.40) for a in np.linspace(0, math.tau, 9)[:-1]]
def spikes(f, spots, up, r, seed=0):
    """Stalactites (up) or stalagmites at x,z spots, cut out of the open space."""
    q = np.random.default_rng(seed)
    for x, z in spots:
        y = f.drop(x, z, None, up)
        if y is None: continue
        o = f.drop(x, z, None, not up); L = min(q.uniform(1.0, 3.2) * r * 4, abs((o if o is not None else y) - y) * 0.55); s = -1 if up else 1; f.cap((x, y - s * 0.6, z), (x + q.uniform(-0.2, 0.2), y + s * L, z + q.uniform(-0.2, 0.2)), r * q.uniform(0.7, 1.3), 0.06, 0.25, cut=True)
    return f
