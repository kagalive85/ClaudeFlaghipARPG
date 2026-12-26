extends Node
## Plays the whole tale with nobody at the keys: goes where the journal points, talks, digs, opens and fells, and says where it gets stuck.
## godot --headless --path . --fixed-fps 60 tests/walk.tscn -- --test --bot --ending 1 [--from quest:step,...] [--region id --mark m] [--until quest:step] [--side] [--secs 3000]
const Q := ["prologue", "first_funeral", "the_patient_king", "mother_of_may", "the_noon_prince", "the_long_autumn"]
var main: Main
var t := 0.0
var last := ""              # what we were last trying to do, and since when
var since := 0.0
var act_t := 0.0
var ending := 1
var acting := false
var log_n := 0
var picks := 0
var done_ := false
var limit := 3600.0
var fought := {}
var real := false           # keep every menu, fade, loading screen and question, and answer them like a person in a hurry
var hand_t := 0.0
var pages := {}

## Close what opens, answer what asks, skip what plays.
func _hands(dt: float) -> void:
	hand_t -= dt; if hand_t > 0.0 or G.ui == null: return
	hand_t = 0.3; var f := get_viewport().gui_get_focus_owner()
	for c in G.ui.get_children().filter(func(q): return q is Credits):
		c.t += 3.0; pages.credits = int(pages.get("credits", 0)) + 1
		if pages.credits in [1, 12]: note("   credits roll, ending %d, dark %.2f" % [c.ending, G.ui.fade.color.a])
	if G.ui.dying or G.ui.asking:
		if f is Button: (f as Button).pressed.emit()
	elif G.ui.page: note("   page: %s" % G.ui.page.what); pages[G.ui.page.what] = 1; G.ui.page.back()
	elif G.ui.choosing and G.ui.choice_box.get_child_count():
		var B: Array = G.ui.choice_box.get_child(0).get_children().filter(func(b): return b is Button)
		if B.size(): (B[clampi(_pick(B.map(func(b): return b.get_meta("t", ""))), 0, B.size() - 1)] as Button).pressed.emit()
	elif G.dir.on and not G.dir.skip: G.dir.skip = true
	if main.playing and not main.loading and not G.dir.on and G.busy == 0:
		if G.ui.fade.color.a > 0.5: dark_t += 0.3; if dark_t > 3.0: dark_t = -99.0; note("   DARK while playing (quests %s)" % JSON.stringify(G.s.quests))
		if G.ui.fade.color.a <= 0.5: dark_t = minf(dark_t, 0.0)
var dark_t := 0.0

func note(s: String) -> void: print("[%7.1f] %s" % [t, s])

func _ready() -> void:
	real = Boot.args.has("real") or "--real" in OS.get_cmdline_user_args(); G.bot = not real; main = load("res://src/main.tscn").instantiate(); add_child(main); load("res://tests/lens.gd").watch(G.dir); var A := Boot.args; ending = int(A.get("ending", 1)); limit = float(A.get("secs", 3600)); G.bot_pick = _pick; process_mode = Node.PROCESS_MODE_ALWAYS
	G.bus.quest.connect(func(id): note("quest %s -> %d" % [id, G.q(id)])); G.bus.place.connect(func(a, _b): note("place: %s" % a)); G.bus.lesson.connect(func(_id): pass)
	if A.has("from"): _begin(A)
	else: note("a new tale"); main.new_game("wayfarer")

## Start in the middle: set the quests, put the hero somewhere.
func _begin(A: Dictionary) -> void:
	G.fresh("wayfarer"); main.start_kit(); G.s.lvl = int(A.get("lvl", 12)); G.s.points = 0
	for e in String(A.from).split(","): var p := e.split(":"); G.s.quests[p[0]] = int(p[1])
	for h in String(A.get("hours", "")).split(",", false): G.s.hours.append(h)
	for f in String(A.get("flags", "")).split(",", false): var p := f.split("="); G.s.flags[p[0]] = int(p[1]) if p.size() > 1 else 1
	for i in int(A.get("fires", 0)): G.s.fires.append("fire%d" % (i + 1)); G.s.seen["node:fire%d" % (i + 1)] = 1
	for i in int(A.get("rites", 0)): G.s.rites["test%d" % i] = {n = i, good = 3}
	if G.q("prologue") >= 6: G.s.scythe = true
	if G.q("first_funeral") >= 1: G.s.flags["wren_with"] = 1
	note("from %s" % A.from); await main.travel(A.get("region", "amberwold"), A.get("mark", "")); await main.quests.after_travel()

## Choices: the endings are chosen by words, everything else takes turns so that every branch gets visited sooner or later.
func _pick(C: Array) -> int:
	picks += 1; var T: Array = C.map(func(c): return String(c.text).to_lower() if c is Dictionary and c.has("text") else String(c).to_lower()); var i := -1
	if G.dir.node.begins_with("throne") or G.q("the_long_autumn") == 5: i = clampi(ending - 1, 0, C.size() - 1)
	else: i = picks % C.size()
	note("   choose %d of %s" % [i, str(T).left(150)]); return i

