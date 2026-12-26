class_name Vfx
## Every flash, spark, leaf and scorch mark in the game. Effects free themselves.

static var root: Node3D
static var made := {}
static var lights := 0
const KIND := {"phys": ["fff2dc", "ffc98a"], "fire": ["ffcc58", "ff5210"], "ice": ["f0fbff", "6cc4ff"], "storm": ["ffffff", "a88aff"], "rot": ["f0ffb0", "86c83a"], "sun": ["fffbe0", "ffc23a"], "soul": ["fff4d0", "ff9e3a"], "shade": ["e8d8ff", "7a4ad0"], "heal": ["f4ffd8", "7fe06a"], "breath": ["e0f4ff", "4a9ae8"], "gold": ["fff6d0", "ffbe3c"], "blood": ["ffb090", "d8301c"], "amber": ["e89030", "b8620e"]}
const BLOOD := {"leaf": ["leaf", ["d8561a", "f0a028", "a82e14", "e8c040"]], "ice": ["shard", ["e8f6ff", "a8d8f8", "ffffff"]], "petal": ["petal", ["ff9ac0", "ffd0e0", "b8e070"]], "sand": ["dot", ["ffe0a0", "e8b060", "fff4d0"]], "gold": ["maple", ["d8962a", "b8701c", "e6b244", "c98420"]], "ash": ["flake", ["c8ccd0", "7a8088", "e8eaee"]], "glass": ["shard", ["ffe8a0", "ffffff", "ffc860"]], "moss": ["leaf", ["8ab83a", "c0d86a", "5a8a2a"]]}

static func hue(k: String, i := 1) -> Color: return Color(KIND.get(k, KIND.phys)[i])

