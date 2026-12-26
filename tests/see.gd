extends Node
## Photographs the real game: whole scenes beat by beat, or the hero standing somewhere with the interface on.
## see.tscn -- --test --out DIR/name [--from quest:step,...] [--region id] [--mark m] [--at x,y,z,yaw] [--play node] [--skip n] [--every n] [--most n] [--title] [--open page] [--secs t] [--keys "0.5 attack1;..."] [--cam yaw,pitch,zoom] [--bare]
var main: Main
var A := {}
var n := 0
var out := ""
var seen_ := 0
var ni := 0

func _ready() -> void:
	load("res://tests/soft.gd").apply(get_viewport()); RenderingServer.render_loop_enabled = false; get_viewport().disable_3d = true; main = load("res://src/main.tscn").instantiate(); add_child(main); process_mode = Node.PROCESS_MODE_ALWAYS; A = Boot.args; out = A.get("out", "/opt/work/out/see"); G.opt.fps = 0; Engine.max_fps = 0; G.opt.vsync = false
	await get_tree().process_frame
	if A.has("title"): main.get_node("Ui").show_title(); await frames(int(A.get("wait", 90))); await shot("title"); finish(); return
	if A.has("pick"): G.bot_pick = func(C: Array) -> int: return mini(int(A.pick), C.size() - 1)
	main.slice_ms = 1e9; G.fresh("wayfarer"); main.start_kit(); G.s.lvl = int(A.get("lvl", 6)); G.s.points = 2; G.s.pennies = 340
	for e in String(A.get("from", "prologue:1")).split(","): var p := e.split(":"); G.s.quests[p[0]] = int(p[1])
	for h in String(A.get("hours", "")).split(",", false): G.s.hours.append(h)
	for f in String(A.get("flags", "")).split(",", false): var p := f.split("="); G.s.flags[p[0]] = int(p[1]) if p.size() > 1 else 1
	for f in String(A.get("sanct", "")).split(",", false): G.s.sanct[f] = 1
	for i in int(A.get("fires", 0)): G.s.fires.append("fire%d" % (i + 1))
	for i in int(A.get("rites", 0)): G.s.rites["test%d" % i] = {n = i, good = 3}
	if G.q("prologue") >= 6: G.s.scythe = true; for q in [["main", "sword_iron"], ["off", "bow_iron"]]: G.s.worn[q[0]] = Items.roll(G.s.lvl, {base = q[1], rarity = "fine"})
	if G.q("first_funeral") >= 1: G.s.flags["wren_with"] = 1
	for id in String(A.get("seen", "")).split(",", false): G.s.seen["node:" + id] = 1
	var o := {quiet = true}; if A.has("at"): o.at = Array(String(A.at).split(",")).map(func(x): return float(x))
	var t0 := Time.get_ticks_msec(); await main.travel(A.get("region", "amberwold"), A.get("mark", ""), o); print("travelled in %d ms" % (Time.get_ticks_msec() - t0)); G.ui.fade.color.a = 0.0; G.bus.quest.emit("")
	if A.has("cam"): var c := String(A.cam).split(","); G.cam.yaw = deg_to_rad(float(c[0])); G.cam.pitch = float(c[1]); G.cam.zoom = float(c[2])
	if A.has("clean"): G.ui.hud.visible = false
	if A.has("foes"): for f in String(A.foes).split(";"): var q := f.split(","); var h: Hero = G.hero; var p := h.global_position + h.dir() * float(q[2]) + h.dir().cross(Vector3.UP) * float(q[1]); p.y = main.floor_at(p + Vector3(0, 2, 0)) + 0.05; Foe.spawn(q[0], p, G.s.lvl, {awake = true, arena = true, yaw = h.facing + PI, elite = q.size() > 3})
	if A.has("play"):
		load("res://tests/lens.gd").watch(G.dir); G.dir.on_beat = beat; _rites(); for nd in String(A.play).split(","): seen_ = 0; ni += 1; await G.dir.play(nd, _mate(nd))
		G.dir.on_beat = Callable(); var t2 := 0.0
		for s in String(A.get("after", "")).split(",", false): await frames(int((float(s) - t2) * 30.0)); t2 = float(s); await shot("z" + s.replace(".", "_"))
		finish(); return
	if A.has("keys"): _keys(A.keys)
	if A.has("open"): await frames(20); G.ui.open(A.open, A.get("arg", "")); await frames(40); await shot("page"); finish(); return
	var at := String(A.get("secs", "1.5")).split(","); var t := 0.0
	for s in at: await frames(int((float(s) - t) * 30.0)); t = float(s); await shot(s.replace(".", "_"))
	finish()

