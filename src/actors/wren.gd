class_name Wren
extends Actor
## Your companion. Shoots, marks weak points, throws smoke when you are in trouble, picks you up once per fight, and never blocks a doorway.

var speed := 0.0
var mv := {}
var tgt: Actor
var shot_t := 1.5
var mark_cd := 5.0
var smoke_cd := 0.0
var used_rescue := false
var spot := Vector3.ZERO
var spot_t := 0.0
var stuck := 0.0
var side := 1.0
var bow: Node3D
var held := false                # a scene or a place at the fire has her
var last_pos := Vector3.ZERO
var bored := 0.0
var fade_near := 1.0

func _init() -> void: team = 0; title = "Wren"

func build() -> void:
	setup(0.28, 1.68, 0, 1); body = Body.create("wren", {}); body.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(body); body.fx.plant = true; max_hp = 100.0; hp = 100.0; max_poise = 40.0
	bow = Arms.model("bow_dusk"); _stow(); body.clip_done.connect(func(_n): if st == "shoot": go("fight"))

func _stow() -> void:
	if bow == null: return
	if bow.get_parent(): bow.get_parent().remove_child(bow)
	var R: Array = Arms.REST.bow; body.anchor(R[0]).add_child(bow); var rest := body.skel.get_bone_global_rest(body.bones[R[0]]); var pos: Vector3 = R[1]; var rot: Vector3 = R[2]; bow.transform = Transform3D(rest.basis.inverse(), Vector3.ZERO) * Transform3D(Basis.from_euler(rot * PI / 180.0), pos); body.hand("l", "relax"); held_bow = false
var held_bow := false
func _draw_bow() -> void: if not held_bow and bow: held_bow = true; body.hold_in("l", bow); body.hand("l", "grip")

func power() -> float: return (G.hero as Hero).power() * 0.42 if G.hero else 5.0
func hero() -> Hero: return G.hero

func _process(_dt: float) -> void: if body: body.rotation.y = facing
func _physics_process(dt0: float) -> void:
	if body == null: return
	var dt := dt0 * Actor.rate; body.speed_mul = Actor.rate; st_t += dt; if held or G.hero == null: return
	tick_status(dt); smoke_cd -= dt; mark_cd -= dt; hp = minf(max_hp, hp + dt * 3.0)
	var h := hero(); if h == null or not is_instance_valid(h): return
	if st == "down": move(Vector3.ZERO, dt); body.move_blend(Vector2.ZERO); if st_t > 7.0: go("rise"); body.play("lie_to_idle", {speed = 1.2}); hp = 60.0
	if st == "down": return
	if st == "rise": move(Vector3.ZERO, dt); if st_t > 1.2: go("follow")
	if st == "rise": return
	if h.dead: _help(dt); return
	if not h.fighting() and not Foe.attackers_near(): used_rescue = false
	if h.hp < h.max_hp * 0.35 and h.fighting() and smoke_cd <= 0.0 and dist(h) < 18.0: _smoke(h)
	match st:
		"shoot": _shoot(dt)
		"act": move(Vector3.ZERO, dt); body.move_blend(Vector2.ZERO); if body.cur == "" or st_t > 2.4: go("follow")
		_:
			if _seek(): _fight(dt)
			else: _follow(dt)

func _seek() -> bool:
	var h := hero(); if not Foe.attackers_near(): tgt = null; return false
	if tgt and is_instance_valid(tgt) and tgt.alive() and tgt.st != "hidden" and dist(tgt) < 24.0 and randf() > 0.01 and h.lock == null: return true
	tgt = h.lock if h.lock and h.lock.alive() else null; var bs := INF
	if tgt == null: for f in Foe.list: if f.alive() and f.awake and hostile(f) and f.st != "hidden": var s := dist(f) + h.dist(f) * 0.6; if s < 34.0 and s < bs: bs = s; tgt = f
	return tgt != null

