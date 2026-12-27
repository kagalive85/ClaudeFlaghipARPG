class_name Director
extends Node
## Plays the script: staged scenes with a moving camera, storybook pages, conversations and one-line barks.

signal over(node: String)
const MODELS := {"enchanter": "enchanter", "gilded1": "sentinel", "gilded2": "duellist", "marshal": "courtier_m", "cupbearer": "courtier_m", "chamberlain": "courtier_m", "corvane": "legionary", "marga": "folk_f1", "tobin": "folk_m1", "cass": "duellist", "edric": "sentinel", "ines": "folk_f2", "mistress": "courtier_f", "gardener": "folk_m2", "tibb": "folk_m3", "sabbas": "folk_m2", "spearman": "linger_soldier", "watchman": "linger", "beekeeper": "linger_f", "private": "legionary", "lover": "linger_f", "midwife": "linger_f", "footman": "courtier_m", "trader": "folk_m2", "villager_m": "folk_m1", "villager_f": "folk_f3"}
const POSE := {"idle_death": "idle", "sit_weak": "sit_ground", "lie_bed": "lie", "sit_throne": "sit_chair", "sit_beside": "bedside", "lean_sword": "sword_rest", "lean_spade": "lean_rail", "idle_sword": "sword_idle", "idle_proud": "fold_arms"}
const ANIM := {"dying": "kneel_fall", "unmask": "interact", "snip": "harvest", "shovel_whack": "chop_2h", "reach": "offer", "lay_down_spade": "pick_up", "kneel_fall": "kneel_down", "hit_stab": "hit_heavy", "hammer": "chop_1h", "fall_back": "death_a", "collapse": "kneel_fall", "climb_out": "lie_to_idle", "kneel": "kneel_down"}
const SEATED := ["propped", "sit_log", "sit_ground"]   # people who talk with their hands without getting up
const HOLD := ["dying", "kneel_fall", "kneel", "fall_back", "collapse", "lie", "propped_rest", "sink"]
var on := false                 # a scene or conversation has the floor
var node := ""
var kind := ""
var skip := false
var hurry := false
var slow_walk := false
var frame := Transform3D()
var acts := {}                  # name -> Actor in this scene
var temp := []                  # actors, props and lights to remove afterwards
var props := {}
var cam_a := {}                 # current shot {p0,l0,f0,p1,l1,f1,t,len}
var shot := {}
var line_t := 0.0
var speaker := ""
var talk_to: Actor
var esc_was := false
var hold_skip := 0.0
var choice := -1
var chose := false
var bark_q := []
var bark_t := 0.0
var bark_cd := {}
var said_at := 0.0
var nightly := ""
var beat := 0

func _ready() -> void: process_mode = Node.PROCESS_MODE_ALWAYS; process_priority = 30; Tale.boot()

var on_shot := Callable()       # the lens check of the story tests: called whenever the camera is put somewhere
var on_beat := Callable()       # the scene photographer: called half way through every line and every pause
func secs(t: float) -> void:
	if on_beat.is_valid() and t >= 0.9: await _hold(t * 0.55); await on_beat.call(); await _hold(t * 0.45)
	else: await _hold(t)
func _hold(t: float) -> void:
	var left := t
	while left > 0.0 and not skip and not hurry:
		await get_tree().process_frame
		if not still(): left -= get_process_delta_time() / maxf(Engine.time_scale, 0.01)

## The tale waits while a menu is open that has nothing to do with it.
func still() -> bool: return G.ui != null and G.ui.page != null and G.ui.page.what in ["halt", "pause", "settings", "saves", "photo"]
## A scene can be stopped too: Esc, or another window in front.
func halt() -> void:
	if on and not skip and G.ui and G.ui.page == null and not G.ui.choosing and not G.bot and not G.main.loading: hold_skip = 0.0; G.ui.skip_ring(0.0); G.ui.open("halt")
func pace() -> float: return 0.02 if G.bot else 1.0

# ------------------------------------------------------------------ running a node
## Plays a node and everything it leads to. Barks return at once.
func play(n: String, with: Actor = null) -> void:
	if not Tale.has(n): push_warning("no story node " + n); return
	if Tale.kind(n) == "bark": bark(n); return
	while on: await get_tree().process_frame
	on = true; skip = false; hurry = false; talk_to = with; G.hold("scene"); node = n; kind = Tale.kind(n); beat = 0; if G.ui: G.ui.scene_on(kind)
	Keys.clear(); if G.hero and G.hero.is_inside_tree(): G.hero.lock = null
	if kind == "talk": _open_talk()
	elif kind == "scene":
		Engine.time_scale = 1.0; if G.hero and G.hero.is_inside_tree(): G.hero.stand_easy(true)
	var was := ""
	while n != "" and n != "END":
		node = n; kind = Tale.kind(n); if G.ui: G.ui.kind = kind
		if kind == "paint" and was != "paint" and G.ui: G.ui.black(0.0, 1.6 * pace())      # a painting is never shown in the dark
		was = kind; n = await _run(n)
	if G.hero and is_instance_valid(G.hero): G.hero.stand_easy(false)
	await _close(); on = false; G.let_go("scene"); if G.ui: G.ui.scene_off()
	Keys.clear(); over.emit(node)

func _run(n: String) -> String:
	var L: Array = Tale.nodes[n].lines; var i := 0; G.s.seen["node:" + n] = 1
	while i < L.size():
		var l: Dictionary = L[i]
		match l.t:
			"say": if l.cond == "" or G.test(l.cond): await _say(l)
			"cmd": await _cmd(l.c, l.a, l.raw)
			"go": return l.to
			"choice":
				var C := []; while i < L.size() and L[i].t == "choice": C.append(L[i]); i += 1
				C = C.filter(func(c): return c.cond == "" or G.test(c.cond)); return await _choose(C)
		i += 1
	return "END"

func _choose(C: Array) -> String:
	skip = false; hurry = false; if C.is_empty(): return "END"
	if kind == "talk" or kind == "scene": if acts.has("hollis"): _auto_shot("hollis", true)
	chose = false; choice = 0; if G.ui: G.ui.choices(C.map(func(c): return c.text), func(k: int): choice = k; chose = true)
	if G.bot or G.bot_pick.is_valid(): choice = int(G.bot_pick.call(C)) if G.bot_pick.is_valid() else 0; chose = true
	while not chose: await get_tree().process_frame
	if G.ui: G.ui.choices([], Callable())
	return C[choice].to

