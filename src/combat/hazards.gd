class_name Hazards
## Blasts, warnings on the ground, and places it is unwise to stand.

static func later(t: float, f: Callable) -> void:
	if G.main == null or not G.main.is_inside_tree() or G.hero == null: return
	# What was set in motion belongs to this place: once Hollis has gone through a gate it is forgotten.
	var id: int = G.hero.get_instance_id(); G.main.get_tree().create_timer(t, false).timeout.connect(func(): if G.hero and is_instance_valid(G.hero) and G.hero.get_instance_id() == id and f.is_valid() and f.get_object() != null: f.call())

## An instant blast from the hero's side.
static func burst(p: Vector3, r: float, mul: float, kind: String, src: Actor, o := {}) -> int:
	var n := 0
	match kind:
		"fire": Vfx.fire(p, r)
		"ice": Vfx.ice(p, r); for i in 6: var a := i * TAU / 6.0 + randf(); Vfx.spike(p + Vector3(sin(a), 0, cos(a)) * r * 0.55, randf_range(0.7, 1.4), Color("bfe6ff"), 0.6, Vector3(cos(a), 0, -sin(a)) * 0.35)
		"storm": Vfx.puff("burst", p, "storm", {k = r * 0.4}); for i in 5: var a := i * TAU / 5.0 + randf(); Vfx.bolt(p + Vector3(0, 1, 0), p + Vector3(sin(a) * r, 0.2, cos(a) * r))
		"rot": Vfx.puff("smoke", p, "rot", {k = r * 0.45}); Vfx.puff("motes", p, "rot", {k = r * 0.5}); Vfx.leaves(p, "moss", 20)
		"phys": Vfx.shock(p, r)
		_: Vfx.puff("burst", p + Vector3(0, 0.6, 0), kind, {k = r * 0.45}); Vfx.mark(p, "wave", r * 1.2, Vfx.hue(kind), {t = 0.3}); Vfx.light(p + Vector3(0, 1, 0), Vfx.hue(kind), 8.0, r * 2.6, 0.4); Vfx.puff("bigstar", p + Vector3(0, 0.8, 0), kind, {k = r * 0.4})
	Snd.at("blast_" + ({"fire": "fire", "ice": "ice", "storm": "storm", "phys": "stone"}.get(kind, "magic")), p, -3.0, 0.08)
	for a in Actor.near(p, r, src.team):
		if a.st == "hidden": continue
		var d := a.global_position - p; d.y = 0; d = d.normalized() if d.length() > 0.05 else src.dir(); n += 1
		Hits.strike(src, a, {mul = mul, kind = kind, poise = o.get("poise", 30.0), push = d * o.get("shove", 4.0), launch = o.get("launch", 0.0), heavy = true, path = o.get("path", ""), weapon = o.get("weapon", false), at = a.chest(), stop = 0.05, dir = d, status = o.get("status", {"fire": {"burn": G.hero.power() * 0.15}, "ice": {"chill": 45.0}, "storm": {"shock": 1.0}, "rot": {"rot": G.hero.power() * 0.14}}.get(kind, {}))})
	return n

## A blast from a foe. No warning: use slam() when the player should see it coming.
static func foe_burst(p: Vector3, r: float, dmg: float, kind: String, src: Actor, o := {}) -> void:
	match kind:
		"fire": Vfx.fire(p, r)
		"ice": Vfx.ice(p, r); for i in int(4 + r): var a := i * TAU / int(4 + r) + randf(); Vfx.spike(p + Vector3(sin(a), 0, cos(a)) * r * randf_range(0.3, 0.8), randf_range(0.8, 1.2) * (0.6 + r * 0.22), Color("cfeaff"), 0.7, Vector3(cos(a), 0, -sin(a)) * 0.4)
		"rot": Vfx.puff("smoke", p, "rot", {k = r * 0.45}); Vfx.leaves(p, "moss", 20); Vfx.mark(p, "wave", r * 1.2, Vfx.hue("rot"), {t = 0.3})
		"sun": Vfx.pillar(p, "sun", 14.0, r * 0.7, 0.6); Vfx.mark(p, "scorch", r, Color("201008"), {t = 0.05, from = 1.0, stay = 3.0, out = 1.0, hot = Color("ff9a30")}); Vfx.puff("burst", p + Vector3(0, 0.4, 0), "sun", {k = r * 0.5}); Vfx.light(p + Vector3(0, 1, 0), Vfx.hue("sun"), 9.0, r * 2.5, 0.4)
		"phys": Vfx.shock(p, r, "phys", r > 4.0)
		_: Vfx.puff("burst", p + Vector3(0, 0.5, 0), kind, {k = r * 0.45}); Vfx.mark(p, "wave", r * 1.2, Vfx.hue(kind), {t = 0.3}); Vfx.light(p + Vector3(0, 1, 0), Vfx.hue(kind), 7.0, r * 2.4, 0.4)
	Snd.at("blast_" + ({"fire": "fire", "ice": "ice", "storm": "storm", "phys": "stone"}.get(kind, "magic")), p, -2.0, 0.08); if G.cam and G.hero: G.cam.shake(clampf(1.1 - G.hero.global_position.distance_to(p) / (r * 4.0 + 6.0), 0.0, 0.7))
	if src == null or not is_instance_valid(src): return
	for a in Actor.near(p, r, src.team):
		if a.global_position.y - p.y > o.get("jump", 1.1) and a is Hero and kind == "phys": continue
		var d := a.global_position - p; d.y = 0; d = d.normalized() if d.length() > 0.05 else -a.dir(); Hits.foe_hit(src, a, {dmg = dmg, kind = kind, poise = o.get("poise", 40.0), push = d * o.get("shove", 7.0), launch = o.get("launch", 0.0), at = a.chest(), heavy = true, red = o.get("red", true), status = o.get("status", {})})

