"""Garments cut with lib_garment. Each function adds one piece of clothing to a Piece."""
import bpy, math, json, os
import numpy as np
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from lib_garment import *
from lib_garment import _normals, _smooth_w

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
        hold_w = 1 - (smooth(0.045, 0.045 + max(0.055, hold * (z0 - z1)), z0 - P[:, 2]) if root == "pelvis" else smooth(0.0, hold, f))   # the belt clamps the cloth: it hangs freely only from just below it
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


def shoulder_loft(b, m=40, z0=1.18, thr=0.5, relax=6):
    """Torso plus upper arms, for capes, mantles and pauldron yokes."""
    n = b.head("neck_01"); s3 = b.head("spine_03")
    bones = SPINE + ("upperarm_l", "upperarm_r")
    return Loft(b, [(0, 0.0, z0), (0, 0.01, lerp(z0, n[2], 0.5)), (0, 0.012, n[2] - 0.05), (0, n[1] + 0.018, n[2] + 0.02)], bones, m=m, n=112, rmax=0.62, thr=thr, level=True, relax=relax,
                dens=lambda u: 1 - (1 - u) ** 1.5)


def cape_loft(b, z0):
    """The form for capes: torso and upper arms as far as the elbow, and from there on down as cloth falls. Over the arms, which are held out in the bind pose, that is further outwards."""
    L = shoulder_loft(b, z0=z0, thr=0.1, relax=0); z = L.C[:, 2]
    for i in range(L.m - 2, -1, -1): f = smooth(0.6, 0.95, L.R[i + 1] / L.R[i + 1].max()); L.R[i] = np.maximum(L.R[i], L.R[i + 1] + (z[i + 1] - z[i]) * 0.45 * f)
    for _ in range(6): L.R = np.maximum(L.R, L._blur(L.R)) * 0.5 + L._blur(L.R) * 0.5
    return L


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


def held(b, bones, z):
    """Skinning for what is worn under a belt at height z: near it the thighs have no say, or a raised one would bulge through the coat above."""
    ix = b.bones.index; pel, th = ix("pelvis"), [ix("thigh_l"), ix("thigh_r")]

    def fn(P, T=None, TH=None):
        W = b.weights_at(P, bones); g = smooth(z - 0.150, z - 0.045, np.asarray(P)[:, 2])[:, None]; mv = W[:, th] * g; W[:, th] -= mv; W[:, pel] += mv.sum(1); return W
    return fn


def trouser(pc, L, mat, t0=0.0, t1=0.97, off=0.012, seed=1, bag=0.006, tuck=None, waist=None):
    """tuck: where a boot begins. The cloth blouses out just above it and lies flat inside, or it would come through the leather. waist: how high the belt sits."""
    c, w = (0.86, 0.10) if tuck is None else (tuck - 0.045, 0.045)

    def flat(T): return 1.0 if tuck is None else smooth(tuck + 0.045, tuck - 0.005, T)

    def folds(T, TH):
        k = np.exp(-((T - 0.5) / 0.08) ** 2); a = np.exp(-((T - c) / w) ** 2)
        return (0.004 * ((0.3 + 1.4 * k + 1.8 * a) * noise1(T * 30 + 1.5 * np.sin(TH + seed), seed) + 0.7 * noise1(TH * 2 + T * 6, seed + 5)) + bag * a) * flat(T) - (off - 0.004) * (1 - flat(T))
    return patch(pc, L, mat, t_lo=t0, t_hi=t1, off=off, nu=36, nv=44, folds=folds, inner=False, weights=held(pc.body, L.bones, waist) if waist else None)


# Plan of a left or right shoe: position from heel to toe, distance from the middle line (inner side negative).
LAST = ((1.0, -.10), (.968, -.47), (.905, -.76), (.81, -.95), (.69, -1.0), (.56, -.89), (.42, -.73), (.28, -.67), (.14, -.66), (.043, -.46), (.0, .0), (.043, .46), (.14, .66), (.28, .71), (.42, .81), (.56, .94), (.67, 1.0), (.79, .95), (.89, .75), (.96, .40))


class Last:
    """The shoemaker's form for one foot: the outline of the sole and how high it stands at every point."""

    def __init__(self, b, s, heel=0.026, toe=0.0):
        an, ba = b.head("foot_" + s), b.head("ball_" + s); flat = np.array([1.0, 1.0, 0.0]); self.o = an * flat; self.fw = unit((ba - an) * flat); la = np.array([-self.fw[1], self.fw[0], 0.0]); self.lat = la * np.sign(la[0]) * sgn(s); self.s = s
        q = b.co[b.is_body & b.region((f"foot_{s}", f"ball_{s}"))] - self.o; a, c = q @ self.fw, q @ self.lat; k = self.k = np.ptp(a) / 0.281; self.a0, self.a1 = a.min() - 0.006 * k, a.max() + 0.013 * k; f = (a - self.a0) / (self.a1 - self.a0); low = q[:, 2] < 0.07 * k
        h, w = c[low & (f > 0.08) & (f < 0.22)], c[low & (f > 0.58) & (f < 0.80)]; self.hw = np.ptp(w) / 2 + 0.003 * k; hh = (np.ptp(h) / 2 + 0.003 * k) / self.hw / 0.66; ch, cw = (h.min() + h.max()) / 2, (w.min() + w.max()) / 2; self.heel, self.toe = heel * k, toe
        P = np.array([(self.a0 + (self.a1 - self.a0) * u, lerp(ch, cw, smooth(0.2, 0.65, u)) + self.hw * v * lerp(hh, 1.0, smooth(0.25, 0.6, u))) for u, v in LAST]); n = len(P); fine = []
        for i in range(n):
            A, B, C, D = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
            for t in np.linspace(0, 1, 24, endpoint=False): fine.append(0.5 * ((2 * B) + (C - A) * t + (2 * A - 5 * B + 4 * C - D) * t * t + (3 * B - A - 3 * C + D) * t ** 3))
        fine = np.array(fine); half = 24 * 10; inner, outer = fine[:half + 1], np.vstack([fine[:1], fine[:half - 1:-1]]); self.halves = (inner, outer) if s == "l" else (outer, inner)   # first the side towards -X, as the legs' own angle runs

    def ring(self, nu, grow=0.0):
        """nu points round the sole from the toe over the -X side; (along, across) and the outward direction."""
        h = nu // 2; out = []
        for side, idx in ((0, range(h + 1)), (1, range(h - 1, 0, -1))):
            Q = self.halves[side]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; u = np.array(list(idx)) / h; u = u + 0.12 * np.sin(math.pi * u); out.append(np.stack([np.interp(u * d[-1], d, Q[:, j]) for j in (0, 1)], 1))
        R = np.vstack(out); t = np.roll(R, -1, 0) - np.roll(R, 1, 0); n = np.stack([t[:, 1], -t[:, 0]], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); n *= np.sign((n * (R - R.mean(0))).sum()); return R + n * grow, n

    def frac(self, a): return (a - self.a0) / (self.a1 - self.a0)

    def lift(self, a):
        """Top of the sole."""
        f = self.frac(a); k = self.k; g = smooth(0.26, 0.60, f); return self.heel * (1 - g) + 0.0095 * k * g + (0.006 * k + self.toe) * smooth(0.72, 1.0, f) ** 1.5

    def world(self, R, z): return self.o + R[..., :1] * self.fw + R[..., 1:2] * self.lat + np.asarray(z)[..., None] * np.array([0, 0, 1.0])

    def dirs(self, n): return n[..., :1] * self.fw + n[..., 1:2] * self.lat


