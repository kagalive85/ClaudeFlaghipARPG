extends Main
## Pictures of every screen. Args after --: out dir, background picture, then page names ("bag", "bag:gems", "hud", "title", "talk" ...).
var bg_pic := ""

func _ready() -> void:
	Boot.args = {test = true}; super(); var a := OS.get_cmdline_user_args(); var out: String = a[0]; bg_pic = a[1]; DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED); get_viewport().disable_3d = true
	G.fresh("wayfarer"); for x in G.bus.toast.get_connections(): G.bus.toast.disconnect(x.callable)
	G.opt.vsync = false; Engine.max_fps = 0; seed(7); _fill_state(); var cl := CanvasLayer.new(); cl.layer = -5; add_child(cl); var t := TextureRect.new(); t.texture = ImageTexture.create_from_image(Image.load_from_file(bg_pic)); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; cl.add_child(t); t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	stage = Node3D.new(); stage.process_mode = PROCESS_MODE_PAUSABLE; add_child(stage); Vfx.root = Node3D.new(); stage.add_child(Vfx.root); var r := Region.new(); G.region = r; r.data = JSON.parse_string(FileAccess.get_file_as_string("res://assets/world/amberwold/region.json")); stage.add_child(r); r.set_process(false)
	var fl := StaticBody3D.new(); fl.collision_layer = 1; var c := CollisionShape3D.new(); c.shape = WorldBoundaryShape3D.new(); fl.add_child(c); stage.add_child(fl)
	var h := Hero.new(); stage.add_child(h); G.hero = h; h.build(); h.global_position = Vector3(-30, 0.05, 150); h.hp = h.max_hp * 0.72; h.breath = h.max_breath * 0.55; h.toll = 64.0; var cm := Cam.new(); stage.add_child(cm); G.cam = cm; cm.hero = h; cm.snap(); G.atmos = Atmos.new(); add_child(G.atmos); playing = true; near_t = 1e9; zone_t = 1e9
	G.bus.toast.connect(G.ui.hud.toast); G.ui.hud.refresh(); G.ui.track(); for i in 5: await get_tree().process_frame
	for q in a.slice(2):
		var n := q.get_slice(":", 0); var sub := q.get_slice(":", 1) if q.contains(":") else ""; var t0 := Time.get_ticks_msec(); await _show(n, sub); for i in 46: await get_tree().process_frame
		if out == "reach": _reach(q); _tidy(); continue
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, q.replace(":", "_")]); print("shot ", q, " ", Time.get_ticks_msec() - t0, " ms"); _tidy()
		for i in 3: await get_tree().process_frame
	get_tree().quit()

func _tidy() -> void:
	if G.ui.page: G.ui.close()
	for old in G.ui.get_children(): if old is Credits: old.queue_free()
	G.ui.scene_off(); G.ui.choices([], Callable()); if G.ui.title_on: G.ui.hide_title()

## Walks a page with the cross of a controller alone and names every button it cannot get to. Run with "reach" in place of the output folder.
func _reach(q: String) -> void:
	var all: Array = G.ui.find_children("*", "BaseButton", true, false).filter(func(x): return x.is_visible_in_tree() and not x.disabled and x.mouse_filter != Control.MOUSE_FILTER_IGNORE)
	var f: Control = get_viewport().gui_get_focus_owner(); var seen := {}; var todo: Array = [f] if f else []
	while todo.size():
		var c: Control = todo.pop_back(); if seen.has(c): continue
		seen[c] = 1; for sd in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]: var n := c.find_valid_focus_neighbor(sd); if n and not seen.has(n): todo.append(n)
	var miss := []; for x in all: if not seen.has(x): miss.append("%s%s at %d,%d" % [_words(x), " (mouse only)" if x.focus_mode == Control.FOCUS_NONE else "", x.global_position.x, x.global_position.y])
	print("REACH %-16s %3d buttons, %3d reached, first %s, not: %s" % [q, all.size(), all.size() - miss.size(), _words(f) if f else "NOTHING", miss.slice(0, 12)])
