class_name Main
extends Node3D
## Runs the game: loading places, spawning foes, loot, hidden things, death, resting and saving.

const PLACES := {
	"amberwold": {title = "The Amberwold", sub = "Where it is always about to be evening", then = "It got to evening in the end", mood = "golden", after = "firstsnow", hour = "hern", music = "amberwold", amb = "amb_forest", court = "gilded", base = 1, paint = "gravedigger"},
	"hollow_oak": {title = "The Hollow Oak", sub = "Under the oldest roots", mood = "indoors", air = "oak", music = "dungeon_oak", amb = "amb_cave", court = "gilded", base = 5, paint = "the_hollow_oak", from = "amberwold", back = "from_oak"},
	"barrow": {title = "The Quiet Barrow", sub = "Somebody wanted this left alone", mood = "indoors", air = "barrow", music = "dungeon_barrow", amb = "amb_cave", court = "", base = 6, paint = "the_barrow", from = "amberwold", back = "barrow_door"},
	"stillwater": {title = "The Stillwater", sub = "A harbour with nobody to ferry", then = "The boats are out", mood = "grey", after = "dawn", hour = "all", music = "stillwater", amb = "amb_shore", court = "", base = 2, paint = "empty_harbour"},
	"waiting": {title = "The Waiting", sub = "The hour before a dawn that never comes", then = "The sun is up, and nobody quite trusts it", mood = "bluehour", after = "dawn", hour = "orrin", music = "waiting", amb = "amb_snow", court = "winter", base = 9, paint = "the_waiting"},
	"gallery": {title = "The Long Gallery", sub = "All rise", mood = "indoors", air = "icehall", music = "dungeon_ice", amb = "amb_ice", court = "winter", base = 11, paint = "the_gallery", from = "waiting", back = "gallery_door"},
	"overbloom": {title = "The Overbloom", sub = "Everything grows. Nothing ends", then = "Where things are allowed to finish", mood = "greenrain", after = "clearspring", hour = "maelis", music = "overbloom", amb = "amb_jungle", court = "bloom", base = 9, paint = "the_overbloom"},
	"cradle": {title = "The Cradle", sub = "Where May was meant to be brief", mood = "indoors", air = "cradle", music = "dungeon_bloom", amb = "amb_cave", court = "bloom", base = 11, paint = "the_cradle", from = "overbloom", back = "cradle_door"},
	"glassnoon": {title = "The Glassnoon", sub = "Three hundred years of midday", then = "The first evening of the summer", mood = "noon", after = "sunset", hour = "halcyon", music = "glassnoon", amb = "amb_desert", court = "noon", base = 9, paint = "the_glassnoon"},
	"mirrors": {title = "The Hall of Mirrors", sub = "The Prince receives at noon", mood = "indoors", air = "mirrors", music = "dungeon_sun", amb = "amb_cave", court = "noon", base = 11, paint = "the_mirrors", from = "glassnoon", back = "mirror_door"},
	"evergold": {title = "The Evergold", sub = "One perfect afternoon, kept", then = "It got to teatime", mood = "afternoon", after = "clearspring", hour = "end", music = "evergold", amb = "amb_palace", court = "gilded", base = 20, paint = "the_evergold"},
	"throne": {title = "The Autumn Throne", sub = "", mood = "indoors", air = "throne", music = "evergold", amb = "amb_palace", court = "gilded", base = 24, paint = "the_throne", from = "evergold", back = "throne_door"}}

var stage: Node3D
var quests: Quests
var war := false
var zones := []                 # {d, foes, on, done, t}
var near_t := 0.0
var zone_t := 0.0
var save_t := 0.0
var sight_t := 0.0
var slow_s := 1.0
var slow_t := 0.0
var after_talk := ""
var loading := false
var playing := false
var mood_name := ""
var rng := RandomNumberGenerator.new()
var fight_on := false
var boss_foe: Foe
var combat_was := false
var title_node: Node3D
var fell_at := Transform3D()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS; G.main = self; get_tree().auto_accept_quit = false; Boot.read(); Engine.max_fps = 60; G.load_opt(); G.fresh(); Body.boot(); Tale.boot(); Skills.rank(""); var ui := Ui.new(); ui.name = "Ui"; add_child(ui); G.ui = ui; G.dir = Director.new(); G.dir.name = "Director"; add_child(G.dir); quests = Quests.new(); quests.name = "Quests"; add_child(quests); Snd.setup(self); apply_opt()
	G.bus.died.connect(func(who): if who is Foe: quests.on_kill(who)); G.bus.level.connect(_leveled); Input.joy_connection_changed.connect(_joy)
	if Boot.args.has("test"): return
	ui.show_title()

func apply_opt() -> void:
	Engine.max_fps = int(G.opt.fps); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if G.opt.vsync else DisplayServer.VSYNC_DISABLED); _window()
	var free: bool = G.opt.scale < 0.01; if not free: auto_i = 0; auto_low = 0
	Fx.level = maxi(mini(int(G.opt.quality), 1), int(G.opt.quality) - auto_low); _render_size(SIZES[auto_i] if free else clampf(G.opt.scale, 0.5, 1.0)); Snd.levels(); if G.atmos: Fx.quality(G.atmos); G.atmos.pp("paint", G.opt.paint); G.atmos.pp("gamma", G.opt.bright); G.atmos.pp("vision", int(G.opt.filter))

