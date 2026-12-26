"""Turns a dressed MPFB body into game-ready GLB files.

Head       : face mesh with expression and viseme shapes, eyes on their own bones, teeth, brows, lashes, hair, beard
Slot parts : one mesh per equipment slot, each carrying whatever skin that slot leaves visible
"""
import bpy, bmesh, os, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from lib_garment import Piece, Body, material, unit, finish
from lib_human import TargetService, find_target

VISEMES = ["PP", "FF", "TH", "DD", "kk", "CH", "SS", "nn", "RR", "aa", "E", "I", "O", "U"]
UNITS = ["eyeBlinkLeft", "eyeBlinkRight", "eyeSquintLeft", "eyeSquintRight", "eyeWideLeft", "eyeWideRight", "browInnerUp", "browDownLeft", "browDownRight",
         "browOuterUpLeft", "browOuterUpRight", "mouthSmileLeft", "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight", "jawOpen", "noseSneerLeft", "noseSneerRight", "mouthPucker", "mouthPressLeft", "mouthPressRight"]


def face_shapes(h):
    """Expression and viseme deltas for every base-mesh vertex: {name: (N,3)}."""
    n = len(h.data.vertices); base = np.empty(n * 3); h.data.vertices.foreach_get("co", base); base = base.reshape(-1, 3); out = {}
    for nm, tg in [("viseme_" + v, "viseme_" + v) for v in VISEMES] + [(u, u) for u in UNITS]:
        try: path = find_target(tg)
        except FileNotFoundError:
            print("missing shape", tg); continue
        TargetService.load_target(h, path, weight=0.0, name=nm); k = h.data.shape_keys.key_blocks[-1]; a = np.empty(n * 3); k.data.foreach_get("co", a); out[nm] = a.reshape(-1, 3) - base
    if h.data.shape_keys: h.shape_key_clear()
    return out


def eye_bones(rig, eyes):
    """One bone per eyeball so the gaze can be driven."""
    co = np.array([eyes.matrix_world @ v.co for v in eyes.data.vertices]); c = {"l": co[co[:, 0] > 0].mean(0), "r": co[co[:, 0] < 0].mean(0)}
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
    for s, p in c.items(): e = rig.data.edit_bones.new("eye_" + s); e.head = p; e.tail = p + np.array([0, -0.02, 0]); e.parent = rig.data.edit_bones["head"]
    bpy.ops.object.mode_set(mode="OBJECT"); return c


def texture_of(kind, name):
    """File name (no extension) of the picture an MPFB asset uses."""
    import re, glob
    from lib_human import find_asset, UD
    try: q = re.search(r"diffuseTexture\s+(\S+)", open(find_asset(kind, name, ".mhmat"), errors="ignore").read())
    except FileNotFoundError: q = None
    return os.path.splitext(os.path.basename(q.group(1)))[0] if q else name


