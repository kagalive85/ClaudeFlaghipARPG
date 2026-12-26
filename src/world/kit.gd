class_name Kit
## Loads model pieces, gives them painted materials and simple collision shapes.

const TEX := {
	"MI_WoodTrim": ["T_WoodTrim", 2, 0.9], "MI_WoodTrim_Wear": ["T_WoodTrim", 2, 1.2], "MI_RockTrim": ["T_RockTrim", 2, 1.0], "MI_Brick": ["T_Brick", 1, 1.0], "MI_RedBrick": ["T_RedBrick", 0, 1.0], "MI_UnevenBrick": ["T_UnevenBrick", 1, 1.0], "MI_Plaster": ["T_Plaster", 2, 1.0], "MI_RoundTiles": ["T_RoundTiles", 1, 1.0], "MI_MetalOrnaments": ["T_MetalOrnaments", 1, 1.0],
	"MI_Trim_Metal": ["T_Trim_Metal", 2, 1.0], "MI_Trim_Furniture": ["T_Trim_Furniture", 2, 1.0], "MI_Trim_Props": ["T_Trim_Props", 2, 1.0], "MI_Trim_Cloth": ["T_Trim_Cloth", 2, 1.0], "MI_Trim_Props_Vertex": ["T_Trim_Props", 2, 1.0], "MI_Trim_Metal_Vertex": ["T_Trim_Metal", 2, 1.0], "MI_Banner": ["T_Trim_Cloth", 2, 1.0], "MI_Page_Empty": ["T_Page_Noise", 0, 1.0]}
const LEAF := {"Leaves_TwistedTree": "Leaves_TwistedTree_C", "Leaves_NormalTree": "Leaves_NormalTree_C", "Leaves": "Leaves", "Leaves_Pine": "Leaf_Pine_C", "LeavesGreat": "Leaves_TwistedTree_C", "LeavesPink": "Leaves_NormalTree_C", "LeavesGold": "Leaves_TwistedTree_C", "LeavesHedge": "Leaves_NormalTree_C", "Flowers": "Flowers", "MI_Vine": "T_VineLeaf_png", "Grass": "Grass"}
## Carved places, by name: which ground set they borrow and how it is tinted.
const CAVE := {
	"oak": {set = "amberwold", layers = Vector4(3, 2, 2, 0), wall_col = "9a8064", wall_amt = 0.66, floor_col = "94805a", floor_amt = 0.40, moss_col = "86923e", moss_amt = 0.75, vein_col = "ffae40", vein_amt = 0.35, wet = 0.15},
	"barrow": {set = "amberwold", layers = Vector4(3, 2, 2, 1), wall_col = "8f8c84", wall_amt = 0.72, floor_col = "857a6a", floor_amt = 0.45, moss_col = "55623a", moss_amt = 0.35, wet = 0.45},
	"ice": {set = "waiting", wall_col = "3f78b8", wall_amt = 0.85, floor_col = "b8cfe4", floor_amt = 0.5, moss_amt = 0.0, ice = 1.0, wet = 0.0},
	"bloom": {set = "overbloom", wall_col = "5a5e58", wall_amt = 0.62, floor_col = "5e5c38", floor_amt = 0.42, moss_col = "74903c", moss_amt = 0.8, vein_col = "ff86c0", vein_amt = 0.8, wet = 0.35},
	"sand": {set = "glassnoon", wall_col = "c08a52", wall_amt = 0.55, floor_col = "d8b070", floor_amt = 0.35, moss_amt = 0.0, wet = 0.0}}
const BARK := {"Bark_NormalTree": "Bark_NormalTree", "Bark_DeadTree": "Bark_DeadTree", "Bark_TwistedTree": "Bark_TwistedTree"}
static var cache := {}
static var mats := {}
static var shapes := {}
static var window: StandardMaterial3D

static func path(k: String) -> String:
	if k.begins_with("res://"): return k
	var p := "res://assets/kits/%s.glb" % k
	return p if ResourceLoader.exists(p) else "res://assets/models/%s.glb" % k

static func has(k: String) -> bool: return ResourceLoader.exists(path(k))

## [{mesh, xf, name, lod}] for a model, materials already painted.
static func parts(k: String) -> Array:
	if cache.has(k): return cache[k]
	var out := []; var p := path(k)
	if ResourceLoader.exists(p): var s: Node = load(p).instantiate(); _walk(s, Transform3D(), out); s.free()
	else: push_warning("no model " + k)
	cache[k] = out; return out

