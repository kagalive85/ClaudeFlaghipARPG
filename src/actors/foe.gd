class_name Foe
extends Actor
## Every enemy, from husklings to the Queen. Looks, numbers and moves come from the Bestiary; this file is how they think.

static var list: Array[Foe] = []
var kind_id := ""
var def := {}
var boss := false
var elite := false
var big := false
var awake := false
var home := Vector3.ZERO
var home_yaw := 0.0
var zone := ""
var see := 15.0
var leash := 46.0
var tgt: Actor
var mv := {}
var mid := ""
var cds := {}
var rest_t := 0.0
var think_t := 0.0
var orbit := 1.0
var phase := 0
var move_speed := 0.0
var walk_v := 1.6
var run_v := 5.0
var keep := 2.0
var dmg := 9.0
var vis := {}
var trails := []
var shield := 0.0
var guard_up := false
var juggle := 0
var steer := 0.0
var stuck := 0.0
var last_pos := Vector3.ZERO
var flying := 0.0
var float_h := 0.0
var voice_t := 0.0
var nerve := 0.0         # blows taken in a row
var steel := 0.0         # seconds in which they do not make him flinch
var calm := 9.0          # seconds since the last blow
var baffle := 0.0
var on_dead: Callable
var hold_ai := false
var war := false                # one of two armies who go for each other as well as for us
var stagger_len := 2.4
var bar := 0.0                  # how long to show the health bar
var enraged := false
var scene_only := false
var invuln := false
var min_hp := 0.0               # story foes that must not die here
var hit_dir := Vector3.ZERO
var stamp := 0

func _enter_tree() -> void: super(); list.append(self)
func _exit_tree() -> void: super(); list.erase(self)

static func spawn(id: String, at: Vector3, level: int, o := {}) -> Foe:
	var f := Foe.new(); f.kind_id = id; f.def = Bestiary.get_def(id); f.lvl = level; f.name = id; f.elite = o.get("elite", false); f.zone = o.get("zone", ""); Vfx.root.get_parent().add_child(f); f.global_position = at; f.home = at; f.home_yaw = o.get("yaw", randf() * TAU); f.facing = f.home_yaw; f._build(o); f.reset_physics_interpolation(); return f

## Who speaks when noticed, and when laid to rest.
const TALK := {"sentinel": "gilded", "duellist": "gilded", "gilded_archer": "gilded", "enchanter": "gilded", "linger": "lingerer", "linger_soldier": "lingerer", "linger_archer": "lingerer", "linger_brute": "lingerer", "courtier": "courtier", "legionary": "legion"}
func talk(k: String, chance: float, cd: float) -> void: if TALK.has(kind_id) and team == 1 and not war and G.dir and randf() < chance: G.dir.bark(TALK[kind_id] + k, cd, self)

## Most foes have a body. A wisp is only a light that remembers having had one.
static func figure(D: Dictionary, o: Dictionary) -> Body:
	if D.model != "": return Body.create(D.model, o)
	var b := Body.create("sporeling", o); for m in b.meshes: m.visible = false
	b.add_child(Wisp.new()); return b

class Wisp:
	extends Node3D
	var bits: Array[GPUParticles3D] = []; var lamp: OmniLight3D; var t := randf() * 9.0; var out := false; var eyes: Array[MeshInstance3D] = []
	func _ready() -> void:
		position.y = 0.45; var pale := Color("a8ffe4"); var c := Color("2cc8a8"); var none := Color(c.r, c.g, c.b, 0.0)
		bits.append(Fx.parts({n = 8, life = 0.5, size = [0.42, 0.6], tex = "dot", cols = [pale * 1.15, c * 1.2, none], local = true, soft = 0.0}))
		bits.append(Fx.parts({n = 22, life = 0.75, radius = 0.10, vel = [0.5, 1.1], spread = 16.0, size = [0.22, 0.42], tex = "flame", cols = [Color(c.r, c.g, c.b, 0.9), Color(c.r * 0.6, c.g * 0.7, c.b, 0.5), none], local = true, soft = 0.0}))
		bits.append(Fx.parts({n = 34, life = 1.5, radius = 0.16, vel = [0.05, 0.4], size = [0.03, 0.08], tex = "dot", turb = 1.2, cols = [pale, c, none]}))
		bits.append(Fx.parts({n = 14, life = 1.1, radius = 0.08, vel = [0.0, 0.15], size = [0.25, 0.5], tex = "smoke3", cols = [Color(c.r, c.g, c.b, 0.18), Color(0.3, 0.5, 0.9, 0.10), Color(0.2, 0.3, 0.7, 0.0)], soft = 0.0}))
		for p in bits: add_child(p)
		var dark := StandardMaterial3D.new(); dark.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; dark.albedo_color = Color("06201c"); dark.render_priority = 4; dark.no_depth_test = false
		for x in [-0.055, 0.055]: var e := MeshInstance3D.new(); var q := SphereMesh.new(); q.radius = 0.022; q.height = 0.062; q.radial_segments = 10; q.rings = 5; e.mesh = q; e.material_override = dark; e.position = Vector3(x, 0.02, 0.17); e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(e); eyes.append(e)
		lamp = OmniLight3D.new(); lamp.light_color = c; lamp.light_energy = 1.5; lamp.omni_range = 5.0; lamp.distance_fade_enabled = true; lamp.distance_fade_begin = 26.0; lamp.distance_fade_length = 8.0; add_child(lamp)
	func _process(dt: float) -> void:
		t += dt; var f := get_parent().get_parent() as Foe; if f and f.dead and not out:
			out = true; for p in bits: p.emitting = false
			for e in eyes: e.visible = false
		lamp.light_energy = maxf(0.0, lamp.light_energy - dt * 2.0) if out else 1.35 + 0.25 * sin(t * 5.3) + 0.15 * sin(t * 13.1)
		var shut := fmod(t, 4.3) < 0.13; for e in eyes: e.scale.y = 0.12 if shut else 1.0

