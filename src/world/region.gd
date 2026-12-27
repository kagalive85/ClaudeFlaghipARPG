class_name Region
extends Node3D
## Builds an outdoor region from its data folder: ground, water, plants, houses, props and collision.

signal built
var data := {}
var id := ""
var n := 1025
var size := 1024.0
var lo := 0.0
var hi := 1.0
var H := PackedFloat32Array()
var cover: Image
var ground: ShaderMaterial
var grass: Array[ShaderMaterial] = []
var things := {}          # id -> node, for interactive items
var said := ""
var part := 0.0
var step_ms := 12.0
var last := 0
var tex := {}
var cells := {}
var wind_t := 0.0

const LOOK := {
	"amberwold": {ramp = ["c4501a", "e0982e", "8f2a14"], ramp2 = ["d8a234", "c96f22", "a3b03a"], bush = ["b8662a", "8f8a34", "a33a1c"], tone = ["b08a36", "86803a"], grass = ["3a3012", "c4a048", "8f9440", "bd7c38"], amt = 0.30, own = 0.8, rock = "ad9381"},
	"waiting": {tall = 0.62, thin = 0.26, ramp = ["7d8f9c", "9fb4c2", "5f7284"], ramp2 = ["8fa3ae", "6f8794", "a9bcc8"], bush = ["6d7f86", "8b9da6", "566a72"], tone = ["9aa6ac", "7f8c8a"], grass = ["3a4646", "a9b8b4", "8fa09a", "c3cfcf"], amt = 0.25, own = 0.75, moss = 0.15, rock = "8ba1b9"},
	"overbloom": {ramp = ["f08cb4", "ffc4d4", "d8659c"], ramp2 = ["9ccc58", "f6b4c8", "6fae48"], bush = ["6fae42", "e07aa6", "93c85a"], leaf = ["5fa040", "8cc858", "4a8c4c"], petal = ["ff9ac0", "fff0e0", "c49af2"], tone = ["7faa44", "62994a"], grass = ["2c5226", "a2d25a", "6cb45a", "ee9cc0"], amt = 0.40, own = 0.8, moss = 0.9, rock = "7a9268"},
	"glassnoon": {ramp = ["b8a24a", "d8bf62", "8f8a3a"], ramp2 = ["a8a04a", "cdb55a", "7f8438"], bush = ["b09a48", "8a8a3c", "cbb060"], leaf = ["b8a060", "d0bc78", "948a48"], petal = ["f0c860", "f8e8c0", "f0907a"], tone = ["d6a764", "bf8044"], path = 0.74, chips = ["8ed6d0", "d8f2ea", "5ba6a6"], tuft = ["a08a3e", "b89c50", "cdb068"], grass = ["5a4420", "cfa24e", "b08638", "dcb970"], amt = 0.55, own = 0.95, moss = 0.0, rock = "ffb569"},
	"stillwater": {ramp = ["7d8488", "959c9f", "666d73"], ramp2 = ["868d91", "707880", "9aa2a5"], bush = ["737b7e", "8b9396", "5f676c"], leaf = ["8b9396", "a2a8a8", "70787c"], tone = ["b2b2ae", "9a9c9e"], grass = ["5a5e60", "c6c8c2", "a2a6a4", "d8d8d0"], amt = 0.35, own = 0.8, moss = 0.1, rock = "b1b4bb"},
	"evergold": {ramp = ["f0a62c", "ffd468", "e07a22"], ramp2 = ["ffc850", "ea9430", "ffe08a"], bush = ["4f7a2c", "86983a", "c9a83e"], leaf = ["5c8a34", "a8b04a", "d8b848"], petal = ["fff4e0", "ffc2c8", "ffd870"], hedge = ["5c8c30", "88a63c", "c8b84a"], wild = ["ffffff", "ffe27a", "ff9ab0"], lawn = 1.0, path = 0.80, tone = ["6c9238", "8f9a42"], grass = ["27431a", "b4c24e", "8fb048", "ffe07a"], amt = 0.5, own = 0.9, moss = 0.3, rock = "e4b575"}}

## Pieces that shine: where the flame is, colour, strength, reach, flicker.
const FLAME := {"hall/brazier": [Vector3(0, 0.98, 0), 0.66], "make/campfire": [Vector3(0, 0.10, 0), 0.95], "make/forge": [Vector3(0, 1.14, 0.05), 0.62]}   # where a fire burns, and how large
const LAMP := {"make/campfire": [Vector3(0, 0.9, 0), "ff9a4a", 1.7, 10.0, 0.32], "make/lamp": [Vector3(0, 2.55, 0.42), "ffb45a", 1.5, 8.5, 0.15], "fae/lamp": [Vector3(0, 2.4, 0), "ffc860", 1.6, 9.0, 0.0], "make/lamp_hand": [Vector3(0, -0.28, 0), "ffb45a", 1.4, 8.0, 0.2], "hall/lamp_ice": [Vector3(0, 2.3, 0), "8fd0ff", 2.0, 9.0, 0.0], "hall/brazier": [Vector3(0, 1.35, 0), "ff9a48", 2.4, 11.0, 0.35], "hall/lamp_sun": [Vector3(0, 2.4, 0), "ffdf90", 2.2, 10.0, 0.0], "deep/shroom": [Vector3(0, 0.5, 0), "8affc0", 0.8, 5.0, 0.0], "still/lamp": [Vector3(0, 3.0, 0.55), "b8d4f0", 1.5, 9.0, 0.0], "still/jetty_end": [Vector3(0, 3.2, -3.2), "c4daf4", 2.2, 11.0, 0.0], "still/house": [Vector3(0, 2.2, 3.0), "ffd8a0", 1.3, 7.0, 0.1], "still/ferry": [Vector3(0, 2.2, 5.6), "ffc890", 1.4, 8.0, 0.1], "wait/lamp": [Vector3(0, 2.6, 0), "9cd4ff", 2.0, 10.0, 0.0], "wait/bridge_statue": [Vector3(0, 3.6, 0.8), "9cd4ff", 1.8, 9.0, 0.0], "wait/gatehouse": [Vector3(5.6, 5.0, 3.4), "ffb870", 2.4, 11.0, 0.15], "wait/pavilion": [Vector3(0, 3.0, 0), "9cd4ff", 1.8, 10.0, 0.0]}
var clock := 0
func say(t: String, p: float) -> void:
	if OS.has_environment("TIMES"): print("  %5d ms  %s" % [Time.get_ticks_msec() - clock, said])
	said = t; part = p; clock = Time.get_ticks_msec()

