"""Garments cut with lib_garment. Each function adds one piece of clothing to a Piece."""
import bpy, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from lib_garment import *

ARM = {s: ("clavicle_" + s, "upperarm_" + s, "lowerarm_" + s, "hand_" + s) for s in "lr"}
LEG = {s: ("thigh_" + s, "calf_" + s, "foot_" + s) for s in "lr"}


def sgn(s): return 1 if s == "l" else -1


# ---------------------------------------------------------------- skeleton extras
def add_chains(rig, prefix, count, segs, parent, z0, z1, r0, r1, centre=(0, 0.0), arc=None, squash=0.82):
    """Hang bone chains in a ring (coat tails, skirts, cloaks). arc=(from,to) in theta limits them to a sector."""
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT"); eb = rig.data.edit_bones; names = []
    for k in range(count):
        a = TAU * k / count if arc is None else lerp(arc[0], arc[1], k / max(count - 1, 1))
        prev = eb[parent]
        for j in range(segs):
            f0, f1 = j / segs, (j + 1) / segs

            def p(f):
                r = lerp(r0, r1, f); return (centre[0] + math.sin(a) * r, centre[1] - math.cos(a) * r * squash, lerp(z0, z1, f))
            b = eb.new(f"{prefix}_{k}_{j}"); b.head, b.tail = p(f0), p(f1); b.parent = prev; b.use_connect = False; prev = b; names.append(b.name)
    bpy.ops.object.mode_set(mode="OBJECT")
    return names


def chain_weights(body, prefix, count, segs, z0, z1, root, arc=None, hold=0.12, follow=None):
    """Skinning for a ring of chains. follow=(bones, amount) lets cloth partly ride the legs."""
    ix = {b: i for i, b in enumerate(body.bones)}

    def fn(P, T, TH):
        W = np.zeros((len(P), len(body.bones)))
        f = np.clip((z0 - P[:, 2]) / (z0 - z1), 0, 1)
        if arc is None: x = np.mod(TH, TAU) / TAU * count
        else: x = np.clip((TH - arc[0]) / (arc[1] - arc[0]), 0, 1) * (count - 1)
        k0 = np.floor(x).astype(int); g = x - k0
        k1 = (k0 + 1) % count if arc is None else np.minimum(k0 + 1, count - 1); k0 = k0 % count
        g = g * g * (3 - 2 * g)
        hold_w = 1 - smooth(0.0, hold, f)
        y = np.clip(f * segs - 0.5, 0, segs - 1); j0 = np.floor(y).astype(int); h = y - j0; j1 = np.minimum(j0 + 1, segs - 1)
        for i in range(len(P)):
            W[i, ix[root]] += hold_w[i]; r = 1 - hold_w[i]
            for k, a in ((k0[i], 1 - g[i]), (k1[i], g[i])):
                for j, b in ((j0[i], 1 - h[i]), (j1[i], h[i])): W[i, ix[f"{prefix}_{k}_{j}"]] += r * a * b
        return W
    return fn


# ---------------------------------------------------------------- lofts
def torso_loft(b, z0=None, z1=None, m=60):
    p, s1, s3, n = b.head("pelvis"), b.head("spine_01"), b.head("spine_03"), b.head("neck_01")
    z0 = p[2] - 0.10 if z0 is None else z0; z1 = n[2] + 0.01 if z1 is None else z1
    pts = [(0, p[1] + 0.005, z0), (0, s1[1] - 0.01, s1[2]), (0, s3[1] - 0.015, s3[2]), (0, 0.02, lerp(s3[2], n[2], 0.55)), (0, n[1] + 0.02, z1)]
    return Loft(b, pts, SPINE, m=m, n=96, rmax=0.40, level=True, relax=3, dens=lambda u: 1 - (1 - u) ** 1.35)


def shoulder_loft(b, m=40, z0=1.18):
    """Torso plus upper arms, for capes, mantles and pauldron yokes."""
    n = b.head("neck_01"); s3 = b.head("spine_03")
    bones = SPINE + ("upperarm_l", "upperarm_r")
    return Loft(b, [(0, 0.0, z0), (0, 0.01, lerp(z0, n[2], 0.5)), (0, 0.012, n[2] - 0.05), (0, n[1] + 0.018, n[2] + 0.02)], bones, m=m, n=112, rmax=0.62, level=True, relax=6,
                dens=lambda u: 1 - (1 - u) ** 1.5)


def arm_loft(b, s, m=56):
    c, u, l, h = (b.head(x) for x in ARM[s]); d = unit(h - l)
    return Loft(b, [u - unit(l - u) * 0.02 + np.array([-0.012 * sgn(s), 0, 0.0]), lerp(u, l, 0.5), l, lerp(l, h, 0.5), h, h + d * 0.035], (f"upperarm_{s}", f"lowerarm_{s}", f"hand_{s}"),
                m=m, n=40, rmax=0.13, relax=3, skin_bones=ARM[s])


def leg_loft(b, s, m=64):
    t, c, f = (b.head(x) for x in LEG[s])
    return Loft(b, [t + np.array([0, 0, 0.03]), lerp(t, c, 0.5), c, lerp(c, f, 0.5), f], (f"thigh_{s}", f"calf_{s}", f"foot_{s}"), m=m, n=48, rmax=0.17, relax=3,
                skin_bones=(f"thigh_{s}", f"calf_{s}", "pelvis"))


def hips_loft(b, z0, z1, m=48, rmax=0.5):
    p = b.head("pelvis")
    return Loft(b, [(0, p[1], z0), (0, p[1] - 0.005, lerp(z0, z1, 0.5)), (0, p[1] - 0.01, z1)], ("pelvis", "spine_01", "thigh_l", "thigh_r", "calf_l", "calf_r"), m=m, n=96, rmax=rmax, level=True, relax=10)


def neck_loft(b, m=16):
    n, h = b.head("neck_01"), b.head("head")
    return Loft(b, [n + np.array([0, 0.03, -0.045]), n + np.array([0, 0.018, 0.02]), h + np.array([0, 0.012, 0.0])], ("neck_01", "spine_03", "head", "clavicle_l", "clavicle_r"), m=m, n=48, rmax=0.16, relax=4, level=True)


