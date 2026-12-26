"""Creature sculptor. Bodies are smooth unions of capsules and eggs hung on a skeleton, meshed, simplified, skinned and written as GLB.
Everything is +Y up, +Z forward, +X left. Hard parts (horns, plates, eyes) are solid.M pieces pinned to one bone."""
import sys, os, json, struct, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../models"), os.path.join(HERE, "../anim"), os.path.join(HERE, "../world")]
from skimage.measure import marching_cubes
import fast_simplification, bake
from solid import M, unit, V3, euler, aim, fbm, TAU, curve, weld
from glb import Glb, m2q
from rig import PAR, BODY, FINGERS
REPO = os.path.abspath(os.path.join(HERE, "../..")); lerp = lambda a, b, t: a + (b - a) * t
def sm(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

class Rig:
    def __init__(s): s.names, s.par, s.P, s.R = [], {}, {}, {}; s.motion = 1.0
    def bone(s, n, par, p, R=None): s.names.append(n); s.par[n] = par; s.P[n] = np.array(p, float); s.R[n] = np.eye(3) if R is None else R; return s
    def chain(s, pre, par, pts, start=0):
        for i, p in enumerate(pts): s.bone(f"{pre}_{i + start}", par if i == 0 else f"{pre}_{i + start - 1}", p)
        return s
_H = None
def biped(size=1.0, leg=1.0, shin=None, spine=1.0, wide=1.0, arm=1.0, fore=None, neck=1.0, hand=1.0, hip=1.0, hunch=0.0):
    """The human skeleton with other proportions, so every human clip still plays."""
    global _H
    if _H is None: g = Glb(os.path.join(REPO, "assets/characters/hollis.glb")); _H = {b: g.rest[b] for b in g.rest}
    shin = shin or leg; fore = fore or arm; r = Rig(); H = _H; k = {"spine_01": spine, "spine_02": spine, "spine_03": spine, "neck_01": spine, "head": neck}
    for s in "lr": k.update({f"clavicle_{s}": V3(1, 1, 1) * wide, f"upperarm_{s}": wide, f"lowerarm_{s}": arm, f"hand_{s}": fore, f"thigh_{s}": hip, f"calf_{s}": leg, f"foot_{s}": shin, f"ball_{s}": 1.0, f"eye_{s}": 1.0})
    for f in FINGERS: k[f] = hand
    r.bone("Root", None, (0, 0, 0), H["Root"][1]); drop = (H["thigh_l"][0] - H["calf_l"][0])[1] * leg + (H["calf_l"][0] - H["foot_l"][0])[1] * shin + (H["pelvis"][0] - H["thigh_l"][0])[1] + H["foot_l"][0][1]; r.bone("pelvis", "Root", V3(0, drop, H["pelvis"][0][2]) * size, H["pelvis"][1])
    for b in BODY[1:] + FINGERS + ["eye_l", "eye_r"]:
        p = PAR.get(b, "head"); off = H[p][1].T @ (H[b][0] - H[p][0]); d = H[p][1] @ off
        if b.startswith("clavicle") or b.startswith("upperarm"): d = d * V3(wide, 1, 1)
        else: d = d * k.get(b, 1.0)
        r.bone(b, p, r.P[p] + d * size, H[b][1])
    r.motion = r.P["pelvis"][1] / H["pelvis"][0][1]; return r

class Sculpt:
    def __init__(s, rig, seed=1): s.rig, s.q, s.cut, s.solid, s.cards_, s.r = rig, [], [], [], [], np.random.default_rng(seed); s.ix = {b: i for i, b in enumerate(rig.names)}
    def p(s, b, *o): return s.rig.P[b] + (np.array(o, float) if o else 0)
    def cap(s, a, b, ra, rb, bone, mat, k=.05, to=None, flat=None, rough=None, tone=.5):
        """Tapered capsule. to: second bone the far end belongs to. flat=(axis, factor) squashes across an axis. rough=(amp, freq)."""
        a = s.p(a) if isinstance(a, str) else np.array(a, float); b = s.p(b) if isinstance(b, str) else np.array(b, float); s.q.append(dict(t="c", a=a, b=b, ra=ra, rb=rb, bone=bone, to=to, mat=mat, k=k, flat=flat, rough=rough, tone=tone)); return s
    def ball(s, c, r, bone, mat, rot=None, k=.05, rough=None, tone=.5):
        c = s.p(c) if isinstance(c, str) else np.array(c, float); r = np.array([r] * 3 if np.isscalar(r) else r, float); s.q.append(dict(t="b", c=c, r=r, rot=np.eye(3) if rot is None else euler(*rot), bone=bone, to=None, mat=mat, k=k, rough=rough, tone=tone, flat=None)); return s
    def hole(s, c, r, rot=None, k=.03): s.cut.append(dict(t="b", c=np.array(c, float), r=np.array([r] * 3 if np.isscalar(r) else r, float), rot=np.eye(3) if rot is None else euler(*rot), k=k, rough=None, flat=None)); return s
    def ramp(s, V, bones, fn, stops):
        """Weights that slide along a list of bones. fn(V) gives a coordinate, stops where each bone takes over."""
        x = fn(V); W = np.zeros((len(V), len(s.rig.names)))
        for i, b in enumerate(bones): lo = 0 if i == 0 else sm(x, (stops[i - 1] + stops[i]) / 2 - (stops[i] - stops[i - 1]) * .5, (stops[i - 1] + stops[i]) / 2 + (stops[i] - stops[i - 1]) * .5); hi = 0 if i == len(bones) - 1 else sm(x, (stops[i] + stops[i + 1]) / 2 - (stops[i + 1] - stops[i]) * .5, (stops[i] + stops[i + 1]) / 2 + (stops[i + 1] - stops[i]) * .5); W[:, s.ix[b]] += (1 if i == 0 else lo) * (1 - hi) if i else 1 - hi
        return W / np.maximum(W.sum(1, keepdims=True), 1e-9)
    def both(s, f): [f(x, b) for x, b in ((1, "l"), (-1, "r"))]; return s
    def pin(s, m, bone): s.solid.append((m, bone)); return s
    @staticmethod
    def dist(q, X, noise=True):
        if q["t"] == "c":
            a, b = q["a"], q["b"]; d = b - a; L = max(d @ d, 1e-9); t = np.clip((X - a) @ d / L, 0, 1); v = X - a - t[:, None] * d
            if q["flat"]: ax = unit(np.array(q["flat"][0], float)); v = v + ((v @ ax) * (1 / q["flat"][1] - 1))[:, None] * ax
            r = np.sqrt((v * v).sum(1)) - lerp(q["ra"], q["rb"], t)
        else: Y = (X - q["c"]) @ q["rot"]; k0 = np.sqrt(((Y / q["r"]) ** 2).sum(1)); k1 = np.sqrt(((Y / q["r"] ** 2) ** 2).sum(1)) + 1e-9; r = k0 * (k0 - 1) / k1; t = np.zeros(len(X))
        if q["rough"] is not None and noise: r = r - q["rough"][0] * (fbm(X, q["rough"][1], 3, 5))
        return r, t
    def body(s, cell=.03, tris=9000):
        lo = np.min([np.minimum(q["a"] - q["ra"], q["b"] - q["rb"]) if q["t"] == "c" else q["c"] - q["r"].max() for q in s.q], 0) - .12; hi = np.max([np.maximum(q["a"] + q["ra"], q["b"] + q["rb"]) if q["t"] == "c" else q["c"] + q["r"].max() for q in s.q], 0) + .12
        n = np.ceil((hi - lo) / cell).astype(int) + 1; D = np.full(n, 1.0, np.float32); ax = [lo[i] + np.arange(n[i]) * cell for i in range(3)]
        def window(q, pad):
            if q["t"] == "c": a, b = np.minimum(q["a"] - q["ra"], q["b"] - q["rb"]), np.maximum(q["a"] + q["ra"], q["b"] + q["rb"])
            else: a, b = q["c"] - q["r"].max(), q["c"] + q["r"].max()
            i0 = np.maximum(((a - pad - lo) / cell).astype(int), 0); i1 = np.minimum(((b + pad - lo) / cell).astype(int) + 2, n); return tuple(slice(x, y) for x, y in zip(i0, i1))
        for q in s.q:
            w = window(q, q["k"] * 1.5 + cell * 3 + (q["rough"][0] if q["rough"] else 0)); G = np.stack(np.meshgrid(*[ax[i][w[i]] for i in range(3)], indexing="ij"), -1).reshape(-1, 3); d = s.dist(q, G)[0].reshape(D[w].shape); k = q["k"]; h = np.clip(.5 + .5 * (D[w] - d) / k, 0, 1); D[w] = D[w] * (1 - h) + d * h - k * h * (1 - h)
        for q in s.cut: w = window(q, q["k"] * 1.5 + cell * 2); G = np.stack(np.meshgrid(*[ax[i][w[i]] for i in range(3)], indexing="ij"), -1).reshape(-1, 3); d = -s.dist(q, G)[0].reshape(D[w].shape); k = q["k"]; h = np.clip(.5 - .5 * (D[w] - d) / k, 0, 1); D[w] = D[w] * (1 - h) + d * h + k * h * (1 - h)
        V, F, _, _ = marching_cubes(D, 0, spacing=(cell,) * 3); V = V + lo
        if len(F) > tris: V, F = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), target_count=tris); V = V.astype(float)
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if np.einsum("ij,ij->i", fn, V[F].mean(1) - V.mean(0)).mean() < 0: F = F[:, ::-1]; fn = -fn
        N = np.zeros_like(V); [np.add.at(N, F[:, i], fn) for i in range(3)]; N = unit(N); W, mi, tone = s.weights(V); return V, F, N, W, mi, tone
    def weights(s, V):
        nb = len(s.rig.names); W = np.zeros((len(V), nb)); DD = []; TT = []
        for q in s.q: d, t = s.dist(q, V, False); DD.append(d); TT.append(t)
        DD = np.array(DD); m = DD.min(0); mi = DD.argmin(0); tone = np.array([q["tone"] for q in s.q])[mi]
        for q, d, t in zip(s.q, DD, TT):
            rad = min(q["ra"], q["rb"]) if q["t"] == "c" else q["r"].min(); w = np.exp(-np.square(np.maximum(d - m, 0) / max(rad * .45, .012))); w[w < .02] = 0
            if q["to"]: k = sm(t, .62, 1.0) * .5; W[:, s.ix[q["to"]]] += w * k; w = w * (1 - k)
            W[:, s.ix[q["bone"]]] += w
        return W / np.maximum(W.sum(1, keepdims=True), 1e-9), np.array([q["mat"] for q in s.q], object)[mi], tone
    def cards(s, n, length, width, mat, where, flow, lift=.35, bend=.25, seg=2, seed=0, jitter=.35, inset=.25, shape=None, tone=.5):
        """Fur, leaves, feathers, rags. where(P,N)->0..1 density, flow(P,N)->direction. Normals come from the skin below, which keeps them soft."""
        s.cards_.append(dict(n=n, l=length, w=width, mat=mat, where=where, flow=flow, lift=lift, bend=bend, seg=seg, seed=seed, jit=jitter, inset=inset, shape=shape, tone=tone)); return s
    def _cards(s, body):
        out = []; V, F, N, W = body[:4]; A = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
        for c in s.cards_:
            r = np.random.default_rng(c["seed"] + 77); C = V[F].mean(1); CN = unit(N[F].mean(1)); p = A * np.clip(c["where"](C, CN), 0, None)
            if p.sum() <= 0: continue
            i = r.choice(len(F), c["n"], p=p / p.sum()); b = r.dirichlet([1, 1, 1], c["n"]); P = (V[F[i]] * b[..., None]).sum(1); Q = unit((N[F[i]] * b[..., None]).sum(1)); Wc = W[F[i, 0]]; f = np.asarray(c["flow"](P, Q), float); f = np.broadcast_to(f, P.shape) + r.normal(0, c["jit"], P.shape); f = unit(f - Q * (f * Q).sum(1, keepdims=True)); d = unit(f * (1 - c["lift"]) + Q * c["lift"]); side = unit(np.cross(d, Q)); L = c["l"] * r.uniform(.65, 1.2, c["n"]); w = c["w"] * r.uniform(.7, 1.2, c["n"]); g = c["seg"]; vs = []; ns = []; us = []; cs = []
            for k in range(g + 1):
                t = k / g; o = P - Q * (c["inset"] * c["w"]) + d * (L * t)[:, None] - Q * (L * c["bend"] * t * t)[:, None] + V3(0, -1, 0) * (L * c["bend"] * .5 * t * t)[:, None]; ww = w * (c["shape"](t) if c["shape"] else (1 - t) ** .7 if k else .8); vs += [o - side * ww[:, None] * .5, o + side * ww[:, None] * .5]; ns += [Q, Q]; us += [np.stack([0 * L, t * L], -1), np.stack([ww, t * L], -1)]; sh = np.stack([.55 + .45 * t + 0 * L, 0 * L + .15 + .5 * t, np.clip(c["tone"] + r.uniform(-.22, .22, c["n"]) + .25 * t, 0, 1), 0 * L + 1], -1); cs += [sh, sh]
            m = c["n"]; X = np.arange(m); f1 = [np.stack([X + (2 * k) * m, X + (2 * k + 1) * m, X + (2 * k + 2) * m], -1) for k in range(g)] + [np.stack([X + (2 * k + 1) * m, X + (2 * k + 3) * m, X + (2 * k + 2) * m], -1) for k in range(g)]
            out.append((c["mat"], np.vstack(vs), np.vstack(ns), np.vstack(us), np.vstack(cs), np.vstack(f1), np.tile(Wc, (2 * g + 2, 1))))
        return out
    def build(s, path, cell=.03, tris=9000, smooth=True):
        parts = []; nb = len(s.rig.names)
        if s.q:
            V, F, N, W, mat, tone = s.body(cell, tris); fm = mat[F[:, 0]]; zlo, zhi = V[:, 1].min(), V[:, 1].max(); fn = unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])); axis = np.abs(unit(N[F].mean(1))).argmax(1)
            curv = np.zeros(len(V)); cnt = np.zeros(len(V))
            for a, b in ((0, 1), (1, 2), (2, 0)): e = V[F[:, b]] - V[F[:, a]]; k = np.einsum("ij,ij->i", N[F[:, b]] - N[F[:, a]], e) / np.maximum((e * e).sum(1), 1e-9); np.add.at(curv, F[:, a], k); np.add.at(curv, F[:, b], k); np.add.at(cnt, F[:, a], 1); np.add.at(cnt, F[:, b], 1)
            curv = curv / np.maximum(cnt, 1); edge = np.clip(curv * .035, 0, 1); cav = np.clip(1 + curv * .02, .55, 1)
            for m in dict.fromkeys(fm):
                for x in range(3):
                    f = F[(fm == m) & (axis == x)]
                    if not len(f): continue
                    u, inv = np.unique(f, return_inverse=True); uv = V[u][:, [(2, 1), (0, 2), (0, 1)][x]]; c = np.stack([cav[u], edge[u], np.clip(tone[u] + .25 * ((V[u][:, 1] - zlo) / (zhi - zlo) - .4), .36, 1), 0 * edge[u] + 1], -1); parts.append((m, V[u], N[u], uv, c, inv.reshape(-1, 3), W[u]))
            parts += s._cards((V, F, N, W))
        for m, bone in s.solid:
            bs = bone if isinstance(bone, dict) else {bone: 1.0} if isinstance(bone, str) else None
            for mat, (V, N, U, C) in m.merged().items():
                v, n, u, c, i = weld(V, N, U, C); w = np.zeros((len(v), nb))
                if bs is None: w = s.ramp(v, *bone)
                else: [w.__setitem__((slice(None), s.ix[b]), k) for b, k in bs.items()]
                c = c.copy(); c[:, 2] = np.clip(c[:, 2], .4, 1); parts.append((mat, v, n, u, c, i.reshape(-1, 3), w))
        return write(path, s.rig, parts)

