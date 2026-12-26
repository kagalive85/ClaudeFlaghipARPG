extends SkeletonModifier3D
## Procedural layer on top of the clips: gaze, aim bend, hit jolts, foot planting and lean.

var body: Body
var look_to: Node3D
var look_at_point := Vector3.INF
var look_w := 0.0
var gaze := Vector2.ZERO
var face := Vector3.BACK   # where the nose points in the end (the tests read it)
var chest := 0.167        # the share of a glance that the chest takes
var held := Vector2.ZERO  # how the clip itself holds the head
var spot := Vector3.INF   # what the eyes are on
var sight := Vector2.ZERO # where they point, seen from the head
var dart := Vector2.ZERO
var dart_t := 0.0
var aim := 0.0            # radians, positive looks up
var aim_w := 0.0
var jolt := Vector3.ZERO  # springy chest rotation, set by hits
var jolt_v := Vector3.ZERO
var lean := Vector2.ZERO
var plant := false        # foot placement on uneven ground
var drop := 0.0
var foot := {"l": 0.0, "r": 0.0}
var tilt := {"l": Vector3.UP, "r": Vector3.UP}
var ix := {}
var speak := 0.0          # how far the mouth is open; heads are never quite still while they talk
var spoken := 0.0
var lively := 0.0
var clock := randf() * 50.0
var nod_t := 9.0
var nod_no := false
## A small yes, or a small no.
func nod(no := false) -> void: nod_t = 0.0; nod_no = no

func setup(b: Body) -> void:
	body = b; for n in ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head", "eye_l", "eye_r", "thigh_l", "calf_l", "foot_l", "thigh_r", "calf_r", "foot_r"]: ix[n] = b.bones.get(n, -1)

func hit(dir: Vector3, power: float) -> void: var d := body.global_basis.inverse() * dir; jolt_v += Vector3(d.z, 0.0, -d.x) * power * 9.0 + Vector3(0, randf_range(-1, 1) * power * 4.0, 0)

func turn(sk: Skeleton3D, bone: int, q: Quaternion) -> void:
	if bone < 0: return
	var g := sk.get_bone_global_pose(bone); var p := sk.get_bone_parent(bone); var pg := sk.get_bone_global_pose(p) if p >= 0 else Transform3D(); sk.set_bone_pose_rotation(bone, (pg.basis.get_rotation_quaternion().inverse() * q * g.basis.get_rotation_quaternion()).normalized())

func _process_modification_with_delta(dt: float) -> void:
	var sk := get_skeleton(); if sk == null or body == null: return
	jolt_v += (-jolt * 190.0 - jolt_v * 15.0) * dt; jolt += jolt_v * dt; jolt = jolt.limit_length(0.7)
	if jolt.length() > 0.003: var q := Quaternion(jolt.normalized(), jolt.length() * 0.45); turn(sk, ix.spine_01, q); turn(sk, ix.spine_03, q); turn(sk, ix.neck_01, Quaternion(-jolt.normalized(), jolt.length() * 0.35))
	if lean.length() > 0.003: turn(sk, ix.pelvis, Quaternion(Vector3.RIGHT, lean.y) * Quaternion(Vector3.BACK, -lean.x))
	if aim_w > 0.01 and absf(aim) > 0.01: for b in ["spine_01", "spine_02", "spine_03"]: turn(sk, ix[b], Quaternion(Vector3.RIGHT, -aim * aim_w / 3.0))
	if plant: _feet(sk, dt)
	_gaze(sk, dt)
	if nod_t < 1.1: nod_t += dt; var u := clampf(nod_t / 1.1, 0.0, 1.0); var k := sin(u * PI); var q := Quaternion(Vector3.UP, sin(u * TAU * 1.5) * k * 0.20) if nod_no else Quaternion(Vector3.RIGHT, sin(u * TAU * 1.5) * k * 0.13 + k * 0.03); turn(sk, ix.neck_01, Quaternion.IDENTITY.slerp(q, 0.4)); turn(sk, ix.head, q)
	lively = lerpf(lively, 1.0 if speak > 0.02 else 0.0, 1.0 - exp(-dt * (6.0 if speak > 0.02 else 0.8))); spoken = lerpf(spoken, speak, 1.0 - exp(-dt * 10.0))
	if lively > 0.01: clock += dt; var c := clock; turn(sk, ix.head, Quaternion(Vector3.UP, sin(c * 1.13) * 0.045 * lively) * Quaternion(Vector3.RIGHT, -spoken * 0.055 + sin(c * 1.9 + 1.0) * 0.024 * lively) * Quaternion(Vector3.BACK, sin(c * 0.81 + 2.0) * 0.035 * lively)); turn(sk, ix.spine_03, Quaternion(Vector3.UP, sin(c * 0.61) * 0.030 * lively))
	_eyes(sk, dt); _solid(sk)