def sole(pc, b, F, mat, nu=48):
    """A welted sole with a separate heel and the hollow of the arch between."""
    s, k = F.s, F.k; bn = (f"foot_{s}", f"ball_{s}"); lay, uv = [], []; R0, _ = F.ring(nu); z = F.lift(R0[:, 0]); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R0, axis=0), axis=1))]
    for g, d in ((-0.006, 0.0), (0.0042, 0.0004), (0.0062, -0.0016), (0.0062, -0.0072), (0.0036, -0.0092)): lay.append(F.world(F.ring(nu, g * k)[0], z + d * k)); uv.append(np.stack([arc, np.full(nu, d - g)], 1))
    V = np.vstack(lay); m = len(lay); fl = np.dot(np.cross(lay[0][1] - lay[0][0], lay[1][0] - lay[0][0]), [0, 0, 1.0]) < 0; pc.add(V, grid_faces(m, nu, True, fl), np.vstack(uv), mat, b.weights_at(V, bn), 0, 0.35)
    Q = lay[-1]; h = nu // 2; U = [(i, i + 1, (nu - i - 1) % nu, (nu - i) % nu) for i in range(1, h - 1)] + [(0, 1, nu - 1), (h, h + 1, h - 1)]; c = np.cross(Q[2] - Q[1], Q[nu - 2] - Q[1])[2]; pc.add(Q, [f[::-1] if c > 0 else f for f in U], Q[:, :2], mat, b.weights_at(Q, bn), 0, 0.0)
    R, _ = F.ring(nu * 2, 0.0040 * k); f = F.frac(R[:, 0]); ids = [i for i in range(nu * 2) if f[i] < 0.27]; H = R[ids]; w = np.linspace(0, 1, 7)[1:-1, None]; br = H[-1] * (1 - w) + H[0] * w; br[:, 0] -= 0.007 * k * (4 * w[:, 0] * (1 - w[:, 0])); H = np.vstack([H, br]); n = len(H); ce = H.mean(0); top = F.lift(H[:, 0]) - 0.0085 * k; arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]
    L2 = [F.world(ce + (H - ce) * g, z2) for g, z2 in ((1.0, top), (0.985, top * 0.5), (0.98, top * 0 + 0.002 * k), (0.955, top * 0))]; V = np.vstack(L2); uv = np.vstack([np.stack([arc, q[:, 2]], 1) for q in L2]); fl = np.dot(np.cross(L2[0][1] - L2[0][0], L2[2][0] - L2[0][0]), F.dirs((H - ce)[:1])[0]) < 0
    pc.add(V, grid_faces(4, n, True, fl), uv, mat, b.weights_at(V, bn), 0, 0.35); V = np.vstack([L2[-1], L2[-1].mean(0)]); c = np.cross(V[1] - V[0], V[n] - V[0])[2]; pc.add(V, [((i, (i + 1) % n, n) if c < 0 else ((i + 1) % n, i, n)) for i in range(n)], V[:, :2], mat, b.weights_at(V, bn), 0, 0.0)