func _go(goal: Vector3, top: float, dt: float, keep := 0.6) -> bool:
	var to := flat_to(goal); var d := to.length(); if d < keep: speed = lerpf(speed, 0.0, 1.0 - exp(-dt * 10.0)); move(dir() * speed, dt); body.move_blend(Vector2(0, speed)); return true
	var n := to.normalized(); if Engine.get_physics_frames() % 12 == 0: if global_position.distance_to(last_pos) < 0.15 and speed > 1.5: stuck = 1.0; side = -side
	if Engine.get_physics_frames() % 12 == 0: last_pos = global_position
	stuck -= dt; if stuck > 0.0: n = (n * 0.4 + n.cross(Vector3.UP) * side).normalized()
	elif Engine.get_physics_frames() % 5 == 0:
		steer = 0.0; var o := global_position + Vector3(0, 0.6, 0); var sp := get_world_3d().direct_space_state
		for a in [0.0, 0.5, -0.5, 1.0, -1.0, 1.7, -1.7]: var r := sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + n.rotated(Vector3.UP, a) * 2.0, 1)); if r.is_empty() or r.normal.y > 0.6: steer = a; break
	n = n.rotated(Vector3.UP, steer) if stuck <= 0.0 else n; speed = lerpf(speed, minf(top, d * 2.2), 1.0 - exp(-dt * 6.0)); turn(yaw_of(n), 9.0, dt)
	if is_on_floor() and stuck > 0.5 and is_on_wall(): velocity.y = 6.5; floor_snap_length = 0.0
	elif is_on_floor(): floor_snap_length = 0.45
	move(dir() * speed, dt); body.move_blend(Vector2(0, speed)); return false
var steer := 0.0

func _follow(dt: float) -> void:
	var h := hero(); var d := dist(h); if held_bow and not h.fighting(): _stow()
	if body.cur != "" and body.hold and not String(body.cur) in ["fold_arms", "lean_rail"]: body.stop(0.2)
	if d > 42.0 or (d > 14.0 and absf(h.global_position.y - global_position.y) > 8.0): _blink_to(h); return
	var back := h.dir().rotated(Vector3.UP, 2.35 * side); spot_t -= dt; if spot_t <= 0.0: spot_t = randf_range(4.0, 9.0); if randf() < 0.3 and h.speed < 1.0: side = -side
	var goal := h.global_position + back * (2.5 if h.speed > 1.0 else 2.1); var top := clampf(h.speed * 1.12 + maxf(0.0, d - 4.0) * 0.6, 1.4, 11.0)
	# step out of the way when he walks at her
	var to := flat_to(h.global_position); if to.length() < 1.1 and h.speed > 0.5: goal = global_position + to.normalized().cross(Vector3.UP) * side * 1.6 - to.normalized() * 0.5; top = 4.5
	if h.speed < 0.6 and d < 4.2: _idle(dt); return
	bored = 0.0; _go(goal, top, dt, 0.7)

func _idle(dt: float) -> void:
	speed = lerpf(speed, 0.0, 1.0 - exp(-dt * 8.0)); move(dir() * speed, dt); body.move_blend(Vector2(0, speed)); bored += dt; var h := hero(); body.fx.look_to = h if bored < 6.0 else null
	if bored > 3.0 and bored < 3.0 + dt * 2.0: var y := yaw_of(flat_to(h.global_position)); if absf(angle_difference(facing, y)) > 1.6: create_tween().tween_method(func(v: float): facing = v, facing, facing + angle_difference(facing, y) * 0.7, 0.6)
	if bored > 14.0 and body.cur == "" and randf() < dt * 0.15: body.play("fold_arms", {hold = true, blend = 0.5})
	if bored > 20.0 and randf() < dt * 0.04 and G.dir: bored = 4.0; body.stop(0.4); G.dir.bark("wren.idle")

func _blink_to(h: Hero) -> void:
	var p := h.global_position - h.dir() * 3.2 + h.dir().cross(Vector3.UP) * side * 1.4; var c: Camera3D = G.cam; if c: var b := c.global_basis.z; b.y = 0; p = h.global_position + b.normalized() * 6.0
	p.y = ground(p + Vector3(0, 2.0, 0)) + 0.05; if absf(p.y - h.global_position.y) > 4.0: p = h.global_position - h.dir() * 1.2
	global_position = p; reset_physics_interpolation(); velocity = Vector3.ZERO; facing = h.facing; speed = 0.0

# ------------------------------------------------------------------ fighting beside him
func _fight(dt: float) -> void:
	_draw_bow(); var h := hero(); shot_t -= dt; bored = 0.0; body.fx.look_to = tgt; var d := dist(tgt); spot_t -= dt
	if spot_t <= 0.0 or global_position.distance_to(spot) > 26.0:
		spot_t = randf_range(3.0, 5.5); var away := flat_to(tgt.global_position); away = -away.normalized() if away.length() > 0.1 else Vector3.BACK; var a := randf_range(-0.9, 0.9); spot = tgt.global_position + away.rotated(Vector3.UP, a) * randf_range(7.5, 10.5) * (1.4 if tgt is Foe and tgt.boss else 1.0); spot.y = ground(spot + Vector3(0, 2, 0)); if spot.distance_to(h.global_position) > 17.0: spot = h.global_position + away * 5.0
	if shot_t <= 0.0 and d < 24.0 and clear_line(tgt.chest()): _loose(); return
	if d < 4.0: spot = global_position - flat_to(tgt.global_position).normalized() * 5.0
	if flat_to(spot).length() < 1.0:
		speed = 0.0; turn(yaw_of(flat_to(tgt.global_position)), 8.0, dt); move(Vector3.ZERO, dt); body.move_blend(Vector2.ZERO); if body.cur == "": body.play("bow_idle", {hold = true, blend = 0.25})
	else: _go(spot, 6.2, dt, 0.8); if body.cur == "bow_idle": body.stop(0.15)