func _process(dt: float) -> void:
	t += dt; if done_: return
	if real: _hands(dt)
	if t > limit: _stop("out of time"); return
	var h: Hero = G.hero
	if main.loading or not main.playing or h == null or not is_instance_valid(h) or acting or G.dir.on or G.busy > 0:
		if t - since > 420.0: _stop("nothing has moved for 420 s: loading %s playing %s acting %s dir %s busy %d" % [main.loading, main.playing, acting, G.dir.on, G.busy])
		return
	act_t -= dt; if act_t > 0.0: return
	act_t = 0.35
	if h.dead: return
	h.hp = h.max_hp
	# Fell whoever is up and about.
	var L := Foe.list.filter(func(f): return is_instance_valid(f) and f.alive() and not f.scene_only and (f.awake or f.boss) and (f.team == 1 and not f.war or f.tgt is Hero) and h.dist(f) < 70.0)
	if L.size():
		var f: Foe = L[0]; for q in L: if q.boss: f = q
		if not fought.has(f.kind_id): fought[f.kind_id] = 1; note("fight %s (level %d, %d health)%s" % [f.kind_id, f.lvl, f.max_hp, " BOSS" if f.boss else ""])
		if f.st == "hidden": f.st = "idle"
		var d := f.max_hp * (0.10 if f.boss else 0.5); Hits.strike(h, f, {mul = d / maxf(h.power(), 1.0), poise = 30.0, crit = false}); since = t; act_t = 0.25; return
	if A_until(): _stop("reached the asked-for step", true); return
	if int(G.s.ending) > 0 and G.q("the_long_autumn") == 4: _stop("the tale is told: ending %d, %s" % [ending, G.s.ending], true); return
	var id := _which(); if id == "": _finish(); return
	var g: Array = main.quests.goal(id); var key := "%s:%d %s" % [id, G.q(id), g[0]]
	if key != last: last = key; since = t; note("-> %s  %s" % [key, "nowhere" if g[1] == null else "at %.0f %.0f" % [g[1].x, g[1].z]])
	if t - since > 100.0: _stop("stuck on: " + key); return
	_do(id, g)

func A_until() -> bool:
	if not Boot.args.has("until"): return false
	var p: PackedStringArray = String(Boot.args.until).split(":"); return G.q(p[0]) >= int(p[1])

func _which() -> String:
	if Boot.args.has("side") and G.q(String(Boot.args.side)) in range(1, 9): return Boot.args.side
	for id in Q: if G.q(id) > 0 and G.q(id) < (10 if id == "prologue" else 9): return id
	return ""

func _go(p: Vector3, off := 1.2) -> void:
	var h: Hero = G.hero; var q := p + Vector3(sin(t) * off, 0, cos(t) * off); q.y = main.floor_at(Vector3(q.x, p.y + 1.6, q.z)) + 0.1; h.global_position = q; h.velocity = Vector3.ZERO; h.fall_from = q.y; h.facing = h.yaw_of(p - q); h.reset_physics_interpolation()

func _do(id: String, g: Array) -> void:
	var st: String = Quests.BOOK[id].steps.get(G.q(id), ["", ""])[1]; var k := st.get_slice(":", 0); var v := st.get_slice(":", 1); var h: Hero = G.hero; acting = true
	if g[1] != null: _go(g[1], 1.0 if k != "m" else 0.4)
	await get_tree().create_timer(0.15, false).timeout
	if not is_instance_valid(h) or h != G.hero or main.loading or G.dir.on or G.busy > 0: acting = false; return
	main._zones(); main.quests.tick()
	await get_tree().process_frame
	if is_instance_valid(h) and h == G.hero and not G.dir.on and not main.loading and G.busy == 0:
		# Whatever stands closest to the goal is what we came for.
		var best = null; var bd := 14.0 if id == "prologue" and G.q(id) == 7 else 6.0; var want: Vector3 = g[1] if g[1] != null else h.global_position
		for n in Npc.list: if n.shown and n.node != "" and not n.held and n.global_position.distance_to(want) < bd: bd = n.global_position.distance_to(want); best = n
		for q in Thing.list: if q.can() and q.kind in ["first_grave", "ward", "shrine", "heartbloom", "stand", "gate", "door", "key", "lantern", "bell"] and q.global_position.distance_to(want) < bd: bd = q.global_position.distance_to(want); best = q
		if k == "m" and G.region.data.marks.has(v) and best != null and not (best is Npc) and best.kind in ["gate", "door"]: best = null      # already where the mark is: no door needed
		if v == "seal" and G.flag("braziers") and best is Npc and best.who == "cupbearer":
			for q in Thing.list.filter(func(x): return x.it.get("group", "") == "brazier" and not x.used): _go(q.global_position); note("   light %s" % q.id); await q.use(h); await get_tree().create_timer(0.3, false).timeout
		elif best is Npc: note("   talk to %s" % best.who); await main.quests.talk(best)
		elif best != null: note("   use %s (%s)" % [best.id, best.kind]); await best.use(h)
	acting = false

func _finish() -> void:
	if int(G.s.ending) > 0: _stop("the tale is told: ending %d" % ending, true)
	elif t - since > 60.0: _stop("no quest is open")

func _stop(why: String, good := false) -> void:
	done_ = true; note(("WALK OK  " if good else "WALK STUCK  ") + why); note("quests %s" % JSON.stringify(G.s.quests)); note("hours %s flags %s" % [G.s.hours, JSON.stringify(G.s.flags)]); note("level %d, %d pennies, %d things in the bag, %d herbs, stat %s" % [G.s.lvl, G.s.pennies, G.s.bag.size(), G.s.herbs.size(), JSON.stringify(G.s.stat)]); note("on the stone: %s" % " | ".join(Epitaph.lines(true)).replace("\n", " ")); print("sounds missing: ", Snd.lost.keys()); print("WALKDONE"); get_tree().quit(0 if good else 1)