func breathe() -> void:
	if Time.get_ticks_msec() - last > step_ms: await get_tree().process_frame; last = Time.get_ticks_msec()

func raw(f: String) -> PackedByteArray: return FileAccess.get_file_as_bytes("res://assets/world/%s/%s" % [id, f])

# ------------------------------------------------------------------ under a roof
## What each place looks like once its Hour has been given back: whose hour, the colour laid over the baked light, and which panes change.
const DAWN := {"hollow_oak": ["", Color(1.2, 1.12, 0.95), "", ""], "gallery": ["orrin", Color(1.7, 1.12, 0.72), "glow:5ea8f4:glow=0.8", "ffb870"], "cradle": ["maelis", Color(1.25, 1.15, 0.95), "", ""], "mirrors": ["halcyon", Color(0.95, 0.58, 0.46), "glow:fff0c0:glow=1.2", "ff9a58"]}
func dawn(over := 0.0) -> void:
	if not DAWN.has(id): return
	var d: Array = DAWN[id]; var c: Color = d[1]; var to := Vector4(c.r, c.g, c.b, 1.0); var set_ := func(v: Vector4): RenderingServer.global_shader_parameter_set("room_tone", v)
	if over <= 0.0: set_.call(to)
	else: create_tween().tween_method(set_, Vector4.ONE, to, over)
	if d[2] != "":
		var m := Kit.solid(d[2]) as ShaderMaterial; var a: Color = m.get_shader_parameter("base")
		if over <= 0.0: m.set_shader_parameter("base", Color(d[3]))
		else: create_tween().tween_method(func(k: float): m.set_shader_parameter("base", a.lerp(Color(d[3]), k)), 0.0, 1.0, over)
	for l in get_children():
		if not (l is Light3D and l.light_color.b > l.light_color.r * 1.05 or id == "mirrors" and l is SpotLight3D): continue
		if over <= 0.0: l.light_color = Color("ffc48a")
		else: create_tween().tween_property(l, "light_color", Color("ffc48a"), over)

static func air_off() -> void: RenderingServer.global_shader_parameter_set("room_dim", Vector4(1, 1, 1, 0))
func _exit_tree() -> void: if data.has("indoor"): air_off()

func _indoor() -> void:
	var a: Dictionary = data.air; var d := Vector3i(int(a.dim[0]), int(a.dim[1]), int(a.dim[2])); var sl := d.x * d.y * 4; var b := raw("light.bin").decompress(sl * d.z * 6, FileAccess.COMPRESSION_DEFLATE); var S: Array[Image] = []
	for i in d.z * 6: S.append(Image.create_from_data(d.x, d.y, false, Image.FORMAT_RGBE9995, b.slice(i * sl, (i + 1) * sl)))
	var t := ImageTexture3D.new(); t.create(Image.FORMAT_RGBE9995, d.x, d.y, d.z * 6, false, S); tex.room = t; RenderingServer.global_shader_parameter_set("room_tex", t.get_rid()); RenderingServer.global_shader_parameter_set("room_lo", Vector4(a.lo[0], a.lo[1], a.lo[2], a.gap)); RenderingServer.global_shader_parameter_set("room_dim", Vector4(d.x, d.y, d.z, 1)); await breathe()
	say("Finding the way down", 0.2); if data.shell != "":
		var body := StaticBody3D.new(); body.collision_layer = 1 | 64; body.collision_mask = 0; body.name = "Shell"; add_child(body)
		for p in Kit.parts(data.shell): var m := MeshInstance3D.new(); m.mesh = p.mesh; m.transform = p.xf; m.name = p.name; m.gi_mode = GeometryInstance3D.GI_MODE_STATIC; add_child(m); if not String(p.name).begins_with("n_"): var c := CollisionShape3D.new(); c.shape = p.mesh.create_trimesh_shape(); c.transform = p.xf; body.add_child(c)
	say("Setting things in their places", 0.5); await _items(); say("Lighting the lamps", 0.9); _lamps(data.get("lights", [])); _shafts()
	for q in data.get("probes", []): var r := ReflectionProbe.new(); r.size = Vector3(q[3], q[4], q[5]); r.position = Vector3(q[0], q[1], q[2]); r.interior = true; r.box_projection = true; r.enable_shadows = true; r.ambient_mode = ReflectionProbe.AMBIENT_DISABLED; r.max_distance = 120.0; r.blend_distance = 2.0; r.update_mode = ReflectionProbe.UPDATE_ONCE; add_child(r)
	RenderingServer.global_shader_parameter_set("room_tone", Vector4.ONE)
	if DAWN.has(id) and DAWN[id][0] != "" and G.s.get("hours", []).has(DAWN[id][0]): dawn()
	say("", 1.0); built.emit()

