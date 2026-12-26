class_name Critters extends Node3D
## The small life of a place: hens in the yards, crows on the gravestones, butterflies, bees, and the geese that have been trying to leave for three hundred years.
## Every kind is one mesh drawn many times and posed by its shader. Nothing here can be hurt, nothing blocks the way, and nobody moves unless the hero is near enough to see it.

const KIND := {
	"hen_russet": {neck = Vector3(0, 0.27, 0.085), hip = Vector3(0.045, 0.20, 0), arm = Vector3(0.055, 0.292, 0.010), beat = 0.9},
	"hen_white": {like = "hen_russet"}, "hen_speckled": {like = "hen_russet"},
	"cockerel": {neck = Vector3(0, 0.329, 0.104), hip = Vector3(0.055, 0.244, 0), arm = Vector3(0.067, 0.356, 0.012), beat = 0.9},
	"crow": {neck = Vector3(0, 0.185, 0.070), hip = Vector3(0.026, 0.120, 0), arm = Vector3(0.036, 0.182, 0.020), beat = 0.85, sheen = 1.0},
	"wren": {neck = Vector3(0, 0.060, 0.016), hip = Vector3(0.010, 0.036, 0.004), arm = Vector3(0.014, 0.064, 0.006), beat = 1.0},
	"goose": {neck = Vector3(0, 0.0, 0.2), hip = Vector3(0, 0, 0), arm = Vector3(0.09, 0.045, 0.06), beat = 0.55},
	"butterfly": {arm = Vector3(0.0015, 0.001, 0.002), beat = 1.25, roam = 1.0, thin = 0.7}, "bee": {arm = Vector3(0.0015, 0.0028, 0.002), beat = 0.9, roam = 2.0, thin = 0.3}}

## hens: x, z, how far they stray, how many. crows: x, z, how wide, how many. flies: colours, what they like, and their size (things grow in the Overbloom). While `until` has not come back, or only once `after` has.
const LIFE := {
	"amberwold": {hens = [[-55.5, 167.5, 5.0, 5, true], [4.0, 181.0, 5.5, 4, false], [-251.0, 276.0, 5.0, 3, false]], crows = [[-242, 297, 13, 5], [82, 214, 16, 5, true], [-64, 160, 9, 2], [38, 154, 24, 2], [-330, 226, 18, 4], [-420, 181, 40, 4], [20, -372, 45, 3], [-14, 192, 8, 1], [-160, -345, 40, 3]],
		flies = {until = "hern", size = 1.2, like = ["make/flowerbed", "make/plot_beans", "make/plot_cabbage"], each = 3, tints = ["ffb04a", "fff2cf", "d8502a"]}, bees = ["make/skeps"], bees_until = "hern", geese = [-60, 165, 170, 58, 17, "hern"], wren = [-243.6, 295.5, 6.0, "hern"]},
	"waiting": {crows = [[-60, -47, 45, 6], [280, 304, 40, 3], [348, 125, 40, 3], [-268, 60, 40, 2]]},
	"glassnoon": {crows = [[30, 6, 60, 4], [194, 42, 45, 3, true], [74, -262, 50, 2]], fields = ["battle_1", "battle_2", "battle_3", "battle_4"]},
	"overbloom": {flies = {after = "maelis", like = ["bloom/daisy", "bloom/poppy", "bloom/foxglove", "bloom/bell"], each = 2, size = 2.3, tints = ["8fd0ff", "fff2cf", "ff9a5a", "e0a0ff"]}, bees = ["bloom/hives"]},
	"evergold": {flies = {like = ["gold/urn", "gold/topiary_ball", "gold/topiary_spiral"], each = 2, size = 1.4, tints = ["ffd070", "fff6da", "f0a8c0"]}}}

class Bird:
	var k := ""; var p := Vector3.ZERO; var yaw := 0.0; var pitch := 0.0; var roll := 0.0; var size := 1.0; var tint := Color.WHITE
	var nod := 0.0; var turn := 0.0; var gait := 0.0; var stride := 0.0; var wing := 0.0       # how it is held now
	var to_nod := 0.0; var to_turn := 0.0; var brisk := 12.0
	var st := "stand"; var t := 0.0; var beat_t := 0.0; var goal := Vector3.ZERO; var way := 0.0; var v := 0.0; var ph := 0.0; var hop := 0.0; var pecks := 0
	var seat := -1; var home := -1; var A := Vector3.ZERO; var B := Vector3.ZERO; var C := Vector3.ZERO; var D := Vector3.ZERO; var s := 0.0; var far := 1.0; var fright := -1.0; var call_t := 0.0