def boot(pc, b, s, mat, L=None, top=0.62, off=0.017, cuff_mat=None, cuff_h=0.10, sole_mat="leather:1c1410", rim=None, rim_mat=None, toe=0.0, heel=0.026, cap=None, strap=None, buckle="bronze:9a7a4a", plates=None):
    """One skin of leather from the top of the shaft over ankle and instep down to the welt, on a proper last.
    cap: a second leather at toe and heel. strap: a strap round the ankle with a buckle. plates: (metal, trim) of a sabaton."""
    b.shod = True
    L = L or leg_loft(b, s); F = Last(b, s, heel, toe); k = F.k; nu, n1, n2 = 48, max(6, int(26 * (1 - top) / 0.4)), 24; th = np.arange(nu) / nu * TAU; ta = float(np.interp(-(b.head("foot_" + s)[2] + 0.050 * k), -L.C[:, 2], np.linspace(0, 1, L.m)))
    T, TH = np.meshgrid(np.linspace(min(top, ta - 0.04), ta, n1), th, indexing="ij"); wide = lambda T: off + 0.005 + 0.012 * smooth(top + 0.12, top, T)
    P1 = L.pos(T, TH, wide(T)); A = P1[-1]; dA = unit(A - L.pos(np.full(nu, ta - 0.03), th, wide(np.full(nu, ta - 0.03)))); R, n = F.ring(nu); B = F.world(R, F.lift(R[:, 0]) - 0.002 * k); front = np.abs((th + math.pi) % TAU - math.pi); g = smooth(1.45, 0.25, front)
    dB = unit(np.array([0, 0, -1.0]) - F.dirs(n) * (0.30 - 0.12 * g)[:, None]); sA, sB = (0.075 + 0.035 * g) * k, (0.085 + 0.085 * g) * k; v = (1 - (1 - np.linspace(0, 1, n2 + 1)[1:]) ** 1.25)[:, None, None]
    P2 = (2 * v ** 3 - 3 * v ** 2 + 1) * A + (v ** 3 - 2 * v ** 2 + v) * dA * sA[:, None] + (3 * v ** 2 - 2 * v ** 3) * B + (v ** 3 - v ** 2) * dB * sB[:, None]; P = np.vstack([P1, P2]); nv = len(P)
    for _ in range(5): q = (np.roll(P, 1, 1) + np.roll(P, -1, 1) + P * 2) / 4; q[1:-1] = (q[1:-1] * 2 + P[:-2] + P[2:]) / 4; w = np.zeros(nv); w[n1 - 5:-1] = np.r_[np.linspace(0.2, 1, 4), np.ones(nv - n1)]; w = w[:, None, None]; P = P * (1 - w) + q * w
    N = _normals(P, True); N = N if (N[:n1] * (P[:n1] - P[:n1].mean(1, keepdims=True))).sum() > 0 else -N; al, z = (P - F.o) @ F.fw, P[..., 2]; seg = np.vstack([np.zeros(nu), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), axis=0)]); S = np.tile(th / TAU, (nv, 1))
    za = A[:, 2].mean(); P = P + N * (0.0042 * k * np.exp(-((z - za + 0.004 * k) / (0.030 * k)) ** 2) * noise1(seg * 75 / k + 1.3 * np.sin(TH[0] * 2 + 1), 4 + (s == "l")) + 0.0016 * k * np.exp(-((F.frac(al) - 0.66) / 0.055) ** 2) * np.sin(al / k * 520) * smooth(1.6, 0.8, front) - 0.0022 * k * np.exp(-((F.frac(al) - 0.67) / 0.05) ** 2) * smooth(1.6, 0.6, front) * (z > 0.03 * k))[..., None]
    N = _normals(P, True) * np.sign((_normals(P, True) * N).sum()); Wt = _smooth_w(b.weights_at(P.reshape(-1, 3), (f"calf_{s}", f"foot_{s}", f"ball_{s}")), nv, nu, True); Wg = Wt.reshape(nv, nu, -1); uv = np.stack([S * 0.40, seg], -1); flip = np.dot(np.cross(P[2, 1] - P[2, 0], P[3, 0] - P[2, 0]), N[2, 0]) < 0
    # a second leather at toe and heel: how far inside its edge a point lies, in metres
    pads = [lambda q: (q - F.o) @ F.fw - (F.a1 - 0.066 * k + 0.020 * k * (((q - F.o) @ F.lat) / F.hw) ** 2), lambda q: np.minimum(F.a0 + 0.082 * k - (q - F.o) @ F.fw, 0.088 * k - q[..., 2] - 0.35 * np.maximum((q - F.o) @ F.fw - F.a0 - 0.02 * k, 0))] if cap else []
    # the leather is sewn together at the back, so that is where the texture begins and ends. Triangles, not quads, because the pads lie on the very same ones
    hf = nu // 2; c1 = lambda X: np.concatenate([X[:, hf:], X[:, :hf + 1]], 1); uv1 = c1(uv); uv1[:, hf:, 0] += 0.40; under = c1(np.max([(f(P) > -0.0005) * 2.0 for f in pads] + [np.zeros((nv, nu))], 0)); three = lambda fs: [t for a, b_, c, d in fs for t in ((a, b_, c), (a, c, d))]
    pc.add(c1(P).reshape(-1, 3), three(grid_faces(nv, nu + 1, False, flip)), uv1.reshape(-1, 2), mat, c1(Wg).reshape(nv * (nu + 1), -1), 0, under.ravel())
    ni = max(3, n1 // 3); pc.add((P - N * 0.004)[:ni].reshape(-1, 3), grid_faces(ni, nu, True, not flip), uv[:ni].reshape(-1, 2), mat, Wg[:ni].reshape(ni * nu, -1), 0, 0); strip(pc, P[0], unit(P[1] - P[0]), N[0], rim or 0.007, rim_mat or mat, Wg[0], 0, True)
    if cuff_mat:
        patch(pc, L, cuff_mat, t_lo=top - 0.012, t_hi=lambda s_: top + cuff_h * (1 + 0.14 * math.cos(s_ * TAU * 2)), off=lambda T, TH: off + 0.012 + 0.020 * smooth(top + cuff_h, top, T), nu=36, nv=9, thick=0.005, rim=0.008, rim_mat=rim_mat)

    def fine(X):
        """The same surface with twice the points each way; the middle of a cell lies on its diagonal, as in the triangles below."""
        h, w = X.shape[:2]; Y = np.zeros((2 * h - 1, 2 * w - 1) + X.shape[2:]); Y[::2, ::2] = X; Y[1::2, ::2] = (X[:-1] + X[1:]) / 2; Y[::2, 1::2] = (X[:, :-1] + X[:, 1:]) / 2; Y[1::2, 1::2] = (X[:-1, :-1] + X[1:, 1:]) / 2; return Y
    for place in pads:   # they dip under the first leather beyond their edge, so the edge is a clean line
        q, w = fine(np.concatenate([c1(P), c1(N), uv1], -1)[n1 - 4:]), fine(c1(Wg)[n1 - 4:]); sd = place(q[..., :3]); Q = q[..., :3] + unit(q[..., 3:6]) * (np.clip(sd / 0.006, -1, 1) * 0.0022 * k)[..., None]; keep = (sd > -0.007 * k).ravel(); fs = np.array(grid_faces(*sd.shape, False, flip)); fs = fs[keep[fs].any(1)]; ids, ix = np.unique(fs, return_inverse=True)
        pc.add(Q.reshape(-1, 3)[ids], three(ix.reshape(-1, 4).tolist()), q[..., 6:].reshape(-1, 2)[ids] + 0.31, cap, w.reshape(-1, w.shape[-1])[ids], 0, (np.clip(1 - np.abs(sd) / 0.004, 0, 1) * 0.6 + (sd < 0.002) * 2.0).ravel()[ids])
    if strap:
        i = n1 + 1; q = P[i] + N[i] * 0.0015; strip(pc, q, unit(P[i + 2] - P[i]), N[i], 0.019 * k, strap, Wg[i], 0, True, lift=0.0030)
        j = nu * 3 // 4 if s == "l" else nu // 4; c = (P[i + 1, j] + N[i + 1, j] * 0.009); u, w = unit(P[i, (j + 1) % nu] - P[i, j - 1]), unit(P[i + 2, j] - P[i, j]); hx, hy = 0.012 * k, 0.014 * k; pts = [c + u * hx * x + w * hy * y for x, y in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))]; tube(pc, pts, 0.0024 * k, buckle, np.repeat(Wg[i, j][None], 8, 0), n=7, closed=True, edge=0.9); tube(pc, [c - u * hx, c + u * hx * 0.9 + N[i, j] * 0.001], 0.0018 * k, buckle, np.repeat(Wg[i, j][None], 2, 0), n=6, edge=0.9)
    if plates: sabaton(pc, P[n1 - 1:], N[n1 - 1:], Wg[n1 - 1:], k, *plates)
    sole(pc, b, F, sole_mat); return L


def sabaton(pc, P, N, W, k, mat, trim, lames=5):
    """Overlapping plates over instep and toes, each running out over the next like scales."""
    nv, nu = P.shape[:2]; G = np.concatenate([P, N, W], -1)

    def at(v, a):
        x = np.clip(v, 0, 1) * (nv - 1); y = np.mod(a, TAU) / TAU * nu; i = np.clip(np.floor(x).astype(int), 0, nv - 2); j = np.floor(y).astype(int) % nu; f, g = (x - i)[..., None], (y - np.floor(y))[..., None]; j2 = (j + 1) % nu
        q = (G[i, j] * (1 - g) + G[i, j2] * g) * (1 - f) + (G[i + 1, j] * (1 - g) + G[i + 1, j2] * g) * f; return q[..., :3], unit(q[..., 3:6]), q[..., 6:]
    cut = np.linspace(0.0, 0.74, lames); cut = np.r_[cut, 0.975]
    for i in range(lames):
        a, c = cut[i] - (0.05 if i else 0.0), cut[i + 1]; wide = 1.55 + 0.35 * i / (lames - 1); m, nn = (7 if i < lames - 1 else 12), 33; u = np.linspace(-1, 1, nn); V, U = np.meshgrid(np.linspace(0, 1, m), u, indexing="ij"); point = 0.055 * (1 - np.abs(U)) ** 1.5 * (i < lames - 1); q, n, w = at(a + (c + point - a) * V, U * wide)
        o = 0.0035 + 0.0065 * V ** 1.5 * (1 if i < lames - 1 else 0.35) + 0.0025 * np.exp(-(U / 0.10) ** 2); X = q + n * (o * k)[..., None]; NN = _normals(X, False); NN = NN * np.sign((NN * n).sum()); f = np.dot(np.cross(X[0, 1] - X[0, 0], X[1, 0] - X[0, 0]), NN[0, 0]) < 0; uv = np.stack([U * 0.09, V * 0.05], -1).reshape(-1, 2); w = w.reshape(m * nn, -1); e = np.zeros((m, nn)); e[-1] = e[:, 0] = e[:, -1] = 1
        pc.add(X.reshape(-1, 3), grid_faces(m, nn, False, f), uv, mat, w, 0, e.ravel()); pc.add((X - NN * 0.0018).reshape(-1, 3), grid_faces(m, nn, False, not f), uv, mat, w, 0, 0); w = w.reshape(m, nn, -1); strip(pc, X[-1], unit(X[-2] - X[-1]), NN[-1], 0.0048 * k, trim, w[-1], 0, False, lift=0.0018)
        for j, j2 in ((0, 2), (-1, -3)): strip(pc, X[:, j], unit(X[:, j2] - X[:, j]), NN[:, j], 0.0045 * k, trim, w[:, j], 0, False, lift=0.0016)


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


POSES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "poses.json")))