var flick := []
func _lamps(L: Array) -> void:
	for l in L:
		var n: Light3D
		if l.has("d"): var s := SpotLight3D.new(); s.spot_range = l.r; s.spot_angle = l.a; s.spot_attenuation = 1.0; s.spot_angle_attenuation = 0.7; n = s; var d := Vector3(l.d[0], l.d[1], l.d[2]); s.basis = Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT)
		else: var o := OmniLight3D.new(); o.omni_range = l.r; n = o
		n.light_color = Color(l.c); n.light_energy = l.e; n.position = Vector3(l.x, l.y, l.z); n.shadow_enabled = bool(l.sh); n.shadow_bias = 0.05; n.light_volumetric_fog_energy = l.get("fog", 1.0); n.distance_fade_enabled = true; n.distance_fade_begin = 42.0; n.distance_fade_length = 14.0; n.distance_fade_shadow = 26.0; add_child(n); if l.f > 0.0: flick.append([n, l.e, l.f, randf() * 50.0])

func _shafts() -> void:
	for q in data.get("shafts", []):
		var a := Vector3(q.a[0], q.a[1], q.a[2]); var b := Vector3(q.b[0], q.b[1], q.b[2]); var c := CylinderMesh.new(); c.top_radius = q.r0; c.bottom_radius = q.r1; c.height = a.distance_to(b); c.cap_top = false; c.cap_bottom = false; c.radial_segments = 28; c.rings = 1; var m := MeshInstance3D.new(); m.mesh = c; var s := ShaderMaterial.new(); s.shader = Mats.shader("shaft"); s.set_shader_parameter("col", Color(q.c)); s.set_shader_parameter("k", q.k); m.material_override = s; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.position = (a + b) * 0.5; m.basis = Basis(Quaternion(Vector3.UP, (a - b).normalized())); add_child(m)

func _process(_dt: float) -> void:
	if flick.is_empty(): return
	var t := Time.get_ticks_msec() * 0.001
	for f in flick: var u: float = t * 7.0 + f[3]; f[0].light_energy = f[1] * (1.0 + f[2] * (sin(u) * 0.35 + sin(u * 2.7 + 1.0) * 0.25 + sin(u * 0.43) * 0.4))

func build(which: String) -> void:
	id = which; name = "Region"; last = Time.get_ticks_msec(); say("Reading the lie of the land", 0.0); data = JSON.parse_string(raw("region.json").get_string_from_utf8()); size = data.size
	if data.has("indoor"): await _indoor(); return
	air_off(); n = int(size) + 1; lo = data.lo; hi = data.hi
	var hb := raw("height.bin").decompress(n * n * 2, FileAccess.COMPRESSION_DEFLATE); H.resize(n * n); var F := PackedFloat32Array(); F.resize(n * n)
	for i in n * n: var v := hb.decode_u16(i * 2) / 65535.0; F[i] = v; H[i] = lo + v * (hi - lo)
	tex.height = ImageTexture.create_from_image(Image.create_from_data(n, n, false, Image.FORMAT_RF, F.to_byte_array())); cover = Image.new(); cover.load_png_from_buffer(raw("cover.dat")); tex.cover = ImageTexture.create_from_image(cover); var gi := Image.new(); gi.load_png_from_buffer(raw("growth.dat")); tex.growth = ImageTexture.create_from_image(gi)
	await breathe(); _terrain(); await breathe(); say("Letting the water in", 0.15); _water(); await breathe(); say("Planting the woods", 0.2); await _plants(); say("Raising roofs", 0.5); await _houses(); say("Setting things in their places", 0.75); await _items(); Critters.of(self); say("", 1.0); built.emit()

## Ground height. Indoors there is no height field, only the lowest floor.
func h(x: float, z: float) -> float:
	if H.is_empty(): return data.get("floor", 0.0)
	var a := clampf(x + size * 0.5, 0.0, size - 0.001); var b := clampf(z + size * 0.5, 0.0, size - 0.001); var i := int(a); var k := int(b); var u := a - i; var v := b - k; var o := k * n + i; return lerpf(lerpf(H[o], H[o + 1], u), lerpf(H[o + n], H[o + n + 1], u), v)

func at(x: float, z: float) -> Vector3: return Vector3(x, h(x, z), z)

func normal(x: float, z: float, e := 0.7) -> Vector3: return Vector3(h(x - e, z) - h(x + e, z), 2.0 * e, h(x, z - e) - h(x, z + e)).normalized()

## What leans with the ground, and how far. tools/world/settle.py reckons with the same numbers when it settles things into it.
const LEANS := ["Rock_", "Pebble_", "Bush_", "Fern_", "Plant_7", "Laetiporus"]
const LEAN := 0.92
func leans(k: String) -> bool: return LEANS.any(func(q): return k.contains(q))

