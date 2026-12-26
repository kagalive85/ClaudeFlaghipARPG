class_name G
## The one place that knows what has happened: progress, settings, and links to the live hero, region and screen.

class Bus:
	extends RefCounted
	signal toast(text: String, kind: String)
	signal loot(item: Dictionary)
	signal quest(id: String)
	signal stats
	signal level(n: int)
	signal lesson(id: String)
	signal place(name: String, sub: String)
	signal hurt(who, hit: Dictionary)
	signal died(who)
	signal flag(name: String)

static var bus := Bus.new()
static var hero = null        # Hero
static var wren = null        # Wren
static var region: Region = null
static var atmos: Atmos = null
static var cam = null         # Cam
static var ui = null          # Ui
static var main = null        # Main
static var dir = null         # Director
static var s := {}            # everything that is saved
static var opt := {}          # settings
static var busy := 0          # above zero while a scene or menu holds the world
static var holds := {}        # who is holding it
static func hold(k: String) -> void: busy += 1; holds[k] = int(holds.get(k, 0)) + 1
static func let_go(k: String) -> void:
	busy = maxi(0, busy - 1); holds[k] = int(holds.get(k, 0)) - 1; if holds[k] <= 0: holds.erase(k)
static var bot := false       # automatic playthrough
static var bot_pick := Callable()

const DIFF := {"storybook": {name = "Storybook", dmg = 0.45, hp = 0.75, token = 1, note = "Follow the tale. Foes are gentle."}, "wayfarer": {name = "Wayfarer", dmg = 1.0, hp = 1.0, token = 2, note = "The way it is meant to be walked."}, "harrowed": {name = "Harrowed", dmg = 1.5, hp = 1.3, token = 3, note = "Foes hit hard and press together."}, "unburied": {name = "Unburied", dmg = 2.2, hp = 1.65, token = 4, note = "For those who have done this before, and did not learn."}}
const OPT := {"quality": 3, "scale": 0.0, "fps": 60, "vsync": true, "full": 1, "vol_master": 0.9, "vol_music": 0.75, "vol_sfx": 0.9, "vol_voice": 1.0, "vol_amb": 0.8, "mouse": 1.0, "inv_y": false, "shake": 1.0, "rumble": 1.0, "hitstop": 1.0, "sub": true, "sub_size": 1, "numbers": true, "filter": 0, "bright": 1.0, "paint": 1.0, "fov": 62.0, "hold_sprint": true, "keys": {}, "picked": false, "away": true}

static func fresh(diff := "wayfarer") -> void:
	s = {ver = 1, diff = diff, ng = 0, time = 0.0, lvl = 1, xp = 0, points = 0, trade_pts = 0, ranks = {}, trades = {smith = 0, still = 0, gem = 0, grave = 0, words = 0}, calling = "", callings = [], hp = -1.0, breath = -1.0, toll = 0.0, pennies = 0,
		bag = [], worn = {}, stash = [], mats = {}, herbs = {}, potions = {heal = 3, breath = 1}, gems = {}, known = ["heal", "breath"], slots = ["", "", "", ""], ab = [], quests = {}, flags = {}, hours = [], rites = {}, fires = [], region = "amberwold", at = [], way = [], done = {}, seen = {}, lore = [], stones = [], lessons = [], sanct = {}, trophies = [], arena = {best = 0}, letters = [], places = [], epitaph = [], stat = {kills = 0, parries = 0, deaths = 0, dug = 0, steps = 0.0, best = 0, hens = 0, crows = 0}, uid = 1, buffs = {}, scythe = false, tracked = "", ending = 0}

static func q(id: String) -> int: return int(s.quests.get(id, 0))
static func quest(id: String, n: int) -> void:
	if q(id) >= n: return
	s.quests[id] = n; bus.quest.emit(id)
static func flag(f: String): return s.flags.get(f, 0)
static func set_flag(f: String, v = 1) -> void: s.flags[f] = v; bus.flag.emit(f)
static func toast(t: String, kind := "info") -> void: bus.toast.emit(t, kind)
static func done(k: String) -> bool: return s.done.has(k)
static func mark(k: String) -> void: s.done[k] = 1
static func diff() -> Dictionary: return DIFF.get(s.get("diff", "wayfarer"), DIFF.wayfarer)
static func hours() -> int: return s.hours.size()

