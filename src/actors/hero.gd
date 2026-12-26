class_name Hero
extends Actor
## Hollis Ashgrove. Movement, two weapons, dodge, guard and parry, abilities, the Reaping Hour.

const JOG := 5.7
const SPRINT := 8.9
const WALK := 1.7
signal landed_hit(t: Actor, hit: Dictionary)

var breath := 100.0
var max_breath := 100.0
var toll := 0.0
var cache := {}
var combo_n := 0
var combo_t := 0.0
var chain := 0
var chain_t := 0.0
var slot := "main"
var gear := {"main": {}, "off": {}}     # slot -> {item, fam, name, nodes, trails}
var mv := {}
var target: Actor
var lock: Actor
var sure_crit := 0
var riposte := 0.0
var hound_t := 4.0
var honed := 0
var last_el := ""
var inv := 0.0
var perfect := 0.0
var cds := {}
var reap_t := 0.0
var reap_len := 9.0
var scythe := {}
var shell := 0.0
var shell_top := 0.0
var haste := {}                          # name -> [seconds, amount]
var guard_t := 0.0
var guarding := false
var aim_w := 0.0
var charge := 0.0
var stepped := 0.0
var fall_from := 0.0
var wedged := 0.0; var hang_at := Vector3.ZERO
var safe_at := Vector3.ZERO     # the last bit of ground worth trusting, and the bit before that
var safe_next := Vector3.ZERO
var safe_t := 0.0
var use_thing = null
var fight_t := 0.0                       # seconds since anything hostile happened
var spell_n := 0
var dash_cd := 0.0
var blinks := 0
var speed := 0.0
var want := Vector3.ZERO
var sprint := false
var hold_t := 0.0
var regen_wait := 0.0
var slide_v := Vector3.ZERO
var unburied_cd := 0.0
var heal_over := 0.0
var lantern_on := false
var lantern: Node3D
var water := -INF
var busy_scene := false

func _init() -> void: team = 0; title = "Hollis"

func build() -> void:
	setup(0.34, 1.82, 2, 1 | 4 | 8); body = Body.create("hollis", {air = true}); body.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(body); body.fx.plant = true; dress(); refresh(); hp = max_hp if G.s.hp < 0.0 else clampf(G.s.hp, 1.0, max_hp); breath = max_breath if G.s.breath < 0.0 else minf(G.s.breath, max_breath); toll = G.s.toll; body.clip_event.connect(_clip_event); G.bus.stats.connect(refresh)

# ------------------------------------------------------------------ numbers
func uniq(u: String) -> bool:
	for s in G.s.worn: var it = G.s.worn[s]; if it and it.get("uniq", "") == u: return true
	return false
func set_five(n: String) -> bool: return Items.worn_set().get(n, 0) >= 5
func has_buff(b: String) -> bool: return G.s.buffs.get(b, 0.0) > 0.0
func stat(k: String) -> float: return cache.get(k, 0.0)

func refresh() -> void:
	var c := {}; var arm := 0.0
	for s in G.s.worn:
		var it = G.s.worn[s]; if not it: continue
		var b := Items.bonuses(it); for a in b: c[a] = c.get(a, 0.0) + b[a]
		arm += Items.arm(it)
	var sets := Items.worn_set(); for n in sets: var S: Dictionary = Items.SETS[n]; for q in [[2, S.two], [3, S.three]]: if sets[n] >= q[0]: c[q[1][0]] = c.get(q[1][0], 0.0) + q[1][1]
	if int(G.s.sanct.get("hall", 0)): for t in G.s.trophies: var B: Dictionary = Quests.TROPHY[t][1] if Quests.TROPHY.has(t) else {}; for a in B: c[a] = c.get(a, 0.0) + B[a]
	c["crit"] = 5.0 + c.get("crit", 0.0) + 3.0 * Skills.rank("keen") + (15.0 if has_buff("keen") else 0.0); c["toll"] = c.get("toll", 0.0) + (25.0 if Skills.calling("sexton") else 0.0) + 5.0 * G.s.sanct.get("chapel", 0); c["leech"] = c.get("leech", 0.0) + (8.0 if has_buff("leech") else 0.0); c["speed"] = c.get("speed", 0.0) + (15.0 if has_buff("swift") else 0.0); c["move"] = c.get("move", 0.0) + (15.0 if has_buff("swift") else 0.0); c["ward"] = c.get("ward", 0.0) + (50.0 if has_buff("ward") else 0.0); c["regen"] = c.get("regen", 0.0) + (1.5 if Skills.calling("magus", 3) else 0.0); c["critdmg"] = c.get("critdmg", 0.0) + (25.0 if Skills.calling("nightjar", 3) else 0.0); c["xp"] = c.get("xp", 0.0) + (15.0 if has_buff("scholar") else 0.0) + (5.0 if G.s.sanct.get("library", 0) else 0.0)
	c["armour_total"] = arm * (1.0 + c.get("armour", 0.0) / 100.0); var was := hp / max_hp; lvl = G.s.lvl; max_hp = (105.0 + 15.0 * (lvl - 1)) * (1.0 + 0.08 * Skills.rank("sturdy")) + c.get("hp", 0.0); max_breath = 100.0 + 12.0 * Skills.rank("deep") + c.get("breath", 0.0) + (20.0 if Skills.calling("magus", 3) else 0.0); cache = c; hp = clampf(was * max_hp, 0.0, max_hp) if hp > 0 else hp; breath = minf(breath, max_breath)

func power() -> float:
	if gear.main.is_empty(): return 8.0
	var it: Dictionary = gear[slot].get("item", {}); var f: String = gear[slot].get("fam", "sword"); var d := Items.dmg(it) if it else 10.0
	if reap_t > 0.0 or scythe.get("held", false): d = maxf(Items.dmg(G.s.worn.get("main", {})) if G.s.worn.get("main") else 10.0, Items.dmg(G.s.worn.get("off", {})) if G.s.worn.get("off") else 0.0) * 1.1
	d *= 1.0 + stat("dmg") / 100.0 + 0.06 * Skills.rank({"sword": "edge", "great": "edge", "sickle": "edge2", "bow": "edge2"}.get(f, "edge3"))
	if has_tmp("bellow"): d *= 1.0 + haste.bellow[1]
	return d

func has_tmp(k: String) -> bool: return haste.has(k)
func tmp(k: String, t: float, v: float) -> void: haste[k] = [t, v]
func quick() -> float: return 1.0 + stat("speed") / 100.0 + (haste.flurry[1] if haste.has("flurry") else 0.0) + (0.25 if Skills.rank("last") and hp < max_hp * 0.3 else 0.0) + (0.12 if haste.has("reaver") else 0.0)
func resist() -> float: var k := 60.0 * Items.power(lvl); var a := stat("armour_total"); return a / (a + k)
func fighting() -> bool: return fight_t < 6.0

func give_toll(n: float) -> void:
	if reap_t > 0.0 or not G.s.scythe: return
	var was := toll; toll = clampf(toll + n * (1.0 + stat("toll") / 100.0) * Arena.has("toll", 1.0), 0.0, 100.0)
	if was < 100.0 and toll >= 100.0: Snd.ui("toll_full"); G.bus.lesson.emit("reap")
func spend(n: float) -> bool:
	if has_buff("still"): return true
	if breath < n: Snd.ui("deny"); if G.ui: G.ui.no_breath(); return false
	breath -= n; regen_wait = 0.7; return true
func heal(n: float) -> void:
	if dead: return
	n *= 1.0 + stat("heal") / 100.0; hp = minf(max_hp, hp + n); if n > max_hp * 0.04: Vfx.puff("plus", global_position + Vector3(0, 1, 0), "heal"); if G.ui: G.ui.number(head(), n, "heal")

# ------------------------------------------------------------------ clothes and weapons
func dress() -> void:
	for s in ["head", "chest", "hands", "legs", "feet"]: body.wear(s, look_of(s, G.s.worn.get(s)))
	for s in ["main", "off"]: _arm(s, G.s.worn.get(s))
	if scythe.is_empty(): scythe = _make("scythe", "scythe"); scythe.held = false
	wield("main" if not gear.main.is_empty() else "off", true)

## Nothing worn still means his own shirt, trousers and boots; only the hat comes off.
static func look_of(s: String, it) -> String:
	if not it: return "" if s == "head" else "gravedigger"
	var m: String = Items.BASE[it.base][3]; return m if m != "" else "gravedigger"

