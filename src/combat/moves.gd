class_name Moves
## What a foe's move does when it lands, beyond a plain swing: slams, lanes, volleys, leaps, charges, blinks and summons.

static func ahead(f: Foe, r: float) -> Vector3: var p := f.global_position + f.dir() * r; p.y = f.ground(p + Vector3(0, 1.5, 0)); return p
static func goal(f: Foe) -> Vector3: var p: Vector3 = f.tgt.global_position if f.tgt and is_instance_valid(f.tgt) else ahead(f, 4.0); p.y = f.ground(p + Vector3(0, 0.5, 0)); return p
static func lead(f: Foe, t: float) -> Vector3:
	var p := goal(f)
	if f.tgt and is_instance_valid(f.tgt): p += Vector3(f.tgt.velocity.x, 0, f.tgt.velocity.z) * t; p.y = f.ground(p + Vector3(0, 1.5, 0))
	return p

static func el(m: Dictionary) -> String: return m.get("el", "phys")

## Called as the wind-up begins: warnings go down on the ground here, so their timing always matches the clip.
static func begin(f: Foe, m: Dictionary) -> void:
	var tel: float = m.get("tel", 0.55); var d: float = f.dmg * m.get("d", 1.0); var o := {launch = m.get("launch", 0.0), poise = m.get("po", 40.0), status = f._stat(m), shove = m.get("shove", 7.0)}
	match m.k:
		"slam": var r: float = m.get("rad", 2.6); var p := ahead(f, m.get("fwd", 1.4 + f.radius)); f.mv.p = p; Vfx.mark(p, "circle", r, Color(Hazards.WARN.get(el(m), "ff5a24")), {t = tel / Actor.rate, out = 0.12}); m.track = 0.25; f.mv.track = 0.12
		"cone": f.mv.track = 0.35; Hazards.later(tel * 0.35 / Actor.rate, func(): if is_instance_valid(f) and f.st == "atk" and f.mv.get("k") == "cone": Hazards.cone(f, m.get("rad", 7.0), m.get("half", 0.55), tel * 0.65, d, el(m), o))
		"lane", "lanes": f.mv.track = 0.35; Hazards.later(tel * 0.35 / Actor.rate, func():
			if not is_instance_valid(f) or f.st != "atk": return
			var n: int = m.get("n", 1); for i in n: Hazards.lane(f, f.global_position, f.facing + (i - (n - 1) * 0.5) * m.get("gap", 0.45), m.get("len", 14.0), m.get("wide", 1.2), tel * 0.65 + 0.05 * i, d, el(m), o))
		"leap":
			f.mv.track = 0.9
		"beam": f.mv.track = 0.5
		"burrow": Vfx.dust(f.global_position, 2.0)

