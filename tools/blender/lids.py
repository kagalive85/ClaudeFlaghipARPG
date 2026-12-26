"""Two things a face needs that the exporter leaves out. Usage: lids.py model.glb …   (cast.py calls fix() on everything it writes)
1. Eyelids are baked while the eyes are open, folded away in the dark, and would look like holes when they close: the skin that moves in a blink is brightened.
2. Every expression gets the surface directions that belong to it, so that light sees a smile, a frown and a closed eye."""
import json, struct, sys
import numpy as np
SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}; KIND = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def view(g, blob, i):
    """A writable numpy window on accessor i, or None when its values are packed sparsely."""
    a = g["accessors"][i]; n = WIDE[a["type"]]; dt = np.dtype(KIND[a["componentType"]])
    if "bufferView" not in a: return None
    v = g["bufferViews"][a["bufferView"]]; st = v.get("byteStride", n * dt.itemsize); off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.ndarray((a["count"], n), dt, blob, off, (st, dt.itemsize))


def moves(g, blob, i):
    a = g["accessors"][i]; n = WIDE[a["type"]]; w = view(g, blob, i); d = np.zeros((a["count"], n)) if w is None else w.astype(float)
    if "sparse" in a:
        s = a["sparse"]; m = s["count"]; q = s["indices"]; v = g["bufferViews"][q["bufferView"]]; ix = np.frombuffer(blob, KIND[q["componentType"]], m, v.get("byteOffset", 0) + q.get("byteOffset", 0))
        q = s["values"]; v = g["bufferViews"][q["bufferView"]]; d = d.copy(); d[ix] = np.frombuffer(blob, "<f4", m * n, v.get("byteOffset", 0) + q.get("byteOffset", 0)).reshape(m, n)
    return d


def turn(P, F, W):
    """Smooth surface directions of a mesh whose seams are welded by W."""
    Q = P[F]; n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); N = np.zeros((W.max() + 1, 3))
    for k in range(3): np.add.at(N, W[F[:, k]], n)
    return (N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20))[W]


def fix(path, light=0.86):
    raw = open(path, "rb").read(); L = struct.unpack("<I", raw[12:16])[0]; g = json.loads(raw[20:20 + L]); blob = bytearray(raw[20 + L + 8:]); done = 0; add = []

    def put(a, target=None):
        while len(blob) + sum(len(x) for x in add) & 3: add.append(b"\0")
        v = dict(buffer=0, byteOffset=len(blob) + sum(len(x) for x in add), byteLength=a.nbytes); add.append(a.tobytes()); g["bufferViews"].append(v); return len(g["bufferViews"]) - 1
    for me in g.get("meshes", []):
        names = me.get("extras", {}).get("targetNames", [])
        for p in me["primitives"]:
            T = p.get("targets", []); mat = g["materials"][p["material"]]["name"] if "material" in p else ""
            if not T or not mat.startswith("skin") or "NORMAL" in T[0]: continue
            D = [moves(g, blob, t["POSITION"]) for t in T]; ix = [i for i, n in enumerate(names) if n.startswith("eyeBlink") and i < len(T)]
            if ix and "COLOR_0" in p["attributes"]:
                d = np.max([np.linalg.norm(D[i], axis=1) for i in ix], 0); w = np.clip((d - 0.0012) / 0.0040, 0, 1); C = view(g, blob, p["attributes"]["COLOR_0"]); top = 1.0 if C.dtype.kind == "f" else np.iinfo(C.dtype).max
                r = C[:, 0].astype(float) / top; want = np.maximum(r, light ** 2.2 * w); done += int((want > r + 1e-4).sum()); C[:, 0] = (want * top).round().astype(C.dtype) if C.dtype.kind != "f" else want
            P = view(g, blob, p["attributes"]["POSITION"]).astype(float); F = view(g, blob, p["indices"]).astype(int).reshape(-1, 3); _, W = np.unique(np.round(P * 2e5).astype(np.int64), axis=0, return_inverse=True); W = W.ravel(); n0 = turn(P, F, W)
            for t, d in zip(T, D):
                dn = turn(P + d, F, W) - n0; hit = np.flatnonzero(np.linalg.norm(dn, axis=1) > 0.006)
                if len(hit) == 0: hit = np.array([0])
                val = dn[hit].astype("<f4"); a = dict(componentType=5126, count=len(P), type="VEC3", sparse=dict(count=len(hit), indices=dict(bufferView=put(hit.astype("<u2")), componentType=5123), values=dict(bufferView=put(val)))); g["accessors"].append(a); t["NORMAL"] = len(g["accessors"]) - 1
    if done or add:
        body = bytes(blob) + b"".join(add); body += b"\0" * (-len(body) % 4); g["buffers"][0]["byteLength"] = len(body); js = json.dumps(g, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
        open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(body)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(body), b"BIN\0") + body)
    return done


if __name__ == "__main__":
    for f in sys.argv[1:]: print(f.split("/")[-1], fix(f), "lid points")
