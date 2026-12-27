"""Settles whatever grows or stands on the ground.

A thing is placed by its middle, so on a slope its lower edge would hang in the air. Rocks, bushes and camp gear lean with
the ground beneath them, and everything sinks until no part of its foot is above the ground. Called by land.py when a
region is saved; `python3 settle.py REGION…` only reports what still hangs."""
import functools, glob, json, math, os, sys, zlib
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LEAN = 0.92                                                          # how far a leaning thing follows the slope; region.gd uses the same number
FIELD_LEANS = ("Rock_", "Pebble_", "Bush_", "Fern_", "Plant_7", "Laetiporus")   # scattered things that lean; the same list is in region.gd
# Placed things, by the start of their names: "lean" with the slope, "axis" lean only along their own length, "sink" stay upright.
RULES = [("make/tent", "lean"), ("noon/tent", "lean"), ("noon/ballista", "lean"), ("noon/bags", "axis"), ("wait/carriage", "lean"), ("still/luggage", "lean"), ("wait/railing", "axis"), ("wait/ice_", "lean"), ("noon/shard", "lean"), ("noon/wave", "lean"), ("bloom/root", "lean"), ("props/Stall_Cart", "lean"), ("props/Crate", "lean"), ("props/Barrel", "lean"),
         ("make/ruin_", "sink"), ("make/barrow", "sink"), ("make/well", "sink"), ("make/forge", "sink"), ("make/year_wheel", "sink"), ("fae/", "sink"), ("nature/", "sink"), ("wait/", "sink"), ("bloom/", "sink"), ("noon/", "sink"), ("gold/", "sink"), ("still/", "sink")]
AIR = ("lamp", "lantern", "chime", "banner", "bridge", "quay", "pier", "jetty", "ferry", "boat", "wreck", "steps", "tower", "lily", "buoy", "gatehouse", "palace", "wisp")   # stand on something else, float, or are meant to hang


@functools.lru_cache(None)
def mesh(k):
    """Corner points of a model, without its collision shape."""
    import trimesh
    p = f"{ROOT}/assets/kits/{k}.glb"
    if not os.path.exists(p): p = f"{ROOT}/assets/models/{k}.glb"
    if not os.path.exists(p): return None
    sc = trimesh.load(p, force="scene"); out = []
    for nm in sc.graph.nodes_geometry:
        if "hitbox" in nm: continue
        T, g = sc.graph[nm]; v = np.asarray(sc.geometry[g].vertices); out.append(v @ T[:3, :3].T + T[:3, 3])
    return np.vstack(out) if out else None


@functools.lru_cache(None)
def foot(k):
    """The points of a model that ought to touch the ground, and in which of twelve directions each of them lies."""
    v = mesh(k)
    if v is None: return None
    r = np.hypot(v[:, 0], v[:, 2]); an = np.floor((np.arctan2(v[:, 2], v[:, 0]) + math.pi) / (2 * math.pi) * 12).astype(int) % 12
    if "Rock_" in k:                                                 # a boulder's whole outer edge
        rim = np.array([r[an == b].max() if (an == b).any() else 0 for b in range(12)]); keep = r > 0.62 * rim[an]
    else:
        low = v[:, 1] < max(0.12, float(v[:, 1].min()) + 0.12); R = np.quantile(r[low], 0.98); keep = low & (r > 0.5 * R)
    v, an = v[keep], an[keep]
    for b in range(12):                                              # a hundred points a direction are plenty: the lowest ones
        i = np.nonzero(an == b)[0]
        if len(i) > 100: an[i[np.argsort(v[i, 1])[100:]]] = -1
    return v[an >= 0], an[an >= 0]


class Ground:
    def __init__(s, H): s.H = np.asarray(H, float); s.n = s.H.shape[0]; s.o = (s.n - 1) / 2
    def __call__(s, x, z):
        x = np.clip(np.asarray(x, float) + s.o, 0, s.n - 1.001); z = np.clip(np.asarray(z, float) + s.o, 0, s.n - 1.001); i = x.astype(int); j = z.astype(int); a = x - i; b = z - j; H = s.H
        return H[j, i] * (1 - a) * (1 - b) + H[j, i + 1] * a * (1 - b) + H[j + 1, i] * (1 - a) * b + H[j + 1, i + 1] * a * b
    def normal(s, x, z, e): N = np.array([s(x - e, z) - s(x + e, z), 2 * e, s(x, z - e) - s(x, z + e)], float); return N / np.linalg.norm(N)


def turn(yaw): a = math.radians(yaw); return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])


def tilt(u):
    """The shortest turn that brings "up" to u."""
    w = np.cross([0, 1.0, 0], u); K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]]); return np.eye(3) + K + K @ K / (1 + u[1])


def lean(g, x, z, e, k=LEAN): u = np.array([0, 1.0, 0]) * (1 - k) + g.normal(x, z, e) * k; return u / np.linalg.norm(u)


def gap(k, g, x, z, B):
    """How far the worst side of the foot hangs above the ground when the middle is set exactly on it."""
    f = foot(k)
    if f is None: return None
    q = f[0] @ B.T; d = q[:, 1] + g(x, z) - g(q[:, 0] + x, q[:, 2] + z); return max(float(d[f[1] == b].min()) for b in range(12) if (f[1] == b).any())


