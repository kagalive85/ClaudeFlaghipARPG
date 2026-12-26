class_name Abilities
## The fifteen abilities. Each is a short script: a pose, a moment, and what the moment does.

static func at(h: Hero, clip: String, ev: String, f: Callable, spd := 1.0) -> void:
	var s := h.casting(clip, spd); var t: float = h.body.clips[clip].ev.get(ev, 0.4) / s; Hazards.later(t, func(): if not h.dead and h.st == "cast": f.call())

static func echo(h: Hero, f: Callable) -> void: if Skills.rank("echo") and randf() < 0.2: Hazards.later(0.35, func(): G.toast("Echo", "combat"); f.call())

static func cast(h: Hero, id: String, r: int, boost := 1.0) -> void:
	var p := h.global_position; var d := h.dir(); var T := h.target; var path: String = Skills.AB[id].path; Snd.at("cast_" + path, h.chest(), -5.0); if h.uniq("motherwort") and path == "sorcery" and randf() < 0.3: Hazards.zone(p, 2.4, 6.0, "bloom", h)
	if path == "sorcery": h.last_el = {"ember": "fire", "rime": "ice", "storm": "storm"}.get(id, h.last_el)
	if h.uniq("candle") and path == "sorcery" and h.spell_n % 4 == 0: for a in Actor.near(p, 9.0, 0): a.afflict("burn", h.power() * 0.4, -1.0, h)
	match id:
		"harrow":
			at(h, "cast_slam", "cast", func():
				var m: float = [1.8, 2.4, 3.0][r - 1] * boost; var L: float = [9.0, 12.0, 12.0][r - 1]; var n := 3 if r >= 3 else 1; G.cam.shake(0.5); Snd.at("quake", h.global_position)
				for k in n: _furrow(h, h.global_position, h.facing + (k - (n - 1) * 0.5) * 0.42, L, m, 1.3 if r == 1 else 1.7))
		"hook":
			at(h, "hook", "cast", func():
				var m: float = [1.3, 1.7, 2.2][r - 1]; var L := []; for a in Actor.near(h.global_position, 13.0, 0): if absf(angle_difference(h.facing, Actor.yaw_of(h.flat_to(a.global_position)))) < 0.5: L.append(a)
				L.sort_custom(func(a, b): return h.dist(a) < h.dist(b)); if T and T in L: L.erase(T); L.push_front(T)
				L = L.slice(0, 1 if r == 1 else 2); if L.is_empty(): Vfx.strip(h.hand_at(), h.chest() + h.dir() * 9.0, 0.05, Color("ffc070"), 0.25)
				for a in L:
					Vfx.strip(h.hand_at(), a.chest(), 0.06, Color("ffc070"), 0.45, 0.05); Snd.at("chain", a.chest()); Hits.strike(h, a, {mul = m, poise = 40.0, push = Vector3.ZERO, heavy = true, path = path})
					if a.dead: continue
					if a is Foe and a.big:
						if h.dist(a) > 3.0: var g = a.global_position - h.flat_to(a.global_position).normalized() * (a.radius + 1.6); h.create_tween().tween_property(h, "global_position", Vector3(g.x, h.ground(g) + 0.1, g.z), 0.28).set_ease(Tween.EASE_OUT)
					else: a.hauled(h.global_position + h.dir() * 1.6, r >= 3))
		"ironwake":
			h.casting("sword_rush", 1.0); h.body.play("charge", {hold = true, blend = 0.08}); h.mv.len = 0.72; h.mv.cancel = 0.6; h.mv.v = d * 21.0; h.mv.drag = 22.0; h.inv = 0.25 if r < 2 else 0.6; var hit := {}; Snd.at("charge", p); Vfx.dust(p, 1.3); G.cam.kick(d, 2.0)
			for i in 14: Hazards.later(i * 0.04, func():
				if h.st != "cast": return
				Vfx.step(h.global_position); if i % 3 == 0: Vfx.dust(h.global_position, 0.8)
				for a in Actor.near(h.global_position + h.dir() * 0.8, 1.5, 0): if not hit.has(a): hit[a] = 1; var s := h.dir().cross(Vector3.UP) * (1.0 if h.dir().cross(Vector3.UP).dot(h.flat_to(a.global_position)) > 0 else -1.0); Hits.strike(h, a, {mul = [2.0, 2.6, 3.4][r - 1], poise = 60.0, push = h.dir() * 7.0 + s * 6.0, launch = 4.5, heavy = true, path = path, stop = 0.05}); G.cam.shake(0.3))
			if r >= 3: Hazards.later(0.58, func(): Hazards.burst(h.global_position + h.dir(), 4.0, 1.6, "phys", h, {path = path, launch = 6.0, poise = 60.0}); G.cam.shake(0.7))
		"bellow":
			at(h, "roar", "cast", func():
				Snd.at("roar_hero", h.head(), 2.0); Vfx.mark(h.global_position, "wave", 9.0, Color("ffb060"), {t = 0.5}); Vfx.dust(h.global_position, 2.0); G.cam.shake(0.6); h.tmp("bellow", 8.0 if r < 3 else 12.0, [0.0, 0.15, 0.25][r - 1]); h.body.fx_set("rimglow", Color(1.0, 0.5, 0.15, 1.2)); Hazards.later(8.0 if r < 3 else 12.0, func(): h.body.fx_set("rimglow", Color(0, 0, 0, 0)))
				for a in Actor.near(h.global_position, 7.5, 0): a.take({src = h, dmg = 1.0, poise = 95.0, push = h.flat_to(a.global_position).normalized() * 6.0, launch = 0.0, at = a.chest(), kind = "phys", status = {}, crit = false, heavy = true}))
		"cairnfall":
			h.casting("jump_chop", 1.0); h.inv = 1.0; var goal := p + d * 6.0; if T: goal = T.global_position - h.flat_to(T.global_position).normalized() * (T.radius + 0.8); if p.distance_to(goal) > 14.0: goal = p + (goal - p).normalized() * 14.0
			goal.y = h.ground(goal + Vector3(0, 2, 0)); h.go("hold"); h.slide_v = Vector3.ZERO; h.body.air_to = 1.0; h.body.play("air_slam", {speed = 0.62, blend = 0.1}); Vfx.dust(p, 1.4); Snd.at("jump", p); Vfx.mark(goal, "rune", 5.0, Color("ff9a4a"), {t = 0.5, out = 0.2}); var tw := h.create_tween(); tw.tween_method(func(u: float): h.global_position = p.lerp(goal, u) + Vector3(0, sin(u * PI) * 5.5 * (1.0 - u * 0.25), 0), 0.0, 1.0, 0.62).set_ease(Tween.EASE_IN)
			tw.tween_callback(func():
				h.body.air_to = 0.0; h.go("cast"); h.mv = {len = 0.6, cancel = 0.32, v = Vector3.ZERO}; G.cam.shake(1.0); Vfx.shock(goal, 6.0, "phys", true); Snd.at("quake", goal, 3.0); Hazards.burst(goal, 5.5, [3.8, 4.8, 6.2][r - 1], "phys", h, {path = path, launch = 6.5, poise = 100.0}); if r >= 2: for i in 8: var a := i * TAU / 8.0; Vfx.spike(goal + Vector3(sin(a), 0, cos(a)) * 5.0, 2.2, Color("8a7a6a"), 4.0, Vector3(cos(a), 0, -sin(a)) * 0.2, "stone")
				if r >= 2: Hazards.zone(goal, 5.0, 4.0, "stone", h, 0.18)
				if r >= 3: Hazards.later(0.7, func(): Hazards.burst(goal, 6.5, 2.4, "phys", h, {path = path, launch = 5.0, poise = 60.0}); G.cam.shake(0.8)))
		"leafstep":
			var n := 1; h.casting("dodge_f", 0.7); h.body.play("sword_dash" if h.fam() == "sword" else "sickle_4", {speed = 1.5, blend = 0.04}); h.inv = 0.45; h.mv = {len = 0.42, cancel = 0.2, v = d * 34.0, drag = 95.0}; h.body.fx_set("seen", 0.25); Vfx.leaves(h.chest(), "leaf", 40, d, 1.4); Snd.at("leafstep", p); if r >= 2 and not h.has_tmp("leaf2"): h.cds.erase("leafstep"); h.tmp("leaf2", 5.0, 1.0)
			var hit := {}; for i in 9: Hazards.later(i * 0.03, func():
				if i % 2 == 0: Vfx.leaves(h.chest(), "leaf", 14, -d, 1.0)
				for a in Actor.near(h.global_position, 2.0, 0): if not hit.has(a): hit[a] = 1; Hits.strike(h, a, {mul = [1.5, 1.8, 2.3][r - 1], poise = 22.0, push = d * 2.0, path = path, bleeds = r >= 3, heavy = true, stop = 0.03}))
			Hazards.later(0.28, func(): h.body.fx_set("seen", 1.0)); if r >= 3: Hazards.zone(p + d * 3.0, 2.6, 3.0, "leaf", h, 0.22)
		"thorns":
			at(h, "cast_throw", "cast", func(): var n: int = [7, 9, 12][r - 1]; Snd.at("throw", h.chest()); for i in n: Bolt.fire(h, h.chest() + h.dir() * 0.4, h.dir().rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.13) * 32.0 + Vector3(0, 0.4, 0), {look = "shard", kind = "gold", hue = Color("ffd890"), mul = [0.55, 0.65, 0.75][r - 1], poise = 8.0, pierce = r >= 2, bleeds = r >= 3, path = path, life = 0.6}), 1.25)
		"snare":
			at(h, "cast_place", "cast", func():
				var g := h.global_position + h.dir() * 2.0; if T and h.dist(T) < 15.0: g = T.global_position
				_snare(h, g, r, path), 1.2)
		"quills":
			at(h, "cast_raise", "cast", func():
				var g := h.global_position + h.dir() * 8.0; if T: g = T.global_position
				var R: float = [4.0, 5.2, 5.6][r - 1]; var z := Hazards.zone(g, R, 3.2, "quill", h, [0.62, 0.8, 1.05][r - 1]); if r >= 3: z.follow = T
				Snd.at("bow", h.chest()); for i in 46: Hazards.later(0.3 + i * 0.06, func():
					if not is_instance_valid(z): return
					var a := randf() * TAU; var q := sqrt(randf()) * R; var e := z.global_position + Vector3(sin(a) * q, 0, cos(a) * q); Vfx.strip(e + Vector3(1.5, 12, 1.0), e, 0.035, Color("ffe0a8"), 0.16); Vfx.puff("spark", e, "gold", {k = 0.5}); if i % 6 == 0: Snd.at("arrow_wall", e, -12.0, 0.2)
					if r >= 2: for f in Actor.near(z.global_position, R, 0): f.afflict("slow", 1.0, 0.6)))
		"cuts":
			h.casting("vanish", 1.0); h.inv = 2.6; h.go("hold"); h.slide_v = Vector3.ZERO; Vfx.puff("smoke", h.chest(), "shade"); h.body.fx_set("seen", 0.0); Snd.at("leafstep", p); G.main.slow(0.5, 1.2); var L := Actor.near(p, 11.0, 0).filter(func(a): return a.st != "hidden"); var n := 9; var home := p; var m: float = [4.5, 5.6, 7.2][r - 1] / n
			for i in n: Hazards.later(0.14 + i * 0.10, func():
				var A := L.filter(func(a): return is_instance_valid(a) and a.alive()); if A.is_empty(): return
				var a: Actor = A[i % A.size()]; var ang := randf() * TAU; var v := Vector3(sin(ang), randf_range(-0.3, 0.5), cos(ang)) * (a.radius + 1.7); Vfx.strip(a.chest() - v, a.chest() + v, 0.10, Color("fff0d0"), 0.22); Snd.at("swing_light", a.chest(), -4.0, 0.2); var was: bool = a.dead; Hits.strike(h, a, {mul = m, poise = 14.0, push = Vector3(v.x, 0, v.z) * 0.6, path = path, stop = 0.0}); h.global_position = home
				if a.dead and not was and r >= 3: h.breath = minf(h.max_breath, h.breath + 20.0))
			Hazards.later(0.14 + n * 0.10, func():
				var A := L.filter(func(a): return is_instance_valid(a) and a.alive()); A.sort_custom(func(a, b): return a.hp < b.hp); if A.size(): var a: Actor = A[0]; h.global_position = a.global_position - a.dir() * (a.radius + 1.1) + Vector3(0, 0.1, 0); h.face(a.global_position); if r >= 2: Hits.strike(h, a, {mul = 2.2, poise = 40.0, heavy = true, crit = true, path = path, launch = 4.0})
				h.body.fx_set("seen", 1.0); Vfx.leaves(h.chest(), "leaf", 40); h.go("cast"); h.mv = {len = 0.6, cancel = 0.25, v = Vector3.ZERO}; h.body.play("sickle_5", {blend = 0.02, from = 0.25}); h.inv = 0.4)
		"ember":
			at(h, "cast_bolt", "cast", func():
				var m: float = [2.0, 2.6, 3.2][r - 1] * boost; if T and T.has_meta("brand") and T.alive(): _detonate(h, T, m, r, path); return
				var f := func(): Bolt.fire(h, h.hand_at(), h.aim_dir(h.hand_at(), 22.0) * 26.0, {look = "orb", kind = "fire", size = 1.2, mul = 0.6 * boost, poise = 16.0, path = path, seek = T, turn = 6.0, land = func(_q): pass, brand = true}).set_meta("brand", [m, r])
				f.call(); echo(h, f); Hazards.later(0.02, func(): h.cds["ember"] = minf(h.cds.get("ember", 1.0), 0.9)), 1.25)
		"rime":
			at(h, "cast_sweep", "cast", func():
				var g := h.global_position; var e := h.dir(); Snd.at("blast_ice", g); _rime(h, g, e, r, boost, path); echo(h, func(): _rime(h, g, e, r, boost, path)))
		"storm":
			at(h, "cast_raise", "cast", func():
				var n: int = [4, 6, 8][r - 1]; var m: float = [1.7, 2.1, 2.6][r - 1] * boost; var from := h.hand_at(); var seen := {}; var cur := T if T else h.seek(16.0, 1.3); Snd.at("blast_storm", h.chest()); if cur == null: Vfx.bolt(from, h.chest() + h.dir() * 9.0); return
				for i in n:
					if cur == null: break
					var c: Actor = cur; var f := from; Hazards.later(i * 0.07, func(): if is_instance_valid(c) and c.alive(): Vfx.bolt(f, c.chest()); Vfx.puff("spark", c.chest(), "storm", {more = 1.5}); Vfx.light(c.chest(), Color("b89aff"), 6.0, 6.0, 0.2); Hits.strike(h, c, {mul = m, kind = "storm", poise = 20.0, push = Vector3.ZERO, path = path, status = {"shock": 1.0}, stop = 0.02}))
					from = c.chest(); seen[c] = seen.get(c, 0) + 1; cur = null; var bs := 9.0
					for a in Actor.near(from, 9.0, 0): var s: float = a.global_position.distance_to(c.global_position) + 6.0 * seen.get(a, 0); if a != c and (not seen.has(a) or r >= 3) and s < bs + 6.0: bs = s; cur = a)
		"ward":
			at(h, "cast_ward", "cast", func(): var k: float = [0.33, 0.5, 0.66][r - 1]; h.shell = h.max_hp * k * boost; h.shell_top = h.shell; h.tmp("shell", 9.0, 1.0); h.body.fx_set("rimglow", Color(0.45, 0.75, 1.0, 2.2)); Vfx.puff("rise", h.global_position, "breath"); Vfx.mark(h.global_position, "rune2", 2.2, Color("6ab8ff"), {t = 0.2, stay = 0.8}); Snd.at("ward", h.chest()))
		"star":
			at(h, "spell_raise" if false else "cast_raise", "cast", func():
				var g := h.global_position + h.dir() * 8.0; if T: g = T.global_position
				_star(h, g, [7.0, 8.8, 11.0][r - 1] * boost, r, path); if r >= 3: Hazards.later(1.2, func(): _star(h, T.global_position if T and is_instance_valid(T) and T.alive() else g, 4.0 * boost, 1, path)), 0.9)

