"""Film strips of skinned models without the engine. peek_anim.py OUT.png LIB_PREFIX [--view yaw,pitch] [--cell px] [--fit metres] model.glb clip[:t0,t1,...] ..."""
import sys, os, json, struct, math, numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "../anim")]
from PIL import Image, ImageDraw
from peek import ras
from glb import Glb, q2m
def lib(p):
    H = json.load(open(p + ".json")); R = np.fromfile(p + ".bin", "<f4"); M = json.load(open(p + "_meta.json")); return H, R, M
def model(p):
    g = Glb(p); out = []
    for nd in g.nodes:
        if "mesh" not in nd or "skin" not in nd: continue
        for pr in g.j["meshes"][nd["mesh"]]["primitives"]:
            A = pr["attributes"]; m = g.j["materials"][pr["material"]]["name"] if "material" in pr else "x:999999"; h = m.split(":")[1][:6] if ":" in m else "999999"
            try: c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255
            except ValueError: c = np.array([.75, .58, .48])
            out.append((g.acc(A["POSITION"]), g.acc(A["NORMAL"]), g.acc(pr["indices"]).ravel().astype(np.int64).reshape(-1, 3), c, m.startswith("glow"), g.acc(A["COLOR_0"])[:, 0] ** .4545 if "COLOR_0" in A else None, g.acc(A["JOINTS_0"]).astype(int), g.acc(A["WEIGHTS_0"])))
    return g, out
def pose(g, L, clip, t):
    H, R, M = L; c = H[clip]; f = min(int(round(t * c["fps"])), c["frames"] - 1); st = 3 + 4 * len(c["bones"]); row = R[c["offset"] + f * st:c["offset"] + (f + 1) * st]; q = {b: row[3 + i * 4:7 + i * 4] for i, b in enumerate(c["bones"])}; G = {}
    def go(i):
        if i in G: return G[i]
        n = g.name[i]; m = np.eye(4); m[:3, :3] = q2m(q[n] if n in q else g.R[i]); m[:3, 3] = (np.array(M["hip"]) + row[:3]) * 1.0 if n == "pelvis" else g.T[i]
        if n == "pelvis" and "leg" in M: m[:3, 3] = np.array(M["hip"]) * (g.T[i][2] / M["hip"][2]) + row[:3] * (g.T[i][2] / M["hip"][2])
        G[i] = (go(g.par[i]) if g.par[i] >= 0 else np.eye(4)) @ m; return G[i]
    ibm = g.acc(g.j["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1); return np.stack([go(i) @ ibm[k] for k, i in enumerate(g.joints)])
def frame(g, parts, J, size, yaw, pitch, fit, ground=True):
    y, p = math.radians(yaw), math.radians(pitch); V = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]]) @ np.array([[math.cos(y), 0, -math.sin(y)], [0, 1, 0], [math.sin(y), 0, math.cos(y)]]); img = np.full((size, size, 3), .22); zb = np.full((size, size), -1e9); s = size * .92 / fit; cy = fit * .42
    for P, N, F, col, gl, ao, j, w in parts:
        M = (J[j] * w[..., None, None]).sum(1); X = np.einsum("nij,nj->ni", M[:, :3, :3], P) + M[:, :3, 3]; Q = np.einsum("nij,nj->ni", M[:, :3, :3], N); X, Q = X @ V.T, Q @ V.T; X = np.stack([size / 2 + X[:, 0] * s, size / 2 - (X[:, 1] - cy) * s, X[:, 2]], -1); ras(X.astype(float), Q.astype(float), F, col.astype(float), ao if ao is not None else np.ones(len(P)), gl, img, zb)
    im = (img * 255).astype(np.uint8); gy = int(size / 2 + cy * s)
    if ground and 0 <= gy < size: im[gy, ::3] = (150, 130, 90)
    return im
if __name__ == "__main__":
    a = sys.argv[1:]; out, L = a.pop(0), lib(a.pop(0)); o = {}
    while a and a[0].startswith("--"): k = a.pop(0)[2:]; o[k] = a.pop(0)
    g, parts = model(a.pop(0)); yaw, pit = [float(x) for x in o.get("view", "60,8").split(",")]; cell = int(o.get("cell", 200)); fit = float(o.get("fit", 0)) or float(max(np.ptp(np.vstack([p[0] for p in parts]), 0)) * 1.35); rows = []
    for c in a:
        n, _, ts = c.partition(":"); H = L[0][n]; d = (H["frames"] - 1) / H["fps"]; ts = [float(x) for x in ts.split(",")] if ts else np.linspace(0, d, int(o.get("n", 8))); rows.append((n, ts))
    W = max(len(t) for _, t in rows); im = Image.new("RGB", (W * cell, len(rows) * cell)); dr = ImageDraw.Draw(im)
    for r, (n, ts) in enumerate(rows):
        for i, t in enumerate(ts): im.paste(Image.fromarray(frame(g, parts, pose(g, L, n, t), cell, yaw, pit, fit)), (i * cell, r * cell)); dr.text((i * cell + 4, r * cell + 3), f"{n} {t:.2f}", fill=(255, 240, 210))
    im.save(out)