var region: Region
var seats: Array[Dictionary] = []        # p, yaw, ground
var taken := {}
var flocks: Array[Dictionary] = []       # hens
var perched: Array[Bird] = []
var skein: Array[Bird] = []
var skein_at := Vector3.ZERO
var skein_r := 0.0
var skein_a := 0.0
var skein_node: Node3D
var leaving := false          # their Hour has come: once, they fly south over whoever freed it
var leave_t := 3.5
var waved := false
var haze := Color.BLACK
var pens := {}
var used := {}
var rng := RandomNumberGenerator.new()
var hero_was := Vector3.ZERO
var hero_v := 0.0
static var tops := {}

static func of(r: Region) -> void:
	if not LIFE.has(r.id): return
	var c := Critters.new(); c.name = "Critters"; c.region = r; c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; r.add_child(c); c.settle(LIFE[r.id])

func back(hour) -> bool: return hour != null and hour in G.s.hours

# ------------------------------------------------------------------ who lives here
func settle(L: Dictionary) -> void:
	rng.seed = hash(region.id)
	for f in L.get("hens", []):
		var A: Array[Bird] = []
		for i in int(f[3]): var b := Bird.new(); b.k = "cockerel" if i == 0 and f[4] else ["hen_russet", "hen_white", "hen_speckled", "hen_russet"][(i + flocks.size()) % 4]; b.size = rng.randf_range(0.92, 1.06); b.tint = Color.from_hsv(0.08, rng.randf() * 0.10, rng.randf_range(0.86, 1.0)); b.yaw = rng.randf() * TAU; b.t = rng.randf() * 3.0; b.call_t = rng.randf_range(12.0, 40.0); A.append(b)
		flocks.append({c = region.at(f[0], f[1]), r = float(f[2]), birds = A, placed = false, cluck = 2.0, fuss = 0.0})
	if L.has("crows"): _find_seats(L); _roost(L.crows + _fields(L))
	if L.has("wren") and back(L.wren[3]): _wren(L.wren)
	if L.has("geese"): if not back(L.geese[5]) or not G.flag("geese_gone"): _geese(L.geese); leaving = back(L.geese[5])
	if L.has("flies"): var F: Dictionary = L.flies; if not (F.has("until") and back(F.until)) and not (F.has("after") and not back(F.after)): _swarm("butterfly", F.like, int(F.each), F.tints, F.get("size", 1.0))
	if L.has("bees") and not back(L.get("bees_until")): _swarm("bee", L.bees, 16, ["ffffff"])
	for k in ["hen_russet", "hen_white", "hen_speckled", "cockerel", "crow", "wren", "goose"]:
		var n := 0; for f in flocks: for b in f.birds: if b.k == k: n += 1
		for b in perched: if b.k == k: n += 1
		if k == "goose": n = skein.size()
		if n: _pen(k, n)

func _mat(k: String) -> ShaderMaterial:
	var d: Dictionary = KIND[k]; if d.has("like"): d = KIND[d.like]
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % ("skein" if k == "goose" else "critter")); for u in d: m.set_shader_parameter(u, d[u])
	return m

static var meshes := {}
static func _mesh(k: String) -> Mesh:
	if not meshes.has(k): var n: Node = load("res://assets/models/life/%s.glb" % k).instantiate(); meshes[k] = n.find_children("*", "MeshInstance3D", true, false)[0].mesh; n.free()
	return meshes[k]

func _multi(k: String, n: int) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = _mesh(k); mm.instance_count = n
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = _mat(k); mi.name = k; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; return mi

## Room for all birds of a kind; each frame only those near enough to see are put in.
func _pen(k: String, n: int) -> void:
	var mi := _multi(k, n); mi.multimesh.visible_instance_count = 0; mi.custom_aabb = AABB(Vector3(-region.size, -60, -region.size), Vector3(region.size * 2.0, 400, region.size * 2.0)); add_child(mi); pens[k] = mi.multimesh; used[k] = 0