# ------------------------------------------------------------------ speaking
func _say(l: Dictionary) -> void:
	if skip: return
	hurry = false; speaker = l.who; var a: Actor = _find(l.who); var t := Snd.say(l.who, l.id) if not G.bot else 0.0; var len := maxf(t + 0.22, 1.5 + l.text.split(" ").size() * 0.31) if t <= 0.0 else t + 0.22; line_t = 0.0
	if kind == "talk": _auto_shot(l.who)
	if a: _gesture(a, l); a.body.fx.look_to = _facing(l.who)
	for k in acts: if k != l.who and a and is_instance_valid(acts[k]) and acts[k].body: acts[k].body.fx.look_to = acts[only[k]] if only.has(k) and is_instance_valid(acts.get(only[k])) else a
	if a: lips(a, l.who, l.id, len)
	if G.ui: G.ui.line(Tale.who(l.who), Tale.rich(l.text), len, kind)
	await secs(len * pace()); if a and is_instance_valid(a) and a.body: hush(a)
	if hurry: Snd.hush_voice()
	speaker = ""; if G.ui: G.ui.line("", "", 0.0, kind)
	await secs(0.16 * pace())

var eyes := {}   # who keeps looking at whom while speaking (@look), until told otherwise
var only := {}   # who has eyes for nobody else, whoever speaks (@look a b always)
func _facing(who: String) -> Actor:
	if eyes.has(who) and is_instance_valid(acts.get(eyes[who])): return acts[eyes[who]]
	if who == "hollis":
		if talk_to: return talk_to
		for k in acts: if k != "hollis" and k != "wren": return acts[k]
		return acts.get("wren")
	return acts.get("hollis", G.hero)

const FEEL := {"warm": {"mouthSmileLeft": 0.45, "mouthSmileRight": 0.45, "cheekSquintLeft": 0.3, "cheekSquintRight": 0.3}, "amused": {"mouthSmileLeft": 0.55, "mouthSmileRight": 0.35, "browOuterUpLeft": 0.5, "cheekSquintLeft": 0.35}, "soft": {"browInnerUp": 0.45, "eyeBlink": 0.12, "mouthFrownLeft": 0.12, "mouthFrownRight": 0.12}, "weary": {"eyeBlink": 0.28, "browInnerUp": 0.25, "mouthFrownLeft": 0.25, "mouthFrownRight": 0.25}, "urgent": {"browDownLeft": 0.45, "browDownRight": 0.45, "eyeWideLeft": 0.35, "eyeWideRight": 0.35}, "fear": {"browInnerUp": 0.8, "eyeWideLeft": 0.7, "eyeWideRight": 0.7}, "cold": {"browDownLeft": 0.35, "browDownRight": 0.35, "eyeBlink": 0.12, "mouthPressLeft": 0.3, "mouthPressRight": 0.3}, "angry": {"browDownLeft": 0.9, "browDownRight": 0.9, "noseSneerLeft": 0.5, "noseSneerRight": 0.5}, "grand": {"browOuterUpLeft": 0.35, "browOuterUpRight": 0.35}, "grief": {"browInnerUp": 1.0, "eyeBlink": 0.3, "mouthFrownLeft": 0.6, "mouthFrownRight": 0.6}}
func _gesture(a: Actor, l: Dictionary) -> void:
	var m := {}; for k in ["mouthSmileLeft", "mouthSmileRight", "browInnerUp", "browDownLeft", "browDownRight", "eyeWideLeft", "eyeWideRight", "mouthFrownLeft", "mouthFrownRight", "browOuterUpLeft", "browOuterUpRight", "noseSneerLeft", "noseSneerRight", "eyeBlink", "cheekSquintLeft", "cheekSquintRight", "mouthPressLeft", "mouthPressRight"]: m[k] = 0.0
	a.body.feel(m.merged(FEEL.get(l.tone, {}), true)); beat += 1
	if a.body.cur in SEATED and not l.tone in ["soft", "weary", "grief"]: a.body.play(a.body.cur + "_talk", {hold = true, blend = 0.6})
	if a.body.family != "human" or a.body.cur != "" and a.body.hold or not a.body.graph.has_node("up"): return
	var g: Array = {"angry": ["talk!", "shake"], "amused": ["talk", "nod"], "warm": ["nod", "talk"], "soft": ["nod", "", ""], "grand": ["receive", "talk"], "urgent": ["talk!", "nod"], "grief": ["shake", ""], "cold": ["fold_arms", "", "shake"], "weary": ["shake", ""]}.get(l.tone, ["talk", "nod"]); var q: String = g[randi() % g.size()]
	if q == "nod" or q == "shake": a.body.fx.nod(q == "shake")
	elif q != "" and (beat % 2 == 0 or l.tone in ["angry", "grand", "urgent"]): a.body.play_upper(q.trim_suffix("!"), {speed = 1.25 if q.ends_with("!") else 0.9})

## Mouth shapes: from the tables made with the recordings, or a plain flap when there are none.
static var lip := {}
static func lip_data(who: String) -> Dictionary:
	if not lip.has(who): var p := "res://assets/voice/%s/lips.json" % who; lip[who] = JSON.parse_string(FileAccess.get_file_as_string(p)) if FileAccess.file_exists(p) else {}
	return lip[who]
var talking := []               # [Actor, table, clock]
func lips(a: Actor, who: String, id: String, len: float) -> void: hush(a); talking.append([a, lip_data(who).get(id, ""), 0.0, len])
func hush(a: Actor) -> void:
	talking = talking.filter(func(q): return q[0] != a); if is_instance_valid(a) and a.body: a.body.fx.speak = 0.0; for k in ["jawOpen", "mouthFunnel", "mouthPucker", "mouthClose", "mouthLowerDownLeft", "mouthLowerDownRight"]: a.body.mouth_to[k] = 0.0
	if is_instance_valid(a) and a.body and a.body.cur.trim_suffix("_talk") in SEATED and a.body.cur.ends_with("_talk"): a.body.play(a.body.cur.trim_suffix("_talk"), {hold = true, blend = 0.9})
