"""Palace parts. A hall is a row of bays: hall_side() makes the right-hand half of one bay (pier, wall, half the vault); turned half round it makes the left.
Usage: halls.py [name ...]"""
import sys
from build import *
ALL = {}
def model(f): ALL[f.__name__.replace("__", "/", 1)] = f; return f

ICE = dict(hw=6.0, L=8.0, sp=7.6, H=14.0, k=0.62, wall="ice:6d9bd0:bumpy=0.5,rough=0.32,wear=0.7", web="ice:86b2e0:bumpy=0.4,rough=0.4", trim="stone:dfeaf6:moss=0,bumpy=0.35,rough=0.45", rib="stone:e6f0fa:moss=0,bumpy=0.3,rough=0.4", dark="ice:3d6aa8:bumpy=0.4,rough=0.22", glow="glow:5ea8f4:glow=%s", lead="silver:b8c8dc", frame="silver:c8d4e4", floor=("ice:5a88c0:bumpy=0.12,rough=0.12,wear=0.15", "ice:9cc0e4:bumpy=0.15,rough=0.18,wear=0.2"), inlay="silver:dfe8f4:bumpy=0.2,rough=0.2", lit=0.8)
SUN = dict(hw=5.5, L=7.0, sp=5.6, H=11.0, k=0.0, wall="stone:e4cc9e:moss=0,bumpy=0.2,rough=0.5", web="stone:ecd8b0:moss=0,bumpy=0.15,rough=0.55", trim="gold:e8b24a:bumpy=0.3", rib="gold:e0a840:bumpy=0.3", dark="stone:a8623a:moss=0,bumpy=0.2", glow="glow:fff0c0:glow=%s", lead="gold:c8963a", frame="gold:f0c060:bumpy=0.3", floor=("stone:e6cc98:moss=0,bumpy=0.08,rough=0.10,wear=0.1", "stone:8a4628:moss=0,bumpy=0.08,rough=0.12,wear=0.1"), inlay="gold:e8b84a:bumpy=0.1,rough=0.15", lit=1.2)
MIRROR = "silver:f2f4f6:bumpy=0.02,rough=0.03,wear=0,cavity=0,brush=0"

def gothic(u, k): u = np.clip(np.abs(u), 0, 1); R = 1 + k; return np.sqrt(np.maximum(R * R - (u + k) ** 2, 0)) / math.sqrt(R * R - k * k)
def vault(S): h = S["H"] - S["sp"]; return lambda x, z: S["sp"] + np.maximum(h * gothic(x / S["hw"], S["k"]), (h - 0.9) * gothic(z / (S["L"] / 2), S["k"]))

def pier(m, S, x, z, h=None, r=0.42):
    """A bundle of shafts under a carved capital."""
    h = h or S["sp"]; t, n = S["trim"], 10; m.push((x, 0, z)); m.lathe(t, [(r * 2.2, 0), (r * 2.2, 0.32), (r * 1.95, 0.42), (r * 1.95, 0.62), (r * 1.7, 0.74), (r * 1.8, 0.86), (r * 1.45, 0.98)], n=16); m.lathe(S["wall"], [(r, 0.9), (r, h - 0.7)], n=14, tone=0.6)
    for i in range(8): a = (i + 0.5) * TAU / 8; m.tube(t, [(math.cos(a) * r * 1.12, 0.9, math.sin(a) * r * 1.12), (math.cos(a) * r * 1.12, h - 0.75, math.sin(a) * r * 1.12)], r * 0.24, 6, caps=False)
    m.lathe(t, [(r * 1.35, h * 0.5 - 0.08), (r * 1.55, h * 0.5), (r * 1.35, h * 0.5 + 0.08)], n=16); m.lathe(S["frame"], [(r * 1.35, h - 0.80), (r * 1.5, h - 0.72), (r * 1.35, h - 0.64)], n=16); m.lathe(t, [(r * 1.3, h - 0.64), (r * 1.45, h - 0.45), (r * 2.0, h - 0.16), (r * 2.15, h - 0.12), (r * 2.15, h + 0.04), (r * 1.2, h + 0.10)], n=16)
    for i in range(8): a = i * TAU / 8; c, s = math.cos(a), math.sin(a); m.tube(S["frame"], [(c * r * 1.42, h - 0.6, s * r * 1.42), (c * r * 1.7, h - 0.38, s * r * 1.7), (c * r * 2.1, h - 0.30, s * r * 2.1), (c * r * 2.05, h - 0.42, s * r * 2.05)], [0.05, 0.045, 0.03, 0.02], 5)
    m.hit((r * 3.4, h, r * 3.4), base=True); return m.pop()

def pane(m, S, w, sp, top, at, yaw, k=None, glow=None, lights=3, rose=True, lit=None):
    """Glass of a tall window in the x,y plane: sp where the arch starts, top its height."""
    k = S["k"] if k is None else k; m.push(at, (0, yaw, 0)); R = w / 2; hh = top - sp; ys = np.r_[np.linspace(0, sp, max(3, int(sp / 1.1))), sp + hh * np.sin(np.linspace(0, 1, 6)[1:] * math.pi / 2) * 0.995]
    def half(y):
        if y <= sp: return R
        a, b = 0.0, 1.0
        for _ in range(24):
            c = (a + b) / 2
            if gothic(c, k) * hh > y - sp: a = c
            else: b = c
        return R * a
    H = [half(y) for y in ys]; g = (glow or S["glow"]) % (lit or S["lit"]); r = np.random.default_rng(int(abs(at[2] * 7 + w * 100)))
    for i in range(len(ys) - 1):
        for j in range(lights): f = lambda h, q: h * (2 * (j + q) / lights - 1); m.add(g, [(f(H[i], 0), ys[i], 0), (f(H[i], 1), ys[i], 0), (f(H[i + 1], 1), ys[i + 1], 0), (f(H[i + 1], 0), ys[i + 1], 0)], [[0, 1, 2, 3]], tone=r.uniform(0.2, 0.9))
    for y in ys[1:-1]: m.box(S["lead"], (half(y) * 2, 0.035, 0.05), (0, y, 0.02), bevel=0.008)
    for j in range(1, lights): q = 2 * j / lights - 1; m.tube(S["trim"], [(q * R, 0, 0.05), (q * R, sp, 0.05)], 0.07, 6, caps=False)
    if rose:
        c, rr = sp + hh * 0.36, min(R * 0.46, hh * 0.40); m.tube(S["trim"], [(math.sin(a) * rr, c + math.cos(a) * rr, 0.06) for a in np.linspace(0, TAU, 25)], 0.075, 6, caps=False)
        for a in np.arange(6) * TAU / 6: m.tube(S["lead"], [(0, c, 0.05), (math.sin(a) * rr, c + math.cos(a) * rr, 0.05)], 0.03, 5, caps=False); m.tube(S["trim"], [(math.sin(a + b) * rr * 0.45 * math.cos(b * 0) + math.sin(a) * rr * 0.12, c + math.cos(a + b) * rr * 0.45 + math.cos(a) * rr * 0.12, 0.05) for b in np.linspace(-0.5, 0.5, 5)], 0.03, 5, caps=False)
        for j in range(lights): x = (2 * (j + 0.5) / lights - 1) * R; q = R / lights; m.tube(S["trim"], [(x + q * u, sp - 0.35 + q * 1.5 * gothic(u, 0.6), 0.05) for u in np.linspace(-1, 1, 9)], 0.05, 5, caps=False)
    return m.pop()

def wallface(m, S, w, top, hole=None, x=0.0, depth=0.55, n=20, tone=0.5):
    """A wall in the plane x = const facing -x, z from -w/2 to w/2, its top following top(z). hole(z) -> (low, high) or None cuts an opening with a deep frame."""
    Z = np.linspace(-w / 2, w / 2, n + 1); e = sorted(set(np.round(np.r_[Z, [z for z in (hole.edges if hole else [])]], 4))); mt = S["wall"]
    q = lambda P, mat=mt: m.add(mat, P, [[0, 1, 2, 3]], tone=tone, edge=0.1, crease=30)
    for a, b in zip(e[:-1], e[1:]):
        ha, hb = float(top(a)), float(top(b)); h = hole((a + b) / 2) if hole else None
        if not h: q([(x, 0, a), (x, 0, b), (x, hb, b), (x, ha, a)]); continue
        la, lb = hole(a + 1e-3), hole(b - 1e-3)
        if la[0] > 0.02: q([(x, 0, a), (x, 0, b), (x, lb[0], b), (x, la[0], a)]); q([(x, la[0], a), (x, lb[0], b), (x + depth, lb[0], b), (x + depth, la[0], a)], S["trim"])
        q([(x, la[1], a), (x, lb[1], b), (x, max(hb, lb[1] + 0.01), b), (x, max(ha, la[1] + 0.01), a)]); q([(x + depth, la[1], a), (x + depth, lb[1], b), (x, lb[1], b), (x, la[1], a)], S["trim"])
    if hole:
        for z, s in zip(hole.edges, (1, -1)):
            l = hole(z + s * 1e-3); P = [(x, l[0], z), (x + depth, l[0], z), (x + depth, l[1], z), (x, l[1], z)]; q(P if s < 0 else P[::-1], S["trim"])
    return m
class Hole:
    """An arched opening."""
    def __init__(s, w, lo, sp, hi, k): s.w, s.lo, s.sp, s.hi, s.k = w, lo, sp, hi, k; s.edges = (-w / 2, w / 2)
    def __call__(s, z): return (s.lo, s.sp + (s.hi - s.sp) * float(gothic(z / (s.w / 2), s.k))) if abs(z) < s.w / 2 else None

def moulding(m, mat, x, y, w, size=0.12, out=0.16): m.box(mat, (out, size, w), (x - out / 2, y, 0), bevel=0.03); m.box(mat, (out * 0.6, size * 0.5, w), (x - out * 0.3, y - size * 0.75, 0), bevel=0.015); return m