# ---------------------------------------------------------------- basic pieces
def sleeve(pc, L, mat, t0=0.0, t1=0.93, off=0.012, puff=0.0, wrinkle=0.0035, rim=None, rim_mat=None, seed=0, thick=0.003):
    def folds(T, TH):
        el = np.exp(-((T - 0.52) / 0.09) ** 2); wr = np.exp(-((T - 0.86) / 0.07) ** 2)
        return wrinkle * ((0.35 + el * 1.6 + wr * 1.2) * noise1(T * 34 + 1.8 * np.sin(TH + seed), seed) + 0.8 * noise1(TH * 1.9 + T * 7, seed + 3)) + puff * np.sin(np.clip((T - t0) / (t1 - t0), 0, 1) * math.pi) ** 1.5
    b = pc.body; near = b.bvh([x for x in b.bones if x.startswith(("spine", "clavicle", "upperarm", "neck"))], 0.3)
    worn = BVHTree.FromPolygons(np.vstack(pc.v).tolist(), pc.f) if pc.v and t0 < 0.1 else None; ax = unit(L.C[2] - L.C[0])

    def sew(P, T, TH):
        """The head of the sleeve is sewn in: its first centimetres come down to the shoulder and run on until they lie under the shirt, instead of standing open like a pipe."""
        P = P.copy(); K = 1 - smooth(t0, t0 + 0.085, T); go = np.full(P.shape[1], 0.012)
        for j in range(P.shape[1] if worn else 0):
            for d in np.arange(0.0, 0.095, 0.005):
                q, n, *_ = near.find_nearest(Vector(P[0, j] - ax * d))
                if q is not None and worn.ray_cast(q + n * 0.0015, n, 0.06)[0] is not None: go[j] = d + 0.014; break
        go = np.maximum(go, np.maximum(np.roll(go, 1), np.roll(go, -1))); go = (np.roll(go, 1) + 2 * go + np.roll(go, -1)) / 4
        for i, j in zip(*np.nonzero(K > 0.002)):
            q, n, *_ = near.find_nearest(Vector(P[i, j] - ax * go[j] * K[i, j] ** 1.4))
            if q is not None: P[i, j] = lerp(P[i, j], np.array(q + n * 0.001), K[i, j])
        return P
    return patch(pc, L, mat, t_lo=t0, t_hi=t1, off=off, nu=36, nv=52, folds=folds, rim=rim, rim_mat=rim_mat, thick=thick, shift=sew if t0 < 0.1 else None, bias=(lambda v: v ** 1.18) if t0 < 0.1 else None)


def cuff(pc, L, mat, t0=0.78, t1=0.955, flare=0.010, off=0.018, rim=0.010, rim_mat=None):
    return patch(pc, L, mat, t_lo=lambda s: t0 + 0.012 * math.cos(s * TAU), t_hi=t1, off=lambda T, TH: off + flare * smooth(t1, t0, T), nu=36, nv=8, rim=rim, rim_mat=rim_mat, thick=0.004)


def trouser(pc, L, mat, t0=0.0, t1=0.97, off=0.012, seed=1, bag=0.006):
    def folds(T, TH):
        k = np.exp(-((T - 0.5) / 0.08) ** 2); a = np.exp(-((T - 0.86) / 0.10) ** 2)
        return 0.004 * ((0.3 + 1.4 * k + 1.8 * a) * noise1(T * 30 + 1.5 * np.sin(TH + seed), seed) + 0.7 * noise1(TH * 2 + T * 6, seed + 5)) + bag * a
    return patch(pc, L, mat, t_lo=t0, t_hi=t1, off=off, nu=36, nv=44, folds=folds, inner=False)


def boot(pc, b, s, mat, L=None, top=0.62, off=0.017, cuff_mat=None, cuff_h=0.10, sole_mat="leather:1c1410", rim=None, rim_mat=None, toe=0.0, heel=0.022):
    """Shaft on the calf, a last-shaped foot and a real sole."""
    L = L or leg_loft(b, s); x = sgn(s)
    patch(pc, L, mat, t_lo=top, t_hi=1.0, off=lambda T, TH: off + 0.012 * smooth(top + 0.12, top, T) + 0.004 * np.exp(-((T - 0.93) / 0.03) ** 2), nu=36, nv=26,
          folds=lambda T, TH: 0.0045 * np.exp(-((T - 0.91) / 0.06) ** 2) * noise1(T * 60 + np.sin(TH) * 1.2, 4), rim=rim, rim_mat=rim_mat, thick=0.005)
    if cuff_mat:
        patch(pc, L, cuff_mat, t_lo=top - 0.012, t_hi=lambda s_: top + cuff_h * (1 + 0.14 * math.cos(s_ * TAU * 2)), off=lambda T, TH: off + 0.012 + 0.020 * smooth(top + cuff_h, top, T), nu=36, nv=9, thick=0.005, rim=0.008, rim_mat=rim_mat)
    an, ba = b.head("foot_" + s), b.head("ball_" + s); tip = b.tail("ball_" + s)
    hz, fw = 0.052, unit((ba - an) * [1, 1, 0])
    pts = [an * [1, 1, 0] + np.array([0, 0, hz]) - fw * 0.062, an * [1, 1, 0] + np.array([0, 0, hz + 0.006]), ba * [1, 1, 0] + np.array([0, 0, 0.042]), tip * [1, 1, 0] + np.array([0, 0, 0.034]) + fw * 0.012]
    F = Loft(b, pts, (f"foot_{s}", f"ball_{s}"), ref=(0, 0, 1), m=34, n=36, rmax=0.12, relax=3, thr=0.4, skin_bones=(f"foot_{s}", f"ball_{s}"))

    def shut(T, TH): return off * 0.9 - (F.sample(T, TH)[2] + off) * (smooth(0.93, 1.0, T) ** 2 * 0.92 + smooth(0.05, 0.0, T) ** 2 * 0.80) + toe * smooth(0.8, 1, T)

    def flat(P, T, TH):
        P = P.copy(); P[..., 2] = np.maximum(P[..., 2], heel * 0.75); return P
    patch(pc, F, mat, t_lo=0, t_hi=1, off=shut, nu=32, nv=30, inner=False, thick=0, shift=flat)
    # Sole: outline of the foot swept down to the floor.
    ts = np.linspace(0.02, 0.99, 26); lft = F.pos(ts, np.full(26, math.pi / 2), 0.0); rgt = F.pos(ts, np.full(26, -math.pi / 2), 0.0)
    cen = (lft + rgt) / 2; half = np.linalg.norm(lft - rgt, axis=1) / 2 + off + 0.004; side = unit(lft - rgt)
    half *= np.sqrt(np.clip(1 - ((ts - 0.5) / 0.53) ** 8, 0.05, 1))
    ring = np.vstack([cen + side * half[:, None], (cen - side * half[:, None])[::-1]]); m = len(ring)
    lay = []
    for z, g in ((heel + 0.012, 0.97), (heel + 0.009, 1.03), (0.002, 1.02), (0.0, 0.96)):
        q = ring.copy(); c = cen.mean(0); q = c + (q - c) * g; q[:, 2] = z; lay.append(q)
    V = np.vstack(lay); Fc = grid_faces(4, m, True) + [tuple(range(3 * m, 4 * m))]
    pc.add(V, Fc, V[:, :2], sole_mat, b.weights_at(V, (f"foot_{s}", f"ball_{s}")), 0, 0.4)
    return L