## The skin has to know where the head is, so that light from behind it does not shine through to the lips.
var faces := []
var skull := -1.0
func _solid(sk: Skeleton3D) -> void:
	if ix.head < 0 or skull == 0.0: return
	if skull < 0.0:
		skull = 0.0
		for m in body.meshes: if is_instance_valid(m) and String(m.name).begins_with("face"): faces.append(m); skull = maxf(0.0, m.mesh.get_aabb().end.y - sk.get_bone_global_rest(ix.head).origin.y)
		if skull == 0.0 or skull > 0.6: skull = 0.0; return
	var h := sk.get_bone_global_pose(ix.head); var q := h.basis.get_rotation_quaternion() * sk.get_bone_global_rest(ix.head).basis.get_rotation_quaternion().inverse(); var c: Vector3 = sk.global_transform * (h.origin + q * Vector3(0, 0.27, 0.06) * skull)
	for m in faces: if is_instance_valid(m): m.set_instance_shader_parameter("head_c", Vector4(c.x, c.y, c.z, skull * 0.92))

static func angles(v: Vector3) -> Vector2: return Vector2(atan2(v.x, v.z), atan2(v.y, Vector2(v.x, v.z).length()))

## The head turns most of the way, counting from how the clip already holds it: somebody who kneels with a bowed head looks up at whoever is speaking.
func _gaze(sk: Skeleton3D, dt: float) -> void:
	if ix.head < 0: return
	var pt := look_at_point; if is_instance_valid(look_to): pt = look_to.head() if look_to is Actor else look_to.global_position
	var H := sk.get_bone_global_pose(ix.head); var own := angles(H.basis.get_rotation_quaternion() * sk.get_bone_global_rest(ix.head).basis.get_rotation_quaternion().inverse() * Vector3.BACK)
	if absf(own.y) > 1.0 or absf(own.x) > 1.4: own = Vector2.ZERO   # lying down
	held = held.lerp(own, 1.0 - exp(-dt * 2.5)); spot = Vector3.INF
	var want := Vector2.ZERO; var w := 0.0
	if pt.is_finite():
		want = angles(body.global_basis.inverse() * (pt - sk.global_transform * H.origin - Vector3(0, 0.08, 0)))
		if absf(want.x) < 1.75: w = 1.0; spot = pt; want.x = clampf(want.x, -1.05, 1.05); want.y = clampf(want.y, -1.0, 0.7)
		else: want = Vector2.ZERO
	look_w = lerpf(look_w, w, 1.0 - exp(-dt * 5.0)); gaze = gaze.lerp(want, 1.0 - exp(-dt * 6.5))
	if look_w < 0.01: return
	var a := Vector2((gaze.x - held.x) * 0.84, clampf((gaze.y - held.y) * (0.84 if gaze.y < held.y else 0.62), -0.5, 0.45)) * look_w
	chest = lerpf(chest, 0.0 if body.repose != "" else 0.167, 1.0 - exp(-dt * 4.0))   # hands that rest on somebody do not move with a glance
	for p in [["spine_03", chest], ["neck_01", 0.357 + (0.167 - chest) * 0.45], ["head", 0.476 + (0.167 - chest) * 0.55]]: turn(sk, ix[p[0]], Quaternion(Vector3.UP, a.x * p[1]) * Quaternion(Vector3.RIGHT, -a.y * p[1]))

