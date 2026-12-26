"""Building parts made in bulk: planks, shingles, flagstones, roofs, timber frames, windows, stairs, books. Everything appends to a solid.M."""
from solid import *

# Corner points come three to a corner, one for each face that meets there.
_S = np.array([(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1) for a in range(3)], float); _K = np.array([[0 if i == a else 1 for i in range(3)] for q in range(8) for a in range(3)], float)
_F = None
def _faces():
    global _F
    if _F is None: t = M(); t.box("x:000000", (2, 2, 2), bevel=0.5, tone=.5); _F = True
    return _F
def _boxfaces():
    """Triangles of the 24 corner points of a chamfered box, wound outwards."""
    ix = {}; n = 0
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for a in range(3): ix[(sx, sy, sz, a)] = n; n += 1
    F = []
    for ax in range(3):
        o = [a for a in range(3) if a != ax]
        for g in (-1, 1): ks = []; [ks.append(ix[tuple([g if i == ax else (u if i == o[0] else v) for i in range(3)] + [ax])]) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [ks[:3], [ks[0], ks[2], ks[3]]]
    for ax in range(3):
        o = [a for a in range(3) if a != ax]
        for u in (-1, 1):
            for v in (-1, 1): k = lambda e, f: ix[tuple([e if i == ax else (u if i == o[0] else v) for i in range(3)] + [f])]; q = [k(-1, o[0]), k(1, o[0]), k(1, o[1]), k(-1, o[1])]; F += [q[:3], [q[0], q[2], q[3]]]
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): F.append([ix[(sx, sy, sz, a)] for a in range(3)])
    F = np.array(F); V = _S * (1 - 0.3 * _K); A = V[F]; bad = (np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) * A.mean(1)).sum(1) < 0; F[bad] = F[bad][:, ::-1]; return F
BOXF = _boxfaces(); PLAIN = BOXF[:12]

def boxes(m, mat, C, size, R=None, bevel=0.01, tone=None, jitter=0.0, seed=0, crease=25, hit=False):
    """Many chamfered boxes at once. C (n,3), size (3,) or (n,3), R None, (3,3) or (n,3,3). mat may be a list to mix."""
    C = np.atleast_2d(np.asarray(C, float)); n = len(C); r = np.random.default_rng(seed + 91); S = np.broadcast_to(np.asarray(size, float), (n, 3)) / 2; b = np.minimum(bevel, S.min(1) * 0.9)[:, None, None]; V = _S[None] * (S[:, None] - b * _K[None])
    if jitter: V = V + np.repeat((r.random((n, 8, 3)) - 0.5) * jitter, 3, 1)
    if R is not None: V = np.einsum("nij,nkj->nki", np.broadcast_to(R, (n, 3, 3)), V)
    V = V + C[:, None]; T = np.repeat(r.uniform(0.25, 0.75, n) if tone is None else np.broadcast_to(np.asarray(tone, float), (n,)), 24)
    if isinstance(mat, str): mat = [mat]
    pick = r.integers(len(mat), size=n) if len(mat) > 1 else np.zeros(n, int)
    for k, mm in enumerate(mat):
        w = np.where(pick == k)[0]
        if len(w): F = ((BOXF if bevel > 0 else PLAIN)[None] + (np.arange(len(w)) * 24)[:, None, None]).reshape(-1, 3); m.add(mm, V[w].reshape(-1, 3), F, edge=0.85, tone=T.reshape(n, 24)[w].reshape(-1), crease=crease)
    return m

