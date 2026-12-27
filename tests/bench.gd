extends Node
## How long the processor needs for a frame, in real play at the highest quality: standing and looking round, running along a road, fighting a crowd.
## bench.tscn -- --test --region amberwold [--mark m] [--do look,road,fight] [--foes thornhound,husk] [--n 8] [--secs 8] [--quality 3] [--healed 1]
var main: Main
var L: PackedFloat64Array = []
var on := false
var was := 0
var sums := {}
var name_ := ""
var path: Array[Vector2] = []
var at_i := 0
var doing := ""
var t := 0.0
var slow_ones := []

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS; process_priority = -1000; get_viewport().disable_3d = true; main = load("res://src/main.tscn").instantiate(); add_child(main); var A := Boot.args; await get_tree().process_frame
	G.opt.quality = int(A.get("quality", 3)); G.opt.scale = 1.0; G.opt.vsync = false; G.opt.fps = 0; main.slice_ms = float(A.get("slice", 44)); G.fresh("wayfarer"); main.start_kit(); G.s.lvl = int(A.get("lvl", 20)); G.s.flags["wren_with"] = 1; G.s.quests = {"prologue": 10, "first_funeral": 9}; G.s.hours = ["hern", "orrin", "maelis", "halcyon"] if A.has("healed") else ["hern"]; G.s.scythe = true
	for q in [["main", "sword_iron"], ["off", "bow_iron"]]: G.s.worn[q[0]] = Items.roll(20, {base = q[1], rarity = "fine"})
	var W: Array = Skills.AB.keys().filter(func(k): return Skills.AB[k].path == "might"); var X: Array = Skills.AB.keys().filter(func(k): return Skills.AB[k].path == "sorcery"); G.s.points = 60; for r in 2: for k in [W[0], X[0], W[1], X[1]]: Skills.learn(k)
	G.s.slots = [W[0], X[0], W[1], X[1]]; var t0 := Time.get_ticks_msec(); await main.travel(A.get("region", "amberwold"), A.get("mark", ""), {quiet = true}); print("BENCH %s %s loaded in %d ms" % [A.get("region", "amberwold"), A.get("mark", ""), Time.get_ticks_msec() - t0])
	get_viewport().disable_3d = false; main.apply_opt(); G.ui.fade.color.a = 0.0; G.hero.inv = 1e9; for i in 90: await get_tree().process_frame
	if EngineDebugger.is_active(): EngineDebugger.send_message("bench:mark", ["go"]); for i in 20: await get_tree().process_frame
	print("PLAYFROM %d" % Engine.get_frames_drawn())
	var secs := float(A.get("secs", 8)); for k in String(A.get("off", "")).split(",", false): without(k)
	if A.has("each"): await each(secs); print("BENCHDONE"); get_tree().quit(); return
	for d in String(A.get("do", "look,road,fight")).split(","):
		await call(d, secs); Keys.stick = Vector2.ZERO
	print("BENCHDONE"); get_tree().quit()