def write(path, rig, parts, ao=True):
    """parts: (material, V, N, UV, colour, faces, weights)."""
    by = {}
    for m, V, N, U, C, F, W in parts: L = by.setdefault(m, [[], [], [], [], [], [], 0]); [L[i].append(a) for i, a in enumerate((V, N, U, C, F + L[6], W))]; L[6] += len(V)
    by = {m: [np.vstack(L[i]) for i in range(6)] for m, L in by.items()}; AV = np.vstack([b[0] for b in by.values()]); AN = np.vstack([b[1] for b in by.values()]); o = 0; T = []
    for b in by.values(): T.append(b[4] + o); o += len(b[0])
    if ao:
        ext = float(np.ptp(AV, 0).max()); a = bake.occlusion(AV, AN, np.vstack(T), cell=max(.02, ext / 70), reach=ext * .16, floor=False); o = 0
        for b in by.values(): b[3] = b[3].copy(); b[3][:, 0] *= np.clip(a[o:o + len(b[0])] * 1.15, 0, 1); o += len(b[0])
    J = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[dict(name="body", primitives=[])], materials=[], skins=[], accessors=[], bufferViews=[], buffers=[]); blob = bytearray(); tot = 0
    def put(a, ct, ty, tgt=None, norm=False, mm=False):
        while len(blob) % 4: blob.append(0)
        J["bufferViews"].append({**dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes), **({"target": tgt} if tgt else {})}); blob.extend(a.tobytes()); A = dict(bufferView=len(J["bufferViews"]) - 1, componentType=ct, count=len(a), type=ty)
        if norm: A["normalized"] = True
        if mm: A["min"] = a.min(0).tolist(); A["max"] = a.max(0).tolist()
        J["accessors"].append(A); return len(J["accessors"]) - 1
    for m, (V, N, U, C, F, W) in by.items():
        k = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, k, 1); w = w / np.maximum(w.sum(1, keepdims=True), 1e-9); C = np.clip(C, 0, 1).copy(); C[:, :3] **= 2.2; J["materials"].append(dict(name=m, pbrMetallicRoughness=dict(baseColorFactor=[.6, .6, .6, 1])))
        J["meshes"][0]["primitives"].append(dict(attributes=dict(POSITION=put(V.astype("<f4"), 5126, "VEC3", 34962, mm=True), NORMAL=put(N.astype("<f4"), 5126, "VEC3", 34962), TEXCOORD_0=put(U.astype("<f4"), 5126, "VEC2", 34962), COLOR_0=put((C * 65535).astype("<u2"), 5123, "VEC4", 34962, norm=True), JOINTS_0=put(k.astype("<u2"), 5123, "VEC4", 34962), WEIGHTS_0=put(w.astype("<f4"), 5126, "VEC4", 34962)), indices=put(F.astype("<u4").ravel(), 5125, "SCALAR", 34963), material=len(J["materials"]) - 1)); tot += len(F)
    ids = {b: i for i, b in enumerate(rig.names)}
    for b in rig.names:
        p = rig.par[b]; R, P = rig.R[b], rig.P[b]
        if p: R, P = rig.R[p].T @ R, rig.R[p].T @ (P - rig.P[p])
        J["nodes"].append(dict(name=b, translation=[float(x) for x in P], rotation=[float(x) for x in m2q(R[None])[0]]))
    for b in rig.names:
        ch = [ids[c] for c in rig.names if rig.par[c] == b]
        if ch: J["nodes"][ids[b]]["children"] = ch
    ib = np.zeros((len(rig.names), 4, 4), np.float32)
    for b, i in ids.items(): m4 = np.eye(4); m4[:3, :3] = rig.R[b].T; m4[:3, 3] = -rig.R[b].T @ rig.P[b]; ib[i] = m4.T
    J["skins"].append(dict(joints=list(range(len(ids))), inverseBindMatrices=put(ib.reshape(-1, 16).astype("<f4"), 5126, "MAT4"))); J["nodes"].append(dict(name="body", mesh=0, skin=0)); J["scenes"][0]["nodes"] = [ids[b] for b in rig.names if rig.par[b] is None] + [len(J["nodes"]) - 1]
    while len(blob) % 4: blob.append(0)
    J["buffers"].append(dict(byteLength=len(blob))); js = json.dumps(J, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4); f = f"{REPO}/assets/characters/{path}.glb"; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + bytes(blob)); print(f"{path:18s} {tot:6d} tris {len(blob) // 1024:5d} KB  height {AV[:, 1].max():.2f} motion {rig.motion:.3f}", flush=True); return tot