## Red: 0..1 trodden path, 1..2 laid stone; green litter, blue rock, alpha wet.
func cover_at(x: float, z: float) -> Color:
	if cover == null: return Color(0, 0, 0, 0)
	var c := cover.get_pixel(clampi(int(x + size * 0.5), 0, cover.get_width() - 1), clampi(int(z + size * 0.5), 0, cover.get_height() - 1)); c.r *= 2.0; return c

func mark(m: String) -> Transform3D:
	var d: Dictionary = data.marks.get(m, {}); if not d.has("x"): return Transform3D(Basis(), at(0, 0))
	return Transform3D(Basis(Vector3.UP, deg_to_rad(d.yaw)), at(d.x, d.z) + Vector3(0, d.get("dy", 0.0), 0))

# ------------------------------------------------------------------ ground
static var patches := {}
static func patch(q: int, span: float) -> ArrayMesh:
	var key := Vector2(q, span); if patches.has(key): return patches[key]
	var V := PackedVector3Array(); var C := PackedColorArray(); var I := PackedInt32Array(); var m := q + 3
	for j in m: for i in m: var x := clampi(i - 1, 0, q); var z := clampi(j - 1, 0, q); var sk := i == 0 or j == 0 or i == m - 1 or j == m - 1; V.append(Vector3(x * span / q, 0, z * span / q)); C.append(Color(1.0 if sk else 0.0, 0, 0))
	for j in m - 1: for i in m - 1: var a := j * m + i; I.append_array([a, a + 1, a + m, a + 1, a + m + 1, a + m])
	var N := PackedVector3Array(); N.resize(V.size()); N.fill(Vector3.UP); var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = V; A[Mesh.ARRAY_NORMAL] = N; A[Mesh.ARRAY_COLOR] = C; A[Mesh.ARRAY_INDEX] = I; var me := ArrayMesh.new(); me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A); patches[key] = me; return me

func _feed(m: ShaderMaterial) -> void:
	for k in ["height", "cover", "growth"]: m.set_shader_parameter(k + "_map", tex[k])
	m.set_shader_parameter("region", size); m.set_shader_parameter("lo", lo); m.set_shader_parameter("span", hi - lo)

func _terrain() -> void:
	var g: String = data.get("ground", id); var L: Dictionary = LOOK.get(g, LOOK.amberwold); ground = ShaderMaterial.new(); ground.shader = Mats.shader("terrain"); _feed(ground); ground.set_shader_parameter("lawn", float(L.get("lawn", 0.0))); ground.set_shader_parameter("path_lum", float(L.get("path", 1.0))); ground.set_shader_parameter("sward_a", Color(L.grass[1])); ground.set_shader_parameter("sward_b", Color(L.grass[2])); ground.set_shader_parameter("sward_c", Color(L.grass[3])); ground.set_shader_parameter("col_set", load("res://assets/textures/ground/%s_col.jpg" % g)); ground.set_shader_parameter("nrm_set", load("res://assets/textures/ground/%s_nrm.jpg" % g)); ground.set_shader_parameter("ripple", {"glassnoon": 1.0, "stillwater": 0.55}.get(g, 0.0)); ground.set_shader_parameter("old_sand", {"glassnoon": Vector3(0.82, 0.60, 0.44), "stillwater": Vector3(0.70, 0.72, 0.78)}.get(g, Vector3.ONE)); ground.set_shader_parameter("laid", {"amberwold": Vector2(1, 1), "stillwater": Vector2(1, 1), "evergold": Vector2(1, 0)}.get(g, Vector2.ZERO)); ground.set_shader_parameter("tone_a", Color(L.tone[0])); ground.set_shader_parameter("tone_b", Color(L.tone[1])); ground.set_shader_parameter("tone_amt", L.amt)
	if data.has("glow"): ground.set_shader_parameter("glow_col", Color(data.glow))
	var T := 64.0; var k := int(size / T)
	for lv in 4:
		var me := patch([64, 32, 16, 8][lv], T); var near: float = [0.0, 100.0, 230.0, 460.0][lv]; var far: float = [100.0, 230.0, 460.0, 0.0][lv]
		for j in k: for i in k:
			var x := i * T - size * 0.5; var z := j * T - size * 0.5; var a := 1e9; var b := -1e9
			for q in 5: for r in 5: var y := h(x + q * 16, z + r * 16); a = minf(a, y); b = maxf(b, y)
			var mi := MeshInstance3D.new(); mi.mesh = me; mi.material_override = ground; mi.position = Vector3(x, 0, z); mi.custom_aabb = AABB(Vector3(0, a - 8, 0), Vector3(T, b - a + 14, T)); mi.visibility_range_begin = near; mi.visibility_range_end = far; mi.gi_mode = GeometryInstance3D.GI_MODE_STATIC if lv == 1 else GeometryInstance3D.GI_MODE_DISABLED; add_child(mi)
	var sh := HeightMapShape3D.new(); sh.map_width = n; sh.map_depth = n; sh.map_data = H; var b := StaticBody3D.new(); b.name = "Ground"; b.collision_layer = 1 | 64; b.collision_mask = 0; var cs := CollisionShape3D.new(); cs.shape = sh; b.add_child(cs); add_child(b)
	# grass: near tufts, far clumps, litter scraps, flowers
	var c: Array = L.grass; var kinds: Array = data.get("sward", [["blade", 0.31, 220, 33.0, 0.0, 0.38, 0.22, 0.0, 1.0], ["clump", 0.95, 210, 96.0, 32.0, 0.52, 0.30, 0.0, 1.0], ["leaf", 0.55, 110, 30.0, 0.0, 0.16, 0.30, 1.0, 0.55], ["flower", 1.35, 80, 52.0, 0.0, 0.46, 0.55, 0.0, 0.18]])
	for q in kinds:
		var m := ShaderMaterial.new(); m.shader = Mats.shader("grass"); _feed(m); var i := 0
		for p in ["cell", "count", "reach", "inner", "tall", "need", "litter_like", "rare"]: m.set_shader_parameter(p, float(q[i + 1]) * (float(L.get("tall", 1.0)) if p == "tall" else 1.0) + (float(L.get("thin", 0.0)) if p == "need" and q[0] in ["blade", "clump"] else 0.0)); i += 1
		m.set_shader_parameter("root", Color(c[0])); m.set_shader_parameter("tip_a", Color(c[1])); m.set_shader_parameter("tip_b", Color(c[2])); m.set_shader_parameter("tip_c", Color(c[3])); m.set_shader_parameter("lawn", float(L.get("lawn", 0.0)) if q[0] in ["blade", "clump"] else 0.0); m.set_shader_parameter("seed", grass.size() * 3.7); m.set_shader_parameter("of_ground", 1.0 if q[0] in ["blade", "clump", "reed"] else 0.0)
		if q[0] == "leaf": var ch: Array = L.get("chips", [L.ramp[0], L.ramp[1], L.ramp[2]]); m.set_shader_parameter("root", Color(ch[2])); m.set_shader_parameter("tip_a", Color(ch[0])); m.set_shader_parameter("tip_b", Color(ch[1])); m.set_shader_parameter("tip_c", Color(ch[2]))
		if q[0] == "flower": var f: Array = data.get("flower", L.get("wild", ["f2d8a0", "d86a3a", "b04a6a"])); m.set_shader_parameter("tip_a", Color(f[0])); m.set_shader_parameter("tip_b", Color(f[1])); m.set_shader_parameter("tip_c", Color(f[2]))
		var cnt := int(q[2]); var per := 1
		for t in ([6, 5, 4, 3, 2] if cnt > 150 else [2]):
			if cnt % t == 0:
				per = t
				break
		var side := cnt / per; grass.append(m); m.set_shader_parameter("side", float(side)); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = Sward.mesh(q[0]); mm.instance_count = side * side
		if slabs == null: slabs = Slabs.new(self); add_child(slabs)
		for t in per * per:
			var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; mi.name = "Sward_%s_%d" % [q[0], t]; mi.set_instance_shader_parameter("slab", Vector2(t % per, t / per)); add_child(mi); var w: float = side * float(q[1])
			slabs.rows.append([mi, (t % per) * w - cnt * float(q[1]) * 0.5, (t / per) * w - cnt * float(q[1]) * 0.5, w, float(q[1]) + 2.4, 0.0, 0.0])