func _loose() -> void:
	go("shoot"); var many := randf() < 0.25; var clip = "bow_3" if many else ["bow_1", "bow_2"][randi() % 2]; body.play(clip, {speed = 1.1, blend = 0.1}); mv = {t = body.clips[clip].ev.get("shoot", 0.3) / 1.1, n = 3 if many else 1, did = false}; shot_t = randf_range(1.5, 2.6)
	if mark_cd <= 0.0 and tgt.mark_t <= 0.0: mark_cd = 11.0; mv.mark = true
func _shoot(dt: float) -> void:
	if tgt and is_instance_valid(tgt): turn(yaw_of(flat_to(tgt.global_position)), 14.0, dt)
	move(Vector3.ZERO, dt); body.move_blend(Vector2.ZERO); if not mv.did and st_t >= mv.t:
		mv.did = true; if tgt == null or not is_instance_valid(tgt) or not tgt.alive(): return
		var from := body.bone_at("hand_l") + dir() * 0.3; var to := (tgt.chest() - from).normalized(); Snd.at("bow", from, -10.0, 0.1); var gold: bool = mv.has("mark")
		for i in mv.n: Bolt.fire(self, from, to.rotated(Vector3.UP, (i - (mv.n - 1) * 0.5) * 0.09) * 44.0, {look = "arrow", mul = 1.0 if mv.n == 1 else 0.6, poise = 7.0, weapon = true, grav = 2.0, seek = tgt, turn = 3.0, hue = Color("c79aff"), gold = gold})
		if gold: tgt.mark_t = 12.0 if G.hero.uniq("elspeth") else 6.0; Vfx.puff("bigstar", tgt.chest(), "gold", {k = 0.9}); Snd.at("mark", tgt.chest(), -4.0); if G.dir and randf() < 0.6: G.dir.bark("wren.fight_mark", 26.0)
	if st_t > 1.5: go("fight")

func _smoke(h: Hero) -> void:
	smoke_cd = 45.0; Snd.at("throw", chest()); body.play("throw", {blend = 0.08}); go("act"); if G.dir: G.dir.bark("wren.fight_smoke")
	Hazards.later(0.35, func():
		var p := h.global_position; for i in 5: Vfx.puff("smoke", p + Vector3(randf_range(-2, 2), 0.6, randf_range(-2, 2)), "phys", {b = Color("b8b0c8"), k = 2.2})
		Snd.at("smoke", p); h.heal(h.max_hp * 0.10); for f in Actor.near(p, 7.0, 0): if f is Foe and not f.boss: f.afflict("blind", 1.0, 3.5); f.baffle = 3.0; f.rest_t = 2.5)

## He has fallen. Once per fight, she gets there in time.
func _help(dt: float) -> void:
	var h := hero(); if used_rescue: _idle(dt); return
	if dist(h) > 1.4: _go(h.global_position, 9.5, dt, 1.0)
	else: speed = 0.0; move(Vector3.ZERO, dt); if body.cur != "work_kneel": body.play("work_kneel", {hold = true, blend = 0.15}); go("follow")
	if dist(h) <= 1.5 and st_t > 0.9 or st_t > 6.0: used_rescue = true; body.stop(0.3); G.main.rescued()

func can_rescue() -> bool: return not used_rescue and st != "down" and not held and visible

func take(hh: Dictionary) -> void:
	if held or st in ["down", "rise"]: return
	hp -= hh.dmg * 0.5; body.fx.hit(hh.get("push", Vector3.BACK).normalized(), 0.8); Vfx.leaves(hh.at, "leaf", 6); if randf() < 0.3: Snd.at("wren_hurt", head(), -5.0)
	if hp <= 0.0:
		go("down"); body.play("knockback", {hold = true, blend = 0.08})
	elif hh.poise > 30.0 and st != "shoot": body.play("hit_front", {blend = 0.06}); push = hh.get("push", Vector3.ZERO) * 0.5
func suffer(d: float, _k: String, _s) -> void: hp = maxf(hp - d * 0.3, 1.0)

func lend(on: bool) -> void:
	held = on; speed = 0.0; velocity = Vector3.ZERO; body.move_blend(Vector2.ZERO); body.stop(0.25); go("follow"); body.fx.look_to = null; if on: _stow()