STANDING = ("idle", "walk", "jog", "sprint", "sword_idle", "talk")   # the poses in which a cape must sit without a fault; a raised arm may come out from under it


def pose_matrices(b):
    """For every pose the game plays (tools/godot/tailor_poses.gd): the movement of each bone from the bind pose, with the chest held still."""
    if "posed" in b.__dict__: return b.posed
    B = b.rig.data.bones; G = {x.name: np.array(x.matrix_local) for x in B}; par = {x.name: x.parent.name if x.parent else None for x in B}; b.posed = []
    for k, rows in POSES["poses"].items():
        q = dict(zip(POSES["bones"], rows)); now = {}

        def at(n):
            if n in now: return now[n]
            up = par[n]
            if up is None or n == "spine_03": now[n] = G[n]; return G[n]
            l = np.linalg.inv(G[up]) @ G[n]
            if n in q: x, y, z, w = q[n]; l[:3, :3] = np.array(Quaternion((w, x, y, z)).to_matrix())
            now[n] = at(up) @ l; return now[n]
        b.posed.append(np.stack([at(n) @ np.linalg.inv(G[n]) for n in b.bones]))
    return b.posed


def bend(P, W, M):
    """Skin the points P with weights W by the bone movements M."""
    A = np.einsum("pb,bij->pij", W, M); return np.einsum("pij,pj->pi", A[:, :3, :3], P) + A[:, :3, 3]


def fade_arms(b, P, W, closed, widths=(0, 0.02, 0.03)):
    """A cape drawn by the arm within a few centimetres turns inside out at the armpit when the arm comes down. Let the pull fade along each row (P: rows x columns),
    over the narrowest width for which no cloth turns over in the poses of standing and walking, but by a few centimetres at most: a cape that does not follow the arm would have
    to be cut like a bell. Returns the weights and a map of the cells that still turn over somewhere: there the lining is made of the outer cloth, so that it looks like a fold."""
    nv, nu = P.shape[:2]; ix = b.bones.index; iu = [ix("upperarm_l"), ix("upperarm_r")]; W = W.reshape(nv, nu, -1); easy = [i for i, k in enumerate(POSES["poses"]) if k.split("@")[0] in STANDING]; MM = pose_matrices(b)

    def spread(sig):
        if not sig: return W
        G = W.copy()
        for r in range(nv):
            s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[r], axis=0), axis=1))]; d = np.abs(s[:, None] - s[None])
            if closed: d = np.minimum(d, s[-1] + np.linalg.norm(P[r, 0] - P[r, -1]) - d)
            K = np.exp(-0.5 * (d / sig) ** 2) * np.gradient(s)[None]; K /= K.sum(1, keepdims=True); n = K @ G[r][:, iu]; O = G[r].copy(); O[:, iu] = 0; c = O.sum(1); O[c < 1e-3, ix("spine_03")] = 1; O /= np.maximum(O.sum(1), 1e-6)[:, None]
            G[r] = O * (1 - n.sum(1))[:, None]; G[r][:, iu] += n
        return G

    def turned(G):
        f = lambda Q: np.cross(Q[1:, 1:] - Q[:-1, :-1], Q[1:, :-1] - Q[:-1, 1:]); N0 = f(P); most = 0; every = np.zeros((nv - 1, nu - 1), bool)
        for i in easy:
            A = np.einsum("abk,kij->abij", G, MM[i]); Q = np.einsum("abij,abj->abi", A[..., :3, :3], P) + A[..., :3, 3]; t = (f(Q) * np.einsum("abij,abj->abi", A[:-1, :-1, :3, :3], N0)).sum(-1) < 0; every |= t; most = max(most, int(t.sum()))
        return most, every
    log = []
    for sig in widths:
        G = spread(sig); n, every = turned(G); log.append(n)
        if n == 0: break
    print(f"    cape drawn by the arms over {sig * 100:.0f} cm; cells turned over: {log[0]} before, {n} now")
    for _ in range(3): q = np.pad(every, 1); every = np.max([q[1 + a:q.shape[0] - 1 + a, 1 + c:q.shape[1] - 1 + c] for a in (-1, 0, 1) for c in (-1, 0, 1)], 0)
    return G.reshape(-1, W.shape[2]), every


