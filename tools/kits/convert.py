"""Turns the Quaternius MegaKits (CC0) into lean GLB files: no embedded pictures, trees with three detail levels.
Leaf cards are thinned and enlarged for distance, trunks are simplified by clustering."""
import json, os, sys, glob, struct
import numpy as np
from PIL import Image
R = "/opt/assets/raw/kits"; ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); OUT = os.path.join(ROOT, "assets/kits"); TEX = os.path.join(ROOT, "assets/textures/kits")
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)


def read(f):
    j = json.load(open(f)); bufs = [open(os.path.join(os.path.dirname(f), b["uri"]), "rb").read() for b in j["buffers"]]

    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; d = CT[a["componentType"]]; n = NC[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); s = v.get("byteStride", 0); sz = np.dtype(d).itemsize * n
        if s and s != sz: b = np.frombuffer(bufs[v["buffer"]], np.uint8, count=s * (a["count"] - 1) + sz, offset=o); x = np.stack([b[k * s:k * s + sz] for k in range(a["count"])]).tobytes(); x = np.frombuffer(x, d)
        else: x = np.frombuffer(bufs[v["buffer"]], d, count=a["count"] * n, offset=o)
        x = x.reshape(-1, n); return x.astype(np.float32) / np.iinfo(d).max if a.get("normalized") else x

    def mat(n):
        if "matrix" in n: return np.array(n["matrix"]).reshape(4, 4).T
        t, q, s = n.get("translation", [0, 0, 0]), n.get("rotation", [0, 0, 0, 1]), n.get("scale", [1, 1, 1]); x, y, z, w = q; M = np.eye(4); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(s); M[:3, 3] = t; return M
    out = []

    def walk(i, M):
        n = j["nodes"][i]; M = M @ mat(n)
        if "mesh" in n:
            for p in j["meshes"][n["mesh"]]["primitives"]:
                A = {k: acc(v) for k, v in p["attributes"].items()}; P = A["POSITION"].astype(np.float64) @ M[:3, :3].T + M[:3, 3]; N = A["NORMAL"].astype(np.float64) @ np.linalg.inv(M[:3, :3]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; I = acc(p["indices"]).ravel().astype(np.int64)
                if np.linalg.det(M[:3, :3]) < 0: I = I.reshape(-1, 3)[:, ::-1].ravel()
                out.append(dict(mat=j["materials"][p["material"]]["name"] if "material" in p else "none", P=P, N=N, UV=A.get("TEXCOORD_0", np.zeros((len(P), 2))).astype(np.float64), C=A.get("COLOR_0"), I=I))
        for c in n.get("children", []): walk(c, M)
    for r in j["scenes"][j.get("scene", 0)]["nodes"]: walk(r, np.eye(4))
    m = {}  # join primitives that share a material
    for p in out:
        if p["mat"] not in m: m[p["mat"]] = p; continue
        q = m[p["mat"]]; o = len(q["P"]); q["I"] = np.r_[q["I"], p["I"] + o]
        for k in ("P", "N", "UV"): q[k] = np.vstack([q[k], p[k]])
        q["C"] = np.vstack([q["C"], p["C"]]) if q["C"] is not None and p["C"] is not None else None
    return list(m.values())


def parts(p):
    """Connected component label per triangle (vertices welded by position)."""
    _, w = np.unique(np.round(p["P"], 4), axis=0, return_inverse=True); w = w.ravel(); T = w[p["I"].reshape(-1, 3)]; par = np.arange(w.max() + 1)

    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, c in T:
        ra, rb, rc = find(a), find(b), find(c); m = min(ra, rb, rc); par[ra] = par[rb] = par[rc] = m
    return np.array([find(a) for a in T[:, 0]])


def thin(p, keep, grow, seed=1):
    lab = parts(p); u = np.unique(lab); r = np.random.default_rng(seed); ks = set(u[r.random(len(u)) < keep].tolist()); T = p["I"].reshape(-1, 3); sel = np.array([l in ks for l in lab]); P = p["P"].copy(); T = T[sel]; L = lab[sel]; done = np.zeros(len(P), bool)
    for l in np.unique(L): v = np.unique(T[L == l]); c = P[v].mean(0); P[v] = c + (P[v] - c) * grow
    return compact(dict(p, P=P, I=T.ravel()))


def cluster(p, cell):
    """Vertex clustering that keeps UV seams apart, good enough for distant trunks and rocks."""
    k = np.concatenate([np.round(p["P"] / cell), np.round(p["UV"] * 1.5)], 1); _, f, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); n = len(f); cnt = np.bincount(inv, minlength=n)[:, None]; av = lambda a: np.stack([np.bincount(inv, a[:, i], n) for i in range(a.shape[1])], 1) / cnt
    T = inv[p["I"].reshape(-1, 3)]; ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); T = np.unique(np.sort(T[ok], 1), axis=0, return_index=True)[1]; T = inv[p["I"].reshape(-1, 3)][ok][T]; N = av(p["N"]); return compact(dict(p, P=av(p["P"]), N=N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9), UV=av(p["UV"]), C=None if p["C"] is None else av(p["C"].astype(float)), I=T.ravel()))