## Full screen is the exclusive kind: less delay, and a screen with a variable refresh rate can follow the game. Touched only when it has to change.
var full_was := 1
func _window() -> void:
	if OS.has_feature("editor") or DisplayServer.get_name() == "headless": return
	var want: int = [DisplayServer.WINDOW_MODE_WINDOWED, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN, DisplayServer.WINDOW_MODE_FULLSCREEN][int(G.opt.full)]; var now := DisplayServer.window_get_mode()
	if now == want or want == DisplayServer.WINDOW_MODE_WINDOWED and not now in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]: return
	DisplayServer.window_set_mode(want); if int(G.opt.full) > 0: return
	var r := DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen()); var k := minf(1.0, minf(r.size.x / 1920.0, r.size.y / 1080.0) * 0.88)
	var s := Vector2i(int(1920.0 * k), int(1080.0 * k)); DisplayServer.window_set_size(s); DisplayServer.window_set_position(r.position + (r.size - s) / 2)

## Alt and Enter, or F11, change between full screen and a window at any time.
func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and (e.keycode == KEY_F11 or e.keycode in [KEY_ENTER, KEY_KP_ENTER] and e.alt_pressed):
		if int(G.opt.full) > 0: full_was = int(G.opt.full)
		G.opt.full = 0 if int(G.opt.full) > 0 else full_was
		G.save_opt(); _window(); get_viewport().set_input_as_handled(); return
	Keys.feed(e)

## At full size the picture is smoothed over time; below it, FSR 2 draws it up to the size of the screen.
func _render_size(k: float) -> void:
	var v := get_viewport(); var small := k < 0.995; v.use_taa = not small; v.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2 if small else Viewport.SCALING_3D_MODE_BILINEAR; v.fsr_sharpness = 0.35; v.scaling_3d_scale = k

# ------------------------------------------------------------------ keeping it smooth
const SIZES := [1.0, 0.87, 0.77, 0.67, 0.59]
var auto_i := 0; var auto_low := 0; var gpu_ms := 0.0; var gpu_n := 0; var gpu_t := -6.0; var gpu_good := 0
## With the render size on "Automatic": draw a little smaller when the graphics card needs more than 1/34 of a second (or more than the frame limit allows), larger again when it has room for it.
func _govern(dt: float) -> void:
	if G.opt.scale > 0.01 or Boot.args.has("test"): return
	if get_tree().paused or Engine.max_fps == 20: gpu_t = -2.0; gpu_ms = 0.0; return      # a card with nothing to do slows itself down, and that says nothing
	var r := get_viewport().get_viewport_rid(); if gpu_n == 0: RenderingServer.viewport_set_measure_render_time(r, true)
	gpu_t += dt; gpu_n += 1; if gpu_t < 0.0: return
	gpu_ms += RenderingServer.viewport_get_measured_render_time_gpu(r) * dt; if gpu_t < 2.5: return
	var ms := gpu_ms / gpu_t; gpu_t = 0.0; gpu_ms = 0.0; var q := step_size(ms, auto_i, auto_low, gpu_good, int(G.opt.quality), maxf(29.5, 970.0 / maxf(Engine.max_fps, 1.0) if Engine.max_fps > 0 else 0.0)); gpu_good = q[2]
	if q[0] == auto_i and q[1] == auto_low: return
	if q[1] > auto_low: G.toast("Painting a little less, to keep things smooth", "info")
	auto_i = q[0]; auto_low = q[1]; gpu_t = -1.0; apply_opt()
## What to do after 2.5 seconds at so many milliseconds: [render size, quality steps given up, good spells so far].
static func step_size(ms: float, i: int, low: int, good: int, quality: int, most := 29.5) -> Array:
	if ms > most:
		if i < SIZES.size() - 1: return [i + 1, low, 0]
		return [1, low + 1, 0] if quality - low > 1 else [i, low, 0]
	if ms < 0.01 or (i == 0 and low == 0) or ms * (pow(SIZES[i - 1] / SIZES[i], 2.0) if i > 0 else 1.3) > most - 1.5: return [i, low, 0]      # one step larger must still fit
	if good < (4 if i > 0 else 11): return [i, low, good + 1]
	return [i - 1, low, 0] if i > 0 else [2, low - 1, 0]

# ------------------------------------------------------------------ time
func slow(s: float, secs: float) -> void:
	if slow_t > 0.0 and slow_s <= s and slow_t > secs: return
	slow_s = s; slow_t = secs

func _process(dt0: float) -> void:
	var dt := dt0 / maxf(Engine.time_scale, 0.01); Keys.tick(dt0); Snd.tick(dt)
	if Engine.max_fps == 20 and DisplayServer.window_is_focused(): Engine.max_fps = int(G.opt.fps)   # in case Windows never says that we are back
	if slow_t > 0.0:
		slow_t -= dt; Engine.time_scale = lerpf(Engine.time_scale, slow_s, 1.0 - exp(-dt * 30.0))
		if slow_t <= 0.0: Engine.time_scale = 1.0
	elif Engine.time_scale < 1.0 and not get_tree().paused: Engine.time_scale = minf(1.0, Engine.time_scale + dt * 5.0)
	if not playing or loading or G.hero == null: return
	_watch(dt)
	if Keys.tap("pause", 0.2) and not G.dir.on and G.busy == 0: G.ui.open("pause"); return
	for k in {"bag": "bag", "skills": "skills", "journal": "journal", "map": "map", "codex": "codex", "photo": "photo"}: if Keys.tap(k, 0.2) and G.busy == 0 and not G.dir.on: G.ui.open(k); return
	if sight_t > 0.0: sight_t -= dt; if sight_t <= 0.0: _sight(false)
	near_t -= dt; if near_t <= 0.0: near_t = 0.08; _nearest()
	zone_t -= dt; if zone_t <= 0.0: zone_t = 0.3; _zones(); _paces(); quests.tick()
	stone_t -= dt; if stone_t <= 0.0: stone_t = 2.0; if not G.dir.on and G.busy == 0 and G.hero.fight_t > 6.0: var k := Epitaph.next(); if k != "": Epitaph.carve(k); stone_t = 14.0
	save_t += dt; if save_t > 150.0 and calm(): save_t = 0.0; G.save()
	_mood_music(); _govern(dt)

