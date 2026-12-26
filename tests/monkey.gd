extends Node
## A player who hits every key at random: looks for script errors and for anything that gets stuck.
## godot --headless --path . --fixed-fps 60 tests/monkey.tscn -- --test --seed 1 --secs 600 --where amberwold,waiting [--lvl 14] [--tame 1]
const NO := ["Leave", "Leave the tale", "Leave the game"]
var main: Main
var t := 0.0
var limit := 600.0
var rng := RandomNumberGenerator.new()
var where: PackedStringArray
var deeds := {}
var bad := {}
var since := {}
var seen_max := {}
var hop := 0.0
func note(s: String) -> void: print("[%6.1f] %s" % [t, s])
func wait(s: float) -> void: await get_tree().create_timer(s, true, false, true).timeout
func press(k: int, down: bool) -> void: var e := InputEventKey.new(); e.physical_keycode = k as Key; e.keycode = k as Key; e.pressed = down; Input.parse_input_event(e)
func key(k: int, secs := 0.06) -> void: press(k, true); await wait(secs); press(k, false)
func mouse(b: int, secs := 0.06) -> void:
	var e := InputEventMouseButton.new(); e.button_index = b as MouseButton; e.pressed = true; e.position = Vector2(960, 540); Input.parse_input_event(e); await wait(secs); e = InputEventMouseButton.new(); e.button_index = b as MouseButton; e.position = Vector2(960, 540); Input.parse_input_event(e)
func turn(x: float, y := 0.0) -> void: var e := InputEventMouseMotion.new(); e.relative = Vector2(x, y); e.screen_relative = Vector2(x, y); Input.parse_input_event(e)
func any(L: Array): return L[rng.randi() % L.size()]
var ring := []
func did(k: String) -> void:
	deeds[k] = int(deeds.get(k, 0)) + 1; var u = G.hero.use_thing if G.hero and is_instance_valid(G.hero) else null; ring.append("%.1f %s%s" % [t, k, " (%s)" % u.label() if u and k == "use" else ""]); if ring.size() > 14: ring.pop_front()

func _ready() -> void:
	Boot.read(); process_mode = Node.PROCESS_MODE_ALWAYS; rng.seed = int(Boot.args.get("seed", 1)); seed(rng.seed); limit = float(Boot.args.get("secs", 600)); where = String(Boot.args.get("where", "amberwold")).split(",")
	main = load("res://src/main.tscn").instantiate(); add_child(main); await get_tree().process_frame
	G.fresh("wayfarer"); main.start_kit(); G.s.lvl = int(Boot.args.get("lvl", 14)); G.s.points = 26; G.s.pennies = 4000; G.s.scythe = true; for q in ["prologue", "first_funeral"]: G.s.quests[q] = 10 if q == "prologue" else 9
	G.s.hours = ["hern"]; for k in ["heal", "breath"]: G.s.potions[k] = 5
	var P := Skills.AB.keys() + Skills.PASSIVE.keys(); for i in 200: if G.s.points > 0: Skills.learn(any(P))
	for i in 24: main.give_item(Items.roll(G.s.lvl, {}))
	for h in Items.HERBS: G.s.herbs[h] = 9
	await main.travel(where[0], "", {quiet = true}); G.hero.refresh(); hop = 45.0; note("begin in %s, abilities %s" % [where[0], G.s.slots]); _hands(); _legs(); _eyes()

func _process(d: float) -> void: t += d

## One pair of hands for buttons, one for walking.
func _legs() -> void:
	while t < limit:
		if rng.randf() < 0.5: _face()
		var K := [KEY_W, KEY_W, KEY_W, KEY_A, KEY_D, KEY_S]; var k: int = any(K); var run := rng.randf() < 0.3; press(k, true); if run: press(KEY_SHIFT, true)
		await wait(rng.randf_range(0.2, 1.8)); press(k, false); if run: press(KEY_SHIFT, false)
		if rng.randf() < 0.3: await wait(rng.randf_range(0.1, 1.0))