## The grass is planted in squares around the eye. This tells the painter where each square lies, so that those out of sight cost nothing.
var slabs: Slabs
class Slabs:
	extends Node
	var reg: Region; var rows := []; var was := Vector3.INF; var turn := 0
	func _init(r: Region) -> void: reg = r; name = "Slabs"; process_mode = Node.PROCESS_MODE_ALWAYS; process_priority = 1000
	func _process(_dt: float) -> void:
		var c := get_viewport().get_camera_3d(); if c == null: return
		var p := c.global_position; var far := was.distance_to(p); var all := not (far < 6.0); var go := all or far >= 0.5; if go: was = p
		for i in rows.size():
			var q: Array = rows[i]; var mine := all or i % 16 == turn; if not go and not mine: continue
			var x: float = was.x + q[1]; var z: float = was.z + q[2]; var w: float = q[3]; var e: float = q[4]
			if mine:
				var a := INF; var b := -INF
				for k in 9: var y := reg.h(x + w * 0.5 * (k % 3), z + w * 0.5 * (k / 3)); a = minf(a, y); b = maxf(b, y)
				q[5] = a - 2.0 - w * 0.15; q[6] = b + 3.5 + w * 0.15
			q[0].custom_aabb = AABB(Vector3(x - e, q[5], z - e), Vector3(w + 2.0 * e, q[6] - q[5], w + 2.0 * e))
		turn = (turn + 1) % 16

# ------------------------------------------------------------------ water
func _water() -> void:
	for w in data.water:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var m := ShaderMaterial.new(); m.shader = Mats.shader("water"); m.set_shader_parameter("flow", w.get("flow", 1.0))
		for k in data.get("waterlook", {}): var v = data.waterlook[k]; m.set_shader_parameter(k, Color(v) if v is String else v)
		if w.kind == "ice": m.set_shader_parameter("ice", 1.0)
		if w.kind == "ribbon":
			var P: Array = w.pts; var L := 0.0; var W: float = w.w * 0.5
			for i in P.size():
				var a := Vector2(P[maxi(i - 1, 0)][0], P[maxi(i - 1, 0)][1]); var b := Vector2(P[mini(i + 1, P.size() - 1)][0], P[mini(i + 1, P.size() - 1)][1]); var d := (b - a).normalized(); var s := Vector2(-d.y, d.x); var c := Vector2(P[i][0], P[i][1]); if i > 0: L += c.distance_to(Vector2(P[i - 1][0], P[i - 1][1]))
				for q in 5: var u := q / 4.0; var e := c + s * (u * 2.0 - 1.0) * W; st.set_uv(Vector2(u, L)); st.set_color(Color(1, 0, 0)); st.set_normal(Vector3.UP); st.add_vertex(Vector3(e.x, P[i][2], e.y))
				if i > 0: for q in 4: var o := i * 5 + q; for t in [o, o + 1, o - 5, o + 1, o - 4, o - 5]: st.add_index(t)
		else:
			var R: float = w.r; var G := 24
			for j in G + 1: for i in G + 1: st.set_uv(Vector2(i, j)); st.set_color(Color(0, 0, 0)); st.set_normal(Vector3.UP); st.add_vertex(Vector3(w.x + (i * 2.0 / G - 1.0) * R, w.level, w.z + (j * 2.0 / G - 1.0) * R))
			for j in G: for i in G: var o := j * (G + 1) + i; for t in [o, o + 1, o + G + 1, o + 1, o + G + 2, o + G + 1]: st.add_index(t)
		var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; mi.name = "Water"; add_child(mi)

	if data.get("sea") != null: _sea(float(data.sea))