func _make(n: String, fam: String) -> Dictionary:
	var g := {name = n, fam = fam, nodes = [], trails = []}; var two := fam in ["sickle", "ring"]; var T: Array = Arms.FAM[fam].tip
	for i in 2 if two else 1:
		var m := Arms.model(n); if m == null: m = Node3D.new()
		g.nodes.append(m); var H: Array = Arms.HUE[Arms.court(n)] if fam != "scythe" else ["fff4d0", "ffa83a"]; var t := Vfx.Trail.new(Color(H[1]), Color(H[0]), m, T[0], T[1]); add_child(t); g.trails.append(t)
	return g

func _arm(s: String, it) -> void:
	if gear[s].has("nodes"):
		for n in gear[s].nodes: n.queue_free()
		for t in gear[s].trails: t.queue_free()
	gear[s] = {}; if not it: return
	gear[s] = _make(Items.BASE[it.base][3], it.fam); gear[s].item = it

func _stow(g: Dictionary) -> void:
	var R: Array = Arms.REST.get(g.fam, []); var i := 0
	for n in g.nodes:
		if R.is_empty(): n.visible = false; continue
		if n.get_parent(): n.get_parent().remove_child(n)
		var b: String = R[0]; body.anchor(b).add_child(n); var rest := body.skel.get_bone_global_rest(body.bones[b]); var pos: Vector3 = R[1]; var rot: Vector3 = R[2]
		if i == 1: pos.x = -pos.x; rot.z = -rot.z
		n.transform = Transform3D(rest.basis.inverse(), Vector3.ZERO) * Transform3D(Basis.from_euler(rot * PI / 180.0), pos); n.visible = true; i += 1

func wield(s: String, force := false) -> void:
	if scythe.get("held", false) and not force: return
	if gear[s].is_empty(): return
	if slot == s and gear[s].get("held", false) and not force: return
	for q in ["main", "off"]: if not gear[q].is_empty() and (q != s): _stow(gear[q]); gear[q].held = false
	slot = s; var g: Dictionary = gear[s]; g.held = true; _grip(g); body.hand("r", "grip" if g.fam != "bow" else "relax"); body.hand("l", "grip" if g.fam in ["bow", "sickle", "ring", "great", "staff"] else "relax")

## In company the weapons go on his back; they come to hand again when the talking is over.
var eased := false
func stand_easy(on: bool) -> void:
	if eased == on or not is_inside_tree(): return
	eased = on
	if on:
		for q in ["main", "off"]: if not gear[q].is_empty(): _stow(gear[q]); gear[q].held = false
		body.hand("r", "relax"); body.hand("l", "relax")
	elif not gear[slot].is_empty(): wield(slot, true)

func _grip(g: Dictionary) -> void:
	if g.fam == "bow": body.hold_in("l", g.nodes[0])
	else: body.hold_in("r", g.nodes[0]); if g.nodes.size() > 1: body.hold_in("l", g.nodes[1])
	for n in g.nodes: n.visible = true

func take_scythe(on: bool) -> void:
	if scythe.held == on: return
	scythe.held = on
	if on:
		for q in ["main", "off"]: if not gear[q].is_empty(): _stow(gear[q]); gear[q].held = false
		_grip(scythe); body.hand("r", "grip"); body.hand("l", "grip"); Vfx.puff("motes", hand_at(), "soul")
	else: scythe.nodes[0].visible = false; wield(slot, true)

func hand_at(s := "r") -> Vector3: return body.bone_at("hand_" + s)
func fam() -> String: return "scythe" if scythe.held else gear[slot].get("fam", "sword") if not gear[slot].is_empty() else "sword"
func armed() -> bool: return scythe.held or not gear.main.is_empty() or not gear.off.is_empty()
func trails(on: bool) -> void: var g: Dictionary = scythe if scythe.held else gear[slot]; for t in g.get("trails", []): t.on = on

# ------------------------------------------------------------------ every frame
func _process(_dt: float) -> void:
	if body: show_facing()

func _physics_process(dt: float) -> void:
	if body == null: return
	st_t += dt; _timers(dt)
	if stop_t > 0.0: stop_t -= dt; body.speed_mul = 0.04; return
	body.speed_mul = 1.0
	if dead: move(Vector3.ZERO, dt); return
	tick_status(dt)
	if busy_scene: return
	_read(dt)
	match st:
		"idle", "move": _move(dt)
		"atk": _attack(dt)
		"aim": _aim(dt)
		"dodge": _dodge(dt)
		"air": _air(dt)
		"airatk": _airatk(dt)
		"guard": _guard(dt)
		"hurt", "down", "rise": _hurt(dt)
		"cast": _cast(dt)
		"use": move(Vector3.ZERO, dt); body.move_blend(Vector2.ZERO)
		"swim": _swim(dt)
		"hold": move(slide_v, dt)
	_ground_fx(dt); _footing(dt)

## Remember where the ground was firm; a very long drop brings us back there instead of ending the tale.
func _footing(dt: float) -> void:
	if safe_at == Vector3.ZERO or global_position.distance_to(safe_at) > 400.0: safe_at = global_position; safe_next = global_position
	var pit: float = G.region.data.get("pit", -9999.0) if G.region else -9999.0   # nobody climbs out of the great gorge
	if global_position.y < pit and safe_at.y > pit and G.main: G.main.fell_off()
	if st == "air" and not is_on_floor() and global_position.distance_to(hang_at) < 0.9: wedged += dt
	else: wedged = 0.0; hang_at = global_position
	if wedged > 1.0 and G.main: wedged = 0.0; G.main.fell_off(false)   # hanging between two rocks with nothing under his boots
	if st in ["idle", "move"] and is_on_floor() and get_floor_normal().y > 0.8:
		safe_t += dt; if safe_t > 0.8: safe_t = 0.0; safe_at = safe_next; safe_next = global_position
	elif st in ["air", "airatk"] and velocity.y < -14.0 and global_position.y < safe_at.y - 26.0 and G.main: G.main.fell_off()

func _timers(dt: float) -> void:
	inv = maxf(0.0, inv - dt); perfect = maxf(0.0, perfect - dt); riposte = maxf(0.0, riposte - dt); hound_t -= dt; dash_cd = maxf(0.0, dash_cd - dt); fight_t += dt; unburied_cd = maxf(0.0, unburied_cd - dt); G.s.time += dt; chain_t -= dt; if chain_t <= 0.0: chain = 0
	combo_t -= dt; if combo_t <= 0.0: combo_n = 0
	for k in cds.keys(): cds[k] -= dt; if cds[k] <= 0.0: cds.erase(k); Snd.ui("ready", -10.0)
	for k in haste.keys(): haste[k][0] -= dt; if haste[k][0] <= 0.0: haste.erase(k)
	for k in G.s.buffs.keys(): G.s.buffs[k] -= dt; if G.s.buffs[k] <= 0.0: G.s.buffs.erase(k); refresh()
	regen_wait -= dt; if regen_wait <= 0.0: breath = minf(max_breath, breath + dt * Arena.has("breath", 1.0) * (7.0 * (1.0 + 0.1 * Skills.rank("flow")) + stat("regen")) * (1.0 if fighting() else 3.0) * (0.35 if guarding else 1.0))
	if not fighting() and hp < max_hp: hp = minf(max_hp, hp + dt * max_hp * 0.012)
	if heal_over > 0.0: heal_over -= dt; hp = minf(max_hp, hp + dt * max_hp * 0.02)
	if shell > 0.0 and not has_tmp("shell"): break_shell()
	if reap_t > 0.0: reap_t -= dt; toll = maxf(0.0, 100.0 * reap_t / reap_len); if reap_t <= 0.0: end_reap()

func _read(dt: float) -> void:
	var m := Keys.move(); var b := Basis(Vector3.UP, G.cam.yaw if G.cam else 0.0); want = b * Vector3(m.x, 0, m.y); if Keys.down("dodge") and m.length() > 0.3: hold_t += dt
	else: hold_t = 0.0
	sprint = hold_t > 0.26 and st in ["idle", "move", "air"]
	if st in ["hurt", "down", "rise", "use", "hold"]: return
	if Keys.tap("lock", 0.1): toggle_lock()
	if Keys.tap("swap", 0.1): next_lock()
	if lock and (not is_instance_valid(lock) or not lock.alive() or dist(lock) > 30.0): lock = null; if fighting(): toggle_lock()
	if Keys.tap("reap", 0.3): start_reap()
	for i in 4: if Keys.peek("ab%d" % (i + 1), 0.3) and _free(): Keys.tap("ab%d" % (i + 1), 0.4); use_ability(i); return
	if Keys.tap("heal", 0.15): drink("heal")
	if Keys.tap("breath", 0.15): drink("breath")
	if Keys.tap("lantern", 0.15): toggle_lantern()
	if Keys.tap("sight", 0.15): gravesight()

