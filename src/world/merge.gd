class_name Merge
## Joins many placed pieces into one mesh, one surface per material. Works purely on the CPU.

static func add(by: Dictionary, m: Material, a: Array, xf: Transform3D) -> void:
	if not by.has(m): by[m] = [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedColorArray(), PackedInt32Array()]
	var o: Array = by[m]; var base: int = o[0].size(); var V: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; o[0].append_array(xf * V); var nb := xf.basis.orthonormalized(); o[1].append_array(Transform3D(nb, Vector3.ZERO) * (a[Mesh.ARRAY_NORMAL] as PackedVector3Array))
	if a[Mesh.ARRAY_TEX_UV] != null: o[2].append_array(a[Mesh.ARRAY_TEX_UV])
	else: var u := PackedVector2Array(); u.resize(V.size()); o[2].append_array(u)
	if a[Mesh.ARRAY_COLOR] != null: o[3].append_array(a[Mesh.ARRAY_COLOR])
	else: var c := PackedColorArray(); c.resize(V.size()); c.fill(Color.WHITE); o[3].append_array(c)
	var I: PackedInt32Array = o[4]
	if a[Mesh.ARRAY_INDEX] != null: for i: int in a[Mesh.ARRAY_INDEX]: I.append(i + base)
	else: for i in V.size(): I.append(i + base)
	o[4] = I

static func done(by: Dictionary) -> ArrayMesh:
	var am := ArrayMesh.new()
	for m in by:
		var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = by[m][0]; A[Mesh.ARRAY_NORMAL] = by[m][1]; A[Mesh.ARRAY_TEX_UV] = by[m][2]; A[Mesh.ARRAY_COLOR] = by[m][3]; A[Mesh.ARRAY_INDEX] = by[m][4]; am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A, [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES); am.surface_set_material(am.get_surface_count() - 1, m)
	return am
