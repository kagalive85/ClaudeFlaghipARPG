extends SceneTree
# Clips in which nothing touches the ground, or something sinks into it: godot --headless --path . --script tests/afloat.gd -- model [family filter]
const B := ["head", "pelvis", "spine_01", "spine_03", "hand_l", "hand_r", "foot_l", "foot_r", "ball_l", "ball_r", "calf_l", "calf_r", "lowerarm_l", "lowerarm_r", "upperarm_l", "upperarm_r"]
const THICK := {"head": 0.10, "pelvis": 0.12, "spine_01": 0.12, "spine_03": 0.13, "calf_l": 0.06, "calf_r": 0.06, "foot_l": 0.08, "foot_r": 0.08, "ball_l": 0.02, "ball_r": 0.02}
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args(); var b = load("res://src/actors/body.gd").create(a[0]); root.add_child(b); await process_frame; var sk: Skeleton3D = b.skel; var ix := {}
	for n in B: ix[n] = sk.find_bone(n)
	b.tree.active = false; var pl: AnimationPlayer = b.get_node("Player") if b.has_node("Player") else b.find_children("*", "AnimationPlayer", true, false)[0]
	for c in b.clips:
		if a.size() > 1 and not a[1] in c: continue
		if not pl.has_animation(c): continue
		pl.play(c); var L: float = b.clips[c].len; var hi := 0.0; var hit := 0.0; var lo := 9.0; var lot := 0.0; var air := 0; var n := 0; var last := 0.0; var t := 0.0
		while t <= L + 0.001:
			pl.seek(minf(t, L - 0.001), true); sk.force_update_all_bone_transforms(); var y := 9.0
			for k in B:
				if ix[k] >= 0: y = minf(y, sk.get_bone_global_pose(ix[k]).origin.y - THICK.get(k, 0.04))
			if y > hi: hi = y; hit = t
			if y < lo: lo = y; lot = t
			n += 1; last = y
			if y > 0.09: air += 1
			t += 0.05
		print("A %-14s len %.2f  highest %.2f at %.2f  lowest %.2f at %.2f  end %.2f  in the air %d%%" % [c, L, hi, hit, lo, lot, last, 100 * air / n])
	quit()
