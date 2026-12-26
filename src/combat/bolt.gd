class_name Bolt
extends Node3D
## Anything that flies: arrows, spell orbs, returning rings, spores, webs, glass lances.

var src: Actor
var vel := Vector3.ZERO
var o := {}
var age := 0.0
var team := 0
var struck := {}
var home := false
var vis: Node3D
var trail: Vfx.Trail
var ang := 0.0
var gone := false

static func fire(from: Actor, at: Vector3, v: Vector3, opts: Dictionary) -> Bolt:
	var b := Bolt.new(); b.src = from; b.vel = v; b.o = opts; b.team = from.team; Vfx.root.add_child(b); b.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON; b.global_position = at; b.reset_physics_interpolation(); b._dress(); return b

func kind() -> String: return o.get("kind", "phys")
func _dress() -> void:
	var look: String = o.get("look", "orb"); var c: Color = o.get("hue", Vfx.hue(kind())); var tr := [0.0, 0.3]
	match look:
		"arrow": vis = Arms.model("arrow_gold" if o.get("gold", false) else "arrow"); tr = [-0.03, 0.03]
		"ring": vis = Arms.model(o.get("model", "ring_iron")); tr = [0.0, 0.32]
		"lance": vis = Arms.model("spear_noon"); tr = [-0.05, 0.05]
		"halberd": vis = Arms.model("halberd"); tr = [0.2, 1.0]
		"rock": vis = Kit.spawn("nature/Rock_Medium_1") if Kit.has("nature/Rock_Medium_1") else Node3D.new(); vis.scale = Vector3.ONE * o.get("size", 0.5)
		"shard": var m := MeshInstance3D.new(); m.mesh = PrismMesh.new(); m.mesh.size = Vector3(0.16, 0.8, 0.16); m.material_override = Kit.solid("%s:%s" % ["crystal" if kind() == "ice" else "sunglass", c.to_html(false)]); vis = m; tr = [-0.05, 0.05]
		_:
			vis = Node3D.new(); var z: float = o.get("size", 1.0); var core := Fx.parts({n = 10, life = 0.18, size = [0.34 * z, 0.5 * z], tex = "dot", cols = [Vfx.hue(kind(), 0), Vfx.hue(kind(), 0), Color(c.r, c.g, c.b, 0)], local = true, soft = 0.0}); vis.add_child(core); var tail := Fx.parts({n = 26, life = 0.45, vel = [0.0, 0.5], size = [0.16 * z, 0.38 * z], tex = {"fire": "flame", "ice": "flake", "rot": "smoke3"}.get(kind(), "dot"), cols = [Vfx.hue(kind(), 0), c, Color(c.r, c.g, c.b, 0)], radius = 0.08, grow = [1.0, 0.5, 0.1], soft = 0.0}); vis.add_child(tail)
			if Vfx.lights < 6: var l := OmniLight3D.new(); l.light_color = c; l.light_energy = 1.6; l.omni_range = 4.5; vis.add_child(l)
	if vis == null: vis = Node3D.new()
	add_child(vis); if look in ["arrow", "ring", "lance", "shard", "halberd"]: trail = Vfx.Trail.new(c, c.lerp(Color.WHITE, 0.7), vis, tr[0], tr[1]); trail.life = 0.16; add_child(trail); trail.on = true
	_point()

func _point() -> void:
	if o.has("spin"): vis.basis = Basis(Vector3.UP, 0.0) * Basis(Vector3.RIGHT, PI * 0.5) * Basis(Vector3.UP, 0.0) if false else Basis(Vector3.UP, ang) * Basis(Vector3.RIGHT, PI * 0.5); return
	if vel.length() > 0.5: vis.basis = Basis(Quaternion(Vector3.UP, vel.normalized())).scaled(vis.scale)

func _physics_process(dt: float) -> void:
	if gone: return
	if team != 0: dt *= Actor.rate
	age += dt; ang += o.get("spin", 0.0) * dt; if src == null or not is_instance_valid(src): if team != 0 and not o.get("free", false): pop(); return
	if o.has("orbit"): var q: Array = o.orbit; var a: float = q[1] + age * q[2]; var r: float = q[0] * minf(1.0, age * 3.0); global_position = src.chest() + Vector3(sin(a) * r, 0, cos(a) * r); _point(); _touch(0.75); if age > o.get("life", 3.0): pop()
	if o.has("orbit"): if o.has("rehit"): for k in struck.keys(): if age - struck[k] > o.rehit: struck.erase(k)
	if o.has("orbit"): return
	var s = o.get("seek"); if s != null and is_instance_valid(s) and s.alive() and not home: var to: Vector3 = (s.chest() - global_position); if vel.normalized().dot(to.normalized()) > 0.2: vel = vel.slerp(to.normalized() * vel.length(), minf(1.0, dt * o.get("turn", 3.0))) if vel.length() > 0.1 else vel
	vel.y -= o.get("grav", 0.0) * dt; var from := global_position
	if o.get("back", false) and age > o.get("life", 0.6): home = true
	if home:
		if o.get("retry", false) and not o.get("back", false): home = false
		else: var to := src.chest() - global_position; if to.length() < 0.9: queue_free(); return
		if home: vel = vel.lerp((src.chest() - global_position).normalized() * 30.0, 1.0 - exp(-dt * 9.0))
		if home and not o.get("cleared", false): o.cleared = true; struck.clear()
	var to_p := from + vel * dt
	if not home and not o.get("ghost", false):
		var q := PhysicsRayQueryParameters3D.create(from, to_p, 1); var r := get_world_3d().direct_space_state.intersect_ray(q)
		if r: global_position = r.position; _wall(r); return
	global_position = to_p; _point(); _touch(o.get("radius", 0.35))
	if age > o.get("life", 3.0) and not o.get("back", false): pop()
	elif age > 6.0: queue_free()

