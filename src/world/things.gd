class_name Thing
extends Node3D
## Anything in the world that can be used, opened, read, dug up, lit or walked through.

static var list: Array[Thing] = []
var it := {}
var kind := ""
var id := ""
var reach := 2.6
var spot := Vector3.ZERO
var used := false
var model: Node3D
var bits := []                  # glow nodes for gravesight
var hot := false
var shown := true
var parts_ := {}

const VERB := {"chest": "Open the chest", "whisperstone": "Listen", "dig": "Dig", "lore": "Read", "herb": "Pick", "waystone": "Rest", "shrine": "Light the lantern", "gate": "Enter", "door": "Enter", "lucan_letter": "Read", "bed": "Sleep", "campfire": "Sit by the fire", "stand": "Take", "heartbloom": "Cut", "lever": "Turn", "lantern": "Light", "grave": "Read the stone", "stash": "Open the chest", "arena": "Enter the ring", "ward": "Break the ward", "bell": "Ring the bell", "key": "Pick it up", "super": "Knock"}

static func make(d: Dictionary, r: Region) -> Node3D:
	var k: String = String(d.k).get_file(); var t := Thing.new(); t.it = d; t.kind = k; t.id = d.get("id", "%s_%d_%d" % [k, int(d.x), int(d.z)]); t.set_meta("region", r)
	if d.k == "make/campfire": t.kind = "campfire"
	elif d.k == "make/bed_square": t.kind = "tansy_bed"
	elif k == "lantern_post": t.kind = "lantern"
	elif not (String(d.k).begins_with("play/") or String(d.k).begins_with("sanct/") or String(d.k).begins_with("great/")): t.kind = "scenery"
	elif String(d.k).begins_with("sanct/"): t.kind = "sanct"
	return t

func _enter_tree() -> void: list.append(self)
func _exit_tree() -> void: list.erase(self)

func _ready() -> void: _build(); check()

func skey() -> String: return id.substr(4)
func add(k: String) -> Node3D:
	var m: Node3D = Kit.spawn(k) if Kit.has(k) else null; if m: add_child(m)
	return m

func solid(k: String, on := true) -> void:
	if parts_.has("body"): parts_.body.queue_free(); parts_.erase("body")
	if not on or not Kit.has(k): return
	var sh := Kit.shape(k); if sh.is_empty(): return
	var b := StaticBody3D.new(); b.collision_layer = 1 | 64; b.collision_mask = 0
	for q in sh: var c := CollisionShape3D.new(); c.shape = q.shape; c.transform = q.xf; b.add_child(c)
	add_child(b); parts_.body = b