## Whom Hollis is talking to: whoever of the people standing about has a line in the talk.
func _mate(nd: String) -> Actor:
	if Tale.kind(nd) != "talk": return null
	var said := {}; for l in Tale.nodes[nd].lines: if l.has("who"): said[l.who] = true
	for n in Npc.list: if is_instance_valid(n) and said.has(n.who): return n
	for n in Npc.list: if is_instance_valid(n) and n.global_position.distance_to(G.hero.global_position) < 6.0: return n
	return null

## Speaks the words of a Last Rite, with a picture of every choice and of the last line.
func _rites() -> void:
	var k := 0
	while is_inside_tree():
		await frames(24)
		if not G.ui.asking: continue
		k += 1; await shot("rite%d" % k)
		for b in G.ui.find_children("*", "Button", true, false): if is_instance_valid(b) and b.get_meta("t", "") in G.ui.RITE: b.pressed.emit(); break

func _keys(s: String) -> void:
	for p in s.split(";"):
		var e: PackedStringArray = p.strip_edges().split(" ", false); if e.size() < 2: continue
		_key(float(e[0]), e)
func _key(t: float, e: PackedStringArray) -> void:
	await get_tree().create_timer(t).timeout
	match e[1]:
		"move": Keys.stick = Vector2(float(e[2]), float(e[3])); await get_tree().create_timer(float(e[4])).timeout; Keys.stick = Vector2.ZERO
		"hold": Keys.forced[e[2]] = true; Keys.fake(e[2]); await get_tree().create_timer(float(e[3])).timeout; Keys.forced.erase(e[2])
		"toll": G.hero.toll = 100.0
		_: Keys.fake(e[1])

func frames(k: int) -> void: for i in k: await get_tree().process_frame
func beat() -> void:
	seen_ += 1; if seen_ <= int(A.get("skip", 0)) or (seen_ - 1) % maxi(1, int(A.get("every", 1))) != 0: return
	if n >= int(A.get("most", 99)): finish(); return
	await shot("%d%02d" % [ni, seen_]); print("   %s | %s" % [G.dir.node, G.ui.line_text() if G.ui.has_method("line_text") else ""])

## --dry: no pictures; --watch who,who: tell whenever somebody's clip changes or the head moves a good deal (finds people who spring up).
var heads := {}
func _watch_heads() -> void:
	for w in String(A.watch).split(","):
		var p: Actor = G.dir._find(w) if G.dir and G.dir.on_beat.is_valid() else null
		if p == null or not is_instance_valid(p) or not p.is_inside_tree() or p.body == null: continue
		var y: float = p.head().y - p.global_position.y; var o: Array = heads.get(w, ["", -9.0])
		var fx = p.body.fx; var f: Vector3 = fx.face; var g := "%s" % (fx.look_to.name if is_instance_valid(fx.look_to) else "-")
		if o.size() < 4 or (o[2] as Vector3).angle_to(f) > 0.2 or o[3] != g: o = ["?", 0.0]
		if o[0] != p.body.cur or absf(o[1] - y) > 0.05: heads[w] = [p.body.cur, y, f, g]; print("     %s looks at %s  face %s  held %s gaze %s w %.2f" % [w, g, f.snapped(Vector3.ONE * 0.01), fx.held.snapped(Vector2.ONE * 0.01), fx.gaze.snapped(Vector2.ONE * 0.01), fx.look_w]); print("  WATCH %7.2f %s clip '%s' t %.2f hold %s head %.2f  | %s" % [Time.get_ticks_msec() * 0.001, w, p.body.cur, p.body.cur_t, p.body.hold, y, G.ui.line_text() if G.ui.has_method("line_text") else ""])

func shot(name_: String) -> void:
	if A.has("dry"): n += 1; print("BEAT %d %s" % [n, name_]); return
	n += 1; get_tree().paused = false; var p := main.process_mode; get_viewport().disable_3d = false; RenderingServer.render_loop_enabled = true
	# Let time stand still while the picture settles.
	main.process_mode = Node.PROCESS_MODE_DISABLED; for i in int(A.get("settle", 3)): await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s_%s.png" % [out, name_]); RenderingServer.render_loop_enabled = false; get_viewport().disable_3d = true; main.process_mode = p; print("SHOT %s_%s.png" % [out, name_])
func finish() -> void: print("SHOTSDONE"); get_tree().quit()

## Questions are answered with the first reply after a moment.
var ask_t := 0.0
func _process(d: float) -> void:
	if A.has("watch"): _watch_heads()
	if G.ui == null or not G.ui.choosing or G.ui.page: ask_t = 0.0; return
	ask_t += d; if ask_t > 0.9: ask_t = 0.0; if G.ui.choice_box.get_child_count(): var B: Array = G.ui.choice_box.get_child(0).get_children().filter(func(b): return b is Button); if B.size(): (B[0] as Button).pressed.emit()
