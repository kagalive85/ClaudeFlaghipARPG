class_name Snd
## Every sound: effects in the world, the interface, layered music, ambience and voices. Quiet when a sound is missing.

const BUSES := ["Music", "Sfx", "Voice", "Amb", "Ui"]
static var host: Node
static var bank := {}          # name -> {f: [paths], v: volume, p: pitch, far, n: how many at once}
static var tunes := {}         # name -> {f: path, v, fight: path}
static var cache := {}
static var pool: Array[AudioStreamPlayer3D] = []
static var flat: Array[AudioStreamPlayer] = []
static var last := {}          # name -> msec it last played, so crowds do not machine-gun
static var lost := {}
static var decks := []         # two music decks
static var deck := 0
static var tune := ""
static var amb_p: Array[AudioStreamPlayer] = []
static var amb_now := ""
static var amb_i := 0
static var mouth: AudioStreamPlayer
static var duck := 0.0
static var low := 0.0
static var low_to := 0.0
static var quiet := 1.0
static var quiet_to := 1.0

static func setup(n: Node) -> void:
	host = n
	for b in BUSES:
		if AudioServer.get_bus_index(b) >= 0: continue
		AudioServer.add_bus(); var i := AudioServer.bus_count - 1; AudioServer.set_bus_name(i, b); AudioServer.set_bus_send(i, "Master")
	if AudioServer.get_bus_effect_count(0) == 0:
		var lim := AudioEffectHardLimiter.new(); lim.ceiling_db = -0.8; AudioServer.add_bus_effect(0, lim)
		var m := AudioServer.get_bus_index("Music"); var f := AudioEffectLowPassFilter.new(); f.cutoff_hz = 20500.0; AudioServer.add_bus_effect(m, f)
		var s := AudioServer.get_bus_index("Sfx"); var g := AudioEffectLowPassFilter.new(); g.cutoff_hz = 20500.0; AudioServer.add_bus_effect(s, g); var r := AudioEffectReverb.new(); r.room_size = 0.55; r.damping = 0.6; r.wet = 0.06; r.dry = 1.0; r.hipass = 0.2; AudioServer.add_bus_effect(s, r)
		var v := AudioServer.get_bus_index("Voice"); var c := AudioEffectCompressor.new(); c.threshold = -16.0; c.ratio = 3.0; c.gain = 2.5; AudioServer.add_bus_effect(v, c); var q := AudioEffectReverb.new(); q.room_size = 0.4; q.damping = 0.7; q.wet = 0.0; q.dry = 1.0; AudioServer.add_bus_effect(v, q)
	if FileAccess.file_exists("res://data/sounds.json"): var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/sounds.json")); bank = j.get("sfx", {}); tunes = j.get("music", {})
	for i in 44: var p := AudioStreamPlayer3D.new(); p.bus = "Sfx"; p.unit_size = 7.0; p.max_distance = 70.0; p.attenuation_filter_cutoff_hz = 9000.0; p.attenuation_filter_db = -14.0; p.panning_strength = 0.8; p.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; n.add_child(p); pool.append(p)
	for i in 12: var p := AudioStreamPlayer.new(); p.bus = "Ui"; n.add_child(p); flat.append(p)
	for i in 2:
		var d := {main = AudioStreamPlayer.new(), fight = AudioStreamPlayer.new(), vol = 0.0, to = 0.0, rate = 0.5, hot = 0.0, name = ""}; decks.append(d)
		for k in ["main", "fight"]: d[k].bus = "Music"; n.add_child(d[k])
	for i in 2: var a := AudioStreamPlayer.new(); a.bus = "Amb"; a.volume_db = -60.0; n.add_child(a); amb_p.append(a)
	mouth = AudioStreamPlayer.new(); mouth.bus = "Voice"; n.add_child(mouth); levels()

