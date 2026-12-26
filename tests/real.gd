extends Node
## Plays the first part of the game the way a person does: with key presses and mouse buttons, through every menu, fade and loading screen.
## godot --headless --path . --fixed-fps 60 tests/real.tscn [-- --part title,play,menus,save,death,talk,rite,fight,pad]
var main: Main
var good := 0
var bad := 0
var t := 0.0
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS; main = load("res://src/main.tscn").instantiate(); add_child(main); _go()
func _process(d: float) -> void: t += d
func note(s: String) -> void: print("[%6.1f] %s" % [t, s])
func check(c: bool, what: String) -> bool:
	if c: good += 1; note("ok    " + what)
	else: bad += 1; note("FAIL  " + what)
	return c
func wait(s: float) -> void: await get_tree().create_timer(s, true, false, true).timeout
func until(f: Callable, secs: float, what: String) -> bool:
	var t0 := t; while not f.call() and t - t0 < secs: await get_tree().process_frame
	return check(f.call(), "%s (%.1f s)" % [what, t - t0])
func press(k: int, down: bool) -> void: var e := InputEventKey.new(); e.physical_keycode = k as Key; e.keycode = k as Key; e.pressed = down; Input.parse_input_event(e)
func key(k: int, secs := 0.08) -> void: press(k, true); await wait(secs); press(k, false); await wait(0.08)
func mouse(b: int, secs := 0.08) -> void:
	for d in [true, false]: var e := InputEventMouseButton.new(); e.button_index = b as MouseButton; e.pressed = d; e.position = Vector2(960, 540); Input.parse_input_event(e); await wait(secs)
func turn(x: float, y := 0.0) -> void: var e := InputEventMouseMotion.new(); e.relative = Vector2(x, y); e.screen_relative = Vector2(x, y); Input.parse_input_event(e); await wait(0.1)
func dark() -> float: return G.ui.fade.color.a
func focus() -> String: var f := get_viewport().gui_get_focus_owner(); return String(f.get_meta("t", "")) if f and f.has_meta("t") else str(f)
func clear_view(what: String) -> void: check(dark() < 0.05 and not G.ui.load_box.visible and not G.ui.title_on and G.ui.page == null and G.busy == 0, "%s: nothing covers the picture (dark %.2f, loading %s, title %s, page %s, busy %d)" % [what, dark(), G.ui.load_box.visible, G.ui.title_on, G.ui.page, G.busy])
## Hold the skip key until the running scene is over, and answer whatever it asks.
func skip_scene(secs := 90.0) -> void:
	var t0 := t; var n := 0
	while G.dir.on and t - t0 < secs:
		if G.ui.choosing: press(KEY_ESCAPE, false); await wait(0.3); await key(KEY_1); n += 1
		elif G.dir.skip: press(KEY_ESCAPE, false); await get_tree().process_frame
		else: press(KEY_ESCAPE, true); await get_tree().process_frame
	press(KEY_ESCAPE, false); check(not G.dir.on, "scene %s over (%.1f s, %d answers)" % [G.dir.node, t - t0, n]); await wait(0.3)
func settle(what: String) -> void:
	await until(func(): return main.playing and not main.loading and not G.dir.on and G.busy == 0, 60.0, what)
	await wait(1.2)

func _go() -> void:
	await wait(1.5); var P: PackedStringArray = String(Boot.args.get("part", "title,play,menus,save,death,talk,rite,fight")).split(",")
	await call("title")
	for p in P: if p != "title": note("---- " + p); await call(p)
	print("REAL %d good, %d bad" % [good, bad]); get_tree().quit()