## Named particle recipes. "$" colours are filled in by the caller's kind.
static func recipe(n: String, a: Color, b: Color) -> Dictionary:
	var clear := Color(b.r, b.g, b.b, 0.0)
	match n:
		"spark": return {n = 16, life = 0.42, vel = [4.0, 13.0], dir = Vector3.UP, spread = 48.0, grav = Vector3(0, -16, 0), size = [0.35, 0.9], wide = 0.10, tall = 0.42, tex = "spark", cols = [a, b, clear], once = true, explode = 1.0, align = true, drag = 5.0, grow = [1.0, 0.6, 0.1], reach = 8.0}
		"star": return {n = 1, life = 0.13, size = [1.5, 1.8], tex = "star", cols = [a, b, clear], once = true, explode = 1.0, grow = [0.5, 1.2, 0.2], soft = 0.0}
		"bigstar": return {n = 2, life = 0.22, size = [2.8, 3.8], tex = "rays", cols = [a, b, clear], once = true, explode = 1.0, grow = [0.4, 1.3, 0.6], soft = 0.0}
		"dust": return {n = 14, life = 1.1, vel = [0.8, 2.8], flat = 0.8, spread = 180.0, grav = Vector3(0, 0.5, 0), size = [0.5, 1.1], tex = "smoke2", mode = "lit", cols = [Color(b.r, b.g, b.b, 0.0), Color(b.r, b.g, b.b, 0.55), Color(b.r, b.g, b.b, 0.0)], once = true, explode = 0.95, drag = 3.0, spin = 40.0, grow = [0.5, 1.2, 1.7], radius = 0.3}
		"step": return {n = 4, life = 0.7, vel = [0.2, 0.8], grav = Vector3(0, 0.4, 0), size = [0.22, 0.45], tex = "smoke3", mode = "lit", cols = [Color(b.r, b.g, b.b, 0.0), Color(b.r, b.g, b.b, 0.35), Color(b.r, b.g, b.b, 0.0)], once = true, explode = 0.9, grow = [0.5, 1.2, 1.6], radius = 0.08}
		"smoke": return {n = 18, life = 1.7, vel = [0.6, 2.4], grav = Vector3(0, 1.0, 0), size = [0.6, 1.4], tex = "smoke", mode = "mix", cols = [Color(b.r, b.g, b.b, 0.0), Color(b.r, b.g, b.b, 0.6), Color(b.r * 0.6, b.g * 0.6, b.b * 0.6, 0.0)], once = true, explode = 0.9, drag = 2.0, spin = 50.0, grow = [0.4, 1.2, 2.0], radius = 0.4}
		"flame": return {n = 26, life = 0.75, vel = [1.0, 4.5], grav = Vector3(0, 3.5, 0), size = [0.5, 1.3], tex = "flame", cols = [Color(a.r, a.g, a.b, 0.55), Color(b.r, b.g, b.b, 0.62), Color(b.r * 0.6, b.g * 0.22, 0.0, 0.0)], once = true, explode = 0.92, drag = 4.0, spin = 0.0, grow = [0.4, 1.1, 0.3], radius = 0.5}
		"motes": return {n = 26, life = 1.5, vel = [0.6, 3.4], grav = Vector3(0, 1.2, 0), size = [0.03, 0.09], tex = "dot", cols = [a, b, clear], once = true, explode = 0.85, drag = 2.2, turb = 2.5, radius = 0.45, grow = [1.0, 1.0, 0.2]}
		"burst": return {n = 34, life = 0.65, vel = [3.0, 11.0], grav = Vector3(0, -5, 0), size = [0.06, 0.16], tex = "dot", cols = [a, b, clear], once = true, explode = 1.0, drag = 9.0, radius = 0.2, grow = [1.2, 0.8, 0.1], reach = 9.0}
		"shards": return {n = 20, life = 0.9, vel = [2.0, 8.0], dir = Vector3.UP, spread = 70.0, grav = Vector3(0, -15, 0), size = [0.10, 0.30], tex = "shard", mode = "mix", cols = [b.lerp(a, 0.25), b * 0.92, clear], once = true, explode = 1.0, spin = 500.0, radius = 0.3}
		"rise": return {n = 22, life = 1.6, vel = [0.5, 1.6], spread = 12.0, grav = Vector3(0, 0.7, 0), size = [0.05, 0.13], tex = "dot", cols = [Color(a.r, a.g, a.b, 0.0), a, b, clear], once = true, explode = 0.3, ring = 0.8, ring_h = 0.3, ring_in = 0.2, turb = 1.0}
		"plus": return {n = 14, life = 1.3, vel = [0.6, 1.5], spread = 16.0, size = [0.10, 0.20], tex = "star", cols = [Color(a.r, a.g, a.b, 0.0), a, clear], once = true, explode = 0.35, radius = 0.6}
	return {n = 10, life = 0.5, cols = [a, b, clear], once = true, explode = 1.0}

static func puff(n: String, at: Vector3, kind := "phys", o := {}) -> GPUParticles3D:
	if root == null or not root.is_inside_tree(): return null
	var a: Color = o.get("a", hue(kind, 0)); var b: Color = o.get("b", hue(kind, 1)); var key := "%s|%s|%s" % [n, a.to_html(), b.to_html()]
	if not made.has(key): made[key] = Fx.parts(recipe(n, a, b))
	var p: GPUParticles3D = made[key].duplicate(0); root.add_child(p); p.global_position = at
	if o.has("dir"): var d: Vector3 = o.dir; if d.length() > 0.01: p.global_basis = Basis(Quaternion(Vector3.UP, d.normalized()))
	if o.has("k"): p.scale = Vector3.ONE * o.k
	if o.has("more"): p.amount = int(p.amount * o.more)
	p.emitting = true; end(p, p.lifetime * 1.6 + 0.2); return p

static func end(n: Node, t: float) -> void: if n.is_inside_tree(): n.get_tree().create_timer(t, false).timeout.connect(func(): if is_instance_valid(n): n.queue_free())