func _put(b: Bird) -> void:
	var mm: MultiMesh = pens[b.k]; var i: int = used[b.k]; used[b.k] = i + 1; var q := Basis.from_euler(Vector3(b.pitch, b.yaw, b.roll)) * Basis.from_scale(Vector3.ONE * b.size)
	mm.set_instance_transform(i, Transform3D(q, b.p + Vector3(0, b.hop, 0))); mm.set_instance_custom_data(i, Color(b.nod, b.turn, sin(b.gait) * b.stride, b.wing)); mm.set_instance_color(i, b.tint)

## Butterflies and bees fly by themselves, in the shader. They are laid out in patches so that far ones cost nothing.
func _swarm(k: String, like: Array, each: int, tints: Array, size := 1.0) -> void:
	var cells := {}; var got := 0
	for it in region.data.items:
		if not it.k in like: continue
		got += 1; if like.size() > 1 and got % 2 and each < 3: continue
		var c := Vector2i(floori(it.x / 48.0), floori(it.z / 48.0)); if not cells.has(c): cells[c] = []
		cells[c].append(region.at(it.x, it.z))
	for c in cells:
		var P: Array = cells[c]; var mi := _multi(k, P.size() * each); var o: Vector3 = P[0]; mi.position = o; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_end = 46.0 * size if k == "butterfly" else 26.0; var box := AABB(Vector3.ZERO, Vector3.ZERO); var i := 0
		for p in P:
			box = box.expand(p - o)
			for e in each:
				var h := rng.randf_range(0.65, 1.15 * size) if k == "butterfly" else rng.randf_range(0.45, 0.8); var s := rng.randf_range(1.25, 1.75) * size if k == "butterfly" else 1.3
				mi.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * s), p - o + Vector3(0, h, 0))); mi.multimesh.set_instance_custom_data(i, Color(rng.randf(), rng.randf_range(0.9, 2.2) if k == "butterfly" else rng.randf_range(0.5, 1.3), rng.randf_range(0.7, 1.2), rng.randf())); mi.multimesh.set_instance_color(i, Color(tints[(i + got) % tints.size()])); i += 1
			if k == "bee": var n := Node3D.new(); n.position = p + Vector3(0, 0.6, 0); add_child(n); Snd.loop("bees_loop", n, 0.0, 12.0)
		mi.custom_aabb = box.grow(4.0); add_child(mi)

# ------------------------------------------------------------------ where a crow can sit
func _find_seats(L: Dictionary) -> void:
	if tops.is_empty(): tops = JSON.parse_string(FileAccess.get_file_as_string("res://data/perches.json"))
	for it in region.data.items:
		if not tops.models.has(it.k) or it.has("id") or it.has("g"): continue
		var xf := region.stand(it); for q in tops.models[it.k]: seats.append({p = xf * Vector3(q[0], q[1], q[2]), yaw = xf.basis.get_euler().y + (0.0 if q[3] else PI * 0.5), ground = false})
	for q in tops.houses.get(region.id, []): seats.append({p = Vector3(q[0], region.h(q[4], q[5]) + q[1], q[2]), yaw = deg_to_rad(q[3]), ground = false})
	for f in L.crows + _fields(L): if f.size() > 4: for i in 7: var a := rng.randf() * TAU; var d := sqrt(rng.randf()) * float(f[2]); seats.append({p = region.at(f[0] + sin(a) * d, f[1] + cos(a) * d), yaw = rng.randf() * TAU, ground = true})

func _fields(L: Dictionary) -> Array:
	var out := []; for z in region.data.zones: if z.get("id", "") in L.get("fields", []): out.append([z.x, z.z, float(z.r) * 0.8, 4, true])
	return out

func _roost(R: Array) -> void:
	for f in R:
		var near: Array[int] = []; for i in seats.size(): if not taken.has(i) and Vector2(seats[i].p.x - f[0], seats[i].p.z - f[1]).length() < float(f[2]): near.append(i)
		for n in int(f[3]):
			if near.is_empty(): break
			var i: int = near.pop_at(rng.randi() % near.size()); var b := Bird.new(); b.k = "crow"; b.size = rng.randf_range(1.10, 1.32); b.home = i; b.tint = Color.WHITE * rng.randf_range(0.85, 1.0); b.tint.a = 1.0; b.call_t = rng.randf_range(3.0, 30.0); _sit(b, i); perched.append(b)