## If something still holds the player's hands although nothing is going on, let go: better a small jump than a locked game.
var held_t := 0.0
func _watch(dt: float) -> void:
	var u: Ui = G.ui; if G.busy == 0 or G.dir.on or u.page or u.choosing or u.asking or u.dying or u.title_on or G.holds.has("credits") or G.holds.has("bench"): held_t = 0.0; return
	held_t += dt; if held_t < 12.0: return
	held_t = 0.0; push_warning("hands freed, they were held by %s" % str(G.holds)); G.busy = 0; G.holds.clear(); u.black(0.0, 0.5)

## How far he has walked, and when somebody last cut a line into his gravestone.
var stone_t := 6.0
var pace_at := Vector3.ZERO
func _paces() -> void: var p = G.hero.global_position; var d = p.distance_to(pace_at); pace_at = p; if d < 6.0: G.s.stat.steps = float(G.s.stat.get("steps", 0.0)) + d

func calm() -> bool: return playing and not loading and not G.dir.on and G.busy == 0 and G.hero and not G.hero.dead and G.hero.fight_t > 12.0 and G.hero.is_on_floor() and not PLACES.get(G.s.region, {}).has("from")

# ------------------------------------------------------------------ starting and travelling
func new_game(diff: String) -> void:
	G.fresh(diff); playing = false; await G.ui.black(1.0, 0.8); G.ui.hide_title(); await G.dir.play("intro"); G.quest("prologue", 1); start_kit(); await travel("amberwold", "ashgrove_plot", {quiet = true}); await quests.after_travel(); G.save()

func start_kit() -> void:
	for p in ["head", "chest", "hands", "legs", "feet"]: G.s.worn[p] = Items.roll(1, {base = p + "_grave", rarity = "common"})
	G.s.worn["main"] = Items.roll(1, {base = "great_iron", rarity = "common"}); G.s.worn.main.name = "Ashgrove Spade"

func continue_game(slot: String) -> void:
	if not G.restore(slot): G.toast("That tale could not be opened.", "bad"); return
	await G.ui.black(1.0, 0.5); G.ui.hide_title(); var a: Array = G.s.at; await travel(G.s.region, "", {at = a, quiet = true}); await quests.after_travel()

## From the grey harbour back up into the world, three hundred leaves later.
func start_after_shore() -> void: await travel("amberwold", "ashgrove_plot", {quiet = true}); await quests.after_travel(); G.save()

## A new year: keep what you have learned and carry; the tale begins again, harder.
func new_year() -> void:
	var keep := {}; for k in ["lvl", "xp", "points", "trade_pts", "ranks", "trades", "calling", "callings", "pennies", "bag", "worn", "stash", "mats", "herbs", "potions", "gems", "known", "slots", "lore", "lessons", "trophies", "arena", "ending", "uid", "stat", "epitaph", "sanct", "diff"]: keep[k] = G.s[k]
	var n: int = int(G.s.ng) + 1; G.fresh(keep.diff); for k in keep: G.s[k] = keep[k]
	G.s.ng = n; G.s.scythe = true; playing = false; await G.ui.black(1.0, 0.8); G.ui.hide_title(); await G.dir.play("intro"); G.quest("prologue", 1); await travel("amberwold", "ashgrove_plot", {quiet = true}); await quests.after_travel(); G.save()

func to_title() -> void:
	playing = false; await G.ui.black(1.0, 0.5); clear_stage(); G.ui.show_title()

func clear_stage() -> void:
	G.hero = null; G.wren = null; G.region = null; zones.clear(); boss_foe = null; war = false; Actor.rate = 1.0; Engine.time_scale = 1.0; slow_t = 0.0
	if stage: stage.queue_free(); stage = null; Vfx.root = null; await get_tree().process_frame

