class_name Fx
## Particle recipes, one-shot effects and graphics quality switches.

static var tex_cache := {}
static var mat_cache := {}

## Soft shapes drawn once in code: dot, leaf, streak, ring, smoke, spark, flake, petal, slash.
static func sprite(k: String) -> Texture2D:
	if tex_cache.has(k): return tex_cache[k]
	var p := "res://assets/textures/fx/%s.png" % k
	if ResourceLoader.exists(p): tex_cache[k] = load(p); return tex_cache[k]
	var S := 64; var im := Image.create(S, S, true, Image.FORMAT_RGBA8); var rnd := FastNoiseLite.new(); rnd.frequency = 0.06
	for y in S: for x in S:
		var u := (x + 0.5) / S * 2.0 - 1.0; var v := (y + 0.5) / S * 2.0 - 1.0; var r := sqrt(u * u + v * v); var a := 0.0; var l := 1.0
		match k:
			"dot": a = pow(maxf(0.0, 1.0 - r), 2.0)
			"spark": a = maxf(0.0, 1.0 - absf(u) * 9.0 * (1.0 + absf(v) * 2.0)) * maxf(0.0, 1.0 - absf(v)); a = maxf(a, pow(maxf(0.0, 1.0 - r * 2.4), 2.0))
			"leaf": var w := 0.42 * sin((v * 0.5 + 0.5) * PI) * (1.0 - v * 0.35); a = smoothstep(0.0, 0.08, w - absf(u)); l = 0.72 + 0.28 * smoothstep(0.0, 0.07, absf(u)) + 0.12 * sin((v + absf(u)) * 16.0)
			"petal": var w := 0.55 * sqrt(maxf(0.0, 1.0 - v * v)) * (0.6 + 0.4 * v); a = smoothstep(0.0, 0.12, w - absf(u)); l = 0.8 + 0.2 * v
			"flake": a = smoothstep(1.0, 0.25, r + rnd.get_noise_2d(x * 2.0, y * 2.0) * 0.5)
			"smoke": a = smoothstep(1.0, 0.1, r + rnd.get_noise_2d(x * 1.6, y * 1.6) * 0.75) * 0.75; l = 0.85 + rnd.get_noise_2d(x, y) * 0.3
			"ring": a = smoothstep(0.18, 0.0, absf(r - 0.78))
			"streak": a = maxf(0.0, 1.0 - absf(u) * 14.0) * smoothstep(1.0, 0.3, absf(v))
		im.set_pixel(x, y, Color(l, l, l, clampf(a, 0.0, 1.0)))
	im.generate_mipmaps(); var t := ImageTexture.create_from_image(im); tex_cache[k] = t; return t

## mode: "lit" soft shaded, "add" glowing, "mix" plain blended
static func pmat(k: String, mode := "mix", bill := true, soft := 0.4) -> StandardMaterial3D:
	var key := [k, mode, bill]; if mat_cache.has(key): return mat_cache[key]
	var m := StandardMaterial3D.new(); m.albedo_texture = sprite(k); m.vertex_color_use_as_albedo = true; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED if mode != "lit" else BaseMaterial3D.SHADING_MODE_PER_PIXEL; m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if mode == "add": m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; m.disable_fog = true
	if mode == "lit" and k in ["leaf", "petal", "maple"]: m.backlight_enabled = true; m.backlight = Color(0.7, 0.7, 0.7)   # leaves let the light through
	if bill: m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.billboard_keep_scale = true
	if soft > 0.0: m.proximity_fade_enabled = true; m.proximity_fade_distance = soft
	mat_cache[key] = m; return m

static func ramp(cs: Array) -> GradientTexture1D:
	var g := Gradient.new(); g.offsets = PackedFloat32Array(range(cs.size()).map(func(i): return float(i) / maxf(1, cs.size() - 1))); g.colors = PackedColorArray(cs.map(func(c): return Color(c) if c is String else c)); var t := GradientTexture1D.new(); t.gradient = g; return t

static func curve(vs: Array) -> CurveTexture:
	var c := Curve.new(); c.max_value = 4.0; for i in vs.size(): c.add_point(Vector2(float(i) / maxf(1, vs.size() - 1), vs[i]))
	var t := CurveTexture.new(); t.curve = c; return t