static func leaves(at: Vector3, kind := "leaf", n := 14, dir := Vector3.UP, power := 1.0) -> void:
	if root == null: return
	var B: Array = BLOOD.get(kind, BLOOD.leaf); var key := "leaves|%s|%d" % [kind, n]
	if not made.has(key): made[key] = Fx.parts({n = n, life = 1.7, vel = [1.6, 6.5], spread = 55.0, grav = Vector3(0, -4.0, 0), size = [0.07, 0.18] if B[0] != "dot" else [0.03, 0.08], tex = B[0], mode = "lit" if kind in ["leaf", "petal", "moss"] else "add" if kind == "sand" else "mix", vary = B[1], cols = [Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)], once = true, explode = 0.97, spin = 420.0, drag = 3.2, turb = 2.0, radius = 0.15, soft = 0.0, reach = 8.0})
	var p: GPUParticles3D = made[key].duplicate(0); root.add_child(p); p.global_position = at; p.global_basis = Basis(Quaternion(Vector3.UP, (dir + Vector3(0, 0.35, 0)).normalized())); p.scale = Vector3.ONE * power; p.emitting = true; end(p, 2.8)

static func light(at: Vector3, c: Color, e := 4.0, r := 6.0, t := 0.25) -> void:
	if root == null or lights > 7: return
	lights += 1; var l := OmniLight3D.new(); l.light_color = c; l.light_energy = e; l.omni_range = r; l.omni_attenuation = 1.4; l.light_volumetric_fog_energy = 1.5; root.add_child(l); l.global_position = at; var tw := l.create_tween(); tw.tween_property(l, "light_energy", 0.0, t).set_ease(Tween.EASE_IN); tw.tween_callback(func(): lights -= 1; l.queue_free())

## Something drawn on the ground. shape: circle, cone, lane, rune, rune2, crack, wave, pool, scorch, web
static func mark(at: Vector3, shape: String, r: float, col: Color, o := {}) -> MeshInstance3D:
	if root == null: return null
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3.ONE; m.mesh = b; var key := "mark|%s|%s|%s" % [shape, col.to_html(), str(o.get("half", 0)) + str(o.get("inner", 0))]
	if not made.has(key):
		var s := ShaderMaterial.new(); s.shader = Mats.shader("mark"); s.render_priority = 2; s.set_shader_parameter("shape", {"circle": 0, "cone": 1, "lane": 2, "rune": 3, "rune2": 3, "scorch": 3, "web": 3, "crack": 4, "wave": 5, "pool": 6}[shape]); s.set_shader_parameter("col", col); s.set_shader_parameter("hot", o.get("hot", col.lerp(Color.WHITE, 0.55))); s.set_shader_parameter("half_angle", o.get("half", 0.6)); s.set_shader_parameter("inner", o.get("inner", 0.0)); s.set_shader_parameter("spin", 0.35 if shape.begins_with("rune") else 0.0); s.set_shader_parameter("gain", o.get("gain", 1.0))
		if shape in ["rune", "rune2", "scorch", "web", "crack"]: s.set_shader_parameter("pic", Fx.sprite(shape))
		made[key] = s
	m.material_override = made[key]; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; root.add_child(m); var wide: float = o.get("wide", r); var hgt: float = o.get("high", 5.0)
	m.global_transform = Transform3D(Basis(Vector3.UP, o.get("yaw", 0.0)) * Basis.from_scale(Vector3(wide * 2.0, hgt, r * 2.0 if shape != "lane" else r)), at + (Vector3(sin(o.get("yaw", 0.0)), 0, cos(o.get("yaw", 0.0))) * r * 0.5 if shape == "lane" else Vector3.ZERO)); m.set_instance_shader_parameter("fill", o.get("from", 0.0)); m.set_instance_shader_parameter("fade", 1.0)
	var t: float = o.get("t", 1.0); var tw := m.create_tween(); tw.tween_method(func(x: float): m.set_instance_shader_parameter("fill", x), o.get("from", 0.0), 1.02, t).set_ease(Tween.EASE_OUT if shape in ["wave", "crack"] else Tween.EASE_IN_OUT).set_trans(Tween.TRANS_QUAD if shape in ["wave", "crack"] else Tween.TRANS_LINEAR)
	if o.get("stay", 0.0) > 0.0: tw.tween_interval(o.stay)
	tw.tween_method(func(x: float): m.set_instance_shader_parameter("fade", x), 1.0, 0.0, o.get("out", 0.25)); tw.tween_callback(m.queue_free); return m

