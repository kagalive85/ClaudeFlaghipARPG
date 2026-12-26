extends "res://tests/arena.gd"
## How long fights last, and how hard they are, for somebody of ordinary skill with the level and things the tale gives by then.
## godot --headless --path . --fixed-fps 60 tests/duel.tscn -- [--skill 0.55] [--runs 3] [--main sword_iron] [--off bow_iron] [--diff wayfarer] "boss,level,rarity[,foe level]" ...
## skill = how often a blow that is on its way is dodged in time.
var cases := []
var skill := 0.55
var runs := 3
var o2 := {"main": "sword_iron", "off": "bow_iron", "diff": "wayfarer", "armour": "huntsman", "potions": "4", "secs": "240"}
var seen_mv := {}
var plan := {}
var cur := {}
var rows := {}
var hurt_n := 0
var drunk := 0

func _ready() -> void:
	life = 1e9; G.main = self; G.fresh(); G.load_opt(); G.opt.fps = 0; Snd.setup(self); var a := OS.get_cmdline_user_args(); var i := 0
	while i < a.size():
		if a[i] == "--skill": skill = float(a[i + 1]); i += 2
		elif a[i] == "--runs": runs = int(a[i + 1]); i += 2
		elif a[i].begins_with("--"): o2[a[i].substr(2)] = a[i + 1]; i += 2
		else: cases.append(a[i]); i += 1
	add_child(world); var fl := StaticBody3D.new(); fl.collision_layer = 1 | 64; var c := CollisionShape3D.new(); c.shape = WorldBoundaryShape3D.new(); fl.add_child(c); world.add_child(fl); get_viewport().disable_3d = true
	Vfx.root = Node3D.new(); world.add_child(Vfx.root); Vfx.root.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; G.bus.hurt.connect(func(_w, hh): if _w is Hero: hurt_n += 1; cur.taken = cur.get("taken", 0.0) + hh.dmg)
	var at := Atmos.new(); add_child(at); G.atmos = at; at.mood("golden"); Keys.on = true; Engine.max_fps = 0; _run()

func _kit(lvl: int, rar: String) -> void:
	G.fresh(o2.diff); G.s.lvl = lvl; G.s.scythe = true; G.s.potions = {heal = int(o2.potions), breath = 1}; G.s.points = lvl * 3
	var W: Array = Skills.AB.keys().filter(func(k): return Skills.AB[k].path == "might"); var X: Array = Skills.AB.keys().filter(func(k): return Skills.AB[k].path == "sorcery"); G.s.slots = [W[0], X[0], W[1], X[1]]; var want: Array = [W[0], "sturdy", "edge", X[0], "sturdy", "edge", "deep", "poise", W[0], W[1], "edge", "sturdy", "bulwark", "riposte", X[1], "momentum", "deep", "flow", "quake", "unburied"] + Skills.PASSIVE.keys()
	for r in 4: for k in want: Skills.learn(k)
	G.s.slots = [W[0], X[0], W[1], X[1]]
	for q in ["main", "off"]: for b in Items.BASE: if Items.BASE[b][3] == o2[q] and Items.BASE[b][1] == "weapon": G.s.worn[q] = Items.roll(lvl - (1 if lvl > 2 else 0), {base = b, rarity = rar})
	for p in ["head", "chest", "hands", "legs", "feet"]: G.s.worn[p] = Items.roll(lvl - (1 if lvl > 2 else 0), {base = p + "_" + o2.armour, rarity = rar})

func _run() -> void:
	print("skill %.2f, %s, %s and %s" % [skill, o2.diff, o2.main, o2.off])
	for cs in cases:
		var p: PackedStringArray = cs.split(","); var lvl := int(p[1]); var flv := int(p[3]) if p.size() > 3 else lvl; var res := []
		for r in runs:
			seed(100 + r); _kit(lvl, p[2]); var h := Hero.new(); world.add_child(h); G.hero = h; h.build(); h.global_position = Vector3(0, 0.05, 0); h.hp = h.max_hp; h.landed_hit.connect(func(_t, _h): cur["landed"] = cur.get("landed", 0) + 1); var cam := Cam.new(); world.add_child(cam); cam.hero = h; G.cam = cam; cam.zoom = 5.0; cam.snap()
			var names: PackedStringArray = p[0].split("+"); var i := 0; for n in names: var an := (i - (names.size() - 1) * 0.5) * 0.7; Foe.spawn(n.trim_suffix("!"), Vector3(sin(an) * 9.0, 0.05, cos(an) * 9.0), flv, {elite = n.ends_with("!"), awake = true, zone = "a", yaw = PI, arena = true, hidden = false}); i += 1
			await get_tree().physics_frame; await get_tree().physics_frame; hurt_n = 0; drunk = 0; cur = {t0 = t, taken = 0.0}; seen_mv = {}; plan = {}; ai = true
			while Foe.list.any(func(f): return is_instance_valid(f) and f.alive()) and not h.dead and t - cur.t0 < float(o2.secs): await get_tree().physics_frame
			var left := 0.0; for f in Foe.list: if is_instance_valid(f) and f.alive(): left += f.hp / f.max_hp
			res.append({won = not h.dead and left == 0.0, t = t - cur.t0, hits = hurt_n, hp = h.hp / h.max_hp, drunk = drunk, left = left, taken = cur.taken / h.max_hp, moves = seen_mv.size(), sts = " ".join(cur.keys().filter(func(k): return k.begins_with("st_")).map(func(k): return "%s %d%%" % [k.substr(3), int(100.0 * cur[k] / maxf(0.1, t - cur.t0))]))}); ai = false; Keys.stick = Vector2.ZERO; Engine.time_scale = 1.0
			for f in Foe.list.duplicate(): if is_instance_valid(f): f.queue_free()
			G.hero = null; G.cam = null; h.queue_free(); cam.queue_free(); for c in Vfx.root.get_children(): c.queue_free()
			await get_tree().physics_frame; await get_tree().physics_frame; Foe.list.clear()
		var w := res.filter(func(q): return q.won).size(); var n_ := 0
		print("%-34s hero %2d foe %2d | won %d of %d | %s" % [p[0], lvl, flv, w, runs, "  ".join(res.map(func(q): return "%s %3.0f s, %d blows taken (%.1f lives), %d draughts%s" % ["won " if q.won else "LOST", q.t, q.hits, q.taken, q.drunk, "" if q.won else ", foe at %d%%" % int(q.left * 100)]))])
		if o2.has("me"): print("      last: blows landed %d; %s" % [cur.get("landed", 0), "  ".join(cur.keys().filter(func(k): return k.begins_with("me_")).map(func(k): return "%s %.0fs x%d" % [k.substr(3), cur[k], cur.get("n_" + k.substr(3), 0)]))])
		if o2.has("detail"): for q in res: print("      moves begun %d; foe spends its time: %s" % [q.moves, q.sts])
	print("DUELS"); get_tree().quit()