def fit_poses(pc, P, D, W, closed, gap=0.006, most=0.036, rounds=3, soft=2):
    """How the points P (rows x columns, weights W, D: roughly outwards) of a cape must move out from the cloth's own surface so that the sleeves beneath it stay beneath it while people stand, walk and run:
    every spot of sleeve that lies well under the cape at rest and would show in a pose eases the cape out right there."""
    b = pc.body; nv, nu = P.shape[:2]; V, VW = np.vstack(pc.v), np.vstack(pc.w); ix = b.bones.index; arm = sum(VW[:, ix(x + s)] for x in ("upperarm_", "clavicle_") for s in "lr"); low = sum(VW[:, ix(x + s)] for x in ("lowerarm_", "hand_") for s in "lr"); add = np.zeros((nv, nu))
    F = [f for f in pc.f if min(arm[i] for i in f) > 0.30 and max(low[i] for i in f) < 0.6]
    if not F: return P * 0
    E = _normals(P, closed); E = E * np.sign((E * D).sum(-1, keepdims=True) + 1e-9); wide = lambda q, k: np.concatenate([q[:, -k:], q, q[:, :k]], 1) if closed else np.pad(q, ((0, 0), (k, k), (0, 0)), mode="edge")
    for _ in range(4): q = np.pad(wide(E, 1), ((1, 1), (0, 0), (0, 0)), mode="edge"); E = unit(q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] + 2 * E)
    D = E; N = np.zeros_like(V)
    for f in F: q = V[list(f)]; n = np.cross(q[2] - q[0], q[-1] - q[1]); N[list(f)] += n
    ids = np.array(sorted({i for f in F for i in f})); N = unit(N[ids]); V, VW = V[ids], VW[ids]; cells = grid_faces(nv, nu, closed, False); per = nu if closed else nu - 1
    t0 = BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), cells); k = [t0.ray_cast(Vector(v + n * 1e-3), Vector(n), 0.30) for v, n in zip(V, N)]; ok = np.array([h[0] is not None and h[2] // per >= 3 for h in k]); V, VW, N = V[ok], VW[ok], N[ok]
    if not len(V): return P * 0
    keys = list(POSES["poses"]); MM = pose_matrices(b); seen = []
    for r in range(rounds):
        want = add.copy(); shown = 0
        for M, key in zip(MM, keys):
            if key.split("@")[0] not in STANDING: continue
            q = bend((P + D * add[..., None]).reshape(-1, 3), W, M); e = unit(bend((P + D * (add[..., None] + 0.01)).reshape(-1, 3), W, M) - q); v = bend(V, VW, M); near = KDTree(len(q))
            for i, x in enumerate(q): near.insert(x, i)
            near.balance()
            for x in v:
                for k, (_, i, _) in enumerate(near.find_n(Vector(x), 3)):
                    r = x - q[i]; g = float(r @ e[i])
                    if g > -gap and g < 0.12 and np.linalg.norm(r - e[i] * g) < 0.025: a, c = divmod(i, nu); want[a, c] = max(want[a, c], add[a, c] + g + gap); shown += k == 0 and g > 0
        seen.append(shown); want = np.minimum(want, most); wrap = lambda q: np.concatenate([q[:, -1:], q, q[:, :1]], 1) if closed else np.pad(q, ((0, 0), (1, 1)), mode="edge"); edge = lambda q: np.pad(wrap(q), ((1, 1), (0, 0)), mode="edge")
        for _ in range(1): q = edge(want); want = np.max([q[1 + a:q.shape[0] - 1 + a, 1 + c:q.shape[1] - 1 + c] for a in (-1, 0, 1) for c in (-1, 0, 1)], 0)
        for _ in range(soft + 2): q = edge(want); want = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] + 2 * want) / 6
        add = np.maximum(add, want)
        for k in range(nv - 2, -1, -1): add[k] = np.maximum(add[k], add[k + 1])   # cloth falls straight down from where it is pushed out, it does not tuck itself in again
        if not shown: break
    print(f"    cape eased out by up to {add.max() * 100:.1f} cm; spots of sleeve showing in each round: {seen}"); return D * add[..., None]


def belt(pc, L, z, mat, width=0.045, off=0.02, buckle="iron:8a8378", tilt=0.0, bones=None, thick=0.006):
    bones = bones or (("pelvis",) if pc.body.__dict__.get("rings") else ("pelvis", "spine_01"))   # over a skirt it moves with the skirt's top
    t = L.t_at_z(z); w = width / L.length; base = off; an = np.linspace(0, TAU, 145); C, D, R = L.sample(np.full(145, t), an)
    A, Q = np.meshgrid(an, t + np.linspace(-0.6, 0.6, 5) * w); over = clear_of(pc, L.pos(Q, A, np.full(Q.shape, base)), L.sample(Q, A)[1], gap=0.003, reach=0.035).max(0); r1 = R + base + over
    span = np.maximum(taut(D[:, :2] * r1[:, None], D[:, :2]) - R - base, 0)   # it lies on top of whatever is worn below it

    def off(T, TH): return base + np.interp(np.mod(TH, TAU), an, span)   # leather is stretched over hollows, it does not follow them

    def tied(P, T=None, TH=None):   # only to these bones: a thigh must not drag a belt along
        W = pc.body.weights_at(P, bones); k = [pc.body.bones.index(x) for x in bones]; own = np.zeros_like(W); own[:, k] = W[:, k] + 1e-6; return own / own.sum(1, keepdims=True)
    ring = an[:-1:2]; m = len(ring); out = np.interp(ring, an, span) + base + thick * 0.4; P = np.stack([L.pos(np.full(m, t + 0.30 * w), ring, -0.02 + (out + 0.02) * f) for f in (0.0, 0.5, 1.0)])   # closed towards the body: from above nobody looks down into it
    e = P[1, 1] - P[1, 0]; f = P[2, 0] - P[1, 0]; pc.add(P.reshape(-1, 3), grid_faces(3, m, True, np.cross(e, f)[2] < 0), P.reshape(-1, 3)[:, :2], mat, tied(P.reshape(-1, 3)), 0, 0)
    r = patch(pc, L, mat, t_lo=lambda s: t - w / 2 + tilt * math.sin(s * TAU) / L.length, t_hi=lambda s: t + w / 2 + tilt * math.sin(s * TAU) / L.length, off=off, nu=80, nv=4, thick=thick, weights=tied, rim=0.005)
    if buckle:
        c = L.pos(np.array([t]), np.array([0.0]), base + span[0] + thick + 0.004)[0]
        W = tied([c])
        h = width * 0.72; pts = [c + np.array([x * h, 0, y * h * 0.92]) for x, y in ((-1, -0.7), (-0.7, -1), (0.7, -1), (1, -0.7), (1, 0.7), (0.7, 1), (-0.7, 1), (-1, 0.7))]
        tube(pc, pts, 0.0055, buckle, np.repeat(W, 8, 0), n=8, closed=True, edge=0.9)
        tube(pc, [c + np.array([-h, -0.004, 0]), c + np.array([h * 0.95, -0.006, 0])], 0.004, buckle, np.repeat(W, 2, 0), n=6, edge=0.9)
    return r