var slice_ms := 44.0           # how long the world may be built in one go before a frame is drawn
func travel(region: String, mark := "", o := {}) -> void:
	if loading: push_warning("already on the way, not going to %s as well" % region); return
	loading = true; playing = false; var P: Dictionary = PLACES[region]; G.hold("travel"); Snd.hush_voice()
	if G.hero and is_instance_valid(G.hero): G.s.hp = G.hero.hp; G.s.breath = G.hero.breath; G.s.toll = G.hero.toll
	if o.get("dark", false): G.ui.fade.color.a = 1.0
	else: await G.ui.loading(true, P.merged({sub = motto(region)}, true))
	var vp := get_viewport(); var blind := vp.disable_3d; vp.disable_3d = true   # nobody can see the world while it is being built, so it is not drawn
	var t0 := Time.get_ticks_msec()
	await clear_stage(); G.s.region = region; if not region in G.s.places: G.s.places.append(region)
	stage = Node3D.new(); stage.name = "Stage"; stage.process_mode = Node.PROCESS_MODE_PAUSABLE; add_child(stage); if G.atmos == null: G.atmos = Atmos.new(); G.atmos.process_mode = Node.PROCESS_MODE_PAUSABLE; add_child(G.atmos); apply_opt()
	mood_name = mood_now(); G.atmos.mood(mood_name); Vfx.root = Node3D.new(); Vfx.root.name = "Vfx"; Vfx.root.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; stage.add_child(Vfx.root)
	var r := Region.new(); G.region = r; stage.add_child(r); r.step_ms = slice_ms; await r.build(region)
	print("%s built in %d ms" % [region, Time.get_ticks_msec() - t0])
	var h := Hero.new(); stage.add_child(h); G.hero = h; h.build(); var xf := Transform3D(); if o.has("at") and o.at.size() >= 4: xf = Transform3D(Basis(Vector3.UP, o.at[3]), Vector3(o.at[0], o.at[1], o.at[2]))
	else: xf = stage_mark(mark if mark != "" else r.data.get("start", "start"))
	put_hero(xf); G.atmos.follow = h; var c: Cam = G.cam; if c == null or not is_instance_valid(c): c = Cam.new(); c.process_mode = Node.PROCESS_MODE_PAUSABLE; add_child(c); G.cam = c
	c.hero = h; c.scene = false; c.still = false; c.make_current(); c.snap(); _load_zones(); bring_wren(); refresh_things(); G.ui.track(); vp.disable_3d = blind; Vfx.warm(); Snd.room(1.0 if P.mood == "indoors" else 0.0)
	await rehearse()
	for i in 8: await get_tree().process_frame
	print("%s ready after %d ms" % [region, Time.get_ticks_msec() - t0])
	if not o.get("dark", false): Snd.music(tune_for())
	Snd.amb(P.amb); loading = false; playing = true; near_t = 0.5; zone_t = 0.2; save_t = 0.0
	if not o.get("quiet", false): G.save()
	# Hands off until the picture is there: otherwise a last press of the key walks straight back through the gate.
	if not o.get("dark", false): await G.ui.loading(false, P)
	G.let_go("travel"); Keys.clear()
	if not o.get("quiet", false) or o.has("at"): G.bus.place.emit(P.title, motto(region))

## Everyone who may turn up here is drawn once behind the loading picture. Otherwise the game would catch its breath at their first appearance.
func rehearse() -> void:
	var c := get_viewport().get_camera_3d(); var cast := {}; if c == null or DisplayServer.get_name() == "headless": return
	for z in G.region.data.get("zones", []): for k in z.foes: cast[k] = 1
	var wings := Node3D.new(); wings.name = "Wings"; wings.process_mode = Node.PROCESS_MODE_DISABLED; wings.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; stage.add_child(wings); var i := 0
	var at := c.global_position - c.global_basis.z * 7.0
	for k in cast:
		var D: Dictionary = Bestiary.get_def(k); var b := Foe.figure(D, {}); wings.add_child(b); b.global_position = at + c.global_basis.x * ((i % 5) - 2.0) * 1.3 - Vector3(0, 1.2, 0); i += 1
		for s in ["r", "l"]:
			if D.has(s): var w := Arms.model(D[s]); if w: b.hold_in(s, w)
		await get_tree().process_frame
	var t := Vfx.Trail.new(Color.WHITE, Color.WHITE, null, 0.2, 1.0); wings.add_child(t); t.im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for k in 4: t.im.surface_set_uv(Vector2(k / 2, k % 2)); t.im.surface_add_vertex(at + Vector3(k / 2, k % 2, 0) * 0.2)
	t.im.surface_end()
	for m in ["mix", "add", "lit"]: for bill in [true, false]: for soft in [0.0, 0.4]: var p := Fx.parts({n = 2, life = 0.5, tex = "dot" if soft > 0.0 else "spark", mode = m, bill = bill, soft = soft, size = [0.02, 0.03]}); Vfx.root.add_child(p); p.global_position = at; get_tree().create_timer(3.0).timeout.connect(p.queue_free)
	for k in 5: await get_tree().process_frame
	if is_instance_valid(wings): wings.visible = false

func put_hero(xf: Transform3D) -> void:
	var h: Hero = G.hero; var p := xf.origin; p.y = maxf(floor_at(p + Vector3(0, 1.5, 0)), p.y - 3.0); h.global_position = p + Vector3(0, 0.05, 0); h.facing = xf.basis.get_euler().y; h.velocity = Vector3.ZERO; h.fall_from = p.y; h.reset_physics_interpolation(); if G.cam: G.cam.snap()

## Too far down to walk away from: back to where the ground was last firm, a little the worse for it.
var falling := false
func fell_off(hurt := true) -> void:
	if falling: return
	falling = true; G.hold("fall"); var h: Hero = G.hero; if hurt: Snd.at("hero_hurt", h.head())
	await G.ui.black(1.0, 0.35)
	if is_instance_valid(h) and h == G.hero and h.is_inside_tree():
		h.global_position = h.safe_at + Vector3(0, 0.1, 0); h.velocity = Vector3.ZERO; h.fall_from = h.global_position.y; h.hp = maxf(1.0, h.hp - h.max_hp * (0.15 if hurt else 0.0)); h.body.stop(0.0); h.body.air_to = 0.0; h.go("move"); h.reset_physics_interpolation(); if G.cam: G.cam.snap()
		if with_wren(): G.wren.global_position = h.global_position + Vector3(1.2, 0.1, 0)
	G.let_go("fall"); falling = false; G.ui.black(0.0, 0.7)

