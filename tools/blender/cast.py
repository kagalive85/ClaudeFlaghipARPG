"""Builds the people of the game. Usage: blender -b --python cast.py -- <who> [<who> ...] [--shot dir] [--out dir]

Each recipe returns {slot: Piece}. Modular people (the hero) export one GLB per slot, everyone else a single GLB.
"""
import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lib_human import *
from lib_garment import *
import wardrobe as W
import assemble as A

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CAST = {}


def person(name, **kw):
    def deco(fn): CAST[name] = dict(name=name, fn=fn, **kw); return fn
    return deco


class Ctx:
    """Everything a recipe needs: the measured body, common lofts and lazily made pieces."""

    def __init__(self, spec, b):
        self.b, self.spec, self.p = b, spec, {}
        self.T = W.torso_loft(b); self.A = {s: W.arm_loft(b, s) for s in "lr"}; self.L = {s: W.leg_loft(b, s) for s in "lr"}
        self.hx = b.head("pelvis")[2] / 1.031  # height factor against the hero, for whom the numbers were cut

    def piece(self, slot):
        if slot not in self.p: self.p[slot] = Piece(f"{slot}_{self.spec.get('set', self.spec['name'])}", self.b)
        return self.p[slot]

    def z(self, v): return v * self.hx


def make(name):
    t0 = time.time(); sp = CAST[name]; clear_scene()
    if os.environ.get("TRY_HAIR"): sp["hair"] = os.environ["TRY_HAIR"]  # for trying a style on before writing it down
    h = make_body(dict(sp["macro"]), sp.get("face")); parts = {}
    A.TargetService.bake_targets(h)

    def add(kind, nm, at, mat):
        before = set(bpy.data.objects)
        if kind == "clothes": HumanService.add_mhclo_asset(find_asset("clothes", nm, ".mhclo"), h, asset_type="Clothes", subdiv_levels=0, material_type="MAKESKIN")
        else: add_part(h, kind, nm, at)
        if kind in ("hair", "eyebrows", "eyelashes") or (kind == "clothes" and at == "Clothes"): mat += ":" + A.texture_of(kind, nm)
        for o in set(bpy.data.objects) - before: parts[o] = mat; return o
    eyes = add("eyes", "high-poly", "Eyes", "eye:" + sp.get("eyes", "brown"))
    add("teeth", "teeth_base", "Teeth", "teeth")
    if sp.get("brows"): add("eyebrows", sp["brows"], "Eyebrows", "brows:" + sp["haircol"])
    if sp.get("lashes", True): add("eyelashes", sp.get("lash", "eyelashes01"), "Eyelashes", "lashes:" + sp.get("lashcol", "1a1410"))
    hair = add("hair", sp["hair"], "Hair", "hair:" + sp["haircol"]) if sp.get("hair") else None
    beard = add("clothes", sp["beard"], "Clothes", "beard:" + sp.get("beardcol", sp["haircol"])) if sp.get("beard") else None
    shapes = A.face_shapes(h); rig = add_rig(h); rig.name = "Skeleton3D"; A.eye_bones(rig, eyes)
    b = Body(h, rig); hx = b.head("pelvis")[2] / 1.033
    for c in sp.get("chains", []): q = c[0]; W.add_chains(rig, q[0], q[1], q[2], q[3], q[4] * hx, q[5] * hx, q[6] * hx, q[7] * hx, **c[1])
    b = Body(h, rig); print(f"[{name}] body {time.time() - t0:.1f}s height {b.height:.2f}"); cx = Ctx(sp, b); sp["fn"](cx)
    for p in cx.p.values(): p.build()
    skinmat = "skin:" + sp["skin"]
    modular = sp.get("modular", False)
    if modular:
        for s, p in cx.p.items(): A.add_skin(b, h, {s: p}, skinmat)
        cov = None
    else: cov = A.add_skin(b, h, cx.p, skinmat, loose=True)
    if sp.get("shed"):
        for p in cx.p.values(): W.shed(p.ob, b, *sp["shed"])
    if hair is not None and (sp.get("hairtop") or "hairend" in sp):  # cut off what a hat or a scarf hides
        import bmesh
        hi = b.height + sp["hairtop"] if sp.get("hairtop") else 9.0; lo = b.head("neck_01")[2] + sp["hairend"] if "hairend" in sp else -9.0; bm = bmesh.new(); bm.from_mesh(hair.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not lo < (hair.matrix_world @ v.co).z < hi], context="VERTS"); bm.to_mesh(hair.data); bm.free()
    if hair is not None and "hairfront" in sp:   # no lock of hair farther forward than this: under a hood it would hang in the air
        import bmesh
        bm = bmesh.new(); bm.from_mesh(hair.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if -(hair.matrix_world @ v.co).y > sp["hairfront"]], context="VERTS"); bm.to_mesh(hair.data); bm.free()
    if hair is not None: W.loose(hair, b)
    if hair is not None and b.__dict__.get("worn_hat"): W.tuck(hair, b, [] if modular else [p.ob for k, p in cx.p.items() if k != "head"])
    head = A.build_head(b, h, parts, shapes, skinmat, cov, name="face", masked=sp.get("masked", "head" in cx.p and not modular))
    h.hide_set(True); h.hide_render = True
    print(f"[{name}] built {time.time() - t0:.1f}s", {k: len(p.ob.data.vertices) for k, p in cx.p.items()}, {o.name: len(o.data.vertices) for o in head})
    allobs = head + [p.ob for p in cx.p.values()]
    finish(allobs, ao_samples=sp.get("ao", 10)); print(f"[{name}] ao {time.time() - t0:.1f}s")
    out = arg("--out", os.path.join(REPO, "assets", "characters"))
    if modular:
        sp.get("gear") or A.export(os.path.join(out, name + ".glb"), rig, head)
        for s, p in cx.p.items(): A.export(os.path.join(out, "gear", p.name + ".glb"), rig, [p.ob])
    else: A.export(os.path.join(out, name + ".glb"), rig, allobs)
    import lids; f = os.path.join(out, name + ".glb"); os.path.exists(f) and print(f"[{name}] eyelids {lids.fix(f)}")
    print(f"[{name}] exported {time.time() - t0:.1f}s"); return allobs, rig