static func _rime(h: Hero, g: Vector3, e: Vector3, r: int, boost: float, path: String) -> void:
	var hit := {}; var L: int = [8, 11, 12][r - 1]
	for i in L: Hazards.later(i * 0.035, func():
		var q := g + e * (1.4 + i * 1.05); q.y = h.ground(q)
		for k in 2: Vfx.spike(q + Vector3(randf_range(-0.6, 0.6), 0, randf_range(-0.6, 0.6)), randf_range(1.0, 2.1), Color("bfe6ff"), 0.8, Vector3(e.z, 0, -e.x) * 0.45)
		if i % 3 == 0: Vfx.ice(q, 1.2)
		for a in Actor.near(q + Vector3(0, 0.8, 0), 1.5, 0):
			if hit.has(a): continue
			hit[a] = 1; var fz := a.has("frozen"); Hits.strike(h, a, {mul = [1.9, 2.5, 3.2][r - 1] * boost * (2.0 if fz and r >= 3 else 1.0), kind = "ice", poise = 30.0, push = e * 2.0, launch = 2.0, heavy = true, path = path, status = {"chill": 100.0 if not (a is Foe and a.boss) else 50.0}}))

static func _furrow(h: Hero, p: Vector3, yaw: float, L: float, m: float, wide: float) -> void:
	var d := Vector3(sin(yaw), 0, cos(yaw)); var hit := {}; var n := int(L / 1.2)
	for i in n: Hazards.later(i * 0.032, func():
		var q := p + d * (1.0 + i * 1.2); q.y = h.ground(q); Vfx.dust(q, 0.9); Vfx.mark(q, "crack", 1.5, Color("ffae5a"), {t = 0.08, stay = 1.2, out = 0.8, gain = 0.9}); for k in 2: Vfx.spike(q + Vector3(randf_range(-0.7, 0.7), 0, randf_range(-0.7, 0.7)), randf_range(0.5, 1.1), Color("7a6248"), 0.5, Vector3(d.z, 0, -d.x) * randf_range(0.2, 0.6), "stone")
		for a in Actor.near(q + Vector3(0, 0.6, 0), wide, 0): if not hit.has(a): hit[a] = 1; Hits.strike(h, a, {mul = m, poise = 55.0, push = d * 2.5, launch = 7.5, heavy = true, path = "might", stop = 0.05}))

