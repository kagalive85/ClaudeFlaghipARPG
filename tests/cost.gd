extends Node3D
## Prints what each part of a scene costs per frame, by switching parts off one at a time. Args: region|x,h,z|yaw|pitch
func _ready() -> void:
	load("res://tests/soft.gd").apply(get_viewport())
	var a := OS.get_cmdline_user_args()[0].split("|"); var p := a[1].split(","); var r := Region.new(); add_child(r); var at := Atmos.new(); add_child(at); at.mood("golden"); r.step_ms = 1e9; RenderingServer.render_loop_enabled = false; await r.build(a[0]); var cam := Camera3D.new(); cam.far = 1600; add_child(cam); cam.make_current(); cam.position = r.at(float(p[0]), float(p[2])) + Vector3(0, float(p[1]), 0); cam.rotation_degrees = Vector3(float(a[3]), float(a[2]), 0); RenderingServer.render_loop_enabled = true
	var parts := {"sky": [], "ground": [], "grass": [], "trees": [], "house": [], "water": [], "post": [at.layer], "vol": [], "ssil": [], "ssao": [], "shadow": [], "glow": [], "drift": at.emit.values()}
	for c in r.get_children():
		if String(c.name).begins_with("Sward"): parts.grass.append(c)
		elif c is MultiMeshInstance3D: parts.trees.append(c)
		elif String(c.name).begins_with("Water"): parts.water.append(c)
		elif c is MeshInstance3D: parts.ground.append(c)
		elif c.name in ["inn", "tansy", "smith", "baker", "house"] or c.get_child_count() == 2: parts.house.append(c)
	var show := func(k: String, on: bool):
		match k:
			"sky": at.env.background_mode = Environment.BG_SKY if on else Environment.BG_COLOR; at.env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY if on else Environment.REFLECTION_SOURCE_DISABLED
			"vol": at.env.volumetric_fog_enabled = on
			"ssil": at.env.ssil_enabled = on
			"ssao": at.env.ssao_enabled = on
			"glow": at.env.glow_enabled = on
			"shadow": at.sun.shadow_enabled = on
			_: for n in parts[k]: n.visible = on
	for k in parts: show.call(k, false)
	await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; print("base ", await frame())
	for k in parts: show.call(k, true); var first: int = await frame(); print("%-8s first %6d  then %6d" % [k, first, await frame()]); show.call(k, false)
	get_tree().quit()
func frame() -> int: var t := Time.get_ticks_msec(); await RenderingServer.frame_post_draw; return Time.get_ticks_msec() - t
