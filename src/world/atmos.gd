class_name Atmos
extends Node3D
## Sky, sun, fog, weather and the final paint pass. One dictionary per mood; blends between moods over time.

const MOODS := {
	"golden": {sun = [-21.0, 128.0], sunc = "ffcf94", sune = 3.6, amb = "a8b6e0", ambe = 0.95, top = "3a6ea8", mid = "c8bfae", low = "ffd08a", ground = "6a5440", lit = "ffe8c4", dark = "9a90b0", cover = 0.46, fog = "e9c79c", fogd = 0.0007, vol = 0.0035, volc = "f6d9b0", expo = 1.35, shade = "2f2a4a", light = "ffe9c4", edge = [1.2, 0.72, 0.48], season = [0.0, 0.0, 0.0, 0.08], leaf = 1.0, wind = 1.0, window = 2.2, passing = 0.55},
	"firstsnow": {sun = [-24.0, 128.0], sunc = "ffdcb8", sune = 1.7, amb = "9fb4dc", ambe = 0.85, top = "6d8db4", mid = "c9c8d0", low = "ffd9b0", ground = "6a6468", lit = "fff0e0", dark = "9aa0b8", cover = 0.62, fog = "cfd0da", fogd = 0.0028, vol = 0.012, volc = "e6e2e4", expo = 1.05, shade = "3a4468", light = "fff0de", edge = [1.05, 0.85, 0.75], season = [0.62, 0.05, 0.0, 0.0], snow = 0.6, leaf = 0.25, wind = 0.6, window = 2.6, passing = 0.25},
	"dusk": {sun = [-9.0, 236.0], sunc = "ff9a5a", sune = 1.5, amb = "6a78b8", ambe = 0.62, top = "2a3a6c", mid = "a8688c", low = "ff9a58", ground = "3a2c30", lit = "ffb890", dark = "5a4a78", cover = 0.46, fog = "9a7088", fogd = 0.0030, vol = 0.016, volc = "c89aa0", expo = 1.1, shade = "28264c", light = "ffd8b8", edge = [1.25, 0.62, 0.55], season = [0.0, 0.0, 0.0, 0.0], leaf = 0.7, wind = 0.7, window = 3.2},
	"bluehour": {sun = [-14.0, 40.0], sunc = "9fc0ff", sune = 1.15, amb = "5f80c8", ambe = 0.95, top = "0e1c44", mid = "3a5f9c", low = "9fb4d8", ground = "2a3a54", lit = "a8c4ea", dark = "3a4c78", cover = 0.34, fog = "6f90c0", fogd = 0.0036, vol = 0.016, volc = "88a8d8", expo = 1.2, shade = "1c2c58", light = "dcebff", edge = [0.62, 0.80, 1.25], season = [1.0, 0.0, 0.0, 0.0], aurora = 1.0, stars = 0.7, snow = 1.0, wind = 0.8, window = 3.0},
	"dawn": {sun = [-12.0, 62.0], sunc = "ffc8a0", sune = 1.9, amb = "9aa8dc", ambe = 0.8, top = "5078b8", mid = "e8b8b8", low = "ffd09a", ground = "6a6474", lit = "ffe0cc", dark = "8a88b0", cover = 0.45, fog = "e0c0c0", fogd = 0.0026, vol = 0.013, volc = "f4d4c4", expo = 1.08, shade = "38406c", light = "fff0e0", edge = [1.15, 0.78, 0.70], season = [0.55, 0.35, 0.0, 0.0], wind = 0.7, window = 2.0, passing = 0.3},
	"greenrain": {sun = [-27.0, 214.0], sunc = "fff0c4", sune = 2.0, amb = "a4cdd0", ambe = 0.85, top = "4f98ae", mid = "b4dccb", low = "fff1cc", ground = "4a5c38", lit = "fffaf0", dark = "93b6ba", cover = 0.52, fog = "cfe4cc", fogd = 0.0017, vol = 0.010, volc = "f0f4d4", expo = 1.04, shade = "1f3f52", light = "fff6dc", edge = [1.12, 0.92, 0.72], season = [0.0, 0.40, 1.0, 0.0], pollen = 1.0, petal = 0.5, rain = 0.35, wind = 0.7, window = 2.0, satur = 1.12, passing = 0.35},
	"clearspring": {sun = [-38.0, 200.0], sunc = "fff0d0", sune = 2.1, amb = "a0c0e0", ambe = 0.75, top = "4a8acc", mid = "a8d0e8", low = "e8f0dc", ground = "4a5a34", lit = "ffffff", dark = "a0b0c8", cover = 0.42, fog = "c8dce0", fogd = 0.0018, vol = 0.009, volc = "f0f0e0", expo = 1.02, shade = "2c4458", light = "fff8e4", edge = [1.05, 0.95, 0.65], season = [0.0, 0.1, 1.0, 0.0], petal = 1.0, wind = 0.8, window = 1.2, passing = 0.55},
	"noon": {sun = [-48.0, 120.0], sunc = "fff0d0", sune = 3.1, amb = "8fa9ea", ambe = 0.80, top = "1a62c0", mid = "7cc2ec", low = "ffeccb", ground = "c89858", lit = "ffffff", dark = "c4b8d0", cover = 0.24, fog = "f6d8b0", fogd = 0.0010, vol = 0.0020, volc = "ffecc8", expo = 0.80, shade = "34265a", light = "fff2d4", edge = [1.2, 0.85, 0.55], season = [0.0, 0.0, 0.0, 0.0], dust = 1.0, wind = 0.9, window = 0.6, satur = 1.30, passing = 0.5, fill = 1.9},
	"sunset": {sun = [-7.0, 262.0], sunc = "ff8a4a", sune = 2.1, amb = "7a70b8", ambe = 0.62, top = "28306c", mid = "c85a78", low = "ff8a3c", ground = "5a3830", lit = "ffb07c", dark = "7a4a78", cover = 0.40, fog = "d87a68", fogd = 0.0020, vol = 0.012, volc = "f09a70", expo = 1.08, shade = "2c2050", light = "ffdcb0", edge = [1.3, 0.55, 0.50], season = [0.0, 0.0, 0.0, 0.0], stars = 0.5, wind = 0.6, window = 3.0, passing = 0.4},
	"grey": {sun = [-42.0, 24.0], sunc = "e8eef6", sune = 0.95, amb = "b0bccf", ambe = 1.15, top = "687280", mid = "a4adb7", low = "ced4d8", ground = "8c9298", lit = "d6dbe0", dark = "8d95a0", cover = 0.68, fog = "c2c9ce", fogd = 0.0056, vol = 0.006, volc = "e2e8ee", expo = 1.06, shade = "2a323e", light = "f6f8fb", edge = [0.80, 0.90, 1.10], season = [0.0, 0.12, 0.0, 0.0], ash = 0.6, wind = 0.35, window = 2.5, satur = 1.05},
	"afternoon": {sun = [-33.0, 46.0], sunc = "ffe8c0", sune = 3.1, amb = "a6b6e8", ambe = 0.95, top = "2a72c2", mid = "93c6ea", low = "f6ead0", ground = "8a8450", lit = "fff6e0", dark = "c2b2d2", cover = 0.40, fog = "dfe0dc", fogd = 0.0004, vol = 0.0020, volc = "ffe8bc", expo = 0.98, shade = "33284e", light = "fff0cc", edge = [1.25, 0.85, 0.40], season = [0.0, 0.0, 0.0, 0.16], leaf = 1.0, gold = 1.0, wind = 0.8, window = 1.6, passing = 0.5},
	"night": {sun = [-38.0, 215.0], sunc = "8fa8e0", sune = 0.75, amb = "4a5c98", ambe = 0.72, top = "0a1230", mid = "1e2c58", low = "3a4c80", ground = "181c30", lit = "5a6a98", dark = "20284c", cover = 0.34, fog = "2c3a68", fogd = 0.0030, vol = 0.014, volc = "5068a0", expo = 1.25, shade = "141c40", light = "c8d8ff", edge = [0.62, 0.72, 1.15], season = [0.0, 0.0, 0.0, 0.0], stars = 1.0, moon = 1.0, leaf = 0.3, wind = 0.5, window = 4.0},
	"oak": {sun = [-50.0, 30.0], sunc = "ffd8a8", sune = 0.0, amb = "6a5a48", ambe = 0.4, top = "0a0806", mid = "0e0a08", low = "120c08", ground = "080604", lit = "222222", dark = "111111", cover = 0.0, fog = "4a3420", fogd = 0.008, vol = 0.026, volc = "c89a60", expo = 1.35, shade = "2c1c28", light = "ffe4b8", edge = [1.25, 0.72, 0.45], season = [0.0, 0.0, 0.0, 0.0], pollen = 0.5, wind = 0.15, window = 1.0, closed = 1.0},
	"barrow": {sun = [-50.0, 30.0], sunc = "ffd8a8", sune = 0.0, amb = "56606c", ambe = 0.4, top = "060709", mid = "090a0c", low = "0a0b0d", ground = "050506", lit = "222222", dark = "111111", cover = 0.0, fog = "26303a", fogd = 0.014, vol = 0.026, volc = "8a9aa8", expo = 1.4, shade = "1a2430", light = "f0e4d0", edge = [1.1, 0.78, 0.62], season = [0.0, 0.2, 0.0, 0.0], wind = 0.1, window = 1.0, closed = 1.0, satur = 1.12},
	"icehall": {sun = [-50.0, 30.0], sunc = "9fc0ff", sune = 0.0, amb = "5a7ab8", ambe = 0.5, top = "0c1830", mid = "14284c", low = "1c3460", ground = "0a1424", lit = "222222", dark = "111111", cover = 0.0, fog = "2c4c88", fogd = 0.0045, vol = 0.012, volc = "6c98d8", expo = 1.12, shade = "14224c", light = "e4f0ff", edge = [0.60, 0.82, 1.25], season = [0.0, 0.0, 0.0, 0.0], snow = 0.25, wind = 0.15, window = 2.5, closed = 1.0},
	"cradle": {sun = [-50.0, 30.0], sunc = "d8f0a0", sune = 0.0, amb = "5a7a58", ambe = 0.45, top = "0a120a", mid = "101c0e", low = "14240f", ground = "080e06", lit = "222222", dark = "111111", cover = 0.0, fog = "33506a", fogd = 0.006, vol = 0.017, volc = "b8c8a8", expo = 1.18, shade = "1c2448", light = "fff2d0", edge = [1.15, 0.78, 0.86], season = [0.0, 0.2, 0.0, 0.0], pollen = 1.0, petal = 0.3, wind = 0.25, window = 1.0, closed = 1.0, satur = 1.02},
	"mirrors": {sun = [-76.0, 24.0], sunc = "fff0c8", sune = 1.3, amb = "c8a068", ambe = 0.5, top = "3a78c0", mid = "8ab8e0", low = "f0e4b8", ground = "8a6430", lit = "fffaf0", dark = "d8e0e8", cover = 0.25, fog = "e0c488", fogd = 0.0014, vol = 0.006, volc = "ffe8bc", expo = 0.86, shade = "3a2a44", light = "fff4d0", edge = [1.25, 0.85, 0.45], season = [0.0, 0.0, 0.0, 0.0], dust = 0.4, wind = 0.15, window = 1.5, closed = 1.0, satur = 1.16},
	"mirrors_dusk": {sun = [-9.0, 180.0], sunc = "ff9a58", sune = 2.4, amb = "a87078", ambe = 0.45, top = "1c2450", mid = "7a4a78", low = "ff9a50", ground = "4a2c28", lit = "ffb080", dark = "7a4a68", cover = 0.40, fog = "d88a68", fogd = 0.0025, vol = 0.012, volc = "ffa878", expo = 0.98, shade = "3a2440", light = "ffe0b8", edge = [1.25, 0.70, 0.45], season = [0.0, 0.0, 0.0, 0.0], stars = 0.6, dust = 0.2, wind = 0.2, window = 1.6, closed = 1.0},
	"throne": {sun = [-38.0, 200.0], sunc = "ffd488", sune = 1.7, amb = "b08a58", ambe = 0.5, top = "8a6430", mid = "c89850", low = "ffd890", ground = "5a3c18", lit = "fff0c8", dark = "d8a870", cover = 0.5, fog = "e8b868", fogd = 0.002, vol = 0.009, volc = "ffe0a0", expo = 0.9, shade = "34203c", light = "fff0c4", edge = [1.25, 0.80, 0.40], season = [0.0, 0.0, 0.0, 0.0], leaf = 1.0, gold = 1.0, wind = 0.3, window = 1.5, closed = 1.0, satur = 1.14},
	"indoors": {sun = [-50.0, 30.0], sunc = "ffd8a8", sune = 0.0, amb = "6a6478", ambe = 0.45, top = "0a0a10", mid = "0c0c12", low = "0e0c10", ground = "080808", lit = "222222", dark = "111111", cover = 0.0, fog = "2a2430", fogd = 0.010, vol = 0.020, volc = "8a7a78", expo = 1.2, shade = "1c1830", light = "ffe4c4", edge = [1.2, 0.72, 0.5], season = [0.0, 0.0, 0.0, 0.0], wind = 0.15, window = 1.0, closed = 1.0},
}
var env := Environment.new()
var we := WorldEnvironment.new()
var sun := DirectionalLight3D.new()
var sky := ShaderMaterial.new()
var post := ShaderMaterial.new()
var screen := ColorRect.new()
var layer := CanvasLayer.new()
var now := {}
var goal := {}
var blend_t := 1.0
var blend_len := 1.0
var from := {}
var emit := {}
var wind_clock := 0.0
var follow: Node3D
var lit_nodes := []