def hall_side(kind, S, seed=1):
    m = M(seed); hw, L, sp, H = S["hw"], S["L"], S["sp"], S["H"]; V = vault(S); r = np.random.default_rng(seed); wx = hw + 0.35; top = lambda z: float(V(hw, z)) + 0.25; ww = L - 2.6
    if kind != "ruin": m.sheet(S["web"], lambda u, v: np.stack([u * wx, V(u * wx, (v - 0.5) * L), (v - 0.5) * L], -1), 14, 14, 0, 0.55, edge=0)
    else:
        keep = lambda x, z: math.sin(x * 1.3 + 2) + math.sin(z * 1.1 + 1) * 1.1 > -0.9 or x > 4.6
        for i in range(14):
            for j in range(14):
                u0, u1, z0, z1 = i / 14 * wx, (i + 1) / 14 * wx, (j / 14 - 0.5) * L, ((j + 1) / 14 - 0.5) * L
                if keep((u0 + u1) / 2, (z0 + z1) / 2): m.add(S["web"], [(u0, V(u0, z0), z0), (u1, V(u1, z0), z0), (u1, V(u1, z1), z1), (u0, V(u0, z1), z1)], [[0, 1, 2, 3]], crease=40)
    t = np.linspace(0, 1, 12)
    for s in (-1, 1):
        X, Z = hw * (1 - t), s * L / 2 * (1 - t)
        if kind != "ruin" or s > 0: m.tube(S["rib"], np.stack([X, V(X, Z) - 0.04, Z], 1), 0.13, 6, caps=False)
    X = hw * (1 - t); m.tube(S["rib"], np.stack([X, S["sp"] + (H - sp) * gothic(X / hw, S["k"]) - 0.06, 0 * X - L / 2], 1), 0.24, 7, caps=False); m.tube(S["rib"], [(0, H - 0.03, -L / 2), (0, H - 0.03, L / 2)], 0.10, 6, caps=False) if kind != "ruin" else None
    pier(m, S, hw, -L / 2); hole = None
    if kind in ("window", "ruin"): hole = Hole(ww, 1.9, sp + 0.2, min(H - 1.9, sp + ww * 0.55 * (1.35 if S["k"] else 0.9)), S["k"])
    if kind in ("door", "gap"): hole = Hole(3.4, 0.0, 3.4, 5.4, S["k"])
    if kind == "mirror": hole = Hole(ww, 0.55, sp - 0.1, sp + ww * 0.5, S["k"])
    wallface(m, S, L, top, hole, wx)
    if kind in ("window", "ruin"):
        if kind == "window": pane(m, S, ww, hole.sp - 1.9, hole.hi - 1.9, (wx + 0.42, 1.9, 0), -90)
        else:
            for i in range(26): z = r.uniform(-ww / 2, ww / 2); q = hole(z); y = q[0] if i % 2 else q[1]; m.crystal("icewall:9cc8f0" if S is ICE else "sunglass:ffe0a0", r.uniform(0.5, 1.7), r.uniform(0.05, 0.14), (wx + 0.4, y, z), (0 if i % 2 else 180, r.random() * 360, r.uniform(-15, 15)), seed=i)
        m.tube(S["trim"], [(wx - 0.05, hole.sp + (hole.hi - hole.sp) * gothic(u, S["k"]), u * ww / 2) for u in np.linspace(-1, 1, 17)], 0.13, 6, caps=False); [m.tube(S["trim"], [(wx - 0.05, 1.9, s * ww / 2), (wx - 0.05, hole.sp, s * ww / 2)], 0.13, 6, caps=False) for s in (-1, 1)]; m.box(S["trim"], (0.55, 0.16, ww + 0.5), (wx - 0.12, 1.84, 0), bevel=0.04)
        for i in range(4): z = (i - 1.5) * (ww / 4); m.tube(S["trim"], [(wx - 0.03, 0.55 + 0.95 * float(gothic(u, 0.4)) if abs(u) < 1 else 0.45, z + u * ww / 8 * 0.86) for u in np.linspace(-1, 1, 9)], 0.045, 5, caps=False); m.box(S["dark"], (0.03, 0.75, ww / 4 * 0.7), (wx - 0.01, 0.95, z), bevel=0.01)
    if kind == "portrait":
        m.push((wx, 0, 0)); 
        for z in (-2.2, 0, 2.2): m.box(S["dark"], (0.05, 1.1, 1.7), (-0.02, 1.0, z), bevel=0.02); m.tube(S["trim"], [(-0.05, 0.42, z - 0.88), (-0.05, 1.58, z - 0.88), (-0.05, 1.58, z + 0.88), (-0.05, 0.42, z + 0.88), (-0.05, 0.42, z - 0.88)], 0.05, 5)
        m.push((-0.1, 4.5, 0)); W, Hh = 2.5, 3.7; m.box("cloth:1c2a4a", (0.05, Hh, W), (0, 0, 0), bevel=0.01); figure(m, S, W, Hh, seed)
        for z in (-W / 2, W / 2): m.box(S["frame"], (0.20, Hh + 0.36, 0.20), (-0.04, 0, z), bevel=0.06)
        for y in (-Hh / 2, Hh / 2): m.box(S["frame"], (0.20, 0.20, W + 0.36), (-0.04, y, 0), bevel=0.06)
        for y in (-Hh / 2, Hh / 2):
            for z in (-W / 2, W / 2): m.lathe(S["frame"], [(0, -0.12), (0.16, -0.08), (0.20, 0), (0.16, 0.08), (0, 0.12)], (-0.10, y, z), (0, 0, 90), n=10)
        m.lathe(S["frame"], [(0, 0.34), (0.10, 0.22), (0.30, 0.10), (0.36, 0)], (-0.02, Hh / 2 + 0.1, 0), n=12); m.pop(); m.pop()
    if kind == "mirror":
        P = pane_poly(ww, hole.sp - 0.55, hole.hi - 0.55, S["k"]); m.push((wx + 0.10, 0.55, 0), (0, -90, 0)); m.prism(MIRROR, P, 0.02, bevel=0.002)
        for i in range(1, 3): z = (i / 3 - 0.5) * ww; m.box(S["frame"], (0.07, hole.sp - 0.55, 0.06), (z, (hole.sp - 0.55) / 2, 0.03), bevel=0.015)
        for i in range(1, 4): m.box(S["frame"], (ww, 0.07, 0.06), (0, i * (hole.sp - 0.55) / 3.4, 0.03), bevel=0.015)
        m.pop(); m.tube(S["frame"], [(wx - 0.05, hole.sp + (hole.hi - hole.sp) * gothic(u, S["k"]), u * ww / 2) for u in np.linspace(-1, 1, 21)], 0.15, 7, caps=False); [m.tube(S["frame"], [(wx - 0.05, 0.5, s * ww / 2), (wx - 0.05, hole.sp, s * ww / 2)], 0.15, 7, caps=False) for s in (-1, 1)]; sunface(m, S, (wx - 0.12, hole.hi + 0.25, 0), 0.42, -90); m.box(S["frame"], (0.5, 0.18, ww + 0.6), (wx - 0.08, 0.5, 0), bevel=0.05)
    if kind in ("door", "gap"):
        w = 1.7; m.tube(S["trim"], [(wx - 0.05, 3.4 + 2.0 * gothic(u, S["k"]), u * 1.75) for u in np.linspace(-1, 1, 15)], 0.17, 7, caps=False); [m.tube(S["trim"], [(wx - 0.05, 0, s * 1.75), (wx - 0.05, 3.4, s * 1.75)], 0.17, 7, caps=False) for s in (-1, 1)]; leaf(m, S, 3.4, 3.4, 5.4, (wx + 0.3, 0, 0), -90) if kind == "door" else None
    if kind not in ("door", "gap"): moulding(m, S["trim"], wx, 0.12, L, 0.24, 0.20); moulding(m, S["trim"], wx, 1.74 if kind != "mirror" else 0.38, L, 0.10, 0.12)
    if kind != "gap": m.hit((0.5, top(0) if top(0) > sp else H, L), (wx + 0.25, 0, 0), base=True)
    else: [m.hit((0.5, H, (L - 3.4) / 2), (wx + 0.25, 0, q * (L + 3.4) / 4), base=True) for q in (-1, 1)]; m.hit((0.5, H - 5.2, 3.4), (wx + 0.25, 5.2, 0), base=True)
    return m

def pane_poly(w, sp, top, k): return [(-w / 2, 0), (w / 2, 0), (w / 2, sp)] + [(u * w / 2, sp + (top - sp) * float(gothic(u, k))) for u in np.linspace(0.96, -0.96, 17)] + [(-w / 2, sp)]
def leaf(m, S, w, sp, top, at, yaw, ajar=0.0):
    """A pair of tall doors."""
    m.push(at, (0, yaw, 0)); R = w / 2
    for s in (-1, 1):
        P = [(0, 0), (R, 0)] + [(u * R, sp + (top - sp) * float(gothic(u, S["k"]))) for u in np.linspace(0.98, 0.0, 8)]; P = [(p[0] * s, p[1]) for p in P]; m.push((s * R, 0, 0), (0, -s * ajar, 0)); P = [(p[0] - s * R, p[1]) for p in P]; m.prism(S["dark"], P, 0.14, bevel=0.03)
        for i in range(3): y = 0.75 + i * 1.05; m.box(S["wall"], (R * 0.70, 0.80, 0.05), (-s * R * 0.5, y, 0.085), bevel=0.02); m.tube(S["frame"], [(-s * R * 0.14, y - 0.42, 0.10), (-s * R * 0.86, y - 0.42, 0.10), (-s * R * 0.86, y + 0.42, 0.10), (-s * R * 0.14, y + 0.42, 0.10), (-s * R * 0.14, y - 0.42, 0.10)], 0.028, 5)
        m.lathe(S["frame"], [(0, 0.12), (0.06, 0.10), (0.05, 0.03), (0.10, 0.0)], (-s * (R - 0.16), 1.25, 0.09), (90, 0, 0), n=10); m.tube(S["frame"], [(-s * (R - 0.16) + math.sin(a) * 0.12, 1.12 + math.cos(a) * 0.12, 0.17) for a in np.linspace(0, TAU, 13)], 0.018, 5); m.pop()
    m.hit((w, top, 0.3), base=True); return m.pop()