static func _snare(h: Hero, g: Vector3, r: int, path: String, again := true) -> void:
	g.y = h.ground(g); var R := 3.4; var held: float = [2.2, 3.2, 3.4][r - 1]; Vfx.mark(g, "rune2", R, Color("9ad05a"), {t = 0.2, stay = held, out = 0.3}); Snd.at("roots", g); Vfx.leaves(g + Vector3(0, 0.4, 0), "moss", 30)
	for i in 9: var a := i * TAU / 9.0; Vfx.spike(g + Vector3(sin(a), 0, cos(a)) * R * 0.75, randf_range(0.9, 1.6), Color("5a4028"), held, Vector3(-cos(a), 0, sin(a)) * 0.7, "wood")
	for a in Actor.near(g, R, 0): a.afflict("held", 1.0, held, h)
	Hazards.later(held, func(): Hazards.burst(g, R + 0.6, [2.4, 3.0, 3.6][r - 1], "rot", h, {path = path, launch = 5.0, poise = 40.0}); if r >= 3 and again: _snare(h, g, 2, path, false))

static func _detonate(h: Hero, t: Actor, m: float, r: int, path: String) -> void:
	t.remove_meta("brand"); var R: float = [3.0, 4.2, 4.6][r - 1]; G.cam.shake(0.5); var p := t.global_position; Hazards.burst(p, R, m, "fire", h, {path = path, launch = 4.0, poise = 40.0}); Snd.at("blast_fire", p, 2.0)
	if r >= 3: for a in Actor.near(p, R, 0): brand(a, m, r)