## A still figure for the codex: [body, height, how far back to stand].
static func portrait(id: String) -> Array:
	var D: Dictionary = Bestiary.get_def(id); var o := {family = D.get("family", "human"), motion = D.get("motion", 1.0)}; if D.has("gait"): o.gait = D.gait
	var b := figure(D, o); for s in ["r", "l"]: if D.has(s): var w := Arms.model(D[s]); if w: b.hold_in(s, w); b.hand(s, "grip")
	if D.has("glow"): b.fx_set("rimglow", Color(D.glow))
	var h: float = D.get("tall", 1.8); return [b, h, maxf(1.0, D.get("radius", 0.4) * 2.6 / h)]

static func dmg_at(l: float) -> float: return 1.0 + 0.20 * (l - 1.0) + 0.004 * (l - 1.0) * (l - 1.0)

func _build(o: Dictionary) -> void:
	var D := def; boss = D.get("boss", false); team = o.get("team", D.get("team", 1)); title = o.get("title", D.name); var sz: float = 1.12 if elite else 1.0; big = D.get("big", false) or boss; setup(D.get("radius", 0.4) * sz, D.get("tall", 1.8) * sz, 4, 1 | 2 | 4); collision_mask = 1 | 2; parts = D.get("parts", []); var bo := {family = D.get("family", "human"), motion = D.get("motion", 1.0)}; if D.has("gait"): bo.gait = D.gait
	if o.has("dye"): bo.dye = Looks.of(o.dye, D.model)
	war = o.get("war", false); body = figure(D, bo); body.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(body); body.scale = Vector3.ONE * sz; body.fx.plant = body.family == "human" and not D.has("float") and tall < 3.0; float_h = D.get("float", 0.0)
	var d: Dictionary = G.diff(); var ngp: float = 1.0 + 0.6 * G.s.ng; max_hp = 42.0 * D.get("hp", 1.0) * Items.power(lvl) * (1.0 + 0.025 * lvl) * d.hp * (2.8 if elite else 1.0) * ngp; hp = max_hp; max_poise = D.get("poise", 30.0) * (1.6 if elite else 1.0) * (2.6 if boss else 1.0); poise = max_poise; dmg = 9.0 * D.get("dmg", 1.0) * dmg_at(lvl) * (1.25 if elite else 1.0) * (1.0 + 0.35 * G.s.ng); walk_v = D.get("walk", 1.5); run_v = D.get("run", 4.8); keep = D.get("keep", 1.9); see = D.get("see", 15.0); stagger_len = D.get("reel", 2.6 if not boss else 5.0); leash = 1e9 if boss or o.get("arena", false) else 48.0
	for s in ["r", "l"]: if D.has(s): var w := Arms.model(D[s]); if w: body.hold_in(s, w); body.hand(s, "grip"); vis[s] = w; if not String(D[s]).begins_with("bow") and not String(D[s]).begins_with("shield"): var T: Array = D.get("tip", [0.25, 1.05]); var h: Array = Arms.HUE[Arms.court(D[s])]; var t := Vfx.Trail.new(Color(h[1]), Color(h[0]), w, T[0], T[1]); add_child(t); trails.append(t)
	if elite: body.fx_set("rimglow", Color(D.get("elite_col", "ffb040")) * Color(1, 1, 1, 0.9)); title = o.get("title", Bestiary.elite_name(D.name))
	if D.has("glow"): body.fx_set("rimglow", Color(D.glow))
	if o.get("hidden", D.get("hidden", false)): st = "hidden"; body.visible = false; collision_layer = 0
	else: st = "rest"
	if o.has("pose"): body.play(o.pose, {hold = true, blend = 0.0})
	if o.get("awake", false): wake(true)
	body.clip_done.connect(_clip_done); orbit = 1.0 if randf() < 0.5 else -1.0; stamp = randi() % 7; think_t = randf() * 0.4

func aloft() -> float: return maxf(0.0, body.position.y) if body and (float_h > 0.0 or flying > 0.0) else 0.0
func say(k: String, vol := -4.0) -> void: Snd.at(def.get("voice", "beast") + "_" + k, head() if body else global_position, vol, 0.08)
func at_len(p: float) -> float: return max_hp * p

# ------------------------------------------------------------------ noticing
func wake(quiet := false) -> void:
	if awake or dead or scene_only: return
	awake = true; if st in ["rest"]: go("fight")
	rest_t = randf_range(0.2, 0.7); if body.cur != "" and body.hold: body.stop(0.25)
	if not quiet: say("alert"); talk(".spot", 0.4, 24.0); if boss and G.main is Main and G.main.boss_foe != self: G.main.boss_start(self)
	if not quiet: if zone != "": for f in list: if f != self and f.zone == zone and not f.awake: f.wake_later()
	if G.hero: G.hero.fight_t = minf(G.hero.fight_t, 3.0)
	G.s.seen[kind_id] = G.s.seen.get(kind_id, 0); if not boss and not quiet and float_h == 0.0 and body.clips.has("howl") and randf() < 0.3: body.play("howl", {speed = 1.4}); go("busy"); mv = {len = 1.6}
