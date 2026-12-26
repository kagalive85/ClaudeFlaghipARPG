extends SceneTree
## Looks for vertices that can turn into bad pixels: nought or invalid normals, tangents, texture coordinates, weights. Args: files after --
func _init() -> void:
	var F := []; for a in OS.get_cmdline_user_args(): if a.ends_with(".glb"): F.append(a)
	if F.is_empty():
		for d in ["res://assets/characters", "res://assets/characters/gear", "res://assets/creatures"]:
			for f in DirAccess.get_files_at(d): if f.ends_with(".glb"): F.append(d + "/" + f)
			for e in DirAccess.get_directories_at(d): for f in DirAccess.get_files_at(d + "/" + e): if f.ends_with(".glb") and not (d + "/" + e + "/" + f) in F: F.append(d + "/" + e + "/" + f)
	var n := 0; var bad := 0
	for f in F:
		var r = load(f); if r == null: continue
		var s: Node = r.instantiate(); n += 1
		for m in s.find_children("*", "MeshInstance3D", true, false):
			for k in m.mesh.get_surface_count():
				var A: Array = m.mesh.surface_get_arrays(k); var V: PackedVector3Array = A[0]; var N: PackedVector3Array = A[1]; var c := {"n": 0, "t": 0, "uv": 0, "col": 0, "w": 0, "p": 0, "tn": 0}; var T = A[2]; var U = A[4]; var C = A[3]; var W = A[11]; var at := Vector3.ZERO
				for i in V.size():
					if not V[i].is_finite(): c.p += 1; at = V[i]
					if not N[i].is_finite() or N[i].length() < 0.5: c.n += 1; at = V[i]
					if T: var t := Vector3(T[i * 4], T[i * 4 + 1], T[i * 4 + 2]); if not t.is_finite() or t.length() < 0.5 or T[i * 4 + 3] == 0.0: c.t += 1; at = V[i]
					if T: var t := Vector3(T[i * 4], T[i * 4 + 1], T[i * 4 + 2]); if t.is_finite() and absf(t.dot(N[i])) > 0.98: c.tn += 1; at = V[i]
					if U and (not U[i].is_finite() or U[i].length() > 1000.0): c.uv += 1; at = V[i]
					if C and not (is_finite(C[i].r) and is_finite(C[i].g) and is_finite(C[i].b) and is_finite(C[i].a)): c.col += 1; at = V[i]
				if W:
					var per: int = W.size() / V.size()
					for i in V.size():
						var q := 0.0
						for j in per: q += W[i * per + j]
						if not (q > 0.9 and q < 1.1): c.w += 1; at = V[i]
				var tot := 0; for q in c: tot += c[q]
				if tot: bad += 1; print("BAD ", f.get_file(), " ", m.name, "/", k, " of ", V.size(), " ", c, " e.g. at ", at)
		s.free()
	print("MESHES ", n, " files, ", bad, " surfaces with doubtful vertices"); quit()