var drift := Vector2(randf(), randf()) * 900.0   # how far the wind has carried the clouds
var hush := 0.0                                  # 1 while a scene has the floor: no cloud crosses its sun
func _ready() -> void:
	var s := Sky.new(); sky.shader = Mats.shader("sky"); sky.set_shader_parameter("noise", load("res://assets/textures/noise.png")); s.sky_material = sky; s.radiance_size = Sky.RADIANCE_SIZE_256; s.process_mode = Sky.PROCESS_MODE_INCREMENTAL; env.sky = s; env.background_mode = Environment.BG_SKY; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_EXPONENTIAL; env.fog_aerial_perspective = 0.35; env.fog_sun_scatter = 0.10; env.fog_height_density = 0.0; env.fog_sky_affect = 0.12; env.volumetric_fog_sky_affect = 0.25; env.tonemap_agx_contrast = 1.45; env.tonemap_agx_white = 12.0; env.volumetric_fog_enabled = true; env.volumetric_fog_length = 110.0; env.volumetric_fog_detail_spread = 1.6; env.volumetric_fog_anisotropy = 0.40; env.volumetric_fog_ambient_inject = 0.25; env.volumetric_fog_gi_inject = 0.0
	env.ssao_enabled = true; env.ssao_radius = 1.4; env.ssao_intensity = 2.0; env.ssao_power = 1.5; env.ssil_enabled = true; env.ssil_radius = 4.0; env.ssil_intensity = 0.8; env.glow_enabled = true; env.glow_intensity = 0.45; env.glow_strength = 0.95; env.glow_bloom = 0.04; env.glow_hdr_threshold = 1.25; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN; for i in 7: env.set_glow_level(i, [0.0, 0.4, 0.7, 0.9, 0.8, 0.5, 0.0][i])
	we.environment = env; add_child(we); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.directional_shadow_max_distance = 190.0; sun.directional_shadow_split_1 = 0.07; sun.directional_shadow_split_2 = 0.19; sun.directional_shadow_split_3 = 0.45; sun.directional_shadow_blend_splits = true; sun.light_angular_distance = 0.6; sun.shadow_bias = 0.04; sun.shadow_normal_bias = 1.4; add_child(sun)
	layer.layer = 0; add_child(layer); screen.set_anchors_preset(Control.PRESET_FULL_RECT); screen.mouse_filter = Control.MOUSE_FILTER_IGNORE; post.shader = Mats.shader("post"); post.set_shader_parameter("noise", load("res://assets/textures/noise.png")); screen.material = post; layer.add_child(screen); Fx.quality(self)