## An open sea: a fine sheet over the region and a coarse apron out to the horizon.
func _sea(y: float) -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var m := ShaderMaterial.new(); m.shader = Mats.shader("water"); m.set_shader_parameter("flow", 0.0); m.set_shader_parameter("swell", 0.30)
	for k in data.get("waterlook", {}): var v = data.waterlook[k]; m.set_shader_parameter(k, Color(v) if v is String else v)
	var R: float = data.size * 0.5 + 60.0; var cs := PackedFloat32Array([-2600.0, -1400.0, -700.0]); var n := int(R / 4.0); for i in n * 2 + 1: cs.append((i - n) * 4.0)
	for e in [700.0, 1400.0, 2600.0]: cs.append(e)
	var g := cs.size()
	for j in g: for i in g: st.set_uv(Vector2(i, j)); st.set_color(Color(0, 0, 0)); st.set_normal(Vector3.UP); st.add_vertex(Vector3(cs[i], y, cs[j]))
	for j in g - 1: for i in g - 1:
		var o := j * g + i; for t in [o, o + 1, o + g, o + 1, o + g + 1, o + g]: st.add_index(t)
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; mi.name = "WaterSea"; add_child(mi)

## Height of the water surface at a point, or -INF on dry land.
func water_at(x: float, z: float) -> float:
	if H.is_empty() and not data.has("water"): return -INF
	var y := h(x, z); var best := -INF
	if data.get("sea") != null and y < data.sea: best = data.sea
	for w in data.water:
		if w.kind == "ribbon":
			for i in range(0, w.pts.size(), 2): var p: Array = w.pts[i]; if absf(p[0] - x) < w.w and absf(p[1] - z) < w.w and Vector2(p[0] - x, p[1] - z).length() < w.w * 0.75 and y < p[2]: best = maxf(best, p[2])
		elif w.kind != "lava" and w.kind != "ice" and Vector2(w.x - x, w.z - z).length() < w.r and y < w.level: best = maxf(best, w.level)
	return best

# ------------------------------------------------------------------ plants and scattered pieces
func _plants() -> void:
	var L: Dictionary = LOOK.get(data.get("ground", id), LOOK.amberwold); _ramp("Leaves_TwistedTree", L.ramp); _ramp("Leaves_NormalTree", L.ramp2); _ramp("LeavesHedge", L.get("hedge", ["4a7026", "6f8a30", "a39a3a"]), 2.1); _ramp("HedgeWall", L.get("hedge", ["4a7026", "6f8a30", "a39a3a"]), 0.85); _ramp("Leaves", L.get("leaf", ["db5c1a", "eda82e", "9e2b14"])); _ramp("Flowers", L.get("petal", ["ffffff", "ffffff", "ffffff"])); _ramp("Grass", L.get("tuft", ["8a4a22", "7a7a2e", "56702a"]), 1.7 if L.has("tuft") else 1.0); Kit.mat("Flowers").set_shader_parameter("own_colour", 0.12 if L.has("petal") else 1.0); Kit.mat("Rocks").set_shader_parameter("tint", Color(L.rock)); Kit.mat("PathRocks").set_shader_parameter("tint", Color(L.rock)); for rk in ["Rocks", "PathRocks"]: Kit.mat(rk).set_shader_parameter("own", L.get("own", 0.35)); Kit.mat(rk).set_shader_parameter("moss", L.get("moss", 0.75))
	if data.has("pine"): _ramp("Leaves_Pine", data.pine)
	else: _ramp("Leaves_Pine", ["5f6a2a", "4a5c2c", "7a6a26"])
	var fb := raw("fields.bin"); var cnt := 0
	for k in data.fields: cnt += int(data.fields[k][1]) * 6
	if cnt > 0:
		var F := fb.decompress(cnt * 4, FileAccess.COMPRESSION_DEFLATE).to_float32_array()
		for k in data.fields:
			var o := int(data.fields[k][0]); var le := leans(k)
			for i in int(data.fields[k][1]): _plant(k, F[o + i * 6], F[o + i * 6 + 1], F[o + i * 6 + 2], F[o + i * 6 + 3], F[o + i * 6 + 4], F[o + i * 6 + 5], le)
			await breathe()
	for it in data.items: if String(it.k).begins_with("nature/"): _plant(it.k, it.x, it.z, it.r, it.s, it.get("tint", 0.5), it.get("y", 0.0), leans(it.k))
	await _flush()