func _sit(b: Bird, i: int) -> void:
	if b.seat >= 0: taken.erase(b.seat)
	b.seat = i; taken[i] = b; var q: Dictionary = seats[i]; b.p = q.p; b.yaw = q.yaw + (PI if rng.randf() < 0.5 else 0.0); b.pitch = 0.0; b.roll = 0.0; b.wing = 0.0; b.st = "sit"; b.t = rng.randf_range(0.3, 1.5); b.fright = -1.0; b.stride = 0.0

## One small bird, which stays when the others go.
func _wren(w: Array) -> void:
	if tops.is_empty(): _find_seats({crows = []})
	var first := seats.size(); var best := -1; var bd := 99.0
	for i in first: var d := Vector2(seats[i].p.x - w[0], seats[i].p.z - w[1]).length(); if d < bd and not seats[i].ground: bd = d; best = i
	var own: Node3D = region.things.get("first_grave")       # best of all on Hollis's own stone
	if own and G.flag("hollis_grave"): var q: Array = tops.models["make/headstone_2"][0]; best = seats.size(); seats.append({p = own.transform * (Vector3(0, 0, -1.4) + Vector3(q[0], q[1], q[2])), yaw = own.rotation.y + (0.0 if q[3] else PI * 0.5), ground = false})
	if best < 0: return
	if taken.has(best): perched.erase(taken[best]); taken.erase(best)
	var b := Bird.new(); b.k = "wren"; b.size = 1.5; b.home = best; b.call_t = 3.0; _sit(b, best); perched.append(b)

func _geese(g: Array) -> void:
	skein_at = region.at(g[0], g[1]) + Vector3(0, g[3], 0); skein_r = g[2]; skein_node = Node3D.new(); add_child(skein_node); Snd.loop("geese_loop", skein_node, 0.0, 300.0)
	for i in int(g[4]): var b := Bird.new(); b.k = "goose"; b.size = rng.randf_range(1.7, 1.95); b.ph = rng.randf() * 0.7; skein.append(b)

# ------------------------------------------------------------------ living
func _process(dt: float) -> void:
	if dt <= 0.0 or G.hero == null or not is_instance_valid(G.hero) or not G.hero.is_inside_tree(): return
	dt = minf(dt, 0.1); var hp: Vector3 = G.hero.global_position; hero_v = lerpf(hero_v, (hp - hero_was).length() / dt if hero_was != Vector3.ZERO else 0.0, 0.2); hero_was = hp; hero_v = minf(hero_v, 12.0)
	var cam := get_viewport().get_camera_3d(); var eye := cam.global_position if cam else hp; for k in used: used[k] = 0
	for f in flocks:
		if f.c.distance_squared_to(eye) > 5600.0: continue
		if not f.placed: _place(f)
		_cluck(f, dt, hp); for b in f.birds: _hen(b, f, dt, hp); _put(b)
	for b in perched:
		if b.st == "gone": _return(b, dt, hp); continue
		if b.p.distance_squared_to(eye) > (12100.0 if b.k == "crow" else 1600.0) and b.st == "sit": continue
		_perch(b, dt, hp); if b.st != "gone": _put(b)
	if not skein.is_empty(): _fly_skein(dt)
	for k in pens: pens[k].visible_instance_count = used[k]

func _toward(b: Bird, dt: float) -> void:
	var f := 1.0 - exp(-dt * b.brisk); b.nod = lerpf(b.nod, b.to_nod, f); b.turn = lerpf(b.turn, b.to_turn, f)

# ---- hens
func _place(f: Dictionary) -> void:
	f.placed = true; var sp := get_world_3d().direct_space_state
	for b in f.birds:
		for n in 14:
			var a := rng.randf() * TAU; var d := sqrt(rng.randf()) * float(f.r); var p := region.at(f.c.x + sin(a) * d, f.c.z + cos(a) * d); var r := sp.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 2.2, 0), p + Vector3(0, -0.5, 0), 1 | 8)); b.p = p
			if r.is_empty() or r.position.y < p.y + 0.12: break