static func shock(at: Vector3, r: float, kind := "phys", big := false) -> void:
	mark(at, "wave", r * 1.25, hue(kind), {t = 0.32 + r * 0.03, out = 0.22}); mark(at, "crack", r * 0.8, hue(kind) if kind != "phys" else Color("ff9a4a"), {t = 0.12, stay = 0.9 if not big else 2.0, out = 1.0, gain = 1.0 if kind != "phys" else 0.55}); dust(at, 1.0 + r * 0.25); puff("burst", at + Vector3(0, 0.3, 0), kind, {k = 0.7 + r * 0.15})
	if big: for i in 10: var a := i * TAU / 10.0; dust(at + Vector3(sin(a), 0, cos(a)) * r * 0.6, 1.4)
	light(at + Vector3(0, 1.2, 0), hue(kind), 5.0 + r, 4.0 + r * 1.6, 0.35)

static func ground_col(at: Vector3) -> Color:
	var id: String = G.region.data.get("ground", G.region.id) if G.region else "amberwold"; return Color({"amberwold": "a08a68", "waiting": "dce6ee", "overbloom": "8a9a62", "glassnoon": "e0b878", "stillwater": "8a8e92", "evergold": "e8c878"}.get(id, "a09080"))

static func dust(at: Vector3, k := 1.0) -> void: puff("dust", at + Vector3(0, 0.15, 0), "phys", {b = ground_col(at), a = Color.WHITE, k = k})
static func step(at: Vector3) -> void: puff("step", at + Vector3(0, 0.05, 0), "phys", {b = ground_col(at), a = Color.WHITE})

static func impact(at: Vector3, dir: Vector3, kind: String, heavy: bool, crit: bool, blood: String) -> void:
	var c := hue(kind); puff("bigstar" if crit or heavy else "star", at, kind if kind != "phys" or not crit else "gold", {k = 1.0 if not heavy else 1.25}); puff("spark", at, kind if not crit else "gold", {dir = -dir * 0.3 + Vector3(0, 0.6, 0) + dir}); leaves(at, blood, 12 if not heavy else 26, dir, 1.0 if not crit else 1.3); light(at, c, 3.0 if not heavy else 6.0, 4.5, 0.16)

## A quick glint that warns of a blow. Gold can be parried, red cannot.
static func glint(at: Node3D, red := false, off := Vector3.ZERO) -> void:
	var p := puff("bigstar", at.global_position + off, "blood" if red else "gold", {k = 0.55, a = Color("ff5030") if red else Color("fff2c0")}); if p: p.reparent(at); light(at.global_position + off, Color("ff3a20") if red else Color("ffd070"), 2.5, 4.0, 0.25)