def buttons(pc, L, pts, mat, r=0.009, off=0.02, bones=None):
    for t, th in pts:
        c = L.pos(np.array([t]), np.array([th]), off)[0]; _, d, _ = L.sample(np.array([t]), np.array([th])); W = pc.body.weights_at([c], bones or L.bones)
        lathe(pc, [(0.0001, 0.0045), (r * 0.55, 0.0042), (r * 0.9, 0.003), (r, 0.0), (r * 0.9, -0.004)], c, d[0], mat, np.repeat(W, 12 * 5, 0), n=12, ref=(0.1, 0.2, 1), edge=0.8)


def strap(pc, L, pts, mat, width=0.04, off=0.018, bones=None, n=60, buckle=None, thick=0.005):
    """A flat band through (z, theta[, distance]) control points on a loft, for bandoliers and harnesses."""
    q, _ = spline([(L.t_at_z(x[0]), x[1], (x[2] if len(x) > 2 else off) * 20) for x in pts], n); C = L.pos(q[:, 0], q[:, 1], q[:, 2] / 20); _, D, _ = L.sample(q[:, 0], q[:, 1])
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
    H = hips_loft(b, z1 if z1 > 0.06 else 0.06, z0 + 0.02); c0, c1 = b.__dict__.setdefault("rings", {}).setdefault(prefix, (z0, z1)); Wf = chain_weights(b, prefix, count, segs, c0, c1, root, None, hold)   # the chains run all the way round and as far down as the first, longest layer; an apron or an upper skirt hangs on the same ones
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
    spans = [arc] if arc else [(0.0, TAU)] if gap < 0.001 and not trim else [(gap, TAU - gap)]
    if vent and arc is None: spans = [(gap, math.pi - vent), (math.pi + vent, TAU - gap)]
    for th in spans:
        n = int(nu * (th[1] - th[0]) / TAU) + 2
        patch(pc, H, mat, th=th, t_lo=lo, t_hi=top, off=off_fn, nu=n, nv=nv, folds=fold, thick=thick, rim=trim and 0.012, rim_mat=trim, weights=lambda P, T, TH: Wf(P, T, TH), sway=lambda T, TH: np.clip((top - T) / (top - bot), 0, 1), inner=False)
        if lining: patch(pc, H, lining, th=th, t_lo=lo, t_hi=top, off=lambda T, TH: off_fn(T, TH) - 0.003, nu=n, nv=nv, folds=fold, thick=-0.0002, weights=lambda P, T, TH: Wf(P, T, TH), sway=lambda T, TH: np.clip((top - T) / (top - bot), 0, 1), inner=False)
    for f in b.__dict__.get("hang", {}).pop(prefix, []): f()
    if mine is not None: lay_down(b, mine)
    return H


def mantle(pc, b, mat, z0, L=None, off=0.030, trim=None, gap=0.0, scallop=0, dip=0.0, flare=0.02, folds_n=11, fold_amp=0.006, lining=None, seed=3, arm=0.92, z_top=None, ragged=0.0, thick=0.005, over=0.0):
    """Shoulder cape. Follows the upper arms almost fully, so that no sleeve comes through it when an arm is raised. over: extra room at the back for a cloak worn beneath it."""
    L0 = L or cape_loft(b, z0 - dip - 0.03); L = L0.grown(off); off = 0.0; t0 = L.t_at_z(z0); t1 = L.t_at_z(z_top or b.head("neck_01")[2] - 0.012)

    def lo(s):
        th = s * TAU + gap; back = 0.5 - 0.5 * math.cos(th); d = -dip * back + (0.020 * abs(math.sin(th * scallop / 2)) if scallop else 0) + ragged * (0.5 + 0.5 * float(noise1(s * 47, seed))); return t0 + d / L.length

    drawn = []

    def wf(P, T, TH):
        if drawn: return drawn[0]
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
        if not rise:
            q = P * 1.0
            if b.__dict__.get("cloaked"):   # across the back, where the cloak lies beneath, and high on the shoulders as far as its edges; lower down at the arms the cape would stand off like wings
                u = smooth(0.35, 0.65, (T - t0) / (t1 - t0)); q = P + D * (clear_of(pc, P, D, gap=0.018, reach=0.08) * smooth(1.50 + 0.35 * u, 1.15 + 0.40 * u, np.abs(np.mod(TH, TAU) - math.pi)))[..., None]
            drawn.extend(fade_arms(b, q, wf(q.reshape(-1, 3), None, None), not gap))
            if pc.v: q = q + fit_poses(pc, q, D, drawn[0], not gap)
            rise.append(q - P)
        return P + rise[0]
    kw = dict(shift=over_all, th=(gap, TAU - gap) if gap else (0, TAU), t_lo=lo, t_hi=t1, nu=112, nv=26, folds=fo, weights=wf, sway=lambda T, TH: 0.35 * np.clip((t1 - T) / (t1 - t0), 0, 1))
    patch(pc, L, mat, off=off, thick=thick, rim=trim and 0.011, rim_mat=trim, inner=lining is None, **kw)
    if lining:
        patch(pc, L, lining, off=inn, thick=-0.0002, inner=False, **kw); own = pc.slot(mat); turn = np.nonzero(drawn[1].ravel())[0] if gap else []; first = len(pc.mat) - drawn[1].size
        for i in turn: pc.mat[first + i] = own
    return L0