def compact(p):
    u, inv = np.unique(p["I"], return_inverse=True); return dict(p, P=p["P"][u], N=p["N"][u], UV=p["UV"][u], C=None if p["C"] is None else p["C"][u], I=inv.ravel())


def puff(p, amount=0.75):
    """Bend leaf normals outward from the crown so canopies light as soft volumes."""
    c = p["P"].mean(0) - [0, np.ptp(p["P"][:, 1]) * 0.22, 0]; d = p["P"] - c; s = np.ptp(p["P"], axis=0) * 0.5 + 1e-6; d = d / s; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; n = d * amount + p["N"] * (1 - amount); r = np.linalg.norm((p["P"] - c) / s, axis=1); ao = np.clip(0.35 + 0.65 * (r / 1.05) ** 1.4, 0, 1); h = (p["P"][:, 1] - p["P"][:, 1].min()) / np.ptp(p["P"][:, 1]); return dict(p, N=n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9), C=np.stack([ao, h, r / max(r.max(), 1e-6), np.ones_like(r)], 1))


def write(path, lods):
    """lods: {name: [prims]}"""
    b = bytearray(); j = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[]); mats = {}

    def put(a, tgt, typ, comp, mm=False, norm=False):
        while len(b) % 4: b.append(0)
        j["bufferViews"].append(dict(buffer=0, byteOffset=len(b), byteLength=a.nbytes, target=tgt)); b.extend(a.tobytes()); d = dict(bufferView=len(j["bufferViews"]) - 1, componentType=comp, count=len(a), type=typ)
        if mm: d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        if norm: d["normalized"] = True
        j["accessors"].append(d); return len(j["accessors"]) - 1
    for nm, ps in lods.items():
        pr = []
        for p in ps:
            if not len(p["I"]): continue
            if p["mat"] not in mats: mats[p["mat"]] = len(mats); j["materials"].append(dict(name=p["mat"], doubleSided=True))
            at = dict(POSITION=put(p["P"].astype(np.float32), 34962, "VEC3", 5126, True), NORMAL=put(p["N"].astype(np.float32), 34962, "VEC3", 5126), TEXCOORD_0=put(p["UV"].astype(np.float32), 34962, "VEC2", 5126))
            if p["C"] is not None: c = p["C"][:, :4] if p["C"].shape[1] >= 4 else np.hstack([p["C"], np.ones((len(p["C"]), 1))]); at["COLOR_0"] = put((np.clip(c, 0, 1) * 255).astype(np.uint8), 34962, "VEC4", 5121, norm=True)
            I = p["I"]; pr.append(dict(attributes=at, indices=put(I.astype(np.uint16 if len(p["P"]) < 65535 else np.uint32), 34963, "SCALAR", 5123 if len(p["P"]) < 65535 else 5125), material=mats[p["mat"]]))
        j["meshes"].append(dict(name=nm, primitives=pr)); j["nodes"].append(dict(name=nm, mesh=len(j["meshes"]) - 1)); j["scenes"][0]["nodes"].append(len(j["nodes"]) - 1)
    while len(b) % 4: b.append(0)
    j["buffers"] = [dict(byteLength=len(b))]; s = json.dumps(j, separators=(",", ":")).encode(); s += b" " * (-len(s) % 4); open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(s) + len(b)) + struct.pack("<II", len(s), 0x4E4F534A) + s + struct.pack("<II", len(b), 0x004E4942) + bytes(b))


