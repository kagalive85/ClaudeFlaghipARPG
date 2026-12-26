"""Minimal GLB skeleton and animation reader (numpy only)."""
import json, struct
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)


def q2m(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def m2q(M):
    """Rotation matrices (...,3,3) to quaternions xyzw."""
    M = np.asarray(M, float); K = np.zeros(M.shape[:-2] + (4, 4)); m = lambda i, j: M[..., i, j]
    K[..., 0, 0] = m(0, 0) - m(1, 1) - m(2, 2); K[..., 1, 1] = m(1, 1) - m(0, 0) - m(2, 2); K[..., 2, 2] = m(2, 2) - m(0, 0) - m(1, 1); K[..., 3, 3] = m(0, 0) + m(1, 1) + m(2, 2)
    K[..., 0, 1] = K[..., 1, 0] = m(0, 1) + m(1, 0); K[..., 0, 2] = K[..., 2, 0] = m(0, 2) + m(2, 0); K[..., 1, 2] = K[..., 2, 1] = m(1, 2) + m(2, 1)
    K[..., 0, 3] = K[..., 3, 0] = m(2, 1) - m(1, 2); K[..., 1, 3] = K[..., 3, 1] = m(0, 2) - m(2, 0); K[..., 2, 3] = K[..., 3, 2] = m(1, 0) - m(0, 1)
    w, v = np.linalg.eigh(K); q = v[..., :, 3]; return q * np.where(q[..., 3:] < 0, -1, 1)


def slerp(a, b, t):
    a, b = np.asarray(a, float), np.asarray(b, float); d = (a * b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.abs(d).clip(0, 1); th = np.arccos(d); s = np.sin(th); t = np.asarray(t)[..., None] if np.ndim(t) else t
    r = np.where(s < 1e-5, a + (b - a) * t, (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / np.maximum(s, 1e-9)); return r / np.linalg.norm(r, axis=-1, keepdims=True)


class Glb:
    def __init__(self, path):
        b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; self.j = json.loads(b[20:20 + n]); self.bin = b[20 + n + 8:]; j = self.j
        self.nodes = j["nodes"]; self.par = [-1] * len(self.nodes)
        for i, nd in enumerate(self.nodes):
            for c in nd.get("children", []): self.par[c] = i
        self.name = [nd.get("name", str(i)) for i, nd in enumerate(self.nodes)]
        self.T = np.array([nd.get("translation", [0, 0, 0]) for nd in self.nodes], float); self.R = np.array([nd.get("rotation", [0, 0, 0, 1]) for nd in self.nodes], float); self.S = np.array([nd.get("scale", [1, 1, 1]) for nd in self.nodes], float)
        self.order = []; seen = set()

        def go(i):
            if i in seen: return
            if self.par[i] >= 0: go(self.par[i])
            seen.add(i); self.order.append(i)
        for i in range(len(self.nodes)): go(i)
        sk = j["skins"][0]; self.joints = sk["joints"]; ibm = self.acc(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1); B = np.linalg.inv(ibm)
        self.rest = {}
        for k, i in enumerate(self.joints):
            R = B[k, :3, :3]; R = R / np.linalg.norm(R, axis=0); self.rest[self.name[i]] = (B[k, :3, 3], R)
        self.ix = {self.name[i]: i for i in range(len(self.nodes))}

    def acc(self, k):
        a = self.j["accessors"][k]; v = self.j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); c = NC[a["type"]]; dt = CT[a["componentType"]]
        x = np.frombuffer(self.bin, dt, a["count"] * c, o).reshape(a["count"], c).astype(float)
        return x / np.iinfo(dt).max if a.get("normalized") else x

    def clips(self): return {a["name"]: a for a in self.j.get("animations", [])}

    def sample(self, clip, fps=30):
        """Global joint positions and rotations over time: {name: (P[f,3], R[f,3,3])}."""
        a = self.clips()[clip]; smp = a["samplers"]; end = max(self.j["accessors"][s["input"]]["max"][0] for s in smp); n = max(2, int(round(end * fps)) + 1); t = np.linspace(0, end, n)
        T, R, S = np.repeat(self.T[None], n, 0), np.repeat(self.R[None], n, 0), np.repeat(self.S[None], n, 0)
        for c in a["channels"]:
            i = c["target"].get("node"); s = smp[c["sampler"]]; x = self.acc(s["input"])[:, 0]; y = self.acc(s["output"]); m = s.get("interpolation", "LINEAR")
            if m == "CUBICSPLINE": y = y.reshape(len(x), 3, -1)[:, 1]
            k = np.clip(np.searchsorted(x, t, "right") - 1, 0, max(len(x) - 2, 0)); k2 = np.minimum(k + 1, len(x) - 1); f = np.clip((t - x[k]) / np.maximum(x[k2] - x[k], 1e-9), 0, 1); f = np.zeros_like(f) if m == "STEP" else f; p = c["target"]["path"]
            if p == "rotation": R[:, i] = slerp(y[k], y[k2], f)
            elif p == "translation": T[:, i] = y[k] * (1 - f[:, None]) + y[k2] * f[:, None]
            elif p == "scale": S[:, i] = y[k] * (1 - f[:, None]) + y[k2] * f[:, None]
        GP, GR, GS = {}, {}, {}
        for i in self.order:
            p = self.par[i]; r = q2m(R[:, i])
            if p < 0: GP[i], GR[i], GS[i] = T[:, i], r, S[:, i]
            else: GP[i] = GP[p] + np.einsum("fij,fj->fi", GR[p], T[:, i] * GS[p]); GR[i] = GR[p] @ r; GS[i] = GS[p] * S[:, i]
        return {self.name[i]: (GP[i], GR[i]) for i in range(len(self.nodes))}, end