static func strip(a: Vector3, b: Vector3, w: float, col: Color, t := 0.2, jag := 0.0, soft := false) -> MeshInstance3D:
	if root == null: return null
	var im := ImmediateMesh.new(); var m := MeshInstance3D.new(); m.mesh = im; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var key := "beam|%s|%s" % [col.to_html(), soft]
	if not made.has(key): var s := ShaderMaterial.new(); s.shader = Mats.shader("beam"); s.set_shader_parameter("col", col); s.set_shader_parameter("core", col.lerp(Color.WHITE, 0.8)); s.set_shader_parameter("soft", 1.0 if soft else 0.0); s.set_shader_parameter("power", 1.6 if soft else 4.0); made[key] = s
	root.add_child(m); m.global_transform = Transform3D(); var n := maxi(2, int(a.distance_to(b) / 0.45)) if jag > 0.0 else 2; var c := root.get_viewport().get_camera_3d(); var eye := c.global_position if c else Vector3.UP * 5; im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, made[key]); var pts := []
	for i in n + 1: var u := float(i) / n; pts.append(a.lerp(b, u) + (Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * jag * sin(u * PI) if jag > 0.0 else Vector3.ZERO))
	for i in n + 1:
		var d: Vector3 = (pts[mini(i + 1, n)] - pts[maxi(i - 1, 0)]).normalized(); var s := d.cross((eye - pts[i]).normalized()).normalized() * w; im.surface_set_uv(Vector2(0, float(i) / n)); im.surface_add_vertex(pts[i] - s); im.surface_set_uv(Vector2(1, float(i) / n)); im.surface_add_vertex(pts[i] + s)
	im.surface_end(); var tw := m.create_tween(); tw.tween_method(func(x: float): m.set_instance_shader_parameter("fade", x), 1.0, 0.0, t); tw.tween_callback(m.queue_free); return m

static func bolt(a: Vector3, b: Vector3, kind := "storm") -> void: for i in 3: strip(a, b, 0.09 if i == 0 else 0.04, hue(kind), 0.22 + 0.06 * i, 0.30 + 0.12 * i)
static func pillar(at: Vector3, kind: String, h := 9.0, w := 1.1, t := 0.8) -> void: strip(at, at + Vector3(0, h, 0), w, hue(kind), t, 0.0, true); strip(at, at + Vector3(0, h, 0), w * 0.35, hue(kind, 0), t * 0.6, 0.0, true)

static func fire(at: Vector3, r: float, kind := "fire") -> void:
	puff("flame", at + Vector3(0, 0.4, 0), kind, {k = r * 0.55}); puff("burst", at + Vector3(0, 0.5, 0), kind, {k = r * 0.4}); puff("smoke", at + Vector3(0, 0.6, 0), "phys", {b = Color("4a3a34"), k = r * 0.35}); mark(at, "wave", r * 1.2, hue(kind), {t = 0.28}); mark(at, "scorch", r, Color("120a06"), {t = 0.05, from = 1.0, stay = 5.0, out = 2.0, hot = Color("2a1408")}); light(at + Vector3(0, 1, 0), hue(kind), 9.0, r * 2.6, 0.45)

static func ice(at: Vector3, r: float) -> void: puff("shards", at + Vector3(0, 0.4, 0), "ice", {k = 0.6 + r * 0.25}); puff("smoke", at + Vector3(0, 0.3, 0), "ice", {k = r * 0.35}); mark(at, "wave", r * 1.2, hue("ice"), {t = 0.3}); light(at + Vector3(0, 1, 0), hue("ice"), 6.0, r * 2.4, 0.4)

## A crystal that thrusts out of the ground, stands, then sinks.
static func spike(at: Vector3, h: float, col: Color, stay := 0.9, tilt := Vector3.ZERO, mat := "crystal") -> void:
	if root == null: return
	if not made.has("spike"):
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var P := []
		for i in 6: var a := i * TAU / 6.0; P.append(Vector3(sin(a) * 0.20 * (1.0 + 0.3 * (i % 2)), 0, cos(a) * 0.20))
		for i in 6:
			var a: Vector3 = P[i]; var b: Vector3 = P[(i + 1) % 6]; var tip := Vector3(0.03, 1, 0.02); var ma := a * 0.8 + Vector3(0, 0.62, 0); var mb := b * 0.8 + Vector3(0, 0.62, 0)
			for v in [a, b, ma, b, mb, ma, ma, mb, tip]: st.set_uv(Vector2(v.x, v.y)); st.set_color(Color(1, 0.3, 0.7, 1)); st.add_vertex(v)
		st.generate_normals(); made["spike"] = st.commit()
	var m := MeshInstance3D.new(); m.mesh = made["spike"]; m.material_override = Kit.solid("%s:%s" % [mat, col.to_html(false)]); root.add_child(m); m.global_position = at - Vector3(0, 0.1, 0); m.global_basis = Basis.from_euler(tilt + Vector3(0, randf() * TAU, 0)); var w := h * randf_range(0.8, 1.2)
	m.scale = Vector3(w, 0.02, w); var tw := m.create_tween(); tw.tween_property(m, "scale", Vector3(w, h, w), 0.09).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK); tw.tween_interval(stay + randf() * 0.2); tw.tween_property(m, "scale", Vector3(w * 0.7, 0.01, w * 0.7), 0.3).set_ease(Tween.EASE_IN); tw.tween_callback(m.queue_free)