def drop_cornea(ob, tex):
    """The high-poly eye wraps the painted ball in a clear shell. The game shades the gloss itself, so the shell goes."""
    im = bpy.data.images.load(tex); W, H = im.size; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); al = a.reshape(H, W, 4)[..., 3]; bm = bmesh.new(); bm.from_mesh(ob.data); uv = bm.loops.layers.uv.active; kill = []
    for f in bm.faces:
        c = sum((l[uv].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
        if al[int(np.clip(c.y % 1 * H, 0, H - 1)), int(np.clip(c.x % 1 * W, 0, W - 1))] < 0.5: kill.append(f)
    print("cornea faces", len(kill), "of", len(bm.faces)); bmesh.ops.delete(bm, geom=kill, context="FACES"); bm.to_mesh(ob.data); bm.free()


def rename_mat(ob, name):
    ob.data.materials.clear(); ob.data.materials.append(material(name)); ob.data.polygons.foreach_set("material_index", np.zeros(len(ob.data.polygons), np.int32))


def rigid(ob, b, groups):
    """Replace all weights. groups: {bone: vertex index list}."""
    ob.vertex_groups.clear()
    for bone, ids in groups.items(): ob.vertex_groups.new(name=bone).add([int(i) for i in ids], 1.0, "REPLACE")
    for m in [m for m in ob.modifiers if m.type != "ARMATURE"]: ob.modifiers.remove(m)
    if not any(m.type == "ARMATURE" for m in ob.modifiers): ob.modifiers.new("Armature", "ARMATURE").object = b.rig
    ob.parent = b.rig


def covered(b, pieces, ids, reach=0.10, sink=0.030):
    """Which body vertices sit under (or poke through) the given garment objects."""
    vs, fs = [], []
    for ob in pieces:
        o = len(vs); vs += [ob.matrix_world @ v.co for v in ob.data.vertices]; fs += [tuple(i + o for i in p.vertices) for p in ob.data.polygons if not ob.data.materials[p.material_index].name.startswith("skin")]
    bv = BVHTree.FromPolygons(vs, fs); N = np.zeros_like(b.co)
    for p in b.polys:
        q = b.co[list(p)]; n = np.cross(q[1] - q[0], q[2] - q[0])
        for i in p: N[i] += n
    b.N = unit(N); cov = np.zeros(len(b.co), bool); thin = np.zeros(len(b.co), bool)
    for i in ids:
        v, n = Vector(b.co[i]), Vector(b.N[i]); a = bv.ray_cast(v + n * 0.0002, n, reach)[0]; c = bv.ray_cast(v + n * 0.0002, -n, sink)[0]
        cov[i] = a is not None or c is not None; thin[i] = c is not None and a is None
    return cov, thin


def in_view(b, pieces, ids, reach=0.8, count=72):
    """Which body vertices an onlooker can see past the edges of the clothes: some straight line from the skin meets no cloth at all."""
    vs, fs = [], []
    for ob in pieces:
        o = len(vs); vs += [ob.matrix_world @ v.co for v in ob.data.vertices]; fs += [tuple(i + o for i in p.vertices) for p in ob.data.polygons if not ob.data.materials[p.material_index].name.startswith("skin")]
    bv = BVHTree.FromPolygons(vs, fs); k = np.arange(count) + 0.5; z = 1 - 2 * k / count; a = k * 2.39996323; r = np.sqrt(1 - z * z); D = np.stack([r * np.cos(a), r * np.sin(a), z], 1); D = D[D[:, 2] > -0.3]
    seen = np.zeros(len(b.co), bool); DV = [Vector(d) for d in D]
    for i in ids:
        n = b.N[i]; o = Vector(b.co[i] + n * 0.0015)
        for j in np.nonzero(D @ n > 0.10)[0]:
            if bv.ray_cast(o, DV[j], reach)[0] is None: seen[i] = True; break
    return seen


def skin_part(pc, b, h, faces, mat, sink=None):
    """Copy base-mesh faces with their real UVs into a Piece."""
    me = h.data; uvl = me.uv_layers[0].data; polys = {tuple(p.vertices): p for p in me.polygons}; key, V, UV, F = {}, [], [], []
    for f in faces:
        p = polys[f]; q = []
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index; uv = tuple(round(x, 5) for x in uvl[li].uv); k = (vi, uv)
            if k not in key: key[k] = len(V); V.append(vi); UV.append(uv)
            q.append(key[k])
        F.append(tuple(q))
    if not V: return
    P = b.co[V].copy()
    if sink is not None: P -= b.N[V] * (0.004 * sink[V])[:, None]
    pc.add(P, F, UV, mat, b.W[V], 0, 0)


REG = {"hands": lambda x: x.startswith(("hand", "index", "middle", "ring", "pinky", "thumb")), "feet": lambda x: x.startswith(("foot", "ball")),
       "legs": lambda x: x.startswith(("thigh", "calf", "pelvis")), "chest": lambda x: x.startswith(("spine", "clavicle", "upperarm", "lowerarm"))}


def region_of(b):
    """Slot name for every base polygon, head and neck excluded."""
    nm = list(REG); M = np.stack([b.W[:, [i for i, x in enumerate(b.bones) if REG[k](x)]].sum(1) for k in nm] + [b.W[:, [i for i, x in enumerate(b.bones) if x in ("head", "neck_01")]].sum(1)], 1); lab = M.argmax(1); nm.append("head")
    zn = b.head("neck_01")[2] - 0.045
    out = {}
    for p in b.polys:
        k = nm[np.bincount(lab[list(p)], minlength=5).argmax()]
        if k == "chest" and b.co[list(p)][:, 2].mean() > zn and abs(b.co[list(p)][:, 0]).mean() < 0.11: k = "head"
        out.setdefault(k, []).append(p)
    return out


def add_skin(b, h, pieces, mat, always=(), loose=False):
    """Give each slot piece the skin it leaves visible. pieces: {slot: Piece} already built once for the cover test."""
    reg = region_of(b); ids = np.nonzero(b.is_body)[0]; cov, through = covered(b, [p.ob for p in pieces.values() if getattr(p, "ob", None)], ids)
    gone = cov
    if loose:  # one-piece people: skin from slots without a garment joins the first piece
        seen = in_view(b, [p.ob for p in pieces.values() if getattr(p, "ob", None)], ids); wide = seen.copy()
        for p in b.polys:  # one ring of skin more than can be seen
            if any(seen[i] for i in p): wide[list(p)] = True
        gone = through | (cov & ~wide); cov = through | (cov & ~seen); first = next(iter(pieces))
        for k in [k for k in reg if k != "head" and k not in pieces]: reg.setdefault(first, []).extend(reg.pop(k))
    if b.__dict__.get("shod"): inside = b.region(("foot_l", "ball_l", "foot_r", "ball_r"), 0.6); gone = gone | inside; cov = cov | inside   # no toe through a boot
    for slot, pc in pieces.items():
        if slot not in reg or slot == "head": continue
        fs = [f for f in reg[slot] if not all(gone[i] for i in f)]; old = pc.ob; name = old.name; bpy.data.objects.remove(old, do_unlink=True); skin_part(pc, b, h, fs, mat, sink=cov.astype(float)); pc.build().name = name
    return gone, cov


def build_head(b, h, parts, shapes, skin_mat, cov=None, name="face", masked=False):
    """Face mesh plus everything attached to it, all with matching shape keys. parts: {object: material name}."""
    reg = region_of(b)["head"]
    if cov is not None:
        gone, cov = cov
        if not masked: low = b.co[:, 2] < b.head("neck_01")[2] + 0.012; gone, cov = gone & low, cov & low  # never bite into the jaw
        reg = [f for f in reg if not all(gone[i] for i in f)]
    pc = Piece(name, b); skin_part(pc, b, h, reg, skin_mat, sink=None if cov is None else cov.astype(float)); face = pc.build(); used = {i for f in reg for i in f}
    kd = KDTree(len(used))
    for i in used: kd.insert(Vector(b.co[i]), i)
    kd.balance(); big = {k: d for k, d in shapes.items() if np.abs(d).max() > 1e-5}

    def keys(ob, idx, wts):
        ob.shape_key_add(name="Basis"); co = np.empty(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", co)
        for nm, d in big.items(): dd = (d[idx] * wts[..., None]).sum(1); k = ob.shape_key_add(name=nm); k.data.foreach_set("co", co + dd.ravel()); k.value = 0

    def near(ob, k=4, only=None):
        I, Wt = [], []
        for v in ob.data.vertices: f = kd.find_n(ob.matrix_world @ v.co, k); I.append([x[1] for x in f]); w = np.array([1 / (x[2] + 0.0015) ** 2 for x in f]); Wt.append(w / w.sum())
        return np.array(I), np.array(Wt)
    keys(face, *near(face, 1)); obs = [face]
    for ob, mat in parts.items():
        ob.name = mat.split(":")[0] + "_" + name; kind = mat.split(":")[0]; bpy.context.view_layer.objects.active = ob
        if ob.data.shape_keys: ob.shape_key_clear()
        if kind == "eye": from lib_human import UD; drop_cornea(ob, os.path.join(UD, "eyes", "materials", mat.split(":")[1] + "_eye.png"))
        rename_mat(ob, mat); n = len(ob.data.vertices); co = np.array([ob.matrix_world @ v.co for v in ob.data.vertices])
        if kind == "eye": rigid(ob, b, {"eye_l": np.nonzero(co[:, 0] > 0)[0], "eye_r": np.nonzero(co[:, 0] <= 0)[0]})
        elif kind == "teeth":
            rigid(ob, b, {"head": range(n)}); low = co[:, 2] < np.median(co[:, 2]); jaw = {}
            chin = max(used, key=lambda i: -b.co[i][1] * 2 - abs(b.co[i][0]) * 4 - abs(b.co[i][2] - (co[:, 2].min() - 0.018)) * 6)
            ob.shape_key_add(name="Basis"); base = np.empty(n * 3); ob.data.vertices.foreach_get("co", base)
            for nm, d in big.items(): k = ob.shape_key_add(name=nm); k.data.foreach_set("co", (base.reshape(-1, 3) + low[:, None] * d[chin] * 0.85).ravel()); k.value = 0
        elif kind == "hair": rigid(ob, b, {"head": range(n)}) if not ob.get("keep_weights") else None
        else: rigid(ob, b, {"head": range(n)}); keys(ob, *near(ob))
        ob.data.polygons.foreach_set("use_smooth", np.ones(len(ob.data.polygons), bool)); obs.append(ob)
    return obs


def export(path, rig, obs):
    os.makedirs(os.path.dirname(path), exist_ok=True); bpy.ops.object.select_all(action="DESELECT"); rig.select_set(True)
    for o in obs: o.select_set(True); o.hide_set(False)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_skins=True, export_morph=True, export_morph_normal=False, export_animations=False, export_yup=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_influence_nb=4, export_materials="EXPORT", export_image_format="NONE", export_extras=False, export_tangents=False)
    print("exported", os.path.basename(path), round(os.path.getsize(path) / 1e6, 2), "MB")
