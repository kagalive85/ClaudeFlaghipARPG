class_name Mats
## Turns material names from the model files ("wool:3d2f26", "skin:old_caucasian_male") into painted shader materials.

const KINDS := {
	"wool": {d = "wool", scale = 7.0, bumpy = 0.8, rough = 0.95, sheen = 0.35, cavity = 0.55, brush = 0.42, wear = 0.30, worn = 1.5},
	"cloth": {d = "linen", scale = 8.0, bumpy = 0.55, rough = 0.86, sheen = 0.22, cavity = 0.45, brush = 0.40, wear = 0.25, worn = 1.45},
	"silk": {d = "linen", scale = 14.0, bumpy = 0.22, rough = 0.42, sheen = 0.6, cavity = 0.2, brush = 0.30, wear = 0.1, worn = 1.3},
	"velvet": {d = "felt", scale = 5.0, bumpy = 0.4, rough = 0.95, sheen = 1.1, cavity = 0.35, brush = 0.35, wear = 0.15, worn = 1.4},
	"linen": {d = "linen", scale = 6.0, bumpy = 0.7, rough = 0.92, sheen = 0.15, cavity = 0.5, brush = 0.38, wear = 0.2, worn = 1.2},
	"felt": {d = "felt", scale = 4.0, bumpy = 0.6, rough = 0.97, sheen = 0.4, cavity = 0.5, brush = 0.40, wear = 0.4, worn = 1.6},
	"fur": {d = "fur", scale = 5.0, bumpy = 1.2, rough = 0.95, sheen = 0.9, cavity = 0.8, brush = 0.5, wear = 0.2, worn = 1.4},
	"leather": {d = "leather", scale = 5.0, bumpy = 0.8, rough = 0.58, sheen = 0.0, cavity = 0.55, brush = 0.45, wear = 0.65, worn = 2.2},
	"iron": {d = "metal", scale = 3.5, bumpy = 0.55, rough = 0.44, metal = 0.92, cavity = 0.4, brush = 0.35, wear = 0.9, worn = 1.9},
	"steel": {d = "metal", scale = 3.0, bumpy = 0.35, rough = 0.28, metal = 1.0, cavity = 0.3, brush = 0.28, wear = 0.8, worn = 1.4},
	"bronze": {d = "metal", scale = 4.0, bumpy = 0.5, rough = 0.36, metal = 1.0, cavity = 0.4, brush = 0.35, wear = 0.8, worn = 1.5},
	"gold": {d = "leaf", scale = 5.0, bumpy = 0.45, rough = 0.27, metal = 1.0, cavity = 0.30, brush = 0.30, wear = 0.8, worn = 1.35},
	"silver": {d = "metal", scale = 4.0, bumpy = 0.4, rough = 0.25, metal = 1.0, cavity = 0.3, brush = 0.25, wear = 0.6, worn = 1.3},
	"glass": {d = "ice", scale = 3.0, bumpy = 0.4, rough = 0.10, metal = 0.0, cavity = 0.3, brush = 0.25, wear = 0.3, worn = 1.6, glow = 0.12},
	"ice": {d = "ice", scale = 3.0, bumpy = 0.7, rough = 0.16, metal = 0.0, cavity = 0.35, brush = 0.3, wear = 0.8, worn = 1.5, glow = 0.10},
	"glow": {d = "felt", scale = 3.0, bumpy = 0.0, rough = 0.6, cavity = 0.2, brush = 0.2, glow = 6.0, wear = 0.0, worn = 1.0},
	"bone": {d = "stone", scale = 3.0, bumpy = 0.5, rough = 0.7, cavity = 0.6, brush = 0.45, wear = 0.5, worn = 1.3},
	"wood": {d = "wood", scale = 2.2, bumpy = 1.0, rough = 0.78, cavity = 0.7, brush = 0.5, wear = 0.6, worn = 1.6},
	"stone": {d = "stone", scale = 1.6, bumpy = 1.0, rough = 0.86, cavity = 0.6, brush = 0.55, wear = 0.6, worn = 1.35},
	"earth": {d = "soil", scale = 1.6, bumpy = 1.5, rough = 0.97, cavity = 0.95, brush = 0.45, wear = 0.35, worn = 1.5},
	"leaf": {d = "leaf", scale = 3.0, bumpy = 0.7, rough = 0.6, sheen = 0.4, cavity = 0.5, brush = 0.5, wear = 0.6, worn = 1.5},
	"paper": {d = "linen", scale = 4.0, bumpy = 0.2, rough = 0.9, cavity = 0.3, brush = 0.5, wear = 0.3, worn = 0.7},
}
static var cache := {}

static func tex(path: String) -> Texture2D:
	for e in ["", ".png", ".jpg", ".webp"]:
		if ResourceLoader.exists(path + e): return load(path + e)
	return null

static func shader(n: String) -> Shader: return load("res://shaders/%s.gdshader" % n)