func _free() -> bool: return st in ["idle", "move", "guard", "aim", "air"] or (st == "atk" and mv.t >= minf(mv.cancel, 0.12)) or (st == "airatk") or (st == "dodge" and st_t > 0.22)

# ------------------------------------------------------------------ walking
func _move(dt: float) -> void:
	if not is_on_floor() and velocity.y < -3.0: _fall(); return
	water = G.region.water_at(global_position.x, global_position.z) if G.region and G.region.has_method("water_at") and Engine.get_physics_frames() % 6 == 0 else water
	if water - global_position.y > 1.25: go("swim"); body.play("swim_idle", {hold = true, blend = 0.3}); trails(false); return
	if _start_fight(): return
	if Keys.peek("jump", 0.15) and is_on_floor() and not (use_thing and Keys.pad): Keys.tap("jump"); jump(); return
	if Keys.peek("dodge", 0.18): Keys.tap("dodge"); dodge(); return
	if Keys.down("guard") and armed(): start_guard(); return
	if Keys.peek("use", 0.2) and use_thing and is_instance_valid(use_thing): Keys.tap("use"); use_thing.use(self); return
	var top := (SPRINT if sprint else WALK if Keys.down("walk") else JOG) * (1.0 + stat("move") / 100.0) * slowed(); if G.dir and G.dir.slow_walk: top = minf(top, WALK * 1.1)
	if sprint and fighting():
		if breath <= 1.0: top = JOG
		else: breath = maxf(0.0, breath - dt * 5.0); regen_wait = 0.4
	var goal := want * top; var f := want.length(); speed = lerpf(speed, goal.length(), 1.0 - exp(-dt * (9.0 if f > 0.05 else 12.0)))
	var strafe := lock != null and not sprint
	if f > 0.05: turn(yaw_of(flat_to(lock.global_position)) if strafe else yaw_of(want), 13.0 if not sprint else 7.5, dt)
	elif strafe: turn(yaw_of(flat_to(lock.global_position)), 10.0, dt)
	var v := goal.normalized() * speed if strafe and f > 0.05 else dir() * speed; if f <= 0.05: v = dir() * speed if not strafe else velocity * 0.7
	move(v, dt); var l := Basis(Vector3.UP, -facing) * Vector3(velocity.x, 0, velocity.z); body.move_blend(Vector2(clampf(l.x, -4.6, 4.6) if strafe else 0.0, l.z)); body.fx.lean = body.fx.lean.lerp(Vector2(clampf(angle_difference(facing, yaw_of(want)) if f > 0.05 else 0.0, -0.5, 0.5) * speed * 0.03, 0.05 if sprint else 0.0), 1.0 - exp(-dt * 6.0))
	var rest := fam() + "_idle"; if fighting() and armed() and speed < 0.35: if body.cur != rest and not body.busy(): body.play(rest, {hold = true, blend = 0.3})
	if (speed >= 0.35 or not fighting()) and body.cur.ends_with("_idle") and body.cur != "swim_idle": body.stop(0.18)
	if st == "idle" and f > 0.05: st = "move"

func _start_fight() -> bool:
	if not armed(): return false
	var a := "main" if Keys.peek("attack1", 0.32) else "off" if Keys.peek("attack2", 0.32) else ""; if a == "": return false
	if not scythe.held and gear[a].is_empty(): a = "off" if a == "main" else "main"
	Keys.tap("attack1", 0.4); Keys.tap("attack2", 0.4); swing(a); return true

func _ground_fx(dt: float) -> void:
	if not is_on_floor() or st == "swim": return
	stepped += Vector2(velocity.x, velocity.z).length() * dt; var stride := 1.35 if speed > 7.0 else 1.15 if speed > 3.0 else 0.72
	if stepped > stride and st in ["move", "idle", "guard"]: stepped = 0.0; var c := surface(); Snd.at("step_" + c, global_position, -9.0 if speed > 3.0 else -16.0, 0.1); if speed > 4.0: Vfx.step(global_position)

func surface() -> String:
	if G.region == null or not G.region is Region: return "stone"
	if water > global_position.y - 0.05: return "water"
	var g := G.region as Region; if g.data.has("indoor"): return "dirt" if g.id in ["hollow_oak", "cradle"] else "stone"
	if global_position.y > g.h(global_position.x, global_position.z) + 0.35: return "wood" if g.id == "stillwater" else "stone"
	var c := g.cover_at(global_position.x, global_position.z); if c.r > 1.4: return "stone"
	return {"waiting": "snow", "glassnoon": "sand", "stillwater": "sand"}.get(g.data.get("ground", ""), "grass" if c.r < 0.35 else "dirt")

# ------------------------------------------------------------------ jumping and falling
func jump(v := 8.3) -> void:
	go("air"); velocity.y = v; fall_from = global_position.y; body.stop(0.1); body.air_to = 1.0; position.y += 0.05; Snd.at("jump", global_position, -10.0); floor_snap_length = 0.0; Vfx.step(global_position)
func _fall() -> void: go("air"); fall_from = global_position.y; body.stop(0.1); body.air_to = 1.0
func _air(dt: float) -> void:
	var v := Vector3(velocity.x, 0, velocity.z).move_toward(want * JOG * 1.15, dt * 14.0); velocity.y -= 0.0; if want.length() > 0.1: turn(yaw_of(want), 6.0, dt)
	fall_from = maxf(fall_from, global_position.y); move(v, dt)
	if Keys.peek("attack1", 0.25) or Keys.peek("attack2", 0.25):
		if armed(): var a := "main" if Keys.peek("attack1", 0.25) else "off"; Keys.tap("attack1", 0.3); Keys.tap("attack2", 0.3); air_swing(a); return
	if Keys.peek("dodge", 0.15) and dash_cd <= 0.0: Keys.tap("dodge"); dodge(); return
	if is_on_floor() and velocity.y <= 0.0: _land()

func _land() -> void:
	floor_snap_length = 0.45; body.air_to = 0.0; var h := fall_from - global_position.y; Snd.at("land", global_position, -8.0 + minf(h, 6.0)); Vfx.dust(global_position, 0.5 + minf(h * 0.1, 0.8))
	if h > 9.0: suffer((h - 9.0) * max_hp * 0.05, "fall", null); if dead: return
	go("move"); speed = Vector2(velocity.x, velocity.z).length()

func _swim(dt: float) -> void:
	water = G.region.water_at(global_position.x, global_position.z); var deep := water - global_position.y
	if deep < 1.05 and is_on_floor(): body.stop(0.25); go("move"); return
	velocity.y = 0.0; var v := want * 3.2; if want.length() > 0.1: turn(yaw_of(want), 5.0, dt)
	velocity = Vector3(v.x, clampf((water - 1.28 - global_position.y) * 4.0, -3.0, 3.0), v.z); move_and_slide(); var c := "swim" if want.length() > 0.1 else "swim_idle"; if body.cur != c: body.play(c, {hold = true, blend = 0.35})
	if water == -INF: go("move"); body.stop(0.2)

# ------------------------------------------------------------------ choosing who to hit
func seek(reach: float, half := 1.3, d := Vector3.ZERO) -> Actor:
	if lock and lock.alive() and dist(lock) < reach + 8.0: return lock
	return _nearest(reach, half, d if d != Vector3.ZERO else want if want.length() > 0.2 else dir(), 1.4)

## What a shot goes for: first whoever the player looks at, then whoever the feet point at.
func spy(reach: float) -> Actor:
	if lock and lock.alive() and dist(lock) < reach + 8.0: return lock
	var a := _nearest(reach, 0.75, look(), 3.5); return a if a else seek(reach, 0.9)
func look() -> Vector3: var f: Vector3 = -G.cam.global_basis.z if G.cam else dir(); f.y = 0.0; return f.normalized() if f.length() > 0.05 else dir()

func _nearest(reach: float, half: float, d: Vector3, bend: float) -> Actor:
	var best: Actor = null; var bs := INF
	for a in Actor.all:
		if not a.alive() or not hostile(a) or a.st == "hidden": continue
		var to := flat_to(a.global_position); var l := to.length() - a.radius; if l > reach: continue
		var w := absf(d.angle_to(to)) if to.length() > 0.3 else 0.0; if w > half: continue
		var s := maxf(l, 0.5) * (1.0 + w * bend); if s < bs: bs = s; best = a
	return best

