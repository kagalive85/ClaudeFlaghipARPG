class_name Actor
extends CharacterBody3D
## Anything alive: position, health, poise, statuses and being hit. Hero, Wren, townsfolk and foes build on this.

static var all: Array[Actor] = []
static var rate := 1.0             # how fast everyone but the hero moves (perfect dodge, Reaping Hour)
const GRAV := 21.0

var body: Body
var team := 1                      # 0 hero's side, 1 foes, 2 bystanders
var facing := 0.0
var hp := 100.0
var max_hp := 100.0
var poise := 50.0
var max_poise := 50.0
var lvl := 1
var radius := 0.36
var tall := 1.8
var title := ""
var st := "idle"
var st_t := 0.0
var status := {}                   # kind -> {t, pow, n}
var immune := {}                   # kind -> seconds
var stop_t := 0.0                  # hit-stop left
var dead := false
var push := Vector3.ZERO           # knockback that fades
var parts := []                    # [[bone, radius], ...] for large bodies
var wet := false
var mark_t := 0.0                  # Wren's mark
var hits_taken := 0

func _enter_tree() -> void: all.append(self)
func _exit_tree() -> void: all.erase(self)

func setup(r: float, h: float, layer: int, mask: int) -> void:
	radius = r; tall = h; var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = r; s.height = maxf(h, r * 2.0 + 0.02); c.shape = s; c.position.y = s.height * 0.5; c.name = "Shape"; add_child(c)
	collision_layer = layer; collision_mask = mask; floor_snap_length = 0.45; floor_max_angle = deg_to_rad(52); floor_constant_speed = true; safe_margin = 0.02

## How far off the ground it hangs: things in the air are out of a sword's reach.
func aloft() -> float: return 0.0
func chest() -> Vector3: return global_position + Vector3(0, tall * 0.62 + aloft(), 0)
func head() -> Vector3: return body.bone_at("head") + Vector3(0, 0.12, 0) if body and body.bones.has("head") else global_position + Vector3(0, tall * 0.95, 0)
func dir() -> Vector3: return Vector3(sin(facing), 0, cos(facing))
func flat_to(p: Vector3) -> Vector3: var d := p - global_position; d.y = 0; return d
func dist(a: Node3D) -> float: return flat_to(a.global_position).length()
static func yaw_of(d: Vector3) -> float: return atan2(d.x, d.z)
func face(p: Vector3) -> void: facing = yaw_of(flat_to(p))
func turn(y: float, speed: float, dt: float) -> void: facing = lerp_angle(facing, y, 1.0 - exp(-speed * dt))
func go(s: String) -> void: st = s; st_t = 0.0
func has(k: String) -> bool: return status.has(k)
func alive() -> bool: return not dead and is_inside_tree()
func hostile(o: Actor) -> bool: return o.team != 2 and team != 2 and o.team != team

## Nearest point of this body to p, with its thickness: used by every weapon and blast.
func gap(p: Vector3) -> float:
	var a := global_position + Vector3(0, aloft(), 0); var y := clampf(p.y, a.y + radius, a.y + maxf(tall - radius, radius)); var d := p.distance_to(Vector3(a.x, y, a.z)) - radius
	for q in parts: if body: d = minf(d, p.distance_to(body.bone_at(q[0])) - q[1])
	return d

static func near(p: Vector3, r: float, side: int) -> Array[Actor]:
	var o: Array[Actor] = []
	for a in all: if a.alive() and a.team != side and a.team != 2 and a.gap(p) <= r: o.append(a)
	return o

static func in_cone(src: Actor, reach: float, half: float, tall_ok := 2.6) -> Array[Actor]:
	var o: Array[Actor] = []; var f := src.dir(); var p := src.global_position
	for a in all:
		if a == src or not a.alive() or not src.hostile(a): continue
		var best := INF; var ang := 0.0; var pts := [[a.global_position + Vector3(0, a.aloft() if a.aloft() > 2.0 else 0.0, 0), a.radius, a.tall]]; for q in a.parts: var b := a.body.bone_at(q[0]); pts.append([b - Vector3(0, q[1], 0), q[1], q[1] * 2.0])
		for q in pts:
			var d: Vector3 = q[0] - p; var dy := d.y; d.y = 0; var l: float = d.length() - q[1]; if dy > tall_ok or dy < -q[2] - 1.4 or l > reach: continue
			var w := absf(f.angle_to(d.normalized())) if d.length() > 0.2 else 0.0; w -= atan2(q[1], maxf(d.length(), 0.3)); if w < half and l < best: best = l; ang = w
		if best < INF: o.append(a)
	return o

