extends SceneTree
## Loads every script and shader so mistakes show up at once.
func _init() -> void:
	var bad := 0; var n := 0
	for f in walk("res://src") + walk("res://tests") + walk("res://shaders"):
		if f.ends_with(".gd") or f.ends_with(".gdshader"): n += 1; var r = load(f); if r == null or (r is GDScript and not r.can_instantiate()): bad += 1; print("ERROR in ", f)
	print("OK " if bad == 0 else "BAD ", n, " files, ", bad, " bad"); quit(bad)
func walk(d: String) -> Array:
	var out := []; for f in DirAccess.get_files_at(d): out.append(d + "/" + f)
	for s in DirAccess.get_directories_at(d): out += walk(d + "/" + s)
	return out