## General particle emitter. o: n, life, box/radius, vel [min,max], dir, spread, grav, size [min,max], cols, grow, spin, turb, tex, mode, once, explode, flat, vary, drag, orbit, local, bill
static func parts(o: Dictionary) -> GPUParticles3D:
	var p := GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); p.amount = int(o.get("n", 32)); p.lifetime = o.get("life", 1.0); p.one_shot = o.get("once", false); p.explosiveness = o.get("explode", 0.0); p.randomness = 0.4; p.local_coords = o.get("local", false); p.preprocess = o.get("pre", 0.0); p.fixed_fps = 0; p.interpolate = false
	if o.has("box"): m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = o.box
	elif o.has("ring"): m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING; m.emission_ring_axis = Vector3.UP; m.emission_ring_radius = o.ring; m.emission_ring_inner_radius = o.get("ring_in", o.ring * 0.9); m.emission_ring_height = o.get("ring_h", 0.1)
	elif o.has("radius"): m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; m.emission_sphere_radius = o.radius
	var v: Array = o.get("vel", [0.0, 0.5]); m.direction = o.get("dir", Vector3.UP); m.spread = o.get("spread", 180.0); m.initial_velocity_min = v[0]; m.initial_velocity_max = v[1]; m.gravity = o.get("grav", Vector3.ZERO); m.flatness = o.get("flat", 0.0); var z: Array = o.get("size", [0.1, 0.2]); m.scale_min = z[0]; m.scale_max = z[1]; var up: bool = o.get("tex", "") == "flame"; m.angle_min = -24.0 if up else 0.0; m.angle_max = 24.0 if up else 360.0; var sp: float = o.get("spin", 0.0); m.angular_velocity_min = -sp; m.angular_velocity_max = sp
	if o.has("drag"): m.damping_min = o.drag * 0.7; m.damping_max = o.drag
	if o.has("orbit"): m.orbit_velocity_min = o.orbit; m.orbit_velocity_max = o.orbit
	if o.has("out"): m.radial_velocity_min = o.out[0]; m.radial_velocity_max = o.out[1]
	if o.has("cols"): m.color_ramp = ramp(o.cols)
	if o.has("vary"): m.color_initial_ramp = ramp(o.vary)
	if o.has("grow"): m.scale_curve = curve(o.grow)
	if o.has("turb"): m.turbulence_enabled = true; m.turbulence_noise_strength = o.turb; m.turbulence_noise_scale = o.get("turbs", 3.0); m.turbulence_influence_min = 0.04; m.turbulence_influence_max = 0.12; m.turbulence_noise_speed = Vector3(0.4, 0.1, 0.3)
	if o.has("trail"): p.trail_enabled = true; p.trail_lifetime = o.trail
	if o.get("fly3d", false): m.particle_flag_rotate_y = false; m.particle_flag_align_y = false
	p.process_material = m; var q := QuadMesh.new(); q.size = Vector2(o.get("wide", 1.0), o.get("tall", 1.0)); q.material = pmat(o.get("tex", "dot"), o.get("mode", "add"), o.get("bill", true), o.get("soft", 0.4)); if o.get("align", false): m.particle_flag_align_y = true; q.material = pmat(o.get("tex", "dot"), o.get("mode", "add"), false, 0.0)
	p.draw_pass_1 = q; p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var R: float = o.get("reach", 6.0); p.visibility_aabb = AABB(Vector3(-R, -R, -R), Vector3(R, R, R) * 2.0); return p

## A burning fire: painted tongues, embers that sail up, a little smoke. k is its size, tint an element's colours (or none for wood).
static func fire(k := 1.0, tint: Array = []) -> Node3D:
	var n := Node3D.new(); n.name = "Flames"
	for i in 3:
		var q := MeshInstance3D.new(); var m := QuadMesh.new(); var w: float = [1.05, 0.72, 0.66][i] * k; var h: float = [1.30, 1.02, 0.84][i] * k; m.size = Vector2(w, h); m.center_offset = Vector3(0, h * 0.5, [-0.10, 0.06, 0.16][i] * k); q.mesh = m
		var s := ShaderMaterial.new(); s.shader = Mats.shader("fire"); s.set_shader_parameter("seed", 0.17 + i * 0.37 + randf() * 0.2); s.set_shader_parameter("pace", [0.95, 1.2, 1.35][i]); s.render_priority = i
		if tint.size() == 3: s.set_shader_parameter("core", Color(tint[0])); s.set_shader_parameter("mid", Color(tint[1])); s.set_shader_parameter("edge", Color(tint[2]))
		q.material_override = s; q.position = Vector3([0.0, -0.17, 0.19][i] * k, 0, 0); q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.custom_aabb = AABB(Vector3(-1, -0.2, -1) * k, Vector3(2, 2.2, 2) * k); n.add_child(q)
	var c: Array = tint if tint.size() == 3 else ["ffe08a", "ff7a1c", "a82008"]; var none := Color(c[2]); none.a = 0.0
	n.add_child(parts({n = int(16 * k) + 4, life = 2.6, box = Vector3(0.22, 0.05, 0.22) * k, dir = Vector3.UP, spread = 14.0, vel = [0.7, 1.7], grav = Vector3(0, 0.25, 0), size = [0.012, 0.032], turb = 1.4, tex = "dot", cols = [Color(c[0]) * 1.6, Color(c[1]) * 1.6, none], reach = 5.0, soft = 0.0}))
	n.add_child(parts({n = 7, life = 3.4, box = Vector3(0.12, 0.05, 0.12) * k, dir = Vector3.UP, spread = 9.0, vel = [0.35, 0.7], size = [0.35 * k, 0.75 * k], spin = 14.0, tex = "smoke2", mode = "mix", grow = [0.4, 1.0, 1.7], cols = [Color(0.32, 0.27, 0.26, 0.0), Color(0.32, 0.27, 0.26, 0.10), Color(0.36, 0.32, 0.32, 0.0)], reach = 5.0})); n.get_child(-1).position.y = 0.9 * k
	for q: GeometryInstance3D in n.get_children(): q.visibility_range_end = 90.0 if q is MeshInstance3D else 45.0
	return n