func wake_later() -> void: get_tree().create_timer(randf_range(0.15, 0.7)).timeout.connect(func(): if is_instance_valid(self): wake())

func pick_target() -> void:
	var best: Actor = null; var bs := INF
	for a in Actor.all:
		if a == self or not a.alive() or not hostile(a) or a.st == "hidden" or a.has("hiding"): continue
		var s := dist(a) * (0.7 if a is Hero else 1.0) * (1.35 if a == tgt else 1.0 if tgt == null else 1.15); if a == tgt: s = dist(a) * 0.7
		if s < bs: bs = s; best = a
	tgt = best

# ------------------------------------------------------------------ frame
func _process(_dt: float) -> void: if body: body.rotation.y = facing; body.position.y = lerpf(body.position.y, float_h + flying + (sin(Time.get_ticks_msec() * 0.002 + stamp) * 0.12 if float_h > 0.0 else 0.0), 0.2)

func _physics_process(dt0: float) -> void:
	if body == null: return
	var far_ = G.hero != null and G.hero.global_position.distance_squared_to(global_position) > 95.0 * 95.0; body.set_process(not far_); if far_ and not boss and not awake: return
	bar = maxf(0.0, bar - dt0); if stop_t > 0.0: stop_t -= dt0; body.speed_mul = 0.03; return
	var dt := dt0 * Actor.rate; var sl := slowed(); body.speed_mul = Actor.rate * (sl if st != "stagger" else 1.0); st_t += dt; if dead: _dead(dt); return
	tick_status(dt); if dead: return
	for k in cds.keys(): cds[k] -= dt; if cds[k] <= 0.0: cds.erase(k)
	baffle = maxf(0.0, baffle - dt); nerve = maxf(0.0, nerve - dt * 0.45); steel = maxf(0.0, steel - dt); calm += dt; if st != "stagger" and not enraged and (not boss or calm > 4.0): poise = minf(max_poise, poise + dt * max_poise * 0.07)
	if has("frozen"): move(Vector3.ZERO, dt); return
	if has("held") and st in ["fight", "chase"]: move(Vector3.ZERO, dt); body.move_blend(Vector2.ZERO); return
	if hold_ai: _plain(dt); return
	match st:
		"rest": _rest(dt)
		"fight": _fight(dt)
		"atk": _atk(dt)
		"hurt": move(Vector3.ZERO, dt); if st_t > mv.get("len", 0.35): _back()
		"air": _airborne(dt)
		"down": move(Vector3.ZERO, dt); if st_t > mv.get("len", 0.9): _get_up()
		"rise": move(Vector3.ZERO, dt); if st_t > mv.get("len", 0.7): _back()
		"stagger": move(Vector3.ZERO, dt); if st_t > stagger_len: max_poise *= 1.15 if boss else 1.0; poise = max_poise; _back()
		"busy": _plain(dt); if st_t > mv.get("len", 1.0): _back()
		"return": _return(dt)
		"hidden": _lurk(dt)
		"rite", "scene": pass

## Under the sand, listening for feet.
func _lurk(dt: float) -> void:
	think_t -= dt; if think_t > 0.0 or not visible: return
	think_t = 0.2; var h: Hero = G.hero; if h == null or not h.alive() or G.busy > 0 or dist(h) > def.get("lurk", 8.5): return
	Vfx.mark(global_position, "circle", 2.6, Color("ff5a24"), {t = 0.55, out = 0.1}); Vfx.dust(global_position, 1.6); Snd.at("burrow", global_position); think_t = 9.0; Hazards.later(0.6, func(): if is_instance_valid(self) and not dead: come_up())
func come_up() -> void:
	body.visible = true; collision_layer = 4; tgt = G.hero; go("fight"); wake(true); say("roar", 0.0); Vfx.dust(global_position, 2.5); Vfx.leaves(global_position, def.get("blood", "sand"), 40, Vector3.UP, 1.6); start("rise" if def.moves.has("rise") else def.moves.keys()[0]); Hazards.foe_burst(global_position, 2.6, dmg * 0.9, "phys", self, {launch = 6.0, jump = 9.0})

func _plain(dt: float) -> void: body.move_blend(Vector2.ZERO); move_speed = 0.0; glide(Vector3.ZERO, dt)

## Walk for things with feet, drift for things without.
func glide(v: Vector3, dt: float) -> void:
	if float_h <= 0.0 and flying <= 0.0: move(v, dt); return
	push = push.move_toward(Vector3.ZERO, dt * (14.0 + push.length() * 4.0)); velocity = Vector3(v.x + push.x, 0, v.z + push.z); var g := ground(global_position + Vector3(0, 1.0, 0)); velocity.y = clampf((g - global_position.y) * 6.0, -8.0, 8.0); move_and_slide()

func _back() -> void: go("fight"); body.stop(0.22); guard_up = false; for t in trails: t.on = false