func _build() -> void:
	used = G.done(id)
	match kind:
		"chest": model = add("play/chest"); solid("play/chest"); reach = 2.3; spot = Vector3(0, 0.4, 0); _lid(used)
		"whisperstone": model = add("play/whisperstone"); solid("play/whisperstone"); reach = 2.8; spot = Vector3(0, 0.8, 0); if not used: _orb(Vector3(0, 1.5, 0), Color("bfe0ff"), 0.6); Snd.loop("whisper_loop", self, -10.0, 13.0)
		"dig": model = add("play/dig"); reach = 2.2; if used: _hole()
		"lore": model = add("play/lore"); solid("play/lore"); reach = 2.4; spot = Vector3(0, 0.8, 0)
		"herb": model = add("play/herb_" + String(it.get("kind", "emberbloom"))); if model == null: model = add("play/herb"); if model: _tint(model, Color(Items.HERBS[it.kind][1]))
		"waystone": model = add("play/waystone"); solid("play/waystone"); reach = 3.2; spot = Vector3(0, 1.0, 0); if id in G.s.way: _light_way()
		"shrine": model = add("play/shrine"); solid("play/shrine"); reach = 3.4; spot = Vector3(0, 0.6, 0); if used: _light_shrine()
		"gate": model = add("play/gate"); solid("play/gate"); reach = 4.5; spot = Vector3(0, 1.0, 1.0); _veil(Color({"waiting": "8fc4ff", "overbloom": "b8f070", "glassnoon": "ffe08a"}.get(it.get("to", ""), "ffd8a0")))
		"door": model = add(it.get("model", "play/door")); solid(it.get("model", "play/door")); reach = 3.2; spot = Vector3(0, 1.0, 0.5)
		"stand": model = add("play/stand"); solid("play/stand"); reach = 2.4; var w := Arms.model(it.w); if w: add_child(w); var tip: bool = it.fam in ["sword", "great"]; w.position = Vector3(0, 1.28 if tip else 1.0, 0.05); w.rotation_degrees = Vector3(180, 0, 0) if tip else Vector3(-8, 0, 18 if it.fam == "sickle" else 0); parts_.w = w; _orb(Vector3(0, 1.4, 0), Color("ffe0a8"), 0.5)
		"heartbloom": model = add("play/heartbloom"); solid("play/heartbloom"); reach = 4.6; spot = Vector3(0, 1.5, 0); if used: _wither()
		"npc": _npc()
		"lucan_letter": model = add("play/letter"); if model == null: model = add("props/Scroll_1"); reach = 2.2; _orb(Vector3(0, 0.5, 0), Color("ffd8a0"), 0.35)
		"first_grave": model = add("play/first_grave"); reach = 3.0; parts_.stone = null; refresh()
		"campfire": model = add("make/campfire"); reach = 3.0; _fire()
		"tansy_bed": model = add("make/bed_square"); solid("make/bed_square"); reach = 0.0
		"sanct": reach = 4.0; refresh()
		"hollow_oak": model = add(it.k); solid(it.k); reach = 0.0
		"ward":
			model = add("play/ward"); solid("play/ward"); reach = 3.4; spot = Vector3(0, 1.2, 0); if not used: _orb(Vector3(0, 2.0, 0), Color("ffb040"), 1.8)
			else: _wither()
		"bell": model = add("play/bell"); solid("play/bell"); reach = 3.0; spot = Vector3(0, 1.0, 0)
		"key": model = add(it.get("model", "play/bundle")); reach = 2.6; visible = not used; _orb(Vector3(0, 0.5, 0), Color("ffd8a0"), 0.6)
		"super": model = add(it.get("model", "play/super")); solid(it.get("model", "play/super")); reach = 3.6; spot = Vector3(0, 1.0, 0); if not G.done("super_" + String(it.boss)): _orb(Vector3(0, 1.8, 0), Color("ff7a50"), 1.4)
		"dawn_door": model = add(it.k); solid(it.k); reach = 0.0; if G.test("hour:orrin"): swing(0.0)
		"lantern": model = add("play/lantern_post"); solid("play/lantern_post"); reach = 2.6; spot = Vector3(0, 1.0, 0); if used: _light_shrine(1.4)
		_: model = add(it.k); if it.get("block", 0) or it.k.begins_with("make/") or it.k.begins_with("fae/"): solid(it.k); reach = 0.0

func label() -> String:
	match kind:
		"herb": return "Pick " + String(Items.HERBS[it.kind][0]).to_lower()
		"waystone": return "Rest at %s" % it.get("name", "the waystone") if id in G.s.way else "Wake the waystone"
		"gate": return "Go to %s" % it.get("name", "")
		"door": return ("Enter %s" if not it.get("out", false) else "Leave %s") % it.get("name", "")
		"stand": return "Take the %s" % it.get("name", "weapon")
		"first_grave": return "Dig" if G.q("prologue") < 2 else "Look at your own grave"
		"sanct": return "Restore the %s" % G.main.quests.SANCT[skey()].name.to_lower()
		"heartbloom": return "Cut the heartbloom"
		"key": return "Take %s" % it.get("name", "it")
	return it.get("verb", VERB.get(kind, "Use"))

