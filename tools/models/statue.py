"""Reads the posed people written by tools/godot/statue.gd and thins them to something a garden can afford."""
import os, struct, numpy as np
import fast_simplification
DIR = os.environ.get("STATUES", "/opt/work/statues")


def read(name):
    """{material: (V, F)} of a posed character."""
    b = open(f"{DIR}/{name}.bin", "rb").read(); o = 0; out = {}
    while o < len(b):
        n = struct.unpack_from("<I", b, o)[0]; o += 4; mat = b[o:o + n].decode(); o += n; v, i = struct.unpack_from("<II", b, o); o += 8
        P = np.frombuffer(b, "<f4", v * 3, o).reshape(-1, 3).astype(float); o += v * 12; o += v * 12; I = np.frombuffer(b, "<i4", i, o).reshape(-1, 3); o += i * 4
        # Godot winds clockwise, the modelling tools the other way round
        if mat in out: q = out[mat]; out[mat] = (np.vstack([q[0], P]), np.vstack([q[1], I[:, ::-1] + len(q[0])]))
        else: out[mat] = (P, I[:, ::-1])
    return out


def weld(V, F, tol=1e-4):
    k, i, inv = np.unique(np.round(V / tol).astype(np.int64), axis=0, return_index=True, return_inverse=True); F = inv.reshape(-1)[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; return V[i], F


def person(name, tris=9000, skip=("lashes", "brows", "teeth", "eye"), stone=None):
    """One welded, thinned mesh per group. stone: function material name -> material of the statue (None keeps it out)."""
    G = {}
    for mat, (V, F) in read(name).items():
        if mat.split(":")[0] in skip: continue
        t = stone(mat) if stone else mat
        if t is None: continue
        if t in G: q = G[t]; G[t] = (np.vstack([q[0], V]), np.vstack([q[1], F + len(q[0])]))
        else: G[t] = (V, F)
    n = sum(len(F) for _, F in G.values()); out = {}
    for t, (V, F) in G.items():
        V, F = weld(V, F); want = max(int(tris * len(F) / n), 60); r = 1 - want / len(F)
        if r > 0.02: V, F = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), target_reduction=min(r, 0.985), agg=5)
        out[t] = (np.asarray(V, float), np.asarray(F))
    return out


def put(m, name, tris=9000, stone=None, crease=70, **kw):
    for t, (V, F) in person(name, tris, stone=stone, **kw).items(): m.add(t, V, F, crease=crease)
    return m