func _rest(dt: float) -> void:
	var h := G.hero as Hero; think_t -= dt; var v := Vector3.ZERO
	if think_t <= 0.0:
		think_t = 0.35
		if h and not h.dead and team != 0 and not scene_only:
			var d := dist(h); var f := dir().dot(flat_to(h.global_position).normalized()); var s := see * (1.0 if f > 0.2 else 0.5) * (0.6 if h.speed < 2.0 else 1.0) * (0.35 if h.uniq("shade") and h.speed < 0.2 else 1.0)
			if d < s and absf(h.global_position.y - global_position.y) < 9.0 and (d < 5.0 or clear_line(h.chest())): wake(); return
		if war or team == 3 or (team == 1 and G.main and G.main.war): pick_target(); if tgt and dist(tgt) < 22.0: wake(true)
	if def.get("roam", true) and body.cur == "":
		if steer <= 0.0: steer = randf_range(3.0, 8.0); mv["to"] = home + Vector3(randf_range(-5, 5), 0, randf_range(-5, 5)) if randf() < 0.6 else null
		steer -= dt; var to = mv.get("to")
		if to != null:
			var d2 := flat_to(to)
			if d2.length() > 0.8: turn(yaw_of(d2), 2.5, dt); v = dir() * walk_v
			else: mv["to"] = null
	_step(v, dt)

func _step(v: Vector3, dt: float, strafe := false) -> void:
	v *= slowed(); glide(v, dt); var l := Basis(Vector3.UP, -facing) * v; if strafe and body.family == "human": body.move_blend(Vector2(clampf(l.x, -4.6, 4.6), l.z))
	else: body.move_blend(Vector2(0, v.length() if l.z >= -0.1 or body.family != "human" else -v.length()))

# ------------------------------------------------------------------ fighting
static func attackers() -> int:
	var n := 0
	for f in list: if f.st == "atk" and f.alive() and f.tgt is Hero: n += 1
	return n
static func attackers_near() -> bool:
	for f in list: if f.awake and f.alive() and (f.team == 1 and not f.war or f.tgt is Hero) and f.st != "rest" and G.hero and f.dist(G.hero) < 34.0: return true
	return false
func can_hit() -> bool: return boss or tgt == null or not tgt is Hero or attackers() < G.diff().token

func _fight(dt: float) -> void:
	think_t -= dt
	if think_t <= 0.0 or tgt == null or not is_instance_valid(tgt) or not tgt.alive(): think_t = randf_range(0.4, 0.8); pick_target()
	if tgt == null: _step(Vector3.ZERO, dt); if st_t > 5.0: awake = false; go("return")
	if tgt == null: return
	if flat_to(home).length() > leash and zone != "": go("return"); return
	rest_t -= dt; voice_t -= dt; if voice_t <= 0.0: voice_t = randf_range(4.0, 9.0); if randf() < 0.5: say("idle", -9.0)
	var to := flat_to(tgt.global_position); var d := to.length() - tgt.radius - radius; if rest_t <= 0.0 and baffle <= 0.0 and can_hit(): if _choose(d): return
	if body.cur != "" and body.hold and not String(body.cur).ends_with("_idle") and body.cur != "alert": body.stop(0.2)
	var want_d := keep if can_hit() or def.get("ai", "") in ["ranged", "caster"] else keep + 2.6 + stamp * 0.35; var v := Vector3.ZERO; var n := to.normalized(); var sideways := n.cross(Vector3.UP) * orbit; var strafe := false
	if def.get("root", false): turn(yaw_of(to), 3.0, dt); _step(Vector3.ZERO, dt); return
	if has("afraid"): v = -n * run_v * 0.8; turn(yaw_of(-to), 8.0, dt); _step(v, dt); return
	if d > want_d + 1.2: v = _path(n) * (run_v if d > want_d + 3.0 else lerpf(walk_v, run_v, 0.5))
	elif d < want_d - 1.0 and def.get("ai", "") in ["ranged", "caster"]: v = -n * walk_v * 1.6 + sideways * walk_v; strafe = true
	else: v = sideways * walk_v * def.get("circle", 0.9) + n * (d - want_d) * 0.8; strafe = true; if randf() < dt * 0.25: orbit = -orbit
	for f in list:
		if f == self or not f.alive() or f.st == "hidden": continue
		var q := global_position - f.global_position; q.y = 0; var m := radius + f.radius + 0.5; var ql := q.length(); if ql < m and ql > 0.01: v += q / ql * (m - ql) * 5.0
	move_speed = lerpf(move_speed, v.length(), 1.0 - exp(-dt * 6.0)); v = v.normalized() * move_speed; turn(yaw_of(to if strafe or d < 4.0 else v if v.length() > 0.2 else to), def.get("turn", 7.0), dt); _step(v, dt, strafe)
	if body.family == "human": var idle: String = def.get("stance", ""); if idle != "": if move_speed < 0.4 and body.cur == "": body.play(idle, {hold = true, blend = 0.3})
	if body.cur.ends_with("_idle") and move_speed >= 0.4: body.stop(0.2)
	if body.family != "human" and body.clips.has("alert"): if move_speed < 0.4 and body.cur == "": body.play("alert", {hold = true, blend = 0.3})
	if body.cur == "alert" and move_speed >= 0.4: body.stop(0.2)

## Straight towards the goal, sliding around whatever is in the way.
func _path(n: Vector3) -> Vector3:
	if Engine.get_physics_frames() % 9 == stamp:
		if global_position.distance_to(last_pos) < 0.12 and move_speed > 1.0: stuck = 0.9; orbit = -orbit
		last_pos = global_position
	stuck -= 0.016; if stuck > 0.0: return (n * 0.3 + n.cross(Vector3.UP) * orbit).normalized()
	if Engine.get_physics_frames() % 6 == stamp % 6:
		steer = 0.0; var o := global_position + Vector3(0, 0.7, 0); var sp := get_world_3d().direct_space_state
		for a in [0.0, 0.5, -0.5, 1.0, -1.0, 1.6, -1.6]: var q := PhysicsRayQueryParameters3D.create(o, o + n.rotated(Vector3.UP, a) * (2.2 + radius), 1); var r := sp.intersect_ray(q); if r.is_empty() or r.normal.y > 0.6: steer = a; break
	return n.rotated(Vector3.UP, steer)