func _lips(dt: float) -> void:
	for q in talking:
		if not is_instance_valid(q[0]) or q[0].body == null: continue
		q[2] += dt; var T: String = q[1]; var o := 0.0; var r := 0.0
		if T != "": var pos := Snd.said(); var i := int((pos if pos >= 0.0 else q[2]) * 25.0) * 2; if i + 1 < T.length(): o = (T.unicode_at(i) - 48) / 9.0; r = (T.unicode_at(i + 1) - 48) / 9.0
		if T == "": o = maxf(0.0, sin(q[2] * 17.0)) * maxf(0.2, sin(q[2] * 5.3)) if q[2] < q[3] - 0.3 else 0.0; r = 0.5 + 0.5 * sin(q[2] * 7.1)
		q[0].body.fx.speak = maxf(o, 0.03); var m: Dictionary = q[0].body.mouth_to; m["jawOpen"] = o * 0.62; m["mouthFunnel"] = o * r * 0.55; m["mouthPucker"] = r * 0.25 * (1.0 if o > 0.05 else 0.0); m["mouthLowerDownLeft"] = o * (1.0 - r) * 0.45; m["mouthLowerDownRight"] = m["mouthLowerDownLeft"]

# ------------------------------------------------------------------ barks: remarks that do not stop play
func bark(n: String, cd := 0.0, who: Actor = null) -> bool:
	if on or G.bot and not n.begins_with("lesson"): return false
	if cd > 0.0 and Time.get_ticks_msec() < bark_cd.get(n, 0): return false
	var l := Tale.pick(n); if l.is_empty(): return false
	if bark_t > 0.0 or bark_q.size() > 0: if cd > 0.0: return false
	if cd > 0.0: bark_cd[n] = Time.get_ticks_msec() + int(cd * 1000.0)
	bark_q.append([l, who]); return true

func _barks(dt: float) -> void:
	bark_t -= dt; if on: bark_q.clear(); return
	if bark_t > 0.0 or bark_q.is_empty(): return
	var q: Array = bark_q.pop_front(); var l: Dictionary = q[0]; var t := Snd.say(l.who, l.id); var len = t + 0.3 if t > 0.0 else 1.4 + l.text.split(" ").size() * 0.3; bark_t = len + 0.35
	var a: Actor = q[1] if is_instance_valid(q[1]) else _find(l.who); if a and a.body: lips(a, l.who, l.id, len); get_tree().create_timer(len).timeout.connect(func(): if is_instance_valid(a): hush(a))
	if G.ui: G.ui.line(Tale.who(l.who), Tale.rich(l.text), len, "bark")

# ------------------------------------------------------------------ people on stage
func _find(who: String) -> Actor:
	if acts.has(who) and is_instance_valid(acts[who]): return acts[who]
	match who:
		"hollis": return G.hero
		"wren": return G.wren
	for n in Npc.list: if n.who == who and not n.is_queued_for_deletion(): return n
	for f in Foe.list: if f.kind_id == who and not f.dead and not f.is_queued_for_deletion(): return f
	if talk_to and is_instance_valid(talk_to) and kind == "talk" and who != "hollis" and who != "wren": return talk_to
	return null

func _bring(who: String) -> Actor:
	var a := _find(who)
	if a == null:
		var mo: String = MODELS.get(who, who); if not ResourceLoader.exists("res://assets/characters/%s.glb" % mo): mo = "folk_m1"
		a = Npc.make(who, mo, {still = true}); G.main.stage.add_child(a); temp.append(a)
	if not acts.has(who): acts[who] = a; a.lend(true) if a.has_method("lend") else _lend_foe(a, true)
	return a
func _lend_foe(a: Actor, k: bool) -> void:
	if a is Foe: a.scene_only = k; a.hold_ai = k; a.velocity = Vector3.ZERO; if k: a.go("scene"); a.body.stop(0.2)
	if a is Foe and not k: a.go("rest" if not a.awake else "fight"); a.body.stop(0.25)

func _open_talk() -> void:
	acts.hollis = G.hero; G.hero.lend(true); if G.wren and is_instance_valid(G.wren) and G.wren.dist(G.hero) < 9.0: acts.wren = G.wren
	if talk_to: acts[talk_to.get("who") if talk_to is Npc else talk_to.name] = talk_to; talk_to.go("scene"); if talk_to is Npc: talk_to.held = true; talk_to.speed = 0.0; talk_to.body.move_blend(Vector2.ZERO)
	if talk_to: var a := G.hero as Hero; var to := talk_to.global_position; var gap := a.flat_to(to); a.facing = Actor.yaw_of(gap); if gap.length() < 1.25: a.global_position -= gap.normalized() * (1.35 - gap.length())
	if talk_to and talk_to is Npc and not talk_to.seat: var y := Actor.yaw_of(talk_to.flat_to(G.hero.global_position)); create_tween().tween_method(func(x: float): if is_instance_valid(talk_to): talk_to.facing = lerp_angle(talk_to.facing, y, x), 0.0, 1.0, 0.5)
	G.cam.scene = true; _auto_shot("hollis")

func _close() -> void:
	var cut := kind != "talk"; if cut and G.ui and nightly == "": await G.ui.black(1.0, 0.25 * pace())
	for k in acts:
		var a = acts[k]; if not is_instance_valid(a) or a in temp: continue
		if a.body: a.body.repose = ""; a.body.fx.look_to = null; a.body.feel({}); hush(a)
		if a is Npc: a.held = false; a.settle(); a.go("idle")
		elif a is Foe: _lend_foe(a, false)
		elif a.has_method("lend") and (kind != "talk" or a == G.hero): a.lend(false)
	_bare(null)
	for t in temp: if is_instance_valid(t): t.queue_free()
	temp.clear(); acts.clear(); eyes.clear(); only.clear(); props.clear(); talking.clear(); shot = {}; cam_a = {}; talk_to = null
	if key: key.visible = false; rim.visible = false
	if G.cam: G.cam.scene = false; G.cam.focus(0.0); if cut: G.cam.snap()
	if nightly != "": G.atmos.mood(nightly, 0.0); nightly = ""
	Engine.time_scale = 1.0; if cut and G.ui: G.ui.black(0.0, 0.5 * pace())
	Snd.hush(1.0)

func at(x: float, z: float, y := 0.0) -> Vector3:
	var p := frame * Vector3(x, 0, z); p.y = G.main.floor_at(p + Vector3(0, 1.2, 0)) + y; return p

## A story that ends somewhere other than where it began: change places in the dark and take nobody along.
const AWAY := {"ashgrove_wren": "amberwold"}
func _journey(region: String, mark: String) -> void:
	await G.ui.black(1.0, 0.3 * pace()); for t in temp: if is_instance_valid(t): t.queue_free()
	for k in acts: if is_instance_valid(acts[k]) and acts[k].body: acts[k].body.repose = ""
	temp.clear(); acts.clear(); eyes.clear(); only.clear(); props.clear(); talking.clear(); shot = {}; cam_a = {}; talk_to = null; await G.main.travel(region, mark, {quiet = true, dark = true}); G.hero.lend(true); G.hero.busy_scene = true; Keys.clear()

