"""Tailoring library: drafts fitted clothing and armour over an MPFB body.

Everything is a patch in the (t, theta) space of a Loft. A Loft is a tube swept along a path whose radius is
measured from the body, so every garment fits whatever body it is cut for.
  t      0..1 along the path (for example hip to neck, or shoulder to wrist)
  theta  angle around it, 0 = character's front, positive towards the character's left
Vertex colour channels written for the game shader: R ambient occlusion, G edge wear, B height gradient, A sway.
"""
import bpy, copy, math, random
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

TAU = math.tau
QUAL = [1.0]  # mesh density for everything cut from here on; the hero uses 1, crowds less
SPINE = ("pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "clavicle_l", "clavicle_r")


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(e0, e1, x):
    x = np.clip((np.asarray(x, float) - e0) / (e1 - e0 + 1e-9), 0, 1)
    return x * x * (3 - 2 * x)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def noise1(x, seed=0):
    """Cheap smooth 1D/array noise in -1..1."""
    x = np.asarray(x, float)
    i = np.floor(x).astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)

    def h(n):
        s = np.sin(n * 127.1 + seed * 311.7) * 43758.5453
        return (s - np.floor(s)) * 2 - 1
    return h(i) * (1 - f) + h(i + 1) * f


class Body:
    def __init__(self, h, rig):
        self.h, self.rig = h, rig
        me = h.data
        g = {v.name: v.index for v in h.vertex_groups}
        n = len(me.vertices)
        self.co = np.empty(n * 3); me.vertices.foreach_get("co", self.co); self.co = self.co.reshape(-1, 3)
        self.bones = [b.name for b in rig.data.bones]
        bi = {g[b]: i for i, b in enumerate(self.bones) if b in g}
        body = g["body"]
        self.is_body = np.zeros(n, bool)
        self.W = np.zeros((n, len(self.bones)))
        for v in me.vertices:
            for x in v.groups:
                if x.group == body:
                    self.is_body[v.index] = True
                j = bi.get(x.group)
                if j is not None:
                    self.W[v.index, j] = x.weight
        s = self.W.sum(1, keepdims=True); self.W = np.where(s > 1e-6, self.W / np.maximum(s, 1e-6), self.W)
        self.polys = [tuple(p.vertices) for p in me.polygons if all(self.is_body[i] for i in p.vertices)]
        self.J = {b.name: (np.array(rig.matrix_world @ b.head_local), np.array(rig.matrix_world @ b.tail_local)) for b in rig.data.bones}
        self.height = self.co[self.is_body][:, 2].max()
        self._bvh, self._kd = {}, {}

    def head(self, b): return self.J[b][0].copy()

    def tail(self, b): return self.J[b][1].copy()

    def region(self, bones, thr=0.5):
        idx = [self.bones.index(b) for b in bones if b in self.bones]
        return self.W[:, idx].sum(1) >= thr

    def bvh(self, bones, thr=0.5):
        k = (tuple(sorted(bones)), thr)
        if k not in self._bvh:
            m = self.region(bones, thr)
            ps = [p for p in self.polys if sum(m[i] for i in p) * 2 >= len(p)]
            self._bvh[k] = BVHTree.FromPolygons([Vector(c) for c in self.co], ps)
        return self._bvh[k]

    def weights_at(self, pts, bones=None, k=6):
        """Skin weights for points, taken from the nearest body vertices of a region."""
        key = tuple(sorted(bones)) if bones else None
        if key not in self._kd:
            m = self.is_body & (self.region(bones, 0.35) if bones else True)
            ids = np.nonzero(m)[0]; kd = KDTree(len(ids))
            for i in ids: kd.insert(Vector(self.co[i]), int(i))
            kd.balance(); self._kd[key] = kd
        kd = self._kd[key]
        out = np.zeros((len(pts), len(self.bones)))
        for a, p in enumerate(pts):
            for co, i, d in kd.find_n(Vector(p), k):
                out[a] += self.W[i] / (d + 0.004) ** 2
        out[out < 0] = 0
        return out / np.maximum(out.sum(1, keepdims=True), 1e-9)


