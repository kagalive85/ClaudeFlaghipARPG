extends Node3D
## Does a leg come through a skirt? Moves people through whole clips and writes down where cloth and legs really are; tests/hemfit.py works out
## whether any cloth lies between a leg's bone and that leg's own surface.
## godot --headless --fixed-fps 60 --path . tests/hemfit.tscn -- OUTDIR who[:suit],who… clip,clip…   (clip! = a move that is played once, watched from its first frame) and then   python3 tests/hemfit.py OUTDIR
const SHOTS := 12
var now := []   # the finished pose; it exists only while the skeleton reports it
func _ready() -> void: _go.call_deferred()
func _keep(sk: Skeleton3D) -> void:
	now = []; for i in sk.get_bone_count(): now.append(sk.get_bone_global_pose(i))

func _go() -> void:
	var a := OS.get_cmdline_user_args(); DirAccess.make_dir_recursive_absolute(a[0])
	for w in a[1].split(","):
		var q := w.split(":"); var b: Body = Body.create(q[0]); add_child(b); if q.size() > 1: for s in ["head", "chest", "hands", "legs", "feet"]: b.wear(s, q[1])
		b.skel.skeleton_updated.connect(_keep.bind(b.skel)); var parts := _parts(b); var f := FileAccess.open(a[0] + "/" + w.replace(":", "-") + ".bin", FileAccess.WRITE); var names := []
		f.store_32(parts[0].size()); f.store_32(parts[1].size()); f.store_32(parts[2].size()); f.store_buffer(PackedInt32Array(parts[2]).to_byte_array()); f.store_32(SHOTS * a[2].split(",").size())
		for c in a[2].split(","):
			var once: bool = c.ends_with("!"); b.play("idle", {blend = 0.05}); for i in 30: await get_tree().process_frame
			b.play(c.trim_suffix("!"), {blend = 0.05}); for i in (0 if once else 50): await get_tree().process_frame
			for k in SHOTS:
				for i in 5: await get_tree().process_frame
				var P := PackedVector3Array(); var A := PackedVector3Array(); for e in parts[0]: P.append(_at(now, e[0])); A.append(_axis(b, now, P[-1]))
				var C := PackedVector3Array(); for e in parts[1]: C.append(_at(now, e))
				f.store_buffer(P.to_byte_array()); f.store_buffer(A.to_byte_array()); f.store_buffer(C.to_byte_array())
		for e in parts[0]: names.append(e[1])
		f.store_buffer("\n".join(names).to_utf8_buffer()); f.close(); b.queue_free(); await get_tree().process_frame
	print("FITDONE"); get_tree().quit()

## The nearest point on the bones of the legs.
func _axis(b: Body, pose: Array, p: Vector3) -> Vector3:
	var best := Vector3.ZERO; var d := 9.0
	for s in ["l", "r"]: for q in [["thigh_", "calf_"], ["calf_", "foot_"], ["foot_", "ball_"]]: var x := Geometry3D.get_closest_point_to_segment(p, pose[b.bones[q[0] + s]].origin, pose[b.bones[q[1] + s]].origin); if x.distance_to(p) < d: d = x.distance_to(p); best = x
	return best

## Points of the legs [[bone, point, weight]…, material], points of the cloth, and the triangles between those.
func _parts(b: Body) -> Array:
	var leg := []; var cloth := []; var tri := []; var sk := b.skel; var kind := {}
	for i in sk.get_bone_count(): var n := sk.get_bone_name(i); kind[i] = 1 if n.begins_with("thigh") or n.begins_with("calf") or n.begins_with("foot") or n.begins_with("ball") else 2 if n.begins_with("skirt_") or n.begins_with("coat_") else 0
	for mi in sk.find_children("*", "MeshInstance3D", true, false):
		if mi.is_queued_for_deletion() or mi.skin == null: continue
		var bind := []; var bone := PackedInt32Array()
		for i in mi.skin.get_bind_count(): bind.append(mi.skin.get_bind_pose(i)); var bi: int = mi.skin.get_bind_bone(i); bone.append(bi if bi >= 0 else sk.find_bone(mi.skin.get_bind_name(i)))
		for s in mi.mesh.get_surface_count():
			var A: Array = mi.mesh.surface_get_arrays(s); var V: PackedVector3Array = A[Mesh.ARRAY_VERTEX]; var J: PackedInt32Array = A[Mesh.ARRAY_BONES]; var W: PackedFloat32Array = A[Mesh.ARRAY_WEIGHTS]; var per := J.size() / maxi(V.size(), 1); var m: Material = mi.mesh.surface_get_material(s); var nm := m.resource_name if m else "?"; var at := {}
			for v in V.size():
				var l := 0.0; var c := 0.0
				for k in per: var x: int = kind.get(bone[J[v * per + k]], 0); if x == 1: l += W[v * per + k]
				for k in per: var x: int = kind.get(bone[J[v * per + k]], 0); if x == 2: c += W[v * per + k]
				if l < 0.6 and c < 0.35 or l >= 0.6 and v % 3: continue
				var e := []; for k in per: if W[v * per + k] > 0.01: e.append([bone[J[v * per + k]], bind[J[v * per + k]] * V[v], W[v * per + k]])
				if l >= 0.6: leg.append([e, nm])
				else: at[v] = cloth.size(); cloth.append(e)
			if at.size() == 0: continue
			var I: PackedInt32Array = A[Mesh.ARRAY_INDEX]
			for t in range(0, I.size(), 3): if at.has(I[t]) and at.has(I[t + 1]) and at.has(I[t + 2]): tri.append_array([at[I[t]], at[I[t + 1]], at[I[t + 2]]])
	return [leg, cloth, tri]

func _at(pose: Array, e: Array) -> Vector3:
	var p := Vector3.ZERO; for x in e: p += (pose[x[0]] as Transform3D) * (x[1] as Vector3) * float(x[2])
	return p