func toggle_lock() -> void:
	if lock: lock = null; return
	var best: Actor = null; var bs := INF; var f = -G.cam.global_basis.z; f.y = 0
	for a in Actor.all:
		if not a.alive() or not hostile(a) or a.st == "hidden" or dist(a) > 26.0: continue
		var w := absf(f.angle_to(flat_to(a.global_position))); var s := dist(a) * (1.0 + w * 2.5); if w < 1.4 and s < bs: bs = s; best = a
	lock = best; if lock: Snd.ui("lock")
func next_lock() -> void:
	var L := Actor.all.filter(func(a): return a.alive() and hostile(a) and a.st != "hidden" and dist(a) < 26.0); if L.is_empty(): lock = null; return
	L.sort_custom(func(a, b): return _side(a) < _side(b)); lock = L[(L.find(lock) + 1) % L.size()]; Snd.ui("lock")
func _side(a: Actor) -> float: return G.cam.global_basis.x.dot(flat_to(a.global_position).normalized())

# ------------------------------------------------------------------ swinging
func swing(s: String, forced := "") -> void:
	if not scythe.held: wield(s)
	var f := fam(); var F: Dictionary = Arms.FAM[f]; var after_dodge := st == "dodge" or perfect > 0.0; var i := chain % (F.chain as Array).size(); var clip: String = F.chain[i]; var mul: float = F.mul[i]; var po: float = F.poise[i]; var kind := "chain"
	if forced == "hold": clip = F.hold; mul = F.hmul; po = 50.0; kind = "hold"
	elif after_dodge: clip = F.dash; mul = F.dmul; po = 24.0; kind = "dash"
	if f == "bow" and kind == "hold": start_aim(); return
	begin(clip, {fam = f, mul = mul, poise = po, kind = kind, last = i == F.chain.size() - 1 or kind != "chain", press = "attack1" if s == "main" else "attack2", slot = s}); chain = 0 if kind == "hold" else chain + 1; chain_t = 1.4

func begin(clip: String, o: Dictionary) -> void:
	var ev: Dictionary = body.clips[clip].get("ev", {}); var spd: float = quick() * o.get("speed", 1.0) * (1.12 if o.fam in ["great"] else 1.06); var F: Dictionary = Arms.FAM[o.fam]; go("atk"); trails(false)
	mv = o.merged({clip = clip, t = 0.0, spd = spd, hit = ev.get("hit", []), cancel = ev.get("cancel", 0.5), multi = ev.get("multi", 1), passes = 0, struck = {}, len = body.length(clip), reach = F.reach, arc = F.arc, ev = ev, fired = {}, heavy = o.mul >= 1.5}); body.play(clip, {speed = spd, blend = 0.07})
	var melee: bool = o.fam in Arms.MELEE; target = seek(F.reach + 3.4, 1.35) if melee else spy(F.reach); if melee and target == null and want.length() < 0.2: target = _nearest(F.reach + 2.0, PI, look(), 0.6)
	mv.reach_in = 0.0; var hs: float = mv.hit[0] if mv.hit.size() else 0.25
	if target:
		mv.yaw = yaw_of(flat_to(target.global_position)); if melee: var g = dist(target) - target.radius - F.reach * 0.66 - (body.advance_at(clip, hs)); mv.reach_in = clampf(g, -0.4, 3.2) / maxf(hs, 0.1)
	elif not melee: mv.yaw = yaw_of(look())
	elif want.length() > 0.2: mv.yaw = yaw_of(want)
	else: mv.yaw = facing
	Snd.at("grunt" if mv.heavy else "effort", head(), -7.0 if mv.heavy else -13.0, 0.08) if randf() < (0.9 if mv.heavy else 0.35) else null

func _attack(dt: float) -> void:
	var t0: float = mv.t; mv.t += dt * mv.spd; var t: float = mv.t; var hs: float = mv.hit[0] if mv.hit.size() else mv.ev.get("shoot", mv.ev.get("cast", 0.3))
	if t < hs + 0.02: if target and target.alive(): mv.yaw = yaw_of(flat_to(target.global_position))
	if t < hs + 0.02: turn(mv.yaw, 20.0, dt)
	var v := dir() * (body.advance_at(mv.clip, t) - body.advance_at(mv.clip, t0)) / dt; if t < hs: v += dir() * mv.reach_in * mv.spd
	if target and target.alive() and dist(target) < target.radius + radius + 0.25: v = Vector3.ZERO
	move(v, dt); body.move_blend(Vector2.ZERO)
	# press and hold turns into the charged move
	if mv.kind in ["chain"] and not mv.has("held") and Keys.down(mv.press):
		mv.hold = mv.get("hold", 0.0) + dt; if mv.hold > 0.23: mv.held = true; swing(mv.slot, "hold"); return
	else: mv.held = true
	for e in ["whoosh", "slam", "shoot", "cast"]: if mv.ev.has(e) and not mv.fired.has(e) and t >= mv.ev[e]: mv.fired[e] = true; _moment(e)
	if mv.hit.size():
		var a: float = mv.hit[0]; var b: float = mv.hit[1]; if t >= a - 0.05 and t < b + 0.05: trails(true)
		elif t > b + 0.05: trails(false)
		if t >= a and t0 <= b and mv.fam != "bow":
			var n: int = mv.multi; var pass_ := clampi(int((t - a) / maxf((b - a) / n, 0.01)), 0, n - 1); if pass_ != mv.passes: mv.passes = pass_; mv.struck.clear()
			sweep()
	if t >= mv.cancel:
		if _start_fight(): return
		if Keys.down("guard"): start_guard(); return
		if want.length() > 0.3 and t > mv.cancel + 0.10: trails(false); body.stop(0.18); go("move"); speed = 2.5; return
	if Keys.peek("dodge", 0.2) and (t < hs - 0.06 or t > (mv.hit[1] if mv.hit.size() else hs)): Keys.tap("dodge", 0.25); dodge(); return
	if Keys.peek("jump", 0.2) and t >= minf(mv.cancel, hs + 0.2): Keys.tap("jump", 0.25); trails(false); jump(9.4 if mv.clip == "sword_launch" else 8.3); return
	if t >= mv.len - 0.1: trails(false); go("move"); speed = 0.0

func sweep() -> void:
	var melee: bool = mv.fam in Arms.MELEE; var reach: float = mv.reach if melee else 1.7; var F: Dictionary = Arms.FAM[mv.fam]
	for a in Actor.in_cone(self, reach + radius, mv.arc if mv.clip not in ["great_spin", "sickle_hold"] else PI):
		if mv.struck.has(a): continue
		mv.struck[a] = true; var d := flat_to(a.global_position).normalized(); if d == Vector3.ZERO: d = dir()
		var at := a.chest().lerp(chest() + dir() * 0.8, 0.35); at.y = clampf(at.y, a.global_position.y + 0.3, a.global_position.y + a.tall); var side := d.cross(Vector3.UP) * (1.0 if int(chain) % 2 else -1.0)
		var o := {mul = mv.mul if melee else mv.mul * 0.5, poise = mv.poise, push = d * (5.5 if mv.heavy else 2.2) + side * 1.2, heavy = mv.heavy, weapon = true, at = at, fam = mv.fam, stop = F.stop * (1.7 if mv.heavy else 1.0), launch = 0.0, dir = (d + side * 0.8).normalized()}
		if mv.clip == "sword_launch": o.launch = F.lift; o.push = d * 0.8
		elif mv.get("last", false) and mv.fam != "sickle": o.launch = 3.2 if mv.heavy else 0.0
		if reap_t > 0.0: o.kind = "soul"
		Hits.strike(self, a, o)