func _open(a: Vector3, b: Vector3) -> bool:
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a + Vector3(0, 0.17, 0), b + Vector3(0, 0.17, 0), 1 | 8)); return r.is_empty() or r.normal.y > 0.7

func _cluck(f: Dictionary, dt: float, hp: Vector3) -> void:
	f.fuss = maxf(0.0, f.fuss - dt); f.cluck -= dt
	if f.cluck <= 0.0: f.cluck = rng.randf_range(1.6, 5.5); if f.c.distance_squared_to(hp) < 900.0: var b: Bird = f.birds[rng.randi() % f.birds.size()]; Snd.at("hen", b.p + Vector3(0, 0.3, 0), 0.0, 0.10)

func _hen(b: Bird, f: Dictionary, dt: float, hp: Vector3) -> void:
	b.t -= dt; b.beat_t -= dt; _toward(b, dt); var off := Vector2(b.p.x - hp.x, b.p.z - hp.z); var d := off.length()
	if b.st != "run" and d < 1.15 + hero_v * 0.24: _bolt(b, f, off / maxf(d, 0.05))
	match b.st:
		"stand":
			b.stride = move_toward(b.stride, 0.0, dt * 4.0)
			if b.beat_t <= 0.0: b.beat_t = rng.randf_range(0.35, 1.3); b.to_turn = rng.randf_range(-0.9, 0.9); b.to_nod = rng.randf_range(-0.12, 0.15); b.brisk = 22.0
			if b.k == "cockerel": b.call_t -= dt; if b.call_t <= 0.0: b.st = "crow"; b.t = 2.1; b.call_t = rng.randf_range(55.0, 130.0); Snd.at("cock", b.p + Vector3(0, 0.6, 0), 0.0, 0.03); return
			if b.t <= 0.0: _next(b, f)
		"crow": b.brisk = 7.0; b.to_turn = 0.0; b.to_nod = -0.42 if b.t > 0.4 else 0.0; b.wing = 0.0; if b.t <= 0.0: b.st = "stand"; b.t = 1.0
		"peck":
			b.stride = move_toward(b.stride, 0.0, dt * 4.0); b.brisk = 20.0
			if b.beat_t <= 0.0:
				b.pecks -= 1; b.beat_t = rng.randf_range(0.10, 0.17) if b.to_nod < 1.7 else rng.randf_range(0.16, 0.5); b.to_nod = 1.92 if b.to_nod < 1.7 else 1.32
				if b.pecks <= 0: b.st = "stand"; b.to_nod = 0.0; b.t = rng.randf_range(0.5, 2.0)
		"walk", "run":
			var run := b.st == "run"; var w := b.goal - b.p; w.y = 0.0; var l := w.length(); b.v = move_toward(b.v, 2.7 if run else 0.40, dt * (9.0 if run else 1.2)); b.stride = move_toward(b.stride, 1.0 if run else 0.55, dt * 5.0); b.gait = fposmod(b.gait + dt * TAU * b.v / (0.8 * sin(0.62 * maxf(b.stride, 0.3)) * b.size), TAU)
			if l > 0.03: var y := atan2(w.x, w.z); b.yaw = rotate_toward(b.yaw, y, dt * (11.0 if run else 3.0)); var fd := Vector3(sin(b.yaw), 0, cos(b.yaw)); b.p += fd * minf(b.v * dt, l); b.p.y = region.h(b.p.x, b.p.z)
			b.to_turn = 0.0; b.brisk = 26.0; b.to_nod = 0.30 if run else 0.05 + 0.16 * sin(b.gait * 2.0)
			if run: b.ph += dt * TAU * 7.0; b.wing = 2.0 + 0.8 * sin(b.ph) + 0.2; b.hop = absf(sin(b.gait)) * 0.035
			if l < 0.09 or b.t <= 0.0: b.wing = 0.0; b.hop = 0.0; b.v = 0.0; b.st = "stand"; b.t = rng.randf_range(0.8, 2.0) if run else rng.randf_range(0.2, 1.2); b.to_nod = -0.2 if run else 0.0

