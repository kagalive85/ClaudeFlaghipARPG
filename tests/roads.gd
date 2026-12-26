extends Node
## Walks along every road of every region and reports what blocks, trips or drowns a traveller. roads.tscn -- --test --bot [--only waiting]
func _ready() -> void:
	Boot.read(); G.bot = true; var main: Node = load("res://src/main.tscn").instantiate(); add_child(main); await get_tree().process_frame
	G.fresh(); G.s.lvl = 20; for q in ["prologue", "first_funeral"]: G.s.quests[q] = 10 if q == "prologue" else 9
	var only: String = Boot.args.get("only", ""); var bad := 0
	for r in ["stillwater", "amberwold", "waiting", "overbloom", "glassnoon", "evergold"]:
		if only != "" and not r in only.split(","): continue
		await main.travel(r, "", {quiet = true}); for i in 6: await get_tree().physics_frame
		bad += _region(r)
	print("ROADS %d places to look at" % bad); print("ROADSDONE"); get_tree().quit()

func _region(r: String) -> int:
	var sp := G.region.get_world_3d().direct_space_state; var cap := CapsuleShape3D.new(); cap.radius = 0.36; cap.height = 1.5; var n := 0; var total := 0.0
	for p in G.region.data.paths:
		var P := PackedVector2Array(); for q in p.pts: P.append(Vector2(q[0], q[1]))
		var L: Array[Vector2] = []; for i in P.size() - 1: var d := P[i].distance_to(P[i + 1]); var k := maxi(1, int(ceil(d / 0.5))); for j in k: L.append(P[i].lerp(P[i + 1], float(j) / k))
		L.append(P[-1]); total += L.size() * 0.5; var last := NAN; var runs := {}
		for i in L.size():
			var g := G.region.h(L[i].x, L[i].y); var top := (g if is_nan(last) else maxf(g, last)) + 2.2; var ray := PhysicsRayQueryParameters3D.create(Vector3(L[i].x, top, L[i].y), Vector3(L[i].x, top - 14.0, L[i].y), 1 | 8); ray.hit_from_inside = false; var hit := sp.intersect_ray(ray); var y: float = hit.position.y if hit else g; var why := ""
			if not is_nan(last) and absf(y - last) > 0.62: why = "step"
			elif G.region.water_at(L[i].x, L[i].y) - y > 0.9: why = "deep"
			else:
				var q := PhysicsShapeQueryParameters3D.new(); q.shape = cap; q.collision_mask = 1 | 8; q.transform = Transform3D(Basis(), Vector3(L[i].x, y + 0.62 + 0.75, L[i].y)); var hh := sp.intersect_shape(q, 2); if hh: why = "blocked by " + _who(hh[0].collider, L[i])
			last = y; if why == "": continue
			var key := why; if runs.has(key) and i - int(runs[key][1]) < 8: runs[key][1] = i; continue
			if runs.has(key): n += 1; _say(r, p, key, L, runs[key])
			runs[key] = [i, i, y]
		for key in runs: n += 1; _say(r, p, key, L, runs[key])
	print("ROADS %-10s %5.0f m of road, %d places" % [r, total, n]); return n

func _say(r: String, p: Dictionary, why: String, L: Array[Vector2], a: Array) -> void:
	var u := L[a[0]]; var v := L[a[1]]; print("  %s '%s' %s from (%.1f, %.1f) to (%.1f, %.1f), %.0f of %.0f m, floor %.1f" % [r, p.get("name", "-"), why, u.x, u.y, v.x, v.y, a[0] * 0.5, L.size() * 0.5, a[2]])

func _who(c: Node, at: Vector2) -> String:
	if c is Npc: return "npc " + str(c.name)
	if c is Actor: return "actor " + str(c.name)
	var t: Node = c; while t and not t is Thing: t = t.get_parent()
	if t: return "%s %s" % [t.it.get("k", "?"), t.it.get("id", "")]
	var best := "?"; var bd := 9.0
	for it in G.region.data.items: var d := at.distance_to(Vector2(it.x, it.z)); if d < bd and not str(it.k).begins_with("nature/Grass"): bd = d; best = "%s at (%.1f, %.1f)" % [it.k, it.x, it.z]
	return best