const WARN := {"phys": "ff5a24", "fire": "ff6a18", "ice": "5ab8ff", "rot": "9ad03a", "sun": "ffc030", "storm": "a07aff", "shade": "8a4ae0", "soul": "ff9a30"}
## A warned blow: a filling shape on the ground, then the blast.
static func slam(p: Vector3, r: float, delay: float, dmg: float, kind: String, src: Actor, o := {}) -> void:
	Vfx.mark(p, "circle", r, Color(WARN.get(kind, "ff5a24")), {t = delay / Actor.rate, out = 0.12}); var none := src == null; later(delay / Actor.rate, func(): if none or is_instance_valid(src) and not src.dead: foe_burst(p, r, dmg, kind, null if none else src, o))

static func cone(src: Actor, r: float, half: float, delay: float, dmg: float, kind: String, o := {}) -> void:
	var p := src.global_position; var y := src.facing; Vfx.mark(p, "cone", r, Color(WARN.get(kind, "ff5a24")), {t = delay / Actor.rate, half = half, yaw = y, out = 0.15}); later(delay / Actor.rate, func():
		if not is_instance_valid(src) or src.dead: return
		for i in 4: var d := Vector3(sin(y), 0, cos(y)).rotated(Vector3.UP, randf_range(-half, half) * 0.7); Vfx.puff("burst", p + d * r * (0.25 + 0.2 * i) + Vector3(0, 0.7, 0), kind, {k = 0.9})
		Snd.at("blast_" + ({"fire": "fire", "ice": "ice", "phys": "stone"}.get(kind, "magic")), p, -3.0)
		for a in Actor.near(p, r, src.team): var to := a.global_position - p; to.y = 0; if absf(angle_difference(Actor.yaw_of(to), y)) < half: Hits.foe_hit(src, a, {dmg = dmg, kind = kind, poise = o.get("poise", 34.0), push = to.normalized() * o.get("shove", 6.0), launch = o.get("launch", 0.0), red = true, heavy = true, status = o.get("status", {})}))

static func lane(src: Actor, from: Vector3, yaw: float, length: float, wide: float, delay: float, dmg: float, kind: String, o := {}) -> void:
	Vfx.mark(from, "lane", length, Color(WARN.get(kind, "ff5a24")), {t = delay / Actor.rate, yaw = yaw, wide = wide, out = 0.12, high = 7.0}); later(delay / Actor.rate, func():
		if not is_instance_valid(src) or src.dead: return
		var d := Vector3(sin(yaw), 0, cos(yaw)); var n := int(length / 1.6)
		for i in n:
			var q := from + d * (i + 0.6) * 1.6; q.y = src.ground(q)
			if kind == "ice": Vfx.spike(q, randf_range(1.0, 1.9), Color("cfeaff"), 0.6, Vector3(randf_range(-0.3, 0.3), 0, randf_range(-0.3, 0.3)))
			elif kind == "fire" or kind == "sun": Vfx.puff("flame", q + Vector3(0, 0.3, 0), kind, {k = 0.8})
			elif i % 2 == 0: Vfx.dust(q, 1.0); Vfx.puff("burst", q, kind, {k = 0.6})
		Snd.at("blast_" + ({"fire": "fire", "ice": "ice", "phys": "stone"}.get(kind, "magic")), from + d * length * 0.4, -2.0); if G.cam: G.cam.shake(0.3)
		for a in Actor.near(from + d * length * 0.5, length * 0.5 + 2.0, src.team): var l := a.global_position - from; var along := l.dot(d); var off := absf(l.dot(Vector3(d.z, 0, -d.x))); if along > -0.5 and along < length + 0.5 and off < wide + a.radius: Hits.foe_hit(src, a, {dmg = dmg, kind = kind, poise = o.get("poise", 40.0), push = d * 4.0, launch = o.get("launch", 5.0), red = true, heavy = true, status = o.get("status", {})}))

