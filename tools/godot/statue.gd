extends SceneTree
## Turns somebody into a statue: poses a character and writes the bent mesh out for the modelling tools.
## godot --headless --path . --script tools/godot/statue.gd -- OUT_DIR "name|model|clip|time|hand_r|hand_l" ...
## Each result: <name>.bin = for every material: name length, name, vertex count, index count, positions, normals, indices.
func _init() -> void: run.call_deferred()
func run() -> void:
	var a := OS.get_cmdline_user_args(); var dir := a[0]
	for i in range(1, a.size()):
		var q := a[i].split("|"); var fam := "human"; var B = load("res://src/actors/body.gd"); var b = B.create(q[1], {}); root.add_child(b)
		if q.size() > 4 and q[4] != "": b.hand("r", q[4])
		if q.size() > 5 and q[5] != "": b.hand("l", q[5])
		var pl: AnimationPlayer = b.player; var an: Animation = pl.get_animation(q[2]); b.set_process(false)
		for t in an.get_track_count():
			var bone: int = b.skel.find_bone(String(an.track_get_path(t).get_concatenated_subnames())); if bone < 0: continue
			var tm := float(q[3])
			if an.track_get_type(t) == Animation.TYPE_ROTATION_3D: b.skel.set_bone_pose_rotation(bone, an.rotation_track_interpolate(t, tm))
			elif an.track_get_type(t) == Animation.TYPE_POSITION_3D: b.skel.set_bone_pose_position(bone, an.position_track_interpolate(t, tm))
		b.skel.force_update_all_bone_transforms(); var f := FileAccess.open(dir + "/" + q[0] + ".bin", FileAccess.WRITE); var n := 0
		for mi in b.meshes:
			var arr: ArrayMesh = mi.mesh; var sk: Skin = mi.skin; var M: Array[Transform3D] = []
			for k in sk.get_bind_count(): var bi: int = sk.get_bind_bone(k); if bi < 0: bi = b.skel.find_bone(sk.get_bind_name(k)); M.append(b.skel.get_bone_global_pose(bi) * sk.get_bind_pose(k))
			for s in arr.get_surface_count():
				var A := arr.surface_get_arrays(s); var P: PackedVector3Array = A[Mesh.ARRAY_VERTEX]; var N: PackedVector3Array = A[Mesh.ARRAY_NORMAL]; var W: PackedFloat32Array = A[Mesh.ARRAY_WEIGHTS]; var J: PackedInt32Array = A[Mesh.ARRAY_BONES]; var I: PackedInt32Array = A[Mesh.ARRAY_INDEX]; var per := J.size() / P.size(); var mt := arr.surface_get_material(s)
				var O := PackedVector3Array(); O.resize(P.size()); var Q := PackedVector3Array(); Q.resize(P.size())
				for v in P.size():
					var p := Vector3.ZERO; var m := Vector3.ZERO
					for w in per:
						var k := W[v * per + w]
						if k > 0.0: var x := M[J[v * per + w]]; p += x * P[v] * k; m += x.basis * N[v] * k
					O[v] = p; Q[v] = m.normalized()
				var nm := (mt.resource_name if mt else "none").to_utf8_buffer(); f.store_32(nm.size()); f.store_buffer(nm); f.store_32(O.size()); f.store_32(I.size()); f.store_buffer(O.to_byte_array()); f.store_buffer(Q.to_byte_array()); f.store_buffer(I.to_byte_array()); n += O.size()
		print("STATUE ", q[0], " ", n); b.queue_free()
	quit()