func _words(x: Node) -> String:
	if x.get("text"): return x.text
	if x is Page.Tile: return "tile %s" % x.get("ico")
	for l in x.find_children("*", "Label", true, false): if l.text != "": return l.text
	return String(x.name)

func _show(n: String, sub: String) -> void:
	match n:
		"hud": G.ui.hud.modulate.a = 1.0; G.ui.prompt("Rest at Ashgrove"); G.toast("Waystone woken: Ashgrove", "good"); G.bus.lesson.emit("dodge") if false else G.ui.lesson("dodge"); for k in 3: G.ui.loot_line(["Hardwood ×3", "Gilded Longsword of the Last Leaf", "Clear Rimestone"][k], [Color("a87a4a"), Color("5aa0e8"), Color("9fdcff")][k], ["hardwood", "sword", "gems"][k])
		"hudpad": Keys.pad = true; await _show("hud", sub)
		"late":
			for q in ["prologue", "first_funeral", "the_patient_king", "nine_forever", "something_finished"]: G.s.quests[q] = 9
			G.s.hours = ["hern", "orrin"]; G.s.flags["wren_with"] = 1; G.s.letters = ["letter_1", "letter_2", "letter_3", "letter_4", "letter_5", "letter_6"]; G.s.seen["codex:hollis"] = 2
		"banner": G.ui.banner("The Amberwold", "Where it is always about to be evening", true)
		"boss": var f := Foe.new(); f.def = Bestiary.get_def("hern"); f.kind_id = "hern"; f.title = "Hern, the Hart of Autumn"; f.max_hp = 100.0; f.hp = 62.0; f.max_poise = 100.0; f.poise = 40.0; f.boss = true; G.ui.boss(f); G.ui.boss_card("Hern", "The Hart of Autumn, Last to Leave")
		"talk": G.ui.boss(null); G.ui.scene_on("talk"); G.ui.line("Wren", "I'm not frightened of it. I'd just like *somebody* to have written down what it does.", 60.0, "talk"); G.ui.choices(["It takes the pain away. That's all it does.", "Ask me again at the fire.", "You could write it down."], func(_i): pass)
		"bark": G.ui.line("Wren", "That's the third one today with its lunch still in its hand.", 60.0, "bark")
		"paint": G.ui.scene_on("scene"); G.ui.painting(sub if sub != "" else "the_mercy"); G.ui.line("", "There was a queen who loved the autumn, because it was the season she had been given.", 60.0, "paint")
		"title": G.ui.show_title()
		"card": G.ui.title_card("The Long Autumn", "Act One")
		"read": var b: Dictionary = Lore.BOOK.lore_mercy; G.ui.read(b.name, b.get("by", ""), b.text)
		"found": G.ui.found(Items.unique("nine", 12))
		"load": G.ui.loading(true, PLACES[sub if sub != "" else "amberwold"])
		"death": G.ui.death()
		"rite": G.ui.rite_words()
		"timing": G.ui.timing(3.0)
		"restore": G.ui.open("restore", sub)
		"way": G.ui.open("way", "Ashgrove")
		"credits":
			var c := Credits.new(); c.ending = 1; G.s.flags["ending"] = 1; G.s.epitaph = Epitaph.LINES.keys().slice(0, 14); G.ui.add_child(c); Pen.full(c)
			for i in 4: await get_tree().process_frame
			var w: Label = c.last if sub == "end" else c.stone; c.t = (c.size.y + w.position.y - (460.0 if sub == "end" else 150.0)) / 62.0
			for i in 3: await get_tree().process_frame
			c.set_process(false)
		"stone": G.s.epitaph = Epitaph.LINES.keys().slice(0, int(sub) if sub != "" else 5); G.ui.open("stone")
		"carved": G.ui.hud.modulate.a = 1.0; G.s.epitaph = ["woke"]; Epitaph.carve("husks_more"); G.toast("Waystone woken: Ashgrove", "good")
		"settings": G.ui.open("settings", sub)
		"saves": G.save("1"); G.ui.open("saves", "save")
		_:
			G.ui.open(n)
			if sub != "" and n == "bag": G.ui.page.cat = sub; G.ui.page._fill()
			elif sub != "" and n == "codex": G.ui.page.shelf = sub; G.ui.page.turn("codex")
			elif sub != "": G.ui.page._turn(sub)