# ------------------------------------------------------------------ the parts
func title() -> void:
	check(G.ui.title_on and dark() < 0.6, "the title is up"); await wait(1.0); note("focus: " + focus()); while not focus().begins_with("A new tale") and t < 12.0: await key(KEY_DOWN)
	await key(KEY_ENTER); await wait(0.5); check(G.ui.page != null and G.ui.page.what == "new", "the page for a new tale opens"); await key(KEY_ENTER); await wait(3.2)
	check(G.dir.on and G.dir.node == "intro", "the storybook begins"); check(dark() < 0.05 and G.ui.paint.visible, "the first painting can be seen (dark %.2f)" % dark()); check(G.ui.cap_text.text != "" and G.ui.cap.modulate.a > 0.9, "and its words can be read")
	await skip_scene(); await until(func(): return main.loading, 5.0, "loading begins"); await wait(1.0); check(G.ui.load_box.visible, "the loading screen is up"); await until(func(): return not main.loading, 90.0, "the world is built"); await wait(1.5)
	check(G.dir.on, "the first scene plays: %s" % G.dir.node); check(dark() < 0.7 and not G.ui.load_box.visible, "and can be seen (dark %.2f)" % dark()); await skip_scene(); await settle("Hollis is ours"); clear_view("start")

func play() -> void:
	var h: Hero = G.hero; var a := h.global_position; await key(KEY_W, 1.5); check(h.global_position.distance_to(a) > 3.0, "W walks (%.1f m)" % h.global_position.distance_to(a)); a = h.global_position; await key(KEY_S, 1.0); check(h.global_position.distance_to(a) > 1.5, "S walks back (%.1f m)" % h.global_position.distance_to(a))
	a = h.global_position; await key(KEY_SHIFT, 0.05); await wait(0.5); check(h.global_position.distance_to(a) > 1.2, "a tap on Shift dodges (%.1f m)" % h.global_position.distance_to(a)); await wait(0.6)
	var y := h.global_position.y; press(KEY_SPACE, true); await wait(0.25); press(KEY_SPACE, false); check(h.global_position.y > y + 0.4, "Space jumps (%.2f m)" % (h.global_position.y - y)); await wait(1.2)
	var yaw: float = G.cam.yaw; await turn(300.0); await wait(0.3); check(absf(angle_difference(yaw, G.cam.yaw)) > 0.2, "the mouse turns the view (%.2f)" % angle_difference(yaw, G.cam.yaw))
	await mouse(MOUSE_BUTTON_LEFT); await wait(0.1); check(h.st != "move", "the left button strikes (%s)" % h.st); await wait(1.6); await mouse(MOUSE_BUTTON_RIGHT); await wait(0.1); note("right button: %s" % h.st); await wait(1.6)
	press(KEY_CTRL, true); await wait(0.3); check(h.st == "guard", "Ctrl guards (%s)" % h.st); press(KEY_CTRL, false); await wait(0.6); await key(KEY_F); note("lantern pressed"); await key(KEY_V); await wait(0.5); await key(KEY_Q); await wait(1.5)
	press(KEY_W, true); press(KEY_SHIFT, true); a = h.global_position; await wait(1.5); check(h.global_position.distance_to(a) > 7.0, "holding Shift runs (%.1f m)" % h.global_position.distance_to(a)); press(KEY_SHIFT, false); press(KEY_W, false); await wait(0.5)

func menus() -> void:
	for q in [[KEY_I, "bag"], [KEY_K, "skills"], [KEY_J, "journal"], [KEY_M, "map"], [KEY_L, "codex"], [KEY_ESCAPE, "pause"], [KEY_P, "photo"]]:
		await key(q[0]); await wait(0.5); check(G.ui.page != null and G.ui.page.what == q[1], "%s opens" % q[1]); check(get_tree().paused or q[1] == "photo", "and the world waits"); note("   focus: " + focus()); for k in [KEY_DOWN, KEY_DOWN, KEY_RIGHT, KEY_UP]: await key(k, 0.04)
		await key(KEY_ESCAPE); await wait(0.4); if G.ui.page: note("   still open: " + G.ui.page.what); await key(KEY_ESCAPE); await wait(0.4)
		check(G.ui.page == null and not get_tree().paused and G.busy == 0, "and closes (busy %d)" % G.busy)
	await key(KEY_ESCAPE); await wait(0.4); for i in 3: await key(KEY_DOWN)
	note("focus: " + focus()); await key(KEY_ENTER); await wait(0.4); check(G.ui.page != null and G.ui.page.what == "settings", "settings open from the pause page")
	for tb in Front.TABS: G.ui.page._tab(tb[0]); await wait(0.2); for i in 4: await key(KEY_RIGHT, 0.04); await key(KEY_LEFT, 0.04); await key(KEY_DOWN, 0.04)
	await key(KEY_ESCAPE); await wait(0.3); check(G.ui.page != null and G.ui.page.what == "pause", "Esc leads back to the pause page"); await key(KEY_ESCAPE); await wait(0.4); clear_view("after the menus")
	var a: Vector3 = G.hero.global_position; await key(KEY_W, 1.0); check(G.hero.global_position.distance_to(a) > 1.5, "and Hollis can walk again")