func _next(b: Bird, f: Dictionary) -> void:
	if rng.randf() < 0.66: b.st = "peck"; b.pecks = rng.randi_range(7, 24); b.beat_t = 0.0; b.to_turn = rng.randf_range(-0.25, 0.25); return
	for n in 5:
		var a := b.yaw + rng.randf_range(-1.9, 1.9); var d := rng.randf_range(0.35, 1.5); var g := b.p + Vector3(sin(a) * d, 0, cos(a) * d); if Vector2(g.x - f.c.x, g.z - f.c.z).length() > float(f.r): var c: Vector3 = f.c - b.p; c.y = 0.0; g = b.p + c.limit_length(d)
		g = region.at(g.x, g.z); if _open(b.p, g + (g - b.p).normalized() * 0.25): b.goal = g; b.st = "walk"; b.t = 9.0; b.v = 0.0; return
	b.t = 1.0

## Something large has come too close.
func _bolt(b: Bird, f: Dictionary, away: Vector2) -> void:
	var best := Vector3.ZERO; var bs := -99.0
	for a in [0.0, 0.5, -0.5, 1.1, -1.1, 1.8, -1.8]:
		var w := away.rotated(a + rng.randf_range(-0.2, 0.2)); var g := region.at(b.p.x + w.x * 3.4, b.p.z + w.y * 3.4); if not _open(b.p, g): g = region.at(b.p.x + w.x * 1.6, b.p.z + w.y * 1.6); if not _open(b.p, g + Vector3(w.x, 0, w.y) * 0.2): continue
		var s := -absf(a) * 1.2 - maxf(0.0, Vector2(g.x - f.c.x, g.z - f.c.z).length() - float(f.r) * 1.6) * 0.8 + b.p.distance_to(g) * 0.5; if s > bs: bs = s; best = g
	if bs < -90.0: return
	b.goal = best; b.st = "run"; b.t = 2.2; b.v = 1.4; G.s.stat.hens = int(G.s.stat.get("hens", 0)) + 1
	if f.fuss <= 0.0: f.fuss = 0.7; Snd.at("hen_fuss", b.p + Vector3(0, 0.3, 0), 0.0, 0.10)

# ---- crows, and the wren
func _perch(b: Bird, dt: float, hp: Vector3) -> void:
	var small := b.k == "wren"; b.t -= dt; b.beat_t -= dt; b.call_t -= dt; if b.st == "fly": _fly(b, dt, hp); return
	_toward(b, dt); var d := b.p.distance_to(hp + Vector3(0, 1, 0)); var on: bool = G.dir != null and G.dir.on; var shy := (1.7 + hero_v * 0.25) if small else (3.0 + hero_v * 0.85); if on: shy *= 0.4
	if b.fright > 0.0: b.fright -= dt; if b.fright <= 0.0: _off(b, hp); return
	if d < shy and b.fright <= 0.0: _off(b, hp); return
	if b.hop > 0.0 or b.v > 0.0:
		# a hop in place, turning a little
		b.v -= dt; b.hop = maxf(0.0, sin(clampf(b.v / 0.22, 0.0, 1.0) * PI)) * (0.02 if small else 0.05); if b.v <= 0.0: b.hop = 0.0; b.v = 0.0
	if b.call_t <= 0.0 and d < 70.0 and not on: b.st = "call"; b.t = 0.9 if small else 1.1; b.beat_t = 0.0; b.pecks = 3; b.call_t = rng.randf_range(9.0, 20.0) if small else rng.randf_range(14.0, 60.0); Snd.at("wren_song" if small else "crow", b.p + Vector3(0, 0.2, 0), 0.0, 0.07)
	if b.st == "call":
		b.brisk = 14.0; if b.beat_t <= 0.0: b.beat_t = 0.17; b.to_nod = 0.30 if b.to_nod < 0.0 else -0.30; b.to_turn = 0.0
		if b.t <= 0.0: b.st = "sit"; b.to_nod = 0.0; b.t = 0.6
	elif b.beat_t <= 0.0:
		var q := rng.randf(); b.brisk = 20.0; b.beat_t = rng.randf_range(0.3, 1.8); b.to_nod = rng.randf_range(-0.15, 0.25); b.to_turn = rng.randf_range(-1.1, 1.1)
		if seats[b.seat].ground and q < 0.6: b.to_nod = 1.75; b.to_turn = 0.0; b.beat_t = 0.18; b.brisk = 24.0
		elif q < 0.12: b.to_nod = 0.8; b.to_turn = 2.1 * signf(rng.randf() - 0.5); b.beat_t = rng.randf_range(0.8, 1.8); b.brisk = 8.0   # seeing to its feathers
		elif q < 0.20 and d < 45.0: b.v = 0.22; b.yaw += rng.randf_range(-0.6, 0.6) if seats[b.seat].ground or small else PI * float(rng.randi() % 2)