func _moment(e: String) -> void:
	match e:
		"whoosh": Snd.at("swing_" + ("great" if mv.fam in ["great", "scythe"] else "light"), chest(), -8.0, 0.12)
		"slam":
			var p := global_position + dir() * 1.5; Vfx.shock(p, 2.2 if not mv.heavy else 3.0); G.cam.shake(0.35); Snd.at("slam", p, -4.0)
			if mv.kind == "hold" or mv.last:
				if Skills.rank("quake") or Skills.calling("warden", 2): var k := 0.4 * Skills.rank("quake") + (0.5 if Skills.calling("warden", 2) else 0.0); for a in Actor.near(p, 3.6, 0): Hits.strike(self, a, {mul = k, poise = 18, push = flat_to(a.global_position).normalized() * 3.0, at = a.chest()})
				if uniq("undertow"): for a in Actor.near(p, 7.0, 0): a.push = -flat_to(a.global_position).normalized() * 9.0
				if uniq("ninth_spade"): for a in Actor.near(p, 3.4, 0): a.afflict("held", 1.0, 1.2); a.afflict("afraid", 1.0, 2.5)
		"shoot":
			if mv.fam == "bow": shoot_bow(mv.mul, 3 if mv.clip == "bow_3" else 1)
			elif mv.fam == "ring": throw_ring(mv.mul, 2 if mv.last else 1)
		"cast":
			if mv.fam == "staff":
				if mv.clip == "staff_hold": staff_burst()
				else: staff_orb(mv.mul, 3 if mv.clip == "staff_3" else 1)
			elif mv.fam == "ring": ring_storm()

## Called by the rules after any of our blows lands.
func landed(t: Actor, hit: Dictionary, o: Dictionary) -> void:
	fight_t = 0.0; combo_n += 1; combo_t = 2.6; if combo_n > G.s.stat.best: G.s.stat.best = combo_n
	if sure_crit > 0: sure_crit -= 1
	if hound_t <= 0.0 and uniq("dog_collar"): hound_t = 45.0 if randf() < 0.6 else 12.0; if hound_t > 40.0: G.main.hound()
	var L: float = stat("leech"); if L > 0.0: hp = minf(max_hp, hp + hit.dmg * L / 100.0)
	if o.get("weapon", false):
		give_toll(1.4 if not hit.heavy else 2.6); breath = minf(max_breath, breath + Skills.rank("siphon") * 1.0 + 0.5)
		if Skills.calling("spellblade", 2): for k in cds: cds[k] -= 0.25
		var s: float = o.get("stop", 0.04) * (1.5 if hit.crit else 1.0) * G.opt.hitstop; pause(s); t.pause(s * 1.15); G.cam.shake(0.10 if not hit.heavy else 0.32); G.cam.kick(o.get("dir", dir()), 0.6 if not hit.heavy else 1.6)
	if hit.crit:
		if Skills.rank("flurry"): tmp("flurry", 4.0, minf((haste.flurry[1] if haste.has("flurry") else 0.0) + 0.04 * Skills.rank("flurry"), 0.12 * Skills.rank("flurry")))
		if Skills.calling("nightjar"): dash_cd = 0.0; breath = minf(max_breath, breath + 4.0)
	if t.has("bleed") and Skills.calling("reaver"): heal(hit.dmg * 0.04); if Skills.calling("reaver", 3): tmp("reaver", 1.0, 0.12)
	landed_hit.emit(t, hit)

# ------------------------------------------------------------------ bow, staff and rings
func aim_dir(from: Vector3, reach := 30.0) -> Vector3:
	if st == "aim" or aim_w > 0.5: return (G.cam.aim_point() - from).normalized()
	var a := target if target and target.alive() else spy(reach); if a: return (a.chest() - from).normalized()
	return dir()

func shoot_bow(mul: float, n := 1, pierce := false) -> void:
	var from := hand_at("l") + dir() * 0.3; var d := aim_dir(from); var gold: bool = reap_t > 0.0; Snd.at("bow", from, -5.0, 0.08)
	for i in n: var q := d.rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.10); Bolt.fire(self, from, q * (46.0 if not pierce else 62.0), {look = "arrow", mul = mul, poise = 9.0 if not pierce else 34.0, pierce = pierce, weapon = true, grav = 3.0 if not pierce else 1.0, seek = target if not pierce and target else null, turn = 2.5, hue = Arms.hue(gear[slot].get("name", "")), retry = uniq("love_letter"), heavy = pierce, gold = gold})
func start_aim() -> void: go("aim"); charge = 0.0; body.play("bow_draw", {speed = 1.3 * quick(), hold = true, blend = 0.12}); Snd.at("draw", chest(), -8.0); chain = 0
func _aim(dt: float) -> void:
	charge += dt * quick(); aim_w = move_toward(aim_w, 1.0, dt * 5.0); if charge > 0.40 and body.cur != "bow_hold": body.play("bow_hold", {hold = true, blend = 0.15})
	turn(G.cam.yaw + PI, 16.0, dt); body.fx.aim = G.cam.pitch * -1.0; body.fx.aim_w = lerpf(body.fx.aim_w, 1.0, 1.0 - exp(-dt * 10.0)); var v := want * 2.6; move(v, dt)
	if Keys.peek("dodge", 0.15): Keys.tap("dodge"); aim_w = 0.0; body.fx.aim_w = 0.0; dodge(); return
	if not Keys.down("attack1" if slot == "main" else "attack2") and charge > 0.34:
		var k := clampf(charge / 1.0, 0.35, 1.0); shoot_bow(Arms.FAM.bow.hmul * k, 1, k > 0.75); begin("bow_release", {fam = "bow", mul = 1.0, poise = 0.0, kind = "release", last = true, press = "", slot = slot}); mv.fired["shoot"] = true; G.cam.shake(0.15 * k); var tw := create_tween(); tw.tween_method(func(x): aim_w = x; body.fx.aim_w = x, 1.0, 0.0, 0.35)

func staff_orb(mul: float, n := 1) -> void:
	var from: Vector3 = gear[slot].nodes[0].global_transform * Vector3(0, 0.95, 0) if not scythe.held else hand_at(); var d := aim_dir(from, 18.0); var c := Arms.court(gear[slot].get("name", "")); var k: String = {"winter": "ice", "noon": "sun", "bloom": "rot", "dusk": "shade", "gilded": "gold"}.get(c, "fire"); Snd.at("orb", from, -7.0, 0.1)
	for i in n: Bolt.fire(self, from, d.rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.35) * 21.0, {look = "orb", kind = k, mul = mul / (1.0 + 0.35 * (n - 1)), poise = 12.0, weapon = true, seek = target if target else seek(18.0, 1.0), turn = 5.0, path = "", blast = 1.4 if n > 1 else 0.0, life = 1.4})
func staff_burst() -> void: var p := global_position + dir() * 0.6; var c := Arms.court(gear[slot].get("name", "")); Hazards.burst(p, 4.2, mv.mul, {"winter": "ice", "noon": "sun", "bloom": "rot", "dusk": "shade"}.get(c, "fire"), self, {weapon = true, poise = 44.0, launch = 5.0}); G.cam.shake(0.5)

func throw_ring(mul: float, n := 1) -> void:
	var c := Arms.hue(gear[slot].get("name", "")); Snd.at("ring_throw", chest(), -7.0, 0.1)
	for i in n: var from := hand_at("r" if i == 0 else "l"); var d := aim_dir(from, 16.0); Bolt.fire(self, from, d.rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.5) * 24.0, {look = "ring", model = gear[slot].name, mul = mul, poise = 9.0, pierce = true, weapon = true, back = true, life = 0.55, hue = c, seek = target, turn = 3.0, spin = 26.0})
func ring_storm() -> void:
	Snd.at("ring_storm", chest(), -4.0); for i in 4: Bolt.fire(self, chest(), Vector3.ZERO, {look = "ring", model = gear[slot].name, mul = Arms.FAM.ring.hmul, poise = 8.0, pierce = true, weapon = true, orbit = [2.6, i * TAU / 4.0, 7.0], life = 3.2, rehit = 0.45, hue = Arms.hue(gear[slot].get("name", "")), spin = 26.0})

# ------------------------------------------------------------------ in the air
func air_swing(s: String) -> void:
	if not scythe.held: wield(s)
	var f := fam(); target = seek(5.5, 1.6); var down = Keys.down("attack1" if s == "main" else "attack2") and st == "airatk" and mv.get("n", 0) >= 2
	if f in ["bow", "staff", "ring"]: _air_move("air_%d" % (1 + chain % 3), s, 0.9); return
	if down or f == "great" or f == "scythe": _air_move("air_slam", s, 2.0)
	else: _air_move("air_%d" % (1 + chain % 3), s, 0.95)
