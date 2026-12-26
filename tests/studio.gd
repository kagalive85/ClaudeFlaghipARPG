extends Node3D
## Photo studio for checking characters. Args after --: out.png, then specs "model|clip|time|yaw|key=val,..."; options --cam x,y,z --at x,y,z --fov f --gap m --sets a:b --settle n --props "make/bed_square;make/quilt_lap@x,y,z,yaw"
var opt := {"cam": "0,1.35,5.2", "at": "0,0.95,0", "fov": "32", "gap": "1.5", "settle": "16", "gear": "", "weapon": ""}
var specs := []
var out := "/tmp/studio.png"
var frames := 0
var bodies := []

func v3(s: String) -> Vector3: var a := s.split(","); return Vector3(float(a[0]), float(a[1]), float(a[2]))

func _ready() -> void:
	if not "--fine" in OS.get_cmdline_user_args(): load("res://tests/soft.gd").apply(get_viewport())   # --fine 1: shadows as on the real machine
	var a := OS.get_cmdline_user_args(); var i := 0; out = a[0]; i = 1
	while i < a.size():
		if a[i].begins_with("--"): opt[a[i].substr(2)] = a[i + 1]; i += 2
		else: specs.append(a[i]); i += 1
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.20, 0.17, 0.16); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.55, 0.62, 0.80); env.ambient_light_energy = 0.55; env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 1.15; env.ssao_enabled = true; env.ssil_enabled = false; env.glow_enabled = true; env.glow_intensity = 0.5
	var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-38, 38, 0); sun.light_color = Color(1.0, 0.86, 0.66); sun.light_energy = 2.1; sun.shadow_enabled = true; sun.directional_shadow_max_distance = 20; add_child(sun)
	if opt.has("fine"): sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.directional_shadow_max_distance = 190.0; sun.directional_shadow_split_1 = 0.07; sun.directional_shadow_split_2 = 0.19; sun.directional_shadow_split_3 = 0.45; sun.directional_shadow_blend_splits = true; sun.light_angular_distance = 0.6; sun.shadow_bias = 0.04; sun.shadow_normal_bias = 1.4
	var rim := DirectionalLight3D.new(); rim.rotation_degrees = Vector3(-25, 200, 0); rim.light_color = Color(0.55, 0.72, 1.0); rim.light_energy = 1.1; add_child(rim)
	for q in String(opt.get("off", "")).split(",", false):
		# --off ssao,glow,sun,rim,sunshadow : to find out who is to blame
		match q:
			"ssao": env.ssao_enabled = false
			"glow": env.glow_enabled = false
			"sun": sun.visible = false
			"rim": rim.visible = false
			"sunshadow": sun.shadow_enabled = false
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(40, 40); fl.mesh = pm; var m := StandardMaterial3D.new(); m.albedo_color = Color(0.24, 0.20, 0.17); m.roughness = 0.9; fl.material_override = m; add_child(fl)
	var cam := Camera3D.new(); add_child(cam); cam.position = v3(opt.cam); cam.look_at(v3(opt.at)); cam.fov = float(opt.fov); cam.make_current(); var n := specs.size(); var g := float(opt.gap)
	for q in String(opt.get("props", "")).split(";", false): var pn: Node3D = Fx.fire(0.95) if q == "fire" else Kit.spawn(q.get_slice("@", 0)); add_child(pn); if q.contains("@"): var pq := q.get_slice("@", 1).split(","); pn.position = Vector3(float(pq[0]), float(pq[1]), float(pq[2])); pn.rotation_degrees.y = float(pq[3])
	for k in n:
		var s: PackedStringArray = specs[k].split("|"); var fam := "human"; var o := {}
		if s.size() > 4: for kv in s[4].split(","): var q: PackedStringArray = kv.split("="); o[q[0]] = q[1]
		if o.has("fam"): fam = o.fam
		var b: Body = Body.create(s[0], {"family": fam} if fam == "human" else load("res://src/actors/bestiary.gd").rig(o.fam)); add_child(b); b.position.x = (k - (n - 1) * 0.5) * g; b.position += Vector3(float(o.get("x", 0)), float(o.get("y", 0)), float(o.get("z", 0))); b.rotation_degrees.y = float(s[3]) if s.size() > 3 else 0.0
		if s[0] == "hollis" and o.has("set"): for w in ["chest", "legs", "feet", "hands", "head"]: b.wear(w, o.set)   # set=winter : this one in that region's clothes
		elif s[0] == "hollis": for w in (opt.gear if opt.gear != "" else "chest:gravedigger,legs:gravedigger,feet:gravedigger,hands:gravedigger,head:gravedigger").split(","): var q: PackedStringArray = w.split(":"); b.wear(q[0], q[1])
		if o.has("grip"): b.hand("r", "grip"); if o.has("l"): b.hand("l", "grip")
		if o.has("planted"): var e := String(o.planted).split(":"); var w: Node3D = load("res://src/combat/arms.gd").model(e[0]); b.add_child(w); w.transform = Transform3D(Basis(Vector3.RIGHT, PI) * Basis(Vector3.UP, PI * 0.5), Vector3(0, float(e[1]), float(e[2])))   # planted=sword_gilded:1.04:0.40 : a blade standing point down before them (height of its grip, distance)
		if o.has("wpn"): var w: Node3D = load("res://src/combat/arms.gd").model(o.wpn); b.hold_in("r", w); b.hand("r", "grip")
		for sh in o: if String(sh).begins_with("s_"): b.shape(String(sh).substr(2), float(o[sh])); b.mood[String(sh).substr(2)] = float(o[sh])
		if o.has("lit"): b.crown(int(o.lit))
		if o.has("carry"): var e := String(o.carry).split(":"); var A = load("res://src/combat/arms.gd"); A.hang(A.model(e[0]), b, e[1]); if e.size() > 2: A.hang(A.model(e[0]), b, e[1], true)   # carry=bow_iron:bow : as the game stows it
		if o.has("back"):
			# back=model:px:py:pz:rx:ry:rz on spine_03
			var e := String(o.back).split(":"); var w: Node3D = load("res://src/combat/arms.gd").model(e[0]); b.anchor("spine_03").add_child(w); var rest := b.skel.get_bone_global_rest(b.bones.spine_03); w.transform = Transform3D(rest.basis.inverse(), Vector3.ZERO) * Transform3D(Basis.from_euler(Vector3(float(e[4]), float(e[5]), float(e[6])) * PI / 180.0), Vector3(float(e[1]), float(e[2]), float(e[3])))
		for h in ["r", "l"]: if o.has("hold_" + h): b.hold_in(h, Kit.spawn(o["hold_" + h]), PI if "open" in String(o["hold_" + h]) else 0.0); b.hand(h, "relax" if "open" in String(o["hold_" + h]) else "grip")
		if o.has("look"): var e := String(o.look).split(":"); b.fx.look_at_point = Vector3(float(e[0]), float(e[1]), float(e[2]))
		if o.has("take"): for q in String(o.take).split("+"): if q == "hat": b.wear("head", "")
		if o.has("take"): for q in String(o.take).split("+"): if q != "hat": b.part(q, false)
		if s.size() > 1 and s[1] != "": b.set_meta("clip", [s[1], float(s[2])]); b.set_process(false)
		bodies.append(b)
		if opt.has("swap"):
			# --swap cloth=res://tests/x.gdshader : look at one shader's inner values
			var q: PackedStringArray = String(opt.swap).split("="); var alt: Shader = load(q[1])
			for mi in b.find_children("*", "MeshInstance3D", true, false):
				for si in mi.mesh.get_surface_count():
					var mt = mi.get_active_material(si)
					if mt is ShaderMaterial and mt.shader.resource_path.ends_with("/" + q[0] + ".gdshader"): var d: ShaderMaterial = mt.duplicate(); d.shader = alt; mi.set_surface_override_material(si, d)

func _process(dt: float) -> void:
	frames += 1; RenderingServer.render_loop_enabled = frames > int(opt.settle) - 5  # skip drawing while poses settle
	for b in bodies:
		if not b.has_meta("clip"): continue
		var c: Array = b.get_meta("clip")
		if frames == 1: b.play(c[0], {"blend": 0.001, "hold": true}); b.cur_speed = 0.0; b.tick(0.05)
		b.tree.set("parameters/k%d/seek_request" % b.slot, c[1] * minf(1.0, frames / 10.0)); b.tick(0.033)
	if frames == int(opt.settle):
		for b in bodies: if b.fx and b.fx.look_at_point.is_finite(): print("gaze: w ", b.fx.look_w, " clip holds ", (b.fx.held * 57.3).round(), "  wants ", (b.fx.gaze * 57.3).round(), "  eyes ", (b.fx.sight * 57.3).round())
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(out); print("saved ", out); get_tree().quit()