func save() -> void:
	await until(func(): return main.calm(), 20.0, "calm enough to save"); await key(KEY_ESCAPE); await wait(0.4); await key(KEY_DOWN); note("focus: " + focus()); await key(KEY_ENTER); await wait(0.4); check(G.ui.page != null and G.ui.page.what == "saves", "the shelf opens"); await key(KEY_ENTER); await wait(0.4); check(not G.peek("1").is_empty(), "place 1 is written")
	await key(KEY_ESCAPE); await wait(0.3); await key(KEY_ESCAPE); await wait(0.4); var at: Vector3 = G.hero.global_position; var lv: int = G.s.lvl; var q: int = G.q("prologue")
	await key(KEY_ESCAPE); await wait(0.4); for i in 5: await key(KEY_DOWN)
	note("focus: " + focus()); await key(KEY_ENTER); await until(func(): return G.ui.title_on, 10.0, "back at the title"); await wait(2.0); check(dark() < 0.05, "the title can be seen (dark %.2f)" % dark()); note("focus: " + focus()); check(focus() == "Continue", "it offers to continue")
	await key(KEY_ENTER); await until(func(): return main.loading, 5.0, "loading"); await until(func(): return main.playing and not main.loading, 90.0, "the tale is open again"); await wait(1.5); if G.dir.on: note("a scene plays: " + G.dir.node); await skip_scene()
	await settle("playing"); check(G.hero.global_position.distance_to(at) < 2.0 and G.s.lvl == lv and G.q("prologue") == q, "same place, level and chapter (%.1f m)" % G.hero.global_position.distance_to(at)); clear_view("after opening")

func death() -> void:
	var h: Hero = G.hero; h.die(); await until(func(): return G.ui.dying, 12.0, "the words for the fallen"); await wait(1.5); note("focus: " + focus()); await key(KEY_ENTER); await until(func(): return not G.hero.dead and dark() < 0.05, 20.0, "Hollis gets up"); await wait(1.0); clear_view("after getting up")
	var a: Vector3 = G.hero.global_position; await key(KEY_W, 1.0); check(G.hero.global_position.distance_to(a) > 1.5, "and can walk")

## Start somewhere in the middle, the way an old save would.
func begin(region: String, mark: String, quests: Dictionary, o := {}) -> void:
	G.fresh("wayfarer"); main.start_kit(); G.s.lvl = int(o.get("lvl", 12)); G.s.points = 6; G.s.trade_pts = 3; G.s.pennies = 4000; for q in quests: G.s.quests[q] = quests[q]
	for h in o.get("hours", []): G.s.hours.append(h)
	G.s.scythe = true; G.s.flags["wren_with"] = 1; await main.travel(region, mark, {}); await main.quests.after_travel(); await wait(1.0); if G.dir.on: note("a scene plays: " + G.dir.node); await skip_scene()
	await settle("in " + region)
func npc(who: String) -> Npc:
	for n in get_tree().root.find_children("*", "", true, false): if n is Npc and n.who == who: return n
	return null