def glove(pc, b, s, mat, off=0.0035, fingers=True, cut=None):
    """Second skin over the hand. fingers=False leaves the fingers bare past the first joint."""
    hb = [x for x in b.bones if x.endswith("_" + s) and (x.startswith(("hand", "index", "middle", "ring", "pinky", "thumb")))]
    if not fingers: hb = [x for x in hb if x.startswith("hand") or "_01_" in x]
    m = b.region(hb + ["lowerarm_" + s], 0.55); h, l = b.head("hand_" + s), b.head("lowerarm_" + s); d = unit(h - l)
    m &= ((b.co - h) @ d > -0.075)
    fs = [p for p in b.polys if all(m[i] for i in p)]; ids = sorted({i for p in fs for i in p}); ix = {v: i for i, v in enumerate(ids)}
    N = np.zeros_like(b.co)
    for p in fs:
        q = b.co[list(p)]; n = np.cross(q[1] - q[0], q[2] - q[0])
        for i in p: N[i] += n
    N = unit(N[ids]); V = b.co[ids] + N * off
    pc.add(V, [tuple(ix[i] for i in p) for p in fs], np.stack([(V - h) @ d, V @ np.cross(d, [0, 0, 1.0])], 1), mat, b.W[ids], 0, 0.1)


def taut(P, D):
    """Distance from the middle to a band pulled tight round the points P, measured along the unit directions D."""
    q = sorted(map(tuple, P)); lo, up = [], []
    for run, seq in ((lo, q), (up, q[::-1])):
        for x in seq:
            while len(run) > 1 and (run[-1][0] - run[-2][0]) * (x[1] - run[-2][1]) - (run[-1][1] - run[-2][1]) * (x[0] - run[-2][0]) <= 0: run.pop()
            run.append(x)
    H = np.array(lo[:-1] + up[:-1]); E = np.roll(H, -1, 0) - H; out = np.zeros(len(D))
    for i, d in enumerate(D):
        den = d[0] * E[:, 1] - d[1] * E[:, 0]; ok = np.abs(den) > 1e-12; dn = np.where(ok, den, 1); r = (H[:, 0] * E[:, 1] - H[:, 1] * E[:, 0]) / dn; u = (H[:, 0] * d[1] - H[:, 1] * d[0]) / dn; k = ok & (r > 0) & (u > -1e-6) & (u < 1 + 1e-6); out[i] = r[k].max() if k.any() else np.hypot(*P[i])
    return out


def clear_of(pc, P, D, gap=0.014, reach=0.10, soft=3):
    """How far the points P of a new garment must move outwards along D to lie on top of everything this piece already wears. Evened out, so that it bulges instead of folding."""
    add = np.zeros(P.shape[:2])
    if not pc.v: return add
    worn = BVHTree.FromPolygons(np.vstack(pc.v).tolist(), pc.f)
    for i in range(P.shape[0]):
        for j in range(P.shape[1]):
            hit = worn.ray_cast(Vector(P[i, j] + D[i, j] * reach), Vector(-D[i, j]), reach + np.max(gap))
            if hit[0] is not None: add[i, j] = max(reach - hit[3] + (gap[i] if np.ndim(gap) else gap), 0)
    for _ in range(2): q = np.pad(add, 1, mode="edge"); add = np.max([q[1 + a:q.shape[0] - 1 + a, 1 + b:q.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)
    for _ in range(soft): q = np.pad(add, 1, mode="edge"); add = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] + 2 * add) / 6
    return add


def belt(pc, L, z, mat, width=0.045, off=0.02, buckle="iron:8a8378", tilt=0.0, bones=("pelvis", "spine_01"), thick=0.006):
    t = L.t_at_z(z); w = width / L.length; base = off; an = np.linspace(0, TAU, 145); C, D, R = L.sample(np.full(145, t), an); span = np.maximum(taut(D[:, :2] * R[:, None], D[:, :2]) - R, 0)

    def off(T, TH): return base + np.interp(np.mod(TH, TAU), an, span)   # leather is stretched over hollows, it does not follow them
    r = patch(pc, L, mat, t_lo=lambda s: t - w / 2 + tilt * math.sin(s * TAU) / L.length, t_hi=lambda s: t + w / 2 + tilt * math.sin(s * TAU) / L.length, off=off, nu=80, nv=4, thick=thick, bones=bones, rim=0.005)
    if buckle:
        c = L.pos(np.array([t]), np.array([0.0]), base + span[0] + thick + 0.004)[0]
        W = pc.body.weights_at([c], bones)
        h = width * 0.72; pts = [c + np.array([x * h, 0, y * h * 0.92]) for x, y in ((-1, -0.7), (-0.7, -1), (0.7, -1), (1, -0.7), (1, 0.7), (0.7, 1), (-0.7, 1), (-1, 0.7))]
        tube(pc, pts, 0.0055, buckle, np.repeat(W, 8, 0), n=8, closed=True, edge=0.9)
        tube(pc, [c + np.array([-h, -0.004, 0]), c + np.array([h * 0.95, -0.006, 0])], 0.004, buckle, np.repeat(W, 2, 0), n=6, edge=0.9)
    return r


def buttons(pc, L, pts, mat, r=0.009, off=0.02, bones=None):
    for t, th in pts:
        c = L.pos(np.array([t]), np.array([th]), off)[0]; _, d, _ = L.sample(np.array([t]), np.array([th])); W = pc.body.weights_at([c], bones or L.bones)
        lathe(pc, [(0.0001, 0.0045), (r * 0.55, 0.0042), (r * 0.9, 0.003), (r, 0.0), (r * 0.9, -0.004)], c, d[0], mat, np.repeat(W, 12 * 5, 0), n=12, ref=(0.1, 0.2, 1), edge=0.8)