# ------------------------------------------------------------------ stage directions
func _cmd(c: String, a: PackedStringArray, raw: String) -> void:
	match c:
		"stage":
			if AWAY.has(a[0]) and G.s.region != AWAY[a[0]]: await _journey(AWAY[a[0]], a[0])
			frame = G.main.stage_mark(a[0]); G.cam.scene = true; shot = {}
		"put":
			var w := _bring(a[0]); var p := at(float(a[1]), float(a[2])); if a.size() > 4: p.y = frame.origin.y + float(a[4])
			stride.erase(w); going.erase(w); w.velocity = Vector3.ZERO; w.global_position = p + Vector3(0, 0.02, 0); w.facing = frame.basis.get_euler().y + deg_to_rad(float(a[3]) if a.size() > 3 else 0.0); w.reset_physics_interpolation(); w.visible = true; w.body.visible = true; w.body.fx_set("dissolve", 0.0); w.body.rotation.y = w.facing
			if w.has_method("rescue_marks"): w.rescue_marks()
		"pose":
			var w := _bring(a[0]); var k: String = POSE.get(a[1], a[1]); if a[1] == "lean_spade": _spade(w)
			if a[1] == "lean_sword": _blade(w)
			w.body.repose = "" if k == "idle" else k
			if k == "idle": w.body.stop(0.3)
			else: w.body.play(k, {hold = true, blend = 0.35})
			if k == "open_hands": w.body.hands_to("cast", 1.7, 1.8)
		"anim":
			var w := _bring(a[0]); var k: String = ANIM.get(a[1], a[1]); if a[1] == "stand": w.body.repose = ""; w.body.stop(0.6); w.body.stop_upper(); return
			if not w.body.clips.has(k): k = {"roar": "roar", "kneel_fall": "die"}.get(k, "idle")
			if a[1] == "cough" and w.body.repose != "": w.body.play_upper(k)   # nobody gets up in order to cough
			else: w.body.play(k, {hold = a[1] in HOLD, blend = 0.2, speed = 0.8 if a[1] == "dying" else 1.0})
			if a[1] == "cough": Snd.at("cough_wren", w.head(), -2.0)
		"walk": _walk(_bring(a[0]), at(float(a[1]), float(a[2])), frame.basis.get_euler().y + deg_to_rad(float(a[3])), a.size() > 4)
		"look":
			eyes[a[0]] = a[1]; _bring(a[0]).body.fx.look_to = _bring(a[1])
			if a.size() > 2: only[a[0]] = a[1]
			else: only.erase(a[0])
		"hide": var w := _find(a[0]); if w: Vfx.puff("motes", w.chest(), "gold"); w.body.visible = false
		"show": _bring(a[0]).body.visible = true
		"cam":
			var f: Array = Array(a).map(func(x): return float(x)); shot = {p0 = _pt(f, 0), l0 = _pt(f, 3), f0 = f[6], t = 0.0, len = 1.0, p1 = _pt(f, 0), l1 = _pt(f, 3), f1 = f[6]}
			if f.size() > 13: shot.len = f[7]; shot.p1 = _pt(f, 8); shot.l1 = _pt(f, 11); shot.f1 = f[14] if f.size() > 14 else f[6]
			_light_shot(_subject(shot.l0)); _bare(null)
			if on_shot.is_valid(): on_shot.call("cam " + " ".join(a))
		"shot": _shot(a[0], a.slice(1))
		"fade":
			if G.ui:
				if skip: G.ui.black(0.0 if a[0] == "in" else 1.0, 0.0)
				else: G.ui.black(0.0 if a[0] == "in" else 1.0, float(a[1]) * pace()); await secs(float(a[1]) * 0.8 * pace())
		"wait": await secs(float(a[0]) * pace())
		"music": Snd.music("" if a[0] == "none" else a[0], 1.6)
		"sfx": Snd.ui(a[0], 0.0, 0.0)
		"fx": _fx(a[0], at(float(a[1]) if a.size() > 1 else 0.0, float(a[3]) if a.size() > 3 else 0.0, float(a[2]) if a.size() > 2 else 0.0))
		"paint": if G.ui: G.ui.painting(a[0])
		"title": if G.ui and not skip: G.ui.title_card(raw.get_slice("|", 0).strip_edges(), raw.get_slice("|", 1).strip_edges() if raw.contains("|") else ""); await secs(3.6 * pace())
		"bosstitle": if G.ui and not skip: G.ui.boss_card(raw.get_slice("|", 0).strip_edges(), raw.get_slice("|", 1).strip_edges()); await secs(2.6 * pace())
		"prop": _prop(a[0], at(float(a[1]), float(a[2])), deg_to_rad(float(a[3]) if a.size() > 3 else 0.0))
		"hold":
			# somebody takes a thing in hand (from whoever has it)
			var w := _bring(a[0]); var side := a[2] if a.size() > 2 else "r"; var m: Node3D = props.get(a[1])
			if not is_instance_valid(m): m = Arms.model("spade") if a[1] == "spade" else Kit.dry(Kit.spawn({"open_book": "make/book_open", "quill": "make/quill"}.get(a[1], "make/book_wren"))); props[a[1]] = m; temp.append(m)
			w.body.hold_in(side, m, PI if a[1] == "open_book" else 0.0); w.body.hand(side, "relax" if a[1] == "open_book" else "grip")
			if a[1] == "spade" and w != G.hero: _only_spade(m)
		"unprop": if props.has(a[0]) and is_instance_valid(props[a[0]]): props[a[0]].queue_free(); props.erase(a[0])
		"show_part": if a[1] == "candles": _candles()
		"place_grave": G.set_flag("hollis_grave"); if G.main: G.main.refresh_things()
		"shake": G.cam.shake(float(a[0])); var n := int(float(a[1]) * 6.0); for i in n: Hazards.later(i / 6.0, func(): if G.cam: G.cam.shake(float(a[0]) * 0.35))
		"slow": G.main.slow(float(a[0]), float(a[1]))
		"season": G.main.season(a[0], float(a[1]), float(a[2]) if not skip else 0.1)
		"night":
			if a[0] == "on": nightly = G.main.mood_now(); G.atmos.mood("night", 0.0)
			elif nightly != "": G.atmos.mood(nightly, 0.0 if skip else 2.0); nightly = ""
		"join": G.set_flag("wren_with", 1); G.main.bring_wren()
		"leave": G.set_flag("wren_with", 0); if G.wren and is_instance_valid(G.wren): var w = G.wren; G.wren = null; acts.erase("wren"); w.queue_free()
		"item": G.set_flag("item_" + a[0], 1); G.main.give(a[0])
		"quest": G.quest(a[0], int(a[1]))
		"set": G.set_flag(a[0], int(a[1]))
		"rite": await G.main.last_rite(a[0], talk_to)
		"fight": G.main.scene_fight(a[0], talk_to)
		"unlock": if a[0] == "scythe": G.s.scythe = true; _fx("scythe_appear", G.hero.chest()); G.hero.take_scythe(true)
		"open": G.main.after_talk = a[0]
		"credits": G.main.after_talk = "credits"
		_: push_warning("director: unknown @" + c)