## A lasting patch. who: whose side it helps.
static func zone(p: Vector3, r: float, t: float, kind: String, src: Actor, dmg := 0.0) -> Zone:
	var z := Zone.new(); z.r = r; z.life = t; z.kind = kind; z.src = src; z.dmg = dmg; z.side = src.team; Vfx.root.add_child(z); z.global_position = p; z.dress(); return z

class Zone:
	extends Node3D
	var r := 2.0; var life := 4.0; var kind := "fire"; var src: Actor; var dmg := 0.0; var side := 0; var tick := 0.0; var age := 0.0; var follow: Actor
	const LOOK := {"fire": ["ff6a18", "flame"], "rot": ["8ac83a", "smoke3"], "ice": ["8ad0ff", "flake"], "moth": ["d8c8a8", "dot"], "leaf": ["d8762a", "leaf"], "bloom": ["ff9ac0", "petal"], "sun": ["ffc030", "dot"], "stone": ["ffb060", "dot"], "shade": ["8a4ae0", "smoke"], "quill": ["ffe0b0", "dot"], "web": ["e8e8e0", "dot"], "tide": ["5a9aa8", "smoke3"]}
	func dress() -> void:
		var L: Array = LOOK.get(kind, LOOK.fire); var c := Color(L[0]); Vfx.mark(global_position, "web" if kind == "web" else "rune2" if kind in ["stone", "quill"] else "pool", r, c * (0.9 if kind != "ice" else 0.8), {t = 0.25, stay = maxf(life - 0.6, 0.1), out = 0.5}); var lit: bool = L[1] in ["leaf", "petal"]
		var p := Fx.parts({n = int(10 + r * 9), life = 1.1, ring = r * 0.9, ring_in = 0.0, vel = [0.3, 1.4], spread = 20.0, grav = Vector3(0, 0.8, 0), size = [0.10, 0.22] if lit else [0.05, 0.12] if L[1] == "dot" else [0.35, 0.9], tex = L[1], mode = "lit" if lit else "mix" if L[1].begins_with("smoke") else "add", cols = [Color(c.r, c.g, c.b, 0), Color(c.r, c.g, c.b, 0.8), Color(c.r, c.g, c.b, 0)], spin = 120.0, soft = 0.3, reach = r + 3.0}); add_child(p); Snd.at("zone_" + ("fire" if kind in ["fire", "sun"] else "ice" if kind == "ice" else "rot"), global_position, -10.0)
	func _physics_process(dt: float) -> void:
		if side == 1: dt *= Actor.rate
		age += dt; tick -= dt; if follow and is_instance_valid(follow) and follow.alive(): global_position = global_position.move_toward(follow.global_position, dt * 4.0)
		if age > life: queue_free(); return
		if tick > 0.0: return
		tick = 0.5; if src == null or not is_instance_valid(src): return
		for a in Actor.near(global_position, r, side):
			if side == 0:
				if kind in ["moth", "web"]: a.afflict("slow", 1.0, 0.8)
				if dmg > 0.0: Hits.strike(src, a, {mul = dmg, kind = {"fire": "fire", "rot": "rot", "ice": "ice", "sun": "sun"}.get(kind, "phys"), poise = 4.0, push = Vector3.ZERO, at = a.chest(), stop = 0.0, path = {"leaf": "finesse", "quill": "finesse", "stone": "might"}.get(kind, "sorcery"), bleeds = kind == "leaf"})
			else:
				if kind == "web": a.afflict("slow", 1.0, 0.8); continue
				if a is Hero and a.inv > 0.0: continue
				Hits.foe_hit(src, a, {dmg = dmg, kind = {"fire": "fire", "rot": "rot", "ice": "ice", "sun": "fire"}.get(kind, "phys"), poise = 2.0, push = Vector3.ZERO, at = a.chest(), tag = "tick", red = true, status = {"ice": {"chill": 20.0}, "tide": {"chill": 12.0}}.get(kind, {})})
		if kind == "bloom" and side == 0 and G.hero.global_position.distance_to(global_position) < r + 0.5: G.hero.heal(G.hero.max_hp * 0.03)