def strap(pc, L, pts, mat, width=0.04, off=0.018, bones=None, n=60, buckle=None, thick=0.005):
    """A flat band through (z, theta) control points on a loft, for bandoliers and harnesses."""
    q, _ = spline([(L.t_at_z(z), th, 0) for z, th in pts], n); C = L.pos(q[:, 0], q[:, 1], off); _, D, _ = L.sample(q[:, 0], q[:, 1])
    T = unit(np.gradient(C, axis=0)); S = unit(np.cross(D, T)); W = pc.body.weights_at(C, bones or L.bones); seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    V, UV, Ws = [], [], []
    for a, h in ((-0.5, 0), (-0.46, 1), (0, 1.15), (0.46, 1), (0.5, 0)): V.append(C + S * a * width + D * h * thick); UV.append(np.stack([seg, np.full(n, a + 0.5)], 1)); Ws.append(W)
    V = np.array(V); F = grid_faces(5, n, False); c = np.cross(V[2, 1] - V[2, 0], V[3, 0] - V[2, 0])
    if np.dot(c, D[0]) < 0: F = [f[::-1] for f in F]
    pc.add(V.reshape(-1, 3), F, np.vstack(UV), mat, np.vstack(Ws), 0, 0.3)
    if buckle:
        i = int(n * 0.36); c = C[i] + D[i] * (thick + 0.003); h = width * 0.66
        tube(pc, [c + S[i] * h * x + T[i] * h * y for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.0045, buckle, np.repeat(W[i:i + 1], 4, 0), n=6, closed=True, edge=0.9)
    return C, D


def pouch(pc, c, d, size, mat, w, flap=None, stud="iron:8a8378"):
    d = unit(np.asarray(d) * [1, 1, 0]); up = np.array([0, 0, 1.0]); x = np.cross(up, d); A = np.array([x, d, up]); W = w if isinstance(w, str) else None
    box(pc, c, size, mat, W or np.repeat(w, 32, 0), axes=A, bevel=0.45, edge=0.35)
    fl = np.asarray(c) + d * size[1] * 0.35 + up * size[2] * 0.55; box(pc, fl, (size[0] * 1.07, size[1] * 0.86, size[2] * 0.5), flap or mat, W or np.repeat(w, 32, 0), axes=A, bevel=0.4, edge=0.5)
    ball(pc, fl + d * size[1] * 0.9 - up * size[2] * 0.22, size[0] * 0.16, stud, W or np.repeat(w, 9 * 16, 0), n=8, edge=0.9)


# ---------------------------------------------------------------- outerwear
def coat(pc, b, L, mat, lining, z_waist, z_neck, trim=None, off=0.020, vee=0.16, vee_w=0.55, seed=2, wrinkle=0.0035):
    """Fitted coat body with a V opening. Its skirt is made separately so it can swing."""
    tn, tw = L.t_at_z(z_neck), L.t_at_z(z_waist)

    def hi(s):
        th = abs(((s * TAU + math.pi) % TAU) - math.pi); return tn - (vee / L.length) * (1 - smooth(0.0, vee_w, th)) ** 1.0

    def folds(T, TH):
        w = np.exp(-((T - tw) / 0.10) ** 2)
        return wrinkle * ((0.4 + 1.6 * w) * noise1(T * 26 + 1.4 * np.sin(TH * 2 + seed), seed) + 0.9 * noise1(TH * 3.1 + T * 5, seed + 2))
    return patch(pc, L, mat, t_lo=tw - 0.02, t_hi=hi, off=off, nu=96, nv=40, folds=folds, rim=trim and 0.011, rim_mat=trim, thick=0.004)


def lapels(pc, L, mat, z0, z1, off=0.030, trim=None, w0=0.05, w1=0.52, notch=0.80):
    for x in (1, -1):
        def off_fn(T, TH): return off + 0.010 * np.sin(np.clip((np.abs(TH) - 0.05) / 0.5, 0, 1) * math.pi)
        a, c = L.t_at_z(z0), L.t_at_z(z1); n = 18; ts = np.linspace(0, 1, n)
        inner = np.array([0.02 + 0.34 * t ** 1.3 for t in ts]); width = np.array([w0 + w1 * math.sin(min(t / notch, 1) * math.pi / 2) ** 1.2 * (1 if t < notch else 1 - 0.45 * (t - notch) / (1 - notch)) for t in ts])
        k = 9; T = np.repeat(lerp(a, c, ts)[:, None], k, 1); TH = (inner[:, None] + width[:, None] * np.linspace(0, 1, k)[None]) * x
        P = L.pos(T, TH, off_fn(T, TH)); N = _normals_out(P, L, T, TH); W = pc.body.weights_at(P.reshape(-1, 3), L.bones)
        uv = np.stack([TH * 0.15, T * L.length], -1); fl = np.dot(np.cross(P[0, 1] - P[0, 0], P[1, 0] - P[0, 0]), N[0, 0]) < 0
        pc.add((P + N * 0.004).reshape(-1, 3), grid_faces(n, k, False, fl), uv.reshape(-1, 2), mat, W, 0, 0.1); pc.add(P.reshape(-1, 3), grid_faces(n, k, False, not fl), uv.reshape(-1, 2), mat, W)
        O = P + N * 0.004; Wg = W.reshape(n, k, -1); strip(pc, O[:, -1], unit(O[:, -3] - O[:, -1]), N[:, -1], 0.008, trim or mat, Wg[:, -1], 0.0, False); strip(pc, O[-1], unit(O[-3] - O[-1]), N[-1], 0.008, trim or mat, Wg[-1], 0.0, False)


def _normals_out(P, L, T, TH):
    N = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))); _, D, _ = L.sample(T, TH); return N if (N * D).sum() > 0 else -N


def collar(pc, b, mat, h=0.075, off=0.016, flare=0.030, gap=0.42, trim=None, L=None):
    L = L or neck_loft(b); z = b.head("neck_01")[2]; t0 = L.t_at_z(z - 0.028)

    def hi(s): return t0 + (h * (0.72 + 0.28 * math.sin(s * math.pi))) / L.length
    patch(pc, L, mat, th=(gap, TAU - gap), t_lo=t0, t_hi=hi, off=lambda T, TH: off + flare * np.clip((T - t0) * L.length / h, 0, 1) ** 1.4, nu=48, nv=10, thick=0.005, rim=0.009, rim_mat=trim or mat, bones=("neck_01", "spine_03", "clavicle_l", "clavicle_r"))