## Close the book. The save is written first; if the graphics driver then refuses to let go, a small thread makes sure the window does not hang about.
func leave() -> void:
	if playing and calm(): G.save()
	G.save_opt(); var t := Thread.new(); t.start(_shut); get_tree().quit()
func _shut() -> void: OS.delay_msec(5000); OS.kill(OS.get_process_id())
func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_CLOSE_REQUEST: leave()
	elif w == NOTIFICATION_APPLICATION_FOCUS_OUT and not Boot.args.has("test"): _away()
	elif w == NOTIFICATION_APPLICATION_FOCUS_IN and G.opt.has("fps"): Engine.max_fps = int(G.opt.fps)

## Without a controller in his hands the player cannot do anything about anything.
func _joy(d: int, there: bool) -> void: if not there and Keys.gone(d): _away(true)

## Another window comes to the front: nothing may happen to somebody who is not looking.
func _away(joy := false) -> void:
	Keys.clear(); if G.bot or G.ui == null or G.dir == null or not (joy or G.opt.get("away", true)): return
	if G.ui.page == null and not G.ui.title_on and not loading:
		if G.dir.on: G.dir.halt()
		elif playing and G.busy == 0 and G.hero and is_instance_valid(G.hero) and not G.hero.dead: G.ui.open("pause")
	if not joy and (G.ui.page or G.ui.title_on): Engine.max_fps = 20   # and the graphics card may rest

