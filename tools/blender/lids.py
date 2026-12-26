"""Eyelids are baked while the eyes are open, folded away in the dark, and would look like holes when they close.
Brightens the baked shading of exactly the skin that moves in a blink. Usage: lids.py model.glb …   (cast.py calls fix() on everything it writes)"""
import json, struct, sys
import numpy as np
SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}; KIND = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def view(g, blob, i):
    """A writable numpy window on accessor i, or None when its values are packed sparsely."""
    a = g["accessors"][i]; n = WIDE[a["type"]]; dt = np.dtype(KIND[a["componentType"]])
    if "bufferView" not in a: return None
    v = g["bufferViews"][a["bufferView"]]; st = v.get("byteStride", n * dt.itemsize); off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.ndarray((a["count"], n), dt, blob, off, (st, dt.itemsize))


def moved(g, blob, i):
    a = g["accessors"][i]; n = WIDE[a["type"]]; w = view(g, blob, i); d = np.zeros((a["count"], n)) if w is None else w.astype(float)
    if "sparse" in a:
        s = a["sparse"]; m = s["count"]; q = s["indices"]; v = g["bufferViews"][q["bufferView"]]; ix = np.frombuffer(blob, KIND[q["componentType"]], m, v.get("byteOffset", 0) + q.get("byteOffset", 0))
        q = s["values"]; v = g["bufferViews"][q["bufferView"]]; d = d.copy(); d[ix] = np.frombuffer(blob, "<f4", m * n, v.get("byteOffset", 0) + q.get("byteOffset", 0)).reshape(m, n)
    return np.linalg.norm(d, axis=1)


def fix(path, light=0.86):
    raw = open(path, "rb").read(); L = struct.unpack("<I", raw[12:16])[0]; g = json.loads(raw[20:20 + L]); blob = bytearray(raw[20 + L + 8:]); done = 0
    for me in g.get("meshes", []):
        names = me.get("extras", {}).get("targetNames", [])
        for p in me["primitives"]:
            T = p.get("targets", []); ix = [i for i, n in enumerate(names) if n.startswith("eyeBlink") and i < len(T)]; mat = g["materials"][p["material"]]["name"] if "material" in p else ""
            if not ix or "COLOR_0" not in p["attributes"] or not mat.startswith("skin"): continue
            d = np.max([moved(g, blob, T[i]["POSITION"]) for i in ix], 0); w = np.clip((d - 0.0012) / 0.0040, 0, 1); C = view(g, blob, p["attributes"]["COLOR_0"]); top = 1.0 if C.dtype.kind == "f" else np.iinfo(C.dtype).max
            r = C[:, 0].astype(float) / top; want = np.maximum(r, light ** 2.2 * w); done += int((want > r + 1e-4).sum()); C[:, 0] = (want * top).round().astype(C.dtype) if C.dtype.kind != "f" else want
    if done: open(path, "wb").write(raw[:20 + L + 8] + bytes(blob))
    return done


if __name__ == "__main__":
    for f in sys.argv[1:]: print(f.split("/")[-1], fix(f), "lid points")