static func get_mat(name: String) -> Material:
	if cache.has(name): return cache[name]
	var p := name.split(":"); var kind := p[0]; var m := ShaderMaterial.new(); m.resource_name = name
	match kind:
		"skin":
			m.shader = shader("skin"); m.set_shader_parameter("skin", tex("res://assets/textures/people/skin_" + p[1])); m.set_shader_parameter("detail", tex("res://assets/textures/detail/skin"))
			if p[1].begins_with("old_"): m.set_shader_parameter("crease", 3.4)
			if p.size() > 2: _mood(m, p[2])
		"eye":
			m.shader = shader("eye"); m.set_shader_parameter("iris", tex("res://assets/textures/people/eye_" + p[1]))
			if p.size() > 2: m.set_shader_parameter("glow", Color(p[2])); m.set_shader_parameter("glow_amt", 3.0)
		"hair", "beard", "brows", "lashes":
			m.shader = shader("hair"); m.set_shader_parameter("base", Color(p[1])); m.set_shader_parameter("strands", tex("res://assets/textures/people/strand_" + (p[2] if p.size() > 2 else "")))
			if kind == "lashes": m.set_shader_parameter("gain", 1.0); m.set_shader_parameter("shine", 0.0); m.set_shader_parameter("cut", 0.25)
			if kind == "brows": m.set_shader_parameter("shine", 0.15); m.set_shader_parameter("cut", 0.3)
		"teeth":
			m.shader = shader("skin"); m.set_shader_parameter("skin", tex("res://assets/textures/people/teeth")); m.set_shader_parameter("tint", Color(0.80, 0.75, 0.68)); m.set_shader_parameter("scatter", 0.2); m.set_shader_parameter("gloss", 0.45); m.set_shader_parameter("inner", 1.0)
		"crystal", "sunglass", "amber", "icewall": m = Kit.solid(name).duplicate(); m.set_shader_parameter("own_uv", 1.0)
		"wing":
			m.shader = shader("wing"); m.set_shader_parameter("base", Color(p[1])); m.set_shader_parameter("mark", Color(p[2]))
		_:
			var k: Dictionary = KINDS.get(kind, KINDS.cloth); var c := Color(p[1]) if p.size() > 1 else Color(0.5, 0.5, 0.5); m.shader = shader("cloth"); m.set_shader_parameter("base", c); m.set_shader_parameter("detail", tex("res://assets/textures/detail/" + k.d))
			for q in ["scale", "bumpy", "rough", "metal", "sheen", "cavity", "brush", "wear", "glow"]:
				if k.has(q): m.set_shader_parameter(q, k[q])
			var w: float = k.worn; m.set_shader_parameter("worn", Color(minf(c.r * w + 0.04 * (w - 1.0), 1.0), minf(c.g * w + 0.035 * (w - 1.0), 1.0), minf(c.b * w + 0.03 * (w - 1.0), 1.0)))
			if kind == "glow": m.set_shader_parameter("grime", 0.0)
			if p.size() > 2:
				# extra switches: glow=5, moss=0.4 ...
				for e in p[2].split(","): var kv := e.split("="); if kv.size() == 2: m.set_shader_parameter(kv[0], float(kv[1]))
	cache[name] = m; return m

## Skin variants: "frost", "gold", "drowned", "husk", "sun", "moss".
static func _mood(m: ShaderMaterial, v: String) -> void:
	var t: Array = {"frost": [Color("a9c6dc"), 0.75, Color("6fd0ff"), 0.0], "gold": [Color("e2c48a"), 0.55, Color("ffb84a"), 0.35], "drowned": [Color("7f9391"), 0.8, Color("7fe0d0"), 0.0], "husk": [Color("8d8478"), 0.82, Color("ff9c3a"), 0.10], "sun": [Color("d89a5a"), 0.5, Color("fff0a0"), 0.5], "moss": [Color("8fae7a"), 0.6, Color("d8ff8a"), 0.12], "pale": [Color("dccfc8"), 0.45, Color("ffffff"), 0.0]}.get(v, [Color.WHITE, 0.0, Color.WHITE, 0.0])
	m.set_shader_parameter("mood", t[0]); m.set_shader_parameter("mood_amt", t[1]); m.set_shader_parameter("veins", t[2]); m.set_shader_parameter("vein_amt", t[3])

## Replace every named placeholder in a model with its painted version.
static func paint(root: Node) -> void:
	if root is MeshInstance3D and root.mesh: paint_mesh(root)
	for c in root.get_children(): paint(c)

static func paint_mesh(mi: MeshInstance3D, dye := {}) -> void:
	for i in mi.mesh.get_surface_count():
		var s := mi.mesh.surface_get_material(i)
		if s and s.resource_name != "": mi.set_surface_override_material(i, get_mat(dye.get(s.resource_name, s.resource_name)))
