extends SceneTree
# Turns the packed clip data from tools/anim into a native, compressed AnimationLibrary.
# godot --headless --script tools/godot/build_anims.gd -- IN_PREFIX OUT.res [IN_PREFIX OUT.res ...]

func _init() -> void:
	var q := OS.get_cmdline_user_args()
	for i in range(0, q.size(), 2): build([q[i], q[i + 1]])
	quit()

func build(a: Array) -> void:
	var head: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a[0] + ".json")); var raw := FileAccess.get_file_as_bytes(a[0] + ".bin").to_float32_array(); var lib := AnimationLibrary.new(); var t0 := Time.get_ticks_msec(); var hip0: Array = JSON.parse_string(FileAccess.get_file_as_string(a[0] + "_meta.json")).get("hip", [0, 0, 0])
	for n in head:
		var c: Dictionary = head[n]; var an := Animation.new(); var fr := int(c.frames); var fps := float(c.fps); var bones: Array = c.bones; var o := int(c.offset); var stride := 3 + bones.size() * 4
		an.length = maxf((fr - 1) / fps, 0.001); an.loop_mode = Animation.LOOP_LINEAR if c.loop else Animation.LOOP_NONE; an.step = 1.0 / fps
		var tp := an.add_track(Animation.TYPE_POSITION_3D); an.track_set_path(tp, "Skeleton3D:pelvis")
		var tr := []
		for b in bones: var k := an.add_track(Animation.TYPE_ROTATION_3D); an.track_set_path(k, "Skeleton3D:" + b); tr.append(k)
		for f in fr:
			var p := o + f * stride; var t := f / fps; an.position_track_insert_key(tp, t, Vector3(raw[p] + hip0[0], raw[p + 1] + hip0[1], raw[p + 2] + hip0[2]))
			for i in bones.size(): var q := p + 3 + i * 4; an.rotation_track_insert_key(tr[i], t, Quaternion(raw[q], raw[q + 1], raw[q + 2], raw[q + 3]).normalized())
		an.optimize(0.01, 0.01, 3); lib.add_animation(n, an)
	ResourceSaver.save(lib, a[1], ResourceSaver.FLAG_COMPRESS); print("saved ", lib.get_animation_list().size(), " clips in ", Time.get_ticks_msec() - t0, " ms, ", FileAccess.get_file_as_bytes(a[1]).size() / 1024, " KB")
