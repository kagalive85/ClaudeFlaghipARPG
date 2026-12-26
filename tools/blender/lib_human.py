"""Shared helpers for building people with MPFB (MakeHuman) inside Blender 4.5."""
import bpy, os, sys, math, glob, importlib
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

MP = "bl_ext.user_default.mpfb"
importlib.import_module(MP)
HumanService = importlib.import_module(MP + ".services.humanservice").HumanService
TargetService = importlib.import_module(MP + ".services.targetservice").TargetService
LocationService = importlib.import_module(MP + ".services.locationservice").LocationService
UD = LocationService.get_user_data()
CORE = os.path.join(os.path.dirname(importlib.import_module(MP).__file__), "data", "targets")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for a in (MP,):
        try:
            bpy.ops.preferences.addon_enable(module=a)
        except Exception:
            pass


def find_target(name):
    for base in (os.path.join(UD, "targets"), CORE):
        for ext in (".target", ".target.gz", ".ptarget"):
            hits = glob.glob(os.path.join(base, "**", name + ext), recursive=True)
            if hits:
                return hits[0]
    raise FileNotFoundError("target " + name)


def find_asset(kind, name, ext):
    hits = glob.glob(os.path.join(UD, kind, "**", name + ext), recursive=True)
    if not hits:
        hits = glob.glob(os.path.join(UD, kind, name, "*" + ext))
    if not hits:
        raise FileNotFoundError(f"{kind}/{name}{ext}")
    return sorted(hits)[0]


def make_body(macro, details=None):
    """Create a base mesh with macro and detail targets baked in. Returns the mesh object."""
    d = TargetService.get_default_macro_info_dict()
    race = macro.pop("race", None)
    d.update(macro)
    if race:
        d["race"] = dict(asian=0.0, caucasian=0.0, african=0.0)
        d["race"].update(race)
    h = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True,
                                  feet_on_ground=True, scale=0.1, macro_detail_dict=d)
    for n, w in (details or {}).items():
        TargetService.load_target(h, find_target(n), weight=w, name=n)
    return h


def add_rig(h, rig="game_engine"):
    return HumanService.add_builtin_rig(h, rig, import_weights=True)


def add_part(h, kind, name, asset_type, subdiv=0):
    return HumanService.add_mhclo_asset(find_asset(kind, name, ".mhclo"), h, asset_type=asset_type,
                                        subdiv_levels=subdiv, material_type="MAKESKIN")


def skin(h, name, skin_type="MAKESKIN"):
    HumanService.set_character_skin(find_asset("skins", name, ".mhmat"), h, skin_type=skin_type)


def studio(target=(0, 0, 1.0), dist=3.4, fov=35, res=(700, 900), samples=24, angle=25, height=0.12, bg=(0.05, 0.055, 0.07)):
    """Neutral three-point studio for judging models with Cycles on a CPU."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*bg, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    t = Vector(target)
    for nm, az, el, e, size, col in (("key", -40, 35, 260, 1.2, (1.0, 0.82, 0.62)), ("fill", 55, 12, 70, 2.5, (0.55, 0.68, 1.0)),
                                     ("rim", 160, 40, 320, 0.8, (1.0, 0.72, 0.42))):
        l = bpy.data.lights.new(nm, "AREA"); l.energy = e; l.size = size; l.color = col
        o = bpy.data.objects.new(nm, l); sc.collection.objects.link(o)
        a, b = math.radians(az), math.radians(el)
        o.location = t + Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))) * 3.2
        o.rotation_euler = (t - o.location).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.cameras.new("cam"); cam.angle = math.radians(fov)
    co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
    a = math.radians(angle)
    co.location = t + Vector((math.sin(a) * dist, -math.cos(a) * dist, dist * height))
    co.rotation_euler = (t - co.location).to_track_quat("-Z", "Y").to_euler()
    return co


def shot(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