def sunface(m, S, at, r, yaw=0):
    m.push(at, (0, yaw, 0)); m.lathe(S["frame"], [(0, r * 0.32), (r * 0.42, r * 0.24), (r * 0.62, 0)], rot=(90, 0, 0), n=18); q = [m.prism(S["frame"], [(-r * 0.10, 0), (r * 0.10, 0), (0, r * (0.62 if i % 2 else 0.42))], 0.05, (math.sin(i * TAU / 16) * r * 0.58, math.cos(i * TAU / 16) * r * 0.58, 0.02), (0, 0, -i * 22.5), 0.008) for i in range(16)]; return m.pop()
def figure(m, S, W, H, seed):
    """Somebody's portrait, under a rime of frost."""
    q = np.random.default_rng(seed * 7); x = -0.035; m.add("pic:court%d" % seed, [(x, -H / 2, -W / 2), (x, -H / 2, W / 2), (x, H / 2, W / 2), (x, H / 2, -W / 2)], [[0, 1, 2, 3]], tone=0.5, uv=np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float))
    for i in range(20): z, y = q.uniform(-1.15, 1.15), q.choice((-1, 1)) * q.uniform(1.25, 1.8); m.crystal("icewall:c8e4fa", q.uniform(0.15, 0.6), q.uniform(0.03, 0.09), (-0.05, y, z), (0, 0, 90 + q.uniform(-60, 60)), seed=i)

def hall_floor(S, seed=1, broken=0.0, rug=None):
    m = M(seed); hw, L = S["hw"] + 0.5, S["L"]; A, B = S["floor"]; s = 1.0; nx, nz = 6, int(L / 1.0); w = 2 * (hw - 1.6) / nx; d = L / nz; C, Z, T = [], [], []; r = np.random.default_rng(seed)
    out = lambda x, z: broken and math.sin(x * 0.9 + 1) + math.sin(z * 0.8 + seed) * 1.2 + r.uniform(-0.3, 0.3) > 0.9
    for i in range(nx):
        for j in range(nz):
            x, z = -hw + 1.6 + (i + 0.5) * w, -L / 2 + (j + 0.5) * d
            if out(x, z): continue
            (C if (i + j) % 2 else Z).append((x, -0.10 + r.uniform(-0.002, 0.002), z))
    for q, mt in ((C, A), (Z, B)):
        if q: boxes(m, mt, q, (w - 0.012, 0.2, d - 0.012), bevel=0.012, seed=seed)
    D = [(x - w / 2, 0.002, z - d / 2) for x, y, z in C if abs(x - w / 2) < hw - 1.8]
    if D: boxes(m, S["inlay"], D, (0.26, 0.012, 0.26), ry(45), 0, seed=seed)
    for sx in (-1, 1):
        m.box(S["inlay"], (0.10, 0.2, L), (sx * (hw - 1.55), -0.095, 0), bevel=0.01); E = [(sx * (hw - 0.75), -0.10, -L / 2 + (j + 0.5) * L / 4) for j in range(4)]; boxes(m, A, E, (1.48, 0.2, L / 4 - 0.012), bevel=0.012, seed=seed + 1)
    if rug: m.box(rug[0], (2.6, 0.03, L), (0, 0.012, 0), bevel=0.008); [m.box(rug[1], (0.14, 0.034, L), (sx * 1.12, 0.012, 0), bevel=0.004) for sx in (-1, 1)]; boxes(m, rug[1], [(0, 0.014, -L / 2 + (j + 0.5) * L / 4) for j in range(4)], (0.5, 0.034, 0.5), ry(45), 0)
    if not broken: m.hit((hw * 2, 0.4, L), (0, -0.2, 0))
    else:
        for i in range(8):
            for j in range(8):
                x, z = -hw + (i + 0.5) * hw / 4, -L / 2 + (j + 0.5) * L / 8
                if not (math.sin(x * 0.9 + 1) + math.sin(z * 0.8 + seed) * 1.2 > 0.95) or abs(x) > hw - 1.6: m.hit((hw / 4, 0.4, L / 8), (x, -0.2, z))
    return m

def hall_end(S, kind="door", seed=1):
    """Closes a hall. Faces +z; stands at z = 0."""
    m = M(seed); hw, sp, H = S["hw"], S["sp"], S["H"]; T = dict(S); top = lambda z: sp + (H - sp) * float(gothic(z / hw, S["k"])) + 0.2; m.push((0, 0, 0), (0, 90, 0)); dw, ds, dh = (4.4, 4.0, 6.6) if S["k"] else (4.0, 3.6, 5.6); hole = Hole(dw, 0, ds, dh, S["k"]) if kind != "shut" else None; wallface(m, S, hw * 2, top, hole, 0.0, 0.7, 24)
    if hole: m.tube(S["trim"], [(-0.05, ds + (dh - ds) * gothic(u, S["k"]), u * dw / 2) for u in np.linspace(-1, 1, 17)], 0.22, 8, caps=False); [m.tube(S["trim"], [(-0.05, 0, s * dw / 2), (-0.05, ds, s * dw / 2)], 0.22, 8, caps=False) for s in (-1, 1)]
    if kind == "door": leaf(m, S, dw, ds, dh, (0.4, 0, 0), -90)
    y = (H + dh) / 2 + 0.2 if hole else H * 0.62; R = min(H - y - 0.7, hw * 0.55) if hole else hw * 0.42
    if R > 0.7:
        g = S["glow"] % S["lit"]; a = np.linspace(0, TAU, 25); P = [(-0.06, y + math.cos(b) * R, math.sin(b) * R) for b in a]; m.push((-0.04, y, 0), (0, 0, 90)); m.lathe(g, [(0, 0.03), (R, 0.0)], n=24); m.pop(); m.tube(S["trim"], P, 0.16, 7, caps=False); m.tube(S["trim"], [(-0.08, y + math.cos(b) * R * 0.35, math.sin(b) * R * 0.35) for b in a], 0.08, 6, caps=False)
        for i in range(12): b = i * TAU / 12; m.tube(S["trim"], [(-0.08, y + math.cos(b) * R * 0.35, math.sin(b) * R * 0.35), (-0.08, y + math.cos(b) * R, math.sin(b) * R)], 0.05, 5, caps=False); m.tube(S["lead"], [(-0.08, y + math.cos(b + c) * R * 0.74, math.sin(b + c) * R * 0.74) for c in np.linspace(0, TAU / 12, 4)], 0.035, 5, caps=False)
    moulding(m, S["trim"], 0, 0.12, hw * 2, 0.24, 0.2) if not hole else None
    if hole: [m.hit((0.7, H, hw - dw / 2), (0.35, 0, s * (hw + dw / 2) / 2), base=True) for s in (-1, 1)]; m.hit((0.7, H - dh, dw), (0.35, dh, 0), base=True)
    else: m.hit((0.7, H, hw * 2), (0.35, 0, 0), base=True)
    m.pop(); [pier(m, S, s * hw, 0.0) for s in (-1, 1)]; return m