## Conditions as the script writes them: "quest:first_funeral>=3 & !flag:met_pell", "hours==1".
static func test(c: String) -> bool:
	for p in c.split("&"):
		p = p.strip_edges(); if p == "": continue
		var neg := p.begins_with("!"); if neg: p = p.substr(1)
		var op := ""; for o in [">=", "<=", "==", "!=", ">", "<"]: if p.contains(o): op = o; break
		var l := p; var r := 1.0; if op != "": l = p.split(op)[0].strip_edges(); r = float(p.split(op)[1])
		var v := 0.0; var k := l.get_slice(":", 0); var n := l.get_slice(":", 1) if l.contains(":") else ""
		match k:
			"quest", "q": v = q(n)
			"flag": var f = flag(n); v = float(f) if f is int or f is float or f is bool else 1.0
			"hours": v = hours()
			"fires": v = s.fires.size()
			"rites": v = s.rites.size()
			"sanct": v = float(s.sanct.get(n, 0))
			"item": v = float(s.flags.get("item_" + n, 0))
			"rite": v = float(s.rites.has(n))
			"region": v = float(s.region == n)
			"hour": v = float(n in s.hours)
			"level": v = s.lvl
			"letters": v = s.letters.size()
			"stones": v = s.stones.size()
			"carved": v = s.epitaph.size()
			"told": v = float(s.seen.has("node:" + n))
			"ended": v = float(int(s.ending) & (1 << int(n)) != 0)
			_: v = float(flag(k))
		var ok := v >= r
		match op:
			"==": ok = v == r
			"<=": ok = v <= r
			"!=": ok = v != r
			">": ok = v > r
			"<": ok = v < r
		if ok == neg: return false
	return true

# ------------------------------------------------------------------ files
static func file(i) -> String: return "user://save_%s.dat" % str(i)
static func save(i = "auto") -> bool:
	if hero: s.at = [hero.global_position.x, hero.global_position.y, hero.global_position.z, hero.facing]; s.hp = hero.hp; s.breath = hero.breath; s.toll = hero.toll
	var f := FileAccess.open_compressed(file(i), FileAccess.WRITE, FileAccess.COMPRESSION_ZSTD); if f == null: return false
	f.store_var({head = head(), s = s}); f.close(); return true
static func head() -> Dictionary: return {lvl = s.lvl, region = s.region, time = s.time, hours = s.hours.size(), diff = s.diff, when = Time.get_datetime_string_from_system(false, true), ng = s.ng}
static func peek(i) -> Dictionary:
	if not FileAccess.file_exists(file(i)): return {}
	var f := FileAccess.open_compressed(file(i), FileAccess.READ, FileAccess.COMPRESSION_ZSTD); if f == null: return {}
	var d = f.get_var(); return d if d is Dictionary and d.has("s") else {}
static func restore(i) -> bool:
	var d := peek(i); if d.is_empty(): return false
	fresh(); for k in d.s: s[k] = d.s[k]
	return true
static func newest() -> String:
	var best := ""; var t := 0
	for i in ["auto", "1", "2", "3", "4", "5", "6"]: if FileAccess.file_exists(file(i)) and FileAccess.get_modified_time(file(i)) >= t: t = FileAccess.get_modified_time(file(i)); best = i
	return best
static func load_opt() -> void:
	opt = OPT.duplicate(true); var c := ConfigFile.new(); if c.load("user://settings.cfg") == OK: for k in OPT: opt[k] = c.get_value("opt", k, OPT[k])
	opt.full = clampi(int(opt.full), 0, 2)   # 0 a window, 1 full screen, 2 borderless
	Keys.setup(opt.keys)
static func save_opt() -> void: opt.keys = Keys.bind.duplicate(); var c := ConfigFile.new(); for k in opt: c.set_value("opt", k, opt[k]); c.save("user://settings.cfg")