def skirt(pc, b, mat, z0, z1, prefix, count, segs, root="pelvis", gap=0.16, vent=0.0, flare=0.16, off=0.022, folds_n=9, fold_amp=0.012, trim=None, lining=None, arc=None, ragged=0.0, seed=5, nu=112, nv=30, trail=0.0, hold=0.12, z_top=None, thick=0.004, tier=False):
    """Coat tails, robes and tassets: hangs from the hips and is skinned to bone chains."""
    H = hips_loft(b, z1 if z1 > 0.06 else 0.06, z0 + 0.02); Wf = chain_weights(b, prefix, count, segs, z0, z1, root, arc, hold)
    top, bot = H.t_at_z(z0), H.t_at_z(z1)
    r_top = H.R[-1].copy()

    def off_fn(T, TH):
        f = np.clip((top - T) / (top - bot), 0, 1); _, _, r = H.sample(T, TH); k = np.mod(TH, TAU) / TAU * H.n; r0 = np.interp(k, np.arange(H.n + 1), np.r_[r_top, r_top[0]])
        want = r0 + off + flare * f ** 1.15 + trail * f ** 2 * (0.5 - 0.5 * np.cos(TH)) ** 2; o = np.maximum(want, r + off * 0.8) - r
        if tier and getattr(b, "under", None): o = o + np.maximum(short_by(b, H.pos(T, TH, o + fold(T, TH))) + 0.012, 0) * smooth(0.0, 0.25, f)
        return o

    def fold(T, TH):
        f = np.clip((top - T) / (top - bot), 0, 1); return fold_amp * f ** 0.8 * (np.sin(TH * folds_n + 0.9 * noise1(TH * 2.3, seed)) + 0.45 * noise1(TH * 7 + f * 1.5, seed + 1))

    def lo(s):
        d = ragged * (0.5 + 0.5 * float(noise1(s * 41, seed + 8))) * (1 if ragged else 0); return bot + d / H.length
    if prefix in ("skirt", "coat"):     # a cloak put on later is laid over this
        if arc is None and z1 < 0.25 and not hasattr(b, "robe"): b.robe = Wf, z0
        TH, Q = np.meshgrid(np.linspace(0, TAU, 97), np.linspace(top, bot, 40)); mine = H.pos(Q, TH, off_fn(Q, TH) + fold(Q, TH) + thick)
    else: mine = None
    spans = [(gap, TAU - gap)] if arc is None else [arc]
    if vent and arc is None: spans = [(gap, math.pi - vent), (math.pi + vent, TAU - gap)]
    for th in spans:
        n = int(nu * (th[1] - th[0]) / TAU) + 2
        patch(pc, H, mat, th=th, t_lo=lo, t_hi=top, off=off_fn, nu=n, nv=nv, folds=fold, thick=thick, rim=trim and 0.012, rim_mat=trim, weights=lambda P, T, TH: Wf(P, T, TH), sway=lambda T, TH: np.clip((top - T) / (top - bot), 0, 1), inner=False)
        if lining: patch(pc, H, lining, th=th, t_lo=lo, t_hi=top, off=lambda T, TH: off_fn(T, TH) - 0.003, nu=n, nv=nv, folds=fold, thick=-0.0002, weights=lambda P, T, TH: Wf(P, T, TH), sway=lambda T, TH: np.clip((top - T) / (top - bot), 0, 1), inner=False)
    if mine is not None: lay_down(b, mine)
    return H


def mantle(pc, b, mat, z0, L=None, off=0.030, trim=None, gap=0.0, scallop=0, dip=0.0, flare=0.02, folds_n=11, fold_amp=0.006, lining=None, seed=3, arm=0.92, z_top=None, ragged=0.0, thick=0.005, over=0.0):
    """Shoulder cape. Follows the upper arms almost fully, so that no sleeve comes through it when an arm is raised. over: extra room at the back for a cloak worn beneath it."""
    L = L or shoulder_loft(b, z0=z0 - 0.02); t0 = L.t_at_z(z0); t1 = L.t_at_z(z_top or b.head("neck_01")[2] - 0.012)

    def lo(s):
        th = s * TAU + gap; back = 0.5 - 0.5 * math.cos(th); d = -dip * back + (0.020 * abs(math.sin(th * scallop / 2)) if scallop else 0) + ragged * (0.5 + 0.5 * float(noise1(s * 47, seed))); return t0 + d / L.length

    def wf(P, T, TH):
        W = b.weights_at(P, SPINE + ("upperarm_l", "upperarm_r")); ix = b.bones.index; s3 = ix("spine_03")
        for s in "lr": u = ix("upperarm_" + s); mv = W[:, u] * (1 - arm); W[:, u] -= mv; W[:, s3] += mv
        return W

    def fo(T, TH): f = np.clip((t1 - T) / (t1 - t0), 0, 1); return fold_amp * f * np.sin(TH * folds_n + noise1(TH * 2, seed)) + flare * f ** 1.5
    def room(T, TH): x = np.clip((1.62 - np.abs(np.asarray(TH) - math.pi)) / 0.34, 0, 1); return over * x * x * (3 - 2 * x) * (0.28 + 0.72 * np.clip((t1 - T) / (t1 - t0), 0, 1))
    if over: base = off; off = lambda T, TH: base + room(T, TH); inn = lambda T, TH: base - 0.002 + room(T, TH)
    else: inn = off - 0.002
    rise = []

    def over_all(P, T, TH):
        _, D, _ = L.sample(T, TH)
        if not rise: rise.append(clear_of(pc, P, D, gap=0.020, reach=0.08) * smooth(1.50, 1.15, np.abs(np.mod(TH, TAU) - math.pi)))   # only at the back, where the cloak lies beneath; at the arms it would stand off like wings
        return P + D * rise[0][..., None]
    kw = dict(shift=over_all if b.__dict__.get("cloaked") else None, th=(gap, TAU - gap) if gap else (0, TAU), t_lo=lo, t_hi=t1, nu=112, nv=26, folds=fo, weights=wf, sway=lambda T, TH: 0.35 * np.clip((t1 - T) / (t1 - t0), 0, 1))
    patch(pc, L, mat, off=off, thick=thick, rim=trim and 0.011, rim_mat=trim, inner=lining is None, **kw)
    if lining: patch(pc, L, lining, off=inn, thick=-0.0002, inner=False, **kw)
    return L


def scarf(pc, b, mat, z=None, r=0.030, turns=2, tail=0.30, seed=1, off=0.012, side=1, dip=0.0):
    """Loose wraps round the neck with one hanging end."""
    L = neck_loft(b); n0 = b.head("neck_01")[2]; z = z or n0 + 0.012; m = 90
    th = np.linspace(0.5, 0.5 + TAU * turns, m); zz = z + 0.016 * np.sin(np.linspace(0, turns * TAU, m) + 1) + 0.016 * np.linspace(-1, 1, m) - dip * np.cos(th); T = np.array([L.t_at_z(q) for q in zz])
    P = L.pos(T, th, off + r * 0.55 + 0.006 * noise1(np.linspace(0, 9, m), seed)); P[:, 2] = zz
    tube(pc, P, r * (0.85 + 0.2 * noise1(np.linspace(0, 12, m), seed + 2)), mat, lambda V: b.weights_at(V, ("neck_01", "spine_03", "clavicle_l", "clavicle_r")), n=12, flat=0.62, up=(0, 0, 1.0), uvs=1.0)
    if tail:
        TL = torso_loft(b); a = 0.33 * side; zs = np.linspace(z - 0.005, z - tail, 22); t = np.array([TL.t_at_z(min(q, n0 - 0.01)) for q in zs]); C = TL.pos(t, a + 0.10 * np.sin(np.linspace(0, 2.5, 22)), 0.066 - 0.010 * np.linspace(0, 1, 22)); C[:, 2] = zs; C[:4, 1] -= np.linspace(0.02, 0, 4)
        wd = np.linspace(0.030, 0.052, 22); W = b.weights_at(C, SPINE); V, UV, Ws, F = [], [], [], None
        for u in np.linspace(-1, 1, 7): V.append(C + np.stack([u * wd, -0.010 * np.cos(u * 5 + np.linspace(0, 3, 22)), np.zeros(22)], 1)); UV.append(np.stack([np.full(22, u * 0.05), zs], 1)); Ws.append(W)
        V = np.array(V).reshape(-1, 3); F = grid_faces(7, 22, False); sw = np.tile(np.linspace(0, 1, 22), 7)
        pc.add(V, F, np.vstack(UV), mat, np.vstack(Ws), sw, 0); pc.add(V + [0, 0.004, 0], [f[::-1] for f in F], np.vstack(UV), mat, np.vstack(Ws), sw, 0)


