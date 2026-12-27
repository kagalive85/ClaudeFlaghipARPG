class_name Sward
## Small meshes for ground cover. Built once in code.
static var cache := {}

static func mesh(k: String) -> ArrayMesh:
	if cache.has(k): return cache[k]
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var r := RandomNumberGenerator.new(); r.seed = hash(k)
	match k:
		"blade": for i in 13: _blade(st, r, Vector3(r.randf_range(-0.34, 0.34), 0, r.randf_range(-0.34, 0.34)), r.randf_range(0.45, 1.15), r.randf_range(0.011, 0.020), r.randf() * TAU, r.randf_range(0.3, 0.95), 2)
		"clump": for i in 9: _blade(st, r, Vector3(r.randf_range(-0.55, 0.55), 0, r.randf_range(-0.55, 0.55)), r.randf_range(0.5, 1.0), 0.055, r.randf() * TAU, r.randf_range(0.15, 0.45), 1)
		"reed": for i in 5: _blade(st, r, Vector3(r.randf_range(-0.2, 0.2), 0, r.randf_range(-0.2, 0.2)), r.randf_range(1.3, 2.2), 0.03, r.randf() * TAU, r.randf_range(0.1, 0.35), 3)
		"leaf": for i in 5: _leaf(st, r, Vector3(r.randf_range(-0.9, 0.9), r.randf_range(0.10, 0.30), r.randf_range(-0.9, 0.9)), r.randf_range(0.28, 0.5))
		"flower":
			for i in 3:
				var p := Vector3(r.randf_range(-0.3, 0.3), 0, r.randf_range(-0.3, 0.3)); var hh := r.randf_range(0.5, 0.95); _blade(st, r, p, hh, 0.014, r.randf() * TAU, 0.1, 2, 0.35)
				for q in 6: var a := q * TAU / 6 + r.randf() * 0.3; var d := Vector3(cos(a), 0.45, sin(a)); var s := d.cross(Vector3.UP).normalized() * 0.034; var c := p + Vector3(0, hh, 0); _tri(st, [c, c + d * 0.07 + s, c + d * 0.115, c, c + d * 0.115, c + d * 0.07 - s], Vector3.UP, 1.0)
	st.index(); var m := st.commit(); cache[k] = m; return m

static func _tri(st: SurfaceTool, P: Array, nn: Vector3, _u: float) -> void:
	for p in P: st.set_normal(nn); st.set_uv(Vector2(0.5, p.y)); st.set_color(Color.WHITE); st.add_vertex(p)

static func _blade(st: SurfaceTool, r: RandomNumberGenerator, p: Vector3, hh: float, w: float, a: float, bend: float, seg: int, cap := 1.0) -> void:
	var d := Vector3(cos(a), 0, sin(a)); var s := Vector3(-d.z, 0, d.x) * w; var pts := []
	for i in seg + 1: var t := float(i) / (seg + 1); pts.append([p + Vector3(0, hh * t, 0) + d * bend * t * t * hh, s * (1.0 - t * 0.75)])
	var tip := p + Vector3(0, hh * (1.0 - bend * 0.18), 0) + d * bend * hh; var nn := (d * 0.6 + Vector3.UP * 0.8).normalized()
	for i in seg: var q: Array = pts[i]; var u: Array = pts[i + 1]; _tri(st, [q[0] - q[1], q[0] + q[1], u[0] + u[1], q[0] - q[1], u[0] + u[1], u[0] - u[1]], nn, cap)
	var e: Array = pts[seg]; _tri(st, [e[0] - e[1], e[0] + e[1], tip], nn, cap)

static func _leaf(st: SurfaceTool, r: RandomNumberGenerator, c: Vector3, z: float) -> void:
	var b := Basis(Vector3.UP, r.randf() * TAU) * Basis(Vector3.RIGHT, r.randf_range(-0.5, 0.5)) * Basis(Vector3.BACK, r.randf_range(-0.5, 0.5)); var P := [Vector3(0, 0, -0.5), Vector3(0.24, 0.05, -0.1), Vector3(0, -0.04, 0.0), Vector3(-0.24, 0.05, -0.1), Vector3(0, 0.03, 0.55)]; for i in 5: P[i] = c + b * (P[i] * z)
	_tri(st, [P[0], P[1], P[2], P[0], P[2], P[3], P[1], P[4], P[2], P[2], P[4], P[3]], Vector3.UP, 1.0)