func _air_move(clip: String, s: String, mul: float) -> void:
	var n: int = mv.get("n", 0) + 1 if st == "airatk" else 1; var ev: Dictionary = body.clips[clip].ev; go("airatk"); mv = {clip = clip, t = 0.0, spd = quick() * 1.1, hit = ev.hit, cancel = ev.cancel, struck = {}, mul = mul, slot = s, n = n, fam = fam(), press = "attack1" if s == "main" else "attack2", heavy = clip == "air_slam", fired = {}, multi = 1, passes = 0, reach = 2.1, arc = 1.6, poise = 14.0, last = false, kind = "air", len = body.length(clip), ev = ev}
	body.play(clip, {speed = mv.spd, blend = 0.05}); body.air_to = 1.0; chain += 1; chain_t = 1.0; if clip != "air_slam": velocity.y = maxf(velocity.y, 1.6 if n < 7 else -2.0)
	if target: face(target.global_position); var d := flat_to(target.global_position); mv.pull = d.normalized() * clampf(d.length() - target.radius - 1.0, 0.0, 3.0) / 0.14
	Snd.at("swing_light", chest(), -8.0, 0.15)
func _airatk(dt: float) -> void:
	var t0: float = mv.t; mv.t += dt * mv.spd; var t: float = mv.t; var v := Vector3(velocity.x, 0, velocity.z) * 0.86; if t < 0.14 and mv.has("pull"): v = mv.pull
	if mv.clip == "air_slam":
		if t > 0.24 and velocity.y > -24.0: velocity.y = -24.0
		if t <= 0.24: velocity.y = 1.5
		if is_on_floor() and t > 0.24:
			body.air_to = 0.0; floor_snap_length = 0.45; trails(false); var p := global_position; Vfx.shock(p, 3.0); Snd.at("slam", p, -2.0); G.cam.shake(0.55); for a in Actor.near(p, 3.2, 0): Hits.strike(self, a, {mul = mv.mul, poise = 40.0, push = flat_to(a.global_position).normalized() * 5.0, launch = 4.0, heavy = true, weapon = true, stop = 0.07})
			go("atk"); mv.kind = "slam"; mv.hit = []; mv.t = 0.45; mv.cancel = 0.62; mv.reach_in = 0.0; mv.yaw = facing; mv.held = true; return
	else: velocity.y = maxf(velocity.y - 0.0, velocity.y); if velocity.y < 0.0: velocity.y += GRAV * dt * 0.72
	move(v, dt); if t >= mv.hit[0] and t0 <= mv.hit[1]:
		trails(true)
		if mv.fam in ["bow", "staff", "ring"]: if not mv.fired.has("s"): mv.fired["s"] = true; [func(): shoot_bow(0.8), func(): staff_orb(0.8), func(): throw_ring(0.7)][["bow", "staff", "ring"].find(mv.fam)].call()
		for a in Actor.in_cone(self, mv.reach + 0.4, mv.arc, 3.4):
			if mv.struck.has(a) or absf(a.global_position.y - global_position.y) > 2.6: continue
			mv.struck[a] = true; var up := not a.is_on_floor(); Hits.strike(self, a, {mul = mv.mul, poise = 12.0, push = dir() * 1.0, launch = (3.4 if up else 0.0) if mv.clip != "air_slam" else -14.0, weapon = true, stop = 0.05, at = a.chest(), dir = dir()}); if up and mv.clip != "air_slam": velocity.y = 2.6
	elif t > mv.hit[1]: trails(false)
	if t > mv.cancel and (Keys.peek("attack1", 0.25) or Keys.peek("attack2", 0.25)) and mv.clip != "air_slam": var s := "main" if Keys.peek("attack1", 0.25) else "off"; Keys.tap("attack1", 0.3); Keys.tap("attack2", 0.3); air_swing(s); return
	if Keys.peek("dodge", 0.15) and dash_cd <= 0.0: Keys.tap("dodge"); trails(false); dodge(); return
	if t >= mv.len - 0.06 and mv.clip != "air_slam": trails(false); fall_from = global_position.y; go("air")
	if is_on_floor() and velocity.y <= 0.0 and mv.clip != "air_slam" and t > 0.1: trails(false); body.stop(0.1); _land()

# ------------------------------------------------------------------ dodge
func dodge() -> void:
	var free := Skills.rank("last") > 0 and hp < max_hp * 0.3; var cost := 9.0 * (1.0 - 0.15 * Skills.rank("light")); if not free and breath < cost * 0.4: Snd.ui("deny"); return
	if not free: breath = maxf(0.0, breath - cost); regen_wait = 0.5
	trails(false); aim_w = 0.0; body.fx.aim_w = 0.0; body.stop_upper(); var d := want if want.length() > 0.2 else -dir(); var back := want.length() <= 0.2; var blink := Skills.calling("shadowmage") and fighting(); var rel := wrapf(yaw_of(d) - facing, -PI, PI); go("dodge"); inv = 0.34; dash_cd = 0.10; stepped = 0.0
	mv = {d = d.normalized(), v = 12.5 if not back else 10.0, blink = blink}; floor_snap_length = 0.45; body.air_to = 0.0
	if lock == null and not back: facing = yaw_of(d); body.play("roll", {speed = 2.5, blend = 0.06}); mv.len = 0.46
	else: body.play("dodge_f" if absf(rel) < 0.8 else "dodge_b" if absf(rel) > 2.3 else "dodge_l" if rel > 0.0 else "dodge_r", {speed = 0.95, blend = 0.05}); mv.len = 0.38
	Snd.at("dodge", global_position, -8.0, 0.1); Vfx.dust(global_position, 0.6)
	if blink: Vfx.puff("smoke", chest(), "shade", {k = 0.7}); Vfx.puff("motes", chest(), "shade"); body.fx_set("seen", 0.12); if Skills.calling("shadowmage", 2): Hazards.later(0.7, func(): Hazards.burst(global_position - mv.get("d", dir()) * 3.0, 2.6, 1.2, "shade", self))
	if uniq("moth_dust"): Hazards.zone(global_position, 2.2, 3.0, "moth", self)
func _dodge(dt: float) -> void:
	var u: float = st_t / mv.len; move(mv.d * mv.v * (1.0 - u * 0.75) * (1.0 if u < 1.0 else 0.0), dt); if mv.blink and u > 0.5: body.fx_set("seen", 1.0)
	if u > 0.55 and _start_fight(): body.fx_set("seen", 1.0); return
	if u > 0.62 and Keys.peek("dodge", 0.15): Keys.tap("dodge"); dodge(); return
	if u >= 1.0: body.fx_set("seen", 1.0); go("move"); body.stop(0.16); speed = 4.5 if want.length() > 0.2 else 0.0
	if not is_on_floor() and u >= 1.0: _fall()

func perfect_dodge(src: Actor) -> void:
	if perfect > 0.0: return
	perfect = 1.2; inv = maxf(inv, 0.5); give_toll(10.0); fight_t = 0.0; Snd.ui("perfect"); G.main.slow(0.30, 0.55 + (0.5 if uniq("last_stroke") else 0.0)); G.cam.pulse(-6.0); Vfx.puff("motes", chest(), "gold", {more = 1.6}); G.toast("Perfect dodge", "combat"); G.s.stat.dodges = G.s.stat.get("dodges", 0) + 1
	if Skills.rank("patience"): sure_crit = maxi(sure_crit, 1)
	if set_five("huntsman"): sure_crit = maxi(sure_crit, 3)
	if src and src is Foe: src.baffled()

# ------------------------------------------------------------------ guard
func start_guard() -> void: trails(false); body.stop(0.1); go("guard"); guarding = true; guard_t = 0.0; body.play_upper("guard", {hold = true}); Snd.at("guard", chest(), -14.0)
func end_guard() -> void: guarding = false; body.stop_upper()
func _guard(dt: float) -> void:
	guard_t += dt; var foe := lock if lock else seek(6.0, 1.6); var v := want * 2.3; if foe: turn(yaw_of(flat_to(foe.global_position)), 14.0, dt)
	elif want.length() > 0.2: turn(yaw_of(want), 8.0, dt)
	move(v, dt); var l := Basis(Vector3.UP, -facing) * Vector3(velocity.x, 0, velocity.z); body.move_blend(Vector2(l.x, l.z)); if uniq("teatime"): breath = minf(max_breath, breath + dt * 6.0)
	if Keys.peek("attack1", 0.2) or Keys.peek("attack2", 0.2): end_guard(); _start_fight(); return
	if Keys.peek("dodge", 0.15): Keys.tap("dodge"); end_guard(); dodge(); return
	if not Keys.down("guard") and guard_t > 0.16: end_guard(); go("move")