func _return(dt: float) -> void:
	if boss and G.main is Main and G.main.boss_foe == self: G.main.boss_over()
	hp = minf(max_hp, hp + max_hp * dt * 0.25); var to := flat_to(home); if to.length() < 1.5 or st_t > 14.0: awake = false; go("rest"); hp = max_hp; poise = max_poise; return
	turn(yaw_of(to), 5.0, dt); _step(_path(to.normalized()) * run_v * 0.8, dt); if G.hero and dist(G.hero) < 7.0 and st_t > 3.0: go("fight")

func _choose(d: float) -> bool:
	var pool := []; var tot := 0.0; var M: Dictionary = def.moves; var hurt_ := hp / max_hp
	for k in M:
		var m: Dictionary = M[k]; if cds.has(k) or d < m.r[0] or d > m.r[1] or m.get("only", "") == "chain": continue
		if m.has("p") and not phase in m.p: continue
		if m.has("below") and hurt_ > m.below: continue
		if m.has("hours") and G.hours() < m.hours: continue
		var ang := absf(angle_difference(facing, yaw_of(flat_to(tgt.global_position)))); if ang > m.get("face", 1.4): continue
		var w: float = m.get("w", 1.0) * (0.25 if k == mid else 1.0); pool.append([k, w]); tot += w
	if pool.is_empty(): return false
	var x := randf() * tot; for q in pool: x -= q[1]; if x <= 0.0: start(q[0]); return true
	start(pool[-1][0]); return true

## When the borrowed clips strike.
const WHEN := {"chop_1h": [0.56, 0.72, 0.92], "slice_1h": [0.35, 0.50, 0.8], "sweep_1h": [0.20, 0.36, 0.75], "stab_1h": [0.35, 0.50, 1.0], "jump_chop": [0.62, 0.82, 1.1], "chop_2h": [0.66, 0.84, 1.3], "slice_2h": [0.35, 0.50, 0.85], "spin_2h": [0.60, 1.25, 1.9], "stab_2h": [0.35, 0.50, 1.1], "kick": [0.27, 0.42, 0.75], "dual_chop": [0.50, 0.95, 1.1], "dual_slice": [0.52, 0.72, 0.95], "punch_1": [0.13, 0.27, 0.6], "punch_2": [0.17, 0.33, 0.7], "punch_3": [0.20, 0.32, 0.42], "scratch": [0.50, 0.72, 1.3], "shield_bash": [0.05, 0.22, 0.6], "shield_dash": [0.05, 0.6, 0.95], "shield_break": [0.05, 0.25, 0.8], "sword_rush": [0.10, 0.62, 1.1], "throw": [0.36, 0.40, 0.9], "spell_cast": [0.26, 0.3, 0.7], "spell_raise": [0.40, 0.45, 1.6], "spell_shoot": [0.10, 0.15, 0.4], "summon": [1.2, 1.3, 3.6], "taunt": [0.5, 0.6, 0.95]}

func start(k: String) -> void:
	var m: Dictionary = def.moves[k]; mid = k; cds[k] = m.get("cd", 2.0) * randf_range(0.85, 1.2); go("atk"); var clip: String = m.c; var ev: Dictionary = body.clips.get(clip, {}).get("ev", {}); var W: Array = WHEN.get(clip, []); var hs := 0.4; var he := 0.55
	if W.size(): hs = W[0]; he = W[1]
	elif ev.has("hit"): hs = ev.hit[0]; he = ev.hit[1]
	else: for e in ["shoot", "slam", "cast", "roar", "charge"]: if ev.has(e): hs = ev[e]; he = hs + 0.12; break
	if m.get("k", "hit") in ["shoot", "slam", "lane", "cone", "rain", "wave", "volley", "lanes"] and m.has("at"): hs = m.at; he = hs + 0.12
	var tel: float = m.get("tel", 0.55) * (0.85 if G.s.diff == "unburied" else 1.0); var cancel: float = W[2] if W.size() else ev.get("cancel", he + 0.4); mv = m.duplicate(); mv.merge({clip = clip, t = 0.0, hs = hs, he = he, slow = clampf(hs / maxf(tel, 0.05), 0.12, 1.4), cancel = cancel, struck = {}, did = false, k = m.get("k", "hit"), len = body.length(clip), pass_ = 0}, false); body.play(clip, {blend = 0.14, speed = mv.slow}); guard_up = false
	var red: bool = m.get("red", mv.k != "hit"); var w: Node3D = vis.get("r", vis.get("l"))
	if red or mv.k == "hit": get_tree().create_timer(maxf(0.02, tel - 0.42) / Actor.rate, false).timeout.connect(func(): if is_instance_valid(self) and st == "atk" and mid == k and not dead: Vfx.glint(w if w else body, red, Vector3(0, tall * 0.75, 0) if w == null else w.global_basis.y * 0.8); Snd.at("warn_red" if red else "warn", global_position, -9.0))
	if m.get("cry", boss or randf() < 0.45): say("attack", -5.0)
	mv.aim = facing; Moves.begin(self, mv)

func aim_yaw() -> float: return yaw_of(flat_to(tgt.global_position)) if tgt and is_instance_valid(tgt) else facing

