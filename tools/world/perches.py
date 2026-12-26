"""Where a crow can sit: the true tops of fences, gravestones, statues, scarecrows and roofs, measured on the models themselves.
Run after the regions are built: perches.py   writes data/perches.json {"models": {name: [[x, y, z] ...]}, "houses": {region: [[x, y, z] ...]}}  (in the model; a fourth number is 1 when the bird should face along z, 0 along x. Roofs: x, y above the ground at the middle of the house, z, yaw, middle x, middle z)"""
import os, json, zlib, math, numpy as np, numba as nb, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = HERE + "/../../"
WANT = {"village/Prop_WoodenFence_Extension1": 2, "make/drywall": 2, "make/headstone_1": 1, "make/headstone_2": 1, "make/headstone_3": 1, "make/headstone_4": 1, "make/headstone_5": 1, "make/standing_stone": 1, "make/scarecrow": 3, "make/signpost": 1, "make/lamp": 1, "make/haybale": 1,
        "make/well": 2, "make/ruin_wall": 2, "make/ruin_arch": 2, "make/war_banner": 1, "make/washing": 2, "make/spears": 1, "make/barrow": 0, "fae/statue": 1, "wait/bridge_statue": 1, "wait/sign": 1, "wait/arch": 2, "wait/lamp": 1, "noon/ballista": 2, "noon/pillar_broken": 1, "noon/obelisk": 1, "noon/arch": 2, "noon/bags": 1, "noon/banner_red": 1, "noon/banner_blue": 1, "village/Prop_Wagon": 2, "make/market": 2, "noon/shield_noon": 0}

@nb.njit(cache=True)
def rain(V, F, x0, z0, s, w, d):
    """Height of the topmost surface over a grid."""
    H = np.full((w, d), -1e9)
    for t in range(len(F)):
        a, b, c = V[F[t, 0]], V[F[t, 1]], V[F[t, 2]]; D = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
        if abs(D) < 1e-12: continue
        i0 = max(0, int(math.ceil((min(a[0], b[0], c[0]) - x0) / s))); i1 = min(w - 1, int((max(a[0], b[0], c[0]) - x0) / s)); k0 = max(0, int(math.ceil((min(a[2], b[2], c[2]) - z0) / s))); k1 = min(d - 1, int((max(a[2], b[2], c[2]) - z0) / s))
        for i in range(i0, i1 + 1):
            x = x0 + i * s
            for k in range(k0, k1 + 1):
                z = z0 + k * s; u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / D; v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / D
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6: H[i, k] = max(H[i, k], a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]))
    return H

def seats(V, F, n, s=0.015, low=0.80, apart=0.5, ground=0.35):
    """The n best places to stand: high, and level under both feet."""
    if n == 0 or len(F) == 0: return []
    lo, hi = V.min(0), V.max(0); s = max(s, max(hi[0] - lo[0], hi[2] - lo[2]) / 700); w, d = int((hi[0] - lo[0]) / s) + 3, int((hi[2] - lo[2]) / s) + 3; H = rain(V.astype(np.float64), F.astype(np.int64), lo[0] - s, lo[2] - s, s, w, d); top = H.max(); r = max(1, int(round(0.030 / s))); P = []
    ok = H > max(top * low if top < 6 else top - 1.2, ground); I, K = np.nonzero(ok)
    # under the feet: a small cross, 3 cm wide
    def at(i, k): i = np.clip(i, 0, w - 1); k = np.clip(k, 0, d - 1); return H[i, k]
    G = np.stack([at(I, K), at(I + r, K), at(I - r, K)]); along = np.stack([at(I, K), at(I, K + r), at(I, K - r)]); q = np.where((np.ptp(G, axis=0) < np.ptp(along, axis=0))[None], G, along); rough = np.ptp(q, axis=0); y = np.sort(q, axis=0)[1]; score = y - rough * 6.0; order = np.argsort(-score); side = np.ptp(G, axis=0) < np.ptp(along, axis=0)
    for o in order:
        if len(P) >= n: break
        if rough[o] > 0.05: continue
        x, z = lo[0] - s + I[o] * s, lo[2] - s + K[o] * s
        if all(math.hypot(x - p[0], z - p[2]) > apart for p in P): P.append([round(float(x), 3), round(float(y[o]) - 0.004, 3), round(float(z), 3), 1 if side[o] else 0])
    return P

def glb(k):
    for d in ("kits", "models"):
        p = f"{ROOT}assets/{d}/{k}.glb"
        if os.path.exists(p):
            S = trimesh.load(p, process=False); V, F, n = [], [], 0
            for node in S.graph.nodes_geometry:
                T, g = S.graph[node]; g = S.geometry[g]
                if any(e in (node + str(g)).lower() for e in ("hitbox", "_lod")) or "_lod" in node.lower(): continue
                V.append(np.asarray(g.vertices) @ T[:3, :3].T + T[:3, 3]); F.append(np.asarray(g.faces) + n); n += len(g.vertices)
            return np.vstack(V), np.vstack(F)
    return np.zeros((0, 3)), np.zeros((0, 3), int)

if __name__ == "__main__":
    M = {}
    for k, n in WANT.items():
        V, F = glb(k)
        if n and len(V): M[k] = seats(V, F, n, low=0.55 if k in ("make/washing", "make/scarecrow", "noon/ballista", "village/Prop_Wagon", "make/market", "make/well") else 0.80); print(k, "height %.2f" % V[:, 1].max(), M[k])
    R = {}
    for r in ("amberwold", "waiting"):
        D = json.load(open(f"{ROOT}assets/world/{r}/region.json")); R[r] = []
        if not D.get("houses"): continue
        B = zlib.decompress(open(f"{ROOT}assets/world/{r}/houses.bin", "rb").read())
        for h in D["houses"]:
            V, F, n = [], [], 0
            for m in h["m"]: v = np.frombuffer(B, "<f4", m[1] * 3, m[3]).reshape(-1, 3); V.append(v); F.append(np.frombuffer(B, "<u4", m[2], m[7]).reshape(-1, 3).astype(int) + n); n += m[1]
            c, s = math.cos(math.radians(h["r"])), math.sin(math.radians(h["r"]))
            for p in seats(np.vstack(V), np.vstack(F), 3, apart=1.7): R[r].append([round(h["x"] + p[0] * c + p[2] * s, 3), p[1], round(h["z"] - p[0] * s + p[2] * c, 3), h["r"] + 90 * (1 - p[3]), h["x"], h["z"]])
        print(r, "roofs", R[r][:4], len(R[r]))
    json.dump({"models": M, "houses": R}, open(ROOT + "data/perches.json", "w"), separators=(",", ":"))