## The eyes do the rest from wherever the head has ended up, and are never quite still.
func _eyes(sk: Skeleton3D, dt: float) -> void:
	if ix.eye_l < 0 or ix.eye_r < 0: return
	var R := sk.get_bone_global_pose(ix.head).basis.get_rotation_quaternion() * sk.get_bone_global_rest(ix.head).basis.get_rotation_quaternion().inverse()
	face = R * Vector3.BACK; dart_t -= dt; if dart_t < 0.0: dart_t = randf_range(0.5, 2.4); dart = Vector2(randf_range(-0.05, 0.05), randf_range(-0.025, 0.02))
	var e := dart
	if spot.is_finite():
		var mid := (sk.get_bone_global_pose(ix.eye_l).origin + sk.get_bone_global_pose(ix.eye_r).origin) * 0.5; var v := angles(R.inverse() * (sk.global_transform.affine_inverse() * spot - mid))
		e += Vector2(clampf(v.x, -0.42, 0.42), clampf(v.y, -0.24, 0.20)) * look_w
	sight = sight.lerp(e, 1.0 - exp(-dt * 24.0)); var q := R * Quaternion(Vector3.UP, sight.x) * Quaternion(Vector3.RIGHT, -sight.y) * R.inverse()
	for n in ["eye_l", "eye_r"]: turn(sk, ix[n], q)

func _feet(sk: Skeleton3D, dt: float) -> void:
	var sp := body.get_world_3d().direct_space_state; var gt := sk.global_transform; var base := body.global_position.y; var low := 0.0; var h := {}
	for s in ["l", "r"]:
		var f := gt * sk.get_bone_global_pose(ix["foot_" + s]).origin; var q := PhysicsRayQueryParameters3D.create(Vector3(f.x, base + 0.55, f.z), Vector3(f.x, base - 0.31, f.z), 1); var r := sp.intersect_ray(q); var y: float = clampf(r.position.y - base, -0.30, 0.42) if r else 0.0   # past the edge of a high step the foot stays level with the other
		foot[s] = lerpf(foot[s], y, 1.0 - exp(-dt * 14.0)); tilt[s] = (tilt[s] as Vector3).lerp(r.normal if r and r.normal.y > 0.6 else Vector3.UP, 1.0 - exp(-dt * 10.0)).normalized(); low = minf(low, foot[s])
	drop = lerpf(drop, low, 1.0 - exp(-dt * 12.0)); var pg := sk.get_bone_global_pose(ix.pelvis); var par := sk.get_bone_global_pose(sk.get_bone_parent(ix.pelvis)); pg.origin.y += drop; sk.set_bone_pose_position(ix.pelvis, par.affine_inverse() * pg.origin)
	for s in ["l", "r"]:
		var a := sk.get_bone_global_pose(ix["thigh_" + s]); var b := sk.get_bone_global_pose(ix["calf_" + s]); var c := sk.get_bone_global_pose(ix["foot_" + s]); var lift := maxf(0.0, c.origin.y - drop - 0.16); var k := clampf(1.0 - lift * 3.0, 0.0, 1.0); var goal := c.origin + Vector3(0, -drop + foot[s] * k, 0)
		if absf(foot[s] - drop) < 0.004 and tilt[s].y > 0.999: continue
		var l1 := a.origin.distance_to(b.origin); var l2 := b.origin.distance_to(c.origin); var to := goal - a.origin; var d := clampf(to.length(), 0.05, (l1 + l2) * 0.998); var n := (b.origin - a.origin).cross(c.origin - b.origin); if n.length() < 0.0005: n = Vector3.RIGHT
		n = n.normalized(); var dir := to.normalized(); var ca := clampf((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1); var kdir := Quaternion(n, -acos(ca)) * dir; turn(sk, ix["thigh_" + s], Quaternion((b.origin - a.origin).normalized(), kdir)); b = sk.get_bone_global_pose(ix["calf_" + s]); var c2 := sk.get_bone_global_pose(ix["foot_" + s])
		turn(sk, ix["calf_" + s], Quaternion((c2.origin - b.origin).normalized(), (a.origin + dir * d - b.origin).normalized())); var up: Vector3 = gt.basis.inverse() * tilt[s]; var fg := sk.get_bone_global_pose(ix["foot_" + s]); var pb := sk.get_bone_global_pose(sk.get_bone_parent(ix["foot_" + s])); var want := Quaternion(Vector3.UP, up).slerp(Quaternion.IDENTITY, 1.0 - k) * c.basis.get_rotation_quaternion(); sk.set_bone_pose_rotation(ix["foot_" + s], (pb.basis.get_rotation_quaternion().inverse() * want).normalized())
