extends Node3D
## Landscape photographer. Args after --: region, then shots "out.png|x,height,z|yaw|pitch|fov|mood"; options --hero x,z,yaw,clip,t  --settle n
func _ready() -> void:
	load("res://tests/soft.gd").apply(get_viewport())
	G.fresh("wayfarer"); var a := OS.get_cmdline_user_args(); if OS.has_environment("SANCT"): for k in ["gate", "forge", "garden", "chapel", "still", "library", "hall", "ring"]: G.s.sanct[k] = 1
	if OS.has_environment("QUEST"): for q in OS.get_environment("QUEST").split(","): G.s.quests[q.get_slice(":", 0)] = int(q.get_slice(":", 1))
	var r := Region.new(); add_child(r); var at := Atmos.new(); add_child(at); at.mood("golden"); var t0 := Time.get_ticks_msec(); r.step_ms = 1e9; RenderingServer.render_loop_enabled = false; await r.build(a[0]); print("built in ", Time.get_ticks_msec() - t0, " ms, nodes ", get_tree().get_node_count()); for w in OS.get_environment("NO").split(","):
		if w == "grass": for c in r.get_children(): if String(c.name).begins_with("Sward"): c.visible = false
		if w == "trees": for c in r.get_children(): if c is MultiMeshInstance3D and not String(c.name).begins_with("Sward"): c.visible = false
		if w == "vol": at.env.volumetric_fog_enabled = false
		if w == "ssil": at.env.ssil_enabled = false
		if w == "ssao": at.env.ssao_enabled = false
		if w == "shadow": at.sun.shadow_enabled = false
		if w == "post": at.layer.visible = false
		if w == "sky": at.env.background_mode = Environment.BG_COLOR
		if w == "water": for c in r.get_children(): if String(c.name).begins_with("Water"): c.visible = false
		if w == "ground": for c in r.get_children(): if c is MeshInstance3D and c.material_override == r.ground: c.visible = false
		if w == "house": for c in r.get_children(): if c is Node3D and c.get_child_count() == 2: c.visible = false
	var cam := Camera3D.new(); cam.far = 1600; cam.near = 0.1; add_child(cam); cam.make_current(); var settle := 6; var i := 1
	while i < a.size():
		if a[i] == "--hero":
			var q := a[i + 1].split(","); var b: Body = Body.create("hollis"); add_child(b); b.global_position = r.at(float(q[0]), float(q[1])); b.rotation_degrees.y = float(q[2]); at.follow = b; for w in ["chest", "legs", "feet", "hands", "head"]: b.wear(w, "gravedigger")
			b.play(q[3], {"blend": 0.001, "hold": true, "from": float(q[4])}); i += 2; continue
		if a[i] == "--settle": settle = int(a[i + 1]); i += 2; continue
		var s := a[i].split("|"); var p := s[1].split(","); cam.position = Vector3(float(p[0]), float(p[1].substr(1)), float(p[2])) if p[1].begins_with("=") else r.at(float(p[0]), float(p[2])) + Vector3(0, float(p[1]), 0); cam.rotation_degrees = Vector3(float(s[3]), float(s[2]), 0); cam.fov = float(s[4]) if s.size() > 4 else 55.0; if s.size() > 5 and s[5] != "": at.mood(s[5])
		RenderingServer.render_loop_enabled = true; var t1 := Time.get_ticks_msec()
		for f in settle: var t2 := Time.get_ticks_msec(); await RenderingServer.frame_post_draw; print("  frame ", Time.get_ticks_msec() - t2)
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(s[0]); print(s[0], " ", (Time.get_ticks_msec() - t1) / settle, " ms/frame  prims ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)); i += 1
	print("SHOTSDONE"); get_tree().quit()