func _pt(f: Array, i: int) -> Vector3: var p := frame * Vector3(f[i], 0, f[i + 2]); p.y = frame.origin.y + f[i + 1]; return p

## People on the move, and where they will stop: a picture of them is taken there.
var going := {}
var stride := {}; var pace_no := 0
func _where(a: Actor) -> Vector3: return going[a].origin if going.has(a) else a.global_position

func _walk(w: Actor, to: Vector3, yaw: float, run: bool) -> void:
	if not skip: going[w] = Transform3D(Basis(Vector3.UP, yaw), to)
	pace_no += 1; var me := pace_no; stride[w] = me   # a new walk, or being put somewhere, ends the one before
	w.body.repose = ""; w.body.stop(0.2); var v := 4.6 if run else 1.35; var p0 := w.global_position; var d := to - p0; d.y = 0.0; var T := maxf(d.length() / v, 0.05); if skip: w.global_position = to; w.facing = yaw; return
	var t := 0.0; var dir := Actor.yaw_of(d)
	while t < T and is_instance_valid(w) and on and not skip:
		await get_tree().process_frame
		if not is_instance_valid(w): going.clear(); return
		if stride.get(w) != me: return
		if still(): continue
		var dt := get_process_delta_time(); t += dt; var u := clampf(t / T, 0.0, 1.0); var p := p0.lerp(to, u); p.y = G.main.floor_at(p + Vector3(0, 1.2, 0)); w.global_position = p; w.facing = lerp_angle(w.facing, dir if u < 0.92 else yaw, 1.0 - exp(-dt * 9.0)); w.body.move_blend(Vector2(0, v * smoothstep(0.0, 0.25, minf(t, T - t))))
	going.erase(w); if is_instance_valid(w): w.body.move_blend(Vector2.ZERO); w.global_position = to; if skip: w.facing = yaw
	var k := 0.0; while k < 0.5 and is_instance_valid(w) and on and not skip and stride.get(w) == me:
		await get_tree().process_frame
		if still(): continue
		k += get_process_delta_time(); if is_instance_valid(w) and stride.get(w) == me: w.facing = lerp_angle(w.facing, yaw, 0.15)

## The spade stands in the ground before him, his hands folded on its handle.
func _spade(w: Actor) -> void:
	var m := Arms.model("spade"); if m == null or not is_instance_valid(w): return
	m.scale = Vector3.ONE * 0.74; var b := Basis(Vector3.UP, w.facing); m.transform = Transform3D(b * Basis(Vector3.RIGHT, PI) * Basis(Vector3.UP, PI * 0.5), w.global_position + b * Vector3(-0.07, 0.60, 0.10)).scaled_local(Vector3.ONE * 0.74); G.main.stage.add_child(m); props.spade = m; temp.append(m)
	if w is Hero: _only_spade(m)

## The captain's sword stands point down before him, both his hands on the pommel. `@hold <who> sword` puts it in his hand.
func _blade(w: Actor) -> void:
	var m := Arms.model("sword_gilded"); if m == null or not is_instance_valid(w): return
	var b := Basis(Vector3.UP, w.facing); m.transform = Transform3D(b * Basis(Vector3.RIGHT, PI) * Basis(Vector3.UP, PI * 0.5), w.global_position + b * Vector3(0, 1.04, 0.40)); G.main.stage.add_child(m); props.sword = m; temp.append(m)

## There is one spade in this story: while it is standing or held somewhere else, it is not on the gravedigger's back.
func _only_spade(m: Node3D) -> void:
	for q in ["main", "off"]: var g: Dictionary = G.hero.gear[q]; if String(g.get("name", "")).begins_with("spade"): for n in g.nodes: n.visible = false; m.tree_exited.connect(func(): if is_instance_valid(n): n.visible = true)

## Looking over somebody's shoulder, the bow or spade on that back would stand in the middle of the picture, and in a portrait the tip of a bow looks like a twig beside the hat. They are left out for as long as the picture lasts.
var bared: Array = []
func _bare(who: Actor, what := ["great", "bow", "staff"]) -> void:
	for n in bared: if is_instance_valid(n): n.visible = true
	bared = []; var slung: Array = []
	if who is Hero:
		for q in ["main", "off"]:
			var g: Dictionary = who.gear[q]
			if g.get("fam", "") in what and not g.get("held", false): slung.append_array(g.nodes)
	if who is Wren and who.bow != null and not who.held_bow: slung.append(who.bow)
	for n in slung: for c in n.get_children(): if c is Node3D and c.visible: c.visible = false; bared.append(c)

func _prop(n: String, p: Vector3, yaw: float) -> void:
	var m: Node3D = null
	match n:
		"bucket": m = Kit.spawn("props/Bucket_Wooden_1")
		"book": m = Node3D.new(); var b := Kit.dry(Kit.spawn("make/book_wren")); m.add_child(b); b.rotation.z = PI / 2; b.position.y = 0.026
		"fallen_sword": m = Node3D.new(); var b := Arms.model("sword_gilded"); m.add_child(b); b.basis = Basis(Vector3.BACK, PI / 2); b.position.y = 0.03
		"arm_from_grave": m = Node3D.new(); var b := Body.create("hollis"); m.add_child(b); b.wear("chest", "gravedigger"); b.wear("hands", "gravedigger"); b.position = Vector3(0, -1.62, 0.1); b.play("cheer", {hold = true}); b.cur_speed = 0.4; Vfx.dust(p, 1.4)
	if m == null: return
	m.position = p; m.rotation.y = frame.basis.get_euler().y + yaw; G.main.stage.add_child(m); props[n] = m; temp.append(m)