def arg(k, d=None): a = sys.argv; return a[a.index(k) + 1] if k in a else d


def look(allobs, name, shots, h):
    """Quick studio renders to judge a build. Textures on faces are for preview only."""
    for m in bpy.data.materials:
        if m.name.startswith("skin:"):
            nt = m.node_tree; f = [x for x in glob.glob(os.path.join(UD, "skins", m.name[5:], "*")) if x.lower().endswith((".png", ".jpg")) and "norm" not in x.lower() and "spec" not in x.lower() and "thumb" not in x.lower()]
            if f: t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(sorted(f, key=os.path.getsize)[-1]); nt.links.new(t.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"]); nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.55
        if m.name.startswith("eye:"):
            f = os.path.join(UD, "eyes", "materials", m.name[4:] + "_eye.png"); nt = m.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f); nt.links.new(t.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"]); nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.1
        for k, col in (("hair", None), ("beard", None), ("brows", None), ("lashes", None)):
            if m.name.startswith(k + ":"):
                sp = CAST[name]; nm = dict(hair=sp.get("hair"), beard=sp.get("beard"), brows=sp.get("brows"), lashes=sp.get("lash", "eyelashes01"))[k]; d = dict(hair="hair", beard="clothes", brows="eyebrows", lashes="eyelashes")[k]
                try: mh = open(find_asset(d, nm, ".mhmat")).read()
                except FileNotFoundError: continue
                import re; q = re.search(r"diffuseTexture\s+(\S+)", mh)
                if not q: continue
                f = glob.glob(os.path.join(UD, d, "**", os.path.basename(q.group(1))), recursive=True)
                if f:
                    nt = m.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f[0]); nt.links.new(t.outputs["Alpha"], nt.nodes["Principled BSDF"].inputs["Alpha"]); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1
                    c = nt.nodes["Principled BSDF"].inputs["Base Color"].default_value; mx.inputs[6].default_value = [min(1, x * 3.2) for x in c[:3]] + [1]; nt.links.new(t.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], nt.nodes["Principled BSDF"].inputs["Base Color"])
    d = arg("--shot"); zc = h * 0.52; cam = studio(target=(0, 0, zc), dist=h * 1.95, fov=33, res=(520, 800), samples=12, angle=24, height=0.08)

    def go(suffix, ang, tz, dist, hh, res=None):
        a = math.radians(ang); t = Vector((0, 0, tz)); cam.location = t + Vector((math.sin(a) * dist, -math.cos(a) * dist, hh)); cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
        if res: bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = res
        shot(os.path.join(d, f"{name}_{suffix}.png"))
    if "f" in shots: go("front", 24, zc, h * 1.95, 0.25)
    if "c" in shots: go("face", 28, h * 0.925, 0.95, 0.04, (640, 640))
    if "b" in shots:
        for o in bpy.data.objects:
            if o.type == "LIGHT": o.location = (-o.location.x, -o.location.y, o.location.z); o.rotation_euler = (Vector((0, 0, zc)) - o.location).to_track_quat("-Z", "Y").to_euler()
        go("back", 205, zc, h * 1.95, 0.4, (520, 800))