# ------------------------------------------------------------------ being struck
func take(h: Dictionary) -> void:
	if dead or busy_scene or G.busy > 0: return
	var src = h.get("src"); fight_t = 0.0; h.dmg *= Arena.has("take", 1.0)
	if inv > 0.0:
		if st == "dodge" and st_t < 0.26 and h.get("tag", "") != "tick": perfect_dodge(src if is_instance_valid(src) else null)
		return
	var from: Vector3 = (h.at - chest()) if src == null or not is_instance_valid(src) else flat_to(src.global_position); from.y = 0; var front := from.length() < 0.1 or dir().dot(from.normalized()) > 0.0
	if guarding and front and not h.get("red", false):
		if guard_t < 0.21: parry(h, src); return
		var cost: float = h.poise * 0.55 * (1.0 - 0.25 * Skills.rank("bulwark")) / (1.0 + stat("guard") / 100.0); breath -= cost; regen_wait = 1.0; Vfx.puff("spark", h.at, "gold", {dir = -dir() + Vector3.UP}); Snd.at("block", chest(), -3.0, 0.08); body.play("guard_hit", {blend = 0.05}); push = h.get("push", Vector3.ZERO) * 0.5; G.cam.shake(0.2)
		if breath <= 0.0: breath = 0.0; end_guard(); Snd.at("guard_break", chest()); G.toast("Guard broken", "combat"); _stagger(1.1, "hit_heavy"); return
		suffer(h.dmg * 0.18, h.get("kind", "phys"), src); return
	if h.get("red", false) and guarding: end_guard()
	var d: float = h.dmg * G.diff().dmg; var el: bool = h.get("kind", "phys") != "phys"; d *= 1.0 - resist() * (1.0 if not el else 0.5); if el: d *= 1.0 - minf(stat("ward"), 75.0) / 100.0
	if has_buff("stoneskin"): d *= 0.6
	if has_tmp("bellow"): d *= {1: 0.75, 2: 0.65, 3: 0.5}[maxi(1, Skills.rank("bellow"))]
	if shell > 0.0: var a := minf(shell, d); shell -= a; d -= a; Vfx.puff("motes", chest(), "breath"); if Skills.rank("ward") >= 3: breath = minf(max_breath, breath + a / max_hp * 100.0)
	if shell_top > 0.0 and shell <= 0.0 and has_tmp("shell"): break_shell()
	if d < 0.5: return
	for k in h.get("status", {}): afflict(k, h.status[k], -1.0, src)
	Vfx.leaves(h.at, "leaf", 10, -from.normalized() if from.length() > 0.1 else Vector3.UP, 0.8); Vfx.puff("star", h.at, "blood"); Vfx.blink(body, Color(1, 0.25, 0.12), 1.0); suffer(d, h.get("kind", "phys"), src); G.bus.hurt.emit(self, h); if dead: return
	Snd.at("hero_hurt", head(), -4.0, 0.06); Snd.at("flesh", chest(), -4.0, 0.1); G.cam.shake(0.25 + 0.3 * float(h.get("heavy", false))); if from.length() > 0.1: body.fx.hit(-from.normalized(), 1.0)
	var armoured: bool = st == "cast" or reap_t > 0.0 or (st == "atk" and mv.get("heavy", false) and mv.fam in ["great"]) or has_tmp("bellow"); if h.get("launch", 0.0) > 3.0 and not Skills.calling("warden", 3) and not armoured: _knock(h); return
	if armoured and h.poise < 70.0: return
	if h.poise >= 34.0 or h.get("heavy", false): push = h.get("push", Vector3.ZERO); _stagger(0.62, "hit_heavy")
	elif h.poise >= 14.0 and not (st == "atk" and mv.t > 0.1): push = h.get("push", Vector3.ZERO) * 0.6; _stagger(0.30, "hit_front")

func _stagger(t: float, clip: String) -> void: trails(false); end_guard(); aim_w = 0.0; body.fx.aim_w = 0.0; go("hurt"); mv = {len = t}; body.play(clip, {blend = 0.05, speed = 1.0}); take_scythe(reap_t > 0.0)
func _knock(h: Dictionary) -> void: trails(false); end_guard(); aim_w = 0.0; body.fx.aim_w = 0.0; push = h.push * 1.4; velocity.y = minf(h.launch, 7.0); floor_snap_length = 0.0; go("down"); mv = {len = 1.15}; body.play("knockback", {blend = 0.06, hold = true}); inv = 0.4
func _hurt(dt: float) -> void:
	move(Vector3.ZERO, dt); body.move_blend(Vector2.ZERO)
	if st == "down" and is_on_floor(): floor_snap_length = 0.45
	if st == "down" and is_on_floor() and Keys.peek("dodge", 0.25) and st_t > 0.35: Keys.tap("dodge"); body.stop(0.1); dodge(); return
	if st == "down" and st_t > mv.len and is_on_floor(): go("rise"); body.play("lie_to_idle", {speed = 2.4, blend = 0.10}); inv = 0.9; mv = {len = 0.62}; return
	if st_t >= mv.len: body.stop(0.18); go("move"); speed = 0.0
	elif st == "hurt" and st_t > 0.16 and Keys.peek("dodge", 0.2) and breath > 20.0: Keys.tap("dodge"); dodge()

func parry(h: Dictionary, src) -> void:
	if G.main is Main: G.main.quests._wren_says("wren.parry", 0.22, 70.0)
	riposte = 2.4; perfect = 0.0; G.s.stat.parries += 1; give_toll(8.0); breath = minf(max_breath, breath + 14.0); inv = 0.35; end_guard(); body.play("parry", {blend = 0.03}); go("atk"); mv = {clip = "parry", t = 0.0, spd = 1.0, hit = [], cancel = 0.14, multi = 1, passes = 0, struck = {}, len = 0.6, reach = 0, arc = 0, ev = {}, fired = {}, heavy = false, fam = fam(), mul = 0, poise = 0, kind = "parry", last = false, press = "", slot = slot, yaw = facing, reach_in = 0.0, held = true}
	Snd.at("parry", chest(), 2.0); Vfx.puff("bigstar", h.at, "gold", {k = 1.3}); Vfx.puff("spark", h.at, "gold", {more = 2.0}); Vfx.light(h.at, Color("ffd890"), 9.0, 7.0, 0.3); G.main.slow(0.22, 0.30); G.cam.shake(0.3); G.cam.pulse(-4.0); G.toast("Parry", "combat"); if Skills.calling("warden"): heal(max_hp * 0.06)
	if set_five("winter"): for a in Actor.near(global_position, 4.5, 0): a.freeze(2.2)
	if src != null and is_instance_valid(src) and src is Foe and not h.get("shot", false): src.parried()

func suffer(d: float, _k: String, _src) -> void:
	if dead or G.busy > 0: return
	hp -= d; if G.ui: G.ui.hurt(d / max_hp)
	if hp > 0.0: return
	if Skills.rank("unburied") and unburied_cd <= 0.0: unburied_cd = 120.0; _refuse(0.35); return
	if has_buff("unburied"): G.s.buffs.erase("unburied"); _refuse(0.6); return
	die()
func _refuse(k: float) -> void: hp = max_hp * k; inv = 2.0; Vfx.pillar(global_position, "soul", 8.0); Vfx.shock(global_position, 5.0, "soul"); Snd.at("refuse", chest()); G.toast("Unburied", "combat"); for a in Actor.near(global_position, 5.5, 0): a.take({src = self, dmg = 1.0, poise = 90.0, push = flat_to(a.global_position).normalized() * 8.0, launch = 4.0, at = a.chest(), kind = "soul", status = {}, crit = false, heavy = true})
func die() -> void:
	dead = true; hp = 0.0; trails(false); end_guard(); end_reap(); G.s.stat.deaths += 1; lock = null; body.air_to = 0.0; body.play("death_a", {hold = true, blend = 0.1}); Snd.at("hero_die", head()); status.clear(); G.bus.died.emit(self); G.main.fallen()

func revive(k := 1.0) -> void: dead = false; hp = max_hp * k; breath = max_breath; body.stop(0.0); body.fx_set("dissolve", 0.0); go("move"); inv = 2.0; status.clear(); push = Vector3.ZERO; velocity = Vector3.ZERO; fight_t = 99.0; speed = 0.0