def rotunda(S, R, n, H, doors, seed=1, roof=True, floor=True, kinds=None, spring=None, views=()):
    """A round hall of n bays under a ribbed dome. doors: indices of open bays; bay 0 faces +z."""
    m = M(seed); a = TAU / n; ch = 2 * R * math.sin(a / 2); ap = R * math.cos(a / 2); sp = spring or S["sp"]; T = dict(S, hw=ap, L=ch, sp=sp); r = np.random.default_rng(seed)
    for i in range(n):
        b = i * a; k = "door" if i in doors else "view" if i in views else (kinds[i % len(kinds)] if kinds else "window"); m.push((0, 0, 0), (0, math.degrees(b) - 90, 0)); w = ch - 2.0; hole = Hole(w, 1.6, sp - w * 0.2, sp + w * 0.42, S["k"]) if k == "window" else Hole(min(4.4, w), 0, 4.2, 6.4, S["k"]) if k == "door" else Hole(w + 0.6, 1.0, sp - w * 0.35, sp + w * 0.25, S["k"]) if k == "view" else Hole(w, 0.55, sp - w * 0.4, sp + w * 0.2, S["k"]) if k == "mirror" else None; wallface(m, S, ch, lambda z: sp + 1.6, hole, ap, 0.6, 14)
        if hole: m.tube(S["trim"], [(ap - 0.05, hole.sp + (hole.hi - hole.sp) * gothic(u, S["k"]), u * hole.w / 2) for u in np.linspace(-1, 1, 15)], 0.15, 7, caps=False); [m.tube(S["trim"], [(ap - 0.05, hole.lo, s * hole.w / 2), (ap - 0.05, hole.sp, s * hole.w / 2)], 0.15, 7, caps=False) for s in (-1, 1)]
        if k == "window": pane(m, S, w, hole.sp - 1.6, hole.hi - 1.6, (ap + 0.45, 1.6, 0), -90)
        if k == "mirror": m.push((ap + 0.1, 0.55, 0), (0, -90, 0)); m.prism(MIRROR, pane_poly(w, hole.sp - 0.55, hole.hi - 0.55, S["k"]), 0.02, bevel=0.002); [m.box(S["frame"], (0.07, hole.sp - 0.55, 0.06), ((q / 3 - 0.5) * w, (hole.sp - 0.55) / 2, 0.03), bevel=0.015) for q in (1, 2)]; m.pop()
        if k != "door": moulding(m, S["trim"], ap, 0.12, ch, 0.24, 0.2); m.hit((0.6, sp + 2, ch), (ap + 0.3, 0, 0), base=True)
        moulding(m, S["trim"], ap, sp + 1.5, ch, 0.3, 0.35); m.pop(); c = b + a / 2; pier(m, S, math.sin(c) * (R - 0.3), math.cos(c) * (R - 0.3), sp + 1.4, 0.5)
    t = np.linspace(0, 1, 14); prof = lambda q: (R * (1 - q) + 2.2 * q, sp + 1.6 + (H - sp - 1.6) * np.sqrt(np.maximum(1 - (1 - q) ** 2, 0)))
    if roof: m.sheet(S["web"], lambda u, v: np.stack([np.sin(u * TAU) * prof(v)[0], prof(v)[1], np.cos(u * TAU) * prof(v)[0]], -1), n * 4, 12, 0, 0.55, edge=0)
    for i in range(n): c = (i + 0.5) * a; x, y = prof(t); m.tube(S["rib"], np.stack([np.sin(c) * (x - 0.1), y - 0.05, np.cos(c) * (x - 0.1)], 1), [0.26, 0.16], 7, caps=False)
    for q in (0.33, 0.62, 1.0): x, y = prof(np.array(q)); m.tube(S["rib"], [(math.sin(c) * (x - 0.1), y - 0.05, math.cos(c) * (x - 0.1)) for c in np.linspace(0, TAU, n * 3 + 1)], 0.13, 6, caps=False)
    if floor:
        A, B = S["floor"]; rings = np.linspace(0, R + 0.4, 9)
        for i in range(8):
            q = max(6, n * (1 if i < 2 else 2)); r0, r1 = rings[i], rings[i + 1]
            for j in range(q): a0, a1 = j * TAU / q, (j + 1) * TAU / q; am = np.linspace(a0, a1, 4); P = [(math.sin(x) * (r0 + 0.008), 0, math.cos(x) * (r0 + 0.008)) for x in am] + [(math.sin(x) * (r1 - 0.008), 0, math.cos(x) * (r1 - 0.008)) for x in am]; m.add(A if (i + j) % 2 else B, P, [[k, k + 4, k + 5, k + 1] for k in range(3)], tone=r.uniform(0.35, 0.65), edge=0.1)
        for i in (1, 3, 6, 8): m.tube(S["inlay"], [(math.sin(c) * rings[i], -0.02, math.cos(c) * rings[i]) for c in np.linspace(0, TAU, 49)], 0.05, 5, caps=False)
        for i in range(8): c = i * TAU / 8; m.prism(S["inlay"], [(-0.55, 0), (0.55, 0), (0, rings[3 if i % 2 else 5])], 0.02, (0, 0.0, 0), aim((math.sin(c), 0, math.cos(c)), (0, 1, 0)), 0.004) if False else m.add(S["inlay"], [(math.sin(c + q) * d, 0.006, math.cos(c + q) * d) for q, d in ((0, 0.2), (0.24, rings[2] * 0.8), (0, rings[5] if i % 2 == 0 else rings[4]), (-0.24, rings[2] * 0.8))], [[0, 1, 2, 3]], tone=0.6)
        m.hit((R * 2.2, 0.4, R * 2.2), (0, -0.2, 0))
    return m

# ---------------------------------------------------------------- ice palace
@model
def hall__ice_window(): return hall_side("window", ICE, 1)
@model
def hall__ice_portrait(): return hall_side("portrait", ICE, 1)
@model
def hall__ice_portrait2(): return hall_side("portrait", ICE, 2)
@model
def hall__ice_portrait3(): return hall_side("portrait", ICE, 3)
@model
def hall__ice_portrait4(): return hall_side("portrait", ICE, 4)
@model
def hall__ice_ruin(): return hall_side("ruin", ICE, 4)
@model
def hall__ice_side_door(): return hall_side("door", ICE, 5)
@model
def hall__ice_gap(): return hall_side("gap", ICE, 6)
@model
def hall__sun_gap(): return hall_side("gap", SUN, 6)
@model
def great__dawn_door():
    """The door King Orrin has looked at for three hundred years. Forty-one panels. Two leaves that swing, on hinges of their own."""
    S = dict(ICE); w, sp, top = 5.2, 5.0, 8.6; F = M(31); P = pane_poly(w, sp, top, S["k"]); g = "gold:e8c87a:rough=0.25"
    for r, q, d in ((0.34, 1.08, 0.0), (0.16, 1.0, 0.28), (0.10, 1.17, 0.22)): F.tube(S["trim"] if r > 0.12 else S["frame"], [(x * q, y * (1 + (q - 1) * 0.6), d) for x, y in P[1:] + P[:1]], r, 8)
    F.prism("glow:ffd9a0:glow=4", [(x * 0.98, y * 0.99) for x, y in P], 0.03, (0, 0, -0.55), bevel=0.004); [pier(F, S, s * (w / 2 + 0.85), 0.05, sp + 1.2, 0.36) for s in (-1, 1)]; sunface(F, dict(S, frame=g), (0, top + 0.55, 0.32), 0.55); [F.hit((0.8, top, 0.9), (s * (w / 2 + 0.6), 0, 0), base=True) for s in (-1, 1)]; F.hit((w, top, 0.3), (0, 0, -0.5), base=True); out = {"dawn_door": F}; ex = {}; n = 0
    for s, nm in ((-1, "leaf_l"), (1, "leaf_r")):
        m = M(33 + s); R = w / 2; hx = s * R; Q = [(u * R, sp + (top - sp) * float(gothic(u, S["k"]))) for u in np.linspace(1.0, 0.0, 10)]; O = [(0.012, 0), (R, 0)] + Q[:-1] + [(0.012, Q[-1][1])]; m.prism("ice:3a5f9a:bumpy=0.25,rough=0.2", [(x * s - hx, y) for x, y in O], 0.18, bevel=0.03)
        for i in range(7):
            for j in range(3):
                x, y = 0.45 + j * 0.80, 0.55 + i * 1.12
                if x + 0.3 > R or y + 0.4 > sp + (top - sp) * float(gothic((x + 0.32) / R, S["k"])): continue
                n += 1; m.box("ice:86b4e4:bumpy=0.25,rough=0.15", (0.58, 0.88, 0.06), (x * s - hx, y, 0.10), bevel=0.05); m.tube(S["frame"], [(x * s - hx + a * 0.34, y + b * 0.49, 0.10) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], 0.022, 5); m.lathe(S["frame"], [(0, 0.05), (0.07, 0.03), (0.10, 0)], (x * s - hx, y, 0.13), (90, 0, 0), n=6)
        m.tube(g, [(s * 0.20 - hx + math.sin(a) * 0.16, 2.35 + math.cos(a) * 0.16, 0.22) for a in np.linspace(0, TAU, 15)], 0.028, 6); m.lathe(g, [(0, 0.10), (0.06, 0.07), (0.08, 0)], (s * 0.20 - hx, 2.52, 0.10), (90, 0, 0), n=10); m.box("glow:ffe0b0:glow=3", (0.02, sp + 1.5, 0.12), (s * 0.006 - hx, (sp + 1.5) / 2 + 0.3, 0), bevel=0.0); out[nm] = m; ex[nm] = (hx, 0, 0)
    out["__extras"] = ex; return out
@model
def hall__ice_floor(): return hall_floor(ICE, 1, rug=("velvet:1e3a6e", "silver:c8d4e4"))
@model
def hall__ice_floor_bare(): return hall_floor(ICE, 2)
@model
def hall__ice_floor_broken(): return hall_floor(ICE, 3, 1.0)
@model
def hall__ice_end(): return hall_end(ICE, "arch", 1)
@model
def hall__ice_end_shut(): return hall_end(ICE, "door", 1)
def candelabrum(m, at, S, n=5, h=0.55, flame="7cc8ff"):
    m.push(at); m.lathe(S["frame"], [(0.12, 0), (0.12, 0.02), (0.03, 0.05), (0.025, h * 0.5), (0.04, h * 0.55), (0.02, h * 0.6), (0.02, h)], n=10)
    for i in range(n):
        a = i * TAU / n; c, s = (math.cos(a), math.sin(a)) if i else (0, 0); d = 0.0 if i == 0 else 0.22; y = h if i == 0 else h * 0.82
        if i: m.tube(S["frame"], [(0, h * 0.55, 0), (c * d * 0.7, h * 0.5, s * d * 0.7), (c * d, y, s * d)], 0.012, 5)
        m.lathe("bone:f0ead8", [(0.018, y), (0.018, y + 0.14), (0, y + 0.145)], (c * d, 0, s * d), n=7); m.lathe("glow:%s:glow=4,pulse=0.2" % flame, [(0, y + 0.15), (0.012, y + 0.175), (0, y + 0.23)], (c * d, 0, s * d), n=6)
    return m.pop()
def chair(m, at, yaw, S, k=1.0, back=1.25):
    m.push(at, (0, yaw, 0), k); [m.box(S["frame"], (0.05, 0.46 if z > 0 else back, 0.05), (x, 0, z), bevel=0.012, base=True) for x in (-0.22, 0.22) for z in (-0.22, 0.22)]; m.box(S["cush"], (0.48, 0.09, 0.48), (0, 0.48, 0), bevel=0.035); m.box(S["cush"], (0.36, back - 0.72, 0.05), (0, 0.58 + (back - 0.62) / 2, -0.21), bevel=0.02); m.box(S["frame"], (0.52, 0.07, 0.07), (0, back, -0.22), bevel=0.02); m.lathe(S["frame"], [(0, 0.16), (0.04, 0.09), (0.09, 0)], (0, back + 0.03, -0.22), n=8); return m.pop()
