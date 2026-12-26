extends Node
## Draws the same moving view at full size and enlarged by FSR 2, to see that both ways work. Args: -- --test --out PREFIX [--region id] [--mark m] [--sizes 1.0,0.77,0.59] [--quality 1] [--frames 12]
var main: Main
func _ready() -> void:
	RenderingServer.render_loop_enabled = false; get_viewport().disable_3d = true; main = load("res://src/main.tscn").instantiate(); add_child(main); var A := Boot.args; await get_tree().process_frame
	G.opt.quality = int(A.get("quality", "1")); G.opt.scale = 1.0; G.opt.fps = 0; main.slice_ms = 1e9; G.fresh("wayfarer"); main.start_kit(); G.s.lvl = 20; G.s.flags["wren_with"] = 1; G.s.quests = {"prologue": 10, "first_funeral": 9}; G.s.hours = ["hern"]; G.s.scythe = true
	await main.travel(A.get("region", "amberwold"), A.get("mark", ""), {quiet = true}); G.ui.fade.color.a = 0.0
	for i in 30: await get_tree().process_frame
	RenderingServer.render_loop_enabled = true
	for s in String(A.get("sizes", "1.0,0.77,0.59")).split(","):
		G.opt.scale = float(s); main.apply_opt(); get_viewport().disable_3d = false; var t0 := Time.get_ticks_msec(); var n := int(A.get("frames", "12"))
		for i in n: G.cam.yaw += 0.004; await RenderingServer.frame_post_draw   # a slow turn, so that the motion of every pixel is needed
		var im := get_viewport().get_texture().get_image(); im.save_png("%s_%s.png" % [A.get("out", "/tmp/up"), s]); var bad := 0; var sum := 0.0
		for y in range(0, im.get_height(), 9): for x in range(0, im.get_width(), 9): var c := im.get_pixel(x, y); sum += c.get_luminance(); if is_nan(c.r) or c.get_luminance() > 0.995: bad += 1
		print("SIZE %s: mode %d, taa %s, %s, mean light %.3f, burnt %d, %.1f s a picture" % [s, get_viewport().scaling_3d_mode, get_viewport().use_taa, im.get_size(), sum / (ceilf(im.get_height() / 9.0) * ceilf(im.get_width() / 9.0)), bad, (Time.get_ticks_msec() - t0) * 0.001 / n]); get_viewport().disable_3d = true
	print("SHOTSDONE"); get_tree().quit()