static func strike(f: Foe, m: Dictionary) -> void:
	var d: float = f.dmg * m.get("d", 1.0); var k: String = el(m); var o := {launch = m.get("launch", 0.0), poise = m.get("po", 40.0), status = f._stat(m), shove = m.get("shove", 7.0), dmg = d}
	match m.k:
		"slam":
			Hazards.foe_burst(m.p, m.get("rad", 2.6), d, k, f, o); if m.has("wave"): wave(f, m.p, m.wave, d * 0.6, k)
			if m.has("zone"): Hazards.zone(m.p, m.get("rad", 2.6), m.zone, k, f, d * 0.25)
		"wave": wave(f, f.global_position, m.get("rad", 14.0), d, k, m.get("n", 1))
		"shoot", "volley": shoot(f, m, d)
		"rain": rain(f, m, d)
		"leap": leap(f, m, d)
		"charge": charge(f, m, d)
		"blink": blink(f, m)
		"summon": summon(f, m)
		"heal":
			Vfx.mark(f.global_position, "rune2", 5.0, Color("9ae06a"), {t = 0.3, stay = 0.6}); Snd.at("heal", f.global_position); for a in Foe.list: if a.alive() and a.team == f.team and a != f and f.dist(a) < 14.0: a.hp = minf(a.max_hp, a.hp + a.max_hp * m.get("amt", 0.25)); Vfx.puff("plus", a.chest(), "heal")
		"ward": for a in Foe.list: if a.alive() and a.team == f.team and f.dist(a) < 14.0 and not a.boss: a.shield = a.max_hp * m.get("amt", 0.3); a.body.fx_set("rimglow", Color(1.0, 0.8, 0.35, 1.6)); Vfx.puff("rise", a.global_position, "gold")
		"zone": var n: int = m.get("n", 1); for i in n: var p := lead(f, 0.3) + (Vector3(randf_range(-4, 4), 0, randf_range(-4, 4)) if i > 0 else Vector3.ZERO); p.y = f.ground(p + Vector3(0, 1, 0)); Hazards.slam(p, m.get("rad", 2.4), 0.7, d, k, f, o); Hazards.later(0.72, func(): if is_instance_valid(f): Hazards.zone(p, m.get("rad", 2.4), m.get("life", 6.0), k, f, d * 0.3))
		"beam": beam(f, m, d)
		"burrow": burrow(f, m)
		"fly":
			f.mv.run = "fly"; f.mv.u = 0.0; f.mv.tick = 1.2; f.mv.until = 1e9; var c := f.global_position - goal(f); f.mv.a0 = atan2(c.x, c.z); Vfx.dust(f.global_position, 2.0)
			if f.body.clips.has("fly"): f.body.play("fly", {hold = true, blend = 0.35})
		"guard": f.guard_up = true; f.mv.until = 99.0; f.mv.run = "guard"; f.mv.end = m.get("life", 2.6)
		"rage": f.enraged = true; f.body.fx_set("rimglow", Color(1.0, 0.25, 0.1, 1.3)); f.say("roar"); Vfx.shock(f.global_position, 4.0, "blood")
		"scream": Vfx.mark(f.global_position, "wave", m.get("rad", 8.0), Color("a8d0d8"), {t = 0.5}); f.say("roar"); for a in Actor.near(f.global_position, m.get("rad", 8.0), f.team): Hits.foe_hit(f, a, {dmg = d, kind = k, poise = o.poise, push = f.flat_to(a.global_position).normalized() * 5.0, red = true, status = o.status})

static func hand(f: Foe) -> Vector3:
	if f.vis.has("r"): return f.vis.r.global_transform * Vector3(0, 0.9, 0)
	for b in ["hand_r", "head", "w12"]: if f.body.bones.has(b): return f.body.bone_at(b)
	return f.chest()

static func shoot(f: Foe, m: Dictionary, d: float) -> void:
	var n: int = m.get("n", 1); var gap: float = m.get("gap", 0.22); var bow: bool = m.get("look", "orb") == "arrow"; var from := f.body.bone_at("hand_l") + f.dir() * 0.3 if bow and f.body.bones.has("hand_l") else hand(f); var tgt := goal(f) + Vector3(0, 1.1, 0); var sp: float = m.get("sp", 15.0); var seq: float = m.get("seq", 0.0)
	for i in n:
		var go := func():
			if not is_instance_valid(f) or f.dead or f.st == "stagger": return
			var s: Vector3 = from if seq == 0.0 else hand(f); var to: Vector3 = tgt if seq == 0.0 else goal(f) + Vector3(0, 1.1, 0); var v := (to - s).normalized() * sp; if m.has("lob"): var t := clampf(Vector2(to.x - s.x, to.z - s.z).length() / sp, 0.35, 1.6); v = (to - s) / t + Vector3(0, 0.5 * 14.0 * t, 0)
			if n > 1 and seq == 0.0: v = v.rotated(Vector3.UP, (i - (n - 1) * 0.5) * gap)
			if m.has("ringy"): v = Vector3(sin(i * TAU / n), 0.0, cos(i * TAU / n)) * sp
			var q := {look = m.get("look", "orb"), kind = el(m), dmg = d, poise = m.get("po", 16.0), grav = 14.0 if m.has("lob") else 0.0, seek = f.tgt if m.has("seek") else null, turn = m.get("seek", 0.0), size = m.get("size", 1.0), blast = m.get("blast", 0.0), status = f._stat(m), hue = Vfx.hue(el(m))}
			for e in ["zone", "spin", "pierce", "back", "life"]: if m.has(e): q[e] = m[e]
			Bolt.fire(f, s, v, q); Snd.at("bow" if bow else "orb", s, -6.0, 0.1)
		if seq == 0.0 or i == 0: go.call()
		else: Hazards.later(i * seq / Actor.rate, go)

