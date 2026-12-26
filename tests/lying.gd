extends SceneTree
# Lowest and highest point of a body at moments of a clip: godot --headless --path . --script tests/lying.gd -- model clip,clip t,t
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args(); var b = load("res://src/actors/body.gd").create(a[0]); root.add_child(b); await process_frame; var sk: Skeleton3D = b.skel
	for c in a[1].split(","):
		if not b.clips.has(c): print("L %s missing" % c); continue
		b.play(c, {hold = true, blend = 0.01}); var out := []; var t := 0.0
		for want in a[2].split(","):
			while t < float(want): await process_frame; b.tick(0.02); t += 0.02
			var lo := 9.0; var who := ""
			for n in ["head", "pelvis", "spine_03", "hand_l", "hand_r", "foot_l", "foot_r", "ball_l", "ball_r", "calf_l", "calf_r", "lowerarm_l", "lowerarm_r"]:
				var i := sk.find_bone(n); if i < 0: continue
				var y: float = (sk.global_transform * sk.get_bone_global_pose(i).origin).y; if y < lo: lo = y; who = n
			out.append("%.1f: low %.2f %s, pelvis %.2f, head %.2f" % [float(want), lo, who, (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("pelvis")).origin).y, (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("head")).origin).y])
		print("L %s %s (%.2f s) | %s" % [a[0], c, b.clips[c].len, " | ".join(out)])
	quit()