## Parts of the world taken away, to see what they cost.
func without(k: String, on := false) -> void:
	var r: Region = G.region; var env: Environment = G.atmos.env
	match k:
		"grass": for c in r.get_children(): if String(c.name).begins_with("Sward"): c.visible = on
		"plants": for c in r.get_children(): if c is MultiMeshInstance3D and not String(c.name).begins_with("Sward") and c.multimesh.use_custom_data: c.visible = on
		"items": for c in r.get_children(): if c is MultiMeshInstance3D and not String(c.name).begins_with("Sward") and not c.multimesh.use_custom_data: c.visible = on
		"ground": for c in r.get_children(): if c is MeshInstance3D and c.material_override == r.ground: c.visible = on
		"houses": for c in r.get_children(): if c.get_child_count() == 2 and c.get_child(0) is MeshInstance3D and c.get_child(1) is StaticBody3D: c.visible = on
		"things": for c in Thing.list: if c.kind != "npc": c.visible = on
		"npcs": for c in Npc.list: c.visible = on; c.process_mode = PROCESS_MODE_INHERIT if on else PROCESS_MODE_DISABLED
		"wren": if G.wren: G.wren.visible = on; G.wren.process_mode = PROCESS_MODE_INHERIT if on else PROCESS_MODE_DISABLED
		"hero": G.hero.body.visible = on; G.hero.body.process_mode = PROCESS_MODE_INHERIT if on else PROCESS_MODE_DISABLED
		"critters": for c in r.get_children(): if c is Critters: c.visible = on; c.process_mode = PROCESS_MODE_INHERIT if on else PROCESS_MODE_DISABLED
		"shadow": G.atmos.sun.shadow_enabled = on
		"drift": for e in G.atmos.emit.values(): e.visible = on; e.emitting = on
		"hud": G.ui.visible = on; G.ui.process_mode = PROCESS_MODE_ALWAYS if on else PROCESS_MODE_DISABLED
		"vol": env.volumetric_fog_enabled = on
		"ssil": env.ssil_enabled = on
		"ssao": env.ssao_enabled = on
		"taa": get_viewport().use_taa = on
		"post": G.atmos.layer.visible = on
		"glow": env.glow_enabled = on
		"d3": get_viewport().disable_3d = not on

func each(secs: float) -> void:
	await wait_quiet(4.0); await look_still(secs, "all")
	for k in ["grass", "plants", "items", "ground", "houses", "things", "npcs", "wren", "hero", "critters", "shadow", "drift", "hud", "vol", "ssil", "ssao", "taa", "post", "glow", "d3"]:
		without(k); for i in 6: await get_tree().process_frame
		await look_still(secs, "no " + k); without(k, true); for i in 6: await get_tree().process_frame
	await look_still(secs, "all")
func wait_quiet(s: float) -> void: await get_tree().create_timer(s).timeout
func still(_secs: float) -> void:
	for i in 30: await get_tree().process_frame
	if not OS.has_environment("FAKEGPU_CTL"): return
	for f in [OS.get_environment("FAKEGPU_CTL").trim_suffix(".ctl") + ".skip", OS.get_environment("FAKEGPU_CTL").trim_suffix(".ctl") + ".draws"]: var w := FileAccess.open(OS.get_environment("FAKEGPU_CTL"), FileAccess.WRITE); w.store_line(f); w.close(); for i in 20: await get_tree().process_frame
	print("     draws written for 20 frames; camera %s, %d plants batches" % [G.cam.global_position, 0])
func look_still(secs: float, n: String) -> void:
	start(n); while t < secs: await get_tree().process_frame
	stop()

func look(secs: float) -> void:
	start("look"); var y0: float = G.cam.yaw; while t < secs: G.cam.yaw = y0 + t / secs * TAU; await get_tree().process_frame
	stop()

func road(secs: float) -> void:
	var p: Vector3 = G.hero.global_position; var bd := 1e9; path.clear(); at_i = 0
	for q in G.region.data.get("paths", []):
		for i in q.pts.size(): var d := Vector2(p.x - q.pts[i][0], p.z - q.pts[i][1]).length(); if d < bd and q.pts.size() > 6: bd = d; path.clear(); for e in q.pts: path.append(Vector2(e[0], e[1])); at_i = i
	if path.is_empty(): print("  no road here"); return
	if at_i > path.size() / 2: path.reverse(); at_i = path.size() - 1 - at_i
	start("road"); doing = "road"; Keys.held["dodge"] = 0.0; while t < secs: await get_tree().process_frame
	stop(); var q: Vector3 = G.hero.global_position; print("     ran %.0f m to (%.0f, %.0f)" % [Vector2(p.x - q.x, p.z - q.z).length(), q.x, q.z])