func _touch(r: float) -> void:
	for a in Actor.near(global_position, r, team):
		if struck.has(a) or a.st == "hidden" or not is_instance_valid(src): continue
		struck[a] = age
		if team == 0: _hit(a)
		else:
			if a is Hero and a.guarding and a.guard_t < 0.21 and not o.get("red", false) and a.dir().dot(-vel.normalized()) > 0.0: a.parry({at = global_position, shot = true, poise = 0, dmg = 0}, src); reflect(a); return
			Hits.foe_hit(src, a, {dmg = o.get("dmg", 8.0), kind = kind(), poise = o.get("poise", 14.0), push = vel.normalized() * o.get("shove", 3.0), at = global_position, status = o.get("status", {}), shot = true, red = o.get("red", false), launch = o.get("launch", 0.0)})
		if not o.get("pierce", false): pop(); return

func reflect(h: Hero) -> void: team = 0; var was := src; src = h; struck.clear(); age = 0.0; o.seek = was; o.turn = 12.0; o.grav = 0.0; o.mul = 2.0; o.poise = 40.0; vel = (was.chest() - global_position).normalized() * maxf(vel.length() * 1.5, 24.0); Vfx.puff("bigstar", global_position, "gold")

func _hit(a: Actor) -> void:
	var d := vel.normalized() if vel.length() > 0.5 else (a.global_position - src.global_position).normalized(); d.y = 0
	var st := {"fire": {"burn": G.hero.power() * 0.12}, "ice": {"chill": 22.0}, "rot": {"rot": G.hero.power() * 0.10}, "storm": {"shock": 1.0}}.get(kind(), {}) as Dictionary; if o.has("status"): st = o.status
	if has_meta("brand"): var B: Array = get_meta("brand"); Abilities.brand(a, B[0], B[1])
	Hits.strike(src, a, {mul = o.get("mul", 1.0), kind = kind(), poise = o.get("poise", 8.0), push = d * o.get("shove", 2.2), at = global_position, weapon = o.get("weapon", false), heavy = o.get("heavy", false), status = st, path = o.get("path", ""), stop = 0.02, dir = d, bleeds = o.get("bleeds", false), launch = o.get("launch", 0.0)})
	if o.get("look") == "ring" and G.hero.uniq("choir_bell"): o.mul = o.get("mul", 1.0) * 1.12
	Snd.at({"arrow": "arrow_hit", "ring": "ring_hit"}.get(o.get("look", ""), "orb_hit"), global_position, -6.0, 0.1)

func _wall(r: Dictionary) -> void:
	if o.get("back", false): home = true; vel = Vector3.ZERO; Vfx.puff("spark", global_position, "phys", {dir = r.normal}); Snd.at("clink", global_position, -10.0, 0.1); return
	if o.get("retry", false) and not o.has("again"): o.again = true; o.retry = false; o.seek = G.hero.seek(24.0, PI); vel = vel.bounce(r.normal); if o.seek: vel = (o.seek.chest() - global_position).normalized() * vel.length(); struck.clear(); return
	if o.get("look") == "arrow": set_physics_process(false); if trail: trail.on = false
	if o.get("look") == "arrow": Snd.at("arrow_wall", global_position, -10.0, 0.1); Vfx.puff("dust", global_position, "phys", {k = 0.35, a = Color.WHITE, b = Vfx.ground_col(global_position)}); gone = true; Vfx.end(self, 5.0); return
	pop()

func pop() -> void:
	if gone: return
	if not is_instance_valid(src): src = null      # whoever threw it may be gone by now
	gone = true; var k := kind(); if o.get("blast", 0.0) > 0.0: if team == 0: Hazards.burst(global_position, o.blast, o.get("mul", 1.0) * 0.6, k, src, {path = o.get("path", "")})
	else: Hazards.foe_burst(global_position, o.blast, o.get("dmg", 8.0), k, src, o)
	elif o.get("look", "orb") == "orb": Vfx.puff("burst", global_position, k, {k = 0.7}); Vfx.light(global_position, Vfx.hue(k), 3.0, 4.0, 0.2)
	elif o.get("look") in ["shard", "rock"]: Vfx.puff("shards", global_position, "ice" if k == "ice" else "sun")
	if o.has("zone"): Hazards.zone(global_position, o.zone[0], o.zone[1], o.zone[2], src, o.get("dmg", 8.0) * 0.3)
	if o.has("land"): o.land.call(global_position)
	if trail: trail.on = false
	if vis: vis.visible = false
	Vfx.end(self, 0.6)
