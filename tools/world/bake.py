"""Joins kit pieces into finished buildings ahead of time and bakes soft occlusion into the vertices.

Output houses.bin (zlib): for each building and material, positions (float32x3), normals (int8x4), uvs (float32x2), colour (uint8x4), indices (uint32).
region.json gets, per building: {x,z,r,name,m:[[material, voff, vcount, ioff, icount]...], c:[collision boxes]}.
"""
import os, math, zlib, json, struct, numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); cache = {}


def read(f):
    """Mesh parts of a GLB: P, N, UV, C (0..1 or None), I, mat. Node transforms are applied; only the finest level of detail is kept."""
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); bin_ = b[28 + n:]; T = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; K = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}; out = []

    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); t = np.dtype(T[a["componentType"]]); k = K[a["type"]]; st = v.get("byteStride", 0)
        x = np.frombuffer(bin_, t, a["count"] * k, o).reshape(-1, k) if not st or st == t.itemsize * k else np.stack([np.frombuffer(bin_, t, k, o + q * st) for q in range(a["count"])]); return x.astype(np.float32) / np.iinfo(t).max if a.get("normalized") else x

    def walk(i, M):
        d = j["nodes"][i]; L = np.eye(4)
        if "matrix" in d: L = np.array(d["matrix"], float).reshape(4, 4).T
        else:
            x, y, z, w = d.get("rotation", [0, 0, 0, 1]); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); L[:3, :3] = R * np.array(d.get("scale", [1, 1, 1])); L[:3, 3] = d.get("translation", [0, 0, 0])
        M = M @ L
        if "mesh" in d and not d.get("name", "").endswith(("_L1", "_L2")) and not d.get("name", "").startswith("hitbox"):
            for p in j["meshes"][d["mesh"]]["primitives"]:
                A = p["attributes"]; P = acc(A["POSITION"]) @ M[:3, :3].T + M[:3, 3]; N = acc(A["NORMAL"]) @ np.linalg.inv(M[:3, :3]); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); out.append(dict(P=P, N=N, UV=acc(A["TEXCOORD_0"]) if "TEXCOORD_0" in A else np.zeros((len(P), 2)), C=acc(A["COLOR_0"]) if "COLOR_0" in A else None, I=acc(p["indices"]).reshape(-1), mat=j["materials"][p["material"]]["name"] if "material" in p else "stone:888888"))
        for c in d.get("children", []): walk(c, M)
    for r in j["scenes"][j.get("scene", 0)]["nodes"]: walk(r, np.eye(4))
    return out


def piece(k):
    """Every material part of a piece: (material, V, N, UV, C, I)."""
    if k not in cache:
        f = f"{ROOT}/assets/kits/{k}.glb"; f = f if os.path.exists(f) else f"{ROOT}/assets/models/{k}.glb"; out = []
        for p in read(f): c = p.get("C"); c = np.ones((len(p["P"]), 4), np.float32) if c is None else np.hstack([c[:, :3], np.ones((len(c), 1))]).astype(np.float32); out.append((p["mat"], p["P"].astype(np.float32), p["N"].astype(np.float32), p["UV"].astype(np.float32), c, p["I"].reshape(-1).astype(np.uint32)))
        cache[k] = out
    return cache[k]


def turn(yaw, s=1.0): a = math.radians(yaw); c, w = math.cos(a), math.sin(a); return np.array([[c, 0, w], [0, 1, 0], [-w, 0, c]], np.float32) * s


def occlusion(V, N, T, cell=0.16, reach=2.6, rays=26, seed=1, floor=True):
    """Ambient occlusion by marching rays through a voxel shell of the building."""
    r = np.random.default_rng(seed); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) * 0.5; n = np.clip((ar / (cell * cell) * 3).astype(int), 1, 4000); ix = np.repeat(np.arange(len(T)), n); u, v = r.random(len(ix)), r.random(len(ix)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; P = a[ix] + (b - a)[ix] * u[:, None] + (c - a)[ix] * v[:, None]
    lo = V.min(0) - 0.5; dim = np.ceil((V.max(0) + 0.5 - lo) / cell).astype(int) + 1; G = np.zeros(dim, bool); q = ((P - lo) / cell).astype(int); G[q[:, 0], q[:, 1], q[:, 2]] = True
    key = np.round(np.hstack([V * 20, N * 4])).astype(np.int32); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); p, nn = V[first], N[first]; occ = np.zeros(len(p)); steps = np.linspace(0.30, reach, 11)
    for k in range(rays):
        z = (k + 0.5) / rays; ph = k * 2.399963; d = np.array([math.cos(ph) * math.sqrt(1 - z * z), z, math.sin(ph) * math.sqrt(1 - z * z)]); d = nn * 0.55 + d * np.sign((nn @ d) + 1e-6)[:, None]; d /= np.linalg.norm(d, axis=1, keepdims=True); live = np.ones(len(p)); hit = np.zeros(len(p))
        for s in steps:
            g = ((p + nn * 0.14 + d * s - lo) / cell).astype(int); ok = ((g >= 0) & (g < dim)).all(1); h = np.zeros(len(p), bool); h[ok] = G[g[ok, 0], g[ok, 1], g[ok, 2]]
            if floor: h |= (p + d * s)[:, 1] < -0.05
            hit = np.maximum(hit, live * h * (1 - s / (reach * 1.25))); live = np.where(h, 0, live)
        occ += hit
    ao = np.clip(1 - occ / rays * 1.55, 0.12, 1) ** 1.25; return ao[inv]