def feast(m, W, L, S, seed, frost):
    """Plates, glasses, pies and fruit down a long table whose top is y = 0."""
    r = np.random.default_rng(seed); n = int(L / 0.8)
    for i in range(n):
        for s in (-1, 1): z = -L / 2 + (i + 0.5) * L / n; m.lathe(S["frame"], [(0, 0.012), (0.10, 0.012), (0.13, 0.028), (0.128, 0.032), (0.09, 0.018)], (s * (W / 2 - 0.24), 0, z), n=12); m.lathe("crystal:cfe4f8" if frost else "gold:e0b050", [(0.035, 0), (0.008, 0.02), (0.008, 0.08), (0.035, 0.11), (0.04, 0.18)], (s * (W / 2 - 0.46), 0, z + 0.14), n=8)
    for i in range(int(L / 0.62)):
        z = -L / 2 + (i + 0.5) * 0.62; k = r.integers(5); x = r.uniform(-0.12, 0.12)
        if k == 0: candelabrum(m, (x, 0, z), S, flame="7cc8ff" if frost else "ffc860")
        elif k == 1: m.lathe("bone:c8965a", [(0.17, 0.0), (0.21, 0.07), (0.17, 0.10), (0.10, 0.13), (0, 0.14)], (x, 0.01, z), n=16); [m.box("bone:a87440", (0.03, 0.012, 0.30), (x, 0.125, z), (0, a, 0), 0.004) for a in (0, 60, 120)]
        elif k == 2:
            m.lathe(S["frame"], [(0.07, 0), (0.02, 0.04), (0.02, 0.12), (0.20, 0.19), (0.22, 0.20)], (x, 0, z), n=14)
            for j in range(12): a = r.random() * TAU; d = r.uniform(0, 0.14); m.rock(["leaf:b83a2a", "leaf:d8942a", "leaf:7a9a3a", "leaf:6a2a4a"][r.integers(4)] + ":sway=0", (0.085,) * 3, (x + math.cos(a) * d, 0.24 + (0.14 - d) * 0.5, z + math.sin(a) * d), seed=j, n=6, lump=0.05, facet=False)
        elif k == 3: m.rock("leather:a8683a", (0.42, 0.22, 0.28), (x, 0.12, z), seed=i, n=9, lump=0.2, facet=False); m.lathe(S["frame"], [(0, 0.01), (0.26, 0.01), (0.31, 0.04)], (x, 0, z), n=14); [m.tube("bone:e8dcc0", [(x + s * 0.16, 0.12, z), (x + s * 0.30, 0.20, z + 0.05)], [0.03, 0.02], 6) for s in (-1, 1)]
        else: m.lathe("glass:3a5a4a", [(0.05, 0), (0.055, 0.02), (0.055, 0.18), (0.02, 0.26), (0.02, 0.34), (0.026, 0.345)], (x, 0, z), n=10); m.box("bone:c89a5a", (0.34, 0.11, 0.13), (x + 0.02, 0.06, z + 0.2), (0, r.uniform(-20, 20), 0), 0.05)
    if frost:
        for i in range(int(L * 9)): m.crystal("icewall:c8e4fa", r.uniform(0.06, 0.24), r.uniform(0.015, 0.05), (r.uniform(-W / 2, W / 2), 0, r.uniform(-L / 2, L / 2)), (r.uniform(-30, 30), r.random() * 360, r.uniform(-30, 30)), seed=i)
    return m
def long_table(S, L, seed, frost):
    m = M(seed); W = 1.7; m.box(S["frame"], (W, 0.09, L), (0, 0.80, 0), bevel=0.025); m.box(S["cloth"], (0.95, 0.012, L + 0.02), (0, 0.852, 0), bevel=0.003); [m.sheet(S["cloth"], lambda u, v, s=s: np.stack([(u - 0.5) * 0.95, 0.855 - v * 0.42, s * (L / 2 + 0.012 + 0.02 * np.sin(u * 19) * v)], -1), 14, 4, 0.006, 0.5) for s in (-1, 1)]
    for z in np.linspace(-L / 2 + 0.6, L / 2 - 0.6, max(2, int(L / 2.6) + 1)): m.box(S["frame"], (W * 0.72, 0.10, 0.34), (0, 0.05, z), bevel=0.03); m.lathe(S["frame"], [(0.13, 0.1), (0.07, 0.2), (0.11, 0.38), (0.06, 0.55), (0.16, 0.76)], (0, 0, z), n=12)
    m.push((0, 0.858, 0)); feast(m, W, L, S, seed, frost); m.pop(); r = np.random.default_rng(seed); n = int(L / 0.8)
    for i in range(n):
        for s in (-1, 1): z = -L / 2 + (i + 0.5) * L / n; q = r.random(); chair(m, (s * (W / 2 + (0.22 if q < 0.7 else 0.7)), 0, z), -s * 90 + (0 if q < 0.7 else r.uniform(-40, 40)), S) if q < 0.92 else None
    if frost:
        for i in range(int(L * 5)): s = r.choice((-1, 1)); m.crystal("icewall:a8d0f4", r.uniform(0.15, 0.5), r.uniform(0.02, 0.045), (s * W / 2, 0.76, r.uniform(-L / 2, L / 2)), (180, r.random() * 360, r.uniform(-8, 8)), seed=i)
    m.hit((W, 0.9, L), base=True); return m
ICE.update(cush="velvet:2c4a86", cloth="linen:b8cce4"); SUN.update(cush="velvet:9a2f2a", cloth="linen:f6ead0")
@model
def hall__ice_table(): return long_table(ICE, 5.6, 3, True)
@model
def hall__chandelier_ice():
    """Hangs from the origin."""
    m = M(7); m.tube("silver:a8b8cc", [(0, 0, 0), (0, -3.0, 0)], 0.03, 5); r = np.random.default_rng(3)
    for R, y, n in ((1.45, -3.5, 14), (0.95, -2.9, 10), (0.45, -4.0, 7)):
        m.tube("silver:c8d4e4", [(math.sin(a) * R, y, math.cos(a) * R) for a in np.linspace(0, TAU, 29)], 0.045, 6, caps=False)
        for i in range(n):
            a = i * TAU / n; p = V3(math.sin(a) * R, y, math.cos(a) * R); m.crystal("icewall:b4dcff", r.uniform(0.5, 1.3), 0.06, p, (180, r.random() * 90, 0), seed=i); m.tube("silver:c8d4e4", curve([p, p * [1.08, 1, 1.08] + [0, 0.12, 0], p * [1.05, 1, 1.05] + [0, 0.26, 0]], 6), 0.018, 5); m.lathe("glow:8cd0ff:glow=5,pulse=0.15", [(0, 0), (0.03, 0.05), (0, 0.17)], p * [1.05, 1, 1.05] + [0, 0.27, 0], n=6)
            if i % 2 == 0: m.tube("silver:b8c8dc", [p, (0, -2.4, 0)], 0.012, 4)
    m.crystal("crystal:9cd4ff", 1.6, 0.16, (0, -3.6, 0), (180, 0, 0)); return m
def standard(S, h, flame, seed=1):
    """A tall standing lamp."""
    m = M(seed); [m.tube(S["frame"], curve([(0, 0.34, 0), (math.sin(a) * 0.2, 0.22, math.cos(a) * 0.2), (math.sin(a) * 0.34, 0.02, math.cos(a) * 0.34)], 6), [0.05, 0.03], 6) for a in np.arange(3) * TAU / 3]; m.lathe(S["frame"], [(0.05, 0.3), (0.08, 0.4), (0.04, 0.5), (0.032, h * 0.6), (0.06, h * 0.62), (0.03, h * 0.65), (0.03, h - 0.3), (0.10, h - 0.22), (0.17, h - 0.06), (0.19, h)], n=12)
    for i in range(6): a = i * TAU / 6; m.tube(S["frame"], curve([(math.sin(a) * 0.17, h - 0.04, math.cos(a) * 0.17), (math.sin(a) * 0.24, h + 0.18, math.cos(a) * 0.24), (math.sin(a) * 0.13, h + 0.40, math.cos(a) * 0.13)], 7), [0.02, 0.008], 5)
    m.lathe("glow:%s:glow=3.5,pulse=0.12" % flame, [(0, h - 0.02), (0.10, h + 0.05), (0.13, h + 0.16), (0.08, h + 0.32), (0, h + 0.50)], n=12); m.hit((0.4, h, 0.4), base=True); return m
@model
def hall__lamp_ice(): return standard(ICE, 2.1, "8cd0ff")
@model
def hall__lamp_sun(): return standard(SUN, 2.1, "ffd880")
@model
def hall__brazier():
    m = M(8); [m.tube("iron:3a3a42", curve([(math.sin(a) * 0.42, 0, math.cos(a) * 0.42), (math.sin(a) * 0.18, 0.5, math.cos(a) * 0.18), (math.sin(a) * 0.40, 0.98, math.cos(a) * 0.40)], 8), 0.035, 6) for a in np.arange(4) * TAU / 4]; m.lathe("iron:33333a", [(0, 0.80), (0.26, 0.84), (0.44, 1.02), (0.48, 1.08), (0.44, 1.08), (0.26, 0.92)], n=18); r = np.random.default_rng(2)
    for i in range(16): a = r.random() * TAU; d = r.uniform(0, 0.32); m.rock("stone:2a1c18:moss=0,glow=0.0" if i % 2 else "glow:ff7a2a:glow=2,pulse=0.3", (0.16, 0.12, 0.14), (math.cos(a) * d, 1.03, math.sin(a) * d), seed=i, n=4)
    m.hit((0.8, 1.1, 0.8), base=True); return m