func _off(b: Bird, hp: Vector3) -> void:
	var small := b.k == "wren"; var best := -1; var bs := 1e9; var up := b.p + Vector3(0, 0.2, 0)
	for i in seats.size():
		if taken.has(i): continue
		var p: Vector3 = seats[i].p; var d := p.distance_to(b.p); var h := p.distance_to(hp)
		var fit := d < 14.0 and d > 1.5 and h > 3.2 if small else d < 95.0 and d > 9.0 and h > 20.0
		if not fit: continue
		var s := d * rng.randf_range(0.6, 1.6) + (30.0 if (p - b.p).normalized().dot((hp - b.p).normalized()) > 0.5 else 0.0); if s < bs: bs = s; best = i
	taken.erase(b.seat); b.seat = -1; var away := b.p - hp; away.y = 0.0; away = away.normalized().rotated(Vector3.UP, rng.randf_range(-0.7, 0.7)); b.A = b.p
	if best >= 0: taken[best] = b; b.seat = best; b.D = seats[best].p; var l := b.A.distance_to(b.D); var w := (b.D - b.A).normalized(); b.B = b.A + (w + away * 0.8).normalized() * l * 0.3 + Vector3(0, minf(2.0 + l * 0.14, 9.0) if not small else 0.8, 0); b.C = b.D - w * l * 0.22 + Vector3(0, minf(1.0 + l * 0.08, 5.0) if not small else 0.6, 0)
	else: b.D = b.A + away * 80.0 + Vector3(0, 30, 0); b.B = b.A + away * 18.0 + Vector3(0, 9, 0); b.C = b.A + away * 50.0 + Vector3(0, 22, 0)
	b.far = maxf(b.A.distance_to(b.B) + b.B.distance_to(b.C) + b.C.distance_to(b.D), 1.0) * 0.92; b.s = 0.0; b.v = 2.5; b.st = "fly"; b.ph = 0.0; b.hop = 0.0; b.to_nod = 0.0; b.to_turn = 0.0; Snd.at("flutter", up, -8.0 if small else 0.0, 0.12)
	if not small:
		G.s.stat.crows = int(G.s.stat.get("crows", 0)) + 1
		if rng.randf() < 0.5: Snd.at("crow", up, 0.0, 0.07)
		for o in perched: if o != b and o.st != "fly" and o.st != "gone" and o.fright <= 0.0 and o.k == "crow" and o.p.distance_squared_to(b.p) < 60.0: o.fright = rng.randf_range(0.08, 0.7)

func _fly(b: Bird, dt: float, hp: Vector3) -> void:
	var left := b.far - b.s; var top := 5.0 if b.k == "wren" else 9.5; b.v = move_toward(b.v, clampf(left * 1.5 + 1.0, 1.2, top) if b.seat >= 0 else top, dt * 9.0); b.s += b.v * dt; var u := clampf(b.s / b.far, 0.0, 1.0); var was := b.p; b.p = b.A.bezier_interpolate(b.B, b.C, b.D, u); var w := (b.p - was) / dt; _toward(b, dt)
	if w.length() > 0.3:
		var y := atan2(w.x, w.z); var dy := angle_difference(b.yaw, y); b.yaw += dy * minf(1.0, dt * 9.0); b.roll = lerpf(b.roll, clampf(-dy * 2.0, -0.7, 0.7), minf(1.0, dt * 6.0)); var flare := smoothstep(5.0, 0.5, left) if b.seat >= 0 else 0.0; b.pitch = lerpf(b.pitch, 0.26 - atan2(w.y, Vector2(w.x, w.z).length()) * 0.7 - flare * 0.9, minf(1.0, dt * 7.0))
	var hard := left < 5.0 or b.s < 9.0; var glide := not hard and fmod(b.s, 17.0) > 11.0; b.way = move_toward(b.way, 0.10 if glide else 1.0 if hard else 0.75, dt * 5.0); b.ph += dt * TAU * ((13.0 if b.k == "wren" else 5.2) if hard else (11.0 if b.k == "wren" else 3.9)); b.wing = 2.0 + b.way * sin(b.ph) + 0.12
	if u >= 1.0:
		if b.seat >= 0:
			var yaw := b.yaw; _sit(b, b.seat)
			if absf(angle_difference(b.yaw, yaw)) > PI * 0.5: b.yaw += PI
		else: b.st = "gone"; b.wing = 0.0; b.t = 25.0