func _fill_state() -> void:
	var s: Dictionary = G.s; s.lvl = 12; s.xp = 2100; s.points = 4; s.trade_pts = 2; s.pennies = 1240; s.scythe = true; s.time = 26000.0; s.ranks = {}; for k in Skills.AB: if Skills.AB[k].need <= 6: s.ranks[k] = 1 + randi() % 2
	for k in Skills.PASSIVE: if Skills.PASSIVE[k].need <= 6: s.ranks[k] = 1
	Skills._callings(); var ab = s.ranks.keys().filter(func(k): return Skills.AB.has(k)); for i in 4: s.slots[i] = ab[i * 2 % ab.size()]
	for p in ["head", "chest", "hands", "legs", "feet"]: s.worn[p] = Items.roll(11, {base = p + "_huntsman", rarity = ["fine", "rare", "common"][randi() % 3]})
	s.worn.main = Items.roll(12, {base = "sword_gilded", rarity = "storied"}); s.worn.off = Items.roll(11, {base = "bow_winter", rarity = "rare"}); s.worn.ring1 = Items.roll(10, {base = "band", rarity = "rare"}); s.worn.amulet = Items.unique("nine", 11) if Items.UNIQUE.has("nine") and Items.BASE[Items.UNIQUE.nine.base][1] == "amulet" else Items.roll(10, {slot = "amulet", rarity = "fine"})
	for i in 23:
		var it := Items.roll(9 + randi() % 5, {luck = 1.5}); if randf() < 0.3: it.isnew = true
		s.bag.append(it)
	for k in Items.MATS: s.mats[k] = randi_range(2, 22)
	for k in Items.HERBS: s.herbs[k] = randi_range(1, 7)
	for k in ["ember", "swift", "stoneskin", "keen"]: s.potions[k] = randi_range(1, 3); s.known.append(k)
	for g in Items.GEMS: for t in 3: if randf() < 0.6: s.gems["%s:%d" % [g, t]] = randi_range(1, 5)
	s.quests = {prologue = 9, first_funeral = 3, kept_ground = 1, warm_bread = 1, duel_at_dawn = 1, letter_eventually = 9}; s.tracked = "first_funeral"; s.way = ["way_ashgrove", "way_harrowdene", "way_crossroads"]; s.places = ["amberwold", "stillwater"]; s.lore = Lore.BOOK.keys().slice(0, 6); s.lessons = Lore.LESSON.keys().slice(0, 9); s.stones = ["whisper_a1", "whisper_a2", "whisper_a4"]; s.rites = {tansy = 1, tobin = 1}; s.sanct = {gate = 1, forge = 1}; s.letters = ["letter_1"]; s.trophies = ["hern", "old_gnarl"]; s.flags.wren_with = 1
	for k in ["huskling", "hound", "sentinel", "duellist", "linger", "hern", "bark_ogre", "rootboar", "shaman"]: s.seen[k] = randi_range(1, 24)
	for i in data_ids("play/chest").slice(0, 7): s.done[i] = 1
	s.buffs = {ember = 61.0}
func data_ids(k: String) -> Array: return JSON.parse_string(FileAccess.get_file_as_string("res://assets/world/amberwold/region.json"))["items"].filter(func(i): return i.k == k).map(func(i): return i.get("id", ""))