func floor_at(p: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(p, p - Vector3(0, 12.0, 0), 1); var r := get_world_3d().direct_space_state.intersect_ray(q); if r: return r.position.y
	return G.region.h(p.x, p.z) if G.region else 0.0

func stage_mark(n: String) -> Transform3D:
	if n == "here" and G.hero: return Transform3D(Basis(Vector3.UP, G.hero.facing + PI), G.hero.global_position - G.hero.dir() * -2.4)
	if G.region and not G.region.data.marks.has(n): push_warning("no mark %s in %s" % [n, G.s.region])
	return G.region.mark(n)

## Has this country got its Hour back? (After the credits the tale stands on the evening before the palace again, so the Evergold has not.)
static func healed(r: String) -> bool: var P: Dictionary = PLACES[r]; return P.has("after") and (P.hour in G.s.hours or (P.hour == "all" and G.q("the_long_autumn") >= 9) or (P.hour == "end" and int(G.flag("ending")) in [1, 2]))
static func motto(r: String) -> String: return PLACES[r].then if healed(r) else PLACES[r].sub
func mood_now() -> String:
	var P: Dictionary = PLACES[G.s.region]; return P.after if healed(G.s.region) else P.get("air", P.mood)
func season(place: String, k: float, over: float) -> void:
	if k >= 1.0 and G.region and G.region.data.has("indoor") and PLACES[G.s.region].get("from", "") == place: G.region.dawn(over); if G.s.region == "mirrors": G.atmos.mood("mirrors_dusk", over)
	if place != G.s.region and PLACES[G.s.region].has("from"): return
	if place == "ashgrove": G.atmos.mood(["golden", "firstsnow", "clearspring"][int(k * 2.0)], over); return
	if place == "evergold": G.atmos.mood(["afternoon", "sunset", "clearspring"][int(k * 2.0)], over); return
	if PLACES.has(place) and PLACES[place].has("after") and k >= 1.0: mood_name = PLACES[place].after; G.atmos.mood(mood_name, over)

func tune_for() -> String:
	var P: Dictionary = PLACES[G.s.region]; if G.s.region == "amberwold" and G.hero and is_ash(G.hero.global_position): return "ashgrove"
	return P.music
func is_ash(p: Vector3) -> bool: return G.s.region == "amberwold" and Vector2(p.x + 235, p.z - 285).length() < 62.0

func _mood_music() -> void:
	if G.dir.on or boss_foe: return
	var h: Hero = G.hero; var f := false; for e in Foe.list: if e.awake and e.alive() and e.st != "hidden" and h.dist(e) < 34.0: f = true; break
	if f != combat_was:
		combat_was = f; if not f and h.fight_t < 20.0 and with_wren(): G.dir.bark("wren.fight_end", 45.0)
	if Engine.get_process_frames() % 90 == 0: var t := tune_for(); if t != Snd.tune and Snd.tune != "" and not war: Snd.music(t, 4.0)

func with_wren() -> bool: return G.wren != null and is_instance_valid(G.wren)
func bring_wren() -> void:
	if not G.flag("wren_with") or stage == null: return
	if not with_wren(): var w := Wren.new(); stage.add_child(w); w.build(); G.wren = w; var h: Hero = G.hero; var p := h.global_position - h.dir() * 1.4 + h.dir().cross(Vector3.UP) * 1.2; w.global_position = Vector3(p.x, floor_at(p + Vector3(0, 1.5, 0)) + 0.05, p.z); w.facing = h.facing; w.reset_physics_interpolation()

# ------------------------------------------------------------------ foes
## The level the tale expects here: the three Hours can be walked in any order, and grow with every one that has ended.
func due(base: int) -> int:
	var P: Dictionary = PLACES[G.s.region]; var l := base; if G.s.region in ["waiting", "overbloom", "glassnoon", "gallery", "cradle", "mirrors"]: l = base + 4 * maxi(0, G.hours() - 1 - (1 if P.get("hour", "") in G.s.hours else 0))
	return l + (28 if G.s.ng > 0 else 0)
## The level a foe gets. Never more than `over` above the hero, so nobody has to stop the tale to grow; tools/balance/levels.py tells how it works out.
func level_for(base: int, over := 2) -> int: return mini(due(base), int(G.s.lvl) + over)

func _load_zones() -> void:
	zones.clear(); for z in G.region.data.get("zones", []): zones.append({d = z, foes = [], on = false, done = G.done("zone_" + z.id), t = 0.0})

func _zones() -> void:
	var p: Vector3 = G.hero.global_position
	for z in zones:
		if z.d.get("tier", "") == "story" or z.done: continue
		var d := Vector2(p.x - z.d.x, p.z - z.d.z).length()
		if not z.on and d < z.d.r + (62.0 if PLACES[G.s.region].mood != "indoors" else 26.0) and G.test(z.d.get("g", "")): open_zone(z)
		elif z.on:
			z.foes = z.foes.filter(func(f): return is_instance_valid(f) and f.alive()); if z.foes.is_empty(): _zone_done(z)
			elif d > z.d.r + 120.0 and not z.foes.any(func(f): return f.awake): for f in z.foes: f.queue_free()
			if z.on and z.foes.size() and d > z.d.r + 120.0: z.on = false; z.foes = []

func open_zone(z: Dictionary, o := {}) -> Array:
	z.on = true; var r := RandomNumberGenerator.new(); r.seed = hash(z.d.id); var i := 0; var L: Array = z.d.foes; var yaw0 := r.randf() * TAU
	for k in L:
		var a := yaw0 + i * TAU / L.size() + r.randf_range(-0.3, 0.3); var rad: float = z.d.r * (0.25 + 0.45 * r.randf()); var x: float = z.d.x + sin(a) * rad; var y: float = z.d.z + cos(a) * rad; var g := floor_at(Vector3(x, G.region.h(x, y) + 1.6 if G.region.H.size() else z.d.get("y", 0.0) + 1.6, y)); var el: bool = i == 0 and z.d.get("tier", "") in ["great", "elite"] or (L.size() >= 4 and r.randf() < 0.08 and lvl_ok()); var f := Foe.spawn(k, Vector3(x, g + 0.05, y), level_for(int(z.d.lv), 4 if z.d.get("tier", "") in ["elite", "boss"] else 2), {zone = z.d.id, elite = el, yaw = a + PI}.merged(_army(z.d, i), true).merged(o, true)); z.foes.append(f); i += 1
		if f.boss: f.on_dead = func(_h = {}): quests._boss_down(f)
	return z.foes
## On a battlefield every second soldier belongs to the other side, in the other side's colours.
func _army(d: Dictionary, i: int) -> Dictionary: return {} if not d.get("war", false) else {war = true, team = 3, dye = "meridian"} if i % 2 else {war = true}
func lvl_ok() -> bool: return G.s.lvl >= 4

func _zone_done(z: Dictionary) -> void:
	z.done = true; z.on = false; G.mark("zone_" + z.d.id); var n := "cleared_" + String(z.d.id); if not G.s.seen.has(n) and z.d.foes.size() >= 3: G.s.seen[n] = 1; Skills.gain(Skills.xp_for(G.s.lvl) * 0.05); G.toast("Cleared", "good"); Snd.ui("cleared")
	quests.on_zone(z.d.id)

## After a rest the world fills up again.
func respawn() -> void:
	for z in zones:
		if z.d.get("tier", "") in ["story", "great"]: continue
		G.s.done.erase("zone_" + z.d.id); if z.done or z.on: for f in z.foes: if is_instance_valid(f): f.queue_free()
		z.foes = []; z.done = false; z.on = false

func boss_phase(f: Foe, n: int, p: Dictionary) -> void:
	if p.has("say"): G.dir.bark(p.say)
	if p.has("mood"): G.atmos.mood(p.mood, 3.0)
	if n > 0: slow(0.35, 0.8); G.cam.shake(0.8)
	quests.on_phase(f, n)

## The dead king's dog still likes a fight, if you wear his collar.
func hound() -> void:
	var h: Hero = G.hero; var p := h.global_position - h.dir() * 1.6; p.y = floor_at(p + Vector3(0, 2, 0)); var d := Foe.spawn("frost_hound", p + Vector3(0, 0.05, 0), G.s.lvl, {team = 0, awake = true, arena = true, yaw = h.facing, title = "A good dog"}); d.collision_layer = 0; d.set_meta("noloot", 1)
	d.body.fx_set("rimglow", Color(0.35, 1.0, 0.85, 1.8)); d.body.fx_set("seen", 0.62); Vfx.pillar(p, "soul", 5.0, 0.7, 0.7); Vfx.puff("rise", p, "soul"); Snd.at("hound_roar", p, -2.0)
	await get_tree().create_timer(16.0, false).timeout
	if is_instance_valid(d) and not d.dead: Vfx.puff("rise", d.global_position, "soul"); Vfx.dissolve(d.body, "soul", 0.9); d.st = "scene"; await get_tree().create_timer(1.0, false).timeout
	if is_instance_valid(d) and not d.dead: d.queue_free()

func boss_start(f: Foe, tune := "") -> void:
	boss_foe = f; G.ui.boss(f); Snd.music(tune if tune != "" else f.def.get("music", "boss_beast"), 1.0)
func boss_over() -> void: boss_foe = null; G.ui.boss(null); Snd.music(tune_for(), 3.0)

func felled(f: Foe, h := {}) -> void:
	var d := f.def; G.s.stat.kills += 1; G.s.seen[f.kind_id] = int(G.s.seen.get(f.kind_id, 0)) + 1; var tier: String = d.get("tier", "common"); if f.elite: tier = "great" if tier in ["good", "great"] else "good"
	if f.boss: tier = "boss"
	var xp: float = d.get("xp", 10) * (1.0 + 0.13 * (f.lvl - 1)) * (2.4 if f.elite else 1.0) * (1.0 + G.hero.stat("xp") / 100.0) * f.rite_bonus * (1.0 + 0.4 * G.s.ng); Skills.gain(xp); G.ui.number(f.head(), xp, "xp"); G.hero.give_toll(6.0 if not f.boss else 40.0); if G.hero.uniq("unfinished"): G.hero.honed = mini(G.hero.honed + 1, 30)
	if G.hero.uniq("wedding_band"): G.hero.heal(G.hero.max_hp * (0.03 if not f.boss else 0.2))
	if Arena.now and is_instance_valid(Arena.now): Arena.now.fell(f)
	if f.scene_only or f.has_meta("noloot"): return
	var p: int = int(Items.pennies(tier, f.lvl) * (1.0 + G.hero.stat("gold") / 100.0)); Drop.pennies(f.global_position, p); for it in Items.drop(tier, f.lvl, PLACES[G.s.region].court): Drop.item(f.global_position, it)
	if randf() < {"scrap": 0.05, "common": 0.12, "good": 0.4, "great": 0.9, "boss": 1.0}.get(tier, 0.1): Drop.gem(f.global_position, Items.gem_drop(f.lvl))
	if randf() < 0.30 or f.big:
		var m: String = {"metal": "scrap", "wood": "hardwood", "body": "leather", "ice": "filigree", "stone": "stone", "glass": "glass", "magic": "soulamber"}.get(d.get("flesh", "body"), "leather"); if m == "soulamber" and randf() < 0.7: m = "linen"
		give_mat(m, 1 + int(f.big))
	if with_wren() and randf() < 0.06: G.dir.bark("wren.combo", 60.0)
	quests.on_fell(f)

func extra() -> int: return 1 if G.hero and G.hero.uniq("nine") and randf() < 0.4 else 0
func give_mat(m: String, n := 1) -> void: n += extra(); G.s.mats[m] = int(G.s.mats.get(m, 0)) + n; G.ui.loot_line("%s ×%d" % [Items.MATS[m][0], n], Color(Items.MATS[m][1]), "mat")
func give_herb(k: String, n := 1) -> void: n += extra(); G.s.herbs[k] = int(G.s.herbs.get(k, 0)) + n; G.ui.loot_line("%s ×%d" % [Items.HERBS[k][0], n], Color(Items.HERBS[k][1]), "herb")
func give_pennies(n: int) -> void: G.s.pennies += n; G.ui.loot_line("%d pennies" % n, Color("ffd76a"), "coin"); G.bus.stats.emit()
func give_gem(g: String) -> void: G.s.gems[g] = int(G.s.gems.get(g, 0)) + 1; G.ui.loot_line(Items.gem_name(g), Color(Items.GEMS[g.get_slice(":", 0)].col), "gem")
func give_item(it: Dictionary) -> void:
	G.s.bag.append(it); G.ui.loot_line(it.name, Items.col(it), it.fam if it.fam != "" else it.slot); G.bus.loot.emit(it); if it.rarity in ["storied", "regalia"]: Snd.ui("loot_rare"); G.ui.found(it)
	else: Snd.ui("loot")
func give(id: String) -> void:
	if Items.UNIQUE.has(id): give_item(Items.unique(id, G.s.lvl)); return
	G.toast({"seal_marshal": "The Marshal's seal", "seal_cupbearer": "The Cupbearer's seal", "seal_chamberlain": "The Chamberlain's seal", "late_letter": "A letter, three hundred years late"}.get(id, id.capitalize()), "item")

func _leveled(n: int) -> void:
	var h: Hero = G.hero; if h == null: return
	h.refresh(); h.hp = h.max_hp; h.breath = h.max_breath; Vfx.pillar(h.global_position, "soul", 10.0, 1.2, 1.4); Vfx.shock(h.global_position, 4.0, "soul"); Vfx.puff("rise", h.global_position, "gold", {more = 2.0}); Snd.ui("level"); G.ui.level_up(n); G.bus.lesson.emit("skills"); G.dir.bark("hollis.level", 90.0)

# ------------------------------------------------------------------ things to use
func refresh_things() -> void:
	for t in Thing.list.duplicate():
		t.check(); if t.kind == "npc": t.people()

func _nearest() -> void:
	var h: Hero = G.hero; var best = null; var bs := 1e9
	if h.dead or G.busy > 0 or G.dir.on or loading: G.ui.prompt(""); h.use_thing = null; return
	for f in Foe.list: if f.executable() and h.dist(f) < f.radius + 3.0: var s := h.dist(f) - 4.0; if s < bs: bs = s; best = Rite.new(f)
	if best == null:
		for t in Thing.list: if t.can(): var d: float = h.global_position.distance_to(t.global_position + t.spot); if d < t.reach: var w := absf(h.dir().angle_to(h.flat_to(t.global_position))) if h.flat_to(t.global_position).length() > 0.4 else 0.0; var s := d + w * 0.6; if s < bs: bs = s; best = t
		for n in Npc.list: if n.node != "" and not n.held and n.visible: var d := h.dist(n); if d < 2.6 and absf(h.global_position.y - n.global_position.y) < 2.0 and d < bs: bs = d; best = Talk.new(n)
	h.use_thing = best; G.ui.prompt(best.label() if best else "")

class Rite extends RefCounted:
	var f: Foe
	func _init(x: Foe) -> void: f = x
	func label() -> String: return "Final Rite"
	func use(h: Hero) -> void: if is_instance_valid(f) and f.executable(): h.final_rite(f)
class Talk extends RefCounted:
	var n: Npc
	func _init(x: Npc) -> void: n = x
	func label() -> String: return ("Talk to " if not n.has_meta("verb") else String(n.get_meta("verb")) + " ") + n.title
	func use(_h: Hero) -> void: G.main.quests.talk(n)

func gravesight() -> void:
	if sight_t > 0.0: return
	sight_t = 8.0; Snd.ui("sight"); var h: Hero = G.hero; Vfx.mark(h.global_position, "wave", 26.0, Color("ffc36a"), {t = 0.9, out = 0.7}); G.atmos.ease_to("mono", 0.55, 0.4); h.body.play_upper("interact", {speed = 1.4}); _sight(true)
func _sight(on: bool) -> void:
	if not on: G.atmos.ease_to("mono", 0.0, 0.8)
	var r: float = 34.0 + 10.0 * int(G.s.trades.grave); var h: Hero = G.hero; var n := 0
	for t in Thing.list: var k: bool = on and t.secret() and t.global_position.distance_to(h.global_position) < r; t.glow(k); n += int(k)
	G.ui.sight(on); if on and n == 0: G.dir.bark("hollis.nothing", 25.0)

# ------------------------------------------------------------------ rest, death
func rest(at_mark := "") -> void:
	var h: Hero = G.hero; h.hp = h.max_hp; h.breath = h.max_breath; G.s.potions.heal = maxi(int(G.s.potions.get("heal", 0)), 3 + int(G.s.trades.still)); G.s.potions.breath = maxi(int(G.s.potions.get("breath", 0)), 1 + int(G.s.trades.still) / 2); h.honed = 0; if at_mark != "": G.s.way_at = [G.s.region, at_mark]
	if with_wren(): G.wren.used_rescue = false
	respawn(); G.save(); G.bus.stats.emit()

func fallen() -> void:
	fell_at = G.hero.global_transform; G.dir.bark("hollis.die"); slow(0.3, 1.4)
	if with_wren() and G.wren.can_rescue() and not war_only(): return
	await get_tree().create_timer(2.6, true, false, true).timeout; G.ui.death()
func war_only() -> bool: return false
func rescued() -> void: var h: Hero = G.hero; if h.dead: h.revive(0.45); h.body.play("lie_to_idle", {speed = 1.1}); G.toast("Wren pulls you up", "good"); G.dir.bark("wren.revive")

## Back to the last place of rest, a little poorer.
func rise_again() -> void:
	var lost := int(G.s.pennies * 0.08); G.s.pennies -= lost; await G.ui.black(1.0, 0.6); var w: Array = G.s.get("way_at", []); quests.on_death()
	var P: Dictionary = PLACES[G.s.region]
	if G.s.region == "stillwater" or w.is_empty() or w[0] == G.s.region or P.has("from"):
		var m: String = w[1] if w.size() and w[0] == G.s.region else G.region.data.get("start", "start"); for f in Foe.list: f.queue_free()
		await get_tree().process_frame; _load_zones(); G.hero.revive(1.0); put_hero(stage_mark(m)); boss_over() if boss_foe else null; war = false; bring_wren(); if with_wren(): G.wren.global_position = G.hero.global_position + Vector3(1.2, 0.1, 0); G.wren.used_rescue = false
		await quests.after_travel()
	else: G.s.hp = -1.0; G.hero.hp = 999.0; await travel(w[0], w[1])
	G.ui.black(0.0, 0.8); if lost > 0: G.toast("Death kept %d pennies for the ferry" % lost, "info")

## Rites for the ones who asked. The stone goes up at Ashgrove.
func last_rite(id: String, who: Actor) -> void:
	if G.s.rites.has(id): return
	var good: int = await G.ui.rite_words() if not G.bot else 3; G.s.rites[id] = {n = G.s.rites.size(), good = good}; if who and is_instance_valid(who): Vfx.pillar(who.global_position, "soul", 12.0, 1.2, 2.0); Vfx.leaves(who.chest(), "gold", 50, Vector3.UP, 1.4); Vfx.dissolve(who.body, "gold", 2.2); who.set_meta("gone", true); if who is Npc: who.node = ""; Hazards.later(2.6, func(): if is_instance_valid(who): who.queue_free())
	Snd.ui("rite_done"); G.mark("npc_" + id); Skills.gain(Skills.xp_for(G.s.lvl) * (0.10 + 0.05 * good + 0.02 * int(G.s.trades.grave))); G.toast("Last Rite spoken. A stone has gone up at Ashgrove.", "rite"); G.dir.bark("hollis.rite", 5.0); G.bus.stats.emit()
	if id == "dog": give("dog_collar")

func scene_fight(id: String, who: Actor) -> void: quests.scene_fight(id, who)