func _atk(dt: float) -> void:
	var t0: float = mv.t; var before: bool = mv.t < mv.hs; var rate_: float = mv.slow if before else mv.get("fast", 1.1); mv.t += dt * rate_; var t: float = mv.t; body.cur_speed = rate_
	var lock_at: float = mv.hs * mv.get("track", 0.8); if t < lock_at: turn(aim_yaw(), mv.get("turn", 9.0), dt)
	var v := dir() * (body.advance_at(mv.clip, t) - body.advance_at(mv.clip, t0)) / maxf(dt, 0.001)
	if mv.k == "hit" and before and tgt: var g = dist(tgt) - tgt.radius - mv.get("reach", def.get("reach", 2.0)) * 0.7; if g > 0.0 and t > mv.hs * 0.45: v += dir() * minf(g / 0.22, mv.get("step", 9.0))
	if mv.has("run"): Moves.run(self, mv, dt)
	else: glide(v * minf(1.0, slowed() + 0.4), dt)
	if not mv.has("hs"): return            # ran into something, or was thrown off: this attack is over
	if t >= mv.hs and not mv.did: mv.did = true; Snd.at("swing_" + ("great" if big or mv.get("po", 20) > 35 else "light"), chest(), -6.0, 0.12); Moves.strike(self, mv)
	if mv.k == "hit":
		var on_: bool = t > mv.hs - 0.08 and t < mv.he + 0.05; for q in trails: q.on = on_
		if t >= mv.hs and t0 <= mv.he:
			var n: int = mv.get("n", 1); var p := clampi(int((t - mv.hs) / maxf((mv.he - mv.hs) / n, 0.01)), 0, n - 1); if p != mv.pass_: mv.pass_ = p; mv.struck.clear()
			for a in Actor.in_cone(self, mv.get("reach", def.get("reach", 2.0)) + radius, mv.get("arc", 1.0), 2.2 + tall * 0.3):
				if not mv.struck.has(a): mv.struck[a] = 1; Hits.foe_hit(self, a, {dmg = dmg * mv.get("d", 1.0), kind = mv.get("el", "phys"), poise = mv.get("po", 18.0), push = dir() * mv.get("shove", 4.0), launch = mv.get("launch", 0.0), heavy = mv.get("po", 18.0) >= 34.0, red = mv.get("red", false), status = _stat(mv), at = a.chest().lerp(chest(), 0.3)})
	if not mv.has("cancel"): return        # parried
	if mv.has("until"):
		if mv.t > mv.until: _done()
	elif t >= mv.cancel: _done()

func _stat(m: Dictionary) -> Dictionary:
	var s: Dictionary = m.get("st", {}); var o := {}
	for k in s: o[k] = s[k] * (dmg if k in ["burn", "rot", "bleed"] else 1.0)
	return o

func _done() -> void:
	for q in trails: q.on = false
	flying = 0.0 if not def.get("flies", false) else flying; var nx = mv.get("ch"); if nx is Array: nx = nx[randi() % nx.size()]
	if nx != null and nx != "" and tgt and is_instance_valid(tgt) and tgt.alive() and randf() < mv.get("chp", 0.75) and dist(tgt) < def.moves[nx].r[1] + 4.0: start(nx); return
	rest_t = mv.get("rest", def.get("rest", 1.1)) * randf_range(0.7, 1.3) * (0.7 if enraged else 1.0); go("fight"); body.stop(0.25)

func _clip_done(_n: String) -> void: pass

