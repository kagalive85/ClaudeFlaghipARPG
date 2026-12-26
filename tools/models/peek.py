"""Quick look at models without the engine. peek.py OUT.png [--view yaw,pitch] [--cell px] [--cols n] file.glb ...   Orthographic, lambert, coloured by material name."""
import sys, json, struct, math, numpy as np, numba as nb
from PIL import Image, ImageDraw
def load(p):
    b = open(p, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; out = []
    def acc(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; dt = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]; r = np.frombuffer(B, dt, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
        return r / 65535.0 if a.get("normalized") and dt == "<u2" else r
    for nd in J["nodes"]:
        if "mesh" not in nd or nd.get("name", "").endswith("_col"): continue
        t = np.array(nd.get("translation", [0, 0, 0]))
        for pr in J["meshes"][nd["mesh"]]["primitives"]:
            m = J["materials"][pr["material"]]["name"] if "material" in pr else "x:999999"; h = m.split(":")[1][:6] if ":" in m else "999999"
            try: c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255
            except ValueError: c = np.array([.75, .58, .48])
            C = acc(pr["attributes"]["COLOR_0"])[:, :3] ** 0.4545 if "COLOR_0" in pr["attributes"] else None
            if "NORMAL" not in pr["attributes"]: continue
            out.append((acc(pr["attributes"]["POSITION"]) + t, acc(pr["attributes"]["NORMAL"]), acc(pr["indices"]).ravel().astype(np.int64).reshape(-1, 3), c, m.split(":")[0] in ("glow",), C))
    return out
@nb.njit(cache=True)
def ras(P, N, F, col, ao, glow, img, zb):
    H, W = zb.shape; L = np.array([0.45, 0.65, 0.62]); L2 = np.array([-0.7, 0.2, -0.3])
    for f in range(F.shape[0]):
        a, b, c = F[f]; x0, y0, x1, y1, x2, y2 = P[a, 0], P[a, 1], P[b, 0], P[b, 1], P[c, 0], P[c, 1]; d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(d) < 1e-9: continue
        for y in range(max(0, int(min(y0, y1, y2))), min(H - 1, int(max(y0, y1, y2)) + 1) + 1):
            for x in range(max(0, int(min(x0, x1, x2))), min(W - 1, int(max(x0, x1, x2)) + 1) + 1):
                u = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / d; v = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / d
                if u < 0 or v < 0 or u + v > 1: continue
                w = 1 - u - v; z = w * P[a, 2] + u * P[b, 2] + v * P[c, 2]
                if z <= zb[y, x]: continue
                zb[y, x] = z; n0 = w * N[a, 0] + u * N[b, 0] + v * N[c, 0]; n1 = w * N[a, 1] + u * N[b, 1] + v * N[c, 1]; n2 = w * N[a, 2] + u * N[b, 2] + v * N[c, 2]; l = max(0.0, n0 * L[0] + n1 * L[1] + n2 * L[2]) * 0.85 + max(0.0, n0 * L2[0] + n1 * L2[1] + n2 * L2[2]) * 0.35 + 0.28; q = w * ao[a] + u * ao[b] + v * ao[c]
                for k in range(3): img[y, x, k] = min(1.0, col[k] * (1.25 if glow else l * q * 1.15))
def shot(parts, size=300, yaw=35, pitch=12, fit=None):
    y, p = math.radians(yaw), math.radians(pitch); R = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]]) @ np.array([[math.cos(y), 0, -math.sin(y)], [0, 1, 0], [math.sin(y), 0, math.cos(y)]]); Q = [(a[0] @ R.T, a[1] @ R.T, a[2], a[3], a[4], a[5]) for a in parts]; A = np.vstack([q[0] for q in Q]); lo, hi = A.min(0), A.max(0); s = size * .92 / (fit or max(hi[0] - lo[0], hi[1] - lo[1], 1e-6)); c = (lo + hi) / 2; img = np.full((size, size, 3), .20); img[:] = np.linspace(.30, .16, size)[:, None, None]; zb = np.full((size, size), -1e9)
    for P, N, F, col, g, C in Q: X = np.stack([size / 2 + (P[:, 0] - c[0]) * s, size / 2 - (P[:, 1] - c[1]) * s, P[:, 2]], -1); ras(X.astype(np.float64), N.astype(np.float64), F, col.astype(np.float64), (C[:, 0] if C is not None else np.ones(len(P))).astype(np.float64), g, img, zb)
    return (img * 255).astype(np.uint8)
if __name__ == "__main__":
    a = sys.argv[1:]; out = a.pop(0); o = {}; fs = []
    while a:
        x = a.pop(0)
        if x.startswith("--"): o[x[2:]] = a.pop(0)
        else: fs.append(x)
    vs = [tuple(float(t) for t in v.split(",")) for v in o.get("view", "35,12").split(";")]; cell = int(o.get("cell", 220)); T = [(f, v) for f in fs for v in vs]; cols = int(o.get("cols", 8)); rows = math.ceil(len(T) / cols); im = Image.new("RGB", (cols * cell, rows * cell)); dr = ImageDraw.Draw(im); memo = {}
    for i, (f, v) in enumerate(T):
        if f not in memo: memo[f] = load(f)
        im.paste(Image.fromarray(shot(memo[f], cell, *v)), ((i % cols) * cell, (i // cols) * cell)); dr.text(((i % cols) * cell + 4, (i // cols) * cell + 3), f.split("/")[-1][:-4], fill=(255, 240, 210))
    im.save(out)