var said_t := 0.0
func _bot(dt: float) -> void:
	if t - said_t > 20.0: said_t = t; print("   .. %.0f s of play after %.0f s; hero %d%% %s; %s" % [t, Time.get_ticks_msec() * 0.001, int(G.hero.hp / G.hero.max_hp * 100), G.hero.st, "  ".join(Foe.list.map(func(f): return "%s %d%% %s" % [f.kind_id, int(f.hp / f.max_hp * 100), f.st] if is_instance_valid(f) else "-"))])
	bt -= dt; var h: Hero = G.hero; if h == null or not is_instance_valid(h) or h.dead: return
	var e: Actor = null; var bs := INF
	for f in Foe.list: if is_instance_valid(f) and f.alive() and f.st != "hidden" and h.dist(f) < bs: bs = h.dist(f); e = f
	if e == null: Keys.stick = Vector2.ZERO; return
	if h.hp < h.max_hp * 0.38 and int(G.s.potions.get("heal", 0)) > 0 and plan.get("sip", 0.0) < t: plan.sip = t + 2.0; drunk += 1; Keys.fake("heal")
	if o2.has("kite"): var w := h.flat_to(e.global_position); G.cam.yaw = lerp_angle(G.cam.yaw, atan2(-w.x, -w.z), 0.25); G.cam.pitch = -0.12
	var d := h.flat_to(e.global_position); var l := Basis(Vector3.UP, -G.cam.yaw) * d.normalized(); var rng: float = 2.0 + e.radius; Keys.stick = Vector2(l.x, l.z) if d.length() > rng else Vector2.ZERO
	if o2.has("kite"): var side := Vector2(-l.z, l.x) * (1.0 if fmod(t, 9.0) < 4.5 else -1.0); Keys.stick = (Vector2(-l.x, -l.z) + side * 0.6).limit_length(1.0) if d.length() < 9.0 else side * 0.5 if d.length() < 15.0 else Vector2(l.x, l.z); var hp2 := h.flat_to(Vector3.ZERO); if hp2.length() > 24.0: var b := Basis(Vector3.UP, -G.cam.yaw) * hp2.normalized(); Keys.stick = Vector2(b.x, b.z)
	for f in Foe.list: if is_instance_valid(f) and f.alive(): cur["st_" + f.st] = cur.get("st_" + f.st, 0.0) + dt
	if o2.has("me"): cur["me_" + h.st] = cur.get("me_" + h.st, 0.0) + dt; if h.st != cur.get("mst", ""): cur.mst = h.st; cur["n_" + h.st] = cur.get("n_" + h.st, 0) + 1
	if o2.has("trace"): for f in Foe.list: if is_instance_valid(f) and f.boss and f.st + f.mid != String(f.get_meta("was", "")): f.set_meta("was", f.st + f.mid); print("      %.2f %s %s hp %d%% poise %d; hero %s" % [t - cur.t0, f.st, f.mid, int(100 * f.hp / f.max_hp), int(f.poise), h.st])
	for f in Foe.list:
		if not is_instance_valid(f) or not f.alive() or f.st != "atk" or not f.mv.has("hs"): continue
		var id := "%d/%s/%.1f" % [f.get_instance_id(), str(f.mv.get("n0", f.mv.get("clip", f.mv.get("c", "")))), t - float(f.mv.t)]
		if not seen_mv.has(id): seen_mv[id] = randf() < skill
		if seen_mv[id] and f.mv.t > f.mv.hs - 0.17 and f.mv.t < f.mv.hs and h.dist(f) < 7.0: seen_mv[id] = false; Keys.stick = Vector2(-l.z, l.x) if randf() < 0.5 else Vector2(l.z, -l.x); Keys.fake("dodge"); bt = 0.3; return
	if h.st == "dodge": return
	if bt <= 0.0: bt = 0.2; if d.length() < 3.0 + e.radius or o2.has("kite"): Keys.fake("attack1")
	elif d.length() > 6.0 and randf() < 0.3: Keys.fake("attack2")
	if randf() < 0.012: Keys.fake("ab%d" % randi_range(1, 4))
	if h.toll >= 100.0: Keys.fake("reap")