func can() -> bool:
	if not shown or reach <= 0.0: return false
	match kind:
		"chest", "whisperstone", "dig", "herb", "shrine", "lucan_letter", "heartbloom", "lantern", "stand", "ward": return not used
		"key": return not used and (not it.has("quest") or G.q(it.quest) >= int(it.step) - 1)
		"super": return not G.done("super_" + String(it.boss)) and G.main.boss_foe == null
		"first_grave": return G.q("prologue") == 1 or bool(G.flag("hollis_grave"))
		"sanct": return int(G.s.sanct.get(skey(), 0)) == 0 and G.main.quests.can_restore()
		"campfire": return it.get("id", "") == "ash_fire" and G.main.quests.fire_ready()
	return true

## Conditions from the world file: "q:first_funeral>=5", "!q:x>=2".
func check() -> void:
	var ok := G.test(it.get("g", "")); if ok == shown and has_meta("ok"): return
	set_meta("ok", 1); shown = ok; visible = ok; if parts_.has("body"): parts_.body.process_mode = Node.PROCESS_MODE_INHERIT if ok else Node.PROCESS_MODE_DISABLED
	for n in Npc.list: if n.has_meta("thing") and n.get_meta("thing") == self: n.shown = ok; n.visible = ok
func refresh() -> void:
	if kind == "sanct": _sanct()
	if kind == "first_grave" and G.flag("hollis_grave") and parts_.get("stone") == null: parts_.stone = add("make/headstone_2"); if parts_.stone: parts_.stone.position = Vector3(0, 0, -1.4)

func secret() -> bool: return shown and not used and kind in ["chest", "whisperstone", "dig", "herb", "lore", "lucan_letter", "lantern", "door"]

# ------------------------------------------------------------------ using it
func use(h: Hero) -> void:
	match kind:
		"chest": _done(); h.body.play("open_chest", {speed = 1.3}); h.face(global_position); h.go("use"); Snd.at("chest", global_position); await wait(0.55); _lid(true, 0.5); await wait(0.35); _spill(); await wait(0.4); h.go("move"); if randf() < 0.5: G.dir.bark("wren.chest", 60.0)
		"whisperstone": _done(); G.s.stones.append(id); h.face(global_position); h.body.play_upper("interact"); _dim(); G.main.quests.whisper(id)
		"dig":
			h.face(global_position); h.go("use"); h.body.play("dig", {speed = 1.4}); Snd.at("dig", global_position); G.s.stat.dug += 1; for i in 3: Hazards.later(0.4 + i * 0.6, func(): Vfx.dust(global_position, 1.0); Snd.at("dig", global_position, -3.0))
			await wait(1.9); _done(); _hole(); h.body.stop(0.3); h.go("move"); _treasure(); G.dir.bark("hollis.dig", 25.0)
		"lore", "lucan_letter":
			if kind == "lucan_letter": _done(); G.s.letters.append(id); visible = false
			h.face(global_position); G.main.quests.read(id, kind); if not used: _done()
		"herb": _done(); h.body.play_upper("pick_up", {speed = 1.4}); G.main.give_herb(it.kind, 1 + int(randf() < 0.35)); Snd.at("pick", global_position); Vfx.puff("motes", global_position + Vector3(0, 0.4, 0), "gold", {k = 0.5}); G.bus.lesson.emit("herbs"); visible = false
		"waystone": await _way(h)
		"shrine": await _shrine(h)
		"gate": G.main.quests.through_gate(it.to)
		"door": G.main.quests.through_door(self)
		"stand": _done(); G.main.quests.take_weapon(self)
		"first_grave":
			if G.q("prologue") == 1: G.main.quests.dig_grave(self)
			else: G.ui.read("Hollis Ashgrove", "The Tenth", "HERE LIES\nHOLLIS ASHGROVE\nwho dug this himself\nand was not consulted\nabout the timing", "stone")
		"sanct": G.ui.open("restore", skey())
		"campfire": G.main.quests.fireside()
		"heartbloom": await _heart(h)
		"lantern": _done(); Snd.at("lantern_on", global_position); _light_shrine(1.4); h.body.play_upper("interact"); G.main.quests.lantern(self)
		_: await G.main.quests.use_other(self, h)