## Look at the nearest foe, person or thing, so that the keys have something to do.
func _face() -> void:
	var h: Hero = G.hero; if h == null or not is_instance_valid(h) or main.loading or G.cam == null: return
	var best := Vector3.ZERO; var bd := 40.0; var L: Array = Foe.list.filter(func(f): return is_instance_valid(f) and f.alive()) if rng.randf() < 0.6 else Thing.list.filter(func(q): return is_instance_valid(q) and q.can()) + Npc.list.filter(func(n): return is_instance_valid(n) and n.shown)
	for o in L: var dd: float = h.global_position.distance_to(o.global_position); if dd < bd and dd > 0.5: bd = dd; best = o.global_position
	if bd < 40.0: G.cam.yaw = h.yaw_of(best - h.global_position) + PI + rng.randf_range(-0.2, 0.2)
	else: turn(rng.randf_range(-600, 600), rng.randf_range(-60, 60))

func _hands() -> void:
	while t < limit:
		if G.ui.page or G.ui.dying or G.ui.asking or G.ui.choosing or G.ui.title_on: await _menu()
		elif G.dir.on: did("scene"); press(KEY_ESCAPE, true); await wait(1.4); press(KEY_ESCAPE, false); await key(any([KEY_E, KEY_SPACE, KEY_ENTER, KEY_1]))
		else:
			match rng.randi() % 16:
				0, 1, 2: did("strikes"); for i in rng.randi_range(1, 6): await mouse(MOUSE_BUTTON_LEFT); await wait(rng.randf_range(0.05, 0.35))
				3, 4: did("second"); for i in rng.randi_range(1, 4): await mouse(MOUSE_BUTTON_RIGHT); await wait(rng.randf_range(0.05, 0.4))
				5: did("charge"); await mouse(any([MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]), rng.randf_range(0.4, 1.6))
				6, 7: did("ability"); await key(any([KEY_1, KEY_2, KEY_3, KEY_4]), any([0.05, 0.05, 0.6]))
				8: did("dodge"); await key(KEY_SHIFT, 0.04)
				9: did("jump"); await key(KEY_SPACE); if rng.randf() < 0.6: await wait(0.2); await mouse(MOUSE_BUTTON_LEFT); await mouse(MOUSE_BUTTON_LEFT)
				10: did("guard"); await key(KEY_CTRL, rng.randf_range(0.05, 1.4))
				11, 12: did("use"); await key(KEY_E)
				13: did("small"); await key(any([KEY_Q, KEY_X, KEY_V, KEY_F, KEY_C, KEY_TAB])); if rng.randf() < 0.3: await mouse(MOUSE_BUTTON_MIDDLE)
				14: did("reap"); if G.hero and is_instance_valid(G.hero): G.hero.toll = 100.0; await key(KEY_R)
				15: did("menu"); await key(any([KEY_I, KEY_K, KEY_J, KEY_M, KEY_L, KEY_P, KEY_ESCAPE]))
			await wait(rng.randf_range(0.02, 0.4))

func _menu() -> void:
	var what: String = G.ui.page.what if G.ui.page else "dying" if G.ui.dying else "asking" if G.ui.asking else "title" if G.ui.title_on else "choice"; did("in " + what)
	for i in rng.randi_range(2, 14):
		if not (G.ui.page or G.ui.dying or G.ui.asking or G.ui.choosing or G.ui.title_on): return
		var f := get_viewport().gui_get_focus_owner(); var w := String(f.get_meta("t", "")) if f and f.has_meta("t") else ""; var k: int = any([KEY_DOWN, KEY_DOWN, KEY_UP, KEY_LEFT, KEY_RIGHT, KEY_ENTER, KEY_ENTER, KEY_Q, KEY_E, KEY_R, KEY_F, KEY_X, KEY_TAB, KEY_SPACE, KEY_1, KEY_2])
		if k in [KEY_ENTER, KEY_SPACE, KEY_E] and w in NO: k = KEY_UP
		await key(k, 0.03); await wait(0.04)
	if G.ui.page: await key(KEY_ESCAPE); await wait(0.1)

## What must never last.
func _held(id: String, on: bool, secs: float, say: String) -> void:
	if not on: since.erase(id); return
	if not since.has(id): since[id] = t
	seen_max[id] = maxf(seen_max.get(id, 0.0), t - since[id]); if t - since[id] > secs and not bad.has(id): bad[id] = 1; note("STUCK %s for %.0f s: %s" % [id, t - since[id], say])