def ry(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def planks(m, mat, w, d, at=(0, 0, 0), along="z", pw=0.24, t=0.06, seed=0, gap=0.012, rot=None):
    """A boarded floor or wall panel lying in x,z."""
    r = np.random.default_rng(seed); m.push(at, rot); C, S = [], []; W, D = (w, d) if along == "z" else (d, w); x = -W / 2
    while x < W / 2 - 0.03:
        q = min(pw * r.uniform(0.8, 1.2), W / 2 - x); z = -D / 2
        while z < D / 2 - 0.05: l = min(r.uniform(1.2, 2.8), D / 2 - z); C.append((x + q / 2, r.uniform(-0.006, 0.006), z + l / 2)); S.append((q - gap, t, l - gap)); z += l
        x += q
    C, S = np.array(C), np.array(S); m.hit((w, 0.3, d), (0, t / 2 - 0.15, 0))
    if along == "x": C = C[:, [2, 1, 0]]; S = S[:, [2, 1, 0]]
    boxes(m, mat, C, S, bevel=0.012, seed=seed); m.pop(); return m
def flags(m, mat, w, d, at=(0, 0, 0), s=0.8, t=0.14, seed=0, broken=0.0, disc=None, rough=0.012):
    """Flagstones, uneven and staggered. disc: keep only inside this radius."""
    r = np.random.default_rng(seed); m.push(at); z = -d / 2; row = 0; mats = [mat] if isinstance(mat, str) else mat
    while z < d / 2 - 0.05:
        q = min(s * r.uniform(0.8, 1.15), d / 2 - z); x = -w / 2 - (s * 0.5 if row % 2 else 0)
        while x < w / 2 - 0.05:
            l = s * r.uniform(0.85, 1.6); a, b = max(x, -w / 2), min(x + l, w / 2); x += l
            if b - a < 0.1 or r.random() < broken or (disc and math.hypot((a + b) / 2, z + q / 2) > disc): continue
            m.stone(mats[r.integers(len(mats))], (b - a - 0.02, t, q - 0.02), ((a + b) / 2, -t / 2 + r.uniform(-0.012, 0.012), z + q / 2), (r.uniform(-0.8, 0.8), 0, r.uniform(-0.8, 0.8)), rough, 3, round_=0.3)
        z += q; row += 1
    m.hit((w * 0.8, 0.4, d * 0.8) if disc else (w, 0.4, d), (0, -0.2, 0)); return m.pop()
def slope(m, mats, w, run, rise, at, yaw=0, rows=None, sw=0.34, t=0.05, seed=0, holes=0.0):
    """One roof slope. The ridge runs along x at `at`, the slope falls towards +z."""
    L = math.hypot(run, rise); rows = rows or max(3, round(L / 0.30)); rh = L / rows; r = np.random.default_rng(seed); a = math.atan2(rise, run); C, S, R = [], [], []; cols = max(2, round(w / sw)); cw = w / cols; dn = V3(0, -math.sin(a), math.cos(a)); up = V3(0, math.cos(a), math.sin(a)); tilt = euler(math.degrees(a) - 5.0, 0, 0)
    for i in range(rows):
        for j in range(cols + (i % 2)):
            if r.random() < holes: continue
            x = -w / 2 + (j + 0.5 - 0.5 * (i % 2)) * cw; ww = cw * r.uniform(0.90, 0.99); x0, x1 = max(x - ww / 2, -w / 2), min(x + ww / 2, w / 2)
            if x1 - x0 < 0.05: continue
            C.append(V3((x0 + x1) / 2, 0, 0) + dn * ((i + 0.62) * rh) + up * (0.035 + r.uniform(0, 0.012))); S.append((x1 - x0, t, rh * 1.42)); R.append(tilt @ euler(0, r.uniform(-2, 2), 0))
    m.push(at, (0, yaw, 0)); boxes(m, mats, C, S, np.array(R), 0, seed=seed, jitter=0.012); return m.pop()
def gable(m, mats, w, d, rise, at=(0, 0, 0), yaw=0, over=0.45, beam="wood:4b3425", seed=0, holes=0.0, sw=0.34, inside=True):
    """Pitched roof. Ridge along x, w long; d deep; at is the middle of the eaves line."""
    m.push(at, (0, yaw, 0)); run = d / 2 + over; k = rise * run / (d / 2); W = w + over * 2; [m.hit((W, 0.16, math.hypot(run, k)), (0, rise - k / 2, q * run / 2), (q * math.degrees(math.atan2(k, run)), 0, 0)) for q in (-1, 1)]
    for a in (0, 180): slope(m, mats, W, run, k, (0, rise, 0), a, seed=seed + a, sw=sw, holes=holes)
    n = max(2, round(W / 1.1)); an = math.degrees(math.atan2(k, run)); L = math.hypot(run, k); m.box(beam, (W + 0.1, 0.16, 0.18), (0, rise + 0.05, 0), bevel=0.025); xs = np.linspace(-W / 2 + 0.1, W / 2 - 0.1, n + 1)
    for s in (-1, 1): boxes(m, beam, [(x, rise - k / 2 - 0.09, s * run / 2) for x in xs], (0.10, 0.13, L), euler(s * an, 0, 0), 0.015, seed=seed); m.box(beam, (W, 0.14, 0.12), (0, rise - k + 0.02, s * run), bevel=0.02) if False else None
    if inside:
        for s in (-1, 1): boxes(m, "wood:5c4230", [(0, rise - k * t - 0.015, s * run * t) for t in np.linspace(0.06, 0.96, 9)], (W - 0.06, 0.02, L / 9 - 0.015), euler(s * an, 0, 0), 0, seed=seed + 3)
    return m.pop()
def cone_roof(m, mats, r0, rise, at=(0, 0, 0), over=0.4, rows=11, seed=0, sw=0.36, holes=0.0):
    r = np.random.default_rng(seed); R0 = r0 + over; k = rise * R0 / r0; a = math.atan2(k, R0); L = math.hypot(R0, k); C, S, Q = [], [], []
    for i in range(rows):
        rad = R0 * (i + 0.6) / rows; n = max(5, round(TAU * rad / sw))
        for j in range(n):
            if r.random() < holes: continue
            t = (j + 0.5 * (i % 2)) / n * TAU; C.append((math.sin(t) * rad, rise - k * (i + 0.6) / rows + 0.04, math.cos(t) * rad)); S.append((TAU * rad / n * 0.97, 0.05, L / rows * 1.45)); Q.append(euler(0, math.degrees(t), 0) @ euler(math.degrees(a) - 5, 0, 0))
    m.push(at); boxes(m, mats, C, S, np.array(Q), 0, seed=seed, jitter=0.01); m.lathe("wood:4b3425", [(0.0, rise - 0.02), (R0 * 0.97, rise - k * 0.97 - 0.02)], n=28); m.lathe("bronze:8a6236", [(0.16, 0), (0.12, 0.12), (0.05, 0.2), (0.09, 0.32), (0.06, 0.42), (0.02, 0.5), (0.0, 0.95)], (0, rise - 0.04, 0), n=12); return m.pop()
def frame(m, w, d, h, at=(0, 0, 0), nx=2, nz=2, mat="wood:4b3425", brace="wood:6d4c33", t=0.2, skip=()):
    """Timber posts, plates and curved braces round a rectangle."""
    m.push(at); xs, zs = np.linspace(-w / 2, w / 2, nx + 1), np.linspace(-d / 2, d / 2, nz + 1); P = [(x, z) for i, x in enumerate(xs) for j, z in enumerate(zs) if i in (0, nx) or j in (0, nz)]
    for i, (x, z) in enumerate(P):
        if i in skip: continue
        m.box(mat, (t, h, t), (x, 0, z), bevel=0.025, base=True, jitter=0.01); m.hit((t, h, t), (x, 0, z), base=True); m.box("stone:8d8278", (t * 1.7, 0.16, t * 1.7), (x, 0.02, z), bevel=0.03)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if abs(x + dx * 0.1) > w / 2 + 0.02 or abs(z + dz * 0.1) > d / 2 + 0.02 or (dx and abs(abs(z) - d / 2) > 0.01) or (dz and abs(abs(x) - w / 2) > 0.01): continue
            m.tube(brace, curve([(x + dx * 0.05, h - 0.85, z + dz * 0.05), (x + dx * 0.28, h - 0.34, z + dz * 0.28), (x + dx * 0.80, h - 0.06, z + dz * 0.80)], 8), 0.055, 6)
    for z in (-d / 2, d / 2): m.box(mat, (w + t, t * 1.05, t), (0, h, z), bevel=0.025)
    for x in xs: m.box(mat, (t * 0.9, t, d + t), (x, h + t * 0.4, 0), bevel=0.025)
    return m.pop()
def lancet(m, w, h, at=(0, 0, 0), yaw=0, glow=("ffb45a", "ff7a3a", "ffd890"), stone="stone:b5a898", depth=0.62, lit=1.5, seed=0):
    """A pointed window of leaded coloured glass, set in the x,y plane."""
    r = np.random.default_rng(seed); m.push(at, (0, yaw, 0)); R = w / 2; sp = h - w * 0.95; m.arch(stone, w, sp, 0.13, depth, pointed=0.55, n=7, seed=seed, legs=False)
    for x in (-R - 0.065, R + 0.065): m.stone(stone, (0.13, sp, depth), (x, sp / 2, 0), None, 0.008, 3)
    m.stone(stone, (w + 0.5, 0.13, depth * 1.2), (0, -0.06, 0), None, 0.01, 3); off = R * 0.55; q = R + off
    half = lambda y: R if y < sp else max(0.0, math.sqrt(max(q * q - (y - sp) ** 2, 0)) - off)
    ys = np.linspace(0, sp + math.sqrt(q * q - off * off) * 0.99, 9)
    for i in range(8):
        for j in range(3):
            a, b = ys[i], ys[i + 1]; xa = [half(a) * (2 * (j + k) / 3 - 1) for k in (0, 1)]; xb = [half(b) * (2 * (j + k) / 3 - 1) for k in (0, 1)]; m.add("glow:%s:glow=%s" % (glow[r.integers(len(glow))], lit), [(xa[0], a, 0), (xa[1], a, 0), (xb[1], b, 0), (xb[0], b, 0)], [[0, 1, 2, 3]], tone=r.random())
    for i in range(1, 8): m.box("iron:2c2a2e", (half(ys[i]) * 2, 0.02, 0.03), (0, ys[i], 0), bevel=0.004)
    for k in (-1, 1): m.tube("iron:2c2a2e", [(half(y) * k / 3, y, 0) for y in ys], 0.011, 4)
    return m.pop()
def books(m, w, at=(0, 0, 0), yaw=0, seed=0, h=0.26, d=0.18, fill=0.95):
    r = np.random.default_rng(seed); x = -w / 2; C, S, R = [], [], []; m.push(at, (0, yaw, 0))
    while x < w / 2 - 0.05:
        t = r.uniform(0.025, 0.06); q = h * r.uniform(0.72, 1.0)
        if r.random() < fill: C.append((x + t / 2, q / 2, 0)); S.append((t * 0.94, q, d * r.uniform(0.85, 1))); R.append(euler(0, 0, r.choice([0, 0, 0, 0, 9, -7])))
        x += t
    if C: boxes(m, ["leather:6b2f22", "leather:7a5a2a", "leather:3d4a35", "leather:2f3a4e", "leather:54331f", "leather:8a7a56"], C, S, np.array(R), 0, seed=seed)
    return m.pop()
def shelf(m, w, h, at=(0, 0, 0), yaw=0, n=5, seed=0, wood="wood:5a3d29", d=0.32, load="books", fill=0.92):
    m.push(at, (0, yaw, 0)); m.hit((w, h, d), (0, 0, 0), base=True); [m.box(wood, (0.06, h, d), (x, 0, 0), bevel=0.012, base=True) for x in (-w / 2, w / 2)]; m.box(wood, (w, h, 0.03), (0, h / 2, -d / 2 + 0.015), bevel=0.006); m.box(wood, (w + 0.16, 0.09, d + 0.08), (0, h + 0.03, 0.01), bevel=0.02)
    for i in range(n):
        y = 0.1 + i * (h - 0.12) / n; m.box(wood, (w, 0.035, d - 0.02), (0, y, 0), bevel=0.006)
        if load == "books": books(m, w - 0.14, (0, y + 0.02, 0.0), 0, seed * 17 + i, h=min(0.3, (h - 0.12) / n - 0.08), fill=fill)
        else:
            r = np.random.default_rng(seed * 5 + i)
            for k in range(int(w / 0.17)):
                if r.random() < 0.2: continue
                bottle(m, (-w / 2 + 0.12 + k * 0.17, y + 0.018, r.uniform(-0.04, 0.05)), r.uniform(0.8, 1.15), ["c8402a", "3a78c8", "78b43a", "d89a2a", "a04ac0", "e8d8a0"][r.integers(6)], int(r.integers(3)))
    return m.pop()
def bottle(m, at, k=1.0, col="c8402a", kind=0):
    p = [[(0, 0), (0.045, 0), (0.055, 0.02), (0.055, 0.11), (0.02, 0.15), (0.018, 0.19), (0.024, 0.195)], [(0, 0), (0.03, 0), (0.062, 0.04), (0.058, 0.08), (0.02, 0.12), (0.018, 0.17), (0.023, 0.175)], [(0, 0), (0.035, 0), (0.035, 0.15), (0.015, 0.18), (0.015, 0.21), (0.02, 0.215)]][kind]; m.push(at, None, k); m.lathe("crystal:" + col, p, n=8); m.lathe("wood:8a6a42", [(0.013, p[-1][1] - 0.02), (0.016, p[-1][1] + 0.025), (0, p[-1][1] + 0.03)], n=6); return m.pop()
def rubble(m, mats, n, spread, at=(0, 0, 0), size=0.4, seed=0, avoid=0.0):
    r = np.random.default_rng(seed); m.push(at)
    for i in range(n):
        a = r.random() * TAU; d = math.sqrt(r.random()); x, z = math.cos(a) * d * spread[0], math.sin(a) * d * spread[1]
        if math.hypot(x, z) < avoid: continue
        s = size * r.uniform(0.5, 1.3); m.stone(mats[r.integers(len(mats))], (s * r.uniform(1, 1.6), s * r.uniform(0.6, 0.9), s * r.uniform(0.8, 1.2)), (x, s * 0.22, z), (r.uniform(-18, 18), r.random() * 360, r.uniform(-18, 18)), 0.05, 3, round_=0.45)
    return m.pop()
def weeds(m, n, spread, at=(0, 0, 0), seed=0, cols=("leaf:6a6a2c", "leaf:87762e", "leaf:55602a"), h=0.6):
    r = np.random.default_rng(seed); m.push(at)
    for i in range(n):
        a = r.random() * TAU; d = math.sqrt(r.random()); x, z = math.cos(a) * d * spread[0], math.sin(a) * d * spread[1]
        for k in range(5): t = r.random() * TAU; l = h * r.uniform(0.5, 1.2); c, s = math.cos(t), math.sin(t); m.sheet(cols[r.integers(len(cols))], lambda u, v: np.stack([x + c * v * l * 0.45 - s * (u - 0.5) * 0.05 * (1 - v), l * np.sin(v * 1.9), z + s * v * l * 0.45 + c * (u - 0.5) * 0.05 * (1 - v)], -1), 1, 4, 0, 0.5, lambda u, v: v * 0.5)
    return m.pop()
def beam(m, a, b, t=0.18, mat="wood:4b3425"): a, b = np.array(a, float), np.array(b, float); m.box(mat, (t, np.linalg.norm(b - a), t), (a + b) / 2, aim(b - a), 0.02, jitter=0.02); return m
def stairs(m, mat, w, n, at=(0, 0, 0), yaw=0, rise=0.17, tread=0.34, skirt=True):
    """Steps climbing towards -z from the front edge at z=0."""
    m.push(at, (0, yaw, 0)); L = math.hypot(rise * n, tread * n); m.hit((w, 0.4, L), (0, rise * n / 2 - 0.2 * tread * n / L + rise * 0.4, -tread * n / 2 - 0.2 * rise * n / L), (math.degrees(math.atan2(rise, tread)), 0, 0))
    for i in range(n): m.stone(mat, (w, rise * (i + 1) if skirt else rise * 1.2, tread * 1.06), (0, rise * (i + 1) - (rise * (i + 1) if skirt else rise * 1.2) / 2, -(i + 0.5) * tread), None, 0.008, 3, round_=0.12)
    return m.pop()
def dome(m, mat, r, h, at=(0, 0, 0), n=32, ribs=0, rib="gold:dca545", rr=0.06, thick=0.0):
    m.push(at); t = np.linspace(0, math.pi / 2, 12); m.lathe(mat, np.stack([r * np.cos(t), h * np.sin(t)], 1), n=n, crease=60)
    for i in range(ribs): a = i * TAU / ribs; m.tube(rib, [(math.sin(a) * r * 1.01 * math.cos(q), h * 1.01 * math.sin(q), math.cos(a) * r * 1.01 * math.cos(q)) for q in t], [rr, rr * 0.5], 6)
    return m.pop()