def skull(b, below=0.075):
    """Centre and half extents of the head at hat height, measured from the body."""
    m = b.is_body & b.region(["head"]) & (b.co[:, 2] > b.height - below); P = b.co[m]; lo, hi = P.min(0), P.max(0)
    return (lo + hi) / 2, (hi - lo) / 2


def hat(pc, b, mat, band="cloth:2f5a5a", brim=0.215, crown=0.120, tilt=(4, 3), pinch=0.8, droop=0.022, wear=0.004, sit=0.066, pad=0.010):
    """Broad-brimmed felt hat, a little battered. Fitted to the measured skull."""
    sc, hf = skull(b, sit + 0.008); c = np.array([0, sc[1], b.height - sit]); rx = hf[0] + pad; ov = (hf[1] + pad * 1.2) / rx
    a, r = math.radians(tilt[0]), math.radians(tilt[1]); ax = unit([math.sin(r), math.sin(a), math.cos(a)]); crown = max(crown, sit + 0.030)

    def deform(V, R, Hh, A):
        V = V.copy(); k = smooth(rx * 1.05, brim, R); V += ax * (-droop * k * (0.35 - 0.65 * np.cos(2 * A)) + wear * k * noise1(A * 1.7, 2) * 2)[..., None]
        d = V - c; V[..., 1] = c[1] + d[..., 1] * lerp(ov, 1.08, k)
        up = smooth(0.45, 1.0, Hh / crown); fr = np.clip(np.cos(A), 0, 1); V += -ax * (pinch * 0.045 * up * np.clip(1 - R / rx, 0, 1) ** 0.8)[..., None]
        V[..., 0] -= d[..., 0] * pinch * 0.30 * up * fr ** 1.5; return V
    pr = [(0.0008, crown * 0.95), (rx * 0.35, crown * 0.97), (rx * 0.66, crown), (rx * 0.84, crown * 0.975), (rx * 0.93, crown * 0.90), (rx * 0.965, crown * 0.72), (rx * 0.99, crown * 0.45), (rx, crown * 0.25), (rx * 1.02, 0.012), (rx * 1.06, 0.002), (rx * 1.18, -0.002)]
    pr += [(r_, 0.0) for r_ in np.linspace(rx * 1.35, brim * 0.985, 9)] + [(brim, -0.003), (brim * 0.985, -0.0065)] + [(r_, -0.006) for r_ in np.linspace(brim * 0.95, rx * 1.12, 8)] + [(rx * 0.99, 0.01)]
    lathe(pc, pr, c, ax, mat, "head", n=64, deform=deform)
    lathe(pc, [(rx * 1.012, 0.006), (rx * 1.045, 0.010), (rx * 1.040, 0.034), (rx * 1.0, 0.037)], c, ax, band, "head", n=64, deform=deform, edge=0.3)
    b.__dict__["worn_hat"] = (c, ax, rx, ov, crown); return c, ax


def tuck(hair, b, garments=()):
    """Hair goes inside the hat, and what comes down on the shoulders goes inside the collar."""
    M = hair.matrix_world; I = M.inverted(); V = np.array([M @ v.co for v in hair.data.vertices]); n0 = V.copy()
    if b.__dict__.get("worn_hat"):
        c, ax, rx, ov, crown = b.worn_hat; d = V - c; H = d @ ax; R = d - H[:, None] * ax; r = np.hypot(R[:, 0], R[:, 1] / ov); lim = np.interp(H, [-0.034, -0.004, crown * .45, crown * .72, crown * .9, crown * 1.5], [rx + .06, rx - .009, rx * .97 - .009, rx * .93 - .009, rx * .80 - .009, rx * .6])
        k = np.where((r > lim) & (H > -0.034), lim / np.maximum(r, 1e-6), 1.0); H2 = np.where(H > 0, np.minimum(H, crown * .95 - .052), H); V = c + R * k[:, None] + H2[:, None] * ax
    if garments:
        vs, fs = [], []
        for ob in garments:
            o = len(vs); vs += [ob.matrix_world @ v.co for v in ob.data.vertices]; fs += [tuple(i + o for i in p.vertices) for p in ob.data.polygons if not ob.data.materials[p.material_index].name.startswith("skin")]
        bv = BVHTree.FromPolygons(vs, fs); zn = b.head("neck_01")[2] + 0.03; ctr = np.array([0, b.head("neck_01")[1], 0])
        for i in np.nonzero(V[:, 2] < zn)[0]:
            q = Vector(V[i]); hit = bv.find_nearest(q, 0.05)
            if hit[0] is None: continue
            out = Vector(((V[i] - ctr) * [1, 1, 0]).tolist()).normalized(); n = hit[1] if hit[1].dot(out) > 0 else -hit[1]; sd = (q - hit[0]).dot(n)
            if sd < 0.016: V[i] = np.array(hit[0] - n * 0.014)
    for v, p, q in zip(hair.data.vertices, V, n0):
        if abs(p - q).max() > 1e-6: v.co = I @ Vector(p)


def lay_down(b, P):
    """Remember a skirt already worn: its reach round the body by height and direction. P: rows from top to hem, columns once round."""
    ax = P[0, :-1, :2].mean(0); zs = np.linspace(P[:, :, 2].max(), P[-1, :, 2].min(), 48); ang = np.linspace(-math.pi, math.pi, 97); R = np.zeros((48, 97))
    for i, z in enumerate(zs):
        d = np.array([[np.interp(-z, -P[:, j, 2], P[:, j, a]) for a in (0, 1)] for j in range(P.shape[1] - 1)]) - ax; R[i] = np.interp(ang, np.arctan2(d[:, 1], d[:, 0]), np.linalg.norm(d, axis=1), period=TAU)
    b.__dict__.setdefault("under", []).append((ax, zs, R))