## The crown changes heads: Death's candles go out on him and burn on, all twelve, round the gravedigger's hat.
func _candles() -> void:
	var d := _find("death"); var h := _bring("hollis"); if d: d.body.part("crown", false)
	h.body.wear("head", "gravedigger"); h.body.crown(12); var p := h.head() + Vector3(0, 0.25, 0); Vfx.puff("motes", p, "gold", {more = 2.0}); Vfx.light(p, Color("ffc070"), 6.0, 7.0, 1.6)
	var l := OmniLight3D.new(); l.light_color = Color("ffb45a"); l.light_energy = 0.0; l.omni_range = 6.0; l.omni_attenuation = 1.2; G.main.stage.add_child(l); l.global_position = p + Vector3(0, 0.3, 0); temp.append(l); l.create_tween().tween_property(l, "light_energy", 0.9, 2.0)

func _fx(n: String, p: Vector3) -> void:
	match n:
		"gold_leaves", "leaves_wound", "antler_fall": Vfx.leaves(p, "gold", 40, Vector3.UP, 1.5); Vfx.puff("motes", p, "gold", {more = 2.0})
		"gold_leaves_slow": for i in 6: Hazards.later(i * 0.5, func(): Vfx.leaves(p + Vector3(randf_range(-1, 1), 1.5, randf_range(-1, 1)), "gold", 12, Vector3.DOWN, 0.4))
		"soul_leaves": for i in 4: Hazards.later(i * 0.25, func(): Vfx.leaves(p, "gold", 16, Vector3.UP, 1.8); Vfx.puff("motes", p, "soul", {more = 2.0}))
		"steam": Vfx.puff("smoke", p, "phys", {k = 0.5, a = Color(1, 1, 1, 0.5), b = Color(0.9, 0.9, 0.9, 0.3)})
		"snow_start": G.atmos._drift("snow", 1.0)
		"ice_shatter": Vfx.ice(p, 3.0); G.cam.shake(0.5)
		"wheel_glow", "sun_flare", "dawn_light", "gold_flash_hill", "crown_release", "candles_pass":
			if n == "dawn_light": for q in Thing.list: if q.kind == "dawn_door": q.swing(3.2)
			Vfx.light(p, Color("ffd890"), 14.0, 16.0, 2.4); Vfx.puff("bigstar", p, "sun", {k = 2.4}); Vfx.puff("motes", p, "gold", {more = 3.0})
		"seasons_burst": for k in ["ice", "rot", "sun", "soul"]: Vfx.puff("motes", p, k, {more = 2.0}); Vfx.shock(p, 7.0, k)
		"scythe_appear": Vfx.pillar(p - Vector3(0, 1.2, 0), "soul", 9.0, 1.2, 1.4); Vfx.puff("motes", p, "soul", {more = 2.5}); Vfx.light(p, Color("ffcf80"), 8.0, 9.0, 1.2)
		"roots_open": G.cam.shake(0.5); Vfx.dust(p, 3.0); for t in Thing.list: if t.kind == "hollow_oak": t.open()
		"earth_burst": Vfx.dust(p, 2.0); Vfx.shock(p, 2.0); G.cam.shake(0.4)
		"dust": Vfx.dust(p, 1.4)
		"amber_shatter": Vfx.puff("shards", p, "amber", {k = 1.2, more = 2.0}); Vfx.leaves(p, "gold", 30); G.cam.shake(0.4); Vfx.light(p, Color("ffb040"), 9.0, 9.0, 0.6)
		_: Vfx.puff("motes", p, "gold")

# ------------------------------------------------------------------ the camera
func _head(who: String) -> Vector3:
	var a := _find(who); return _head_of(a) if a else frame.origin + Vector3(0, 1.5, 0)

func _shot(k: String, a: PackedStringArray) -> void:
	var w := _bring(a[0]) if a.size() else null; if w == null: return
	var h := _head(a[0]); var org := _where(w); var tall: float = w.tall; var big := clampf(tall / 1.8, 0.85, 2.4); var f: Vector3 = going[w].basis.z if going.has(w) else w.dir(); var mate := _facing(a[0]); if a.size() > 1 and not a[1].is_valid_float(): mate = _bring(a[1])
	var to := (_where(mate) - org) if mate and mate != w else f; to.y = 0.0; to = to.normalized() if to.length() > 0.1 else f; if f.dot(to) > 0.0: f = (f + to * 0.6).normalized()
	var side := 1.0 if hash(a[0]) % 2 else -1.0; if mate: var ax := frame.basis.x; side = 1.0 if ax.dot(f.cross(Vector3.UP)) > 0.0 else -1.0
	var lie: bool = w.body.cur == "lie" or h.y - org.y < 0.7 * big; if w.body.cur == "lie" and w.body.bones.has("head"): var z: Vector3 = (w.body.skel.global_basis * w.body.skel.get_bone_global_pose(w.body.bones.head).basis).z; z.y = 0.0; if z.length() > 0.2: f = z.normalized()
	var r := f.cross(Vector3.UP) * side; var s := {t = 0.0, len = 9.0, f0 = 30.0, f1 = 30.0}
	match k:
		"close": s.p0 = h + (f * 1.45 + r * 0.62) * big + Vector3(0, 0.03, 0); s.p1 = s.p0 - f * 0.10 * big; s.l0 = h + r * 0.10 * big; s.l1 = s.l0; s.f0 = 29.0; s.f1 = 28.0
		"push": s.p0 = h + (f * 2.5 + r * 0.8) * big + Vector3(0, 0.05, 0); s.p1 = h + (f * 1.15 + r * 0.38) * big; s.l0 = h - Vector3(0, 0.06, 0); s.l1 = h; s.f0 = 33.0; s.f1 = 28.0; s.len = 7.0
		"low": s.p0 = org + (f * 2.9 + r * 1.0) * big + Vector3(0, 0.45, 0); s.p1 = s.p0 - f * 0.3; s.l0 = h - Vector3(0, 0.25 * big, 0); s.l1 = h - Vector3(0, 0.18 * big, 0); s.f0 = 38.0; s.f1 = 36.0
		"wide": var d := float(a[1]) if a.size() > 1 and a[1].is_valid_float() else 5.0; d *= sqrt(big); s.p0 = org + (f * 0.82 + r * 0.62).normalized() * d + Vector3(0, 1.75 * sqrt(big), 0); s.p1 = s.p0 + r * -0.6 + f * -0.3; s.l0 = org + Vector3(0, tall * 0.55, 0); s.l1 = s.l0; s.f0 = 42.0; s.f1 = 40.0
		"two":
			var b := mate if mate else w; var mid := (h + _head_of(b)) * 0.5; var gap := maxf(org.distance_to(_where(b)), 0.8); var n := to.cross(Vector3.UP); if n.dot(frame.basis.z) < 0.0 and absf(n.dot(frame.basis.z)) > 0.2: n = -n
			var d := clampf(gap * 1.15 + 1.6, 2.6, 7.5); s.p0 = mid + n * d + to * 0.5 + Vector3(0, 0.05, 0); s.p1 = s.p0 - n * 0.35; s.l0 = mid - Vector3(0, 0.12, 0); s.l1 = s.l0; s.f0 = 36.0; s.f1 = 35.0
		"over":
			var b := mate if mate else w; var hb := _head_of(b); var d := hb - h; d.y = 0; d = d.normalized(); var q := d.cross(Vector3.UP) * side; s.p0 = h - d * 0.95 * big + q * 0.46 * big + Vector3(0, 0.12, 0); s.p1 = s.p0 + d * 0.06; s.l0 = hb - q * 0.05; s.l1 = s.l0; s.f0 = 34.0; s.f1 = 33.0
	if lie and k in ["close", "push"]: s.p0 = h + f * (1.15 if k == "close" else 1.9) + r * 0.22 + Vector3(0, 0.42 if k == "close" else 0.75, 0); s.p1 = h + f * 1.02 + r * 0.18 + Vector3(0, 0.36, 0); s.l0 = h; s.l1 = h
	s.dof = k in ["close", "push", "over"]
	_free(s, h, f, r, [w, mate] if k in ["over", "two"] and mate else [w])
	for q in ["p0", "p1"]: s[q] = _clear(s.l0, s[q])
	# Somebody who stands up or kneels down stays in the picture.
	if k != "two": s.who = mate if k == "over" and mate else w; s.hy = _head_of(s.who).y; s.rise = 0.0; s.lift = {"low": 0.25, "wide": 0.3, "over": 0.5}.get(k, 0.85)
	shot = s; _light_shot(s.who if s.has("who") else w); var past: bool = k == "over" and mate != null and mate != w; _bare(w if past or k in ["close", "push"] else null, ["great", "bow", "staff"] if past else ["bow"])
	if on_shot.is_valid(): on_shot.call(k + " " + " ".join(a))