static func _walk(n: Node, xf: Transform3D, out: Array) -> void:
	if n is Node3D: xf = xf * n.transform
	if n is MeshInstance3D and n.mesh:
		var m: Mesh = n.mesh
		for i in m.get_surface_count():
			var s := m.surface_get_material(i); if s and s.resource_name != "": m.surface_set_material(i, mat(s.resource_name))
		var nm := String(n.name); out.append({mesh = m, xf = xf, name = nm, lod = 9 if nm.begins_with("hitbox") else int(nm.right(1)) if nm.length() > 3 and nm.substr(nm.length() - 3, 2) == "_L" else 0})
	for c in n.get_children(): _walk(c, xf, out)

static func lod(k: String, l: int) -> Mesh:
	var best: Mesh = null
	for p in parts(k): if p.lod <= l: best = p.mesh
	return best

static func t(n: String) -> Texture2D: return Mats.tex("res://assets/textures/kits/" + n)

static func mat(n: String) -> Material:
	if n.contains(":"): return solid(n)
	if mats.has(n): return mats[n]
	var m: Material
	if n == "MI_WindowGlass":
		window = StandardMaterial3D.new(); window.albedo_color = Color(0.10, 0.09, 0.08); window.albedo_texture = null; window.roughness = 0.12; window.metallic_specular = 0.7; window.emission_enabled = true; window.emission = Color(1.0, 0.62, 0.26); window.emission_energy_multiplier = 1.6; m = window
	elif n == "HedgeWall": var s := ShaderMaterial.new(); s.shader = Mats.shader("hedge"); s.set_shader_parameter("wall", Mats.tex("res://assets/textures/detail/leafwall")); m = s
	elif LEAF.has(n):
		var s := ShaderMaterial.new(); s.shader = Mats.shader("foliage"); s.set_shader_parameter("leaf", t(LEAF[n])); m = s
		if n == "Flowers": s.set_shader_parameter("own_colour", 1.0)
		if n == "MI_Vine" or n == "Grass": s.set_shader_parameter("ramp_a", Color("8a4a22")); s.set_shader_parameter("ramp_b", Color("7a7a2e")); s.set_shader_parameter("ramp_c", Color("56702a")); s.set_shader_parameter("sway", 0.0)
		if n == "LeavesGreat": s.set_shader_parameter("ramp_a", Color("c2401a")); s.set_shader_parameter("ramp_b", Color("e8892a")); s.set_shader_parameter("ramp_c", Color("8f2412")); s.set_shader_parameter("sway", 0.5)
		if n == "LeavesPink": s.set_shader_parameter("ramp_a", Color("e889a8")); s.set_shader_parameter("ramp_b", Color("f6b8c8")); s.set_shader_parameter("ramp_c", Color("c94f86")); s.set_shader_parameter("sway", 0.5)
		if n == "LeavesGold": s.set_shader_parameter("ramp_a", Color("ffcf5a")); s.set_shader_parameter("ramp_b", Color("ffe08a")); s.set_shader_parameter("ramp_c", Color("e0942a")); s.set_shader_parameter("sway", 0.4); s.set_shader_parameter("glow", 0.25)
		if n == "LeavesHedge": s.set_shader_parameter("ramp_a", Color("4a7026")); s.set_shader_parameter("ramp_b", Color("6f8a30")); s.set_shader_parameter("ramp_c", Color("a39a3a")); s.set_shader_parameter("sway", 0.12)
		if n == "Leaves_Pine": s.set_shader_parameter("ramp_a", Color("5f6a2a")); s.set_shader_parameter("ramp_b", Color("4a5c2c")); s.set_shader_parameter("ramp_c", Color("7a6a26")); s.set_shader_parameter("sway", 0.6)
		if n in ["Leaves_TwistedTree", "Leaves_NormalTree", "Leaves_Pine", "Flowers"]: s.set_shader_parameter("use_lod", 1.0)
	else:
		var s := ShaderMaterial.new(); s.shader = Mats.shader("prop"); m = s
		if BARK.has(n): s.set_shader_parameter("tex", t(BARK[n])); s.set_shader_parameter("nrm", t(BARK[n] + "_Normal")); s.set_shader_parameter("sway", 1.0); s.set_shader_parameter("moss", 0.45); s.set_shader_parameter("use_lod", 1.0); s.set_shader_parameter("rough", 0.92)
		elif n in ["Rocks", "PathRocks", "Mushrooms"]:
			s.set_shader_parameter("tex", t(n if n == "Mushrooms" else n + "_Diffuse")); s.set_shader_parameter("use_nrm", 0.0); s.set_shader_parameter("moss", 0.75 if n != "Mushrooms" else 0.0); s.set_shader_parameter("brush", 0.6)
			if n == "Rocks": s.set_shader_parameter("use_lod", 1.0)
		elif TEX.has(n):
			var q: Array = TEX[n]; s.set_shader_parameter("tex", t(q[0] if q[0] == "T_Page_Noise" else q[0] + "_BaseColor")); s.set_shader_parameter("bright", q[2]); var nm := t(q[0] + "_Normal")
			if nm: s.set_shader_parameter("nrm", nm)
			else: s.set_shader_parameter("use_nrm", 0.0)
			if q[1] == 2: s.set_shader_parameter("orm", t(q[0] + "_ORM")); s.set_shader_parameter("use_orm", 2.0)
			elif q[1] == 1: s.set_shader_parameter("orm", t(q[0] + "_Roughness")); s.set_shader_parameter("use_orm", 1.0)
			if n in ["MI_RoundTiles", "MI_RockTrim", "MI_UnevenBrick", "MI_Brick"]: s.set_shader_parameter("moss", 0.35)
		else: push_warning("unknown material " + n); return Mats.get_mat("stone:807870")
	m.resource_name = n; mats[n] = m; return m

