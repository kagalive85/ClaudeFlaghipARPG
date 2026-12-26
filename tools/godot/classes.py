"""Rebuilds Godot's list of named script classes without a full editor scan."""
import re, glob, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); out = []
for f in sorted(glob.glob(R + "/src/**/*.gd", recursive=True)):
    s = open(f).read(); m = re.search(r"^class_name\s+(\w+)", s, re.M)
    if not m: continue
    b = re.search(r"^extends\s+([\w\.]+)", s, re.M); out.append('{\n"base": &"%s",\n"class": &"%s",\n"icon": "",\n"is_abstract": false,\n"is_tool": %s,\n"language": &"GDScript",\n"path": "res://%s"\n}' % (b.group(1) if b else "RefCounted", m.group(1), "true" if s.startswith("@tool") else "false", os.path.relpath(f, R)))
os.makedirs(R + "/.godot", exist_ok=True); open(R + "/.godot/global_script_class_cache.cfg", "w").write("list=[" + ", ".join(out) + "]\n")