## A bird that found nowhere to sit comes home once the coast is clear.
func _return(b: Bird, dt: float, hp: Vector3) -> void:
	b.t -= dt; if b.t > 0.0: return
	b.t = 3.0; if seats[b.home].p.distance_to(hp) > (9.0 if b.k == "wren" else 70.0) and not taken.has(b.home): _sit(b, b.home)

# ---- the geese
func _fly_skein(dt: float) -> void:
	if haze != G.atmos.env.fog_light_color: haze = G.atmos.env.fog_light_color; find_child("goose", false, false).material_override.set_shader_parameter("haze", haze)
	if leaving: _go_south(dt); return
	skein_a = fposmod(skein_a + dt * 13.0 / skein_r, TAU); var t := Time.get_ticks_msec() * 0.001
	for i in skein.size():
		var b := skein[i]; var n := (i + 1) / 2; var side := 1.0 if i % 2 else -1.0; var a := skein_a - n * 2.5 / skein_r; var r := skein_r + side * n * (2.7 if side > 0.0 else 2.4) + sin(t * 0.7 + i * 2.1) * 0.35
		b.p = skein_at + Vector3(sin(a) * r, sin(t * 0.45 + i) * 0.5 + sin(a * 2.0) * 5.0, cos(a) * r); b.yaw = a + PI * 0.5; b.roll = -0.10; b.pitch = 0.0; b.wing = 2.05 + sin(t * TAU * 2.7 - n * 0.55 + b.ph) * 0.9; _put(b)
	skein_node.global_position = skein[0].p

## They come from the north, pass low over the hero's head and go on until they are out of sight. It happens once.
func _go_south(dt: float) -> void:
	if leave_t > 0.0:
		if G.dir == null or G.dir.on or G.busy > 0 or not G.main.playing: return
		leave_t -= dt; if leave_t > 0.0: return
		var cam := get_viewport().get_camera_3d(); var facing := cam != null and cam.global_basis.z.z > 0.0; skein_at = G.hero.global_position + Vector3(-9, 0, -240 if facing else -70);   # never out of thin air: from far off, or from behind
		skein_at.y = maxf(skein_at.y, region.h(skein_at.x, skein_at.z)) + 22.0; skein_a = 0.0; G.set_flag("geese_gone")
	skein_a += dt * 13.5; var t := Time.get_ticks_msec() * 0.001; skein_at.y += dt * (0.5 if skein_a < 260.0 else 2.2)
	if not waved and skein_at.z + skein_a > G.hero.global_position.z + 150.0 and G.main.with_wren() and not G.hero.fighting() and G.dir.bark_t <= 0.0: waved = G.dir.bark("geese.gone")
	for i in skein.size():
		var b := skein[i]; var n := (i + 1) / 2; var side := 1.0 if i % 2 else -1.0
		b.p = skein_at + Vector3(side * n * 2.6 + sin(t * 0.7 + i * 2.1) * 0.35, sin(t * 0.45 + i) * 0.5, skein_a - n * 2.5); b.yaw = 0.0; b.roll = 0.0; b.pitch = -0.04; b.wing = 2.05 + sin(t * TAU * 2.7 - n * 0.55 + b.ph) * 0.9; _put(b)
	skein_node.global_position = skein[0].p
	if skein_a > 760.0: skein.clear(); skein_node.queue_free()