## Painted single-colour material for modelled pieces: "stone:8a8078", "glow:ffaa44", "amber:", "ice:", "glass:".
static func solid(n: String) -> Material:
	if mats.has(n): return mats[n]
	var p := n.split(":"); var k := p[0]; var c := Color(p[1]) if p.size() > 1 and p[1] != "" and k != "cave" and k != "pic" else Color(0.5, 0.5, 0.5); var s := ShaderMaterial.new(); if k == "stone": c = c.darkened(0.20)
	if k == "cave":
		var w: Dictionary = CAVE[p[1]]; s.shader = Mats.shader("cave"); s.set_shader_parameter("col_set", load("res://assets/textures/ground/%s_col.jpg" % w.set)); s.set_shader_parameter("nrm_set", load("res://assets/textures/ground/%s_nrm.jpg" % w.set))
		for a in w: if a != "set": s.set_shader_parameter(a, Color(w[a]) if w[a] is String else w[a])
	elif k == "pic":
		var f := "res://assets/ui/paint/%s.jpg" % p[1]; s.shader = Mats.shader("prop"); s.set_shader_parameter("tex", load(f) if ResourceLoader.exists(f) else load("res://assets/ui/paint/the_waiting.jpg") if ResourceLoader.exists("res://assets/ui/paint/the_waiting.jpg") else null); s.set_shader_parameter("use_nrm", 0.0); s.set_shader_parameter("rough", 0.5); s.set_shader_parameter("use_ao", 0.0); s.set_shader_parameter("brush", 0.12)
	elif k in ["amber", "crystal", "icewall", "sunglass"]:
		s.shader = Mats.shader("glass"); s.set_shader_parameter("base", c); s.set_shader_parameter("deep", Color(c.r * 0.35, c.g * 0.25, c.b * 0.22) if k == "amber" else Color(c.r * 0.25, c.g * 0.35, c.b * 0.5)); s.set_shader_parameter("inner", c.lerp(Color(1.0, 0.85, 0.5) if k == "amber" else Color.WHITE, 0.6)); s.set_shader_parameter("glow", {"amber": 0.55, "crystal": 0.9, "icewall": 0.16, "sunglass": 0.35}[k]); s.set_shader_parameter("see", 0.45 if k != "icewall" else 0.25)
	else:
		var q: Dictionary = Mats.KINDS.get(k, Mats.KINDS.stone); s.shader = Mats.shader("solid"); s.set_shader_parameter("base", c); s.set_shader_parameter("detail", Mats.tex("res://assets/textures/detail/" + q.d))
		for a in ["bumpy", "rough", "metal", "sheen", "cavity", "wear", "glow"]:
			if q.has(a): s.set_shader_parameter(a, q[a])
		s.set_shader_parameter("scale", {"stone": 0.35, "earth": 0.6, "wood": 0.8, "iron": 1.2, "gold": 1.4, "bronze": 1.4, "leaf": 1.0, "ice": 0.5}.get(k, 1.5)); s.set_shader_parameter("brush", 0.55); var w: float = q.worn; s.set_shader_parameter("worn", Color(minf(c.r * w + 0.03, 1.0), minf(c.g * w + 0.03, 1.0), minf(c.b * w + 0.03, 1.0)))
		if k in ["cloth", "wool", "silk", "velvet", "linen"]: s.set_shader_parameter("sway", 0.35)
		if k == "stone" or k == "wood": s.set_shader_parameter("moss", 0.4)
		if p.size() > 2:
			# extra switches: moss=0.8, glow=2 ...
			for e in p[2].split(","): var kv := e.split("="); s.set_shader_parameter(kv[0], float(kv[1]))
	s.resource_name = n; mats[n] = s; return s