## Lasting looks for burning, freezing, bleeding and the rest.
static func status(a: Actor, k: String, on: bool) -> void:
	if a.body == null: return
	var key := "st_" + k
	if not on:
		if a.has_meta(key): var q = a.get_meta(key); a.remove_meta(key); if is_instance_valid(q): q.emitting = false; end(q, 2.0)
		if k in ["chill", "frozen"]: a.body.fx_set("frost", 0.0)
		if k == "frozen": ice(a.global_position, a.radius + 0.8)
		return
	if k == "chill": a.body.fx_set("frost", 0.45)
	if k == "frozen": a.body.fx_set("frost", 1.0); ice(a.global_position, a.radius + 0.6)
	if a.has_meta(key): return
	var r := a.radius; var h := a.tall; var bx := Vector3(r * 0.9, h * 0.42, r * 0.9); var o := {}
	match k:
		"burn": o = {n = 22, life = 0.7, box = bx, vel = [0.5, 1.6], spread = 20.0, grav = Vector3(0, 2.5, 0), size = [0.25, 0.6], tex = "flame", cols = ["fff0a0", "ff7a1c", Color(0.7, 0.1, 0, 0)], grow = [0.4, 1.0, 0.2]}
		"shock": o = {n = 12, life = 0.25, box = bx, vel = [0.0, 0.4], size = [0.25, 0.6], tex = "star", cols = ["ffffff", "a88aff", Color(0.5, 0.3, 1, 0)]}
		"rot": o = {n = 16, life = 1.2, box = bx, vel = [0.2, 0.7], grav = Vector3(0, 0.4, 0), size = [0.12, 0.35], tex = "smoke3", mode = "mix", cols = [Color(0.6, 0.8, 0.2, 0), Color(0.55, 0.75, 0.2, 0.55), Color(0.3, 0.4, 0.1, 0)]}
		"bleed": o = {n = 9, life = 1.0, box = bx, vel = [0.2, 0.9], grav = Vector3(0, -5, 0), size = [0.05, 0.11], tex = "leaf", mode = "lit", spin = 300.0, vary = ["a82e14", "d8421a"], soft = 0.0}
		"held": o = {n = 14, life = 1.4, ring = r + 0.3, ring_h = h * 0.4, vel = [0.0, 0.2], orbit = 0.4, size = [0.08, 0.16], tex = "leaf", mode = "lit", vary = ["6a8a3a", "8a6a3a"], soft = 0.0}
		"afraid": o = {n = 10, life = 0.9, box = bx, vel = [0.2, 0.7], size = [0.2, 0.5], tex = "smoke", mode = "mix", cols = [Color(0.2, 0.1, 0.3, 0), Color(0.15, 0.08, 0.25, 0.6), Color(0, 0, 0, 0)]}
		_: return
	o.reach = h + 3.0; var p := Fx.parts(o); a.add_child(p); p.position.y = h * 0.5; a.set_meta(key, p)

