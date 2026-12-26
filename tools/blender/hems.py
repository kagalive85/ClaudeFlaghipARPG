"""Measures the finished models for src/actors/hem.gd -> data/hems.json: how far the cloth of skirts, coat tails and cloaks hangs inside its bone
chains, and how thick the legs are in their boots and plates. With it the chains are kept so far out that the cloth itself clears the leg.   python3 tools/blender/hems.py"""
import json, struct, re, glob, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load(f):
    d = open(f, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; J = json.loads(d[20:20 + n]); B = d[20 + n + 8:]

    def acc(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); c = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        r = np.frombuffer(B, {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]], a["count"] * c, o).reshape(-1, c); return r / {5123: 65535.0, 5121: 255.0}[a["componentType"]] if a.get("normalized") else r
    if not J.get("skins"): return None
    sk = J["skins"][0]; ibm = acc(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1); names = [J["nodes"][j]["name"] for j in sk["joints"]]; P, Q, W = [], [], []
    for m in J["meshes"]:
        for p in m["primitives"]:
            A = p["attributes"]
            if "JOINTS_0" in A: P.append(acc(A["POSITION"]).astype(float)); Q.append(acc(A["JOINTS_0"]).astype(int)); W.append(acc(A["WEIGHTS_0"]).astype(float))
    return names, {k: np.linalg.inv(m)[:3, 3] for k, m in zip(names, ibm)}, np.concatenate(P), np.concatenate(Q), np.concatenate(W)


LEG = (("thigh_", "calf_", 0.45), ("calf_", "foot_", 0.0), ("calf_", "foot_", 0.35), ("calf_", "foot_", 0.75))   # the places in hem.gd


def legs(names, pos, P, J, W):
    """The clothed leg around these places as circles: where the middle lies, seen from the bone, and the radius. Eight of them, left leg first; radius 0 where this piece has nothing."""
    row = []
    for s in "lr":
        Q = P[(W * np.isin(J, [i for i, n in enumerate(names) if n in ("thigh_" + s, "calf_" + s, "foot_" + s, "ball_" + s)])).sum(1) > 0.6]
        for a, b, t in LEG:
            o, e = pos[a + s], pos[b + s]; d = (e - o) / np.linalg.norm(e - o); c = o + (e - o) * t; x = (Q - c) @ d; m = (np.abs(x) < 0.035) & (np.linalg.norm(Q - c, axis=1) < 0.25)
            if m.sum() < 9: row.append([0, 0, 0, 0]); continue
            F = Q[m] - c - x[m, None] * d; u = np.cross(d, [0, 0, 1.0]); u /= np.linalg.norm(u); v = np.cross(d, u); q = np.stack([F @ u, F @ v], 1); mid = (np.percentile(q, 1.5, 0) + np.percentile(q, 98.5, 0)) / 2
            row.append([round(float(k), 3) for k in (*(u * mid[0] + v * mid[1]), np.percentile(np.linalg.norm(q - mid, axis=1), 97))])
    return row


out = {}
for f in sorted(glob.glob(ROOT + "/assets/characters/*.glb") + glob.glob(ROOT + "/assets/characters/gear/*.glb")):
    g = load(f)
    if g is None: continue
    names, pos, P, J, W = g; roots = sorted({re.sub(r"_\d+$", "", n) for n in names if re.match(r"(skirt|coat|cloak)_\d+_\d+$", n)})
    base = os.path.basename(f)[:-4]
    if "pelvis" not in pos or "calf_l" not in pos: continue
    if base.startswith(("legs_", "feet_")): out[base] = dict(legs=legs(names, pos, P, J, W)); continue
    if not roots or base.startswith(("head_", "hands_")): continue
    c = pos["pelvis"]; row = {}; thick = legs(names, pos, P, J, W)
    for r in roots:
        segs = [n for n in names if re.match(re.escape(r) + r"_\d+$", n)]
        if len(segs) < 2: continue
        X = np.array([pos[n] for n in segs]); X = np.vstack([X, 2 * X[-1] - X[-2]]) - c; u = X[-2] * [1, 0, 1]; u /= np.linalg.norm(u); side = np.cross([0, 1, 0], u); ids = [names.index(n) for n in segs]; w = (W * np.isin(J, ids)).sum(1); q = P[w > 0.25] - c; q = q[np.abs(q @ side) < 0.05]
        if len(q) < 3: continue
        low = np.sort(q[:, 1])[: max(3, len(q) // 50)].mean(); h = q[(q[:, 1] < low + 0.07)]; rad = np.interp(-h[:, 1], -X[:, 1], X @ u); t = float(np.clip((X[0, 1] - low) / (X[0, 1] - X[-1, 1]), 0.4, 1.0))   # chain and cloth compared at the same height, near the hem
        d = float(np.percentile(rad - h @ u, 85)) / t; row[r] = round(min(max(d, 0.0), 0.12), 3)
    row = {k: v for k, v in row.items() if v > 0.003}
    if max(q[3] for q in thick) > 0: row["legs"] = thick
    if row: out[base] = row
json.dump(out, open(ROOT + "/data/hems.json", "w"), separators=(",", ":")); print("HEMS", len(out))
if __import__("sys").argv[1:]:
    for k, v in out.items(): print("  %-18s legs %-50s slack %s" % (k, " ".join("%.3f(%+.3f)" % (q[3], q[2]) for q in v.get("legs", [])[:4]), " ".join("%s %.3f" % q for q in v.items() if q[0] != "legs")[:150]))
