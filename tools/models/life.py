"""Small animals: hens, crows, a wren, geese, butterflies and bees. One mesh each, posed by shaders/critter.gdshader.
Every vertex carries its colour (sRGB) and, in the alpha, which part it belongs to:
0 body  1 neck and head  2 left leg  3 right leg  4 folded wings  5 left open wing  6 right open wing  7 tail
uv.x runs along a part from its joint (0) to its end (1).
Usage: life.py [name ...]   writes assets/models/life/<name>.glb   Front +z, left +x."""
import sys, os, json, struct, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + "/../../assets/models/life"
TAU = math.tau; ALL = {}
def model(f): ALL[f.__name__] = f; return f
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def ease(P, n, k=1.0):
    """Catmull-Rom through rows of numbers."""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); m = len(P) - 1; t = np.linspace(0, m, n); i = np.minimum(t.astype(int), m - 1); f = (t - i)[:, None]; a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


class Beast:
    def __init__(s, seed=0): s.V, s.F, s.C, s.U, s.k = [], [], [], [], 0; s.r = np.random.default_rng(seed)

    def add(s, V, F, C, part, u=0.0, v=0.5):
        V = np.asarray(V, float); n = len(V); C = np.broadcast_to(np.asarray(C, float), (n, 3)); U = np.stack([np.broadcast_to(u, n), np.broadcast_to(v, n)], 1); s.V.append(V); s.F.append(np.asarray(F) + s.k); s.C.append(np.hstack([np.clip(C, 0, 1), np.full((n, 1), part / 10)])); s.U.append(U); s.k += n

    def loft(s, S, part, col, n=16, m=26, u=(0, 1), squash=1.0):
        """A body: rings along a spine. S rows: x y z half-width half-height. col(t, a, P): colour from place along, angle round (0 = back) and position."""
        Q = ease(S, m); P = Q[:, :3]; w, h = np.maximum(Q[:, 3], 1e-4), np.maximum(Q[:, 4], 1e-4); T = unit(np.gradient(P, axis=0)); X = np.array([1.0, 0, 0]); N = unit(np.cross(T, X)); N = np.where((N[:, 1:2] < 0) & (np.abs(T[:, 2:3]) > 0.3), -N, N); a = np.linspace(0, TAU, n, endpoint=False)
        for i in range(1, m): N[i] = N[i] if N[i] @ N[i - 1] >= 0 else -N[i]
        V = (P[:, None] + np.sin(a)[None, :, None] * X * w[:, None, None] + np.cos(a)[None, :, None] * N[:, None] * h[:, None, None] * squash).reshape(-1, 3); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing="ij"); a0 = i * n + j; a1 = i * n + (j + 1) % n; F = np.concatenate([np.stack([a0, a1, a1 + n], -1).reshape(-1, 3), np.stack([a0, a1 + n, a0 + n], -1).reshape(-1, 3)])
        t = np.repeat(np.linspace(0, 1, m), n); A = np.tile(a, m); c = np.array([col(q, b, p) for q, b, p in zip(t, A, V)]); ctr = V.mean(0); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fc = V[F].mean(1); near = np.repeat(P, n, 0)[F[:, 0]]
        if (fn * (fc - near)).sum() < 0: F = F[:, ::-1]
        s.add(V, F, c, part, u[0] + (u[1] - u[0]) * t, A / TAU)

    def ball(s, c, r, part, col, u=1.0, n=10): R = np.broadcast_to(np.asarray(r, float), 3); a, b = np.meshgrid(np.linspace(0, TAU, n, endpoint=False), np.linspace(0, math.pi, n // 2 + 1)); V = np.stack([np.sin(b) * np.sin(a) * R[0], np.cos(b) * R[1], np.sin(b) * np.cos(a) * R[2]], -1).reshape(-1, 3) + c; i, j = np.meshgrid(np.arange(n // 2), np.arange(n), indexing="ij"); a0 = i * n + j; a1 = i * n + (j + 1) % n; F = np.concatenate([np.stack([a0, a1 + n, a1], -1).reshape(-1, 3), np.stack([a0, a0 + n, a1 + n], -1).reshape(-1, 3)]); s.add(V, F, col, part, u)

    def tube(s, P, r, part, col, u=(0, 1), n=5): P = np.asarray(P, float); m = len(P); r = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(r)), r) if np.ndim(r) else np.full(m, r); T = unit(np.gradient(P, axis=0)); A = unit(np.cross(T, [0.3, 0.2, 0.93])); B = np.cross(T, A); a = np.linspace(0, TAU, n, endpoint=False); V = (P[:, None] + (np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * B[:, None]) * r[:, None, None]).reshape(-1, 3); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing="ij"); a0 = i * n + j; a1 = i * n + (j + 1) % n; s.add(V, np.concatenate([np.stack([a0, a1, a1 + n], -1).reshape(-1, 3), np.stack([a0, a1 + n, a0 + n], -1).reshape(-1, 3)]), col, part, np.repeat(np.linspace(*u, m), n))

    def sheet(s, fn, nu, nv, part, col, u=None):
        """fn(a, b) for a, b in 0…1; col(a, b)."""
        a, b = [q.ravel() for q in np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij")]; V = fn(a, b); i, j = np.meshgrid(np.arange(nu), np.arange(nv), indexing="ij"); q = i * (nv + 1) + j; F = np.concatenate([np.stack([q, q + nv + 1, q + nv + 2], -1).reshape(-1, 3), np.stack([q, q + nv + 2, q + 1], -1).reshape(-1, 3)]); s.add(V, F, np.array([col(x, y) for x, y in zip(a, b)]), part, a if u is None else u, b)

    def save(s, name):
        V, F, C, U = np.vstack(s.V), np.vstack(s.F), np.vstack(s.C), np.vstack(s.U); N = np.zeros_like(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        for k in range(3): np.add.at(N, F[:, k], fn)
        N = unit(N); key = np.round(V * 2e4).astype(np.int64); _, inv = np.unique(np.hstack([key, np.round(C[:, 3:] * 10).astype(np.int64)]), axis=0, return_inverse=True); inv = inv.ravel(); S = np.zeros((inv.max() + 1, 3)); np.add.at(S, inv, N); M = unit(S)[inv]; N = np.where((M * N).sum(1, keepdims=True) > 0.2, M, N)
        parts = [V.astype("<f4").tobytes(), N.astype("<f4").tobytes(), np.round(C * 255).astype(np.uint8).tobytes(), U.astype("<f4").tobytes(), F.astype("<u4").tobytes()]; off, bv, blob = 0, [], b""
        for k, p in enumerate(parts): p += b"\0" * (-len(p) % 4); bv.append(dict(buffer=0, byteOffset=off, byteLength=len(p), target=34963 if k == 4 else 34962)); off += len(p); blob += p
        n = len(V); J = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name)], materials=[dict(name="critter")], meshes=[dict(primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, COLOR_0=2, TEXCOORD_0=3), indices=4, material=0)])], buffers=[dict(byteLength=off)], bufferViews=bv,
            accessors=[dict(bufferView=0, componentType=5126, count=n, type="VEC3", min=V.min(0).tolist(), max=V.max(0).tolist()), dict(bufferView=1, componentType=5126, count=n, type="VEC3"), dict(bufferView=2, componentType=5121, normalized=True, count=n, type="VEC4"), dict(bufferView=3, componentType=5126, count=n, type="VEC2"), dict(bufferView=4, componentType=5125, count=F.size, type="SCALAR")])
        j = json.dumps(J, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); os.makedirs(OUT, exist_ok=True); open(f"{OUT}/{name}.glb", "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(blob)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(blob), b"BIN\0") + blob); print(name, len(F), "triangles")


def noise(p, k, seed=0):
    """Cheap smooth noise at a point, −1…1."""
    q = np.asarray(p) * k + seed * 7.31; return float(np.sin(q[0] * 1.7 + 2.1 * np.sin(q[1] * 1.3 + q[2])) * 0.5 + np.sin(q[1] * 2.3 + 1.7 * np.sin(q[2] * 1.9 + q[0])) * 0.3 + np.sin(q[2] * 3.1 + 1.3 * np.sin(q[0] * 2.7 + q[1])) * 0.2)


def plumes(base, tip, col, k=26.0, rows=9.0, dark=0.24):
    """Overlapping feathers: scalloped rows that are darker where one lies on the next."""
    b, t = hexc(base), hexc(tip)
    def f(q, a, p): row = q * rows; i = math.floor(row); x = row - i; lap = math.cos((a / TAU * k + 0.5 * (i % 2)) * TAU); e = x + 0.22 * lap; return (b * (1 - min(max(e, 0), 1)) + t * min(max(e, 0), 1)) * (1 - dark * max(0, 1 - 5 * abs(e - 1.0) if e < 1 else 1 - 3 * (e - 1.0))) * (1 + 0.14 * noise(p, 40, 3))
    return f


def foot(m, x, y0, z0, part, col, size, knee=0.0, r=0.006):
    """Shank and toes under a hip at x."""
    c = hexc(col); m.tube([(x, y0, z0), (x, y0 * 0.55, z0 - knee), (x, 0.012, z0 + knee * 0.4)], [r * 1.15, r * 0.9, r], part, c, (0.3, 0.9))
    for a in (-32, 0, 32, 180): d = size * (0.55 if a == 180 else 1.0); s_, c_ = math.sin(math.radians(a)), math.cos(math.radians(a)); m.tube([(x, 0.012, z0 + knee * 0.4), (x + s_ * d * 0.55, 0.010, z0 + knee * 0.4 + c_ * d * 0.55), (x + s_ * d, 0.003, z0 + knee * 0.4 + c_ * d)], [r * 0.85, r * 0.7, r * 0.25], part, c * 0.9, (0.9, 1.0), 4)


def wing(m, side, root, span, chord, col, sweep=0.25, fingers=5, droop=0.0, nu=9, nv=5, tips=0.22):
    """An open wing: out along x, leading edge forward, the trailing edge and the tip cut into feathers. col(a, b): a root to tip, b front to back."""
    x0, y0, z0 = root
    def f(a, b): c = chord * (1.0 - 0.10 * a - 0.62 * np.maximum(0, a - 0.55) ** 1.4 * 2.2); n = np.abs(np.sin(a * math.pi * (fingers + 0.5))); back = z0 + chord * 0.34 - sweep * span * a ** 2 * 0.55 + 0.10 * span * np.sin(a * math.pi); z = back - b * c * (1.0 + tips * (n - 0.6) * (0.35 + a)); return np.stack([side * (x0 + span * a * (1 - 0.06 * b * a)), y0 - droop * a * a * span + 0.05 * chord * np.sin(b * math.pi) * (1 - a), z], -1)
    m.sheet(f, nu * 2, nv, 5 if side > 0 else 6, col)


def hen(name, body, tip, neck, neck_tip, tail, legs="d8a24a", comb="c2241c", speck=None, big=1.0, cock=False, seed=1):
    m = Beast(seed); P = plumes(body, tip, None); NK = plumes(neck, neck_tip, None, 14.0, 7.0, 0.16)
    if speck:
        P0 = P; P = lambda q, a, p: (hexc(speck) if noise(p, 95, 5) > 0.42 else P0(q, a, p)); N0 = NK; NK = lambda q, a, p: (hexc(speck) if noise(p, 120, 9) > 0.45 else N0(q, a, p))
    m.loft([(0, .318, -.185, .012, .014), (0, .305, -.155, .042, .048), (0, .272, -.095, .072, .082), (0, .240, -.020, .089, .102), (0, .238, .050, .086, .100), (0, .262, .102, .066, .080), (0, .300, .128, .044, .052), (0, .335, .137, .020, .025)], 0, P, 18, 26)
    m.loft([(0, .262, .070, .058, .062), (0, .300, .098, .054, .056), (0, .338, .122, .042, .043), (0, .378, .140, .031, .032), (0, .410, .149, .0275, .028), (0, .436, .156, .028, .029), (0, .456, .164, .022, .022), (0, .467, .170, .006, .006)], 1, lambda q, a, p: NK(q, a, p) if q < 0.80 else hexc(comb) * (0.95 if p[2] > 0.158 else 0.8) if p[2] > 0.168 else NK(q, a, p), 14, 24)
    m.loft([(0, .437, .176, .012, .012), (0, .434, .194, .0085, .009), (0, .427, .211, .002, .002)], 1, lambda q, a, p: hexc("d6a03e") * (1.05 - 0.4 * q), 8, 6, (1, 1)); [m.ball((q * .0262, .441, .166), (.0045, .0062, .0062), 1, hexc("20120c")) for q in (-1, 1)]; [m.ball((q * .0282, .4425, .1675), .0016, 1, hexc("fff4e0"), n=6) for q in (-1, 1)]
    H = .050 * (1.45 if cock else 1.0); m.sheet(lambda a, b: np.stack([(b - .5) * .0 + 0 * a, .452 + b * H * (.55 + .45 * np.abs(np.sin(a * math.pi * 3.5 + .3))) * np.sin(np.clip(a * .92 + .08, 0, 1) * math.pi) ** .5, .186 - a * .066], -1), 14, 3, 1, lambda a, b: hexc(comb) * (0.8 + 0.3 * b), u=1.0)
    for q in (-1, 1): m.ball((q * .009, .409 - (.012 if cock else 0), .183), (.005, .016 * (1.5 if cock else 1), .009), 1, hexc(comb) * .92, n=8)
    n = 11 if cock else 7
    for i in range(n):
        t = i / (n - 1) - .5; L = (.24 + .10 * (1 - abs(t) * 2)) if cock else .165; lift = 1.05 if cock else .92; c0 = hexc(tail); g = hexc("2c5a4a") if cock else c0 * 1.25
        def f(a, b, t=t, L=L): s_ = L * a; bend = (1.9 if cock else .35) * a * a; w = (.017 + .013 * np.sin(a * math.pi * .9)) * (1 - .55 * a ** 4); ang = lift - bend * .62 + .10 * abs(t); return np.stack([t * (.050 + .10 * a) + (b - .5) * 2 * w * (.55 if cock else 1), .298 + s_ * np.sin(ang), -.150 - s_ * np.cos(ang) - .02 * abs(t)], -1)
        m.sheet(f, 9, 2, 7, lambda a, b, g=g, c0=c0: (c0 * (1 - a) + g * a) * (.82 + .36 * abs(b - .5) * 2 * .6))
    for q in (-1, 1):
        m.sheet(lambda a, b, q=q: np.stack([q * (.066 + .026 * np.sin(np.clip(a * 1.05, 0, 1) * math.pi) ** .6 * np.sin(b * math.pi * .86 + .32) ** .8 + .004), .306 - b * .098 * (1 - .50 * a ** 2) - .012 * a, .062 - a * .222], -1), 12, 8, 4, lambda a, b, q=q: P(min(a * 1.15, 1), b * 1.3, np.array([q * .1, .3 - b * .1, .06 - a * .2])) * (.80 + .22 * abs(math.sin((a * 3.2 + b * .5) * math.pi))) * (.72 if a > .62 and b > .35 else 1.0))
        wing(m, q, (.055, .292, .010), .215, .150, lambda a, b: P(a, b * 2, np.array([a * .2, 0, b * .1])) * (.62 + .5 * (b < .55)), fingers=6)
        m.loft([(q * .043, .222, .004, .034, .040), (q * .045, .175, .006, .024, .028), (q * .045, .132, .004, .012, .014), (q * .045, .118, .002, .006, .007)], 2 if q > 0 else 3, P, 10, 9, (0, .3)); foot(m, q * .045, .128, .002, 2 if q > 0 else 3, legs, .050, .010, .0062)
    for k in range(len(m.V)): m.V[k] = m.V[k] * big
    m.save(name)


@model
def hen_russet(): hen("hen_russet", "7a3616", "b8662a", "a8561e", "e0a04a", "33201c")
@model
def hen_white(): hen("hen_white", "b8a890", "efe6d6", "cfc0a4", "f6eee0", "9c8c78", "c89040", seed=2)
@model
def hen_speckled(): hen("hen_speckled", "26242a", "4a464c", "2c2a30", "55504f", "1c1a20", "a89a86", "b02820", "d8d0c4", seed=3)
@model
def cockerel(): hen("cockerel", "5a2214", "9a4018", "c8781e", "ffc860", "142a2a", "d8a24a", "cc1f18", big=1.22, cock=True, seed=4)


@model
def crow():
    m = Beast(11); P = plumes("0d0d14", "23232e", None, 20.0, 10.0, 0.35); G = plumes("101018", "2a2a38", None, 12.0, 8.0, 0.3)
    m.loft([(0, .118, -.165, .010, .008), (0, .128, -.130, .030, .024), (0, .142, -.070, .049, .046), (0, .156, .000, .058, .058), (0, .172, .062, .052, .054), (0, .190, .098, .036, .040), (0, .204, .118, .014, .018)], 0, P, 16, 24)
    m.loft([(0, .170, .052, .044, .046), (0, .196, .086, .040, .042), (0, .220, .110, .034, .035), (0, .238, .128, .032, .032), (0, .246, .148, .027, .026), (0, .246, .164, .016, .016), (0, .245, .170, .006, .006)], 1, G, 14, 20)
    m.loft([(0, .246, .156, .014, .017), (0, .247, .178, .0110, .0145), (0, .243, .200, .0062, .0092), (0, .234, .217, .0016, .002)], 1, lambda q, a, p: hexc("1b1b20") * (1.5 - .5 * q), 10, 9, (1, 1)); [m.ball((q * .0275, .249, .144), (.0036, .0055, .0055), 1, hexc("2a1c14")) for q in (-1, 1)]; [m.ball((q * .0300, .2510, .1455), .0016, 1, hexc("f4f0ff"), n=6) for q in (-1, 1)]
    for i in range(7): t = i / 6 - .5; m.sheet(lambda a, b, t=t: np.stack([t * (.030 + .085 * a) + (b - .5) * (.026 + .022 * a) * (1 - .45 * a ** 6), .126 - .058 * a - .010 * abs(t) - .004 * np.abs(b - .5), -.120 - .150 * a * (1 - .35 * abs(t))], -1), 6, 2, 7, lambda a, b: hexc("14141c") * (1 + .8 * abs(b - .5)))
    for q in (-1, 1):
        m.sheet(lambda a, b, q=q: np.stack([q * (.036 + .026 * np.sin(np.clip(a * 1.04, 0, 1) * math.pi) ** .55 * np.sin(b * math.pi * .84 + .34) ** .8 + .003), .206 - .082 * a - b * .066 * (1 - .62 * a ** 2), .078 - a * .268], -1), 14, 7, 4, lambda a, b: hexc("17171f") * (.75 + .75 * abs(math.sin((a * 4.0 + b * 1.6) * math.pi))))
        wing(m, q, (.036, .182, .020), .400, .185, lambda a, b: hexc("15151d") * (.7 + .8 * abs(math.sin(a * 6.5 * math.pi + b)) * (b > .35) + .3 * (b < .2)), .30, 6, .05, 11, 5, .38)
        m.loft([(q * .026, .128, .000, .017, .021), (q * .027, .092, -.002, .011, .013), (q * .027, .068, -.002, .005, .005)], 2 if q > 0 else 3, P, 9, 7, (0, .3)); foot(m, q * .027, .074, -.002, 2 if q > 0 else 3, "1e1e22", .036, .007, .0042)
    m.save("crow")


@model
def wren():
    m = Beast(12); back = plumes("4e3826", "7a5a3e", None, 16.0, 9.0, 0.3)
    def P(q, a, p): k = abs(math.cos(a / 2)); c = back(q, a, p); b = hexc("d2b48c") * (1 + .1 * noise(p, 200)); w = min(max((.42 - k) * 6, 0), 1); return c * (1 - w) + b * w
    m.loft([(0, .062, -.040, .004, .004), (0, .058, -.030, .014, .014), (0, .052, -.008, .024, .025), (0, .052, .012, .025, .027), (0, .061, .028, .019, .021), (0, .070, .034, .007, .008)], 0, P, 14, 18)
    def H(q, a, p): c = P(q, a, p); return hexc("e4cfa8") if abs(p[1] - .0815) < .0024 and p[2] > .026 and abs(p[0]) > .006 else c
    m.loft([(0, .058, .012, .021, .022), (0, .068, .024, .019, .019), (0, .077, .032, .0168, .0165), (0, .083, .039, .0145, .0135), (0, .084, .047, .008, .0075), (0, .083, .051, .002, .002)], 1, H, 14, 18); m.loft([(0, .0830, .049, .0032, .0030), (0, .0835, .058, .0018, .0018), (0, .0820, .067, .0004, .0004)], 1, lambda q, a, p: hexc("4a3a2c"), 7, 6, (1, 1)); [m.ball((q * .0138, .0835, .0425), (.0018, .0026, .0026), 1, hexc("160e0a"), n=8) for q in (-1, 1)]; [m.ball((q * .0150, .0843, .0432), .0008, 1, hexc("fffaf0"), n=6) for q in (-1, 1)]
    for i in range(5): t = i / 4 - .5; m.sheet(lambda a, b, t=t: np.stack([t * (.008 + .018 * a) + (b - .5) * .008, .060 + .044 * a, -.036 - .012 * a + .006 * abs(t)], -1), 5, 2, 7, lambda a, b: hexc("5c4430") * (.7 + .5 * (math.sin(a * 22) > 0)))
    for q in (-1, 1):
        m.sheet(lambda a, b, q=q: np.stack([q * (.0165 + .0095 * np.sin(np.clip(a * 1.04, 0, 1) * math.pi) ** .55 * np.sin(b * math.pi * .84 + .34) ** .8 + .001), .073 - .010 * a - b * .026 * (1 - .5 * a ** 2), .020 - a * .056], -1), 10, 6, 4, lambda a, b: hexc("5e4530") * (.72 + .55 * (math.sin((a * 7 + b) * math.pi) > .1)))
        wing(m, q, (.014, .064, .006), .062, .040, lambda a, b: hexc("66503a") * (.7 + .5 * (math.sin((a * 8 + b * 2) * math.pi) > 0)), .15, 5, 0, 7, 4, .2); foot(m, q * .010, .036, .004, 2 if q > 0 else 3, "a87a5a", .014, .003, .0014)
    m.save("wren")


@model
def goose():
    m = Beast(13); P = plumes("5c5044", "8c7e6c", None, 18.0, 9.0, 0.28)
    def B(q, a, p): k = abs(math.cos(a / 2)); c = P(q, a, p); w = min(max((.40 - k) * 5, 0), 1) + (q < .16); w = min(w, 1); return c * (1 - w) + hexc("e4dccc") * w
    m.loft([(0, .02, -.36, .02, .015), (0, .015, -.30, .07, .055), (0, .0, -.16, .115, .105), (0, -.01, .0, .13, .125), (0, .0, .13, .105, .105), (0, .012, .22, .060, .062), (0, .016, .27, .038, .040)], 0, B, 14, 20)
    m.loft([(0, .010, .18, .068, .070), (0, .016, .27, .040, .042), (0, .022, .38, .030, .031), (0, .030, .49, .028, .029), (0, .036, .56, .035, .036), (0, .032, .62, .028, .026), (0, .024, .66, .012, .012)], 1, lambda q, a, p: P(q, a, p) * (.8 if q < .55 else .62), 12, 18); m.loft([(0, .026, .635, .020, .018), (0, .018, .69, .013, .009), (0, .012, .72, .004, .003)], 1, lambda q, a, p: hexc("d8843a"), 8, 5, (1, 1))
    m.sheet(lambda a, b: np.stack([(b - .5) * (.12 + .10 * a), .02 + .0 * a, -.30 - .15 * a * (1 - .5 * np.abs(b - .5))], -1), 4, 6, 7, lambda a, b: hexc("4a4038") if a < .7 else hexc("e8e0d0"))
    for q in (-1, 1): wing(m, q, (.09, .045, .06), .78, .30, lambda a, b: hexc("6e6254") * (1.15 - .75 * min(1, a * 1.1) * (.5 + b)) * (.85 + .3 * abs(math.sin(a * 9 * math.pi)) * (b > .5)), .32, 8, .03, 12, 4, .22)
    m.save("goose")


@model
def butterfly():
    """Grey where the tint of the instance should show, dark at the rims. Span 9 cm."""
    m = Beast(14); m.loft([(0, 0, -.016, .001, .001), (0, 0, -.006, .0022, .0024), (0, .001, .004, .0028, .003), (0, .001, .012, .0022, .0022), (0, .001, .015, .0006, .0006)], 0, lambda q, a, p: hexc("2a1c14"), 7, 8); [m.tube([(q * .001, .002, .014), (q * .004, .006, .021), (q * .007, .008, .026)], .0004, 0, hexc("2a1c14"), n=3) for q in (-1, 1)]
    for q in (-1, 1):
        for up in (True, False):
            def f(a, b, q=q, up=up): lead = .013 + .016 * np.sin(a * 1.7) if up else .001 - .004 * a; back = (.001 - .006 * a ** 2) if up else -.012 - .020 * np.sin(a * 1.9) * (1 - .25 * a); w = .046 if up else .036; return np.stack([q * (.0015 + w * np.sin(a * math.pi / 2) * (1 - .22 * (2 * b - 1) ** 2)), .0012 * np.sin(b * math.pi) + (0 if up else -.0006), lead + (back - lead) * b], -1)
            def c(a, b, up=up): rim = max(a, .82 + abs(b - .5) * .45 * (a > .3)); d = math.hypot(a - .66, (b - .5) * .8); s_ = 1.0 if rim < .86 else .13; s_ = .16 if d < .11 and up else s_; s_ = 1.25 if rim >= .86 and abs(math.sin(b * 13 + (0 if up else 1))) > .93 else s_; return np.array([.92, .92, .92]) * s_ * (.72 + .30 * a)
            m.sheet(f, 9, 7, 5 if q > 0 else 6, c)
    m.save("butterfly")


@model
def bee():
    m = Beast(15); m.loft([(0, 0, -.0075, .0006, .0006), (0, 0, -.004, .0030, .0030), (0, .0004, .000, .0033, .0034), (0, .0006, .004, .0030, .0030), (0, .0002, .0070, .0018, .0018), (0, 0, .0085, .0004, .0004)], 0, lambda q, a, p: hexc("e8a020") if math.sin(q * 26) > -.1 and q < .85 else hexc("20140c"), 8, 14)
    for q in (-1, 1): m.sheet(lambda a, b, q=q: np.stack([q * (.0015 + .0085 * a), .0028 + .001 * a, .002 - .004 * a + (.5 - b) * .0045 * np.sin(a * 2.6 + .4)], -1), 4, 2, 5 if q > 0 else 6, lambda a, b: hexc("d8dce0"))
    m.save("bee")


if __name__ == "__main__":
    for k, f in ALL.items():
        if not sys.argv[1:] or any(a in k for a in sys.argv[1:]): f()
