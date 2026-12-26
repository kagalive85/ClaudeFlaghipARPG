extends SkeletonModifier3D
## Keeps skirts and coat tails outside the legs. The springs decide how cloth swings; this decides how far out it has to be:
## every chain is moved outwards until the ring of chains holds both legs, the way real cloth is held off by a knee.
## A ring of straight pieces of cloth holds a leg when every piece does, so a chain asks for the needs of the two pieces
## it carries: the legs' extent along the pieces' normals, divided by the cosine of half the angle between two chains.

const LEG := [["thigh_", "calf_", 0.45, 0.090, 1.2], ["calf_", "", 0.0, 0.076, 1.2], ["calf_", "foot_", 0.35, 0.082, 2.0], ["calf_", "foot_", 0.75, 0.078, 3.0], ["foot_", "", 0.0, 0.080, 4.0], ["ball_", "", 0.0, 0.070, 4.0]]   # …, how little it says about the cloth above it
const FAR := 26.0
var chains := []               # [bones, own direction, normal of the piece to the left, to the right, lengths]
var floor_y := -9.0
var capes := []                # the same for a cape, which has to clear the skirt as well
var pelvis := -1
var unrest := Basis()
var share := 1.0
var legs := []                 # [bone a, bone b or -1, share, radius, slope, used from a distance too]

func setup(b: Body, tip: float) -> bool:
	var sk := b.skel; pelvis = b.bones.get("pelvis", -1); if pelvis < 0: return false
	var R := sk.get_bone_global_rest(pelvis); unrest = R.basis.orthonormalized().inverse(); var wide: float = 0.45 + 0.55 * b.size; var ring := 0
	for n in b.bones:
		if not n.ends_with("_0") or not (n.begins_with("skirt") or n.begins_with("coat") or n.begins_with("cloak")): continue
		var cape: bool = n.begins_with("cloak"); var r: String = n.trim_suffix("_0"); var L := PackedInt32Array(); var i := 0; if not cape: ring += 1
		while b.bones.has("%s_%d" % [r, i]): L.append(b.bones["%s_%d" % [r, i]]); i += 1
		var last := sk.get_bone_global_rest(L[-1]).origin; var out := last - R.origin; out.y = 0.0; if out.length() < 0.02: continue
		var len := PackedFloat32Array(); for k in L.size(): len.append(sk.get_bone_global_rest(L[k]).origin.distance_to(sk.get_bone_global_rest(L[k + 1]).origin) if k + 1 < L.size() else tip)
		(capes if cape else chains).append([L, out.normalized(), Vector3.ZERO, Vector3.ZERO, len, sk.get_bone_global_rest(L[-1]).basis.y.normalized(), last.y < 0.55 * b.size and not cape])
	if chains.is_empty() and capes.is_empty(): return false
	var half := PI / maxi(ring, 5); share = 1.0 / cos(half)
	for ch in chains: ch[2] = (ch[1] as Vector3).rotated(Vector3.UP, half); ch[3] = (ch[1] as Vector3).rotated(Vector3.UP, -half)
	for ch in capes: ch[2] = (ch[1] as Vector3).rotated(Vector3.UP, 0.27); ch[3] = (ch[1] as Vector3).rotated(Vector3.UP, -0.27)
	for s in ["l", "r"]:
		for q in LEG:
			var a: int = b.bones.get(q[0] + s, -1); if a >= 0: legs.append([a, b.bones.get(q[1] + s, -1) if q[1] != "" else -1, q[2], q[3] * wide + 0.008, q[4], q[0] == "calf_" and q[2] != 0.35 or q[0] == "ball_"])
	return not legs.is_empty()

func _process_modification_with_delta(_dt: float) -> void:
	var sk := get_skeleton(); var cam := sk.get_viewport().get_camera_3d()
	var far := cam.global_position.distance_squared_to(sk.global_position) if cam else 0.0
	if far > FAR * FAR: return
	# Everything is reckoned in the standing body's frame, so it holds for people who sit, lean or lie as well.
	var P := sk.get_bone_global_pose(pelvis); var turn := P.basis.orthonormalized() * unrest; var back := turn.inverse(); var c := P.origin; var S := PackedVector3Array(); var rad := PackedFloat32Array(); var say := PackedFloat32Array()
	for q in legs:
		if far > 100.0 and not q[5]: continue
		var a := sk.get_bone_global_pose(q[0]).origin
		if q[1] >= 0: a = a.lerp(sk.get_bone_global_pose(q[1]).origin, q[2])
		S.append(back * (a - c)); rad.append(q[3]); say.append(q[4])
	floor_y = 0.025 - c.y if turn.y.y > 0.8 else -9.0
	var under := PackedVector3Array()
	for ch in chains: _hold(sk, ch, S, rad, say, share, turn, back, c, under)
	if capes.is_empty(): return
	for p in under: S.append(p); rad.append(0.02); say.append(1.6)
	S.append(Vector3(0, 0.02, -0.02)); rad.append(0.17); say.append(1.6)
	for ch in capes: _hold(sk, ch, S, rad, say, 1.04, turn, back, c, under)