func wait(t: float) -> void: await get_tree().create_timer(t, false).timeout
func _done() -> void: used = true; G.mark(id)

func _way(h: Hero) -> void:
	h.face(global_position); if not id in G.s.way:
		G.s.way.append(id); h.go("use"); h.body.play("interact", {speed = 1.2}); await wait(0.7); _light_way(); Vfx.pillar(global_position, "soul", 11.0, 1.0, 1.6); Vfx.shock(global_position, 4.0, "soul"); Snd.at("waystone", global_position, 2.0); G.toast("Waystone woken: %s" % it.get("name", ""), "good"); G.bus.lesson.emit("waystone"); await wait(0.5); h.go("move"); G.main.rest(id); return
	G.main.rest(id); Snd.at("rest", global_position); G.ui.open("way", it.get("name", ""))

func _shrine(h: Hero) -> void:
	h.face(global_position); h.go("use"); h.body.play("receive", {speed = 1.1}); await wait(1.0); _done(); _light_shrine(); Vfx.pillar(global_position, "gold", 16.0, 1.8, 2.2); Vfx.shock(global_position, 9.0, "sun", true); G.cam.shake(0.6); Snd.at("shrine", global_position, 3.0); await wait(0.6); h.body.stop(0.3); h.go("move"); G.main.quests.shrine(id)

func _heart(h: Hero) -> void:
	h.face(global_position); h.go("use"); h.body.play("chop_2h", {speed = 1.0}); await wait(0.65); _done(); Vfx.leaves(global_position + Vector3(0, 2, 0), "petal", 60, Vector3.UP, 2.0); Vfx.shock(global_position, 8.0, "rot", true); G.cam.shake(0.9); Snd.at("heartbloom", global_position, 3.0); _wither(1.6); await wait(0.6); h.body.stop(0.3); h.go("move"); G.main.quests.heart(id)

func _spill() -> void:
	var n: int = it.get("loot", 1); var lv = G.main.level_for(int(G.main.PLACES[G.s.region].base) + n - 1); var r := RandomNumberGenerator.new(); r.seed = hash(id) + int(G.s.ng); var p := global_position + global_basis.z * 0.6; var court: String = G.main.PLACES[G.s.region].court
	lv = maxi(lv, mini(G.s.lvl, lv + 3)); Drop.pennies(p, int(r.randf_range(12, 24) * n * (1.0 + lv * 0.12)))
	if it.has("uniq"): Drop.item(p, Items.unique(it.uniq, lv))
	for q in Items.drop(["common", "good", "great", "great"][clampi(n, 1, 3)], lv, court, r.randi()): Drop.item(p, q)
	if n >= 2 or r.randf() < 0.4: Drop.gem(p, Items.gem_drop(lv, r))
	for i in n: G.main.give_mat(["scrap", "hardwood", "stone", "linen", "filigree"][r.randi() % (4 if n < 2 else 5)], r.randi_range(2, 4) + n)
	Skills.gain(8.0 * n * (1.0 + lv * 0.2))

func _treasure() -> void:
	var r := RandomNumberGenerator.new(); r.seed = hash(id); Skills.gain(12.0 + 5.0 * G.s.lvl); if it.has("uniq"): Drop.item(global_position, Items.unique(it.uniq, G.s.lvl)); return
	Drop.pennies(global_position, 20 + r.randi_range(4, 12) * int(G.s.lvl)); G.main.give_mat("stone", r.randi_range(3, 6)); if r.randf() < 0.6: Drop.gem(global_position, Items.gem_drop(G.s.lvl, r))
	else: Drop.item(global_position, Items.roll(G.s.lvl, {luck = 1.5}, r))