func fight(secs: float) -> void:
	var A := Boot.args; var K: PackedStringArray = String(A.get("foes", "linger_soldier,huskling,hound,linger")).split(","); var h: Hero = G.hero; var n := int(A.get("n", 8)); start("spawn")
	for i in n: var a := TAU * i / n; var p := h.global_position + Vector3(sin(a), 0, cos(a)) * 7.0; p.y = main.floor_at(p + Vector3(0, 3, 0)); var f := Foe.spawn(K[i % K.size()], p + Vector3(0, 0.1, 0), 20, {awake = true}); f.max_hp = 1e6; f.hp = 1e6; await get_tree().process_frame
	for i in 30: await get_tree().process_frame
	stop(); start("fight"); doing = "fight"; while t < secs: await get_tree().process_frame
	stop(); for f in Foe.list.duplicate(): if is_instance_valid(f): f.queue_free()
	await get_tree().process_frame

func start(n: String) -> void:
	if EngineDebugger.is_active(): EngineDebugger.send_message("bench:mark", [n])
	name_ = n; L.clear(); sums.clear(); slow_ones.clear(); t = 0.0; on = true; was = Time.get_ticks_usec()

func _process(dt: float) -> void:
	if not on: return
	var u := Time.get_ticks_usec(); var ms := (u - was) * 0.001; was = u; t += dt; if ms > 25.0 and L.size() > 3: slow_ones.append("%.0f ms at %.1f s (frame %d)" % [ms, t, Engine.get_frames_drawn()])
	L.append(ms); var r := RenderingServer; var vp := get_viewport().get_viewport_rid(); r.viewport_set_measure_render_time(vp, true)
	add("script", Performance.get_monitor(Performance.TIME_PROCESS) * 1e3); add("physics", Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1e3); add("render", r.viewport_get_measured_render_time_cpu(vp)); add("setup", r.get_frame_setup_time_cpu())
	add("draws", r.get_rendering_info(r.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)); add("Mtris", r.get_rendering_info(r.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1e6); add("objects", r.get_rendering_info(r.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME)); add("nodes", Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	var h: Hero = G.hero
	if doing == "road":
		var p := Vector2(h.global_position.x, h.global_position.z); while at_i < path.size() - 1 and p.distance_to(path[at_i]) < 3.5: at_i += 1
		var d := path[at_i] - p; G.cam.yaw = lerp_angle(G.cam.yaw, atan2(-d.x, -d.y), 0.12); var l := Basis(Vector3.UP, -G.cam.yaw) * Vector3(d.x, 0, d.y).normalized(); Keys.stick = Vector2(l.x, l.z); Keys.forced["dodge"] = true
	if doing == "fight":
		if Engine.get_process_frames() % 40 == 0: Keys.fake(["attack1", "attack1", "ab1", "attack2", "ab2", "attack1", "ab3", "ab4"][randi() % 8])
		h.breath = h.max_breath; var e = null; var bs := 1e9
		for f in Foe.list: if is_instance_valid(f) and h.dist(f) < bs: bs = h.dist(f); e = f
		if e: var w := h.flat_to(e.global_position); G.cam.yaw = lerp_angle(G.cam.yaw, atan2(-w.x, -w.z), 0.05); Keys.stick = Vector2(0, -1) if w.length() > 3.0 else Vector2.ZERO

func add(k: String, v: float) -> void: sums[k] = sums.get(k, 0.0) + v

func stop() -> void:
	if EngineDebugger.is_active(): EngineDebugger.send_message("bench:mark", [""])
	on = false; doing = ""; Keys.forced.clear(); var S := L.duplicate(); S.sort(); var n := S.size(); if n == 0: return
	var s := 0.0; for v in S: s += v
	print("BENCH %-12s %4d frames  mean %5.2f  median %5.2f  95%% %5.2f  99%% %5.2f  worst %5.1f ms | %s" % [name_, n, s / n, S[n / 2], S[int(n * 0.95)], S[int(n * 0.99)], S[n - 1], "  ".join(sums.keys().map(func(k): return "%s %.2f" % [k, sums[k] / n]))])
	if slow_ones.size(): print("      slow: " + "; ".join(slow_ones.slice(0, 14)))