LEAF = ("Leaves", "Flowers")
if __name__ == "__main__":
    only = sys.argv[1:] or ["nature", "village", "props", "textures"]; info = {}
    for k, src in (("nature", "stylized-nature"), ("village", "medieval-village"), ("props", "fantasy-props")):
        if k not in only: continue
        os.makedirs(f"{OUT}/{k}", exist_ok=True)
        for f in sorted(glob.glob(f"{R}/{src}-megakit/**/*.gltf", recursive=True)):
            n = os.path.basename(f)[:-5]; ps = read(f); lods = {n: ps}
            if "Tree" in n or n.startswith("Pine") or n.startswith("Bush"):
                ps = [puff(p) if p["mat"].startswith(LEAF) else p for p in ps]; H = max(p["P"][:, 1].max() for p in ps); lods = {n + "_L0": ps, n + "_L1": [thin(p, 0.5, 1.38) if p["mat"].startswith(LEAF) else cluster(p, H * 0.018) for p in ps], n + "_L2": [thin(p, 0.17, 2.1) if p["mat"].startswith(LEAF) else cluster(p, H * 0.045) for p in ps]}
            elif n.startswith("Rock_"): lods = {n + "_L0": ps, n + "_L1": ps, n + "_L2": [cluster(p, 0.45) for p in ps]}
            write(f"{OUT}/{k}/{n}.glb", lods); info[n] = {a: sum(len(p["I"]) // 3 for p in q) for a, q in lods.items()} if len(lods) > 1 else 0
    print({k: list(v.values()) for k, v in info.items() if v})
    if "textures" in only:
        os.makedirs(TEX, exist_ok=True); seen = set()
        for f in glob.glob(f"{R}/**/*.png", recursive=True):
            n = os.path.basename(f)
            if n in seen or "Preview" in f or "/FBX" in f and "nature" not in f: continue
            seen.add(n); im = Image.open(f); s = min(1024, max(im.size)); a = "A" in im.mode and np.array(im.convert("RGBA"))[..., 3].min() < 250
            if a:
                x = np.array(im.convert("RGBA")).astype(np.float32); w = (x[..., 3:] > 40); c = (x[..., :3] * w).sum((0, 1)) / max(w.sum(), 1); from PIL import ImageFilter
                rgb = np.where(w, x[..., :3], c); y = rgb.copy(); ww = w.astype(np.float32)
                for r in (2, 5, 14): g = lambda q: np.stack([np.array(Image.fromarray(q[..., i].astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))) for i in range(q.shape[-1])], -1).astype(np.float32); bw = g(w * 255.0); bc = g(x[..., :3] * w); y = np.where(~w & (bw > 6) & (ww < 0.5), np.clip(bc / np.maximum(bw / 255, 1e-3), 0, 255), y); ww = np.maximum(ww, bw > 6)
                im = Image.fromarray(np.concatenate([y, x[..., 3:]], -1).astype(np.uint8), "RGBA").resize((s, s), Image.LANCZOS); im.save(f"{TEX}/{n}")
            else: im = im.convert("RGB").resize((s, s), Image.LANCZOS); im.save(f"{TEX}/{n[:-4]}.jpg", quality=92) if "Normal" not in n or "Bark" not in n else im.save(f"{TEX}/{n[:-4]}.jpg", quality=95)
        print(len(seen), "textures")
    os.system(f"du -sh {OUT}/* {TEX}")