## Move one chain outwards until its cloth clears every ball in S. All reckoning is in the standing body's frame.
func _hold(sk: Skeleton3D, ch: Array, S: PackedVector3Array, rad: PackedFloat32Array, say: PackedFloat32Array, sh: float, turn: Basis, back: Basis, c: Vector3, out: PackedVector3Array) -> void:
	var L: PackedInt32Array = ch[0]; var u: Vector3 = ch[1]; var ul: Vector3 = ch[2]; var ur: Vector3 = ch[3]; var len: PackedFloat32Array = ch[4]; var n := L.size(); var m := S.size(); var G_ := []; var pts := PackedVector3Array(); var want := PackedFloat32Array(); want.resize(m)
	for b in L:
		var g := sk.get_bone_global_pose(b); G_.append(g.basis); pts.append(back * (g.origin - c))
	pts.append(pts[n - 1] + back * (G_[n - 1] as Basis).y.normalized() * len[n - 1]); var moved := false; var laid := false
	var most := -9.0
	for k in m: want[k] = (maxf(S[k].dot(ul), S[k].dot(ur)) + rad[k]) * sh; most = maxf(most, want[k])
	var near := 9.0; for j in range(1, n + 1): near = minf(near, pts[j].dot(u))
	if near > most * 1.12 and pts[n].y > floor_y and (not ch[6] or (pts[n] - pts[n - 1]).dot(ch[5]) > 0.956 * len[n - 1]):   # nothing can touch this chain
		for j in range(1, n + 1): out.append(pts[j])
		return
	for j in range(1, n + 1):
		var prev := pts[j - 1]; var v := pts[j] - prev; var l := len[j - 1]
		if moved: v = (v.normalized() + (prev - pts[j - 2]).normalized() * 0.4).normalized() * l; var lean := prev + v - pts[j]; for i in range(j, n + 1): pts[i] += lean   # pushed cloth keeps some of its slope below the push
		var y := pts[j].y; var r0 := prev.dot(u); var need := -9.0
		for k in m:
			var ky := S[k].y
			if ky <= y + 0.02: need = maxf(need, want[k] - maxf(y - ky - 0.05, 0.0) * say[k])
			elif ky < prev.y: var t := (prev.y - ky) / (prev.y - y); need = maxf(need, minf((want[k] - (1.0 - t) * r0) / maxf(t, 0.35), want[k] * 1.12))
		var vu := v.dot(u); var at := pts[j]
		if need - r0 - vu > 0.001:
			moved = true; var dx := clampf(need - r0, -l * 0.98, l * 0.98); var w := v - u * vu; w.y = minf(w.y, -0.05); w = w.normalized(); at = prev + u * dx + w * sqrt(l * l - dx * dx)
		# A hem that reaches the floor lies down on it, and a train follows along the ground.
		if at.y < floor_y:
			var h := clampf(prev.y - floor_y, 0.0, l * 0.98); var side := Vector3(at.x - prev.x, 0, at.z - prev.z); side = side.normalized() if side.length() > 0.03 else u; at = prev + side * sqrt(l * l - h * h) + Vector3.DOWN * h; moved = true; laid = j == n
		var shift := at - pts[j]; if shift.length_squared() > 0.000001: for i in range(j, n + 1): pts[i] += shift
	# The train is sewn to the last piece: tip that piece up and the whole train would stand on end.
	if ch[6] and not laid:
		var d := (pts[n] - pts[n - 1]).normalized(); var r: Vector3 = ch[5]; var ang := d.angle_to(r)
		if ang > 0.30: pts[n] = pts[n - 1] + r.slerp(d, 0.30 / ang) * len[n - 1]; moved = true
	for j in range(1, n + 1): out.append(pts[j])
	if not moved: return
	var parent := sk.get_bone_parent(L[0]); var pb := (sk.get_bone_global_pose(parent).basis if parent >= 0 else Basis()).get_rotation_quaternion()
	for j in n:
		var old: Basis = G_[j]; var was := old.y.normalized(); var now := turn * (pts[j + 1] - pts[j]).normalized(); var gq := old.get_rotation_quaternion(); var same := was.dot(now)
		if same < 0.99999 and same > -0.999: gq = Quaternion(was, now) * gq
		sk.set_bone_pose_rotation(L[j], (pb.inverse() * gq).normalized()); pb = gq