def fields(F, H, say=print):
    """F: {kind: rows of x, z, yaw, scale, tint, sink}. Lowers the sinks; boulders that would have to vanish are left out."""
    g = Ground(H); out = {}; n = c = gone = 0
    for k, A in F.items():
        if foot(k) is None: out[k] = A; continue
        A = np.array(A, float); keep = np.ones(len(A), bool); leans = any(q in k for q in FIELD_LEANS); hi = float(mesh(k)[:, 1].max())
        for i, (x, z, yaw, s, _, sink) in enumerate(A):
            B = turn(yaw) * s
            if leans: B = tilt(lean(g, x, z, 1.2 * s)) @ B
            d = gap(k, g, x, z, B) / s; n += 1
            if d + 0.03 > -sink: A[i, 5] = -(d + 0.03); c += 1
            if d > (0.8 if "Rock_" in k else 0.95) * hi and "Tree" not in k and "Pine" not in k: keep[i] = False; gone += 1   # nothing of it would show
        out[k] = A[keep].astype(np.float32)
    say(f"  settled {c} of {n} scattered things into the ground, left out {gone} on cliffs"); return out


def rule(it):
    k = it["k"]
    if any(q in k for q in AIR) or "fence" in k.lower() or "drywall" in k or "_row_" in k or k.split("/")[0] in ("play", "sanct", "great", "arms"): return None
    return next((r for p, r in RULES if k.startswith(p)), None)


def item(it, g, how):
    """Returns the lean (or None) and how far the thing's foot hangs in the air."""
    x, z, s = it["x"], it["z"], it["s"]; B = turn(it["r"]) * s; u = None
    if it["k"].startswith("nature/") and any(q in it["k"] for q in FIELD_LEANS): return None, gap(it["k"], g, x, z, tilt(lean(g, x, z, 1.2 * s)) @ B)   # planted like the scattered ones
    if how in ("lean", "axis"):
        f = foot(it["k"]); R = float(np.quantile(np.hypot(f[0][:, 0], f[0][:, 2]), 0.9)) * s; u = lean(g, x, z, max(0.6, 0.8 * R), 1.0)
        if how == "axis":
            a = turn(it["r"]) @ [1.0, 0, 0]; t = -(u[0] * a[0] + u[2] * a[2]) / u[1]; u = np.array([-a[0] * t, 1.0, -a[2] * t]); u /= np.linalg.norm(u)
        if u[1] > 0.99995: u = None
        else: B = tilt(u) @ B
    return u, gap(it["k"], g, x, z, B)


def items(L, H, skip=(), say=print):
    """L: placed things. Those that stand on something else (skip holds their ids in memory) stay as they are."""
    g = Ground(H); deep = []
    for it in L:
        how = rule(it)
        if how is None or id(it) in skip or foot(it["k"]) is None: continue
        u, d = item(it, g, how); nat = it["k"].startswith("nature/"); y = it.get("y", 0.0) * (it["s"] if nat else 1.0)
        if u is not None: it["up"] = [round(float(u[0]), 4), round(float(u[2]), 4)]
        if d + 0.02 > -y and d > 0.03:
            it["y"] = round(-(d + 0.02) / (it["s"] if nat else 1.0), 3)
            if d > (0.45 if how != "sink" else 0.7) * max(1.0, it["s"]): deep.append((round(d, 2), it["k"], it["x"], it["z"]))
    for d, k, x, z in sorted(deep, reverse=True): say(f"  deep in a slope: {k} at {x}, {z} by {d} m")


def report(r):
    D = json.load(open(f"{ROOT}/assets/world/{r}/region.json")); n = int(D["size"]) + 1; H = np.frombuffer(zlib.decompress(open(f"{ROOT}/assets/world/{r}/height.bin", "rb").read()), "<u2").reshape(n, n) / 65535 * (D["hi"] - D["lo"]) + D["lo"]; g = Ground(H)
    F = np.frombuffer(zlib.decompress(open(f"{ROOT}/assets/world/{r}/fields.bin", "rb").read()), "<f4"); worst = []; n = bad = 0
    for k, (o, c) in D["fields"].items():
        leans = any(q in k for q in FIELD_LEANS)
        for x, z, yaw, s, _, sink in F[o:o + c * 6].reshape(c, 6).astype(float):
            B = turn(yaw) * s
            if leans: B = tilt(lean(g, x, z, 1.2 * s)) @ B
            d = gap(k, g, x, z, B) + sink * s; n += 1
            if d > 0.05: bad += 1; worst.append((round(d, 2), k, round(x, 1), round(z, 1)))
    for it in D["items"]:
        how = rule(it)
        if how is None or foot(it["k"]) is None: continue
        u, d = item(it, g, how); d += it.get("y", 0.0) * (it["s"] if it["k"].startswith("nature/") else 1.0); n += 1
        if d > 0.05: bad += 1; worst.append((round(d, 2), it["k"], it["x"], it["z"]))
    worst.sort(reverse=True); print(r, n, "things,", bad, "hang more than 5 cm in the air", worst[:6])


if __name__ == "__main__":
    for r in sys.argv[1:] or sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(f"{ROOT}/assets/world/*/fields.bin")): report(r)
