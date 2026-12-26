extends Main
## The menus with a controller only: placing abilities, turning pages, closing, and what happens when it is unplugged.
var bad := 0
func ok(c: bool, w: String) -> void: print("  ok    " if c else "  FAIL  ", w); bad += 0 if c else 1
func ax(a: int, v: float, n := 12) -> void: var e := InputEventJoypadMotion.new(); e.device = 1; e.axis = a; e.axis_value = v; Input.parse_input_event(e); await frames(n)
func tap(i: int) -> void: await b(i, true); await b(i, false)
func b(i: int, d: bool, dv := 1) -> void: var e := InputEventJoypadButton.new(); e.device = dv; e.button_index = i; e.pressed = d; e.pressure = 1.0 if d else 0.0; Input.parse_input_event(e); await frames(3)
func frames(n: int) -> void: for i in n: await get_tree().process_frame
func _ready() -> void:
	Boot.args = {test = true}; super(); G.fresh("wayfarer"); get_window().size = Vector2i(1920, 1080); await frames(3); var A: Array = Skills.AB.keys(); var a: String = A[0]; var c: String = A[1]; G.s.ranks = {a: 1, c: 1}; G.s.slots = [a, c, "", ""]
	await b(JOY_BUTTON_DPAD_UP, true); await b(JOY_BUTTON_DPAD_UP, false); ok(Keys.pad and Keys.dev == 1, "the controller that is used is the one that counts"); G.ui.open("skills"); await frames(6); var P: Book = G.ui.page; P.tree.tiles[a].grab_focus(); await frames(2); ok(P.pick_ab == a, "an ability is chosen by going to it")
	await b(JOY_BUTTON_RIGHT_SHOULDER, true); await b(JOY_BUTTON_Y, true); await b(JOY_BUTTON_Y, false); ok(G.s.slots == [c, a, "", ""], "RB + Y puts it on the second place, and the other moves over: %s" % [G.s.slots])
	await b(JOY_BUTTON_B, true); await b(JOY_BUTTON_B, false); ok(G.ui.page != null and G.s.slots[2] == a, "RB + B places and does not close the book: %s" % [G.s.slots]); await b(JOY_BUTTON_RIGHT_SHOULDER, false); await frames(3); ok(P.what == "skills", "letting go after that stays on the page")
	await b(JOY_BUTTON_RIGHT_SHOULDER, true); await b(JOY_BUTTON_RIGHT_SHOULDER, false); await frames(3); ok(P.what == "journal", "RB alone turns the page"); await b(JOY_BUTTON_LEFT_SHOULDER, true); await b(JOY_BUTTON_LEFT_SHOULDER, false); ok(P.what == "skills", "LB turns it back")
	await b(JOY_BUTTON_B, true); await b(JOY_BUTTON_B, false); ok(G.ui.page == null, "B closes the book")
	# a place to stand in, for the map and for photo mode
	stage = Node3D.new(); stage.process_mode = PROCESS_MODE_PAUSABLE; add_child(stage); Vfx.root = Node3D.new(); stage.add_child(Vfx.root); var r := Region.new(); G.region = r; r.data = JSON.parse_string(FileAccess.get_file_as_string("res://assets/world/amberwold/region.json")); stage.add_child(r); r.set_process(false)
	var fl := StaticBody3D.new(); fl.collision_layer = 1; var cs := CollisionShape3D.new(); cs.shape = WorldBoundaryShape3D.new(); fl.add_child(cs); stage.add_child(fl)
	var h := Hero.new(); stage.add_child(h); G.hero = h; h.build(); h.global_position = Vector3(-30, 0.05, 150); var cm := Cam.new(); stage.add_child(cm); G.cam = cm; cm.hero = h; cm.snap(); G.atmos = Atmos.new(); add_child(G.atmos); await frames(4)
	G.s.potions = {heal = 2}; G.ui.open("bag"); await frames(6); var S: Book = G.ui.page; await tap(JOY_BUTTON_Y); ok(S.cat == "weapon", "Y opens the next pocket: %s" % S.cat); for i in 3: await tap(JOY_BUTTON_Y)
	ok(S.cat == "use" and S.grid.get_child_count() > 0, "and the draughts are in theirs: %s" % S.cat); for i in 4: await tap(JOY_BUTTON_Y)
	ok(S.cat == "gear", "and round again"); await tap(JOY_BUTTON_B)
	G.s.region = "amberwold"; G.s.places = ["amberwold", "waiting", "stillwater"]; var W: Array = r.data.items.filter(func(i): return i.k == "play/waystone").map(func(i): return i.id); G.s.way = W.slice(0, 3); var went := []; G.ui.open("map", func(a2, b2): went.append([a2, b2])); await frames(6); var M: Book = G.ui.page
	await tap(JOY_BUTTON_DPAD_RIGHT); await frames(20); var h1: String = M.chart.hover; await tap(JOY_BUTTON_DPAD_RIGHT); await frames(20); var h2: String = M.chart.hover; ok(h1 in G.s.way and h2 in G.s.way and h1 != h2, "the cross goes from stone to stone: %s, %s" % [h1, h2])
	var o0 := M.chart.off; await ax(JOY_AXIS_LEFT_X, 1.0); await ax(JOY_AXIS_LEFT_X, 0.0, 2); ok(M.chart.off.x < o0.x - 0.02, "the left stick moves the map"); var z0 := M.chart.zoom; await ax(JOY_AXIS_RIGHT_Y, -1.0); await ax(JOY_AXIS_RIGHT_Y, 0.0, 2); ok(M.chart.zoom > z0 * 1.1, "the right stick zooms: %.2f to %.2f" % [z0, M.chart.zoom])
	await tap(JOY_BUTTON_A); ok(went.is_empty() or went[0][1] == M.chart.hover, "nothing happens away from a stone"); went.clear(); await tap(JOY_BUTTON_DPAD_LEFT); await frames(20); await tap(JOY_BUTTON_A); ok(went.size() == 1 and went[0][0] == "amberwold" and went[0][1] in G.s.way, "A walks to the stone: %s" % [went]); await tap(JOY_BUTTON_X); ok(M.chart.region == "waiting", "X shows the next region"); await tap(JOY_BUTTON_B)
	G.ui.open("photo"); await frames(4); var F: Front = G.ui.page; var p0: Vector3 = F.eye.global_position; await ax(JOY_AXIS_TRIGGER_RIGHT, 1.0, 20); await ax(JOY_AXIS_TRIGGER_RIGHT, 0.0, 2); ok(F.eye.global_position.y > p0.y + 0.4, "photo mode: the triggers rise and sink"); var y0: float = F.ph.yaw; await ax(JOY_AXIS_RIGHT_X, 1.0); await ax(JOY_AXIS_RIGHT_X, 0.0, 2); ok(F.ph.yaw < y0 - 0.1, "the right stick looks round")
	var f0: float = F.ph.fov; await b(JOY_BUTTON_DPAD_UP, true); await frames(20); await b(JOY_BUTTON_DPAD_UP, false); ok(F.ph.fov < f0 * 0.9, "the cross goes closer"); await tap(JOY_BUTTON_X); ok(F.ph.blur > 0.0, "X blurs"); await tap(JOY_BUTTON_Y); ok(int(F.ph.look) == 1, "Y changes the style"); await tap(JOY_BUTTON_B); ok(G.ui.page == null, "B ends it"); Keys.pad = true
	# what the prompts say, and choosing a target
	await tap(JOY_BUTTON_B); await tap(JOY_BUTTON_B); await frames(4); ok(G.ui.page == null, "photo mode closes"); var odd := []
	for k in Lore.LESSON: var t := Lore.fill(String(Lore.LESSON[k].text)); if t.contains("[k]-[/k]") or t.contains("[k][/k]") or t.contains("{") or t.contains("Mouse"): odd.append(k)
	ok(odd.is_empty(), "every lesson names a button that exists: %s" % [odd]); var L := []
	for x in [-3.0, 0.0, 3.0]: var f := Foe.spawn("huskling", h.global_position + h.global_basis.z * 6.0 + h.global_basis.x * x, 1); f.process_mode = Node.PROCESS_MODE_DISABLED; L.append(f)
	cm.snap(); await frames(4); h.lock = L[1]; await frames(6); var a1 = h.lock; await ax(JOY_AXIS_RIGHT_X, 1.0, 4); await ax(JOY_AXIS_RIGHT_X, 0.0, 4); var a2 = h.lock; await ax(JOY_AXIS_RIGHT_X, -1.0, 4); await ax(JOY_AXIS_RIGHT_X, 0.0, 4); var a3 = h.lock
	ok(a1 == L[1] and a2 != a1 and a2 in L and h._side(a2) > h._side(a1), "a push to the right takes the one on the right"); ok(a3 == a1, "and a push to the left goes back"); for f in L: f.queue_free()
	h.lock = null; Keys.stick = Vector2(0, -1); ok(not Keys.gone(0), "another controller may go"); Input.joy_connection_changed.emit(1, false); ok(not Keys.pad and Keys.stick == Vector2.ZERO, "his own takes the stick with it")
	print("PAD %s" % ("OK" if bad == 0 else "BAD")); get_tree().quit()