# ------------------------------------------------------------------ abilities and draughts
func use_ability(i: int) -> void:
	var id: String = G.s.slots[i]; if id == "": return
	if cds.has(id): Snd.ui("deny"); return
	var d: Dictionary = Skills.AB[id]; var free: bool = d.path == "sorcery" and Skills.calling("magus") and spell_n % 4 == 3
	if not free and not spend(d.cost): return
	trails(false); end_guard(); aim_w = 0.0; body.fx.aim_w = 0.0; if d.path == "sorcery": spell_n += 1
	cds[id] = d.cd * (1.0 - minf(stat("cool"), 50.0) / 100.0); fight_t = 0.0; target = seek(20.0, 1.2); if target == null: target = spy(20.0)
	if target: facing = yaw_of(flat_to(target.global_position))
	elif want.length() > 0.2: facing = yaw_of(want)
	go("cast"); mv = {len = 1.0, cancel = 0.6, v = Vector3.ZERO}; if uniq("ysmeres_leaf"): heal(max_hp * 0.1)
	Abilities.cast(self, id, Skills.rank(id), 2.0 if free and Skills.calling("magus", 2) else 1.0)
func casting(clip: String, spd := 1.0) -> float: var s := quick() * 1.1 * spd; body.air_to = 0.0; body.play(clip, {speed = s, blend = 0.08}); mv.len = body.length(clip) / s; mv.cancel = body.clips[clip].get("ev", {}).get("cancel", 0.6) / s; return s
func _cast(dt: float) -> void:
	move(mv.v, dt); body.move_blend(Vector2.ZERO); if mv.v != Vector3.ZERO: mv.v = mv.v.move_toward(Vector3.ZERO, dt * mv.get("drag", 40.0))
	if st_t > mv.cancel: if _start_fight(): return
	if st_t > mv.cancel and Keys.peek("dodge", 0.2): Keys.tap("dodge"); dodge(); return
	if st_t > mv.cancel and want.length() > 0.3: body.stop(0.18); go("move"); speed = 2.0; return
	if st_t >= mv.len - 0.05: go("move"); speed = 0.0
func break_shell() -> void: shell = 0.0; haste.erase("shell"); body.fx_set("rimglow", Color(0, 0, 0, 0)); Hazards.burst(global_position, 4.0, 1.4 * clampf(shell_top / max_hp * 3.0, 0.6, 2.0), "ice" if Skills.rank("ward") >= 2 else "soul", self, {path = "sorcery", launch = 3.0, poise = 40.0})

func drink(k: String) -> void:
	if Arena.has("dry"): Snd.ui("deny"); G.toast("No draughts, says the Thirst", "info"); return
	var n: int = G.s.potions.get(k, 0); if n <= 0: Snd.ui("deny"); G.toast("No %s left" % Items.POTIONS[k].name.to_lower(), "info"); return
	if k == "heal" and hp >= max_hp or k == "breath" and breath >= max_breath: return
	G.s.potions[k] = n - 1; apply_potion(k); body.play_upper("drink", {speed = 1.7}); Snd.at("drink", head(), -6.0)
func apply_potion(k: String) -> void:
	var m: float = 1.0 + 0.12 * G.s.trades.still; var p: Dictionary = Items.POTIONS[k]; Vfx.puff("rise", global_position, "heal" if k == "heal" else "breath" if k == "breath" else "gold", {a = Color(p.col).lightened(0.5), b = Color(p.col)})
	match k:
		"heal": heal(max_hp * 0.45 * m); if uniq("tansys_thimble"): heal_over = 10.0
		"breath": breath = minf(max_breath, breath + max_breath * 0.6 * m)
		"toll": give_toll(50.0 * m)
		_: G.s.buffs[p.buff] = p.time * m; refresh(); G.bus.stats.emit()

func toggle_lantern() -> void:
	lantern_on = not lantern_on; if lantern == null: lantern = Node3D.new(); var l := OmniLight3D.new(); l.light_color = Color("ffb45a"); l.light_energy = 2.4; l.omni_range = 13.0; l.omni_attenuation = 1.1; l.shadow_enabled = true; l.light_volumetric_fog_energy = 1.4; lantern.add_child(l); var m := Kit.spawn("make/lamp_hand") if Kit.has("make/lamp_hand") else null; if m: lantern.add_child(m)
	if lantern.get_parent() == null: body.anchor("pelvis").add_child(lantern); lantern.position = Vector3(-0.24, 0.06, 0.16)
	lantern.visible = lantern_on; Snd.at("lantern_on" if lantern_on else "lantern_off", chest(), -10.0)

func gravesight() -> void: if G.main: G.main.gravesight()

# ------------------------------------------------------------------ the Reaping Hour
func start_reap() -> void:
	if reap_t > 0.0 or toll < 100.0 or not G.s.scythe or dead or busy_scene: return
	end_guard(); aim_w = 0.0; body.fx.aim_w = 0.0; reap_len = 9.0 + (3.0 if Skills.calling("sexton", 2) else 0.0) + (4.0 if uniq("ferrymans_due") else 0.0); reap_t = reap_len + 1.3; go("cast"); mv = {len = 1.6, cancel = 1.2, v = Vector3.ZERO}; inv = 1.6; take_scythe(true); casting("reap_start", 1.0); Actor.rate = 0.34; G.atmos.reap(true); Snd.ui("reap"); Snd.reap(true); G.cam.shake(0.4)
	if G.dir and G.main is Main: G.dir.bark("hollis.reap" if randf() < 0.6 or not G.main.with_wren() else "wren.reap", 8.0)
	Hazards.later(0.45, func(): Vfx.pillar(global_position, "soul", 14.0, 1.6, 1.2); Vfx.mark(global_position, "rune", 5.0, Color("ffae4a"), {t = 0.3, stay = 1.4, out = 0.8, gain = 1.6})); Hazards.later(0.95, func(): Vfx.shock(global_position, 7.0, "soul", true); G.cam.shake(0.9); for a in Actor.near(global_position, 8.0, 0): Hits.strike(self, a, {mul = 1.4, poise = 60.0, push = flat_to(a.global_position).normalized() * 7.0, launch = 4.0, heavy = true, kind = "soul", at = a.chest()}))
func end_reap() -> void:
	if Actor.rate < 1.0 or reap_t != 0.0: Actor.rate = 1.0; reap_t = 0.0; toll = 0.0; if G.atmos: G.atmos.reap(false); Snd.reap(false); Hazards.later(0.05, func(): if not dead and st != "atk": take_scythe(false)); if st == "atk" or dead: Hazards.later(0.6, func(): take_scythe(false))

## Take the last breath of someone ready to go. Pressing in time raises the reward.
func final_rite(t: Foe) -> void:
	if G.dir and randf() < 0.35: G.dir.bark("hollis.final", 14.0)
	var reaping := reap_t > 0.0; go("hold"); slide_v = Vector3.ZERO; inv = 3.0; busy_scene = false; t.held_for_rite(self); face(t.global_position); var gap_ := t.radius + 1.45; var p := t.global_position - dir() * gap_; create_tween().tween_property(self, "global_position", Vector3(p.x, global_position.y, p.z), 0.16); var was: bool = scythe.held; take_scythe(true); trails(true); var clip := "final_rite" if reaping or t.boss else "scythe_3"; body.play(clip, {speed = 1.0 if reaping else 1.15, blend = 0.08}); G.cam.finisher(self, t); Snd.ui("rite_start"); G.main.slow(0.4, 0.5)
	var good := false; if G.ui: good = await G.ui.timing(0.95 if clip == "final_rite" else 0.55)
	else: await get_tree().create_timer(0.8).timeout
	if not is_instance_valid(t): go("move"); return
	var k := 1.6 if good else 1.2; Vfx.pillar(t.global_position, "soul", 12.0, 1.4, 1.0); Vfx.shock(t.global_position, 4.0, "soul"); G.cam.shake(0.8); Snd.at("rite_hit", t.global_position); t.taken(k, good); trails(false)
	if set_five("grave"): heal(max_hp)
	if Skills.calling("sexton", 3): breath = max_breath
	heal(max_hp * 0.12); if not reaping: give_toll(12.0)
	await get_tree().create_timer(0.45).timeout; G.cam.release(); if not reaping and not was: take_scythe(false)
	if not dead: go("move"); body.stop(0.25)

func _clip_event(e: String) -> void: if e == "slam" and st == "cast" and body.cur == "cast_slam": G.cam.shake(0.4)

# ------------------------------------------------------------------ scenes borrow the body
func lend(on: bool) -> void:
	busy_scene = on; trails(false); end_guard(); aim_w = 0.0; velocity = Vector3.ZERO; push = Vector3.ZERO; speed = 0.0; body.fx.lean = Vector2.ZERO; body.fx.aim_w = 0.0; body.move_blend(Vector2.ZERO); body.air_to = 0.0; floor_snap_length = 0.45
	if on: end_reap(); body.stop(0.2); go("idle")
	else: body.stop(0.3); go("move"); inv = 0.6; Keys.clear()