def scarf(pc, b, mat, z=None, r=0.030, turns=2, tail=0.30, seed=1, off=0.012, side=1, dip=0.0, over=False):
    """Loose wraps round the neck with one hanging end. over: on top of the cape that is already worn, not inside its collar."""
    L = neck_loft(b); n0 = b.head("neck_01")[2]; z = z or n0 + 0.012; m = 90
    th = np.linspace(0.5, 0.5 + TAU * turns, m); zz = z + 0.016 * np.sin(np.linspace(0, turns * TAU, m) + 1) + 0.016 * np.linspace(-1, 1, m) - dip * np.cos(th); T = np.array([L.t_at_z(q) for q in zz])
    P = L.pos(T, th, off + r * 0.55 + 0.006 * noise1(np.linspace(0, 9, m), seed)); P[:, 2] = zz
    if over: D = L.sample(T, th)[1] * [1, 1, 0]; D = unit(D); P = P + D * clear_of(pc, P[None], D[None], gap=r * 0.45, reach=0.09, soft=4)[0][:, None]
    tube(pc, P, r * (0.85 + 0.2 * noise1(np.linspace(0, 12, m), seed + 2)), mat, lambda V: b.weights_at(V, ("neck_01", "spine_03", "clavicle_l", "clavicle_r")), n=12, flat=0.62, up=(0, 0, 1.0), uvs=1.0)
    if tail:
        TL = torso_loft(b); a = 0.33 * side; zs = np.linspace(z - 0.005, z - tail, 22); t = np.array([TL.t_at_z(min(q, n0 - 0.01)) for q in zs]); C = TL.pos(t, a + 0.10 * np.sin(np.linspace(0, 2.5, 22)), 0.066 - 0.010 * np.linspace(0, 1, 22)); C[:, 2] = zs; C[:4, 1] -= np.linspace(0.02, 0, 4)
        wd = np.linspace(0.030, 0.052, 22); W = b.weights_at(C, SPINE); V, UV, Ws, F = [], [], [], None
        for u in np.linspace(-1, 1, 7): V.append(C + np.stack([u * wd, -0.010 * np.cos(u * 5 + np.linspace(0, 3, 22)), np.zeros(22)], 1)); UV.append(np.stack([np.full(22, u * 0.05), zs], 1)); Ws.append(W)
        V = np.array(V)
        if over: D = np.broadcast_to(unit(TL.sample(t, np.full(22, a))[1] * [1, 1, 0]), V.shape); V = V + D * clear_of(pc, V, D, gap=0.008, reach=0.10)[..., None]
        V = V.reshape(-1, 3); F = grid_faces(7, 22, False); sw = np.tile(np.linspace(0, 1, 22), 7)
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


def shed(ob, b, cape, trim, margin=0.04):
    """Take away what a closed shoulder cape hides for good, so that nothing comes through its folds when the arms move. cape, trim: names of its materials."""
    import bmesh
    M = ob.matrix_world; ms = [m.name.split(".")[0] for m in ob.data.materials]; bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); ic = {i for i, m in enumerate(ms) if m == cape}; it = {i for i, m in enumerate(ms) if m == trim}
    V = [M @ v.co for v in bm.verts]; tree = BVHTree.FromPolygons(V, [[v.index for v in f.verts] for f in bm.faces if f.material_index in ic]); edge = [V[v.index] for f in bm.faces if f.material_index in it for v in f.verts]; kd = KDTree(len(edge))
    for i, p in enumerate(edge): kd.insert(p, i)
    kd.balance(); y0 = b.head("spine_03")[1]; hid = np.zeros(len(V), bool)
    for v in bm.verts:
        if any(f.material_index in ic or f.material_index in it for f in v.link_faces): continue
        p = V[v.index]; d = Vector((p.x, p.y - y0, 0.0))
        if d.length < 1e-4: continue
        h = tree.ray_cast(p, d.normalized(), 0.35); hid[v.index] = h[0] is not None and kd.find(h[0])[2] > margin and kd.find(p)[2] > margin
    gone = [f for f in bm.faces if all(hid[v.index] for v in f.verts)]; print("  under the cape:", len(gone), "faces taken away"); bmesh.ops.delete(bm, geom=gone, context="FACES"); bm.to_mesh(ob.data); bm.free()