static func levels() -> void:
	for q in [["Master", "vol_master"], ["Music", "vol_music"], ["Sfx", "vol_sfx"], ["Ui", "vol_sfx"], ["Voice", "vol_voice"], ["Amb", "vol_amb"]]:
		var v: float = G.opt.get(q[1], 1.0); var i := AudioServer.get_bus_index(q[0]); if i >= 0: AudioServer.set_bus_volume_db(i, linear_to_db(maxf(v * v, 0.0001))); AudioServer.set_bus_mute(i, v <= 0.001)

## How the place echoes: 0 open air, 1 a great hall.
static func room(k: float) -> void:
	var s := AudioServer.get_bus_index("Sfx"); if s < 0 or AudioServer.get_bus_effect_count(s) < 2: return
	var r: AudioEffectReverb = AudioServer.get_bus_effect(s, 1); r.wet = lerpf(0.04, 0.32, k); r.room_size = lerpf(0.45, 0.92, k); var q: AudioEffectReverb = AudioServer.get_bus_effect(AudioServer.get_bus_index("Voice"), 1); q.wet = 0.14 * k; q.room_size = lerpf(0.4, 0.8, k)

static func stream(p: String) -> AudioStream:
	if not cache.has(p): cache[p] = load(p) if ResourceLoader.exists(p) else null
	return cache[p]

static func pick(n: String) -> AudioStream:
	var b = bank.get(n); if b == null: lost[n] = 1; return null
	var f: Array = b.f; var i := randi() % f.size(); if f.size() > 2 and b.get("_l", -1) == i: i = (i + 1) % f.size()
	b["_l"] = i; return stream("res://assets/audio/sfx/" + f[i])

static func at(n: String, p: Vector3, vol := 0.0, vary := 0.06) -> AudioStreamPlayer3D:
	if host == null or not host.is_inside_tree(): return null
	var now := Time.get_ticks_msec(); if now - last.get(n, -1000) < 35: return null
	var c := host.get_viewport().get_camera_3d(); if c and c.global_position.distance_squared_to(p) > 4900.0: return null
	var s := pick(n); if s == null: return null
	last[n] = now; var b: Dictionary = bank[n]; var best: AudioStreamPlayer3D = null; var far := -1.0
	for q in pool:
		if not q.playing: best = q; break
		var left := q.get_playback_position(); if left > far and not q.has_meta("keep"): far = left; best = q
	if best == null: return null
	best.stream = s; best.global_position = p; best.volume_db = vol + b.get("v", 0.0); best.pitch_scale = b.get("p", 1.0) * randf_range(1.0 - vary, 1.0 + vary); best.unit_size = b.get("u", 7.0); best.play(); return best

static func ui(n: String, vol := 0.0, vary := 0.02) -> void:
	if host == null: return
	var s := pick(n); if s == null: return
	for q in flat: if not q.playing: q.stream = s; q.volume_db = vol + bank[n].get("v", 0.0); q.pitch_scale = bank[n].get("p", 1.0) * randf_range(1.0 - vary, 1.0 + vary); q.play(); return

## A sound that stays with a node: fires, wheels, water.
static func loop(n: String, on: Node3D, vol := 0.0, reach := 22.0) -> AudioStreamPlayer3D:
	var s := pick(n); if s == null: return null
	var p := AudioStreamPlayer3D.new(); p.stream = s; p.bus = "Amb"; p.volume_db = vol + bank[n].get("v", 0.0); p.max_distance = reach; p.unit_size = reach * 0.18; on.add_child(p); p.play(randf() * maxf(s.get_length() - 0.1, 0.0)); return p

