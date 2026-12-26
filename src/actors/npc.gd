class_name Npc
extends Actor
## Someone who lives here. Stands, works, sits, turns to look at you, and talks when asked.

static var list: Array[Npc] = []
var who := ""
var pose := "idle"
var node := ""                 # story node to play
var held := false
var home_yaw := 0.0
var walk_to := []              # points to stroll between
var wp := 0
var speed := 0.0
var wait := 0.0
var still := false
var shown := true              # false while the world file says this person is not here yet
var seat := false
var iced := 0.0                # a guest caught in the middle of a gesture, under ice

func _init() -> void: team = 2
func _enter_tree() -> void: super(); list.append(self)
func _exit_tree() -> void: super(); list.erase(self)

static func make(w: String, model: String, o := {}) -> Npc:
	var n := Npc.new(); n.who = w; n.iced = o.get("freeze", 0.0); n.name = w; n.title = o.get("title", w.capitalize()); n.pose = o.get("pose", "idle"); n.node = o.get("node", ""); n.walk_to = o.get("path", []); n.still = o.get("still", false)
	n.set_meta("model", model); n.set_meta("salt", o.get("salt", 0)); n.set_meta("dye", o.get("dye", w)); return n

func _ready() -> void:
	if body: return
	var mo: String = get_meta("model"); setup(0.30, 1.75, 0 if still else 8, 1); var bo := Bestiary.rig_of(mo); bo.dye = Looks.of(get_meta("dye", who), mo, get_meta("salt", 0)); body = Body.create(mo, bo); body.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(body); body.fx.plant = not still and body.family == "human"
	settle()

func settle() -> void:
	seat = pose.begins_with("sit") or pose.begins_with("lie") or pose.begins_with("propped") or pose.begins_with("kneel")
	if iced > 0.0: body.play(pose, {hold = true, blend = 0.001, from = iced * body.length(pose), speed = 0.0001}); body.fx_set("frost", 0.62); body.fx.plant = false; held = true; return
	if pose != "idle" and pose != "": body.play(pose, {hold = true, blend = 0.3, from = randf() * 0.5})
	else: body.stop(0.3)

func place(p: Vector3, yaw: float) -> void: global_position = p; facing = yaw; home_yaw = yaw; reset_physics_interpolation()

func _process(_dt: float) -> void: if body: body.rotation.y = facing
func _physics_process(dt: float) -> void:
	if held or body == null: return
	var h := G.hero as Hero; var near_ := h != null and dist(h) < 6.0; var far_ := h != null and global_position.distance_squared_to(h.global_position) > 80.0 * 80.0; body.set_process(not far_); visible = shown and (not far_ or held or not h.is_inside_tree()); if far_ or not shown: return
	if near_ and absf(angle_difference(facing, yaw_of(flat_to(h.global_position)))) < 1.7: body.fx.look_to = h
	else: body.fx.look_to = null
	if walk_to.size() and pose == "idle" and not (near_ and dist(h) < 2.6): _stroll(dt); return
	speed = lerpf(speed, 0.0, 1.0 - exp(-dt * 8.0)); body.move_blend(Vector2(0, speed)); if not still: move(dir() * speed, dt)
	if near_ and not seat and pose == "idle" and dist(h) < 3.4: turn(yaw_of(flat_to(h.global_position)), 2.5, dt)
	elif not seat and pose == "idle" and walk_to.is_empty(): turn(home_yaw, 1.2, dt)

func _stroll(dt: float) -> void:
	wait -= dt; if wait > 0.0: speed = lerpf(speed, 0.0, 1.0 - exp(-dt * 6.0))
	else:
		var to := flat_to(walk_to[wp]); if to.length() < 0.7: wp = (wp + 1) % walk_to.size(); wait = randf_range(3.0, 9.0)
		else: turn(yaw_of(to), 4.0, dt); speed = lerpf(speed, 1.25, 1.0 - exp(-dt * 4.0))
	move(dir() * speed, dt); body.move_blend(Vector2(0, speed))

func lend(on: bool) -> void:
	held = on; speed = 0.0; velocity = Vector3.ZERO; body.move_blend(Vector2.ZERO); body.fx.look_to = null
	visible = shown or on; body.set_process(true)   # somebody called from the far end of the valley may still be asleep
	if on: body.stop(0.25)
	else: settle()

func take(_h: Dictionary) -> void: pass