SOLID = ("Wall_", "Stairs_", "Balcony", "Floor_", "Chimney", "Overhang", "Corner_ExteriorWide", "block", "Prop_Support")


def join(pieces, seed=1, skip_col=()):
    by, col = {}, []
    for q in pieces:
        k, x, y, z, yaw = q[:5]; s = q[5] if len(q) > 5 else 1.0; M = turn(yaw); R = M * s; o = np.array([x, y, z], np.float32); lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for m, V, N, U, Cc, I in piece(k):
            b = by.setdefault(m, [[], [], [], [], [], 0]); W = V @ R.T + o; b[0].append(W); b[1].append(N @ M.T); b[2].append(U); b[3].append(Cc); b[4].append(I + b[5]); b[5] += len(V); lo = np.minimum(lo, V.min(0)); hi = np.maximum(hi, V.max(0))
        n = k.split("/")[-1]
        if "Door_Round" in n and "Wall" in n or "Door_Flat" in n and "Wall" in n:
            for cx, w in ((-0.86, 0.3), (0.86, 0.3)): c = o + M @ np.array([cx, 1.5, -0.1]); col.append([*c.round(2).tolist(), w, 3.0, 0.4, yaw])
            c = o + M @ np.array([0, 2.75, -0.1]); col.append([*c.round(2).tolist(), 2.0, 0.6, 0.4, yaw])
        elif any(t in n for t in SOLID): c = o + M @ ((lo + hi) / 2 * s); e = np.maximum((hi - lo) * s, 0.14); col.append([*c.round(2).tolist(), *e.round(2).tolist(), yaw])
        elif n.startswith("Door_"): c = o + M @ ((lo + hi) / 2 * s); e = np.maximum((hi - lo) * s, 0.14); col.append([*c.round(2).tolist(), *e.round(2).tolist(), yaw])
        elif "Roof_Round" in n or "Roof_Tower" in n: col.append(["roof", *o.round(2).tolist(), float((hi - lo)[0] * s), float((hi - lo)[1] * s), float((hi - lo)[2] * s), yaw, float(lo[1] * s)])
    out = []; V = np.vstack([np.vstack(b[0]) for b in by.values()]); N = np.vstack([np.vstack(b[1]) for b in by.values()]); T, o = [], 0
    for b in by.values(): T.append(np.concatenate(b[4]).reshape(-1, 3) + o); o += b[5]
    ao = occlusion(V, N, np.vstack(T), seed=seed); o = 0
    for m, b in by.items(): c = np.vstack(b[3]); c[:, 0] *= ao[o:o + b[5]]; o += b[5]; out.append((m, np.vstack(b[0]), np.vstack(b[1]), np.vstack(b[2]), c, np.concatenate(b[4])))
    return out, col


def write(houses, path):
    """houses: [{x,z,r,p,...}] -> binary blob plus the light records kept in region.json"""
    blob, at, recs = [], 0, []
    def add(a): nonlocal at; b = a.tobytes(); b += b"\0" * (-len(b) % 4); blob.append(b); o = at; at += len(b); return o
    for i, h in enumerate(houses):
        parts, col = join(h["p"], seed=i + 1); M = []
        for m, V, N, U, Cc, I in parts: M.append([m, len(V), len(I), add(V.astype("<f4")), add(N.astype("<f4")), add(U.astype("<f4")), add((np.clip(Cc, 0, 1) * 255).astype(np.uint8)), add(I.astype("<u4"))])
        recs.append({**{k: v for k, v in h.items() if k != "p"}, "m": M, "c": col})
    raw = b"".join(blob); open(path, "wb").write(zlib.compress(raw, 7)); print("  buildings", len(houses), "verts", sum(m[1] for r in recs for m in r["m"]), "raw MB %.1f" % (len(raw) / 1e6), "packed MB %.1f" % (os.path.getsize(path) / 1e6)); return recs, len(raw)