static func full(m: Dictionary) -> Dictionary: var d := {leaf = 0.0, snow = 0.0, pollen = 0.0, petal = 0.0, rain = 0.0, dust = 0.0, ash = 0.0, gold = 0.0, aurora = 0.0, stars = 0.0, moon = 0.0, closed = 0.0, passing = 0.0, fill = 1.0, satur = 1.24}; d.merge(m, true); return d

func mood(name: String, over := 0.0, extra := {}) -> void:
	var g := full(MOODS.get(name, MOODS.golden)); g.merge(extra, true)
	if over <= 0.0 or now.is_empty(): now = g; goal = g; blend_t = 1.0; apply(now)
	else: from = now.duplicate(); goal = g; blend_t = 0.0; blend_len = over

func mix(a, b, t: float):
	if a is String: return "#" + Color(a).lerp(Color(b), t).to_html(false)
	if a is Array:
		var r := []
		for i in a.size(): r.append(lerpf(a[i], b[i], t))
		return r
	return lerpf(a, b, t)

func apply(m: Dictionary) -> void:
	sun.rotation_degrees = Vector3(m.sun[0], m.sun[1], 0); sun.light_color = Color(m.sunc); sun.light_energy = m.sune; sun.visible = m.sune > 0.01; env.ambient_light_color = Color(m.amb); env.ambient_light_energy = m.ambe; env.fog_light_color = Color(m.fog); env.fog_density = m.fogd; env.volumetric_fog_density = m.vol; env.volumetric_fog_albedo = Color(m.volc); env.volumetric_fog_ambient_inject = 0.25; env.tonemap_exposure = m.expo; env.fog_light_energy = 0.75 if m.closed < 0.5 else 0.2
	for k in ["top", "mid", "low", "ground"]: sky.set_shader_parameter(k, Color(m[k]))
	sky.set_shader_parameter("cloud_lit", Color(m.lit)); sky.set_shader_parameter("cloud_dark", Color(m.dark)); sky.set_shader_parameter("cover", m.cover); sky.set_shader_parameter("sun_col", Color(m.sunc)); sky.set_shader_parameter("sun_dir", sun.basis.z); sky.set_shader_parameter("stars", m.stars); sky.set_shader_parameter("aurora", m.aurora); sky.set_shader_parameter("moon", m.moon); sky.set_shader_parameter("sun_power", 5.0 if m.moon < 0.5 and m.closed < 0.5 else 0.0)
	RenderingServer.global_shader_parameter_set("season", Vector4(m.season[0], m.season[1], m.season[2], m.season[3])); RenderingServer.global_shader_parameter_set("shade_tint", Vector4(m.edge[0], m.edge[1], m.edge[2], 1.0)); post.set_shader_parameter("satur", m.satur); post.set_shader_parameter("shadow_tone", Color(m.shade).lerp(Color(0.5, 0.5, 0.5), 0.72)); post.set_shader_parameter("light_tone", Color(m.light).lerp(Color(1, 1, 1), 0.3) * 0.5); if Kit.window: Kit.window.emission_energy_multiplier = m.window
	for k in ["leaf", "snow", "pollen", "petal", "rain", "dust", "ash"]: _drift(k, m[k])