func talk() -> void:
	await begin("amberwold", "ash_gate", {"prologue": 10, "first_funeral": 9}); clear_view("after travelling"); note("people: %s" % [Thing.list.filter(func(t): return t.kind == "npc").size()])
	var w: Wren = G.wren; check(w != null and is_instance_valid(w), "Wren is here")
	for who in ["pell", "marga", "odile", "tibb"]:
		var n := npc(who); if n == null: note("   %s is not here" % who); continue
		G.hero.global_position = n.global_position + Vector3(0, 0.3, 0) + Vector3(sin(n.facing), 0, cos(n.facing)) * 1.6; await wait(0.7); await key(KEY_E); await wait(1.0); if not check(G.dir.on, "E speaks with %s" % who): continue
		note("   node %s: %s" % [G.dir.node, G.ui.cap_text.get_parsed_text().left(60)]); await skip_scene(); clear_view("after the talk")
	for q in [["smith"], ["still"], ["gems"], ["shop"], ["arena"], ["trophies"]]:
		G.ui.open(q[0]); await wait(0.5); if not check(G.ui.page != null, "%s opens" % q[0]): continue
		note("   focus: " + focus()); for k in [KEY_DOWN, KEY_ENTER, KEY_DOWN, KEY_RIGHT, KEY_ENTER]: await key(k, 0.05); await wait(0.15)
		var n := 0; while G.ui.page and n < 4: await key(KEY_ESCAPE); await wait(0.35); n += 1
		check(G.ui.page == null and G.busy == 0, "and closes after %d (busy %d)" % [n, G.busy])
	var a: Vector3 = G.hero.global_position; await key(KEY_W, 1.0); check(G.hero.global_position.distance_to(a) > 1.2, "and Hollis walks on (%.1f m)" % G.hero.global_position.distance_to(a))

## Esc in the middle of a scene, and another window in front: everything waits.
func halt() -> void:
	await begin("amberwold", "ashgrove_wren", {"prologue": 10, "first_funeral": 1}); if not G.dir.on: G.dir.play("amber.wake")
	await wait(4.0); check(G.dir.on, "a scene plays (%s)" % G.dir.node); await key(KEY_ESCAPE); await wait(0.4); var what := func() -> String: return G.ui.page.what if G.ui.page else ""
	check(what.call() == "halt", "a tap on Esc stops it"); var l: float = G.dir.line_t; var c: String = G.ui.cap_text.text; var at: float = G.dir.shot.get("t", 0.0); await wait(4.0)
	check(G.dir.line_t == l and G.ui.cap_text.text == c and G.dir.shot.get("t", 0.0) == at and get_tree().paused, "and everything waits (%.2f, %.2f)" % [G.dir.line_t, l]); await key(KEY_ESCAPE); await wait(1.0)
	check(what.call() == "" and G.dir.on and not get_tree().paused and G.dir.line_t != l, "Esc goes on"); main._away(); await wait(0.4); check(what.call() == "halt", "another window in front stops it too")
	await key(KEY_DOWN); await key(KEY_ENTER); await wait(0.4); check(what.call() == "settings", "settings open from there"); await key(KEY_ESCAPE); await wait(0.4); check(what.call() == "halt", "and lead back")
	await key(KEY_DOWN); await key(KEY_DOWN); note("focus: " + focus()); await key(KEY_ENTER); var n0: String = G.ui.cap_text.text; await wait(1.0); check(G.ui.choosing or not G.dir.on, "the last entry skips to the next question or the end (%s)" % n0.left(20)); await skip_scene(); await settle("after it"); clear_view("after skipping")
	main._away(); await wait(0.4); check(what.call() == "pause", "looking away pauses the game"); await key(KEY_ESCAPE); await wait(0.5); clear_view("after coming back")

func rite() -> void:
	G.s.rites["one"] = {n = 0, good = 3}; G.s.rites["two"] = {n = 1, good = 3}; var done := [false]; var f := func(): await main.last_rite("test", null); done[0] = true
	f.call(); var n := 0
	while not done[0] and n < 40: if G.ui.asking and focus() != "": await key(KEY_ENTER)
	else: await wait(0.4)
	n += 1
	check(done[0] and G.s.rites.has("test"), "the words are said (good %s)" % [G.s.rites.get("test", {}).get("good")]); await wait(0.6); clear_view("after the rite")