def spline(P, m, dens=None):
    """Catmull-Rom through points, resampled to m samples. dens maps 0..1 to 0..1 to bunch samples."""
    P = np.asarray(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    fine = []
    for i in range(1, len(Q) - 2):
        for t in np.linspace(0, 1, 40, endpoint=False):
            a, b, c, d = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
            fine.append(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    fine.append(P[-1]); fine = np.array(fine)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]
    u = np.linspace(0, 1, m)
    if dens is not None: u = dens(u)
    return np.stack([np.interp(u * s[-1], s, fine[:, k]) for k in range(3)], 1), s[-1]


class Loft:
    """A tube along a path, its radius measured from the body region."""

    def __init__(self, body, path, bones, ref=(0, -1, 0), m=56, n=72, rmax=0.42, thr=0.5, level=False, relax=2, fallback=0.05, dens=None, skin_bones=None):
        self.body, self.m, self.n = body, m, n
        self.bones = skin_bones or bones
        self.C, self.length = spline(path, m, dens)
        T = unit(np.gradient(self.C, axis=0))
        if level: T = np.tile([0, 0, 1.0], (m, 1)) * np.sign(T[:, 2:3].mean() or 1)
        self.T = T
        r = np.asarray(ref, float)
        self.U = unit(r - (T @ r)[:, None] * T)
        self.V = np.cross(T, self.U)
        if self.V[0][0] < 0 and abs(self.V[0][0]) > 0.3 and level: self.V = -self.V
        bv = body.bvh(bones, thr)
        R = np.full((m, n), np.nan)
        for i in range(m):
            for k in range(n):
                a = TAU * k / n
                d = math.cos(a) * self.U[i] + math.sin(a) * self.V[i]
                hit = bv.ray_cast(Vector(self.C[i] + d * rmax), Vector(-d), rmax)
                if hit[0] is not None: R[i, k] = rmax - hit[3]
        self.R = self._fill(R, fallback)
        for _ in range(relax): self.R = np.maximum(self.R, self._blur(self.R)) * 0.5 + self._blur(self.R) * 0.5

    def grown(self, room):
        """The same form with an even allowance (metres) all round. Adding it to the radius alone would leave none at the flanks of an arm, where the surface runs along the radius."""
        L = copy.copy(self); R = self.R; w = self.n // 5; best = R + room
        for s in range(-w, w + 1):
            a = TAU * s / self.n; q = np.roll(R, s, 1); x = room ** 2 - (q * math.sin(a)) ** 2; best = np.maximum(best, np.where(x >= 0, q * math.cos(a) + np.sqrt(np.maximum(x, 0)), 0))
        L.R = best; return L

    @staticmethod
    def _fill(R, fb):
        m, n = R.shape
        for k in range(n):
            c = R[:, k]; ok = ~np.isnan(c)
            R[:, k] = np.interp(np.arange(m), np.nonzero(ok)[0], c[ok]) if ok.sum() >= 2 else np.nan
        for i in range(m):
            c = R[i]; ok = ~np.isnan(c)
            if ok.any():
                x = np.nonzero(ok)[0]; R[i] = np.interp(np.arange(n), np.r_[x - n, x, x + n], np.tile(c[ok], 3))
            else: R[i] = fb
        return R

    @staticmethod
    def _blur(R):
        P = np.vstack([R[:1], R, R[-1:]])
        A = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        return (np.roll(A, 1, 1) + 2 * A + np.roll(A, -1, 1)) / 4

    def sample(self, t, th):
        """Interpolated centre, outward direction and radius at arrays t, th."""
        t = np.clip(np.asarray(t, float), 0, 1) * (self.m - 1)
        i = np.clip(np.floor(t).astype(int), 0, self.m - 2); f = (t - i)[..., None]
        C = self.C[i] * (1 - f) + self.C[i + 1] * f
        U = unit(self.U[i] * (1 - f) + self.U[i + 1] * f); V = unit(self.V[i] * (1 - f) + self.V[i + 1] * f)
        a = np.mod(np.asarray(th, float), TAU) / TAU * self.n
        k = np.floor(a).astype(int) % self.n; g = a - np.floor(a); k2 = (k + 1) % self.n
        ff = f[..., 0]
        r = (self.R[i, k] * (1 - g) + self.R[i, k2] * g) * (1 - ff) + (self.R[i + 1, k] * (1 - g) + self.R[i + 1, k2] * g) * ff
        th = np.asarray(th, float)[..., None]
        return C, np.cos(th) * U + np.sin(th) * V, r

    def pos(self, t, th, off=0.0):
        C, D, r = self.sample(t, th)
        return C + D * (r + off)[..., None]

    def t_at_z(self, z):
        o = np.argsort(self.C[:, 2]); return float(np.interp(z, self.C[o, 2], np.linspace(0, 1, self.m)[o]))


def _fn(x):
    return x if callable(x) else (lambda *a: x)


class Piece:
    """Raw mesh being assembled: vertices, faces, uvs, colours, weights, material slots."""

    def __init__(self, name, body):
        self.name, self.body = name, body
        self.v, self.f, self.uv, self.mat, self.w, self.sway, self.edge = [], [], [], [], [], [], []
        self.mats, self.nv = [], 0
        self.sharp = []

    def slot(self, mat):
        if mat not in self.mats: self.mats.append(mat)
        return self.mats.index(mat)

    def add(self, verts, faces, uvs, mat, weights, sway=0.0, edge=0.0):
        """uvs: one (u,v) per vertex. weights: (N,B) array or bone name."""
        verts = np.asarray(verts, float).reshape(-1, 3); N = len(verts)
        if isinstance(weights, str):
            W = np.zeros((N, len(self.body.bones))); W[:, self.body.bones.index(weights)] = 1; weights = W
        self.v.append(verts); self.uv.append(np.asarray(uvs, float).reshape(-1, 2)); self.w.append(weights)
        self.sway.append(np.broadcast_to(np.asarray(sway, float), (N,)).copy())
        self.edge.append(np.broadcast_to(np.asarray(edge, float), (N,)).copy())
        s = self.slot(mat)
        for f in faces: self.f.append(tuple(int(i) + self.nv for i in f)); self.mat.append(s)
        self.nv += N
        return self

    def build(self):
        if not self.v: return None
        V = np.vstack(self.v); me = bpy.data.meshes.new(self.name)
        me.from_pydata(V.tolist(), [], self.f); me.update()
        uv = np.vstack(self.uv); L = me.uv_layers.new(name="UVMap")
        li = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", li)
        L.data.foreach_set("uv", uv[li].ravel())
        for m in self.mats: me.materials.append(material(m))
        me.polygons.foreach_set("material_index", np.array(self.mat, dtype=np.int32))
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), dtype=bool))
        ob = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(ob)
        W = np.vstack(self.w)
        for j, b in enumerate(self.body.bones):
            col = W[:, j]; ids = np.nonzero(col > 0.004)[0]
            if len(ids):
                vg = ob.vertex_groups.new(name=b)
                for i in ids: vg.add([int(i)], float(col[i]), "REPLACE")
        ob["sway"] = 1
        self.ob = ob
        a = me.attributes.new("sway", "FLOAT", "POINT"); a.data.foreach_set("value", np.concatenate(self.sway))
        a = me.attributes.new("edge", "FLOAT", "POINT"); a.data.foreach_set("value", np.concatenate(self.edge))
        me.validate(); bpy.context.view_layer.update()
        ob.parent = self.body.rig
        md = ob.modifiers.new("Armature", "ARMATURE"); md.object = self.body.rig
        return ob