def loose(hair, b, gap=0.0035):
    """Trimming can leave the end of a curl hanging in the air: a strand that touches neither skin nor another strand goes."""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(hair.data); bm.verts.ensure_lookup_table(); M = hair.matrix_world; seen = set(); parts = []
    for v in bm.verts:
        if v.index in seen: continue
        seen.add(v.index); todo = [v]; part = []
        while todo:
            x = todo.pop(); part.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); todo.append(y)
        parts.append(part)
    body = BVHTree.FromPolygons([Vector(p) for p in b.co], b.polys); gone = []; own = np.empty(len(bm.verts), int)
    for i, part in enumerate(parts):
        for v in part: own[v.index] = i
    V = [M @ v.co for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]
    for i, part in enumerate(parts):
        P = [V[v.index] for v in part]; near = min(body.find_nearest(p)[3] for p in P)
        if near < gap or len(part) > 40: continue
        rest = [f for f in F if own[f[0]] != i]; tree = BVHTree.FromPolygons(V, rest) if rest else None
        if tree is None or min((tree.find_nearest(p)[3] or 9.0) for p in P) > gap: gone += part
    if gone: print("  loose hair cut away:", len(gone), "points"); bmesh.ops.delete(bm, geom=gone, context="VERTS"); bm.to_mesh(hair.data)
    bm.free()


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
    """Back cloak from the shoulders, skinned to its own chains. It hangs as cloth does: straight from the shoulder blades to the widest thing beneath it, over hollows and gaps, and from there to the hem; beside the body it keeps behind the arms."""
    n = b.head("neck_01"); z0 = z0 or n[2] - 0.02; L = shoulder_loft(b, z0=1.0); m, k = 44, 60; ths = np.linspace(arc[0], arc[1], k); zs = np.linspace(z0, z1, m); P = np.zeros((m, k, 3)); Wf = chain_weights(b, prefix, count, segs, z0 - 0.10, z1, "spine_03", arc, 0.10)
    f = (z0 - zs) / (z0 - z1); hx = b.head("pelvis")[2] / 1.033; H0 = (arc[1] - arc[0]) / 2; half = H0 + (min(H0, 1.12) - H0) * smooth(1.36, 1.16, zs / hx) * smooth(0.60, 0.88, zs / hx); A = math.pi + np.linspace(-1, 1, k)[None] * half[:, None]; O = np.zeros((m, k, 3))
    for i, z in enumerate(zs):
        C, D, r = L.sample(np.full(k, L.t_at_z(max(z, 1.22))), A[i]); q = C + D * (np.minimum(r, 0.26) + off + flare * f[i] ** 1.1)[:, None]; q[:, 2] = z; q = q + D * np.maximum(short_by(b, q) + 0.020, 0)[:, None]; q[:, 2] = z; P[i] = q; O[i] = D
    P = P + O * (clear_of(pc, P, O, gap=0.012 + 0.028 * smooth(0.02, 0.22, f), reach=0.13) * np.clip((1.45 - np.abs(A - math.pi)) / 0.35, 0, 1))[..., None]; b.__dict__["cloaked"] = True
    c0 = np.array([0, L.sample(np.array([L.t_at_z(1.22)]), np.array([0.0]))[0][0, 1]]); q = P[:, :, :2] - c0; R = np.linalg.norm(q, axis=2); d = q / R[..., None]
    for _ in range(3):
        for i in range(m): R[i] = np.maximum(taut(d[i] * R[i][:, None], d[i]), R[i])   # pulled tight round the body ...
        for j in range(k):                                                             # ... and by its own weight from top to bottom
            h = []
            for i in range(m):
                while len(h) > 1 and (R[h[-1], j] - R[h[-2], j]) * (i - h[-2]) <= (R[i, j] - R[h[-2], j]) * (h[-1] - h[-2]): h.pop()
                h.append(i)
            R[:, j] = np.interp(np.arange(m), h, R[h, j])
    ph = (ths - arc[0]) / (arc[1] - arc[0]) * TAU * folds_n / 2 + 0.6; w = 0.8 * (1 + np.sin(ph)) + 0.4 * (1 + noise1(ths * 6, seed)); R = R + fold_amp * np.clip(f * 1.5, 0, 1)[:, None] ** 0.8 * (w[None] + 0.25 * np.sin(ph[None] * 2.3 + f[:, None] * 2.5))
    P[:, :, :2] = c0 + d * R[..., None]; P[-1, :, 2] += ragged * noise1(ths * 17, seed)
    N = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))); N = N if N[m // 2, k // 2, 1] > 0 else -N
    T, TH = np.meshgrid(f, ths, indexing="ij"); W = Wf(P.reshape(-1, 3), T.ravel(), TH.ravel())
    if hasattr(b, "robe"):              # over a floor-length robe the lower part of a cloak moves with the robe, or the robe would come through it
        w, zr = b.robe; F = P.reshape(-1, 3); g = np.clip((zr + 0.02 - F[:, 2]) / 0.26, 0, 1); g = (g * g * (3 - 2 * g))[:, None]; W = W * (1 - g) + w(F, T.ravel(), A.ravel()) * g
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


def tassets(pc, b, mat, prefix, segs, z0, z1, trim="gold:c9a24a", n=6, off=0.034, gap=0.25, point=0.35, root="pelvis", flare=0.05):
    """Hanging hip plates or leaf panels. They swing with the cloth they lie on, so they are made right after it: until then the skirt keeps them waiting."""
    if prefix not in b.__dict__.setdefault("rings", {}): b.__dict__.setdefault("hang", {}).setdefault(prefix, []).append(lambda: tassets(pc, b, mat, prefix, segs, z0, z1, trim, n, off, gap, point, root, flare)); return
    H = hips_loft(b, z1, z0 + 0.02); Wf = chain_weights(b, prefix, 8, segs, *b.rings[prefix], root); a, c = H.t_at_z(z0), H.t_at_z(z1); span = (TAU - 2 * gap) / n
    for k in range(n):
        th = (gap + span * k + 0.03, gap + span * (k + 1) - 0.03)

        def shape(T, TH): return off + flare * np.clip((a - T) / (a - c), 0, 1) + 0.010 * np.cos(np.clip((TH - (th[0] + th[1]) / 2) / span * math.pi, -1.5, 1.5))

        def rest(P, T, TH, up=[]):   # a plate does not follow folds: it is hinged at the belt and leans on the highest one
            D = H.sample(T, TH)[1]; f = np.clip((a - T) / (a - c), 0, 1)
            if not up: add = clear_of(pc, P, D, gap=0.004, reach=0.09); m = float(np.where(f < 0.15, add, 0).max()); up[:] = [m, float(((add - m) / np.maximum(f, 0.2)).max())]
            return P + D * (up[0] + max(up[1], 0) * f)[..., None]
        patch(pc, H, mat, th=th, t_lo=lambda s: c + (a - c) * point * (abs(s - 0.5) * 2) ** 1.5, t_hi=a, off=shape, nu=14, nv=14, thick=0.005, rim=0.009, rim_mat=trim, weights=lambda P, T, TH: Wf(P, T, TH), sway=lambda T, TH: 0.5 * np.clip((a - T) / (a - c), 0, 1), shift=rest)


# ---------------------------------------------------------------- props carried on the body
def lantern(pc, at, bone, scale=1.0, frame="iron:4a4038", glass="glow:ffb347", brass="bronze:9a6a34"):
    """Gravedigger's lantern: four posts, a cap, a ring and a live flame volume."""
    c = np.asarray(at, float); s = scale; up = np.array([0, 0, 1.0])
    lathe(pc, [(0.0005, 0), (0.040 * s, 0), (0.044 * s, 0.006 * s), (0.040 * s, 0.014 * s), (0.030 * s, 0.018 * s)], c, up, brass, bone, n=20, edge=0.6); lathe(pc, [(0.029 * s, 0.020 * s), (0.034 * s, 0.050 * s), (0.033 * s, 0.085 * s), (0.024 * s, 0.108 * s)], c, up, glass, bone, n=16)
    lathe(pc, [(0.028 * s, 0.106 * s), (0.043 * s, 0.108 * s), (0.044 * s, 0.114 * s), (0.026 * s, 0.128 * s), (0.016 * s, 0.140 * s), (0.017 * s, 0.150 * s), (0.0005, 0.154 * s)], c, up, brass, bone, n=20, edge=0.6)
    for k in range(4):
        a = TAU * k / 4 + 0.4; d = np.array([math.cos(a), math.sin(a), 0]) * 0.039 * s; tube(pc, [c + d + up * 0.012 * s, c + d * 1.03 + up * 0.06 * s, c + d + up * 0.11 * s], 0.0028 * s, frame, bone, n=6)
    R = 0.026 * s; tube(pc, [c + up * (0.158 * s + R) + np.array([math.cos(a) * R, 0, math.sin(a) * R]) for a in np.linspace(0, TAU, 16, endpoint=False)], 0.0026 * s, frame, bone, n=6, closed=True)