# ------------------------------------------------------------------ how it looks
func _tint(m: Node3D, c: Color) -> void: for q in m.find_children("*", "GeometryInstance3D", true, false): q.set_instance_shader_parameter("tint", c)
func _lid(open_: bool, t := 0.0) -> void:
	if model == null: return
	var l := model.find_child("*lid*", true, false) as Node3D; if l == null: return
	if t <= 0.0: l.rotation.x = -1.9 if open_ else 0.0
	else: create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).tween_property(l, "rotation:x", -1.9, t); Vfx.light(global_position + Vector3(0, 0.8, 0), Color("ffd890"), 5.0, 5.0, 1.2); Vfx.puff("motes", global_position + Vector3(0, 0.7, 0), "gold", {more = 1.5})
func _orb(p: Vector3, c: Color, k: float) -> void:
	var s := Sprite3D.new(); s.texture = Fx.sprite("dot"); s.billboard = BaseMaterial3D.BILLBOARD_ENABLED; s.pixel_size = 0.006 * k; var m := Fx.pmat("dot", "add").duplicate(); m.albedo_color = c; s.material_override = m; s.position = p; add_child(s); parts_.orb = s
	var l := OmniLight3D.new(); l.light_color = c; l.light_energy = 1.2 * k; l.omni_range = 4.5; l.position = p; l.distance_fade_enabled = true; l.distance_fade_begin = 40.0; add_child(l); parts_.orb_l = l
func _dim() -> void: for k in ["orb", "orb_l"]: if parts_.has(k): parts_[k].queue_free(); parts_.erase(k)
func _hole() -> void:
	if model: model.visible = false
	var h := add("play/dug"); if h == null: h = add("play/dig"); if h: h.scale = Vector3(1, 0.4, 1)
func _light_way() -> void:
	if parts_.has("orb"): return
	_orb(Vector3(0, 1.75, 0), Color("ffc76a"), 1.5); var p := Fx.parts({tex = "dot", n = 14, life = 2.4, size = [0.03, 0.07], cols = [Color("fff0c0"), Color(1.0, 0.7, 0.3, 0.0)], vel = [0.2, 0.6], mode = "add", box = Vector3(0.5, 0.1, 0.5)}); if p: p.position.y = 0.6; add_child(p)
func _light_shrine(h := 2.2) -> void: _orb(Vector3(0, h, 0), Color("ffb84a"), 2.6); if parts_.has("orb_l"): parts_.orb_l.omni_range = 14.0; parts_.orb_l.light_energy = 3.0
func _fire() -> void:
	var p := Fx.fire(0.95); p.position.y = 0.10; add_child(p)
	var l := OmniLight3D.new(); l.light_color = Color("ff9a4a"); l.light_energy = 1.7; l.omni_attenuation = 0.5; l.omni_range = 10.0; l.position.y = 0.9; l.shadow_enabled = it.get("id", "") == "ash_fire"; l.distance_fade_enabled = true; l.distance_fade_begin = 55.0; add_child(l); parts_.fire = l; (get_meta("region") as Region).flick.append([l, 1.7, 0.32, randf() * 50.0]); Snd.loop("fire_loop", self, -8.0, 14.0)
func _veil(c: Color) -> void:
	var q := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = Vector2(it.get("vw", 3.4), it.get("vh", 4.4)); q.mesh = m; var s := ShaderMaterial.new(); s.shader = Mats.shader("veil"); s.set_shader_parameter("col", c); q.material_override = s; q.position = Vector3(0, m.size.y * 0.5 + 0.1, 0); add_child(q); var l := OmniLight3D.new(); l.light_color = c; l.light_energy = 2.0; l.omni_range = 9.0; l.position = Vector3(0, 2, 1.2); l.distance_fade_enabled = true; add_child(l)
func _wither(t := 0.0) -> void:
	if model == null: return
	if t <= 0.0: model.scale = Vector3(1.05, 0.35, 1.05)
	else: create_tween().set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT).tween_property(model, "scale", Vector3(1.05, 0.35, 1.05), t)
	_dim()
