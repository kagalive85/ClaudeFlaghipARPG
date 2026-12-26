class_name Bench
extends Node
## Turns the camera around the hero at each quality and keeps the best one that stays above the target.

static func run() -> void:
	if G.main.stage == null: G.toast("Start a tale first, then measure from the pause menu", "info"); return
	else: G.main.add_child(Bench.new())

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS; G.hold("bench"); var keep: Dictionary = G.opt.duplicate(); var l = Pen.text("Measuring", 40, Pen.PAPER, "title", {mid = true, shade = true}); G.ui.add_child(l); l.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); l.grow_horizontal = Control.GROW_DIRECTION_BOTH; l.offset_top = 200; G.opt.vsync = false; G.opt.fps = 0; var out := []; var best := [0, 0.67, 0.0]
	for q in [[3, 1.0], [3, 0.77], [2, 1.0], [2, 0.77], [1, 1.0], [1, 0.77], [0, 0.77], [0, 0.59]]:
		G.opt.quality = q[0]; G.opt.scale = q[1]; G.main.apply_opt(); l.text = "Measuring: %s, %d%%" % [["Low", "Medium", "High", "Extreme"][q[0]], int(q[1] * 100)]; for i in 30: await get_tree().process_frame
		var t0 := Time.get_ticks_usec(); var n := 0; while Time.get_ticks_usec() - t0 < 2600000: G.cam.yaw += get_process_delta_time() * 2.2; n += 1; await get_tree().process_frame
		var f := n * 1000000.0 / (Time.get_ticks_usec() - t0); out.append("%s %d%%: %d" % [["low", "medium", "high", "extreme"][q[0]], int(q[1] * 100), roundi(f)]); if f >= 42.0: best = [q[0], q[1], f]; break
		best = [q[0], q[1], f]
	G.opt = keep; G.opt.quality = best[0]; G.opt.scale = best[1]; G.opt.fps = 60 if best[2] >= 66.0 else 45 if best[2] >= 48.0 else 40 if best[2] >= 42.0 else 30; G.opt.picked = true; G.main.apply_opt(); G.save_opt(); G.let_go("bench"); l.queue_free(); G.toast("Chosen: %s at %d%%, limit %d (measured %d a second)" % [["Low", "Medium", "High", "Extreme"][best[0]], int(best[1] * 100), int(G.opt.fps), roundi(best[2])], "good"); print("bench ", out); queue_free()