## Nobody else may stand in the lens, or between the lens and whom we are looking at: the camera changes sides then, or comes closer.
func _crowded(p: Vector3, l: Vector3, but: Array) -> Actor:
	var d := Vector2(l.x - p.x, l.z - p.z)
	for a in acts.values():
		if not (a is Actor) or not is_instance_valid(a) or a in but or a.body == null or not a.body.visible: continue
		var o := _where(a); var top := o.y + 0.6 if a.body.cur.begins_with("lie") or a.body.cur.begins_with("propped") or a.body.cur == "sink" else _head_of(a).y + 0.2; var v := Vector2(o.x - p.x, o.z - p.z); var t := clampf(v.dot(d) / maxf(d.length_squared(), 0.0001), 0.0, 0.92); var y := lerpf(p.y, l.y, t)
		if (v - d * t).length() < 0.40 * clampf(a.tall / 1.8, 0.85, 2.4) and y < top and y > o.y - 0.1: return a
	return null

## The lens inside a tree, or a wall between it and what it looks at.
func _walled(p: Vector3, l: Vector3) -> bool:
	var sp: PhysicsDirectSpaceState3D = G.cam.get_world_3d().direct_space_state; var q := PhysicsShapeQueryParameters3D.new(); var b := SphereShape3D.new(); b.radius = 0.08; q.shape = b; q.transform.origin = p; q.collision_mask = 1 | 64
	if sp.intersect_shape(q, 1).size(): return true
	var r: Dictionary = sp.intersect_ray(PhysicsRayQueryParameters3D.create(p, l, 1 | 64)); return not r.is_empty() and r.position.distance_to(l) > 0.45

## Looks for a free place for the camera: as planned, seen from the other side, further round the person, and all of that again from nearer.
func _free(s: Dictionary, h: Vector3, f: Vector3, r: Vector3, but: Array) -> void:
	var bad := func(q: Dictionary) -> bool: return _crowded(q.p0, q.l0, but) != null or _crowded(q.p1, q.l1, but) != null or _walled(q.p0, q.l0) or _walled(q.p1, q.l1)
	if not bad.call(s): return
	for near in [1.0, 0.75, 0.55]:
		for way in [[1.0, 0.0], [-1.0, 0.0], [1.0, 0.45], [-1.0, 0.45], [1.0, 0.9], [-1.0, 0.9], [1.0, 1.4], [-1.0, 1.4]]:
			var q := {}
			for n in ["l0", "l1", "p0", "p1"]:
				var v: Vector3 = s[n] - h; var x := v.dot(r); var z := v.dot(f)
				if n[0] == "p": var d := Vector2(x, z).length(); var a: float = absf(atan2(x, z)) + way[1]; z = cos(a) * d; x = sin(a) * d * (1.0 if x >= 0.0 else -1.0)
				q[n] = h + r * x * way[0] + f * z + Vector3(0, v.y, 0)
			for i in 2: q["p%d" % i] = (q["l%d" % i] as Vector3).lerp(q["p%d" % i], near)
			if not bad.call(q): s.merge(q, true); return

# ------------------------------------------------------------------ film light
const LIT := 16                 # the visual layer of everybody who is being filmed: these lamps shine on people only
var key: OmniLight3D            # soft, from the sunny side, a little above the eyes
var rim: OmniLight3D            # a thin bright edge from behind
func _lamps() -> void:
	for n in ["key", "rim"]:
		var l := OmniLight3D.new(); l.light_cull_mask = LIT; l.shadow_enabled = false; l.light_volumetric_fog_energy = 0.0; l.light_indirect_energy = 0.0; l.light_bake_mode = Light3D.BAKE_DISABLED; l.omni_attenuation = 0.8; l.visible = false; add_child(l); set(n, l)