func _drift(k: String, amt: float) -> void:
	if amt < 0.03: if emit.has(k): emit[k].emitting = false
	if amt < 0.03: return
	if not emit.has(k): emit[k] = Fx.weather(k); add_child(emit[k])
	emit[k].emitting = true; emit[k].amount_ratio = clampf(amt, 0.05, 1.0)

func _process(dt: float) -> void:
	if blend_t < 1.0:
		blend_t = minf(1.0, blend_t + dt / blend_len); var t := smoothstep(0.0, 1.0, blend_t); var m := {}
		for k in goal: m[k] = mix(from.get(k, goal[k]), goal[k], t)
		now = m; apply(now)
	var gust: float = now.get("wind", 1.0); hush = move_toward(hush, 1.0 if G.dir and G.dir.on else 0.0, dt * 0.4); drift = (drift + Vector2(0.8, 0.6) * dt * (3.5 + 4.0 * gust)).posmod(900.0); RenderingServer.global_shader_parameter_set("clouds", Vector4(now.get("passing", 0.0), hush, drift.x, drift.y)); wind_clock += dt * (0.55 + 0.45 * gust); RenderingServer.global_shader_parameter_set("wind", Vector4(0.8, 0.6, gust, wind_clock)); var cam := get_viewport().get_camera_3d()
	if cam: for k in emit: emit[k].global_position = cam.global_position + Vector3(0, emit[k].get_meta("up", 6.0), 0) - cam.global_basis.z * 6.0
	if is_instance_valid(follow): RenderingServer.global_shader_parameter_set("hero_pos", Vector4(follow.global_position.x, follow.global_position.y, follow.global_position.z, 0))

func pp(k: String, v) -> void: post.set_shader_parameter(k, v)

var state := {"reap": 0.0, "hurt": 0.0, "mono": 0.0, "fade": 0.0}
func ease_to(k: String, v: float, t := 0.4) -> void: var tw := create_tween().set_ignore_time_scale(true); tw.tween_method(func(x: float): state[k] = x; pp(k, x), state.get(k, 0.0), v, t)
func reap(on: bool) -> void: ease_to("reap", 1.0 if on else 0.0, 0.5 if on else 0.9)
