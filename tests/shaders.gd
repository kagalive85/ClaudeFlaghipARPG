extends SceneTree
## Compiles every shader; the engine prints SHADER ERROR for the bad ones.
func _init() -> void:
	var n := 0
	for f in DirAccess.get_files_at("res://shaders"): if f.ends_with(".gdshader"): var m := ShaderMaterial.new(); m.shader = load("res://shaders/" + f); n += int(m.shader.get_shader_uniform_list().size() >= 0); print("  ", f)
	print("SHADERS %d" % n); quit()