func _light_shot(w: Actor) -> void:
	if key == null: _lamps()
	shot.erase("lit"); if w == null or w.body == null: return
	for v in w.body.find_children("*", "VisualInstance3D", true, false): (v as VisualInstance3D).layers |= LIT
	var h := _head_of(w); var c: Vector3 = shot.p0 - h; var d := c.length(); c.y = 0.0; c = c.normalized() if c.length() > 0.05 else Vector3.BACK
	var r := c.cross(Vector3.UP); if G.atmos.sun.global_basis.z.dot(r) < 0.0: r = -r
	var big := clampf(w.tall / 1.8, 0.85, 2.4); shot.lit = w; shot.lamp = smoothstep(8.5, 3.4, d); shot.key = (c * 1.2 + r * 1.1 + Vector3(0, 0.55, 0)) * big; shot.rim = (c * -1.05 - r * 0.8 + Vector3(0, 0.7, 0)) * big; shot.reach = 3.6 * big
	var lit := 0.0   # a fire or a window that already lights the face leaves less for the lamps to do
	for o: OmniLight3D in G.main.find_children("*", "OmniLight3D", true, false):
		if o == key or o == rim or not o.is_visible_in_tree(): continue
		var q := o.global_position.distance_to(h) / o.omni_range; if q < 1.0: lit += o.light_energy * pow(1.0 - pow(q, 4.0), 2.0) * pow(maxf(q * o.omni_range, 0.3), -o.omni_attenuation) * (0.30 + 0.70 * maxf(0.0, h.direction_to(o.global_position).dot(c)))   # one that burns beside or behind them leaves the near side dark
	var sd := G.atmos.sun.global_basis.z; var face := smoothstep(-0.25, 0.65, sd.dot((c + Vector3(0, 0.25, 0)).normalized())) * float(G.atmos.now.get("sune", 1.0)) if G.atmos.sun.visible else 0.0
	if face > 0.05 and not G.cam.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(h + sd * 0.4, h + sd * 40.0, 64)): lit += 0.4 * face
	shot.edge = shot.lamp / (1.0 + 0.6 * lit); shot.lamp /= 1.0 + 2.0 * lit
## Whoever stands nearest to where the lens is looking.
func _subject(l: Vector3) -> Actor:
	var best: Actor = null; var bd := 1.3
	for a in Array(acts.values()) + [G.hero, G.wren]:
		if a is Actor and is_instance_valid(a) and a.body and a.visible: var d := _head_of(a).distance_to(l); if d < bd: bd = d; best = a
	return best
func _lamp_step() -> void:
	if key == null: return
	var go: bool = on and shot.has("lit") and is_instance_valid(shot.lit) and shot.lamp > 0.02 and not shot.lit.is_queued_for_deletion(); key.visible = go; rim.visible = go; if not go: return
	var h := _head_of(shot.lit); var m: Dictionary = G.atmos.now; var sun := Color(m.sunc); var e: float = shot.lamp * float(m.get("fill", 1.0)) / clampf(m.expo, 0.7, 1.4)
	key.global_position = h + shot.key; key.omni_range = shot.reach; key.light_color = Color("fff0dc").lerp(sun, 0.30); key.light_energy = 0.95 * e; key.light_specular = 0.6
	rim.global_position = h + shot.rim; rim.omni_range = shot.reach; rim.light_color = Color(m.lit).lerp(sun, 0.5).lerp(Color.WHITE, 0.25); rim.light_energy = 1.5 * shot.edge / clampf(m.expo, 0.7, 1.4); rim.light_specular = 1.0

func _head_of(a: Actor) -> Vector3: return a.head() + _where(a) - a.global_position - Vector3(0, 0.10, 0)

## Keep the lens out of walls and the ground.
func _clear(from: Vector3, p: Vector3) -> Vector3:
	var q := PhysicsRayQueryParameters3D.create(from, p, 64); var r := G.cam.get_world_3d().direct_space_state.intersect_ray(q) as Dictionary; if r: p = from.lerp(r.position, 0.88)
	p.y = maxf(p.y, G.main.floor_at(p + Vector3(0, 0.6, 0)) + 0.22); return p

## Conversations frame themselves.
func _auto_shot(who: String, wait := false) -> void:
	if kind != "talk" and not wait: return
	var o := "hollis" if who != "hollis" else ""; if o == "": for k in acts: if k != "hollis" and (k != "wren" or acts.size() == 2): o = k
	if not acts.has(who) and who != "hollis" and not (talk_to and who != "wren"): return
	if o == "" or not acts.has(o) and _find(o) == null: _shot("close", PackedStringArray([who])); return
	_shot("over" if beat % 3 != 2 or wait else "close", PackedStringArray([o, who] if beat % 3 != 2 or wait else [who]))

func _process(dt0: float) -> void:
	if Snd.mouth and Snd.mouth.stream_paused != still(): Snd.mouth.stream_paused = still()
	if still(): return
	var dt := dt0 / maxf(Engine.time_scale, 0.01); _lips(dt); _barks(dt); if not on: return
	if kind != "talk" or true:
		if Keys.tap("jump") or Keys.tap("use") or Keys.tap("attack1"): if line_t > 0.25: hurry = true
		var esc := Keys.down("pause"); if esc_was and not esc and hold_skip < 0.35 and not skip: esc_was = false; halt(); return   # a tap stops the scene, holding skips it
		esc_was = esc; hold_skip = hold_skip + dt if esc or Input.is_key_pressed(KEY_TAB) else 0.0; if hold_skip > 0.7 and not skip: skip = true; Snd.hush_voice()
		if G.ui: G.ui.skip_ring(hold_skip / 0.7)
	line_t += dt; _lamp_step(); if shot.is_empty() or not G.cam or not G.cam.scene: return
	shot.t += dt; var u := smoothstep(0.0, 1.0, clampf(shot.t / shot.len, 0.0, 1.0)); var p: Vector3 = shot.p0.lerp(shot.p1, u); var l: Vector3 = shot.l0.lerp(shot.l1, u); if p.distance_to(l) < 0.05: return
	if shot.has("who") and is_instance_valid(shot.who):
		var d: float = _head_of(shot.who).y - shot.hy; d -= clampf(d, -0.06, 0.06); shot.rise = lerpf(shot.rise, d, 1.0 - exp(-dt * 3.2)); l.y += shot.rise; p.y += shot.rise * shot.lift
	var b := Vector3(sin(shot.t * 0.7) * 0.006, sin(shot.t * 0.9 + 1.0) * 0.005, 0.0); G.cam.global_transform = Transform3D(Basis.looking_at(l - p, Vector3.UP), p + b); G.cam.fov = lerpf(shot.f0, shot.f1, u); G.cam._shake_only(); G.cam.focus(p.distance_to(l) if shot.get("dof", false) else 0.0, 0.9)
