extends SceneTree
# Leg length of everybody against the hero, for whom the clips were cut.
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var ref := 0.0
	for f in ["hollis"] + Array(DirAccess.get_files_at("res://assets/characters")).filter(func(x): return x.ends_with(".glb") and x != "hollis.glb").map(func(x): return x.get_basename()):
		var s = load("res://assets/characters/%s.glb" % f).instantiate(); var sks: Array = s.find_children("*", "Skeleton3D", true, false); if sks.is_empty(): s.free(); continue
		var sk: Skeleton3D = sks[0]; var p := sk.find_bone("pelvis"); var a := sk.find_bone("foot_l"); if p < 0 or a < 0: print("L %s no pelvis" % f); s.free(); continue
		var y := sk.get_bone_global_rest(p).origin.y; var q := sk.get_bone_global_rest(a).origin.y; var t := sk.get_bone_global_rest(sk.find_bone("thigh_l")).origin.y; if ref == 0.0: ref = t - q
		print("L %-16s pelvis %.3f ankle %.3f thigh %.3f legs %.3f (x%.3f) head %.3f" % [f, y, q, t, t - q, (t - q) / ref, sk.get_bone_global_rest(sk.find_bone("head")).origin.y]); s.free()
	quit()