## Leaves peel away until nothing is left.
static func dissolve(b: Body, kind := "leaf", t := 1.5, up := 1.0) -> void:
	if b == null or not b.is_inside_tree(): return
	var c := b.bone_at("spine_02") if b.bones.has("spine_02") else b.global_position + Vector3(0, 0.6, 0); leaves(c, kind, 40, Vector3.UP * up, 1.3); var tw := b.create_tween(); tw.tween_method(func(x: float): if is_instance_valid(b): b.fx_set("dissolve", x), 0.0, 1.0, t); tw.parallel().tween_callback(func(): leaves(c, kind, 26, Vector3.UP * up, 1.0)).set_delay(t * 0.4)

static func appear(b: Body, t := 0.9) -> void: b.fx_set("dissolve", 1.0); var tw := b.create_tween(); tw.tween_method(func(x: float): if is_instance_valid(b): b.fx_set("dissolve", x), 1.0, 0.0, t)
static func blink(b: Body, col: Color, amt := 1.4, t := 0.16) -> void: var tw := b.create_tween(); tw.tween_method(func(x: float): if is_instance_valid(b): b.fx_set("flash", Color(col.r, col.g, col.b, x)), amt, 0.0, t)

## Draw one of everything out of sight while loading, so nothing stutters the first time it appears.
static func warm() -> void:
	if root == null: return
	var c := root.get_viewport().get_camera_3d(); var at := (c.global_position - c.global_basis.z * 6.0) if c else Vector3.ZERO
	for n in ["spark", "star", "bigstar", "dust", "step", "smoke", "flame", "motes", "burst", "shards", "rise", "plus"]: puff(n, at)
	for k in BLOOD: leaves(at, k, 14)
	for m in ["circle", "cone", "lane", "rune", "crack", "wave", "pool", "scorch"]: mark(at, m, 1.0, Color.WHITE, {t = 0.1})
	bolt(at, at + Vector3(1, 0, 0)); pillar(at, "gold", 2.0); spike(at, 0.5, Color("bfe6ff"), 0.1)

## Ribbon that follows a weapon. Add to the world, then call feed() with its two ends while it swings.
class Trail:
	extends MeshInstance3D
	var pts := []; var im := ImmediateMesh.new(); var mat := ShaderMaterial.new(); var life := 0.20; var on := false; var src: Node3D; var a := 0.2; var b := 1.0
	func _init(col: Color, core: Color, node: Node3D, lo: float, hi: float) -> void: mesh = im; src = node; a = lo; b = hi; mat.shader = Mats.shader("trail"); mat.set_shader_parameter("col", col); mat.set_shader_parameter("core", core); material_override = mat; cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; gi_mode = GeometryInstance3D.GI_MODE_DISABLED; custom_aabb = AABB(Vector3(-1e4, -1e4, -1e4), Vector3(2e4, 2e4, 2e4)); top_level = true
	func tint(col: Color, core: Color, power := 1.6) -> void: mat.set_shader_parameter("col", col); mat.set_shader_parameter("core", core); mat.set_shader_parameter("power", power)
	func _process(dt: float) -> void:
		for p in pts: p[2] += dt
		while pts.size() and pts[0][2] > life: pts.pop_front()
		if on and is_instance_valid(src) and src.is_inside_tree(): var t := src.get_global_transform_interpolated(); pts.append([t * Vector3(0, a, 0), t * Vector3(0, b, 0), 0.0])
		im.clear_surfaces(); if pts.size() < 3: return
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP); var n := pts.size()
		for i in n - 1:
			var p0: Array = pts[maxi(i - 1, 0)]; var p1: Array = pts[i]; var p2: Array = pts[i + 1]; var p3: Array = pts[mini(i + 2, n - 1)]
			for q in 4:
				var u := q / 4.0; var age: float = lerpf(p1[2], p2[2], u) / life; var lo: Vector3 = p1[0].cubic_interpolate(p2[0], p0[0], p3[0], u); var hi: Vector3 = p1[1].cubic_interpolate(p2[1], p0[1], p3[1], u); im.surface_set_uv(Vector2(age, 0)); im.surface_add_vertex(lo); im.surface_set_uv(Vector2(age, 1)); im.surface_add_vertex(hi)
		im.surface_end()