static func rain(f: Foe, m: Dictionary, d: float) -> void:
	var n: int = m.get("n", 6); for i in n: Hazards.later(i * m.get("seq", 0.28) / Actor.rate, func():
		if not is_instance_valid(f) or f.dead: return
		var p := lead(f, 0.35) if i % 2 == 0 else goal(f) + Vector3(randf_range(-6, 6), 0, randf_range(-6, 6)); p.y = f.ground(p + Vector3(0, 2, 0)); Hazards.slam(p, m.get("rad", 2.2), m.get("fall", 0.85), d, el(m), f, {launch = m.get("launch", 0.0), poise = m.get("po", 30.0), status = f._stat(m)}))

## A ring that rolls outward along the ground. Jump it or dodge through it.
static func wave(f: Foe, p: Vector3, r: float, d: float, k: String, n := 1) -> void:
	for i in n: Hazards.later(i * 0.65 / Actor.rate, func(): if is_instance_valid(f) and not f.dead: var w := Wave.new(); w.f = f; w.far = r; w.d = d; w.k = k; Vfx.root.add_child(w); w.global_position = p; Vfx.mark(p, "wave", r, Color(Hazards.WARN.get(k, "ff5a24")), {t = r / 11.0 / Actor.rate, out = 0.2, high = 6.0}); Snd.at("quake", p, -3.0))
class Wave:
	extends Node3D
	var f: Foe; var far := 12.0; var d := 5.0; var k := "phys"; var r := 0.5; var hit := {}
	func _physics_process(dt: float) -> void:
		r += 11.0 * dt * Actor.rate; if r > far or not is_instance_valid(f): queue_free(); return
		for a in Actor.all:
			if hit.has(a) or not a.alive() or not f.hostile(a): continue
			var q := a.global_position - global_position; if absf(Vector2(q.x, q.z).length() - r) < 0.9 and q.y < 0.75: hit[a] = 1; Hits.foe_hit(f, a, {dmg = d, kind = k, poise = 36.0, push = Vector3(q.x, 0, q.z).normalized() * 6.0, launch = 4.5, red = true, heavy = true, at = a.chest()})

static func leap(f: Foe, m: Dictionary, d: float) -> void:
	var p0 := f.global_position; var p := lead(f, 0.25); var to := p - p0; to.y = 0; var L: float = minf(to.length() - f.radius * 0.6, m.get("far", 11.0)); p = p0 + to.normalized() * maxf(L, 0.0); p.y = f.ground(p + Vector3(0, 2, 0)); var T: float = m.get("fly", 0.62); f.mv.run = "leap"; f.mv.p0 = p0; f.mv.p1 = p; f.mv.u = 0.0; f.mv.T = T; f.mv.until = 1e9; f.mv.high = m.get("high", 2.6); f.mv.dd = d; f.facing = Actor.yaw_of(to); Vfx.dust(p0, 1.0); Vfx.mark(p, "circle", m.get("rad", 2.2), Color(Hazards.WARN.get(el(m), "ff5a24")), {t = T / Actor.rate, out = 0.12})

static func charge(f: Foe, m: Dictionary, _d: float) -> void:
	f.mv.run = "charge"; f.mv.u = 0.0; f.mv.until = 1e9; f.mv.cr = m.get("sp", 13.0); f.mv.struck = {}
	if f.body.clips.has("run"): f.body.play("run", {hold = true, blend = 0.1, speed = 2.2})
	elif f.body.family == "human": f.body.play("charge", {hold = true, blend = 0.1, speed = 1.3})

