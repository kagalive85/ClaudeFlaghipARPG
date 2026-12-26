class_name Arena
extends Node
## The Toll Ring: waves of foes to a bell, omens that change the rules, prizes that grow.

## name, what it does, effect, sign
const OMEN := {
	"hare": ["The Hare", "Everything moves a fifth faster. So do you.", {"rate": 1.2}, "swift"],
	"glass": ["The Glass", "All harm is doubled, given and taken.", {"dmg": 2.0, "take": 2.0}, "glass"],
	"drought": ["The Drought", "Breath returns at half speed. Abilities hit half again as hard.", {"breath": 0.5, "ab": 1.5}, "breath"],
	"embers": ["The Ember", "The fallen burst into flame.", {"burst": "fire"}, "burn"],
	"frost": ["The Rime", "The fallen freeze the ground beneath them.", {"burst": "ice"}, "chill"],
	"crown": ["The Crown", "One foe in each wave is gilded, and carries more.", {"elite": 1}, "crown"],
	"thirst": ["The Thirst", "No draughts. Every kill mends you a little.", {"dry": 1, "mend": 0.05}, "heal"],
	"crowd": ["The Crowd", "Two more foes to a wave. Half again the pay.", {"more": 2, "pay": 1.5}, "people"],
	"bell": ["The Bell", "Toll fills twice as fast.", {"toll": 2.0}, "reap"],
	"moth": ["The Moth", "Only what stands near your lantern can be hurt. It is closer than you think.", {"near": 8.0}, "lantern"]}
const SETS := [["huskling", "huskling", "hound"], ["duellist", "duellist", "gilded_archer"], ["hound", "hound", "rootboar"], ["sentinel", "duellist", "enchanter"], ["linger", "linger_f", "linger_soldier", "linger_archer"], ["courtier", "courtess", "courtier"], ["frost_hound", "frost_hound", "wraith"], ["sporeling", "sporeling", "loomspider"], ["mawflower", "loomspider", "sporeling", "sporeling"], ["legionary", "legionary", "acolyte"], ["glass_scarab", "glass_scarab", "glass_scarab", "cairn_golem"], ["duellist", "sentinel", "enchanter", "gilded_archer"], ["troll", "frost_hound", "frost_hound"], ["rot_brute", "shaman", "huskling", "huskling"], ["wraith", "wraith", "unsent", "unsent"]]
static var now: Arena = null

var wave := 1
var on := {}
var foes := []
var pot_ := 0
var home := Vector3.ZERO
var t := 0.0
var busy := false

static func start(at: int) -> void:
	if now and is_instance_valid(now): return
	else: now = Arena.new(); now.wave = at; G.main.stage.add_child(now)
static func has(k: String, def_ = null): return now.on.get(k, def_) if now and is_instance_valid(now) else def_

func _ready() -> void:
	var m := G.region.mark("toll_ring"); home = m.origin; G.hold("toll"); await G.ui.black(1.0, 0.5); G.main.put_hero(m); if G.main.with_wren(): G.wren.global_position = home + m.basis.z * -3.0; G.wren.reset_physics_interpolation()
	G.main.war = true; G.let_go("toll"); await G.ui.black(0.0, 0.6); G.dir.bark("toll.start"); await get_tree().create_timer(2.0, false).timeout; _wave()

func _wave() -> void:
	busy = true; Snd.ui("bell_wrong" if wave % 5 else "toll_full"); G.ui.banner("Bell %d" % wave, "of fifteen" if wave <= 15 else "and on"); Snd.music("boss_beast" if wave % 5 == 0 else "arena", 1.0); await get_tree().create_timer(1.6, false).timeout
	var L: Array = SETS[(wave - 1) % SETS.size()].duplicate(); for i in int(on.get("more", 0)) + (wave - 1) / 6: L.append(L[i % L.size()])
	if wave % 5 == 0: L = [{5: "old_gnarl", 10: "old_rime", 0: "firstborn"}[wave % 15] if wave < 30 else ["glass_colossus", "firstborn", "old_rime"][wave / 5 % 3]]
	var lv: int = maxi(1, G.s.lvl - 2 + wave / 3); var i := 0; foes = []
	for id in L:
		if not Bestiary.D.has(id): continue
		var a := i * TAU / L.size() + randf() * 0.4; var p := home + Vector3(sin(a), 0, cos(a)) * randf_range(8.0, 11.0); p.y = G.main.floor_at(p + Vector3(0, 2.5, 0)); var f := Foe.spawn(id, p + Vector3(0, 0.05, 0), lv, {awake = true, arena = true, elite = i == 0 and on.has("elite") or randf() < 0.02 * wave, yaw = atan2(home.x - p.x, home.z - p.z)}); f.set_meta("noloot", 1); Vfx.appear(f.body, 0.8); Vfx.dust(p, 1.4); foes.append(f); i += 1; await get_tree().create_timer(0.14, false).timeout
	busy = false; if L.size() == 1 and foes.size(): G.main.boss_start(foes[0])