## Small flames for candles, one at each point; only the first `lit` of them burn.
static func candles(at: Array, lit: int) -> Node3D:
	var n := Node3D.new(); n.name = "Candles"; var m := QuadMesh.new(); m.size = Vector2(0.034, 0.062); m.center_offset = Vector3(0, 0.026, 0)
	for i in mini(lit, at.size()):
		var q := MeshInstance3D.new(); q.mesh = m; var s := ShaderMaterial.new(); s.shader = Mats.shader("candle"); s.set_shader_parameter("seed", 0.13 + i * 0.271); q.material_override = s
		q.position = at[i]; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.custom_aabb = AABB(Vector3(-0.1, -0.1, -0.1), Vector3(0.2, 0.25, 0.2)); q.visibility_range_end = 60.0; n.add_child(q)
	return n

static func weather(k: String) -> GPUParticles3D:
	var p: GPUParticles3D
	match k:
		"leaf": p = parts({n = 420, life = 9.0, box = Vector3(26, 9, 26), dir = Vector3(0.8, -0.25, 0.6), spread = 22.0, vel = [0.9, 2.6], grav = Vector3(0, -0.12, 0), size = [0.09, 0.20], spin = 160.0, turb = 1.6, turbs = 2.0, tex = "leaf", mode = "lit", vary = ["d8561a", "f0a028", "a82e14", "e8c040"], cols = [Color(1, 1, 1, 0), Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)], pre = 9.0, reach = 40.0, soft = 0.0})
		"snow": p = parts({n = 1400, life = 8.0, box = Vector3(24, 10, 24), dir = Vector3(0.5, -1.0, 0.35), spread = 15.0, vel = [0.8, 1.7], size = [0.025, 0.07], turb = 0.9, tex = "flake", mode = "mix", cols = [Color(1, 1, 1, 0), Color(1, 1, 1, 0.9), Color(1, 1, 1, 0.9), Color(1, 1, 1, 0)], pre = 8.0, reach = 40.0, soft = 0.0})
		"pollen": p = parts({n = 420, life = 10.0, box = Vector3(20, 7, 20), vel = [0.05, 0.35], size = [0.02, 0.055], turb = 1.0, tex = "dot", mode = "add", vary = ["e8f090", "ffd8f0", "b8f0a0"], cols = [Color(1, 1, 1, 0), Color(1, 1, 1, 0.8), Color(1, 1, 1, 0)], pre = 10.0, reach = 34.0, soft = 0.0})
		"petal": p = parts({n = 380, life = 9.0, box = Vector3(24, 9, 24), dir = Vector3(0.7, -0.3, 0.6), spread = 25.0, vel = [0.6, 1.8], size = [0.06, 0.12], spin = 120.0, turb = 1.3, tex = "petal", mode = "lit", vary = ["ffc0d4", "ffe4ec", "f090b0"], cols = [Color(1, 1, 1, 0), Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)], pre = 9.0, reach = 40.0, soft = 0.0})
		"rain": p = parts({n = 1600, life = 0.9, box = Vector3(18, 2, 18), dir = Vector3(0.10, -1.0, 0.06), spread = 1.0, vel = [15.0, 18.0], size = [0.6, 1.0], wide = 0.02, tall = 0.7, tex = "streak", mode = "mix", cols = [Color(0.8, 0.9, 0.85, 0.32), Color(0.8, 0.9, 0.85, 0.32)], reach = 34.0, align = true, soft = 0.0})
		"dust": p = parts({n = 260, life = 8.0, box = Vector3(20, 6, 20), dir = Vector3(0.8, 0.1, 0.6), spread = 25.0, vel = [0.4, 1.6], size = [0.02, 0.05], turb = 0.8, tex = "dot", mode = "add", vary = ["ffe0a0", "fff4d0"], cols = [Color(1, 1, 1, 0), Color(1, 1, 1, 0.7), Color(1, 1, 1, 0)], pre = 8.0, reach = 34.0, soft = 0.0})
		_: p = parts({n = 420, life = 11.0, box = Vector3(22, 9, 22), dir = Vector3(0.2, -1.0, 0.1), spread = 30.0, vel = [0.1, 0.4], size = [0.02, 0.05], turb = 0.6, tex = "flake", mode = "mix", vary = ["c8ccd0", "8a9098"], cols = [Color(1, 1, 1, 0), Color(1, 1, 1, 0.8), Color(1, 1, 1, 0)], pre = 11.0, reach = 36.0, soft = 0.0})
	p.set_meta("up", 7.0 if k == "rain" else 3.0); return p

static var level := 3
## 0 low .. 3 extreme
static func quality(a: Atmos) -> void:
	var e := a.env; e.volumetric_fog_enabled = level >= 1; e.ssil_enabled = level >= 2; e.ssao_enabled = level >= 1; e.sdfgi_enabled = false; a.sun.directional_shadow_max_distance = [90.0, 130.0, 190.0, 220.0][level]; a.pp("paint", 0.75 if level >= 1 else 0.0)