## What people carry about: no snow, rain or petals settle on it.
static func dry(n: Node3D) -> Node3D:
	for m in n.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var o: Material = m.mesh.surface_get_material(i)
			if not (o is ShaderMaterial) or o.resource_name == "" or not o.shader.resource_path.get_file() in ["solid.gdshader", "prop.gdshader"]: continue
			var k := o.resource_name + "|dry"
			if not mats.has(k): var c: ShaderMaterial = o.duplicate(); c.set_shader_parameter("shelter", 1.0); mats[k] = c
			m.set_surface_override_material(i, mats[k])
	return n

## A ready model node (not batched).
static func spawn(k: String, shadow := true) -> Node3D:
	var r := Node3D.new(); r.name = k.get_file()
	for p in parts(k):
		if p.lod != 0: continue
		var m := MeshInstance3D.new(); m.mesh = p.mesh; m.transform = p.xf; m.name = p.name; r.add_child(m)
		if not shadow: m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return r

## Mesh arrays kept on the CPU, so merging never has to read back from the graphics card twice.
static var arrs := {}
static func arr(m: Mesh, i: int) -> Array:
	var key := [m, i]; if not arrs.has(key): arrs[key] = m.surface_get_arrays(i)
	return arrs[key]

static func bounds(k: String) -> AABB:
	var b := AABB(); var first := true
	for p in parts(k):
		if p.lod != 0: continue
		var a: AABB = p.xf * p.mesh.get_aabb(); b = a if first else b.merge(a); first = false
	return b

const NO_BLOCK := ["turnip", "Flower", "Grass", "Fern", "Clover", "Pebble", "Petal", "RockPath", "Plant", "Mushroom", "Vine", "spears", "banner", "Candle", "Coin", "Bush", "leaf_pile", "rug", "candles", "Book", "Bottle", "Mug", "Table_", "scatter"]
const BOXY := ["props/", "village/", "make/drywall", "make/haybale", "make/market"]
## Collision: [{shape, xf}] in model space.
static func shape(k: String) -> Array:
	if shapes.has(k): return shapes[k]
	var out := []; var skip := false
	for n in NO_BLOCK: if k.contains(n): skip = true
	if not skip and has(k):
		var b := bounds(k); var boxy := false
		for n in BOXY: if k.begins_with(n): boxy = true
		if k.contains("Tree") or k.contains("Pine"):
			var c := CylinderShape3D.new(); c.radius = 0.62 if k.contains("Twisted") else 0.30; c.height = 4.0; out.append({shape = c, xf = Transform3D(Basis(), Vector3(0, 2.0, 0))})
		elif k.contains("Rock_"): out.append({shape = lod(k, 2).create_convex_shape(true, true), xf = Transform3D()})
		elif boxy: var c := BoxShape3D.new(); c.size = b.size.max(Vector3(0.12, 0.12, 0.12)); out.append({shape = c, xf = Transform3D(Basis(), b.get_center())})
		else:
			var own := parts(k).any(func(q): return q.lod == 9)
			for p in parts(k):
				if p.lod == (9 if own else 0) and (own or not String(p.name).contains("_nc")): out.append({shape = p.mesh.create_trimesh_shape(), xf = p.xf})
	shapes[k] = out; return out