static func run(f: Foe, m: Dictionary, dt: float) -> void:
	match m.run:
		"guard": f.turn(f.aim_yaw(), 5.0, dt); f.glide(f.dir() * 0.8, dt); m.end -= dt; if m.end <= 0.0: f.guard_up = false; f._done()
		"leap":
			m.u += dt / m.T; var u: float = minf(m.u, 1.0); f.global_position = m.p0.lerp(m.p1, u) + Vector3(0, sin(u * PI) * m.high, 0)
			if m.u >= 1.0:
				m.erase("run"); m.until = m.t + m.get("after", 0.7); f.velocity = Vector3.ZERO; Hazards.foe_burst(m.p1, m.get("rad", 2.2), m.dd, el(m), f, {launch = m.get("launch", 3.5), poise = m.get("po", 40.0), status = f._stat(m)}); if m.has("wave"): wave(f, m.p1, m.wave, m.dd * 0.6, el(m))
		"charge":
			m.u += dt; f.turn(f.aim_yaw(), 1.3, dt); var was := f.global_position; f.glide(f.dir() * m.cr, dt); if int(m.u * 12.0) != int((m.u - dt) * 12.0): Vfx.step(f.global_position); if int(m.u * 12.0) % 4 == 0: Vfx.dust(f.global_position, 0.7)
			for a in Actor.near(f.global_position + f.dir() * f.radius + Vector3(0, f.tall * 0.4, 0), 0.9 + f.radius * 0.6, f.team): if not m.struck.has(a): m.struck[a] = 1; var s := f.dir().cross(Vector3.UP); s *= signf(s.dot(f.flat_to(a.global_position))); Hits.foe_hit(f, a, {dmg = f.dmg * m.get("d", 1.4), kind = el(m), poise = m.get("po", 50.0), push = f.dir() * 7.0 + s * 4.0, launch = m.get("launch", 5.0), red = true, heavy = true, status = f._stat(m)})
			if m.u > 0.25 and f.global_position.distance_to(was) < m.cr * dt * 0.3 and f.is_on_wall(): Vfx.shock(f.global_position + f.dir() * f.radius, 2.0); Snd.at("slam", f.global_position); G.cam.shake(0.4); f.mv = {}; f._break(); return
			if m.u > m.get("life", 1.3): m.erase("run"); f.body.stop(0.2); f._done()
		"beam":
			m.u += dt; f.turn(f.aim_yaw(), m.get("sweep", 0.7), dt); var a := hand(f); var b = a + f.dir() * m.get("len", 18.0); b.y = f.ground(b) + 0.9; m.tick -= dt; Vfx.strip(a, b, m.get("wide", 0.55), Vfx.hue(el(m)), 0.07)
			if m.tick <= 0.0: m.tick = 0.16; for q in Actor.all: if q.alive() and f.hostile(q): var l := q.global_position - f.global_position; var along := l.dot(f.dir()); var off := absf(l.dot(Vector3(f.dir().z, 0, -f.dir().x))); if along > 0.0 and along < m.get("len", 18.0) and off < m.get("wide", 0.55) + q.radius: Hits.foe_hit(f, q, {dmg = m.dd * 0.35, kind = el(m), poise = 8.0, push = f.dir() * 2.0, red = true, status = f._stat(m)}); Vfx.puff("spark", q.chest(), el(m))
			if m.u > m.get("life", 1.4): m.erase("run"); f._done()
		"burrow":
			m.u += dt; if m.u > 0.45 and f.st != "under": f.visible = false; f.collision_layer = 0; f.collision_mask = 0
			if m.u > 0.45: var g := goal(f); var to := g - f.global_position; to.y = 0; f.global_position += to.normalized() * minf(to.length(), 9.0 * dt); f.global_position.y = f.ground(f.global_position + Vector3(0, 1, 0)); if int(m.u * 8.0) != int((m.u - dt) * 8.0): Vfx.dust(f.global_position, 1.2); Vfx.mark(f.global_position, "crack", 1.4, Color("c08a50"), {t = 0.08, stay = 0.4, out = 0.4, gain = 0.4})
			if m.u > m.get("life", 2.2) and not m.has("up"): m.up = f.global_position; Vfx.mark(m.up, "circle", 2.6, Color("ff5a24"), {t = 0.6, out = 0.1}); m.u2 = 0.6
			if m.has("up"): m.u2 -= dt; f.global_position = m.up; if m.u2 <= 0.0: f.visible = true; f.collision_layer = 4; f.collision_mask = 3; m.erase("run"); f.start("rise" if f.def.moves.has("rise") else f.def.moves.keys()[0]); Hazards.foe_burst(m.up, 2.6, f.dmg * 1.2, "phys", f, {launch = 6.0, jump = 9.0}); Vfx.dust(m.up, 2.5); Vfx.leaves(m.up, "sand", 40, Vector3.UP, 1.6)
		"fly":
			m.u += dt; f.flying = lerpf(f.flying, m.get("high", 5.0), 1.0 - exp(-dt * 2.0)); var c := goal(f); var a2: float = m.a0 + m.u * m.get("spin", 0.8); var p := c + Vector3(sin(a2), 0, cos(a2)) * 11.0; var to := p - f.global_position; to.y = 0; f.facing = lerp_angle(f.facing, Actor.yaw_of(to), 1.0 - exp(-dt * 3.0)); f.glide(to.normalized() * minf(to.length() * 2.0, 10.0), dt); m.tick -= dt
			if m.tick <= 0.0: m.tick = m.get("beat", 0.9); shoot(f, m.drop, f.dmg * m.drop.get("d", 0.7)) if m.has("drop") else null
			if m.u > m.get("life", 6.0): m.erase("run"); f.flying = 0.0; f._done()