func _eyes() -> void:
	while t < limit:
		await wait(0.25); var h: Hero = G.hero; _held("loading", main.loading and Time.get_ticks_msec() - load_at > 60000, 0.0, ""); if not main.loading: load_at = Time.get_ticks_msec()
		if h == null or not is_instance_valid(h) or main.loading: continue
		var free: bool = main.playing and not G.dir.on and G.ui.page == null and not G.ui.dying and not G.ui.asking and not G.ui.choosing and not G.ui.title_on
		_held("busy", G.busy > 0 and free, 6.0, "busy %d %s after %s" % [G.busy, G.holds, ring]); _held("slow", absf(Engine.time_scale - 1.0) > 0.05 and free, 14.0, "time runs at %.2f, reap %.1f" % [Engine.time_scale, h.reap_t]); _held("dark", G.ui.fade.color.a > 0.3 and free, 4.0, "%.2f, hp %.0f, st %s, at %s in %s, after %s" % [G.ui.fade.color.a, h.hp, h.st, h.global_position, G.s.region, ring])
		_held("state", free and not h.dead and h.st in ["hurt", "down", "rise", "use", "hold", "cast", "atk", "airatk", "dodge"] and h.st_t > 7.0, 0.5, "%s, clip %s, %s" % [h.st, h.body.cur, ring]); _held("air", free and h.st in ["air", "airatk"], 8.0, "at %s speed %s" % [h.global_position, h.velocity])
		_held("scene", G.dir.on, 150.0, G.dir.node); _held("dead", h.dead and not G.ui.dying, 12.0, ""); _held("paused", get_tree().paused and G.ui.page == null and not G.ui.title_on, 3.0, "")
		if G.region and not main.PLACES[G.s.region].has("from"): var g: float = G.region.at(h.global_position.x, h.global_position.z).y; _held("under", free and h.global_position.y < g - 2.5, 3.0, "at %s, ground %.1f, %s" % [h.global_position, g, G.s.region])
		if not (is_finite(h.global_position.x) and is_finite(h.velocity.y)): _held("nan", true, 0.0, str(h.global_position))
		if t > hop and free and not h.dead: hop = t + 45.0; _hop()
		if t > fresh_foes and free and not h.dead: fresh_foes = t + 14.0; _foes()
	await wait(1.0); var S := []; for k in seen_max: if seen_max[k] > 2.0: S.append("%s %.1f" % [k, seen_max[k]])
	note("MONKEY done: %d stuck %s, longest %s" % [bad.size(), bad.keys(), S]); note("deeds %s" % JSON.stringify(deeds)); note("met %d kinds, fought %s" % [met.size(), JSON.stringify(G.s.seen).left(700)]); note("level %d, deaths %d, kills %d, pennies %d, region %s, quests %s" % [G.s.lvl, G.s.stat.deaths, G.s.stat.kills, G.s.pennies, G.s.region, JSON.stringify(G.s.quests)]); get_tree().quit()
## Every so often somewhere else: a mark, a camp, or another country.
var load_at := 0
var fresh_foes := 8.0
var met := {}
## Company of every kind, one after another.
func _foes() -> void:
	if Foe.list.filter(func(f): return is_instance_valid(f) and f.alive() and f.awake).size() > 6: return
	var K: Array = Bestiary.D.keys(); var rest := K.filter(func(k): return not met.has(k)); if rest.is_empty(): met.clear(); rest = K
	for i in rng.randi_range(1, 3):
		var id: String = any(rest); met[id] = 1; var p: Vector3 = G.hero.global_position + Vector3(rng.randf_range(-7, 7), 0, rng.randf_range(-7, 7)); p.y = main.floor_at(p + Vector3(0, 2.5, 0)); var f: Foe = Foe.spawn(id, p + Vector3(0, 0.05, 0), G.s.lvl, {awake = true, elite = rng.randf() < 0.15})
		if f and f.boss: f.hp = f.max_hp * rng.randf_range(0.1, 1.0)
var hops := 0
func _hop() -> void:
	hops += 1; if hops % 5 == 0: var r: String = where[(hops / 5) % where.size()]; note("off to " + r); await main.travel(r, "", {quiet = true}); return
	var M: Dictionary = G.region.data.marks; var k: String = any(M.keys().filter(func(q): return M[q] is Dictionary and M[q].has("x"))); note("over to %s" % k); main.put_hero(G.region.mark(k)); G.hero.fall_from = G.hero.global_position.y