_MATCOL = {}


def material(name):
    """Material name is 'kind' or 'kind:rrggbb'. The game maps kind to a shader, Blender just previews it."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    kind, _, hx = name.partition(":")
    try: c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    except ValueError: c = [0.5, 0.5, 0.5]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    b.inputs["Base Color"].default_value = (*lin, 1)
    metal = kind.startswith(("steel", "gold", "iron", "silver", "bronze"))
    b.inputs["Metallic"].default_value = 1.0 if metal else 0.0
    b.inputs["Roughness"].default_value = 0.38 if metal else (0.55 if kind.startswith("leather") else 0.9)
    m.diffuse_color = (*lin, 1)
    m.use_backface_culling = False
    return m


def grid_faces(nv, nu, closed=False, flip=False, base=0):
    F = []
    cu = nu if closed else nu - 1
    for i in range(nv - 1):
        for k in range(cu):
            a, b = base + i * nu + k, base + i * nu + (k + 1) % nu
            c, d = b + nu, a + nu
            F.append((a, d, c, b) if flip else (a, b, c, d))
    return F


def patch(pc, loft, mat, th=(0, TAU), t_lo=0.0, t_hi=1.0, off=0.006, nu=64, nv=30, thick=0.004, rim=None, rim_mat=None, folds=None,
          uvs=1.0, bones=None, weights=None, sway=0.0, bias=None, inner=True, shift=None):
    """Lay a panel on a loft.
    t_lo, t_hi : number or fn(s) with s in 0..1 across theta, so hems can be shaped.
    off        : number or fn(t, th) distance from the skin.
    folds      : fn(t, th) extra displacement, metres.
    rim        : width in metres of a raised trim band along every open edge.
    shift      : fn(P, t, th) -> P for a final sculpting pass."""
    closed = abs((th[1] - th[0]) - TAU) < 1e-6; nu, nv = max(4, int(round(nu * QUAL[0]))), max(4 if nv > 4 else nv, int(round(nv * QUAL[0])))
    s = np.linspace(0, 1, nu, endpoint=not closed); v = np.linspace(0, 1, nv)
    if bias: v = bias(v)
    lo = np.array([_fn(t_lo)(x) for x in s], float); hi = np.array([_fn(t_hi)(x) for x in s], float)
    S, Vv = np.meshgrid(s, v); T = lo[None] * (1 - Vv) + hi[None] * Vv; TH = lerp(th[0], th[1], S)
    O = _fn(off)(T, TH) * np.ones_like(T)
    if folds is not None: O = O + folds(T, TH)
    P = loft.pos(T, TH, O)
    if shift is not None: P = shift(P, T, TH)
    N = _normals(P, closed)
    C, D, _ = loft.sample(T, TH)
    if (N * D).sum() < 0: N = -N
    arc = np.mean(np.linalg.norm(np.diff(P, axis=1), axis=2)) * nu
    uv = np.stack([S * arc * uvs, T * loft.length * uvs], -1)
    W = weights(P.reshape(-1, 3), T.ravel(), TH.ravel()) if weights is not None else pc.body.weights_at(P.reshape(-1, 3), bones or loft.bones)
    W = _smooth_w(W, nv, nu, closed)
    sw = _fn(sway)(T, TH) * np.ones_like(T)
    flip = np.dot(np.cross(P[0, 1] - P[0, 0], P[1, 0] - P[0, 0]), N[0, 0]) < 0
    outer = P + N * thick
    e = np.zeros_like(T)
    e[0] = e[-1] = 1.0
    if not closed: e[:, 0] = e[:, -1] = 1.0
    pc.add(outer.reshape(-1, 3), grid_faces(nv, nu, closed, flip), uv.reshape(-1, 2), mat, W, sw.ravel(), e.ravel())
    if inner:
        pc.add(P.reshape(-1, 3), grid_faces(nv, nu, closed, not flip), uv.reshape(-1, 2), mat, W, sw.ravel(), 0)
        loops = [(np.arange(nu), False), ((nv - 1) * nu + np.arange(nu), True)]
        if not closed: loops += [(np.arange(nv) * nu, True), (np.arange(nv) * nu + nu - 1, False)]
        for ids, fl in loops:
            A, B = P.reshape(-1, 3)[ids], outer.reshape(-1, 3)[ids]; m = len(ids)
            cl = closed and m == nu
            F = []
            for k in range(m if cl else m - 1):
                k2 = (k + 1) % m; q = (k, k2, m + k2, m + k); F.append(q if (fl ^ flip) else q[::-1])
            u0 = uv.reshape(-1, 2)[ids]
            pc.add(np.vstack([A, B]), F, np.vstack([u0, u0 + [0, 0.01]]), mat, np.vstack([W[ids], W[ids]]), np.r_[sw.ravel()[ids], sw.ravel()[ids]], 1.0)
    if rim:
        rm = rim_mat or mat
        Q, WQ = outer.reshape(nv, nu, 3), W.reshape(nv, nu, -1)

        def band(edge_pts, inward, nrm, w, sws, cl):
            strip(pc, edge_pts, inward, nrm, rim, rm, w, sws, cl)
        k = max(1, int(round(nv * 0.06)))
        band(Q[0], unit(Q[k] - Q[0]), N[0], WQ[0], sw[0], closed)
        band(Q[-1], unit(Q[-1 - k] - Q[-1]), N[-1], WQ[-1], sw[-1], closed)
        if not closed:
            kk = max(1, int(round(nu * 0.06)))
            band(Q[:, 0], unit(Q[:, kk] - Q[:, 0]), N[:, 0], WQ[:, 0], sw[:, 0], False)
            band(Q[:, -1], unit(Q[:, -1 - kk] - Q[:, -1]), N[:, -1], WQ[:, -1], sw[:, -1], False)
    return dict(P=outer, N=N, T=T, TH=TH, W=W.reshape(nv, nu, -1), closed=closed)


def strip(pc, edge, inward, nrm, width, mat, w, sway, closed, lift=0.0035):
    """A raised, rounded trim band along an edge polyline. UV u runs along it in metres, v across 0..1."""
    m = len(edge); prof = [(-0.10, 0.0), (-0.06, 0.9), (0.12, 1.25), (0.5, 1.4), (0.88, 1.25), (1.05, 0.9), (1.08, -0.3)]
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(edge, axis=0), axis=1))]
    V, UV, Ws, Sw = [], [], [], []
    for a, b in prof:
        V.append(edge + inward * (a * width) + nrm * (b * lift)); UV.append(np.stack([seg, np.full(m, np.clip(a, 0, 1))], 1)); Ws.append(w); Sw.append(np.broadcast_to(sway, (m,)))
    V = np.array(V); F = grid_faces(len(prof), m, closed)
    c = np.cross(V[2, 1] - V[2, 0], V[3, 0] - V[2, 0])
    if np.dot(c, nrm[0]) < 0: F = [f[::-1] for f in F]
    pc.add(V.reshape(-1, 3), F, np.vstack(UV), mat, np.vstack(Ws), np.concatenate(Sw), 0.7)


def _normals(P, closed):
    if closed: du = np.roll(P, -1, 1) - np.roll(P, 1, 1)
    else: du = np.gradient(P, axis=1)
    dv = np.gradient(P, axis=0)
    return unit(np.cross(du, dv))


def _smooth_w(W, nv, nu, closed, it=3):
    A = W.reshape(nv, nu, -1)
    for _ in range(it):
        B = np.concatenate([A[:1], A, A[-1:]], 0); A = (B[:-2] + 2 * B[1:-1] + B[2:]) / 4
        if closed: A = (np.roll(A, 1, 1) + 2 * A + np.roll(A, -1, 1)) / 4
        else:
            B = np.concatenate([A[:, :1], A, A[:, -1:]], 1); A = (B[:, :-2] + 2 * B[:, 1:-1] + B[:, 2:]) / 4
    return A.reshape(nv * nu, -1)


def tube(pc, pts, rad, mat, weights, n=10, closed=False, uvs=1.0, caps=True, flat=1.0, up=None, sway=0.0, edge=0.2):
    """Round or flattened tube along points. rad may be a list. up orients the flattening."""
    P = np.asarray(pts, float); m = len(P); r = np.broadcast_to(np.asarray(rad, float), (m,))
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0)
    T = unit(T); ups = np.broadcast_to(np.asarray(up if up is not None else (0.013, 0.021, 1.0), float), (m, 3))
    U = unit(np.cross(T, ups)); Vv = np.cross(U, T)
    a = np.linspace(0, TAU, n, endpoint=False)
    V = P[:, None] + (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * Vv[:, None] * flat) * r[:, None, None]
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    uv = np.stack(np.broadcast_arrays(seg[:, None] * uvs, (a / TAU)[None] * float(r.mean()) * TAU * uvs), -1)
    F = []
    for i in range(m if closed else m - 1):
        i2 = (i + 1) % m
        for k in range(n):
            k2 = (k + 1) % n; F.append((i * n + k, i2 * n + k, i2 * n + k2, i * n + k2))
    if caps and not closed: F += [tuple(range(n)), tuple(reversed(range((m - 1) * n, m * n)))]
    W = weights if isinstance(weights, str) else (weights(V.reshape(-1, 3)) if callable(weights) else np.repeat(weights, n, 0))
    pc.add(V.reshape(-1, 3), F, uv.reshape(-1, 2), mat, W, sway, edge)
    return V


def lathe(pc, prof, origin, axis, mat, weights, n=48, ref=(0, -1, 0), deform=None, uvs=1.0, edge=0.0, sweep=TAU):
    """Revolve (radius, height) points around an axis."""
    A = unit(axis); r = np.asarray(ref, float); U = unit(r - A * (r @ A)); Vv = np.cross(A, U)
    prof = np.asarray(prof, float); m = len(prof); closed = abs(sweep - TAU) < 1e-6
    a = np.linspace(0, sweep, n, endpoint=not closed)
    D = np.cos(a)[:, None] * U + np.sin(a)[:, None] * Vv
    V = np.asarray(origin, float) + prof[:, None, :1] * D[None] + prof[:, None, 1:2] * A
    if deform is not None: V = deform(V, prof[:, None, 0] * np.ones((1, n)), prof[:, None, 1] * np.ones((1, n)), np.broadcast_to(a, (m, n)))
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    uv = np.stack(np.broadcast_arrays(a[None] * max(prof[:, 0].max(), 0.01) * uvs, seg[:, None] * uvs), -1)
    F = grid_faces(m, n, closed)
    c = np.cross(V[m // 2, 1] - V[m // 2, 0], V[min(m // 2 + 1, m - 1), 0] - V[m // 2, 0])
    W = weights if not callable(weights) else weights(V.reshape(-1, 3))
    pc.add(V.reshape(-1, 3), F, uv.reshape(-1, 2), mat, W, 0, edge)
    return V


def ball(pc, c, r, mat, weights, n=14, squash=(1, 1, 1), edge=0.2):
    V, UV = [], []
    for i in range(n + 1):
        ph = math.pi * i / n
        for k in range(n * 2):
            a = TAU * k / (n * 2); V.append((c[0] + r * squash[0] * math.sin(ph) * math.cos(a), c[1] + r * squash[1] * math.sin(ph) * math.sin(a), c[2] - r * squash[2] * math.cos(ph))); UV.append((k / n * r * 3, i / n * r * 3))
    pc.add(V, grid_faces(n + 1, n * 2, True), UV, mat, weights, 0, edge)


def box(pc, c, half, mat, weights, axes=None, bevel=0.15, edge=0.5):
    """Bevelled box. axes: 3x3 rows giving local x, y, z."""
    A = np.eye(3) if axes is None else np.asarray(axes, float); hx, hy, hz = half; b = bevel * min(half)
    V = []
    for sz, rr in ((-1, b), (-1, 0), (1, 0), (1, b)):
        z = hz * sz if rr else (hz - b) * sz
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            for o in ((0, 1), (1, 0)) if sx * sy > 0 else ((1, 0), (0, 1)):
                V.append(((hx - rr - b * o[0] * 1.0) * sx, (hy - rr - b * o[1] * 1.0) * sy, z))
    V = np.array(V) @ A + np.asarray(c, float); F = [tuple(reversed(range(8)))] + [(r * 8 + k, r * 8 + (k + 1) % 8, (r + 1) * 8 + (k + 1) % 8, (r + 1) * 8 + k) for r in range(3) for k in range(8)] + [tuple(range(24, 32))]
    pc.add(V, F, [(v[0], v[2]) for v in V], mat, weights, 0, edge)


def finish(obs, ao_samples=12, ground=True):
    """Bake ambient occlusion and pack the game's vertex colour channels on every object."""
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = ao_samples; sc.cycles.device = "CPU"
    if sc.world is None: sc.world = bpy.data.worlds.new("ao")
    sc.world.light_settings.distance = 0.22
    top = max((ob.matrix_world @ Vector(c)).z for ob in obs for c in ob.bound_box) or 1
    for ob in obs:
        me = ob.data
        if "Col" not in me.color_attributes: me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
        if "AO" not in me.color_attributes: me.color_attributes.new("AO", "FLOAT_COLOR", "POINT")
        me.color_attributes.active_color = me.color_attributes["AO"]
        bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        if not me.materials: me.materials.append(material("cloth:808080"))
        try: bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
        except RuntimeError as e: print("AO bake failed", ob.name, e)
        n = len(me.vertices); ao = np.ones(n * 4); me.color_attributes["AO"].data.foreach_get("color", ao); ao = ao.reshape(-1, 4)[:, 0]

        def get(nm, d):
            a = me.attributes.get(nm)
            if a is None or a.domain != "POINT": return np.full(n, d)
            x = np.empty(n); a.data.foreach_get("value", x); return x
        sway, edge = get("sway", 0.0), get("edge", 0.0)
        hid = edge >= 1.5; edge = np.where(hid, edge - 2.0, edge); ao = np.where(hid, np.maximum(ao, 0.80), ao)   # points marked with 2 lie under another layer; their blackness would creep out from below its edge
        co = np.empty(n * 3); me.vertices.foreach_get("co", co); z = co.reshape(-1, 3)[:, 2] / top
        C = np.stack([np.clip(ao, 0, 1), np.clip(edge, 0, 1), np.clip(z, 0, 1), np.clip(sway, 0, 1)], 1)
        li = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", li)
        me.color_attributes["Col"].data.foreach_set("color_srgb", C[li].ravel())
        me.color_attributes.remove(me.color_attributes["AO"])
        for a in ("sway", "edge"):
            if a in me.attributes: me.attributes.remove(me.attributes[a])
        me.color_attributes.active_color = me.color_attributes["Col"]; me.color_attributes.render_color_index = 0