# ---------------------------------------------------------------- the hero
@person("hollis", modular=True, set="gravedigger", skin="middleage_caucasian_male", eyes="grey", brows="eyebrow009", hair="culturalibre_hair_05", haircol="3a2a1e", beard="grinsegold_full_beard", hairtop=-0.046, hairfront=0.118,
        macro=dict(gender=0.98, age=0.72, muscle=0.70, weight=0.60, height=0.62, proportions=0.72, race=dict(caucasian=1.0)),
        face={"head-square": 0.35, "chin-width-incr": 0.30, "chin-prominent-incr": 0.35, "nose-hump-incr": 0.40, "nose-scale-vert-incr": 0.2, "eyebrows-trans-down": 0.35, "forehead-nubian-incr": 0.25,
              "l-cheek-bones-incr": 0.4, "r-cheek-bones-incr": 0.4, "l-hand-scale-incr": 0.4, "r-hand-scale-incr": 0.4, "mouth-scale-horiz-incr": 0.12},
        chains=[(("coat", 8, 3, "pelvis", 1.06, 0.40, 0.17, 0.36), {})])
def hollis(c):
    b, T = c.b, c.T; coatm, lin, shirt, vest, trs, lea, dark, teal = "wool:3d2f26", "cloth:5e2a20", "linen:c4b391", "cloth:7a5b2c", "cloth:2d2a2b", "leather:4a3020", "leather:2a1d15", "cloth:2f6466"
    p = c.piece("chest"); z = T.t_at_z
    patch(p, T, shirt, t_lo=z(1.06), t_hi=z(1.585), off=0.007, nu=72, nv=20, inner=False)
    patch(p, T, vest, th=(-1.2, 1.2), t_lo=z(1.03), t_hi=lambda s: z(1.47 - 0.10 * (1 - abs(s - 0.5) * 2)), off=0.013, nu=40, nv=22, rim=0.007, rim_mat="cloth:5a4220")
    W.buttons(p, T, [(z(q), 0.02) for q in (1.12, 1.18, 1.24, 1.30, 1.35)], "bronze:b08a4a", r=0.0075, off=0.019)
    W.coat(p, b, T, coatm, lin, 1.06, 1.575, trim=dark, vee=0.27, vee_w=0.62); W.lapels(p, T, coatm, 1.15, 1.52)
    W.buttons(p, T, [(z(q), x) for q in (1.10, 1.17, 1.24) for x in (0.36, -0.36)], "bronze:b08a4a", r=0.011, off=0.030)
    W.collar(p, b, coatm, h=0.058, flare=0.040, gap=0.62, trim=dark)
    for s in "lr":
        W.sleeve(p, c.A[s], coatm, t0=0.02, t1=0.90, off=0.014, seed=3 if s == "l" else 9, wrinkle=0.0045); W.cuff(p, c.A[s], "leather:3a261a", t0=0.72, t1=0.905, off=0.022, flare=0.020, rim_mat=dark)
    W.skirt(p, b, coatm, 1.075, 0.42, "coat", 8, 3, gap=0.20, vent=0.05, flare=0.15, trim=dark, lining=lin, folds_n=8, fold_amp=0.011, ragged=0.012)
    W.mantle(p, b, coatm, 1.335, trim=dark, gap=0.34, off=0.036, flare=0.018, dip=0.05, lining=lin)
    W.scarf(p, b, teal, r=0.026, tail=0.24, z=b.head("neck_01")[2] - 0.004)
    W.belt(p, T, 1.075, lea, off=0.030, width=0.050, buckle="bronze:b08a4a")
    W.strap(p, T, [(1.52, 2.55, 0.022), (1.44, 1.35, 0.024), (1.30, 0.62), (1.16, -0.30), (1.09, -1.05)], lea, width=0.036, off=0.040, buckle="bronze:b08a4a")
    q = c.piece("legs")
    for s in "lr": W.trouser(q, c.L[s], trs, t1=0.68, seed=2 if s == "l" else 7, tuck=0.60, waist=1.07)
    patch(q, T, trs, t_lo=0.0, t_hi=z(1.08), off=0.008, nu=48, nv=8, inner=False, weights=W.held(b, T.bones, 1.07))
    f = c.piece("feet")
    for s in "lr": W.boot(f, b, s, lea, c.L[s], top=0.60, cuff_mat="leather:5a3c28", rim_mat=dark, cap="leather:2f2018", strap=dark)
    g = c.piece("hands")
    for s in "lr": W.glove(g, b, s, dark, fingers=False)
    W.hat(c.piece("head"), b, "felt:2f2621", band=teal)


exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "people.py")).read(), "people.py", "exec"))

if __name__ == "__main__":
    names = []
    for a in sys.argv[sys.argv.index("--") + 1:]:
        if a.startswith("--"): break
        names.append(a)
    for n in names:
        try: obs, rig = make(n)
        except Exception:
            import traceback; traceback.print_exc(); print("FAILED", n); continue
        if arg("--shot"): look(obs, n, arg("--views", "fcb"), max((o.matrix_world @ Vector(c)).z for o in obs for c in o.bound_box))