# ------------------------------------------------------------------ music
static func music(n: String, fade := 2.5) -> void:
	if n == tune or host == null: return
	tune = n; var a: Dictionary = decks[deck] if decks.size() else {}
	if a: a.to = 0.0; a.rate = 1.0 / maxf(fade, 0.05)
	if n == "" or n == "none" or not tunes.has(n): return
	deck = 1 - deck; var d: Dictionary = decks[deck]; var t: Dictionary = tunes[n]; d.name = n; d.to = 1.0; d.rate = 1.0 / maxf(fade * 0.7, 0.05); d.vol = 0.0; d.main.stream = stream("res://assets/audio/music/" + t.f); d.fight.stop(); d.main.volume_db = -60.0; if d.main.stream: d.main.play(t.get("from", 0.0))
	if t.has("fight"): d.fight.stream = stream("res://assets/audio/music/" + t.fight); d.fight.volume_db = -60.0; if d.fight.stream: d.fight.play()
static func amb(n: String, _fade := 3.0) -> void:
	if n == amb_now or amb_p.is_empty(): return
	amb_now = n; amb_i = 1 - amb_i; var p := amb_p[amb_i]; if n == "" or not bank.has(n): p.stop(); return
	p.stream = pick(n); p.volume_db = -60.0; if p.stream: p.play(randf() * maxf(p.stream.get_length() - 1.0, 0.0))

static func hush(k: float) -> void: quiet_to = k       # scenes lower the music without stopping it

static func tick(dt: float) -> void:
	if host == null: return
	var hot := 1.0 if G.hero and is_instance_valid(G.hero) and Foe.attackers_near() else 0.0; duck = move_toward(duck, 1.0 if mouth.playing else 0.0, dt * 3.0); quiet = move_toward(quiet, quiet_to, dt * 0.8)
	for d in decks:
		d.vol = move_toward(d.vol, d.to, dt * d.rate); d.hot = move_toward(d.hot, hot, dt * (0.9 if hot > 0.0 else 0.25)); var t: Dictionary = tunes.get(d.name, {}); var base: float = t.get("v", 0.0); var k: float = d.vol * (1.0 - 0.45 * duck) * quiet; var two: bool = t.has("fight")
		d.main.volume_db = linear_to_db(maxf(k * (1.0 - (d.hot * 0.85 if two else 0.0)), 0.0008)) + base; if two: d.fight.volume_db = linear_to_db(maxf(k * d.hot, 0.0008)) + t.get("fv", base)
		if d.vol <= 0.001 and d.to <= 0.0:
			if d.main.playing: d.main.stop(); d.fight.stop()
		elif d.to > 0.0 and d.main.stream and not d.main.playing and not t.get("once", false): d.main.play()
		if two and d.to > 0.0 and d.fight.stream and not d.fight.playing: d.fight.play()
	for i in amb_p.size(): var p := amb_p[i]; var on := i == amb_i and amb_now != ""; var v: float = bank.get(amb_now, {}).get("v", 0.0) if on else -60.0; p.volume_db = move_toward(p.volume_db, v, dt * (30.0 if on else 14.0)); if not on and p.volume_db <= -55.0 and p.playing: p.stop()
	if absf(low - low_to) > 0.002:
		low = move_toward(low, low_to, dt * 2.5); for b in ["Music", "Sfx"]: var i := AudioServer.get_bus_index(b); (AudioServer.get_bus_effect(i, 0) as AudioEffectLowPassFilter).cutoff_hz = lerpf(20500.0, 900.0, sqrt(low))
static func reap(on: bool) -> void: low_to = 0.72 if on else 0.0
static func muffle(k: float) -> void: low_to = k

# ------------------------------------------------------------------ voices
static func voice_path(who: String, id: String) -> String: return "res://assets/voice/%s/%s.ogg" % [who, id]
static func say(who: String, id: String) -> float:
	hush_voice(); var p := voice_path(who, id); if not ResourceLoader.exists(p): return 0.0
	mouth.stream = load(p); mouth.play(); return mouth.stream.get_length()
static func hush_voice() -> void: if mouth and mouth.playing: mouth.stop()
static func said() -> float: return mouth.get_playback_position() if mouth and mouth.playing else -1.0