static func beam(f: Foe, m: Dictionary, d: float) -> void: f.mv.run = "beam"; f.mv.u = 0.0; f.mv.tick = 0.0; f.mv.dd = d; f.mv.until = 1e9; f.mv.clip = m.clip; Snd.at("beam", f.global_position)
static func burrow(f: Foe, _m: Dictionary) -> void: f.mv.run = "burrow"; f.mv.u = 0.0; f.mv.until = 1e9; Snd.at("burrow", f.global_position)

static func blink(f: Foe, m: Dictionary) -> void:
	var col: String = m.get("el", "gold"); Vfx.puff("smoke", f.chest(), "shade" if col == "phys" else col, {k = 0.8}); Vfx.leaves(f.chest(), f.def.get("blood", "gold"), 30); var p := goal(f); var far: float = m.get("far", 2.4); var back: Vector3 = -f.tgt.dir() if m.get("behind", true) and f.tgt else (f.global_position - p).normalized().rotated(Vector3.UP, randf_range(-1.2, 1.2)); var q := p + back * far; q.y = f.ground(q + Vector3(0, 1.5, 0)); if absf(q.y - p.y) > 3.0: q = p - (p - f.global_position).normalized() * far; q.y = f.ground(q + Vector3(0, 1.5, 0))
	f.global_position = q + Vector3(0, 0.05, 0); f.reset_physics_interpolation(); f.face(p); Vfx.puff("smoke", f.chest(), "shade" if col == "phys" else col, {k = 0.8}); Vfx.leaves(f.chest(), f.def.get("blood", "gold"), 20); Snd.at("blink", f.chest())

static func summon(f: Foe, m: Dictionary) -> void:
	var alive_ := Foe.list.filter(func(a): return a.alive() and a.zone == f.zone and a != f).size(); f.say("roar")
	for i in m.get("n", 2): if alive_ + i < m.get("most", 5): var a := randf() * TAU; var p := f.global_position + Vector3(sin(a), 0, cos(a)) * randf_range(3.0, 6.0); p.y = f.ground(p + Vector3(0, 2, 0)); var who: String = m.who[randi() % m.who.size()]; Vfx.pillar(p, "gold" if el(m) == "phys" else el(m), 5.0, 0.8, 0.6); var s := Foe.spawn(who, p, maxi(1, f.lvl - 1), {zone = f.zone, awake = true, arena = true, team = f.team}); s.set_meta("summoned", true); Vfx.appear(s.body, 0.6)