func open() -> void: if model: var d := model.find_child("*door*", true, false); if d: create_tween().tween_property(d, "scale", Vector3(0.05, 1, 1), 2.0)

## The door the King was waiting at.
func swing(t: float) -> void:
	for q in [["leaf_l", 1.75], ["leaf_r", -1.75]]:
		var l := model.find_child(q[0], true, false) as Node3D if model else null; if l == null: continue
		if t <= 0.0: l.rotation.y = q[1]
		else: create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT).tween_property(l, "rotation:y", q[1], t)

## People come and go with the tale: one who has not arrived yet is made when they do, one who has moved on is put away.
func people() -> void:
	var w: String = it.who; var here: bool = not G.done("npc_" + w) and (it.has("model") or not G.main.quests.npc(w).is_empty()); var n = parts_.get("npc")
	if n != null and is_instance_valid(n):
		if n.held or n.has_meta("gone"): return
		n.shown = here and shown; n.visible = n.shown; n.collision_layer = 0 if n.still or not n.shown else 8
	elif here and not parts_.has("coming"): _npc()
func _npc() -> void:
	var w: String = it.who; if G.done("npc_" + w): reach = 0.0; return
	var q: Dictionary = {model = it.model, title = "", pose = it.get("pose", "idle"), still = true, freeze = it.get("freeze", 0.0)} if it.has("model") else G.main.quests.npc(w) if G.main else {}; reach = 0.0; if q.is_empty(): return
	parts_.coming = 1; q.salt = hash(Vector2i(int(global_position.x), int(global_position.z))); if it.has("dye"): q.dye = it.dye
	var n := Npc.make(w, q.model, q); n.set_meta("thing", self); if q.has("verb"): n.set_meta("verb", q.verb)
	(G.main.stage if G.main else get_parent()).add_child.call_deferred(n); await n.ready; if is_instance_valid(self) and is_inside_tree(): n.place(global_transform * (q.get("at", Vector3(0, 0.05, 0)) as Vector3), global_basis.get_euler().y); n.shown = shown; n.visible = shown; parts_.npc = n; parts_.erase("coming"); if q.has("cover") and Kit.has(q.cover): var c := Kit.spawn(q.cover); n.add_child(c); c.transform = Transform3D(global_basis, global_position - n.global_position)

## Sanctuary buildings: a ruin until they are rebuilt.
func _sanct() -> void:
	var k := skey(); var on := int(G.s.sanct.get(k, 0)) > 0; if model: model.queue_free(); model = null
	var p := "sanct/%s%s" % [k, "" if on else "_ruin"]; model = add(p); solid(p)
	if on and k == "forge" and model: var fl := Fx.fire(0.58); fl.position = Vector3(-1.3, 1.19, -1.30); model.add_child(fl)
	if on and G.main and G.main.quests: G.main.quests.settle_sanct(self, k)

## Gravesight: hidden things burn through the dark.
func glow(on: bool) -> void:
	if on == hot: return
	hot = on; if on:
		var c := Color({"chest": "ffcf5a", "whisperstone": "9ad0ff", "dig": "ff9a4a", "herb": "a8f07a", "door": "d8a8ff"}.get(kind, "ffe0a8")); var s := Sprite3D.new(); s.texture = Fx.sprite("dot"); s.billboard = BaseMaterial3D.BILLBOARD_ENABLED; s.no_depth_test = true; s.pixel_size = 0.010; var m := Fx.pmat("dot", "add").duplicate(); m.albedo_color = c; m.no_depth_test = true; s.material_override = m; s.position = Vector3(0, 0.6, 0); add_child(s); bits.append(s)
		var b := Vfx.strip(global_position, global_position + Vector3(0, 9, 0), 0.35, c, 8.0, 0.0, true); if b: bits.append(b)
	else: for b in bits: if is_instance_valid(b): b.queue_free()
	if not on: bits.clear()
