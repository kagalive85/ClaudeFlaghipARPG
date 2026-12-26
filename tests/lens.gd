extends RefCounted
## Looks through every camera a scene sets up: somebody in the lens or in the way, a wall in between, the lens inside something or under the ground.
static var told := {}
static var n := 0
static func watch(d: Director) -> void: d.on_shot = check.bind(d)

static func check(what: String, d: Director) -> void:
	n += 1; var s: Dictionary = d.shot; if s.is_empty() or G.main == null: return
	var who: Actor = s.get("lit") if is_instance_valid(s.get("lit")) else null; var but := [who]
	if what.begins_with("over") or what.begins_with("two"): var a := what.split(" "); but += [d._find(a[1]), d._find(a[2]) if a.size() > 2 else d._facing(a[1])]
	if what.begins_with("cam"): for a in d.acts.values(): if is_instance_valid(a) and a is Actor and Geometry3D.get_closest_point_to_segment(d._head_of(a), s.p0, s.p0 + (s.l0 - s.p0) * 1.6).distance_to(s.p0) > 0.9: but.append(a)   # whoever stands well in front is meant to be seen
	var sp: PhysicsDirectSpaceState3D = G.cam.get_world_3d().direct_space_state
	for i in 2:
		var p: Vector3 = s["p%d" % i]; var l: Vector3 = s["l%d" % i]; var bad := []
		var c := d._crowded(p, l, but); if c: bad.append("%s stands in the way" % (d.acts.find_key(c)))
		var q := PhysicsShapeQueryParameters3D.new(); var b := SphereShape3D.new(); b.radius = 0.06; q.shape = b; q.transform.origin = p; q.collision_mask = 1 | 64; var inside: Array = sp.intersect_shape(q, 1)
		if inside.size(): bad.append("the lens is inside %s at %s" % [inside[0].collider.name, p.snapped(Vector3.ONE * 0.1)])
		var r: Dictionary = sp.intersect_ray(PhysicsRayQueryParameters3D.create(p, l, 1 | 64)); if r and r.position.distance_to(l) > 0.45 and p.distance_to(l) > 0.6: bad.append("something %.1f m before the lens hides what is %.1f m away" % [r.position.distance_to(p), p.distance_to(l)])
		var g: float = G.main.floor_at(p + Vector3(0, 0.6, 0)); if p.y < g + 0.08: bad.append("the lens is %.2f above the ground" % (p.y - g))
		for m in bad: var k := "%s | %s | %s" % [d.node, what.left(60), m]; if not told.has(k): told[k] = 1; print("LENS ", k)