# ------------------------------------------------------------------ being hit
func take(h: Dictionary) -> void:
	if dead or st == "rite" or invuln: if invuln: Vfx.puff("spark", h.at, "gold"); Snd.at("block", chest(), -8.0)
	if dead or st == "rite" or invuln or st == "hidden": return
	if not awake: wake(); if G.hero and h.get("src") == G.hero and not boss: h.dmg *= 1.35
	stamp += 0; bar = 5.0; hits_taken += 1; var src = h.get("src"); var d: float = h.dmg; var away: Vector3 = h.get("push", Vector3.ZERO); hit_dir = away.normalized() if away.length() > 0.1 else (-dir()); var front := src != null and is_instance_valid(src) and dir().dot(flat_to(src.global_position).normalized()) > 0.25; var el: String = h.get("kind", "phys")
	if guard_up and front and h.get("poise", 0.0) < 50.0 and el == "phys": 
		poise -= h.poise * 0.7; d *= 0.12; Vfx.puff("spark", h.at, "gold", {dir = dir() + Vector3.UP}); Snd.at("block", chest(), -4.0, 0.08); if poise <= 0.0: guard_up = false; _break()
	elif shield > 0.0: var a := minf(shield, d); shield -= a; d -= a; Vfx.puff("motes", h.at, "gold"); if shield <= 0.0: body.fx_set("rimglow", Color(0, 0, 0, 0)); Vfx.puff("shards", chest(), "sun")
	d *= def.get("weak", {}).get(el, 1.0); hp -= d; if min_hp > 0.0: hp = maxf(hp, min_hp)
	for k in h.get("status", {}):
		if k in def.get("proof", []): continue
		var pw: float = h.status[k] * (0.45 if boss and k == "chill" else 1.0)
		if boss and k == "chill" and status.get("chill", {pow = 0.0}).pow + pw >= 100.0: status.erase("chill"); poise -= 45.0; Vfx.status(self, "chill", false); immune["chill"] = 9.0; Vfx.ice(global_position, radius + 0.8)
		else: afflict(k, pw, -1.0, src if src is Actor else null)
	if G.ui and h.dmg > 0.0: G.ui.number(h.at, d, "crit" if h.get("crit", false) else el)
	Vfx.impact(h.at, away.normalized() if away.length() > 0.1 else Vector3.UP, el, h.get("heavy", false), h.get("crit", false), def.get("blood", "leaf")); Vfx.blink(body, Color(1.0, 0.62, 0.34), 0.45 if not h.get("crit", false) else 0.9, 0.11); Snd.at("hit_" + def.get("flesh", "body"), h.at, -3.0 if h.get("heavy", false) else -7.0, 0.1); if h.get("crit", false): Snd.at("crit", h.at, -5.0, 0.05)
	if hp <= 0.0: die(h); return
	if boss: _phase()
	calm = 0.0
	poise -= h.get("poise", 0.0) * (0.0 if st == "stagger" else 1.0); body.fx.hit(hit_dir, 0.55 if big else 1.0)
	if poise <= 0.0 and st != "stagger" and st != "air": _break(); return
	var L: float = h.get("launch", 0.0); if L != 0.0 and not big and not def.get("root", false) and not has("frozen"): _launch(L, away); if kind_id == "huskling" and G.main is Main: G.main.quests._wren_says("wren.launch", 0.10, 240.0)
	if L != 0.0 and not big and not def.get("root", false) and not has("frozen"): return
	if st == "air": velocity.y = maxf(velocity.y, 1.4); return
	push = away * (0.25 if big else 0.9); if def.get("root", false) or boss: push = Vector3.ZERO
	if not big and st != "atk" and st != "stagger" and not has("frozen"): nerve += 1.0; if nerve >= grit(): _steel()
	if big or steel > 0.0 and h.poise < 40.0 or (st == "atk" and mv.t > mv.hs * 0.55 and h.poise < 24.0) or elite and h.poise < 20.0:
		if randf() < 0.3: say("hurt", -8.0)
	elif st != "stagger" and not has("frozen"): go("hurt"); mv = {len = 0.34 if h.poise < 24.0 else 0.6}; for q in trails: q.on = false
	if st == "hurt" and st_t == 0.0: body.play(("hit_front" if h.poise < 24.0 else "hit_heavy") if body.family == "human" else "flinch", {blend = 0.05}); if randf() < 0.5: say("hurt", -7.0)

## Trained soldiers take only so many blows in a row before they set their teeth and answer. A launch or a heavy blow still gets through.
func grit() -> float: return {"scrap": 99.0, "common": 4.0, "good": 3.0, "great": 3.0}.get(def.get("tier", "common"), 4.0) + {"storybook": 2.0, "harrowed": -1.0, "unburied": -1.0}.get(G.s.diff, 0.0)
func _steel() -> void:
	nerve = 0.0; steel = 1.3; baffle = 0.0; rest_t = 0.0; Vfx.blink(body, Color("ffd9a0"), 1.0, 0.28); if st == "hurt": _back()

func _break() -> void:
	poise = 0.0; go("stagger"); flying = 0.0; for q in trails: q.on = false
	body.play("stagger" if body.family != "human" else "kneel_down" if boss else "hit_heavy", {blend = 0.1, hold = body.family == "human", speed = 1.0}); Snd.at("poise_break", chest(), 0.0); Vfx.puff("bigstar", chest(), "gold", {k = 1.4}); say("stagger", -3.0); if G.cam: G.cam.shake(0.3); if boss: G.toast("%s falters" % title, "combat"); G.bus.lesson.emit("reckon")

func _launch(L: float, away: Vector3) -> void:
	for q in trails: q.on = false
	if st != "air": juggle = 0; body.play("knockback" if body.family == "human" else "flinch", {blend = 0.06, hold = true, speed = 0.8 if body.family == "human" else 0.3})
	go("air"); juggle += 1; var k := maxf(0.35, 1.0 - 0.09 * juggle); velocity.y = L * k * def.get("light", 1.0) if L > 0.0 else L; push = away * 0.7; floor_snap_length = 0.0; global_position.y += 0.05
func _airborne(dt: float) -> void:
	velocity.y += GRAV * dt * (0.30 if juggle > 0 and velocity.y < 1.5 else 0.0); move(Vector3.ZERO, dt)
	if is_on_floor() and velocity.y <= 0.0 and st_t > 0.08:
		floor_snap_length = 0.45; Vfx.dust(global_position, 0.7); Snd.at("land", global_position, -8.0); go("down"); mv = {len = 0.75}; if body.family == "human": body.play("lie", {hold = true, blend = 0.12})
		else: body.play("stagger", {blend = 0.1, speed = 1.6})
func _get_up() -> void: go("rise"); mv = {len = 0.75}; if body.family == "human": body.play("lie_to_idle", {speed = 2.0, blend = 0.12}); juggle = 0

func hauled(p: Vector3, stun: bool) -> void:
	go("busy"); mv = {len = 0.55}; body.play("flinch" if body.family != "human" else "hit_heavy", {blend = 0.05}); var tw := create_tween(); tw.tween_property(self, "global_position", Vector3(p.x, ground(p + Vector3(0, 1, 0)) + 0.05, p.z), 0.22).set_ease(Tween.EASE_IN); if stun: tw.tween_callback(func(): if not dead: _break())
func parried() -> void:
	if dead: return
	for q in trails: q.on = false
	Vfx.puff("spark", chest(), "gold", {more = 1.5}); poise -= max_poise * (0.7 if not boss else 0.28); baffle = 0.6
	if poise <= 0.0: _break()
	else: go("hurt"); mv = {len = 1.25 if not boss else 0.8}; body.play("hit_heavy" if body.family == "human" else "flinch", {blend = 0.04, speed = 0.7})