def short_by(b, Q):
    """How much farther out the points Q would have to be to touch what is already worn (negative: clear of it)."""
    best = np.full(Q.shape[:-1], -9.0)
    for ax, zs, R in getattr(b, "under", []):
        d = Q[..., :2] - ax; x = (zs[0] - Q[..., 2]) / (zs[0] - zs[-1]) * 47; y = (np.arctan2(d[..., 1], d[..., 0]) + math.pi) / TAU * 96; ok = (x > -0.5) & (x < 50); x = np.clip(x, 0, 46.999); y = np.clip(y, 0, 95.999); i, j = x.astype(int), y.astype(int); f, g = x - i, y - j
        r = (R[i, j] * (1 - g) + R[i, j + 1] * g) * (1 - f) + (R[i + 1, j] * (1 - g) + R[i + 1, j + 1] * g) * f; best = np.maximum(best, np.where(ok, r - np.linalg.norm(d, axis=-1), -9.0))
    return best


def cloak(pc, b, mat, prefix, count, segs, z1=0.30, arc=(1.75, TAU - 1.75), trim=None, lining=None, off=0.045, flare=0.13, ragged=0.03, fold_amp=0.02, folds_n=8, seed=9, z0=None):
    """Back cloak from the shoulders, skinned to its own chains."""
    n = b.head("neck_01"); z0 = z0 or n[2] - 0.02; L = shoulder_loft(b, z0=1.0); m, k = 44, 60; ths = np.linspace(arc[0], arc[1], k); zs = np.linspace(z0, z1, m); P = np.zeros((m, k, 3)); Wf = chain_weights(b, prefix, count, segs, z0 - 0.10, z1, "spine_03", arc, 0.10)
    f = (z0 - zs) / (z0 - z1)
    for i, z in enumerate(zs):
        t = L.t_at_z(max(z, 1.22)); C, D, r = L.sample(np.full(k, t), ths); rr = np.minimum(r, 0.26) + off + flare * f[i] ** 1.1 + fold_amp * min(f[i] * 1.6, 1) * (np.sin((ths - arc[0]) / (arc[1] - arc[0]) * TAU * folds_n / 2 + 0.6) + 0.4 * noise1(ths * 6, seed)); q = C + D * rr[:, None]; q[:, 2] = z; q = q + D * np.maximum(short_by(b, q) + 0.020, 0)[:, None]; q[:, 2] = z + (ragged * float(f[i] > 0.97) * noise1(ths * 17, seed)); P[i] = q
    out = np.stack([L.sample(np.full(k, L.t_at_z(max(z, 1.22))), ths)[1] for z in zs]); mid = np.clip((1.45 - np.abs(ths - math.pi)) / 0.35, 0, 1); P = P + out * (clear_of(pc, P, out, gap=0.012 + 0.028 * smooth(0.02, 0.22, f), reach=0.13) * mid)[..., None]; b.__dict__["cloaked"] = True
    N = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))); N = N if N[m // 2, k // 2, 1] > 0 else -N
    T, TH = np.meshgrid(f, ths, indexing="ij"); W = Wf(P.reshape(-1, 3), T.ravel(), TH.ravel())
    if hasattr(b, "robe"):              # over a floor-length robe the lower part of a cloak moves with the robe, or the robe would come through it
        w, zr = b.robe; F = P.reshape(-1, 3); g = np.clip((zr + 0.02 - F[:, 2]) / 0.26, 0, 1); g = (g * g * (3 - 2 * g))[:, None]; W = W * (1 - g) + w(F, T.ravel(), TH.ravel()) * g
    uv = np.stack([TH * 0.35, T * (z0 - z1)], -1).reshape(-1, 2); sw = T.ravel(); fl = np.dot(np.cross(P[0, 1] - P[0, 0], P[1, 0] - P[0, 0]), N[0, 0]) < 0
    pc.add((P + N * 0.004).reshape(-1, 3), grid_faces(m, k, False, fl), uv, mat, W, sw, 0); pc.add(P.reshape(-1, 3), grid_faces(m, k, False, not fl), uv, lining or mat, W, sw, 0)
    if trim:
        O, Wg = P + N * 0.004, W.reshape(m, k, -1)
        for e, i2, w, sws, nn in ((O[:, 0], O[:, 2], Wg[:, 0], f, N[:, 0]), (O[:, -1], O[:, -3], Wg[:, -1], f, N[:, -1]), (O[-1], O[-3], Wg[-1], np.ones(k), N[-1])): strip(pc, e, unit(i2 - e), nn, 0.014, trim, w, sws, False)


# ---------------------------------------------------------------- armour
def plate(pc, L, mat, th, z=None, t=None, off=0.024, bulge=0.012, ridge=0.0, trim="gold:c9a24a", rim=0.010, point=0.0, bones=None, nu=28, nv=20, thick=0.006, wave=0.0):
    """Shaped armour plate. point pulls the lower edge into a leaf tip."""
    t0, t1 = t if t else (L.t_at_z(z[0]), L.t_at_z(z[1])); d = t1 - t0; mid, hw = (th[0] + th[1]) / 2, (th[1] - th[0]) / 2

    def lo(s): x = abs(s - 0.5) * 2; return t0 + d * (point * x ** 1.3 + wave * abs(math.sin(s * math.pi * 3)))

    def of(T, TH): x = np.clip((TH - mid) / hw, -1, 1); y = np.clip((T - t0) / d, 0, 1); return off + bulge * (1 - x * x) * np.sin(np.clip(y, 0.02, 0.98) * math.pi) ** 0.6 + ridge * np.exp(-(x / 0.13) ** 2)
    return patch(pc, L, mat, th=th, t_lo=lo, t_hi=t1, off=of, nu=nu, nv=nv, thick=thick, rim=rim, rim_mat=trim, bones=bones)


def pauldron(pc, b, s, mat, trim="gold:c9a24a", r=0.105, layers=3, flare=0.03, spike=0.0, leaf=0.0, tilt=0.0):
    """Layered shoulder cap that follows the upper arm."""
    u, l = b.head("upperarm_" + s), b.head("lowerarm_" + s); d = unit(l - u); x = sgn(s); out = unit(np.array([x, 0, 0.55])); ix = b.bones.index; W0 = np.zeros((1, len(b.bones))); W0[0, ix("upperarm_" + s)] = 0.62; W0[0, ix("clavicle_" + s)] = 0.38
    for k in range(layers):
        c = u + d * (0.010 + 0.052 * k) + out * 0.012; rr = r * (1.0 - 0.075 * k) + (0.010 if k == 0 else 0); A = unit(out * (1 - 0.13 * k) - d * 0.22 + np.array([0, 0, 0.15])); n, m = 34, 12; U = unit(np.cross(A, [0, -1.0, 0])); V_ = np.cross(A, U); ph = np.linspace(0.02, 1.32 + 0.05 * k, m); th = np.linspace(0, TAU, n, endpoint=False)
        PH, TH = np.meshgrid(ph, th, indexing="ij"); dn = np.clip(np.cos(TH - math.atan2(d @ V_, d @ U)), -1, 1); PH = PH * (0.86 + 0.20 * np.clip(dn, 0, 1) + leaf * np.clip(dn, 0, 1) ** 6); R = rr * (1 + flare * (PH / 1.3) ** 4)
        P = c + (np.sin(PH) * np.cos(TH) * R)[..., None] * U + (np.sin(PH) * np.sin(TH) * R)[..., None] * V_ + (np.cos(PH) * R * 0.82)[..., None] * A; N = unit(np.cross(np.roll(P, -1, 1) - np.roll(P, 1, 1), np.gradient(P, axis=0))); N = N if (N * (P - c)).sum() > 0 else -N
        W = np.repeat(W0, m * n, 0); uv = np.stack([TH * rr, PH * rr], -1).reshape(-1, 2); fl = np.dot(np.cross(P[4, 1] - P[4, 0], P[5, 0] - P[4, 0]), N[4, 0]) < 0
        pc.add(P.reshape(-1, 3), grid_faces(m, n, True, fl), uv, mat, W, 0, np.repeat(smooth(0.8, 1, ph / ph[-1])[:, None], n, 1).ravel()); pc.add((P - N * 0.006).reshape(-1, 3), grid_faces(m, n, True, not fl), uv, mat, W, 0, 0); strip(pc, P[-1], unit(P[-3] - P[-1]), N[-1], 0.011, trim, W[:n], 0.0, True, lift=0.004)
        if spike and k == 0: tube(pc, [c + A * rr * 0.78, c + A * (rr * 0.8 + spike * 0.5) + np.array([x * spike * 0.10, 0, spike * 0.1]), c + A * (rr * 0.8 + spike) + np.array([x * spike * 0.1, 0, spike * 0.45])], [0.018, 0.011, 0.0012], trim, np.repeat(W0, 3, 0), n=8, edge=0.9)


def vambrace(pc, L, mat, trim="gold:c9a24a", t0=0.60, t1=0.93, off=0.016, ridge=0.006, point=0.06):
    def lo(s): return t0 - point * math.exp(-((s - 0.5) / 0.16) ** 2)
    patch(pc, L, mat, th=(math.pi / 2 - math.pi, math.pi / 2 + math.pi), t_lo=lo, t_hi=t1, off=lambda T, TH: off + ridge * np.exp(-((np.mod(TH - math.pi / 2 + math.pi, TAU) - math.pi) / 0.35) ** 2) + 0.012 * smooth(t0 + 0.12, t0, T), nu=36, nv=14, thick=0.005, rim=0.009, rim_mat=trim)


def greave(pc, L, mat, trim="gold:c9a24a", t0=0.55, t1=0.95, off=0.020, knee=True, point=0.05):
    patch(pc, L, mat, th=(-1.9, 1.9), t_lo=lambda s: t0 - point * math.exp(-((s - 0.5) / 0.16) ** 2), t_hi=lambda s: t1 - 0.02 * abs(s - 0.5) * 2, off=lambda T, TH: off + 0.007 * np.exp(-(TH / 0.22) ** 2) + 0.010 * smooth(t0 + 0.1, t0, T), nu=30, nv=20, thick=0.006, rim=0.009, rim_mat=trim)
    if knee: patch(pc, L, mat, th=(-1.15, 1.15), t_lo=lambda s: 0.435 + 0.030 * abs(s - 0.5) * 2, t_hi=lambda s: 0.565 - 0.030 * abs(s - 0.5) * 2, off=lambda T, TH: 0.022 + 0.026 * np.cos(np.clip(TH / 1.2, -1, 1) * math.pi / 2) * np.sin(np.clip((T - 0.43) / 0.14, 0, 1) * math.pi), nu=20, nv=12, thick=0.006, rim=0.008, rim_mat=trim)


def tassets(pc, b, mat, prefix, count, segs, z0, z1, trim="gold:c9a24a", n=6, off=0.034, gap=0.25, point=0.35, root="pelvis", flare=0.05, z_chain=None):
    """Hanging hip plates or leaf panels, skinned to the skirt chains."""
    H = hips_loft(b, z1, z0 + 0.02); Wf = chain_weights(b, prefix, count, segs, z0, z_chain or z1, root, None, 0.2); a, c = H.t_at_z(z0), H.t_at_z(z1); span = (TAU - 2 * gap) / n
    for k in range(n):
        th = (gap + span * k + 0.03, gap + span * (k + 1) - 0.03); patch(pc, H, mat, th=th, t_lo=lambda s: c + (a - c) * point * (abs(s - 0.5) * 2) ** 1.5, t_hi=a, off=lambda T, TH: off + flare * np.clip((a - T) / (a - c), 0, 1) + 0.010 * np.cos(np.clip((TH - (th[0] + th[1]) / 2) / span * math.pi, -1.5, 1.5)), nu=14, nv=14, thick=0.005, rim=0.009, rim_mat=trim, weights=lambda P, T, TH: Wf(P, T, TH), sway=lambda T, TH: 0.5 * np.clip((a - T) / (a - c), 0, 1))


# ---------------------------------------------------------------- props carried on the body
def lantern(pc, at, bone, scale=1.0, frame="iron:4a4038", glass="glow:ffb347", brass="bronze:9a6a34"):
    """Gravedigger's lantern: four posts, a cap, a ring and a live flame volume."""
    c = np.asarray(at, float); s = scale; up = np.array([0, 0, 1.0])
    lathe(pc, [(0.0005, 0), (0.040 * s, 0), (0.044 * s, 0.006 * s), (0.040 * s, 0.014 * s), (0.030 * s, 0.018 * s)], c, up, brass, bone, n=20, edge=0.6); lathe(pc, [(0.029 * s, 0.020 * s), (0.034 * s, 0.050 * s), (0.033 * s, 0.085 * s), (0.024 * s, 0.108 * s)], c, up, glass, bone, n=16)
    lathe(pc, [(0.028 * s, 0.106 * s), (0.043 * s, 0.108 * s), (0.044 * s, 0.114 * s), (0.026 * s, 0.128 * s), (0.016 * s, 0.140 * s), (0.017 * s, 0.150 * s), (0.0005, 0.154 * s)], c, up, brass, bone, n=20, edge=0.6)
    for k in range(4):
        a = TAU * k / 4 + 0.4; d = np.array([math.cos(a), math.sin(a), 0]) * 0.039 * s; tube(pc, [c + d + up * 0.012 * s, c + d * 1.03 + up * 0.06 * s, c + d + up * 0.11 * s], 0.0028 * s, frame, bone, n=6)
    R = 0.026 * s; tube(pc, [c + up * (0.158 * s + R) + np.array([math.cos(a) * R, 0, math.sin(a) * R]) for a in np.linspace(0, TAU, 16, endpoint=False)], 0.0026 * s, frame, bone, n=6, closed=True)