func fight() -> void:
	var h: Hero = G.hero; G.s.scythe = true; for f in Foe.list: f.queue_free()
	await wait(0.3); h.hp = h.max_hp; var p := h.global_position + h.dir() * 3.0; p.y = main.floor_at(p + Vector3(0, 2, 0)); var foe := Foe.spawn("linger", p, 6, {}); await wait(0.5); foe.wake(); var t0 := t; var n := 0
	while is_instance_valid(foe) and foe.alive() and t - t0 < 40.0: h.face(foe.global_position); await mouse(MOUSE_BUTTON_LEFT, 0.05); await wait(0.22); n += 1
	check(not is_instance_valid(foe) or not foe.alive(), "a foe falls to the left button (%d clicks, %.1f s)" % [n, t - t0]); await wait(1.0)
	p = h.global_position + h.dir() * 3.0; p.y = main.floor_at(p + Vector3(0, 2, 0)); foe = Foe.spawn("sentinel", p, 6, {elite = true}); await wait(0.4); foe.wake(); h.toll = 100.0; await key(KEY_R); await wait(2.0); check(h.reap_t > 0.0 and Actor.rate < 1.0, "R opens the Reaping Hour"); t0 = t; var saw := false
	while is_instance_valid(foe) and foe.alive() and t - t0 < 30.0:
		h.hp = h.max_hp; h.face(foe.global_position); if G.ui.ring.t >= 0.0: saw = true
		if G.ui.ring.t > G.ui.ring.len * 0.75 and G.ui.ring.hit == 0: await key(KEY_E, 0.03)
		if G.ui.ring.t < 0.0: await key(KEY_E, 0.03); await mouse(MOUSE_BUTTON_LEFT, 0.05); await wait(0.15)
		await get_tree().process_frame
	check(not is_instance_valid(foe) or not foe.alive(), "and a gilded sentinel is laid to rest (%.1f s, timing ring %s)" % [t - t0, "seen" if saw else "NOT seen"]); await wait(3.0); check(Engine.time_scale > 0.99, "time runs normally (%.2f)" % Engine.time_scale); clear_view("after the fight")

func far() -> void:
	await key(KEY_M); await wait(0.6); check(G.ui.page != null and G.ui.page.what == "map", "the map opens"); await key(KEY_ESCAPE); await wait(0.3)
	for r in [["waiting", "from_amberwold"], ["glassnoon", ""], ["hollow_oak", ""]]: await main.travel(r[0], r[1]); await main.quests.after_travel(); await wait(1.2); if G.dir.on: note("a scene plays: " + G.dir.node); await skip_scene()
	await settle("in " + G.s.region); clear_view("there")

func pad() -> void:
	var h: Hero = G.hero; var a := h.global_position; for v in [-1.0, 0.0]: var e := InputEventJoypadMotion.new(); e.axis = JOY_AXIS_LEFT_Y; e.axis_value = v; Input.parse_input_event(e); await wait(1.2)
	check(Keys.pad and h.global_position.distance_to(a) > 2.0, "the left stick walks (%.1f m)" % h.global_position.distance_to(a))
	for b in [[JOY_BUTTON_X, "x strikes"], [JOY_BUTTON_START, "start pauses"]]: for d in [true, false]: var e := InputEventJoypadButton.new(); e.button_index = b[0]; e.pressed = d; Input.parse_input_event(e); await wait(0.15)
	await wait(0.4); check(G.ui.page != null and G.ui.page.what == "pause", "Start pauses"); for d in [true, false]: var e := InputEventJoypadButton.new(); e.button_index = JOY_BUTTON_B; e.pressed = d; Input.parse_input_event(e); await wait(0.15)
	await wait(0.4); check(G.ui.page == null, "B closes")