static func brand(a: Actor, m: float, r: int) -> void: if not a.dead: a.set_meta("brand", [m, r]); a.afflict("burn", G.hero.power() * 0.18, 5.0, G.hero)

static func _star(h: Hero, g: Vector3, m: float, r: int, path: String) -> void:
	g.y = h.ground(g); var R := 5.0 if r > 1 or m > 5.0 else 3.4; Vfx.mark(g, "rune", R, Color("ffe08a"), {t = 0.5, stay = 0.4, out = 0.3, gain = 1.6}); Snd.at("star_fall", g); var top := g + Vector3(10, 38, 6); var b := Fx.parts({n = 60, life = 0.6, size = [0.8, 2.2], tex = "dot", cols = ["fffbe0", "ffc23a", Color(1, 0.4, 0.1, 0)], grow = [1.0, 0.6, 0.1], radius = 0.4, reach = 60.0}); Vfx.root.add_child(b); b.global_position = top; var l := OmniLight3D.new(); l.light_color = Color("ffe0a0"); l.light_energy = 14.0; l.omni_range = 24.0; b.add_child(l); var tw := b.create_tween(); tw.tween_property(b, "global_position", g, 0.75).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tw.tween_callback(func(): b.emitting = false; l.queue_free(); Vfx.end(b, 1.0); G.cam.shake(1.2); G.cam.pulse(8.0); Vfx.pillar(g, "sun", 30.0, 3.0, 1.0); Vfx.shock(g, R, "sun", true); Hazards.burst(g, R, m, "sun", h, {path = path, launch = 6.0, poise = 110.0, status = {"burn": h.power() * 0.3}}); Snd.at("star_land", g, 4.0); if r >= 2: Hazards.zone(g, R * 0.8, 5.0, "fire", h, 0.35))
