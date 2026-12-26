extends Node
## How much memory a graphics card needs for a region at the highest quality in 1920x1080. Args: -- --test --region id [--mark m] [--quality 3]
var main: Main
func _ready() -> void:
	RenderingServer.render_loop_enabled = false; get_viewport().disable_3d = true; main = load("res://src/main.tscn").instantiate(); add_child(main); var A := Boot.args; await get_tree().process_frame
	G.opt.quality = int(A.get("quality", 3)); G.opt.scale = 1.0; main.slice_ms = 1e9; G.fresh("wayfarer"); main.start_kit(); G.s.lvl = 20; G.s.flags["wren_with"] = 1; G.s.quests = {"prologue": 10, "first_funeral": 9}; G.s.hours = ["hern"]; G.s.scythe = true
	for q in [["main", "sword_iron"], ["off", "bow_iron"]]: G.s.worn[q[0]] = Items.roll(20, {base = q[1], rarity = "fine"})
	var t0 := Time.get_ticks_msec(); await main.travel(A.get("region", "amberwold"), A.get("mark", ""), {quiet = true}); main.apply_opt(); G.ui.fade.color.a = 0.0
	for i in 40: await get_tree().process_frame
	report("before the first picture"); get_viewport().disable_3d = false; RenderingServer.render_loop_enabled = true; get_tree().paused = true
	for i in 2: await RenderingServer.frame_post_draw
	report("%s at quality %d, %s, %.0f s" % [A.get("region", "amberwold"), G.opt.quality, get_viewport().get_visible_rect().size, (Time.get_ticks_msec() - t0) * 0.001])
	var i := RenderingServer; print("   per picture: %.2f million triangles, %d draw calls, %d objects" % [i.get_rendering_info(i.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, i.get_rendering_info(i.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), i.get_rendering_info(i.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME)])
	print("SHOTSDONE"); get_tree().quit()

func report(s: String) -> void:
	var i := RenderingServer; print("== %s: textures %.0f MB, buffers %.0f MB, everything %.0f MB" % [s, i.get_rendering_info(i.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0, i.get_rendering_info(i.RENDERING_INFO_BUFFER_MEM_USED) / 1048576.0, i.get_rendering_info(i.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0])
