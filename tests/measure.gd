extends SceneTree
# Where a pose puts a person: godot --headless --path . --script tests/measure.gd -- model clip [time]
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args(); var b = load("res://src/actors/body.gd").create(a[0]); root.add_child(b); await process_frame
	b.play(a[1], {hold = true, blend = 0.01})
	for i in 40: await process_frame
	await create_timer(float(a[2]) if a.size() > 2 else 0.6).timeout
	var sk: Skeleton3D = b.sk if "sk" in b else b.find_children("*", "Skeleton3D", true, false)[0]
	for n in ["head", "neck_01", "spine_03", "pelvis", "hand_l", "hand_r", "foot_l", "foot_r", "calf_l"]:
		var i := sk.find_bone(n); if i < 0: continue
		var p: Vector3 = b.global_transform.affine_inverse() * sk.global_transform * sk.get_bone_global_pose(i).origin; print("M %s %.2f %.2f %.2f" % [n, p.x, p.y, p.z])
	var hi := sk.find_bone("head"); var B: Basis = b.global_transform.basis.inverse() * sk.global_transform.basis * sk.get_bone_global_pose(hi).basis; print("M head axes x=%s y=%s z=%s" % [B.x.normalized().snapped(Vector3.ONE * 0.01), B.y.normalized().snapped(Vector3.ONE * 0.01), B.z.normalized().snapped(Vector3.ONE * 0.01)])
	quit()
