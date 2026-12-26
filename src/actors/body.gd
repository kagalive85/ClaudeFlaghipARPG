class_name Body
extends Node3D
## The visible half of any animated character: skeleton, clothes, animation layers, cloth, gaze, face and hands.
## Model front is +Z. Movement and rules live elsewhere.

signal clip_event(name: String)
signal clip_done(name: String)

const SPINE := ["spine_01", "spine_02", "spine_03", "neck_01", "head", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l", "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r"]
static var libs := {}
static var tables := {}     # family -> {clip name -> {len, loop, adv, ev, stride}}
static var hands := {}
static var grip := {}
static var packed := {}

var dye := {}                   # which painted material replaces which (see Looks)
var clips := {}             # this family's table
var skel: Skeleton3D
var player: AnimationPlayer
var tree: AnimationTree
var graph: AnimationNodeBlendTree
var family := "human"
var meshes: Array[MeshInstance3D] = []
var faces: Array[MeshInstance3D] = []
var slots := {}
var bones := {}
var fx: SkeletonModifier3D
var spring: SpringBoneSimulator3D
var anchors := {}
var cur := ""               # clip in the action layer
var cur_t := 0.0
var cur_speed := 1.0
var act_w := 0.0
var act_to := 0.0
var act_rate := 8.0
var slot := 0
var hold := false
var repose := ""   # in a scene: the pose this person was given, and goes back to after a gesture
var up_cur := ""
var up_w := 0.0
var up_to := 0.0
var up_t := 0.0
var up_len := 0.0
var speed_mul := 1.0        # hit-stop and slows
var loco := Vector2.ZERO
var gait := {}              # x: strafe, y: forward positions in the blend space
var ev_done := {}
var air_w := 0.0
var air_to := 0.0
var shape_ix := {}
var mouth := {}
var mouth_to := {}
var skirts: SkeletonModifier3D
var blink_t := 2.0
var mood := {}
var base_clip := "idle"
const HIPS := 1.033         # how high the hero carries his hips; the clips were cut for him
var size := 1.0             # leg length against the hero's, so borrowed clips keep everybody's feet on the ground

static func boot() -> void:
	if tables.size(): return
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/clips.json")); tables["human"] = j.clips
	for h in j.hands: hands[h] = {}; for b in j.hands[h]: var q: Array = j.hands[h][b]; hands[h][b] = Quaternion(q[0], q[1], q[2], q[3])
	for s in j.grip:
		var g: Dictionary = j.grip[s]; var u := Vector3(g.up[0], g.up[1], g.up[2]).normalized(); var e := Vector3(g.edge[0], g.edge[1], g.edge[2]); e = (e - u * e.dot(u)).normalized(); grip[s] = Transform3D(Basis(u.cross(e), u, e), Vector3(g.pos[0], g.pos[1], g.pos[2]))
	for f in DirAccess.get_files_at("res://assets/anim"):
		f = f.trim_suffix(".remap")
		if f.ends_with(".res"): packed[f.get_basename()] = load("res://assets/anim/" + f)
	for f in packed:
		if f == "human": continue
		var p := "res://data/clips_%s.json" % f
		if FileAccess.file_exists(p): tables[f] = JSON.parse_string(FileAccess.get_file_as_string(p)).clips

## A trimmed library so small actors do not pay for every clip in the game.
static func library(fam: String, names: Array) -> AnimationLibrary:
	var key := fam + "|" + ",".join(names)
	if libs.has(key): return libs[key]
	var src: AnimationLibrary = packed[fam]
	if names.is_empty(): libs[key] = src; return src
	var l := AnimationLibrary.new()
	for n in names:
		if src.has_animation(n): l.add_animation(n, src.get_animation(n))
		else: push_warning("no clip " + n + " in " + fam)
	libs[key] = l; return l

static func create(model: String, opts := {}) -> Body:
	boot(); var b := Body.new(); b.name = model; b.family = opts.get("family", "human"); b.clips = tables[b.family]; b.size = opts.get("motion", 1.0); b._build("res://assets/characters/%s.glb" % model if not model.begins_with("res://") else model, opts); return b

func _build(path: String, opts: Dictionary) -> void:
	dye = opts.get("dye", {}); var s: Node = load(path).instantiate(); skel = s.find_child("Skeleton3D", true, false); if skel == null: skel = _find_skel(s)
	var holder := skel.get_parent(); skel.owner = null; holder.remove_child(skel); add_child(skel); skel.name = "Skeleton3D"; s.queue_free()
	for c in skel.get_children(): if c is MeshInstance3D: _adopt(c)
	for i in skel.get_bone_count(): bones[skel.get_bone_name(i)] = i
	if family == "human" and bones.has("pelvis"): size = skel.get_bone_global_rest(bones.pelvis).origin.y / HIPS
	skel.motion_scale = size
	player = AnimationPlayer.new(); player.name = "Player"; add_child(player); player.root_node = NodePath(".."); player.add_animation_library("", library(family, opts.get("clips", []))); player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; player.deterministic = false
	if family != "human" and not opts.has("gait"):
		opts.gait = {Vector2.ZERO: "idle"}
		for g in ["walk", "trot", "run", "fly"]: if clips.has(g): opts.gait[Vector2(0, clips[g].stride * {"walk": 1.0, "trot": 1.5, "run": 1.7, "fly": 1.0}[g])] = g
	gait = opts.get("gait", {Vector2(0, 0): "idle", Vector2(0, 1.2): "walk", Vector2(0, 5.6): "jog", Vector2(0, 9.0): "sprint", Vector2(0, -1.3): "walk_back", Vector2(-4.6, 0.3): "strafe_l", Vector2(4.6, 0.3): "strafe_r"}); base_clip = gait.get(Vector2.ZERO, "idle")
	_graph(opts); if family == "human": hand("l", "relax"); hand("r", "relax")
	fx = load("res://src/actors/rig_fx.gd").new(); fx.name = "Fx"; skel.add_child(fx); fx.setup(self); _springs(opts)
	if path.ends_with("/death.glb"): lord = true; crown(1 + (G.s.hours.size() if G.s else 0))   # one was lit when they met, and one more for every Hour brought home

func _find_skel(n: Node) -> Skeleton3D:
	if n is Skeleton3D: return n
	for c in n.get_children(): var r := _find_skel(c); if r: return r
	return null

func _adopt(mi: MeshInstance3D) -> void:
	Mats.paint_mesh(mi, dye); meshes.append(mi); mi.gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC; mi.extra_cull_margin = 0.6
	if mi.mesh.get_blend_shape_count() > 0:
		faces.append(mi); for i in mi.mesh.get_blend_shape_count(): shape_ix[mi.mesh.get_blend_shape_name(i)] = i
	if mi.name.begins_with("lashes") or mi.name.begins_with("brows") or mi.name.begins_with("eye") or mi.name.begins_with("teeth"): mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _graph(opts: Dictionary) -> void:
	graph = AnimationNodeBlendTree.new(); var sp := AnimationNodeBlendSpace2D.new(); sp.min_space = Vector2(-12, -12); sp.max_space = Vector2(12, 12); sp.sync = true; sp.auto_triangles = true
	for p in gait: var a := AnimationNodeAnimation.new(); a.animation = gait[p]; sp.add_blend_point(a, p, -1, StringName(gait[p]))
	if gait.size() < 4: sp.add_blend_point(_an(base_clip), Vector2(-3, -3), -1, &"pad_a"); sp.add_blend_point(_an(base_clip), Vector2(3, -3), -1, &"pad_b")
	graph.add_node("loco", sp); graph.add_node("loco_ts", AnimationNodeTimeScale.new()); graph.connect_node("loco_ts", 0, "loco"); var last := "loco_ts"
	if opts.get("air", family == "human" and opts.get("clips", []).is_empty()): graph.add_node("air", _an("jump_loop")); graph.add_node("air_mix", AnimationNodeBlend2.new()); graph.connect_node("air_mix", 0, last); graph.connect_node("air_mix", 1, "air"); last = "air_mix"
	for k in 2: graph.add_node("a%d" % k, _an(base_clip)); graph.add_node("s%d" % k, AnimationNodeTimeScale.new()); graph.add_node("k%d" % k, AnimationNodeTimeSeek.new()); graph.connect_node("s%d" % k, 0, "a%d" % k); graph.connect_node("k%d" % k, 0, "s%d" % k)
	graph.add_node("ab", AnimationNodeBlend2.new()); graph.connect_node("ab", 0, "k0"); graph.connect_node("ab", 1, "k1"); graph.add_node("act", AnimationNodeBlend2.new()); graph.connect_node("act", 0, last); graph.connect_node("act", 1, "ab"); last = "act"
	if family == "human":
		graph.add_node("up_a", _an(base_clip)); graph.add_node("up_k", AnimationNodeTimeSeek.new()); graph.connect_node("up_k", 0, "up_a"); var u := AnimationNodeBlend2.new(); u.filter_enabled = true
		for b in SPINE: u.set_filter_path(NodePath("Skeleton3D:" + b), true)
		graph.add_node("up", u); graph.connect_node("up", 0, last); graph.connect_node("up", 1, "up_k"); last = "up"
	graph.connect_node("output", 0, last); tree = AnimationTree.new(); tree.name = "Tree"; tree.tree_root = graph; add_child(tree); tree.anim_player = NodePath("../Player"); tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; tree.deterministic = false; tree.active = true

func _an(n: String) -> AnimationNodeAnimation: var a := AnimationNodeAnimation.new(); a.animation = n; return a

## Coat tails, skirts, cloaks and braids. Chains are named prefix_ring_joint.
func _springs(opts: Dictionary) -> void:
	var roots := []; for b in bones: if b.ends_with("_0") and bones.has(b.trim_suffix("_0") + "_1"): roots.append(b.trim_suffix("_0"))
	if roots.is_empty(): return
	spring = SpringBoneSimulator3D.new(); spring.name = "Cloth"; skel.add_child(spring); spring.setting_count = roots.size(); var o: Dictionary = opts.get("cloth", {})
	for i in roots.size():
		var r: String = roots[i]; var n := 1; while bones.has("%s_%d" % [r, n]): n += 1
		spring.set_root_bone_name(i, r + "_0"); spring.set_end_bone_name(i, "%s_%d" % [r, n - 1]); spring.set_extend_end_bone(i, true); spring.set_end_bone_length(i, o.get("tip", 0.16)); spring.set_end_bone_direction(i, SkeletonModifier3D.BONE_DIRECTION_FROM_PARENT)
		var soft := 0.4 if r.begins_with("braid") or r.begins_with("tail") else 1.0; spring.set_stiffness(i, o.get("stiff", 1.1) * soft); spring.set_drag(i, o.get("drag", 0.42)); spring.set_gravity(i, o.get("gravity", 0.55)); spring.set_radius(i, 0.03); spring.set_enable_all_child_collisions(i, not (r.begins_with("skirt") or r.begins_with("coat")))
	if family != "human": return
	for s in "lr":
		for q in [["thigh_", 0.085, 0.46, 0.22], ["calf_", 0.075, 0.44, 0.20]]:
			var c := SpringBoneCollisionCapsule3D.new(); spring.add_child(c); c.bone_name = q[0] + s; c.radius = q[1] * size; c.height = q[2] * size; c.position_offset = Vector3(0, q[3] * size, 0)
	var hem = load("res://src/actors/hem.gd").new(); hem.name = "Hem"
	if hem.setup(self, o.get("tip", 0.16)): skel.add_child(hem); skirts = hem
	else: hem.free()

# ------------------------------------------------------------------ clothes
func wear(where: String, model: String) -> void:
	if skirts: skirts.measure(where, where + "_" + model)
	if slots.has(where):
		for m in slots[where]: meshes.erase(m); m.queue_free()
		slots.erase(where)
	if model == "": return
	var p := "res://assets/characters/gear/%s_%s.glb" % [where, model]
	if not ResourceLoader.exists(p): return
	var s: Node = load(p).instantiate(); slots[where] = []
	for mi in s.find_children("*", "MeshInstance3D", true, false): mi.owner = null; mi.get_parent().remove_child(mi); skel.add_child(mi); mi.skeleton = NodePath(".."); _adopt(mi); slots[where].append(mi)
	s.queue_free(); fx_set("seen", 1.0)

# ------------------------------------------------------------------ Death's mask and his crown of candles
const PARTS := {"mask": ["bone:efe8da", "bone:1a1412", "bone:0c0a0a"], "crown": ["bronze:7a6242", "bone:e6dcc4", "iron:1a1614"]}   # pieces of the head of death.glb, by the names of their materials
const WICKS := [[0, .1933, 2.4466], [.0502, .1769, 2.4582], [-.0502, .1769, 2.4815], [.0869, .1321, 2.4699], [-.0869, .1321, 2.4699], [.1003, .0710, 2.4816], [-.1003, .0710, 2.4582], [.0869, .0099, 2.4466], [-.0869, .0099, 2.4466], [.0502, -.0349, 2.4582], [-.0502, -.0349, 2.4815], [0, -.0513, 2.4699]]   # x, forward, height, in the order in which they are lit
static var gone: StandardMaterial3D
var flames: Node3D
var lord := false   # this is Death himself

## Take a part of Death's head piece off, or put it back.
func part(which: String, on: bool) -> void:
	if gone == null: gone = StandardMaterial3D.new(); gone.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; gone.alpha_scissor_threshold = 0.5; gone.albedo_color = Color(0, 0, 0, 0)
	for mi in meshes:
		for i in mi.mesh.get_surface_count():
			var m: Material = mi.mesh.surface_get_material(i)
			if m and m.resource_name in PARTS[which]: mi.set_surface_override_material(i, Mats.get_mat(m.resource_name) if on else gone)
	if which == "crown" and not on and flames: flames.queue_free(); flames = null

## Light the candles on the crown. Somebody who has no crown of his own is given Death's.
const JOINT := Vector3(0, 2.2081, 0.0478)   # Death's head joint: everything of the crown is measured from there
func crown(lit: int) -> void:
	if flames: flames.queue_free(); flames = null
	var top := Node3D.new(); top.name = "Crown"; flames = top
	if not lord:
		var s: Node = load("res://assets/characters/death.glb").instantiate()
		for mi in s.find_children("*", "MeshInstance3D", true, false):
			for i in mi.mesh.get_surface_count():
				var m: Material = mi.mesh.surface_get_material(i)
				if m == null or not m.resource_name in PARTS.crown: continue
				var arr: Array = mi.mesh.surface_get_arrays(i); arr[Mesh.ARRAY_BONES] = null; arr[Mesh.ARRAY_WEIGHTS] = null; var V: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				for k in V.size(): V[k] -= JOINT
				arr[Mesh.ARRAY_VERTEX] = V; var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
				var c := MeshInstance3D.new(); c.mesh = am; c.set_surface_override_material(0, Mats.get_mat(m.resource_name)); top.add_child(c)
		s.free()
	top.add_child(Fx.candles(WICKS.map(func(w): return Vector3(w[0], w[2], w[1]) - JOINT), lit))
	var lamp := OmniLight3D.new(); lamp.light_color = Color("ffb257"); lamp.light_energy = 0.10 + 0.05 * lit; lamp.omni_range = 1.5; lamp.omni_attenuation = 1.4; lamp.light_specular = 0.3; lamp.position = Vector3(0, 0.36, 0.02); lamp.distance_fade_enabled = true; lamp.distance_fade_begin = 25.0; lamp.distance_fade_length = 8.0; top.add_child(lamp)
	var h: Transform3D = skel.get_bone_global_rest(bones.head); anchor("head").add_child(top); top.transform = h.affine_inverse() * Transform3D(Basis() if lord else Basis().scaled(SEAT_K), h.origin + (Vector3.ZERO if lord else SEAT))
const SEAT := Vector3(0, -0.040, -0.0137)   # how the crown sits: round the hat, its foot on the brim
const SEAT_K := Vector3(1.0, 1.0, 0.99)

func anchor(bone: String) -> BoneAttachment3D:
	if not anchors.has(bone): var a := BoneAttachment3D.new(); a.bone_name = bone; skel.add_child(a); a.bone_name = bone; anchors[bone] = a
	return anchors[bone]

## Put a weapon or prop in a hand. Its +Y is the shaft and +Z the cutting edge.
func hold_in(side: String, node: Node3D, spin := 0.0) -> void:
	if node.get_parent(): node.get_parent().remove_child(node)
	anchor("hand_" + side).add_child(node); node.transform = grip[side] * Transform3D(Basis(Vector3.UP, spin), Vector3.ZERO)

func hand(side: String, pose: String) -> void:
	if family != "human" or not hands.has(pose): return
	for b in hands[pose]: if b.ends_with("_" + side) and bones.has(b): skel.set_bone_pose_rotation(bones[b], hands[pose][b])

## The fingers find another pose over a while.
func hands_to(pose: String, wait := 0.0, secs := 0.5) -> void:
	if family != "human" or not hands.has(pose): return
	var from := {}; for b in hands[pose]: if bones.has(b): from[b] = skel.get_bone_pose_rotation(bones[b])
	var tw := create_tween(); tw.tween_interval(maxf(wait, 0.001)); tw.tween_method(_fingers.bind(from, pose), 0.0, 1.0, secs)
func _fingers(u: float, from: Dictionary, pose: String) -> void: for b in from: skel.set_bone_pose_rotation(bones[b], (from[b] as Quaternion).slerp(hands[pose][b], u))

func bone_at(b: String) -> Vector3: return skel.global_transform * skel.get_bone_global_pose(bones.get(b, 0)).origin + Vector3(0, fx.drop if fx and fx.plant else 0.0, 0)   # the feet may have pulled the hips down

func fx_set(k: String, v) -> void:
	for m in meshes: if is_instance_valid(m): m.set_instance_shader_parameter(k, v)

# ------------------------------------------------------------------ action layer
func play(n: String, o := {}) -> void:
	if not clips.has(n): push_warning("missing clip " + n); return
	var blend: float = o.get("blend", 0.12); slot = 1 - slot; graph.get_node("a%d" % slot).animation = n; tree.set("parameters/k%d/seek_request" % slot, o.get("from", 0.0)); cur = n; cur_t = o.get("from", 0.0); cur_speed = o.get("speed", 1.0); hold = o.get("hold", false) or clips[n].loop; act_to = 1.0; ev_done.clear(); mix_rate = 1.0 / maxf(blend, 0.001)
	if act_w < 0.02: tree.set("parameters/ab/blend_amount", float(slot)); mix = float(slot)
	act_rate = 1.0 / maxf(blend, 0.001)

var mix := 0.0
var mix_rate := 8.0

func stop(blend := 0.2) -> void: act_to = 0.0; act_rate = 1.0 / maxf(blend, 0.001); cur = ""

func busy() -> bool: return cur != ""

func length(n := "") -> float: return clips.get(n if n != "" else cur, {}).get("len", 0.0)

## Metres travelled along the facing direction by the current clip at time t.
func advance_at(n: String, t: float) -> float:
	var a: Array = clips.get(n, {}).get("adv", []); if a.is_empty(): return 0.0
	var f := clampf(t / clips[n].len, 0.0, 1.0) * (a.size() - 1); var i := int(f); return size * (a[i] if i >= a.size() - 1 else lerpf(a[i], a[i + 1], f - i))

func play_upper(n: String, o := {}) -> void:
	if not graph.has_node("up"): return
	graph.get_node("up_a").animation = n; tree.set("parameters/up_k/seek_request", 0.0); up_cur = n; up_to = 1.0; up_t = 0.0; up_len = INF if clips[n].loop or o.get("hold", false) else clips[n].len / o.get("speed", 1.0)

func stop_upper() -> void: up_to = 0.0; up_cur = ""

func move_blend(v: Vector2) -> void: loco = v

func _process(dt: float) -> void: tick(dt)

func tick(dt: float) -> void:
	var d := dt * speed_mul; var v := loco; tree.set("parameters/loco/blend_position", v); var sp := v.length(); var stride := 1.0; var rate := 1.0
	if sp > 0.15:
		var pts := gait.keys(); var ws := 0.0; stride = 0.0
		for p in pts: if p != Vector2.ZERO: var w: float = 1.0 / (0.05 + p.distance_squared_to(v)); ws += w; stride += w * clips.get(gait[p], {}).get("stride", 1.5) * size
		rate = clampf(sp / maxf(stride / ws, 0.2), 0.55, 2.4)
	tree.set("parameters/loco_ts/scale", rate)
	if graph.has_node("air"): air_w = move_toward(air_w, air_to, dt * 7.0); tree.set("parameters/air_mix/blend_amount", smoothstep(0.0, 1.0, air_w))
	for k in 2: tree.set("parameters/s%d/scale" % k, cur_speed if k == slot else 0.6)
	mix = move_toward(mix, float(slot), dt * mix_rate); tree.set("parameters/ab/blend_amount", smoothstep(0.0, 1.0, mix)); act_w = move_toward(act_w, act_to, dt * act_rate); tree.set("parameters/act/blend_amount", smoothstep(0.0, 1.0, act_w))
	# A chair or a bed is as high as it is, whoever uses it.
	if skirts and skirts.active == cur.begins_with("propped"): skirts.active = not skirts.active   # in bed, skirts are the quilt's business
	var seated := cur in ["sit_chair", "sit_talk", "sit_down", "sit_log", "sit_log_talk", "cradled", "cradled_offer", "lie", "propped", "propped_talk", "propped_hand", "propped_rest"]; if seated or skel.motion_scale != size: skel.motion_scale = move_toward(skel.motion_scale, 1.0 if seated else size, dt * 2.4)
	if graph.has_node("up"): up_w = move_toward(up_w, up_to, dt * 6.0); tree.set("parameters/up/blend_amount", smoothstep(0.0, 1.0, up_w)); up_t += d; if up_cur != "" and up_t > up_len - 0.15: stop_upper()
	tree.advance(d)
	if cur != "":
		cur_t += d * cur_speed; var c: Dictionary = clips[cur]
		for e in c.get("ev", {}):
			var t = c.ev[e]; if t is Array: t = t[0]
			if t is float and cur_t >= t and not ev_done.has(e): ev_done[e] = true; clip_event.emit(e)
		if not hold and cur_t >= c.len - 0.02:
			var n := cur
			if repose == "" or repose == n: stop(0.22)
			else: play(repose, {hold = true, blend = 0.4})
			clip_done.emit(n)
	_face(dt)

# ------------------------------------------------------------------ face
func shape(n: String, v: float) -> void:
	var i: int = shape_ix.get(n, -1); if i < 0: return
	for f in faces: if f.mesh.get_blend_shape_count() > i: f.set_blend_shape_value(i, v)

func feel(m: Dictionary) -> void: mood = m

func _face(dt: float) -> void:
	if faces.is_empty(): return
	blink_t -= dt; var b := clampf(1.0 - absf(blink_t + 0.07) / 0.07, 0.0, 1.0)
	if blink_t < -0.14: blink_t = randf_range(1.6, 5.5)
	var bl: float = maxf(maxf(b, clampf(mood.get("eyeBlink", 0.0) - (fx.sight.y * 0.9 if fx else 0.0), 0.0, 1.0)), smoothstep(0.8, 2.2, cur_t) if cur == "propped_rest" else 0.0); shape("eyeBlinkLeft", bl); shape("eyeBlinkRight", bl)
	for k in mouth_to: mouth[k] = lerpf(mouth.get(k, 0.0), mouth_to[k], 1.0 - exp(-dt * 18.0)); shape(k, mouth[k])
	for k in mood: if k != "eyeBlink": mouth["m_" + k] = lerpf(mouth.get("m_" + k, 0.0), mood[k], 1.0 - exp(-dt * 5.0)); shape(k, mouth["m_" + k])