@model
def hall__ice_rotunda(): return rotunda(ICE, 17.0, 12, 17.0, (0, 6), 2, spring=8.4)
@model
def hall__sickbed():
    """A child's bed, still made, under a canopy of frost."""
    m = M(9); W, L = 1.0, 1.75; f = "wood:c8b8a4:moss=0"; [m.box(f, (0.07, 1.95, 0.07), (x, 0, z), bevel=0.015, base=True) for x in (-W / 2, W / 2) for z in (-L / 2, L / 2)]; m.box(f, (W, 0.6, 0.05), (0, 0.72, -L / 2), bevel=0.015); m.box(f, (W, 0.35, 0.05), (0, 0.55, L / 2), bevel=0.015); m.box(f, (W, 0.14, L), (0, 0.36, 0), bevel=0.02); m.stone("linen:eef2f6", (W * 0.96, 0.22, L * 0.97), (0, 0.52, 0), None, 0.02, 5, round_=0.5); m.stone("linen:f6f8fa", (0.6, 0.16, 0.36), (0, 0.70, -L / 2 + 0.28), (8, 4, 0), 0.03, 5, round_=0.8)
    m.sheet("wool:5a7ab4", lambda u, v: np.stack([(u - 0.5) * (W + 0.12), 0.645 + 0.03 * np.sin(u * 9 + v * 5) - 0.22 * np.maximum(np.abs(u - 0.5) * 2 - 0.86, 0) * 7, -0.30 + v * (L / 2 + 0.32)], -1), 18, 14, 0.02, 0.5); m.sheet("wool:e8eef6", lambda u, v: np.stack([(u - 0.5) * (W + 0.10), 0.668 + 0.02 * np.sin(u * 9) - 0.22 * np.maximum(np.abs(u - 0.5) * 2 - 0.86, 0) * 7, -0.36 + v * 0.18], -1), 18, 3, 0.02, 0.6)
    for x in (-W / 2, W / 2): m.box(f, (0.05, 0.05, L), (x, 1.93, 0), bevel=0.012); m.cloth("silk:cfdcec:sway=0.1", 0.62, 1.55, (x, 1.93, -L / 2 + 0.34), (0, 90, 0), 4, 0.04, 0.25)
    m.sheet("silk:dce6f2:sway=0.05", lambda u, v: np.stack([(u - 0.5) * W, 1.95 + 0.0 * u - 0.10 * np.sin(u * math.pi) * np.sin(v * math.pi), (v - 0.5) * L], -1), 8, 10, 0.01); r = np.random.default_rng(1); [m.crystal("icewall:c8e4fa", r.uniform(0.1, 0.35), 0.03, (r.choice((-1, 1)) * W / 2, 1.92, r.uniform(-L / 2, L / 2)), (180, 0, 0), seed=i) for i in range(18)]
    m.rock("fur:a8825a", (0.16, 0.20, 0.13), (0.28, 0.82, -0.52), seed=2, n=7, lump=0.08, facet=False); m.rock("fur:a8825a", (0.13, 0.13, 0.12), (0.28, 0.96, -0.50), seed=3, n=7, lump=0.05, facet=False); [m.rock("fur:8a6844", (0.05,) * 3, (0.28 + s * 0.055, 1.02, -0.50), seed=4, n=5, facet=False) for s in (-1, 1)]
    m.hit((W, 0.75, L), base=True); return m
@model
def hall__watch_chair():
    m = M(10); chair(m, (0, 0, 0), 0, ICE, 1.15, 1.5); m.box("wool:3a5a94", (0.5, 0.05, 0.4), (0.02, 0.62, 0.04), (0, 8, 0), 0.02); r = np.random.default_rng(1); [m.crystal("icewall:c8e4fa", r.uniform(0.15, 0.7), 0.05, (r.uniform(-0.3, 0.3), 0, r.uniform(-0.3, 0.3)), (r.uniform(-14, 14), 0, r.uniform(-14, 14)), seed=i) for i in range(12)]; m.hit((0.6, 1.4, 0.6), base=True); return m
@model
def hall__statue_wait():
    """A guard of ice on a plinth, looking down the hall."""
    m = M(11); m.box(ICE["trim"], (1.1, 0.9, 1.1), (0, 0, 0), bevel=0.05, base=True); m.box(ICE["trim"], (1.3, 0.14, 1.3), (0, 0.9, 0), bevel=0.04); m.push((0, 0.97, 0)); b = "ice:7aa8dc:bumpy=0.3,rough=0.14"
    m.lathe(b, [(0.42, 0), (0.36, 0.35), (0.27, 0.95), (0.23, 1.12), (0.30, 1.35), (0.33, 1.55), (0.20, 1.72), (0.09, 1.78), (0.09, 1.86)], n=16, wob=0.05); m.rock(b, (0.24, 0.33, 0.27), (0, 2.02, 0.01), seed=1, n=9, lump=0.05, facet=False); m.lathe(b, [(0.15, 2.05), (0.16, 2.14), (0.05, 2.32), (0, 2.44)], n=12); [m.tube(b, curve([(s * 0.30, 1.56, 0), (s * 0.40, 1.28, 0.06), (s * 0.12, 1.06, 0.28)], 9), [0.10, 0.08, 0.06], 8) for s in (-1, 1)]; m.box(b, (0.10, 1.05, 0.03), (0, 0.55, 0.30), bevel=0.012); m.box(b, (0.36, 0.05, 0.06), (0, 1.07, 0.30), bevel=0.015); m.tube(b, [(0, 1.08, 0.30), (0, 1.30, 0.30)], 0.03, 6); m.sheet(b, lambda u, v: np.stack([(u - 0.5) * (0.66 + 0.5 * v), 1.62 - v * 1.6, -0.18 - 0.16 * v - 0.04 * np.sin(u * 14)], -1), 14, 8, 0.03); m.pop(); m.hit((1.1, 3.2, 1.1), base=True); return m
@model
def hall__icicles():
    """Hangs from the origin, four metres wide."""
    m = M(12); r = np.random.default_rng(4); [m.crystal("icewall:a8d4fa", r.uniform(0.4, 2.6), r.uniform(0.05, 0.16), (r.uniform(-2, 2), 0.1, r.uniform(-0.4, 0.4)), (180, r.random() * 360, r.uniform(-4, 4)), tip=0.8, seed=i) for i in range(26)]; return m
@model
def hall__shards():
    m = M(13); r = np.random.default_rng(5); [m.crystal("icewall:9cc8f4" if i % 3 else "ice:a8d0f4:rough=0.1", r.uniform(0.5, 2.6) * (1.3 - d), r.uniform(0.10, 0.30), (math.cos(a) * d * 1.6, -0.1, math.sin(a) * d * 1.6), (r.uniform(-28, 28), r.random() * 360, r.uniform(-28, 28)), seed=i) for i, (a, d) in enumerate(zip(r.random(18) * TAU, r.random(18)))]; m.hit((1.6, 1.8, 1.6), base=True); return m
@model
def hall__block():
    """A fallen block of the floor."""
    m = M(14); r = np.random.default_rng(6); boxes(m, list(ICE["floor"]), [(r.uniform(-1.3, 1.3), r.uniform(0.0, 0.5), r.uniform(-1.3, 1.3)) for _ in range(9)], [(r.uniform(0.7, 1.5), 0.2, r.uniform(0.7, 1.2)) for _ in range(9)], np.array([euler(r.uniform(-28, 28), r.random() * 360, r.uniform(-28, 28)) for _ in range(9)]), 0.02, jitter=0.12, seed=3); m.hit((2.0, 0.6, 2.0), base=True); return m

# ---------------------------------------------------------------- the palace of noon
@model
def hall__sun_mirror(): return hall_side("mirror", SUN, 1)
@model
def hall__sun_window(): return hall_side("window", SUN, 2)
@model
def hall__sun_side_door(): return hall_side("door", SUN, 3)
@model
def hall__sun_floor(): return hall_floor(SUN, 1)
@model
def hall__sun_end(): return hall_end(SUN, "arch", 1)
@model
def hall__sun_end_shut(): return hall_end(SUN, "door", 1)
@model
def hall__sun_court(): return rotunda(SUN, 18.0, 14, 15.0, (0,), 3, roof=False, kinds=("mirror",), spring=6.2, views=(5, 6, 7, 8, 9))
@model
def hall__sun_disc():
    """The noon that Halcyon stopped. Hangs from the origin."""
    m = M(15); m.lathe("glow:fff0b8:glow=6", [(0, 0.10), (1.6, 0.06), (1.9, 0), (1.6, -0.06), (0, -0.10)], (0, -3, 0), n=36); m.tube("gold:f0c050:rough=0.15", [(math.sin(a) * 2.2, -3, math.cos(a) * 2.2) for a in np.linspace(0, TAU, 49)], 0.12, 8, caps=False)
    for i in range(24): a = i * TAU / 24; l = 1.5 if i % 2 else 0.9; m.tube("gold:f0c050:rough=0.15", [(math.sin(a) * 2.25, -3, math.cos(a) * 2.25), (math.sin(a) * (2.25 + l), -3, math.cos(a) * (2.25 + l))], [0.11, 0.01], 6)
    [m.tube("gold:c8963a", [(math.sin(a) * 2.2, -2.9, math.cos(a) * 2.2), (0, 0, 0)], 0.02, 4) for a in np.arange(6) * TAU / 6]; return m
@model
def hall__chandelier_sun():
    m = M(16); m.tube("gold:c8963a", [(0, 0, 0), (0, -2.2, 0)], 0.03, 5); m.lathe("gold:e8b84a", [(0.04, -2.2), (0.16, -2.4), (0.06, -2.6), (0.20, -2.85), (0.05, -3.1), (0, -3.2)], n=14)
    for i in range(10):
        a = i * TAU / 10; c, s = math.sin(a), math.cos(a); m.tube("gold:e8b84a", curve([(c * 0.1, -2.75, s * 0.1), (c * 0.6, -3.0, s * 0.6), (c * 1.15, -2.7, s * 1.15), (c * 1.2, -2.5, s * 1.2)], 12), [0.03, 0.02], 6); m.lathe("gold:e8b84a", [(0.02, -2.5), (0.09, -2.46), (0.10, -2.44)], (c * 1.2, 0, s * 1.2), n=8); m.lathe("bone:fff4dc", [(0.022, -2.45), (0.022, -2.28), (0, -2.27)], (c * 1.2, 0, s * 1.2), n=6); m.lathe("glow:ffd870:glow=5,pulse=0.1", [(0, -2.26), (0.025, -2.2), (0, -2.08)], (c * 1.2, 0, s * 1.2), n=6)
        for k in range(4): m.crystal("crystal:fff0c8", 0.18, 0.025, (c * (0.35 + k * 0.22), -2.95 + abs(k - 1.5) * 0.08, s * (0.35 + k * 0.22)), (180, 0, 0), seed=k)
    return m
