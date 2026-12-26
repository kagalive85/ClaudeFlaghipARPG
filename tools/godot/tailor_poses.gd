extends SceneTree
## Writes down how the arms really hang in the game's clips, so that the tailor (tools/blender/wardrobe.py) can fit capes on them.
## godot --headless --path . --script tools/godot/tailor_poses.gd
const CLIPS := {"idle": [0.0, 0.5], "walk": [0.0, 0.25, 0.5, 0.75], "jog": [0.0, 0.25, 0.5, 0.75], "sprint": [0.0, 0.25, 0.5, 0.75], "sword_idle": [0.3], "guard": [0.5], "talk": [0.3], "idle_lantern": [0.3], "sword_rest": [0.0], "strafe_l": [0.0, 0.5]}
const BONES := ["clavicle_l", "upperarm_l", "lowerarm_l", "hand_l", "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r", "neck_01", "head"]
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var b := Body.create("hollis"); root.add_child(b); await process_frame; b.set_process(false); var out := {"bones": BONES, "rest": [], "poses": {}}
	for n in BONES: out.rest.append(_q(b.skel.get_bone_rest(b.bones[n]).basis.get_rotation_quaternion()))
	for c in CLIPS:
		for u in CLIPS[c]:
			b.play(c, {"blend": 0.001, "hold": true}); b.cur_speed = 0.0; b.tick(0.05)
			for i in 10: b.tree.set("parameters/k%d/seek_request" % b.slot, b.clips[c].len * u); b.tick(0.033)
			var row := []; for n in BONES: row.append(_q(b.skel.get_bone_pose_rotation(b.bones[n])))
			out.poses["%s@%.2f" % [c, u]] = row
	var f := FileAccess.open("res://tools/blender/poses.json", FileAccess.WRITE); f.store_string(JSON.stringify(out)); f.close(); print("POSES ", out.poses.size()); quit()
func _q(q: Quaternion) -> Array: return [snappedf(q.x, 1e-5), snappedf(q.y, 1e-5), snappedf(q.z, 1e-5), snappedf(q.w, 1e-5)]