# ------------------------------------------------------------------ statuses
const TIMES := {"burn": 4.0, "chill": 5.0, "frozen": 2.4, "shock": 5.0, "rot": 6.0, "bleed": 5.0, "slow": 2.0, "held": 2.2, "afraid": 3.0, "blind": 4.0}
func afflict(k: String, pow_ := 1.0, t := -1.0, src: Actor = null) -> void:
	if dead or immune.get(k, 0.0) > 0.0: return
	var long: float = t if t > 0.0 else TIMES.get(k, 4.0) * (1.0 + (0.25 * Skills.rank("linger") if src == G.hero and k in ["burn", "chill", "shock"] else 0.0)); var s: Dictionary = status.get(k, {t = 0.0, pow = 0.0, n = 0, tick = 0.0}); s.t = maxf(s.t, long); s.pow = maxf(s.pow, pow_) if k != "chill" else s.pow + pow_; s.n = mini(s.n + 1, 5); s.src = src
	if not status.has(k): Vfx.status(self, k, true)
	status[k] = s
	if k == "chill" and s.pow >= 100.0: status.erase("chill"); Vfx.status(self, "chill", false); freeze(2.4)

func freeze(t: float) -> void: afflict("frozen", 1.0, t)
func cure(k: String) -> void: if status.has(k): status.erase(k); Vfx.status(self, k, false)

func tick_status(dt: float) -> void:
	for k in immune.keys(): immune[k] -= dt; if immune[k] <= 0.0: immune.erase(k)
	if mark_t > 0.0: mark_t -= dt
	for k in status.keys():
		if not status.has(k): continue      # a boss that changes has just shaken everything off
		var s: Dictionary = status[k]; s.t -= dt; s.tick += dt
		if k in ["burn", "rot", "bleed"] and s.tick >= 0.5:
			s.tick -= 0.5; var d: float = s.pow * 0.5 * (s.n if k == "bleed" else 1); suffer(d, k, s.get("src"))
			if dead: return
		if s.t <= 0.0: status.erase(k); Vfx.status(self, k, false); if k == "frozen": immune["frozen"] = 5.0; immune["chill"] = 5.0; thaw()

func thaw() -> void: pass
func suffer(_d: float, _k: String, _src) -> void: pass
func slowed() -> float: return (0.62 if status.has("chill") else 1.0) * (0.6 if status.has("slow") else 1.0) * (0.0 if status.has("frozen") else 1.0)

## h: {src, dmg, kind, poise, push: Vector3, launch, crit, at: Vector3, heavy, status: {kind: power}, tag}
func take(_h: Dictionary) -> void: pass

func pause(t: float) -> void: stop_t = maxf(stop_t, t)

# ------------------------------------------------------------------ movement
func ground(p: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3(0, 1.6, 0), p + Vector3(0, -30, 0), 1); var r := get_world_3d().direct_space_state.intersect_ray(q); return r.position.y if r else p.y

func move(v: Vector3, dt: float) -> void:
	push = push.move_toward(Vector3.ZERO, dt * (14.0 + push.length() * 4.0)); velocity.x = v.x + push.x; velocity.z = v.z + push.z
	if not is_on_floor(): velocity.y -= GRAV * dt
	elif velocity.y < 0.0: velocity.y = -0.5
	move_and_slide()
	if global_position.y < -60.0: rescue()

func rescue() -> void: if G.region: global_position = G.region.at(global_position.x, global_position.z) + Vector3(0, 1, 0); velocity = Vector3.ZERO

func show_facing() -> void: body.rotation.y = facing

func clear_line(p: Vector3, mask := 1) -> bool:
	var q := PhysicsRayQueryParameters3D.create(chest(), p, mask); q.exclude = [get_rid()]; return get_world_3d().direct_space_state.intersect_ray(q).is_empty()