@model
def hall__broken_mirror():
    """A standing mirror, cracked across."""
    m = M(17); m.lathe(SUN["frame"], [(0.5, 0), (0.5, 0.06), (0.12, 0.16), (0.07, 0.3)], n=16); P = pane_poly(1.25, 1.9, 2.55, 0.0); m.push((0, 0.35, 0)); m.prism(MIRROR, P, 0.03, bevel=0.004); m.tube(SUN["frame"], [(x, y, 0) for x, y in P + [P[0]]], 0.075, 7); r = np.random.default_rng(4)
    for i in range(7): a = r.random() * TAU; m.tube("iron:2a2620", [(0.1, 1.3, 0.018), (0.1 + math.cos(a) * 0.35, 1.3 + math.sin(a) * 0.5, 0.018), (0.1 + math.cos(a + 0.2) * 0.56, 1.3 + math.sin(a + 0.2) * 0.9, 0.018)], 0.005, 3)
    sunface(m, SUN, (0, 2.62, 0.02), 0.3); m.pop(); m.hit((1.3, 2.9, 0.4), base=True); return m
@model
def hall__plinth_vase():
    m = M(18); m.box(SUN["wall"], (0.7, 1.0, 0.7), (0, 0, 0), bevel=0.04, base=True); m.box(SUN["trim"], (0.84, 0.10, 0.84), (0, 1.0, 0), bevel=0.03); m.lathe("gold:e8b84a", [(0.14, 1.06), (0.10, 1.14), (0.30, 1.42), (0.33, 1.6), (0.18, 1.82), (0.16, 1.9), (0.24, 1.98)], n=18); r = np.random.default_rng(3)
    for i in range(26): a = r.random() * TAU; l = r.uniform(0.5, 1.0); m.tube("leaf:c8a040", [(0, 1.9, 0), (math.cos(a) * l * 0.35, 1.9 + l * 0.7, math.sin(a) * l * 0.35), (math.cos(a) * l * 0.75, 1.9 + l * 0.8, math.sin(a) * l * 0.75)], [0.012, 0.006], 4); m.rock("leaf:f0d070:glow=0.2", (0.14, 0.08, 0.14), (math.cos(a) * l * 0.75, 1.92 + l * 0.8, math.sin(a) * l * 0.75), seed=i, n=4)
    m.hit((0.7, 1.9, 0.7), base=True); return m

# ---------------------------------------------------------------- the last banquet and the throne
@model
def hall__gold_tree():
    """A living column. Its crown holds up what is left of the roof."""
    m = M(19); r = np.random.default_rng(9); b = "gold:c8963a:bumpy=1.2,rough=0.45"
    for i in range(7): a = i * TAU / 7; m.tube(b, curve([(math.cos(a) * 1.5, -0.15, math.sin(a) * 1.5), (math.cos(a + 0.3) * 0.62, 0.5, math.sin(a + 0.3) * 0.62), (math.cos(a + 0.9) * 0.42, 3.2, math.sin(a + 0.9) * 0.42), (math.cos(a + 1.5) * 0.36, 6.5, math.sin(a + 1.5) * 0.36), (math.cos(a + 1.8) * 1.4, 9.0, math.sin(a + 1.8) * 1.4), (math.cos(a + 2.0) * 4.0, 11.2, math.sin(a + 2.0) * 4.0)], 26), [0.34, 0.30, 0.26, 0.24, 0.16, 0.05], 9, wob=0.12, seed=i)
    for i in range(26): a = r.random() * TAU; d = r.uniform(1.2, 3.6); p = V3(math.cos(a) * d, 8.6 + d * 0.62, math.sin(a) * d); q = V3(math.cos(a + r.uniform(-0.6, 0.6)) * (d + r.uniform(1, 2)), p[1] + r.uniform(0.6, 2.0), math.sin(a + r.uniform(-0.6, 0.6)) * (d + r.uniform(1, 2))); m.tube(b, [p, (p + q) / 2 + [0, 0.2, 0], q], [0.07, 0.02], 5)
    from great import leaves
    c = [(math.cos(a) * d, 9.8 + d * 0.42 + r.uniform(-0.5, 1.2), math.sin(a) * d) for a, d in zip(r.random(17) * TAU, r.uniform(0.8, 5.0, 17))]; leaves(m, "LeavesGold", "TwistedTree_3", [(V3(*q), r.uniform(0.42, 0.62)) for q in c], 5, 0.36); m.hit((1.1, 9, 1.1), base=True); return m
@model
def hall__throne():
    """Half cradle, half cage: the chair Ysmere has not left in three hundred years."""
    m = M(20); g = "gold:e0aa3c:rough=0.25"; r = np.random.default_rng(4); [m.lathe("stone:f0dcae:moss=0,rough=0.3", [(5.2 - i * 1.0, i * 0.26), (5.2 - i * 1.0, i * 0.26 + 0.26), (0, i * 0.26 + 0.26)], n=40) for i in range(4)]; [m.tube(SUN["inlay"], [(math.sin(a) * (5.15 - i), i * 0.26 + 0.26, math.cos(a) * (5.15 - i)) for a in np.linspace(0, TAU, 49)], 0.035, 5, caps=False) for i in range(4)]; m.push((0, 1.04, -0.6))
    m.box(g, (1.5, 0.5, 1.1), (0, 0, 0), bevel=0.06, base=True); m.box("velvet:8a2a24", (1.25, 0.16, 0.95), (0, 0.56, 0.05), bevel=0.07); m.prism(g, [(-0.72, 0), (0.72, 0), (0.82, 1.7), (0.46, 2.5), (0, 2.9), (-0.46, 2.5), (-0.82, 1.7)], 0.16, (0, 0.4, -0.52), (-6, 0, 0), 0.04); m.prism("velvet:8a2a24", [(-0.52, 0), (0.52, 0), (0.58, 1.3), (0.30, 1.95), (0, 2.2), (-0.30, 1.95), (-0.58, 1.3)], 0.06, (0, 0.62, -0.42), (-6, 0, 0), 0.03)
    for s in (-1, 1): m.tube(g, curve([(s * 0.70, 0.5, 0.52), (s * 0.80, 0.98, 0.5), (s * 0.78, 1.04, 0.1), (s * 0.74, 1.2, -0.5)], 14), [0.09, 0.08, 0.07], 8); m.lathe(g, [(0, 0.12), (0.10, 0.06), (0.12, -0.04), (0, -0.12)], (s * 0.80, 1.02, 0.55), n=12)
    for i in range(15): a = math.radians(-84 + i * 12); l = 2.3 + 0.9 * math.cos(a) + r.uniform(-0.15, 0.3); m.tube(g, curve([(math.sin(a) * 0.7, 1.9 + math.cos(a) * 0.6, -0.72), (math.sin(a) * (0.7 + l * 0.5), 1.9 + math.cos(a) * (0.6 + l * 0.5), -0.95), (math.sin(a) * (0.7 + l) + 0.15 * math.sin(i), 1.9 + math.cos(a) * (0.6 + l), -0.85)], 9), [0.07, 0.05, 0.012], 6); [m.add("gold:ffd066:rough=0.3,glow=0.15", V3(math.sin(a) * (0.7 + l * q), 1.9 + math.cos(a) * (0.6 + l * q), -0.9) + np.array([(0, 0, 0), (0.10, 0.10, 0.03), (0, 0.26, 0), (-0.10, 0.10, 0.03)]) @ euler(0, 0, -math.degrees(a) + s * 50).T, [[0, 1, 2, 3], [3, 2, 1, 0]]) for q in (0.45, 0.65, 0.85) for s in (-1, 1)]
    m.lathe("glow:ffe49a:glow=4", [(0, 0.02), (0.26, 0.05), (0.32, 0), (0, -0.02)], (0, 3.6, -0.62), (90, 0, 0), n=22); m.pop(); m.hit((9.4, 0.5, 9.4)); m.hit((7.2, 1.04, 7.2), base=True); m.hit((1.7, 2.2, 1.5), (0, 1.04, -0.6), base=True); return m