func baffled() -> void: baffle = 1.0
func thaw() -> void: pass
func suffer(d: float, k: String, src) -> void:
	if invuln: return
	hp -= d; bar = 4.0; if min_hp > 0.0: hp = maxf(hp, min_hp)
	if G.ui: G.ui.number(chest() + Vector3(0, 0.5, 0), d, k)
	if hp <= 0.0: die({src = src, push = Vector3.ZERO, kind = k, at = chest(), dmg = d})
	elif boss: _phase()

func _phase() -> void:
	var P: Array = def.get("phases", []); if phase >= P.size() or hp / max_hp > P[phase].at: return
	var p: Dictionary = P[phase]; phase += 1; enraged = p.get("rage", false); hp = maxf(hp, max_hp * (p.at - 0.04)); invuln = true; poise = max_poise; status.clear(); for k in ["burn", "chill", "shock", "rot", "bleed"]: Vfx.status(self, k, false)
	go("busy"); flying = 0.0; for q in trails: q.on = false
	mv = {len = p.get("len", 2.6)}; body.play(p.get("clip", "roar" if body.clips.has("roar") else "howl"), {blend = 0.2}); say("roar", 2.0); Vfx.shock(global_position, 6.0, p.get("el", "gold"), true); if G.cam: G.cam.shake(0.8)
	for a in Actor.near(global_position, 6.0, team): a.push = flat_to(a.global_position).normalized() * 12.0
	Hazards.later(p.get("len", 2.6) * 0.8, func(): if is_instance_valid(self): invuln = false); G.main.boss_phase(self, phase, p)

# ------------------------------------------------------------------ last breath
func executable() -> bool: return alive() and st != "rite" and st != "hidden" and min_hp <= 0.0 and not has("shielded") and ((st == "stagger" and (hp < max_hp * (0.35 if not boss else 0.12) or not big)) or (G.hero.reap_t > 0.0 and hp < max_hp * (0.3 if not boss else 0.10)))
func held_for_rite(h: Hero) -> void:
	go("rite"); for q in trails: q.on = false
	poise = max_poise; status.clear(); body.play("kneel_down" if body.family == "human" else "stagger", {blend = 0.12, hold = true, speed = 1.2}); face(h.global_position); velocity = Vector3.ZERO; if not big: Vfx.puff("rise", global_position, "soul")
func taken(k: float, good: bool) -> void: hp = 0.0; rite_bonus = k; if good: G.toast("Well said", "rite"); die({src = G.hero, push = G.hero.dir() * 3.0, kind = "soul", at = chest(), dmg = 0.0, rite = true})
var rite_bonus := 1.0

func die(h := {}) -> void:
	if dead: return
	dead = true; hp = 0.0; go("dead"); for q in trails: q.on = false
	for k in status.keys(): Vfx.status(self, k, false)
	status.clear(); collision_layer = 0; collision_mask = 1; guard_up = false; say("die", -2.0); if G.hero and G.hero.lock == self: G.hero.lock = null
	var hard: bool = h.get("heavy", false) or h.get("rite", false); push = h.get("push", Vector3.ZERO) * (0.4 if big else 1.2); if body.family == "human": body.play("kneel_fall" if boss else "knockback" if hard and not h.get("rite", false) else ["death_a", "death_b", "kneel_fall"][randi() % 3], {hold = true, blend = 0.08, speed = 0.8 if boss else 1.0 if hard else 1.35})
	else: body.play("death", {hold = true, blend = 0.08})
	if boss: G.main.slow(0.25, 1.6); G.cam.shake(0.9)
	elif hard: Vfx.leaves(chest(), def.get("blood", "leaf"), 40, hit_dir, 1.3)
	if def.has("pop") and not h.get("rite", false):
		var at := global_position; var r: float = def.pop; Vfx.mark(at, "circle", r, Color(Hazards.WARN.rot), {t = 0.7 / Actor.rate, out = 0.12}); Snd.at("fuse", at, -4.0)
		Hazards.later(0.7 / Actor.rate, func(): if is_instance_valid(self): Hazards.foe_burst(at, r, dmg, "rot", self, {poise = 26.0, shove = 6.0, status = {"rot": dmg * 0.15}}); Vfx.dissolve(body, "moss", 0.4))
	if h.get("src") is Hero or team != 0: G.main.felled(self, h)
	talk(".down", 0.25, 20.0); if TALK.get(kind_id, "") == "gilded" and randf() < 0.3: for f in list: if f != self and f.alive() and f.awake and TALK.get(f.kind_id, "") == "gilded" and f.dist(self) < 14.0: G.dir.bark("gilded.fear", 30.0, f) if G.dir else null; break
	G.bus.died.emit(self); if on_dead.is_valid(): on_dead.call()

func _dead(dt: float) -> void:
	if not is_on_floor() and float_h <= 0.0: move(Vector3.ZERO, dt)
	else: push = push.move_toward(Vector3.ZERO, dt * 20.0); if push.length() > 0.1 and st_t < 0.8: move(Vector3.ZERO, dt)
	var stay := 1.4 if not boss else 3.4; if st_t - dt < stay and st_t >= stay and not has_meta("keep"): Vfx.dissolve(body, def.get("blood", "leaf"), 1.5); Snd.at("leaves", global_position, -6.0)
	if st_t > stay + 1.8 and not has_meta("keep"): queue_free()
