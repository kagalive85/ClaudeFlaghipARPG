class_name Cam
extends Camera3D
## Follows over the shoulder, frames fights, keeps out of walls, and lets the director take over.

var yaw := 0.0
var pitch := -0.16
var zoom := 3.6
var hero: Hero
var pivot := Vector3.ZERO
var arm := 3.6
var trauma := 0.0
var kick_v := Vector3.ZERO
var kick_p := Vector3.ZERO
var pulse_f := 0.0
var clock := 0.0
var side := 0.0
var scene := false                # the director owns the camera
var fin := {}
var idle_t := 0.0
var attr := CameraAttributesPractical.new()
var still := false

func _ready() -> void:
	near = 0.08; far = 1600.0; fov = G.opt.get("fov", 62.0); attributes = attr; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; process_priority = 20

func snap() -> void: if hero: pivot = hero.global_position + Vector3(0, 1.5, 0); yaw = hero.facing + PI; pitch = -0.16; arm = zoom
func shake(a: float) -> void: trauma = minf(1.3, trauma + a * G.opt.get("shake", 1.0)); Keys.rumble(a)
func kick(d: Vector3, p: float) -> void: kick_v += d * p * G.opt.get("shake", 1.0)
func pulse(f: float) -> void: pulse_f += f
func finisher(h: Hero, t: Actor) -> void: fin = {h = h, t = t, a = h.facing + PI * 0.62 * (1.0 if randf() < 0.5 else -1.0), t0 = 0.0, big = t.radius > 0.8}
func release() -> void: fin = {}

func aim_point() -> Vector3:
	var a := global_position; var b := a - global_basis.z * 70.0; var q := PhysicsRayQueryParameters3D.create(a - global_basis.z * (arm + 0.4), b, 1 | 4); var r := get_world_3d().direct_space_state.intersect_ray(q); return r.position if r else b

func clear_from(p: Vector3, d: Vector3, l: float) -> float:
	var sp := get_world_3d().direct_space_state; var q := PhysicsShapeQueryParameters3D.new(); var s := SphereShape3D.new(); s.radius = 0.22; q.shape = s; q.transform = Transform3D(Basis(), p); q.motion = d * l; q.collision_mask = 64; var r := sp.cast_motion(q); return l * r[0]

func _process(dt: float) -> void:
	var real := dt / maxf(Engine.time_scale, 0.01); clock += real; trauma = maxf(0.0, trauma - real * 1.7); kick_v += (-kick_p * 260.0 - kick_v * 24.0) * real; kick_p += kick_v * real; pulse_f = lerpf(pulse_f, 0.0, 1.0 - exp(-real * 6.0))
	if scene or still or hero == null or not is_instance_valid(hero): if not scene: _shake_only()
	if scene or still or hero == null or not is_instance_valid(hero): return
	var m := Keys.aim(real); var sens: float = 0.0024 * G.opt.get("mouse", 1.0) * (0.6 if hero.aim_w > 0.5 else 1.0); yaw -= m.x * sens; pitch = clampf(pitch - m.y * sens * (-1.0 if G.opt.get("inv_y", false) else 1.0), -1.25, 0.85); idle_t = 0.0 if m.length() > 0.5 else idle_t + real
	if Keys.wheel != 0: zoom = clampf(zoom - Keys.wheel * 0.45, 2.4, 7.5); Keys.wheel = 0
	var hp := hero.get_global_transform_interpolated().origin; var tall := 1.5; var goal := hp + Vector3(0, tall, 0); var want := zoom; var f: float = G.opt.get("fov", 62.0)
	var L: Actor = hero.lock if hero.lock and is_instance_valid(hero.lock) else null
	if L:
		var to := L.global_position - hp; to.y = 0; var d := to.length(); var y := Actor.yaw_of(-to); if m.length() < 2.0: yaw = lerp_angle(yaw, y, 1.0 - exp(-real * 4.2)); pitch = lerpf(pitch, clampf(-0.14 - 0.5 / maxf(d, 2.0) + (L.tall - 1.8) * 0.05, -0.5, 0.25), 1.0 - exp(-real * 2.0))
		want = maxf(want, clampf(3.6 + d * 0.16 + L.tall * 0.55, 4.0, 9.5)); goal += to.normalized() * minf(d * 0.22, 1.6) + Vector3(0, clampf((L.tall - 1.8) * 0.25, 0.0, 1.2), 0)
	elif hero.st == "move" and hero.speed > 3.0 and idle_t > 1.2 and Keys.pad: yaw = lerp_angle(yaw, hero.facing + PI, 1.0 - exp(-real * 0.7))
	if hero.fighting(): want = maxf(want, zoom + 0.5)
	if hero.sprint: f += 5.0
	if hero.reap_t > 0.0: want += 0.8; f += 4.0
	side = lerpf(side, 0.62 if hero.aim_w > 0.1 else 0.0, 1.0 - exp(-real * 8.0)); if hero.aim_w > 0.1: want = 2.3; f -= 12.0
	pivot.x = lerpf(pivot.x, goal.x, 1.0 - exp(-real * 16.0)); pivot.z = lerpf(pivot.z, goal.z, 1.0 - exp(-real * 16.0)); pivot.y = lerpf(pivot.y, goal.y, 1.0 - exp(-real * 9.0)); if pivot.distance_to(goal) > 6.0: pivot = goal
	var b := Basis.from_euler(Vector3(pitch, yaw, 0)); var p := pivot + b.x * side; var len := want
	if fin.size() and is_instance_valid(fin.t): fin.t0 += real; var mid: Vector3 = (fin.h.chest() + fin.t.chest()) * 0.5; var a: float = fin.a + fin.t0 * 0.22; b = Basis.looking_at(-Vector3(sin(a), 0.16, cos(a)).normalized()); p = mid; len = 3.4 if not fin.big else 6.5; f -= 10.0; arm = lerpf(arm, len, 1.0 - exp(-real * 7.0))
	var free := clear_from(p, b.z, len); arm = minf(free, arm) if free < arm - 0.02 else lerpf(arm, free, 1.0 - exp(-real * 5.0)); arm = maxf(arm, 0.35); var at := p + b.z * arm
	if G.region and G.region is Region: at.y = maxf(at.y, G.region.h(at.x, at.z) + 0.25)
	global_transform = Transform3D(b, at); fov = lerpf(fov, clampf(f + pulse_f, 25.0, 100.0), 1.0 - exp(-real * 9.0)); _shake_only()
	var close := at.distance_to(hp + Vector3(0, 1.3, 0)); if hero.st != "dodge" and hero.st != "cast" and hero.st != "hold": hero.body.fx_set("seen", clampf((close - 0.55) / 0.6, 0.0, 1.0))

func _shake_only() -> void:
	var s := trauma * trauma; if s > 0.0005: rotation += Vector3(sin(clock * 47.0) + sin(clock * 31.0 + 1.0), sin(clock * 41.0 + 2.0) + sin(clock * 29.0), sin(clock * 37.0 + 4.0)) * s * 0.018; position += Vector3(sin(clock * 53.0), sin(clock * 43.0 + 1.0), 0) * s * 0.05
	if kick_p.length() > 0.0005: position += kick_p * 0.12

func focus(d := 0.0, w := 1.5) -> void:
	attr.dof_blur_far_enabled = d > 0.0; if d > 0.0: attr.dof_blur_far_distance = d + w; attr.dof_blur_far_transition = d * 1.2 + 1.0; attr.dof_blur_amount = 0.06