func fell(f: Foe) -> void:
	var b: String = on.get("burst", ""); if b != "": _pop(f.global_position, b)
	if on.has("mend"): G.hero.heal(G.hero.max_hp * float(on.mend))

## The fallen go off a moment after they drop, and it hurts whoever is standing there.
func _pop(p: Vector3, kind: String) -> void: Hazards.slam(p, 3.0, 0.8, 11.0 * Items.power(G.s.lvl) * 0.5, kind, null)

func _process(_dt: float) -> void:
	if on.has("rate"): G.s.buffs.swift = 3.0
	if busy or G.hero == null or G.dir.on: return
	if G.hero.dead: _end(false); return
	var h: Vector3 = G.hero.global_position; if Vector2(h.x - home.x, h.z - home.z).length() > 34.0: _end(false); return
	foes = foes.filter(func(f): return is_instance_valid(f) and f.alive()); if foes.size(): return
	busy = true; pot_ += int((18.0 + 9.0 * wave) * (1.0 + 0.1 * G.s.lvl) * float(on.get("pay", 1.0))); Snd.ui("cleared"); if G.main.boss_foe: G.main.boss_over()
	G.s.arena.best = maxi(int(G.s.arena.get("best", 0)), wave); G.dir.bark("toll.wave", 20.0); G.hero.heal(G.hero.max_hp * 0.15)
	if wave % 5 == 0: Drop.item(home, Items.roll(G.s.lvl + 1, {rarity = "storied" if wave % 15 == 0 else "rare", luck = wave * 0.1})); Drop.gem(home, Items.gem_drop(G.s.lvl + 4))
	if wave == 15: G.toast("Fifteen bells. The whole toll.", "good"); if not G.done("toll_prize"): G.mark("toll_prize"); G.main.give("ferrymans_due")
	_next()

func _next() -> void:
	await get_tree().create_timer(2.2, false).timeout; if not is_inside_tree(): return
	if wave % 3 == 0:
		var K := OMEN.keys(); K.shuffle(); K = K.slice(0, 3); G.hold("omen"); Engine.time_scale = 1.0; var pick := [-1]; G.ui.painting(""); G.ui.banner("Choose an omen", "it stays until the end"); G.ui.choices(K.map(func(k): return "%s. %s" % [OMEN[k][0], OMEN[k][1]]) + ["Enough. Take the winnings and go."], func(i): pick[0] = i); if G.bot: pick[0] = 0
		while pick[0] < 0: await get_tree().process_frame
		G.ui.choices([], Callable()); G.let_go("omen"); Keys.clear(); if pick[0] >= 3: _end(true); return
		for k in OMEN[K[pick[0]]][2]: on[k] = float(on.get(k, 1.0)) * OMEN[K[pick[0]]][2][k] if k in ["dmg", "take", "rate", "ab", "toll", "pay", "breath"] else OMEN[K[pick[0]]][2][k]
		Actor.rate = float(on.get("rate", 1.0))
	wave += 1; _wave()

func _end(_won: bool) -> void:
	set_process(false); Actor.rate = 1.0; for f in foes: if is_instance_valid(f): Vfx.dissolve(f.body, "leaf", 0.6); f.hold_ai = true; f.scene_only = true; get_tree().create_timer(0.7).timeout.connect(f.queue_free)
	if G.main.boss_foe: G.main.boss_over()
	G.main.war = false; if pot_ > 0: G.main.give_pennies(pot_); G.toast("%d pennies for %d bells" % [pot_, wave - 1 if foes.size() else wave], "good")
	G.dir.bark("toll.end"); Snd.music(G.main.tune_for(), 3.0); G.save(); now = null; queue_free()