func _ramp(m: String, r: Array, gain := 1.0) -> void:
	var s: ShaderMaterial = Kit.mat(m)
	for i in 3: var c := Color(r[i]).srgb_to_linear() * gain; s.set_shader_parameter(["ramp_a", "ramp_b", "ramp_c"][i], Color(minf(c.r, 0.9), minf(c.g, 0.9), minf(c.b, 0.9)).linear_to_srgb())

const CELL := 64.0
func _plant(k: String, x: float, z: float, yaw: float, s: float, tint: float, sink: float, le: bool) -> void:
	var c := Vector2i(floori(x / CELL), floori(z / CELL)); var key := [k, c]; if not cells.has(key): cells[key] = []
	var b := Basis(Vector3.UP, deg_to_rad(yaw)); if le: b = Basis(Quaternion(Vector3.UP, Vector3.UP.lerp(normal(x, z, 1.2 * s), LEAN).normalized())) * b
	cells[key].append([Transform3D(b.scaled(Vector3(s, s, s)), at(x, z) + Vector3(0, sink * s, 0)), tint])

func _flush() -> void:
	var bodies := {}
	for key in cells:
		var k: String = key[0]; var A: Array = cells[key]; var tree := k.contains("Tree") or k.contains("Pine"); var rock := k.contains("Rock_"); var mul := 1.0 if tree else 0.62 if rock else 0.42; var cut := 0.0 if tree else 0.30 if rock else 0.12
		var bb := AABB(A[0][0].origin, Vector3.ZERO); for a in A: bb = bb.expand(a[0].origin)
		bb = bb.grow(14.0 if tree else 4.0); if tree: bb.size.y += 26.0
		var rad := bb.size.length() * 0.5
		for l in 3:
			var me := Kit.lod(k, l); if me == null: continue
			var lim := [50.0, 126.0, 1e9]; if cut > 0.0 and l == 2 and cut * 1000.0 < 112.0 * mul: continue
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = me; mm.instance_count = A.size()
			for i in A.size(): mm.set_instance_transform(i, A[i][0]); mm.set_instance_custom_data(i, Color(A[i][1], l / 3.0, mul, cut))
			var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.custom_aabb = bb; mi.visibility_range_begin = maxf(0.0, ([0.0, 42.0, 112.0][l] * mul) - rad); mi.visibility_range_end = 0.0 if l == 2 and cut == 0.0 else (minf(lim[l] * mul, cut * 1000.0 if cut > 0.0 else 1e9) + rad); mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			if tree or l == 2 or (not rock and l > 0): mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)
		if tree:
			# shadows come from the simpler meshes, and only one of them at a time
			for l in [1, 2]:
				var me := Kit.lod(k, l); if me == null: continue
				var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = me; mm.instance_count = A.size()
				for i in A.size(): mm.set_instance_transform(i, A[i][0]); mm.set_instance_custom_data(i, Color(A[i][1], 0, 0, 0))
				var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.custom_aabb = bb; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; mi.visibility_range_begin = 0.0 if l == 1 else 100.0; mi.visibility_range_end = 100.0 if l == 1 else 340.0; add_child(mi)
		var sh := Kit.shape(k)
		if sh.size() and not k.begins_with("noon/shard"):
			# splinters are for looking at
			for a in A: _block(key[1], sh, a[0], k, bodies)
		await breathe()
	cells.clear()

func _block(c: Vector2i, sh: Array, xf: Transform3D, k: String, bodies: Dictionary) -> void:
	if not bodies.has(c): var b := StaticBody3D.new(); b.collision_layer = 1 | 64; b.collision_mask = 0; b.name = "Solid_%d_%d" % [c.x, c.y]; add_child(b); bodies[c] = b
	var s := xf.basis.get_scale().x; var r := Transform3D(xf.basis.orthonormalized(), xf.origin)
	for q in sh:
		var shp: Shape3D = q.shape
		if absf(s - 1.0) > 0.02: shp = _scaled(shp, s, k)
		var cs := CollisionShape3D.new(); cs.shape = shp; cs.transform = r * Transform3D(q.xf.basis, q.xf.origin * s); bodies[c].add_child(cs)

var sc_cache := {}
func grown(P: PackedVector3Array, k: float) -> PackedVector3Array:
	for i in P.size(): P[i] *= k
	return P

func _scaled(s: Shape3D, k: float, _n: String) -> Shape3D:
	k = snappedf(k, 0.1); var key := [s, k]; if sc_cache.has(key): return sc_cache[key]
	var r: Shape3D
	if s is CylinderShape3D: r = CylinderShape3D.new(); r.radius = s.radius * k; r.height = s.height * k
	elif s is BoxShape3D: r = BoxShape3D.new(); r.size = s.size * k
	elif s is ConvexPolygonShape3D: r = ConvexPolygonShape3D.new(); r.points = grown(s.points, k)
	else: r = ConcavePolygonShape3D.new(); r.set_faces(grown(s.get_faces(), k))
	sc_cache[key] = r; return r