def season(name, cols, pic):
    def f():
        """One of the four windows. Faces +z, stands on the origin, ten metres tall."""
        m = M(21); S = dict(SUN, k=0.5); w, sp, top = 5.0, 6.4, 10.2; r = np.random.default_rng(len(name)); P = pane_poly(w, sp, top, 0.5); m.tube(S["trim"], [(x, y, 0) for x, y in P + [P[0]]], 0.28, 8); m.tube(S["trim"], [(x * 0.90, 0.25 + y * 0.95, 0.12) for x, y in P + [P[0]]], 0.09, 6); inside = lambda x, y: 0.05 < y < sp + (top - sp) * float(gothic(x / (w / 2), 0.5)) - 0.1 and abs(x) < w / 2 - 0.05
        # leaded picture: a mosaic of small panes coloured by a drawing
        n = 14; g = {}
        for i in range(n):
            for j in range(28):
                x0, x1, y0, y1 = [(-w / 2 + (i + a) * w / n) for a in (0, 1)] + [(j + a) * top / 28 for a in (0, 1)]; c = ((x0 + x1) / 2, (y0 + y1) / 2)
                if not inside(*c): continue
                col = pic(c[0] / (w / 2), c[1] / top, r); mt = "glow:%s:glow=%.1f" % (cols[col], r.choice((1.1, 1.5, 1.9))); jit = lambda x, y: (x + 0.07 * math.sin(x * 9 + y * 5), min(y + 0.06 * math.sin(x * 6 - y * 7), 99)); a, b, d, e = jit(x0, y0), jit(x1, y0), jit(x1, y1), jit(x0, y1); m.add(mt, [(*a, 0), (*b, 0), (*d, 0), (*e, 0)], [[0, 1, 2, 3]], tone=r.uniform(0.2, 0.9)); m.add("iron:2a2420", [(*a, 0.012), (*b, 0.012), (b[0], b[1] + 0.022, 0.012), (a[0], a[1] + 0.022, 0.012)], [[0, 1, 2, 3]]); m.add("iron:2a2420", [(*a, 0.012), (a[0] + 0.022, a[1], 0.012), (e[0] + 0.022, e[1], 0.012), (*e, 0.012)], [[0, 1, 2, 3]])
        for x in (-w / 6, w / 6): m.tube(S["trim"], [(x, 0, 0.05), (x, sp + (top - sp) * float(gothic(x / (w / 2), 0.5)), 0.05)], 0.07, 6)
        m.hit((w + 0.6, top, 0.6), base=True); return m
    f.__name__ = "hall__" + name; ALL["hall/" + name] = f; return f
def _winter(x, y, r):
    if y > 0.62 and math.hypot(x + 0.35, (y - 0.80) * 3) < 0.30: return 4
    if y < 0.20 + 0.05 * math.sin(x * 4): return 3
    if abs(x - 0.25) < 0.10 and y < 0.62 or (abs(x - 0.25) < (0.75 - y) * 1.6 and 0.45 < y < 0.75 and int(y * 30) % 3): return 2
    return 0 if (y + 0.1 * x) % 0.2 < 0.12 else 1
def _spring(x, y, r):
    for a, b, q in ((-0.4, 0.55, 0.22), (0.35, 0.70, 0.26), (0.0, 0.36, 0.20)):
        d = math.hypot(x - a, (y - b) * 3.2)
        if d < q * 0.35: return 4
        if d < q * 1.4: return 2
        if abs(x - a * (y / b)) < 0.08 and y < b: return 3
    return 0 if r.random() < 0.6 else 1
def _summer(x, y, r):
    d = math.hypot(x, (y - 0.62) * 3.0); a = math.atan2(x, (y - 0.62) * 3.0)
    if d < 0.36: return 4
    if d < 1.4 and int(a / TAU * 16 + 32) % 2: return 2
    return 3 if y < 0.18 else (0 if d < 1.7 else 1)
def _autumn(x, y, r):
    if abs(x) < 0.12 + 0.1 * max(0, 0.15 - y) * 6 and y < 0.5: return 3
    d = math.hypot(x, (y - 0.62) * 2.4)
    if d < 0.80: return r.choice((2, 4, 2, 5))
    return 0 if y > 0.2 else 1
season("window_winter", ["3a6ac8", "5a90e0", "c8dcf4", "e4f0fa", "f4fbff"], _winter); season("window_spring", ["8ad0a0", "a8dcc0", "f07ab0", "4a9a3a", "ffe070"], _spring); season("window_summer", ["ffb030", "e8782a", "ffd860", "c8903a", "fff4c0"], _summer); season("window_autumn", ["e8a850", "8a4a24", "e0601e", "6a3a20", "ffc040", "b82a1a"], _autumn)
@model
def hall__throne_wall():
    """One side of the great round room: gilded hedge and broken arcade. Faces +z, nine metres wide."""
    m = M(22); w = 9.4
    for s in (-1, 1): m.push((s * w / 4, 0, 0)); m.arch(SUN["wall"], w / 2 - 1.2, 4.4, 0.5, 0.8, pointed=0.0, n=9, key="gold:e8b84a", seed=2 + s); m.box(SUN["dark"], (w / 2 - 1.3, 6.4, 0.1), (0, 3.2, -0.3), bevel=0.01); sunface(m, SUN, (0, 4.6, -0.2), 0.5); m.pop()
    m.box(SUN["trim"], (w, 0.4, 1.1), (0, 7.2, 0), bevel=0.1); m.box(SUN["wall"], (w, 0.7, 0.8), (0, 7.7, 0), bevel=0.05); m.box(SUN["trim"], (w, 0.3, 1.2), (0, 0.15, 0), bevel=0.06); r = np.random.default_rng(3)
    from great import leaves
    c = [(r.uniform(-w / 2, w / 2), 8.2 + r.uniform(0, 1.0), r.uniform(-0.3, 0.3)) for _ in range(16)]; leaves(m, "LeavesGold", "TwistedTree_3", [(V3(*q), r.uniform(0.20, 0.32)) for q in c], 6, 0.5); [m.tube("wood:8a6a3a", curve([(x, 8.0, 0.5), (x + 0.3, 5.5, 0.55), (x - 0.2, 3.0, 0.5), (x + 0.1, 0.8, 0.6)], 14), [0.06, 0.02], 5) for x in (-3.9, 0.1, 4.0)]; m.hit((w, 8.2, 0.9), base=True); return m
@model
def hall__way_out():
    """A small door set in a great one."""
    m = M(25); g = "silver:c8d0dc"; m.prism("wood:5a4a42:moss=0", pane_poly(1.7, 1.9, 2.75, 0.62), 0.16, bevel=0.03); m.tube(g, [(x, y, 0.06) for x, y in pane_poly(1.7, 1.9, 2.75, 0.62)[1:] + [(-0.85, 0)]], 0.07, 6); [m.box(g, (1.5, 0.10, 0.04), (0, y, 0.09), bevel=0.015) for y in (0.5, 1.6)]; m.tube(g, [(0.5 + math.sin(a) * 0.10, 1.05 + math.cos(a) * 0.10, 0.13) for a in np.linspace(0, TAU, 13)], 0.016, 5); m.lathe("glow:ffd890:glow=2.5", [(0, -0.10), (0.06, -0.05), (0.07, 0.05), (0, 0.10)], (0, 3.05, 0.14), n=10); m.hit((1.8, 2.8, 0.3), base=True); return m
@model
def hall__day_bed():
    """A couch out of a nursery, carried up to the dais. Head towards -z."""
    m = M(24); g = "gold:e8b84a:rough=0.25"; W, L = 1.05, 2.1; [m.lathe(g, [(0.05, 0), (0.07, 0.05), (0.04, 0.14), (0.07, 0.24)], (x, 0, z), n=10) for x in (-W / 2 + 0.1, W / 2 - 0.1) for z in (-L / 2 + 0.12, L / 2 - 0.12)]; m.box(g, (W, 0.14, L), (0, 0.30, 0), bevel=0.04); m.stone("velvet:9a3a34", (W * 0.96, 0.20, L * 0.97), (0, 0.45, 0), None, 0.015, 5, round_=0.5); m.stone("linen:f4ead4", (0.66, 0.17, 0.40), (0, 0.61, -L / 2 + 0.32), (6, 0, 0), 0.03, 5, round_=0.8); m.prism(g, [(-W / 2, 0), (W / 2, 0), (W / 2, 0.5), (0.28, 0.72), (0, 0.80), (-0.28, 0.72), (-W / 2, 0.5)], 0.08, (0, 0.38, -L / 2 - 0.02), None, 0.02); sunface(m, SUN, (0, 0.92, -L / 2 + 0.03), 0.2); m.sheet("silk:e8c890:sway=0.05", lambda u, v: np.stack([(u - 0.5) * (W + 0.16), 0.565 + 0.02 * np.sin(u * 11 + v * 6) - 0.25 * np.maximum(np.abs(u - 0.5) * 2 - 0.82, 0) * 5, 0.25 + v * (L / 2 - 0.22)], -1), 16, 8, 0.02); m.hit((W, 0.6, L), base=True); return m
@model
def hall__sun_table(): return long_table(SUN, 5.6, 5, False)
@model
def hall__gold_floor():
    """The round floor before the throne."""
    m = M(23); S = SUN; R = 21.0; r = np.random.default_rng(2); A, B = S["floor"]; rings = np.linspace(0, R, 11)
    for i in range(10):
        q = 12 if i < 3 else 24 if i < 7 else 36
        for j in range(q): am = np.linspace(j * TAU / q, (j + 1) * TAU / q, 4); P = [(math.sin(x) * (rings[i] + 0.01), 0, math.cos(x) * (rings[i] + 0.01)) for x in am] + [(math.sin(x) * (rings[i + 1] - 0.01), 0, math.cos(x) * (rings[i + 1] - 0.01)) for x in am]; m.add(A if (i + j) % 2 else B, P, [[k, k + 4, k + 5, k + 1] for k in range(3)], tone=r.uniform(0.3, 0.7), edge=0.1)
    for i in (3, 7, 10): m.tube(S["inlay"], [(math.sin(c) * rings[i], -0.02, math.cos(c) * rings[i]) for c in np.linspace(0, TAU, 73)], 0.06, 5, caps=False)
    for i in range(12): c = i * TAU / 12; m.add(S["inlay"], [(math.sin(c + q) * d, 0.006, math.cos(c + q) * d) for q, d in ((0, 0.4), (0.13, 3.6), (0, 9.2 if i % 3 == 0 else 6.0), (-0.13, 3.6))], [[0, 1, 2, 3]], tone=0.6)
    m.hit((R * 2.1, 0.4, R * 2.1), (0, -0.2, 0)); return m

if __name__ == "__main__":
    t = 0
    for k, f in ALL.items():
        if len(sys.argv) > 1 and not any(a in k for a in sys.argv[1:]): continue
        m = f(); ex = m.pop("__extras", None) if isinstance(m, dict) else None
        for q in (m.values() if isinstance(m, dict) else [m]): q.ao_min = 0.35
        t += save(k, m, extras=ex)
    print("total", t)