# ------------------------------------------------------------------ houses
func _houses() -> void:
	if data.houses.is_empty(): return
	var B := raw("houses.bin").decompress(int(data.house_raw), FileAccess.COMPRESSION_DEFLATE); var boxes := {}
	for hs in data.houses:
		var root := Node3D.new(); root.name = hs.get("name", "house"); root.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(hs.r)), at(hs.x, hs.z)); var body := StaticBody3D.new(); body.collision_layer = 1 | 64; body.collision_mask = 0; var am := ArrayMesh.new()
		for m in hs.m:
			var v := int(m[1]); var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = B.slice(int(m[3]), int(m[3]) + v * 12).to_vector3_array(); A[Mesh.ARRAY_NORMAL] = B.slice(int(m[4]), int(m[4]) + v * 12).to_vector3_array(); A[Mesh.ARRAY_TEX_UV] = B.slice(int(m[5]), int(m[5]) + v * 8).to_vector2_array(); var c8 := B.slice(int(m[6]), int(m[6]) + v * 4); var C := PackedColorArray(); C.resize(v)
			for i in v: C[i] = Color8(c8[i * 4], c8[i * 4 + 1], c8[i * 4 + 2], c8[i * 4 + 3])
			A[Mesh.ARRAY_COLOR] = C; A[Mesh.ARRAY_INDEX] = B.slice(int(m[7]), int(m[7]) + int(m[2]) * 4).to_int32_array(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A, [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES); am.surface_set_material(am.get_surface_count() - 1, Kit.mat(m[0]))
		for q in hs.c:
			var cs := CollisionShape3D.new()
			if q[0] is String:
				var w: float = q[4] * 0.5; var t: float = q[5]; var l: float = q[6] * 0.5; var y: float = q[8]; var c := ConvexPolygonShape3D.new(); c.points = PackedVector3Array([Vector3(-w, y + 0.3, -l), Vector3(w, y + 0.3, -l), Vector3(-w, y + 0.3, l), Vector3(w, y + 0.3, l), Vector3(0, y + t, -l), Vector3(0, y + t, l)]); cs.shape = c; cs.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(q[7])), Vector3(q[1], q[2], q[3]))
			else:
				var e := Vector3(q[3], q[4], q[5]); if not boxes.has(e): var b := BoxShape3D.new(); b.size = e; boxes[e] = b
				cs.shape = boxes[e]; cs.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(q[6])), Vector3(q[0], q[1], q[2]))
			body.add_child(cs)
		var mi := MeshInstance3D.new(); mi.mesh = am; mi.gi_mode = GeometryInstance3D.GI_MODE_STATIC; root.add_child(mi); root.add_child(body); add_child(root); things[root.name] = root; await breathe()

# ------------------------------------------------------------------ props and interactive things
## Where a thing stands and how. Fences, field walls and crop rows follow the slope.
func stand(it: Dictionary, slope := true) -> Transform3D:
	var k: String = it.k; var s: float = it.s; var f := Basis(Vector3.UP, deg_to_rad(it.r)); var o := Vector3(it.x, h(it.x, it.z) + it.get("y", 0.0), it.z)
	if it.has("up"): var u := Vector3(it.up[0], 0, it.up[1]); u.y = sqrt(1.0 - u.length_squared()); f = Basis(Quaternion(Vector3.UP, u)) * f
	if not slope or not (k.contains("fence") or k.contains("Fence") or k.contains("drywall") or k.contains("_row_")): return Transform3D(f.scaled(Vector3(s, s, s)), o)
	var a := f * Vector3.RIGHT; var dy := h(it.x + a.x, it.z + a.z) - h(it.x - a.x, it.z - a.z); return Transform3D(f * Basis(Vector3.BACK, atan2(dy, 2.0)) * Basis.from_scale(Vector3(s, 1.0, 1.0)), o)

func _items() -> void:
	var batch := {}; var bodies := {}
	for it in data.items:
		var k: String = it.k; if k.begins_with("nature/"): continue
		var s: float = it.s; var xf := stand(it, false)
		if it.has("id") or it.has("g") or k.begins_with("play/") or k.begins_with("sanct/") or k.begins_with("great/"): _thing(it, xf); await breathe(); continue
		if not Kit.has(k): continue
		var c := Vector2i(floori(it.x / 96.0), floori(it.z / 96.0)); var key := [k, c]; if not batch.has(key): batch[key] = []
		xf = stand(it); batch[key].append(xf); _block(c, Kit.shape(k), xf, k, bodies); if LAMP.has(k) and not data.has("indoor"): var q: Array = LAMP[k]; var p: Vector3 = xf * q[0]; _lamps([{x = p.x, y = p.y, z = p.z, c = q[1], e = q[2], r = q[3], f = q[4], sh = 0}])
		if FLAME.has(k): var fl := Fx.fire(FLAME[k][1] * s); fl.position = xf * FLAME[k][0]; add_child(fl)
		await breathe()
	for key in batch:
		var far := clampf(Kit.bounds(key[0]).size.length() * 55.0, 60.0, 420.0)
		for p in Kit.parts(key[0]):
			if p.lod: continue
			var A: Array = batch[key]; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = p.mesh; mm.instance_count = A.size(); for i in A.size(): mm.set_instance_transform(i, A[i] * p.xf)
			var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.visibility_range_end = far + 70.0; mi.name = String(key[0]).get_file(); add_child(mi)

func _thing(it: Dictionary, xf: Transform3D) -> void:
	var t: Node3D = null
	if ResourceLoader.exists("res://src/world/things.gd"): t = load("res://src/world/things.gd").make(it, self)
	elif Kit.has(it.k): t = Kit.spawn(it.k)
	if t == null: return
	t.transform = xf; add_child(t); if it.has("id"): things[it.id] = t
