class_name Quests
extends Node
## What is asked of the hero, what moves each story on, who stands where, and what they say next.

const BOOK := {
	"prologue": {name = "The Last Gravedigger", main = true, steps = {1: ["Finish digging the year's grave", "t:first_grave"], 2: ["See what Pell wants, by the lychgate", "n:pell"], 3: ["Mother Tansy is asking for you in Harrowdene", "m:tansy_bed"], 4: ["Clear the husklings out of the turnip field", "m:turnip_field"], 5: ["Something is wrong at Ashgrove. Go home", "m:ashgrove_plot"], 6: ["Walk to the end of the jetty", "m:shore_jetty"], 7: ["Choose a weapon", "m:shore_stands"], 8: ["Hold off the Unsent", "m:shore_stands"], 9: ["Go back through the door", "m:shore_door"]}, note = "A burial ground, a spade, and three hundred and eleven years with nobody to bury."},
	"first_funeral": {name = "The First Funeral", main = true, steps = {1: ["Tell Mother Tansy you are back", "m:tansy_bed"], 2: ["Break the three Gilded wards in Harrowdene", "k:ward"], 3: ["Light the three lantern-shrines", "k:shrine"], 5: ["Enter the Hollow Oak and find Hern", "t:oak_door"], 6: ["Go back to Mother Tansy", "m:tansy_bed"], 7: ["Carry her to Ashgrove", "m:ashgrove_plot"]}, note = "Mother Tansy has asked for a funeral. To give her one, somebody has to let autumn end."},
	"the_patient_king": {name = "The Patient King", main = true, steps = {1: ["Take the north road to the Waiting", "t:gate_waiting"], 2: ["Collect three seals: the Marshal's, the Cupbearer's, the Chamberlain's", "k:seal"], 4: ["Enter the Long Gallery", "t:gallery_door"], 5: ["Reach the end of the Long Gallery", ""]}, note = "Winter's king has sat at a sickbed for three centuries, too courteous to leave."},
	"mother_of_may": {name = "Mother of May", main = true, steps = {1: ["Take the east road to the Overbloom", "t:gate_overbloom"], 2: ["Cut down the three Heartblooms", "k:heartbloom"], 4: ["Enter the Cradle", "t:cradle_door"], 5: ["Find Maelis", ""]}, note = "Spring does not know how to stop. She is begging somebody to teach her."},
	"the_noon_prince": {name = "The Noon Prince", main = true, steps = {1: ["Take the south road to the Glassnoon", "t:gate_glassnoon"], 2: ["End the Endless Battle: find the well, or fell both champions", "m:dry_well"], 3: ["Enter the Hall of Mirrors", "t:mirror_door"], 5: ["Find the Prince", ""]}, note = "Two armies have been fighting since lunchtime. It has been lunchtime for a very long time."},
	"the_long_autumn": {name = "The Long Autumn", main = true, steps = {1: ["Turn the Wheel of the Year at Ashgrove", "m:ashgrove_wheel"], 2: ["Go through the golden door on the hill", "t:gold_door"], 3: ["Climb to the palace gate", "m:evergold_gate"], 4: ["Enter the throne hall", "t:throne_door"], 5: ["Bring her home", ""]}, note = "Four Hours in hand. One queen who will not let go."},
	"kept_ground": {name = "Somewhere to Stop", steps = {1: ["Rebuild Ashgrove", "m:ashgrove_plot"]}, note = "They broke the fence. The rest is still in the ground."},
	"warm_bread": {name = "Warm Bread", steps = {1: ["Find Tobin under the mill", "m:under_mill"], 2: ["Tell Marga what he said", "n:baker"]}, note = "Marga the baker has made the same loaf for her husband every day for three hundred years."},
	"duel_at_dawn": {name = "The Duel at Dawn", steps = {1: ["Come back when the light has changed", "m:duel"]}, note = "Two of the Gilded have been waiting for a dawn. There has not been one."},
	"nine_forever": {name = "Nine Forever", steps = {1: ["Bring Pell something changed from each freed place", "n:pell"]}, note = "Pell has been nine for three hundred and eleven years. He would like some evidence."},
	"something_finished": {name = "Something Finished", steps = {1: ["Bring Brannoc things that have ended: a freed Hour from the Oak and one from the Waiting", "n:brannoc"], 2: ["See the sword finished", "m:ash_forge"]}, note = "Three hundred years at the anvil, and never once a last blow."},
	"letter_eventually": {name = "A Letter, Eventually", steps = {1: ["Deliver the letter to Captain Isaura Vane", "n:isaura"]}, note = "The post is running slightly behind."},
	"choir_under_ice": {name = "The Choir Under the Ice", steps = {1: ["Ring the four ice bells, lowest to highest", "k:bell"], 2: ["Go back to the Choir Mistress", "n:mistress"]}, note = "Twelve voices holding one note since midwinter."},
	"gardeners_apology": {name = "The Gardener's Apology", steps = {1: ["Find the Queen's pruning knife", "t:prune_knife"], 2: ["Bring him the knife", "n:gardener"]}, note = "He did one kind thing, and look."},
	"unanswered": {name = "Unanswered", steps = {1: ["Find the shrine on the hill in the Overbloom", "m:mercy_shrine"], 2: ["Tell Odile what you found", "n:odile"]}, note = "Thirty years of prayers. Odile would settle for a no."},
	"tea_at_battle": {name = "Tea at the Endless Battle", steps = {1: ["Find the tea chest", "t:tea_chest"], 2: ["Bring it to Tibb", "n:tibb"]}, note = "It is always nearly four."},
	"man_who_sells_shade": {name = "A Man Who Sells Shade", steps = {}, note = "The only shadow in the Glassnoon, a penny a minute."},
	"unpaid_toll": {name = "The Unpaid Toll", steps = {1: ["Something by Alder Mere has started ringing", "m:drowned_bell"]}, note = "A ferry that never came is still a debt."},
	"moth": {name = "Grandmother Moth", steps = {1: ["Follow the dust to where the lamps went out", "m:moth_ring"]}, note = "She only wants the light."},
	"first_grave": {name = "The First Grave", steps = {1: ["Dig where the oldest stone was", "m:grave_ring"]}, note = "Somebody had to be first. Nobody asked how they took it."}}

const SANCT := {
	"gate": {name = "Lychgate", need = {hardwood = 6, stone = 4}, cost = 40, gives = "Walk from any waystone to any other.", who = "", g = ""},
	"forge": {name = "Forge", need = {scrap = 10, stone = 8}, cost = 80, gives = "Brannoc tempers, salvages and sells arms.", who = "brannoc", g = "q:first_funeral>=3"},
	"garden": {name = "Garden", need = {hardwood = 6, leather = 4}, cost = 60, gives = "Herbs grow while you are away.", who = "", g = ""},
	"chapel": {name = "Chapel", need = {stone = 14, linen = 6}, cost = 140, gives = "+5% Toll. Sister Odile lets you begin again.", who = "odile", g = "q:first_funeral>=6"},
	"still": {name = "Stillroom", need = {hardwood = 10, stone = 8, linen = 4}, cost = 160, gives = "Nettle brews every draught you know.", who = "nettle", g = "q:mother_of_may>=6", wait = "Nettle has not left the Overbloom yet."},
	"library": {name = "Library", need = {hardwood = 14, linen = 8}, cost = 180, gives = "Finch cuts, fuses and sets gems. +5% experience.", who = "finch", g = "q:the_patient_king>=6", wait = "Finch is still writing in the Waiting."},
	"hall": {name = "Trophy Hall", need = {hardwood = 14, stone = 14, filigree = 2}, cost = 220, gives = "Relics of great foes, each a lasting boon.", who = "", g = "q:first_funeral>=6"},
	"ring": {name = "Toll Ring", need = {stone = 20, scrap = 14}, cost = 260, gives = "Captain Isaura keeps the score.", who = "isaura", g = "q:the_noon_prince>=6", wait = "Isaura is still on her ridge."}}
const TROPHY := {"hern": ["Hern's broken antler", {"toll": 8}, "+8% Toll"], "orrin": ["The King's cup", {"breath": 10}, "+10 breath"], "maelis": ["A pressed May flower", {"regen": 1.0}, "+1 breath a second"], "halcyon": ["Halcyon's last ray", {"crit": 4}, "+4% critical"], "lucan": ["Lucan's gauntlet", {"dmg": 6}, "+6% damage"], "old_gnarl": ["Old Gnarl's heartwood", {"hp": 40}, "+40 health"], "old_rime": ["Old Rime's tusk", {"armour": 8}, "+8% armour"], "firstborn": ["The Firstborn's caul", {"heal": 12}, "+12% healing"], "glass_colossus": ["A shard of the Colossus", {"critdmg": 15}, "+15% critical damage"], "unpaid_toll": ["The clapper of the Unpaid Toll", {"toll": 15}, "+15% Toll"], "grandmother_moth": ["Moth dust in a jar", {"move": 5}, "+5% speed"], "first_grave": ["The first gravedigger's hat", {"dmg": 10, "hp": 60}, "+10% damage, +60 health"]}
const WHISPER := {"a": "hart", "w": "king", "o": "may", "g": "sun", "b": "boots"}

var said := {}
var fire_wait := false
var timer := 0.0
var step_at := 0.0
var champions := 0
var hint_t := 0.0
var lamp_t := 0.0

const STEP_XP := 0.06   # what a step of the main tale teaches, in shares of a level
const DONE_XP := 0.35   # and a whole chapter

func _ready() -> void: G.bus.quest.connect(_advanced); G.bus.lesson.connect(_lesson)

func seen(n: String) -> bool: return G.s.seen.has("node:" + n)
func once(n: String) -> bool: return not seen(n)
func near(m: String, r: float) -> bool: return G.region.data.marks.has(m) and G.hero.flat_to(G.region.mark(m).origin).length() < r

func _advanced(id: String) -> void:
	var b: Dictionary = BOOK.get(id, {}); if b.is_empty(): return
	var n := G.q(id); var big: bool = b.get("main", false)
	if big: Skills.gain(Skills.xp_for(maxi(int(G.s.lvl), G.main.due(int(Main.PLACES[G.s.region].base)) + 1)) * (DONE_XP if n >= last(id) else STEP_XP))
	if n >= last(id):
		Snd.ui("quest_done"); G.ui.banner(b.name, "It is done" if big else "Finished")
		if not big: Skills.gain(Skills.xp_for(G.s.lvl) * 0.28); G.main.give_pennies(60 + 14 * int(G.s.lvl)); _reward(id)
	elif n == 1 and id != "prologue": Snd.ui("quest_new"); G.ui.banner(b.name, "" if big else "A new errand")
	else: Snd.ui("quest_step", -4.0)
	if n < last(id) and b.steps.has(n) and (G.s.tracked == "" or b.get("main", false) or n == 1): G.s.tracked = id
	if n >= last(id) and G.s.tracked == id: G.s.tracked = _next_main()
	G.ui.track(); if G.main: G.main.refresh_things()

## The prologue has one step more than the other tales, so ask here instead of comparing with nine.
static func last(id: String) -> int: return 10 if id == "prologue" else 9
static func running(id: String) -> bool: return G.q(id) > 0 and G.q(id) < last(id)
func _next_main() -> String:
	for id in ["prologue", "first_funeral", "the_patient_king", "mother_of_may", "the_noon_prince", "the_long_autumn"]: if running(id): return id
	for id in BOOK: if running(id): return id
	return ""

func _reward(id: String) -> void:
	var u: String = {"warm_bread": "wedding_band", "letter_eventually": "love_letter", "choir_under_ice": "choir_bell", "gardeners_apology": "apology", "tea_at_battle": "teatime", "man_who_sells_shade": "shade", "something_finished": "unfinished", "nine_forever": "nine", "unpaid_toll": "undertow", "moth": "moth_dust", "first_grave": "first_nail"}.get(id, "")
	if u != "" and Items.UNIQUE.has(u): G.main.give(u)
	elif id in ["unanswered", "kept_ground"]: G.main.give_item(Items.roll(G.s.lvl + 1, {rarity = "rare"}))

## Where a step means something nearer once you have arrived, and who waits at the bottom of each dungeon.
const LOCAL := {"the_patient_king:1": ["waiting", "Somebody has lit a lamp in the gatehouse", "m:waiting_gatehouse"], "mother_of_may:1": ["overbloom", "Follow the pot-smoke to the camp", "m:bloom_camp"], "the_noon_prince:1": ["glassnoon", "Find somebody in charge, in the trenches", "m:noon_trench"]}
const DEN := {"hollow_oak": ["first_funeral", "hern_arena"], "gallery": ["the_patient_king", "orrin_hall"], "cradle": ["mother_of_may", "maelis_cradle"], "mirrors": ["the_noon_prince", "halcyon_court"], "throne": ["the_long_autumn", "throne_hall"]}

## The current objective: [text, world position or null, region]
func goal(id: String) -> Array:
	var b: Dictionary = BOOK.get(id, {}); var n := G.q(id); if b.is_empty() or not b.steps.has(n): return ["", null, ""]
	var st: Array = b.steps[n]; var alt: Array = LOCAL.get("%s:%d" % [id, n], []); if alt.size() and alt[0] == G.s.region and (alt.size() < 4 or G.test(alt[3])): st = [alt[1], alt[2]]
	if id == "first_funeral" and n == 3 and _lit() >= 3: st = ["Climb to the Hollow Oak", "m:oak_gate"]
	var txt: String = st[0]; var k: String = st[1].get_slice(":", 0); var v: String = st[1].get_slice(":", 1); var p = null; var reg := G.region; if reg == null: return [txt, null, ""]
	match k:
		"m": if reg.data.marks.has(v): p = reg.mark(v).origin
		"t": if reg.things.has(v) and is_instance_valid(reg.things[v]): p = reg.things[v].global_position
		"n":
			for a in Npc.list: if a.who == v and a.visible: p = a.global_position
		"k":
			var L := _kind(v); var left := L.filter(func(t): return not t[1]); txt += "  %d/%d" % [L.size() - left.size(), L.size()] if L.size() else ""; var best := INF
			for t in left: var d: float = G.hero.global_position.distance_to(t[0]) if G.hero else 0.0; if d < best: best = d; p = t[0]
	if p == null: p = _way_out(v, id)
	return [txt, p, ""]

func _kind(v: String) -> Array:
	if v == "seal":
		var S := [["marshal", "frozen_lake"], ["cupbearer", "ice_kitchen"], ["chamberlain", "long_bridge"]].filter(func(q): return G.region.data.marks.has(q[1])).map(func(q): return [G.region.mark(q[1]).origin, bool(G.flag("item_seal_" + q[0]))])
		if S.size() == 3 and G.flag("braziers") and not S[1][1]:
			# the kitchen's own fires, once we know about them
			for t in Thing.list: if t.it.get("group", "") == "brazier" and not t.used: S[1][0] = t.global_position; break
		return S
	return Thing.list.filter(func(t): return t.kind == v or t.it.get("group", "") == v).map(func(t): return [t.global_position, t.used])

## If the goal is in another place, point at the door that leads there.
func _way_out(v: String, id: String):
	var T := G.region.things; var here: String = G.s.region
	if DEN.has(here) and DEN[here][0] == id and G.q(id) < 6 and G.region.data.marks.has(DEN[here][1]): return G.region.mark(DEN[here][1]).origin
	if Main.PLACES[here].has("from"): return T["way_out"].global_position if T.has("way_out") else null
	if v == "": return null
	var to: String = {"the_patient_king": "waiting", "mother_of_may": "overbloom", "the_noon_prince": "glassnoon", "choir_under_ice": "waiting", "gardeners_apology": "overbloom", "tea_at_battle": "glassnoon"}.get(id, "amberwold"); if v == "mercy_shrine": to = "overbloom"
	elif v == "isaura" and G.q("the_noon_prince") < 9: to = "glassnoon"
	if id == "the_long_autumn" and here == "amberwold" and G.q(id) >= 3 and T.has("gold_door"): return T["gold_door"].global_position
	if to == here: return null
	if here != "amberwold": to = "amberwold"
	return T["gate_" + to].global_position if T.has("gate_" + to) else null

# ------------------------------------------------------------------ the main thread, checked a few times a second
func tick() -> void:
	if G.dir.on or G.busy > 0 or G.hero.dead or not G.main.playing: return
	match G.s.region:
		"amberwold": _amber()
		"stillwater": _shore()
		"hollow_oak": _boss_room("hern", "hern_arena", "hern.intro", G.q("first_funeral") == 5)
		"waiting": _waiting()
		"gallery":
			if near("gallery_mid", 9.0) and once("waiting.gallery2"): G.s.seen["node:waiting.gallery2"] = 1; G.dir.bark("waiting.gallery2")
			_boss_room("orrin", "orrin_hall", "orrin.intro", G.q("the_patient_king") in [4, 5])
		"overbloom": _bloom()
		"cradle": _boss_room("maelis", "maelis_cradle", "maelis.intro", G.q("mother_of_may") in [4, 5])
		"glassnoon": _noon()
		"mirrors": _boss_room("halcyon", "halcyon_court", "halcyon.intro", G.q("the_noon_prince") in [3, 5])
		"evergold": _gold()
		"throne": if near("throne_hall", 15.0) and G.q("the_long_autumn") in [4, 5]: _throne()
	_chatter()

func after_travel() -> void:
	var r: String = G.s.region
	match r:
		"amberwold":
			if G.q("prologue") == 1 and once("prologue.start"): await G.dir.play("prologue.start"); lesson("look"); lesson("move"); lesson("dig")
			elif G.q("prologue") >= 9 and G.q("first_funeral") == 0: G.quest("first_funeral", 1); await G.dir.play("amber.wake"); lesson("companion")
		"stillwater": if G.q("prologue") == 6 and once("shore.wake"): await G.dir.play("shore.wake")
		"waiting": if G.q("the_patient_king") <= 1 and once("waiting.arrive_paint"): await G.dir.play("waiting.arrive_paint"); G.quest("the_patient_king", 1); G.bus.place.emit(Main.PLACES[r].title, Main.PLACES[r].sub)
		"overbloom": if G.q("mother_of_may") <= 1 and once("bloom.arrive_paint"): await G.dir.play("bloom.arrive_paint"); G.quest("mother_of_may", 1); G.bus.place.emit(Main.PLACES[r].title, Main.PLACES[r].sub)
		"glassnoon": if G.q("the_noon_prince") <= 1 and once("noon.arrive_paint"): await G.dir.play("noon.arrive_paint"); G.quest("the_noon_prince", 1); G.bus.place.emit(Main.PLACES[r].title, Main.PLACES[r].sub)
		"evergold": if G.q("the_long_autumn") <= 2: await G.dir.play("gold.arrive_paint"); G.quest("the_long_autumn", 3); G.bus.place.emit(Main.PLACES[r].title, Main.PLACES[r].sub)
	G.main.refresh_things()

func _amber() -> void:
	match G.q("prologue"):
		4: if near("turnip_field", 24.0) and not said.has("field"): said.field = 1; _field()
		5: if near("ashgrove_plot", 34.0) and once("prologue.gilded_challenge"): _gilded()
	match G.q("first_funeral"):
		3: if near("oak_gate", 14.0) and _lit() >= 3: G.quest("first_funeral", 4); await G.dir.play("amber.oak_open"); G.quest("first_funeral", 5)
		6: if near("tansy_bed", 14.0): await G.dir.play("tansy.funeral"); G.quest("first_funeral", 7); await _bury("tansy")
		7: if near("ashgrove_plot", 30.0) and once("tansy.after"): await _bury("tansy")
	if G.q("first_funeral") >= 3 and G.q("kept_ground") == 0 and near("ashgrove_gate", 12.0): await G.dir.play("ash.return"); G.quest("kept_ground", 1); lesson("restore")
	if G.q("the_long_autumn") == 1 and near("ashgrove_wheel", 7.0) and once("wheel.turn"): await G.dir.play("wheel.turn"); G.quest("the_long_autumn", 2); G.save()
	if G.q("something_finished") == 2 and near("ash_forge", 9.0): await G.dir.play("brannoc.finish"); G.quest("something_finished", 9)
	for k in ["odile", "nettle", "finch", "isaura"]:
		var b: String = {"odile": "chapel", "nettle": "still", "finch": "library", "isaura": "ring"}[k]
		if int(G.s.sanct.get(b, 0)) > 0 and once(k + ".arrive") and near("ash_" + b, 11.0): await G.dir.play(k + ".arrive"); return
	if G.q("moth") == 0 and G.hours() >= 2 and near("moth_ring", 18.0): G.quest("moth", 1)
	if G.q("unpaid_toll") == 0 and G.hours() >= 1 and near("drowned_bell", 34.0): G.quest("unpaid_toll", 1)
	if G.q("first_grave") == 0 and G.hours() >= 3 and near("grave_ring", 18.0): G.quest("first_grave", 1)

func _lit() -> int:
	var n := 0; for t in Thing.list: if t.kind == "shrine" and t.used: n += 1
	return n

func _field() -> void:
	G.dir.bark("prologue.field_start"); lesson("attack"); Snd.music("amberwold"); var p: Vector3 = G.region.mark("turnip_field").origin; var L := []
	for i in 6: var a := i * TAU / 6.0; var q := p + Vector3(sin(a) * 8.0, 0, cos(a) * 8.0); q.y = G.main.floor_at(q + Vector3(0, 2, 0)); await G.main.get_tree().create_timer(0.16, false).timeout; Vfx.dust(q, 1.6); var f := Foe.spawn("huskling", q, 1, {zone = "field", awake = true, arena = true}); L.append(f); f.def = f.def.duplicate(); f.dmg *= 0.7
	watch(L, func(): G.quest("prologue", 5) if G.bot else null; await G.main.get_tree().create_timer(1.2).timeout; await G.dir.play("prologue.field_win"); G.quest("prologue", 5), [[1, "dodge"], [3, "heavy"]])

## Runs a callback when everyone in the list is down.
func watch(L: Array, then: Callable, notes := []) -> void:
	var total := L.size()
	while true:
		await get_tree().create_timer(0.25, false).timeout; if not is_instance_valid(G.hero) or G.main.loading: return
		L = L.filter(func(f): return is_instance_valid(f) and f.alive()); for n in notes.duplicate(): if total - L.size() >= n[0]: notes.erase(n); lesson(n[1])
		if L.is_empty(): break
	if not G.hero.dead: then.call()

func _gilded() -> void:
	await G.dir.play("prologue.gilded_challenge"); var fr = G.main.stage_mark("ashgrove_plot"); var L := []
	for q in [["sentinel", -1.6, 0.4], ["duellist", 1.8, 0.2]]: var p: Vector3 = fr * Vector3(q[1], 0, q[2]); p.y = G.main.floor_at(p + Vector3(0, 2, 0)); var f := Foe.spawn(q[0], p, 1, {awake = true, arena = true, yaw = fr.basis.get_euler().y}); f.max_hp *= 0.55; f.hp = f.max_hp; f.dmg *= 0.6; L.append(f)
	lesson("guard"); lesson("lock"); watch(L, func(): await G.main.get_tree().create_timer(0.9).timeout; await _murder())

func _murder() -> void:
	await G.dir.play("prologue.death"); G.quest("prologue", 6); G.s.hp = -1.0; G.s.toll = 0.0; await G.main.travel("stillwater", "shore_wake", {quiet = true}); await after_travel(); G.save()

# ------------------------------------------------------------------ the Stillwater
func _shore() -> void:
	match G.q("prologue"):
		6: if near("shore_jetty", 8.0): await G.dir.play("shore.death"); G.quest("prologue", 7)
		8: if not said.has("unsent"): said.unsent = 1; _unsent()
		9: if near("shore_door", 6.0) and once("shore.farewell"): await G.dir.play("shore.farewell"); G.quest("prologue", 10); G.main.start_after_shore()

func take_weapon(t: Thing) -> void:
	var fam: String = t.it.fam; var it := Items.roll(2, {base = fam + "_iron", rarity = "fine"}); G.s.worn["main" if G.q("prologue") <= 7 else "off"] = it; if G.q("prologue") <= 7: G.s.worn["off"] = Items.roll(1, {base = "bow_iron" if fam != "bow" else "sword_iron", rarity = "common"})
	G.hero.dress(); G.hero.refresh(); Snd.ui("equip"); if t.parts_.has("w"): t.parts_.w.visible = false
	t._dim(); G.dir.bark({"sword": "shore.pick_sword", "great": "shore.pick_greatspade", "sickle": "shore.pick_sickles", "bow": "shore.pick_bow", "staff": "shore.pick_staff", "ring": "shore.pick_rings"}[fam]); for o in Thing.list: if o.kind == "stand": o.used = true; if o != t: o._dim()
	if G.q("prologue") == 7: G.s.points = maxi(G.s.points, 3); lesson("two_weapons"); await get_tree().create_timer(3.0, false).timeout; G.quest("prologue", 8)

func _unsent() -> void:
	G.dir.bark("shore.unsent"); await get_tree().create_timer(2.0, false).timeout; var p: Vector3 = G.region.mark("shore_stands").origin; var L := _ring("unsent", 3, p, 7.0, 2)
	lesson("skills"); watch(L, func(): await get_tree().create_timer(1.5, false).timeout; var M := _ring("unsent", 4, p, 8.0, 2); lesson("parry"); watch(M, func(): G.s.toll = 100.0; G.hero.toll = 100.0; G.dir.bark("shore.reap"); lesson("reap"); await get_tree().create_timer(2.5, false).timeout; watch(_ring("unsent", 6, p, 9.0, 2) + _ring("cairn_golem", 1, p, 9.0, 2), func(): lesson("rite"); await get_tree().create_timer(1.0, false).timeout; G.quest("prologue", 9))))

func _ring(id: String, n: int, p: Vector3, r: float, lv: int, o := {}) -> Array:
	var L := []; var a0 := randf() * TAU
	for i in n: var a := a0 + i * TAU / n; var q := p + Vector3(sin(a) * r, 0, cos(a) * r); q.y = G.main.floor_at(q + Vector3(0, 2.5, 0)); var f := Foe.spawn(id, q + Vector3(0, 0.05, 0), lv, {awake = true, arena = true, yaw = a + PI}.merged(o, true)); Vfx.puff("smoke", q, "soul", {k = 0.6}); Vfx.appear(f.body, 0.7); L.append(f)
	return L

# ------------------------------------------------------------------ great foes
func _boss_room(id: String, mark: String, intro: String, ready_: bool) -> void:
	if not ready_ or said.has("boss_" + id) or not near(mark, 17.0): return
	said["boss_" + id] = 1; var q: String = {"hern": "", "orrin": "the_patient_king", "maelis": "mother_of_may", "halcyon": "the_noon_prince"}.get(id, ""); if q != "": G.quest(q, 5)
	if once(intro): await G.dir.play(intro)
	var fr = G.main.stage_mark(mark); boss(id, fr.origin, fr.basis.get_euler().y)

func boss(id: String, p: Vector3, yaw: float, o := {}) -> Foe:
	p.y = G.main.floor_at(p + Vector3(0, 2, 0)); var lv: int = o.get("lv", maxi(G.main.level_for(int(Main.PLACES[G.s.region].base) + 1), int(G.s.lvl) - 1)); var f := Foe.spawn(id, p + Vector3(0, 0.05, 0), lv, {arena = true, yaw = yaw, awake = true, hidden = false}.merged(o, true)); f.set_meta("boss_room", 1); G.main.boss_start(f); lesson("boss"); f.on_dead = func(_h = {}): _boss_down(f)
	return f

func _boss_down(f: Foe) -> void:
	var id := f.kind_id; G.main.boss_over(); G.main.slow(0.25, 1.6); if TROPHY.has(id) and not id in G.s.trophies: G.s.trophies.append(id); if int(G.s.sanct.get("hall", 0)): G.toast("A relic for the trophy hall: %s" % TROPHY[id][0], "good")
	await get_tree().create_timer(3.2, true, false, true).timeout; for e in Foe.list: if is_instance_valid(f) and e != f and e.alive() and not e.boss and e.dist(f) < 45.0: e.die()
	match id:
		"hern": f.visible = false; G.s.hours.append("hern"); G.quest("first_funeral", 6); await G.dir.play("hern.end"); await _home("from_oak")
		"orrin": f.visible = false; G.s.hours.append("orrin"); G.quest("the_patient_king", 6); await G.dir.play("orrin.end"); await _visit(); G.quest("the_patient_king", 9); await _home("gallery_door"); _all_hours()
		"maelis": f.visible = false; G.s.hours.append("maelis"); G.quest("mother_of_may", 6); await G.dir.play("maelis.end"); await _visit(); G.quest("mother_of_may", 9); await _home("cradle_door"); _all_hours()
		"halcyon": f.visible = false; G.s.hours.append("halcyon"); G.quest("the_noon_prince", 6); await G.dir.play("halcyon.end"); await _visit(); G.quest("the_noon_prince", 9); await _home("mirror_door"); _all_hours()
		"lucan": f.visible = false; await G.dir.play("lucan.end"); G.quest("the_long_autumn", 4); G.save()
		"ysmere": f.visible = false; await _finale()
		"unpaid_toll", "grandmother_moth", "first_grave": G.quest({"unpaid_toll": "unpaid_toll", "grandmother_moth": "moth", "first_grave": "first_grave"}[id], 9); G.mark("super_" + id)
		_: G.mark("boss_" + id); G.toast("%s is at rest" % f.title, "good")

func _visit() -> void:
	match G.hours():
		3: if once("ysmere.second"): await G.dir.play("ysmere.second")
		4: if once("ysmere.third"): await G.dir.play("ysmere.third")
func _home(m: String) -> void: var P: Dictionary = Main.PLACES[G.s.region]; await G.main.travel(P.from, m)
func _all_hours() -> void: if G.hours() >= 4 and G.q("the_long_autumn") == 0: G.quest("the_long_autumn", 1)

func on_phase(_f: Foe, _n: int) -> void: pass
func on_kill(_f: Foe) -> void: pass
func on_death() -> void:
	for k in said.keys(): if String(k).begins_with("boss_") or k in ["field", "unsent", "champ", "marshal"]: said.erase(k)
	if G.q("prologue") == 5: G.s.seen.erase("node:prologue.gilded_challenge")
	said.erase("throne"); said.erase("lucan"); champions = 0

func on_fell(f: Foe) -> void:
	if f.has_meta("champion"): champions += 1; if champions >= 2 and G.q("the_noon_prince") == 2: G.dir.bark("noon.champions"); _peace(false)

func on_zone(id: String) -> void:
	if id.begins_with("ward"): G.main.refresh_things()

# ------------------------------------------------------------------ Amberwold pieces
func ward(t: Thing) -> void:
	t._done(); Vfx.puff("shards", t.global_position + Vector3(0, 1.2, 0), "amber", {k = 1.5, more = 3.0}); Vfx.leaves(t.global_position + Vector3(0, 1.5, 0), "gold", 60, Vector3.UP, 2.0); Vfx.shock(t.global_position, 7.0, "sun", true); G.cam.shake(0.8); Snd.at("amber_shatter", t.global_position, 3.0); t.visible = false; if t.parts_.has("body"): t.parts_.body.queue_free(); t.parts_.erase("body")
	G.ui.track(); var L := _kind("ward"); if L.all(func(q): return q[1]) and G.q("first_funeral") == 2: await get_tree().create_timer(1.6, false).timeout; G.quest("first_funeral", 3); await G.dir.play("amber.brannoc_free"); lesson("shrines")

func shrine(_id: String) -> void:
	var n := _lit(); G.dir.bark("amber.shrine%d" % clampi(n, 1, 3)); G.ui.track(); Skills.gain(30.0 * n)

func dig_grave(t: Thing) -> void:
	var h: Hero = G.hero; h.face(t.global_position); h.go("use"); h.body.play("dig", {hold = true}); for i in 4: Hazards.later(0.3 + i * 0.75, func(): Vfx.dust(t.global_position, 1.2); Snd.at("dig", t.global_position))
	await get_tree().create_timer(0.2 if G.bot else 3.2, false).timeout; h.body.stop(0.3); h.go("move"); G.quest("prologue", 2); await G.dir.play("prologue.dug"); G.main.refresh_things()

func _bury(who: String) -> void:
	if G.q("first_funeral") == 7: await G.main.travel("amberwold", "ashgrove_plot", {quiet = true}); await G.dir.play("tansy.after"); await G.main.last_rite(who, null); G.quest("first_funeral", 9); for q in ["the_patient_king", "mother_of_may", "the_noon_prince"]: if G.q(q) == 0: G.quest(q, 1)
	G.s.tracked = "the_patient_king"; G.ui.track(); lesson("hours"); lesson("fireside"); G.save()

# ------------------------------------------------------------------ gates and doors
func through_gate(to: String) -> void:
	var need: String = {"waiting": "the_patient_king", "overbloom": "mother_of_may", "glassnoon": "the_noon_prince"}.get(to, ""); if need != "" and G.q(need) == 0: G.dir.bark("hollis.locked"); G.toast("The way is held shut. Hern's Hour keeps every road in autumn.", "info"); return
	var here: String = G.s.region; await G.main.travel(to, "from_" + here); await after_travel()

func through_door(t: Thing) -> void:
	if t.it.has("lock") and not G.test(t.it.lock): G.dir.bark("hollis.locked", 3.0); G.toast(t.it.get("shut", "It will not open yet."), "info"); return
	Snd.at("door_great", t.global_position); var to: String = t.it.to; if to == "back": to = Main.PLACES[G.s.region].from; await G.main.travel(to, Main.PLACES[G.s.region].back); await after_travel(); return
	var m: String = t.it.get("mark", ""); await G.main.travel(to, m); if to == "gallery" and once("waiting.gallery"): G.s.seen["node:waiting.gallery"] = 1; G.dir.bark("waiting.gallery")
	if to == "mirrors" and once("noon.hall"): G.s.seen["node:noon.hall"] = 1; G.dir.bark("noon.hall")
	await after_travel()

# ------------------------------------------------------------------ the Waiting
func _waiting() -> void:
	if G.q("the_patient_king") == 1 and near("waiting_gatehouse", 9.0): await G.dir.play("waiting.finch"); G.quest("the_patient_king", 2); return
	if G.q("the_patient_king") == 2:
		if near("frozen_lake", 12.0) and not G.flag("item_seal_marshal") and not said.has("marshal"):
			said.marshal = 1; if once("waiting.marshal"): await G.dir.play("waiting.marshal")
			_marshal()
		if G.flag("item_seal_marshal") and G.flag("item_seal_cupbearer") and G.flag("item_seal_chamberlain"): G.quest("the_patient_king", 4)

func _marshal() -> void:
	var fr = G.main.stage_mark("frozen_lake"); var f := boss("courtier", fr.origin, fr.basis.get_euler().y, {elite = true, title = "The Marshal of the Waiting", lv = G.main.level_for(9)}); f.max_hp *= 2.4; f.hp = f.max_hp; f.on_dead = func(_h = {}): G.main.boss_over(); f.visible = false; await get_tree().create_timer(1.5, false).timeout; await G.dir.play("waiting.marshal_done"); G.ui.track()

func scene_fight(id: String, who: Actor) -> void:
	if id != "chamberlain" or who == null: return
	await get_tree().process_frame; while G.dir.on: await get_tree().process_frame
	var n := who as Npc; n.visible = false; n.node = ""; var f := boss("courtier", n.global_position, n.facing, {elite = true, title = "The Chamberlain", lv = G.main.level_for(9)}); f.max_hp *= 1.8; f.hp = f.max_hp; f.on_dead = func(_h = {}): G.main.boss_over(); f.visible = false; n.visible = true; await get_tree().create_timer(1.4, false).timeout; await G.dir.play("waiting.cham_beaten", n); G.ui.track()

## Lamps that must burn together, and bells that must ring in order.
func lantern(t: Thing) -> void:
	var g: String = t.it.get("group", ""); if g == "": Skills.gain(20.0); return
	var L := Thing.list.filter(func(q): return q.it.get("group", "") == g); var on := L.filter(func(q): return q.used).size(); if lamp_t <= 0.0 and t.it.has("secs"): _lamp_clock(g, float(t.it.secs))
	if on >= L.size(): lamp_t = 0.0; _group(g)
	else: G.toast("%d of %d lit" % [on, L.size()], "info")

func _lamp_clock(g: String, secs: float) -> void:
	lamp_t = secs; G.ui.clock(secs)
	while lamp_t > 0.0: await get_tree().process_frame; lamp_t -= get_process_delta_time(); if G.main.loading: lamp_t = 0.0; G.ui.clock(0.0); return
	G.ui.clock(0.0); var L := Thing.list.filter(func(q): return q.it.get("group", "") == g); if L.all(func(q): return q.used): return
	for q in L: q.used = false; G.s.done.erase(q.id); q._dim()
	G.toast("They have gone out again. Be quicker.", "bad"); Snd.ui("deny")

func _group(g: String) -> void:
	match g:
		"brazier": await G.dir.play("waiting.cupbearer_done"); G.mark("npc_cupbearer"); G.ui.track()
		_: Snd.ui("secret"); G.toast("Something has opened", "good"); G.set_flag("open_" + g); G.main.refresh_things(); Skills.gain(Skills.xp_for(G.s.lvl) * 0.12)

var bell_n := 0
func bell(t: Thing) -> void:
	var i: int = t.it.n; var p := Snd.at("bell_ice", t.global_position, 2.0, 0.0); if p: p.pitch_scale = [0.75, 0.9, 1.0, 1.2][i]
	Vfx.mark(t.global_position, "wave", 3.0, Color("bfe6ff"), {t = 0.5}); if i == bell_n: bell_n += 1; G.toast("%d of 4" % bell_n, "info")
	else: bell_n = 1 if i == 0 else 0; G.toast("The note sours. Lowest first.", "bad")
	if bell_n >= 4 and G.q("choir_under_ice") == 1: G.quest("choir_under_ice", 2); Snd.ui("choir_resolve"); for q in Thing.list: if q.kind == "bell": q.used = true

# ------------------------------------------------------------------ the Overbloom
func _bloom() -> void:
	if G.q("mother_of_may") == 1 and near("bloom_camp", 9.0): await G.dir.play("bloom.nettle"); G.quest("mother_of_may", 2)
	if G.q("unanswered") == 1 and near("mercy_shrine", 5.0): await G.dir.play("unanswered.shrine"); G.quest("unanswered", 2)

func heart(_id: String) -> void:
	var L := _kind("heartbloom"); var n := L.filter(func(q): return q[1]).size(); G.dir.bark("bloom.heart%d" % clampi(n, 1, 3)); G.ui.track(); Skills.gain(Skills.xp_for(G.s.lvl) * 0.12); if n >= L.size() and G.q("mother_of_may") < 4: G.quest("mother_of_may", 4)

# ------------------------------------------------------------------ the Glassnoon
func _noon() -> void:
	var q := G.q("the_noon_prince"); if q == 1 and near("noon_trench", 9.0): await G.dir.play("noon.isaura"); G.quest("the_noon_prince", 2); return
	if q == 2 and near("dry_well", 6.0) and once("noon.well"): await G.dir.play("noon.well"); _peace(true); return
	if q == 2 and near("noon_ridge", 40.0) and not said.has("champ"):
		said.champ = 1; champions = 0; var fr = G.main.stage_mark("noon_ridge"); for i in 2: var p: Vector3 = fr * Vector3(-9.0 + 18.0 * i, 0, 0); p.y = G.main.floor_at(p + Vector3(0, 3, 0)); var f := Foe.spawn("legionary", p, G.main.level_for(10), {elite = true, title = ["Champion of the Sunward Third", "Champion of the Meridian Guard"][i], zone = "champ"}); f.max_hp *= 2.6; f.hp = f.max_hp; f.set_meta("champion", 1)

func _peace(scene: bool) -> void:
	G.quest("the_noon_prince", 3); G.set_flag("peace"); for f in Foe.list: if f.zone.begins_with("battle") or f.zone == "champ": f.hold_ai = true; f.scene_only = true; Hazards.later(randf() * 2.0, func(): if is_instance_valid(f): f.go("scene"); Vfx.dissolve(f.body, "sand", 1.6); Hazards.later(1.8, func(): if is_instance_valid(f): f.queue_free()))
	for z in G.main.zones: if String(z.d.id).begins_with("battle"): z.done = true; G.mark("zone_" + z.d.id)
	if scene or once("noon.peace"): await G.dir.play("noon.peace")
	G.main.refresh_things(); G.save()

# ------------------------------------------------------------------ the Evergold and the end
func _gold() -> void:
	if G.q("the_long_autumn") == 3 and near("evergold_gate", 16.0) and not said.has("lucan"):
		said.lucan = 1; if once("lucan.gate"): await G.dir.play("lucan.gate")
		var fr = G.main.stage_mark("evergold_gate"); boss("lucan", fr.origin, fr.basis.get_euler().y)

func _throne() -> void:
	if said.has("throne"): return
	said.throne = 1; G.quest("the_long_autumn", 5); if once("throne.intro"): await G.dir.play("throne.intro")
	G.dir.bark("ysmere.autumn"); var fr = G.main.stage_mark("throne_hall"); boss("ysmere", fr.origin, fr.basis.get_euler().y); if int(G.flag("lucan_fate")) == 2: _lucan_helps()

func _lucan_helps() -> void: G.toast("Ser Lucan holds the door", "good")

func _finale() -> void:
	G.save("before_end"); await G.dir.play("throne.end")
	if G.main.after_talk == "credits": G.main.after_talk = ""; await credits()

func credits() -> void:
	var e := int(G.flag("ending")); var meta := ConfigFile.new(); meta.load("user://endings.cfg"); meta.set_value("seen", str(e), true); meta.save("user://endings.cfg"); await G.ui.credits(e)
	var ends: int = int(G.s.ending) | (1 << e); G.restore("before_end"); G.s.ending = ends; G.s.quests["the_long_autumn"] = 4; G.set_flag("turned"); G.s.flags.erase("ending"); G.s.seen.erase("node:throne.intro"); G.save(); await G.main.travel("evergold", "evergold_gate", {quiet = true}); await G.dir.play("after.credits"); G.ui.black(0.0, 1.0); lesson("after")

# ------------------------------------------------------------------ people
func npc(w: String) -> Dictionary:
	var fd := G.q("first_funeral"); var pr := G.q("prologue")
	match w:
		"pell": return {model = "pell", title = "Pell", node = "x"} if (pr >= 2 and pr < 4) or fd >= 9 else {}
		"pell_square": return {model = "pell", title = "Pell", node = "x", who = "pell"} if fd in [1, 2, 3, 5, 6] else {}
		"tansy": return {model = "tansy", title = "Mother Tansy", node = "x", pose = "propped", still = true, at = Vector3(0.30, 0.13, -0.62), cover = "make/quilt_lap"} if fd < 7 else {}
		"baker": return {model = "folk_f1", title = "Marga", node = "x", pose = "idle"}
		"tobin": return {model = "folk_m1", title = "Tobin", node = "x", pose = "sit_ground"} if G.q("warm_bread") == 1 else {}
		"duellist_a": return {model = "duellist", title = "Cass", node = "x"} if fd >= 1 and int(G.flag("duel_end")) != 3 else {}
		"duellist_b": return {model = "sentinel", title = "Edric", node = "x"} if fd >= 1 and int(G.flag("duel_end")) != 3 else {}
		"finch": return {model = "finch", title = "Finch", node = "x"} if int(G.s.sanct.get("library", 0)) == 0 else {}
		"nettle": return {model = "nettle", title = "Nettle", node = "x"} if int(G.s.sanct.get("still", 0)) == 0 else {}
		"isaura": return {model = "isaura", title = "Captain Isaura", node = "x"} if int(G.s.sanct.get("ring", 0)) == 0 else {}
		"corvane": return {model = "legionary", title = "Commander Corvane", node = ""} if G.flag("peace") else {}
		"cupbearer": return {model = "courtier_m", title = "The Cupbearer", node = "x"}
		"chamberlain": return {model = "courtier_m", title = "The Chamberlain", node = "x"}
		"ines": return {model = "folk_f2", title = "Ines", node = "x", still = true}
		"mistress": return {model = "courtier_f", title = "The Choir Mistress", node = "x", still = true}
		"gardener": return {model = "folk_m2", title = "The Gardener", node = "x", pose = "kneel"}
		"tibb": return {model = "folk_m3", title = "Tibb", node = "x"}
		"sabbas": return {model = "folk_m2", title = "Sabbas", node = "x"}
		"spearman": return {model = "linger_soldier", title = "The Spearman", node = "x", pose = "sit_ground"}
		"watchman": return {model = "linger", title = "The Watchman", node = "x"}
		"beekeeper": return {model = "linger_f", title = "The Beekeeper", node = "x"}
		"dog": return {model = "russet_hound", title = "an old dog", node = "x", pose = "idle", verb = "Sit with"}
		"private": return {model = "folk_m3", title = "The Private", node = "x", pose = "sit_ground"}
		"lovers": return {model = "linger_f", title = "the lovers", node = "x", pose = "sit_ground"}
		"midwife": return {model = "linger_f", title = "The Midwife", node = "x"}
		"footman": return {model = "courtier_m", title = "The Footman", node = "x"}
		"trader": return {model = "folk_m2", title = "Trader", node = "x", verb = "Trade with"}
		"villager_f1", "villager_f2": return {model = "folk_f" + w.right(1), title = "Villager", node = "x"} if pr < 5 or fd >= 3 else {}
		"villager_m1", "villager_m2", "villager_m3": return {model = "folk_m" + w.right(1), title = "Villager", node = "x"} if pr < 5 or fd >= 3 else {}
	return {}

## Which conversation a person has for us right now.
func talk(n: Npc) -> void:
	var w: String = n.who; if w == "pell_square": w = "pell"
	var node := ""; var fd := G.q("first_funeral"); var pr := G.q("prologue")
	match w:
		"pell":
			if pr == 2: node = "prologue.pell"
			elif pr < 5: node = "prologue.pell_again"
			else: node = _pell()
		"tansy": node = "prologue.tansy" if pr == 3 else "prologue.tansy_again" if pr < 6 else "amber.tansy" if fd == 1 else "amber.tansy_again"
		"baker":
			if G.q("warm_bread") == 0: node = "bread.marga"
			elif G.q("warm_bread") == 1: node = "bread.marga_wait"
			elif G.q("warm_bread") == 2: node = "bread.done"
		"tobin": node = "bread.tobin"
		"duellist_a", "duellist_b":
			if G.q("duel_at_dawn") == 0: node = "duel.meet"; G.s.seen["duel_rest"] = G.s.time
			elif G.q("duel_at_dawn") == 1 and fd >= 6: node = "duel.dawn"
		"finch": node = "finch.talk" if int(G.s.sanct.get("library", 0)) else "waiting.finch_again" if seen("waiting.finch") else ""
		"nettle": node = "nettle.talk" if int(G.s.sanct.get("still", 0)) else "bloom.nettle_again" if seen("bloom.nettle") else ""
		"isaura":
			if G.q("letter_eventually") == 1: node = "letter.isaura"
			else: node = "isaura.talk" if int(G.s.sanct.get("ring", 0)) else "noon.isaura_again" if seen("noon.isaura") else ""
		"brannoc":
			if G.q("something_finished") == 0 and G.hours() >= 1 and seen("brannoc.talk"): node = "brannoc.quest"
			elif G.q("something_finished") == 1 and "hern" in G.s.hours and "orrin" in G.s.hours: G.quest("something_finished", 2); return
			else: node = "brannoc.talk"
		"odile":
			if G.q("unanswered") == 0 and seen("odile.talk") and G.q("mother_of_may") >= 1: node = "unanswered.start"
			elif G.q("unanswered") == 2: node = "unanswered.odile"
			else: node = "odile.talk"
		"death": node = "death.chapel"
		"cupbearer": node = "waiting.cupbearer" if once("waiting.cupbearer") else "waiting.cupbearer_again"
		"chamberlain": node = "waiting.chamberlain" if not G.flag("item_seal_chamberlain") else ""
		"ines": node = "letter.ines" if G.q("letter_eventually") == 0 else ""
		"mistress": node = "choir.meet" if G.q("choir_under_ice") == 0 else "choir.end" if G.q("choir_under_ice") == 2 else ""
		"gardener": node = "gardener.meet" if G.q("gardeners_apology") == 0 else "gardener.knife" if G.q("gardeners_apology") == 2 else ""
		"tibb": node = "tea.start" if G.q("tea_at_battle") == 0 else "tea.done" if G.q("tea_at_battle") == 2 else ""
		"sabbas": node = "shade.meet"
		"private": node = "ling.soldier"
		"spearman": node = "ling.spear"
		"watchman", "beekeeper", "dog", "lovers", "midwife", "footman": node = "ling." + w
		"trader": G.dir.bark("trader.greet", 4.0, n); G.ui.open("shop", "trader"); return
	if node == "":
		G.dir.bark({"villager_f1": "villager.", "villager_f2": "villager.", "villager_m1": "villager.", "villager_m2": "villager.", "villager_m3": "villager.", "baker": "villager."}.get(w, w + ".") + ("before" if pr < 6 else "snow" if fd >= 6 else "amber") if w.begins_with("villager") or w == "baker" else w + ".greet", 2.0, n); return
	G.s.seen["node:" + node] = 1; await G.dir.play(node, n); await _after(w, node, n)

func _pell() -> String:
	var k := G.q("nine_forever"); if k == 0 and G.q("first_funeral") >= 9: return "nine.start"
	if k == 1: for q in [["orrin", "nine.snow"], ["maelis", "nine.petal"], ["halcyon", "nine.stone"]]: if q[0] in G.s.hours and once(q[1]): return q[1]
	if k == 1 and not once("nine.snow") and not once("nine.petal") and not once("nine.stone"): return "nine.done"
	return "pell.talk"

func _after(w: String, node: String, _n: Npc) -> void:
	match node:
		"prologue.pell": G.quest("prologue", 3)
		"prologue.tansy": G.quest("prologue", 4)
		"amber.tansy": G.quest("first_funeral", 2); lesson("wards")
		"bread.tobin": G.quest("warm_bread", 2)
		"waiting.cupbearer": G.set_flag("braziers"); G.main.refresh_things(); lesson("braziers")
		"duel.dawn": if int(G.flag("duel_end")) == 3: for q in Npc.list: if q.who.begins_with("duellist"): Vfx.leaves(q.chest(), "gold", 40); Vfx.dissolve(q.body, "gold", 2.0); q.node = ""
	var k: String = G.main.after_talk; G.main.after_talk = ""
	match k:
		"smithing": G.ui.open("smith")
		"stillroom": G.ui.open("still")
		"gemcraft": G.ui.open("gems")
		"respec": Skills.respec(); G.toast("Every point returned", "good"); G.ui.open("skills")
		"arena": G.ui.open("arena")
	G.main.refresh_things(); if w == "": pass

# ------------------------------------------------------------------ Ashgrove
func can_restore() -> bool: return G.q("kept_ground") >= 1
func restore(k: String) -> bool:
	var S: Dictionary = SANCT[k]; if not G.test(S.g) or G.s.pennies < S.cost: return false
	for m in S.need: if int(G.s.mats.get(m, 0)) < S.need[m]: return false
	for m in S.need: G.s.mats[m] -= S.need[m]
	G.s.pennies -= S.cost; G.s.sanct[k] = 1; await G.ui.black(1.0, 0.5); Snd.ui("build"); await get_tree().create_timer(1.6).timeout; for t in Thing.list: if t.kind == "sanct" and t.skey() == k: t.refresh()
	G.bus.stats.emit(); G.ui.black(0.0, 0.8); G.ui.banner(S.name, "Restored"); Snd.ui("quest_done"); Skills.gain(Skills.xp_for(G.s.lvl) * 0.15); G.save(); if G.s.sanct.size() >= SANCT.size(): G.quest("kept_ground", 9)
	return true

func settle_sanct(t: Thing, k: String) -> void:
	var w: String = SANCT[k].who; if w == "" or t.parts_.has("npc") and is_instance_valid(t.parts_.npc): return
	if not G.region or not G.region.data.marks.has("ash_" + k): return
	var n := Npc.make(w, w, {title = Tale.who(w), node = "x"}); G.main.stage.add_child.call_deferred(n); await n.ready; if is_instance_valid(n) and is_instance_valid(t): n.set_meta("thing", t); var m := G.region.mark("ash_" + k); n.place(m.origin - m.basis.z * 1.5 + Vector3(0, 0.05, 0), m.basis.get_euler().y); t.parts_.npc = n
	if k == "chapel" and is_instance_valid(t): var d := Npc.make("death", "death", {title = "Death", node = "x"}); G.main.stage.add_child.call_deferred(d); await d.ready; if is_instance_valid(d) and is_instance_valid(t): d.set_meta("thing", t); var m := G.region.mark("ash_chapel"); d.place(m * Vector3(-2.8, 0.05, -0.8), m.basis.get_euler().y + PI * 0.2)

func fire_ready() -> bool: return G.flag("wren_with") and G.s.fires.size() < 4 and G.hours() > G.s.fires.size() and G.q("first_funeral") >= 9
func fireside() -> void:
	var n: int = G.s.fires.size() + 1; await G.dir.play("fire%d" % n); G.s.fires.append("fire%d" % n)
	if n == 4: G.main.give("elspeth")
	G.main.rest("way_ashgrove"); G.toast("Wren sits a little closer", "good"); if G.wren: G.wren.refresh() if G.wren.has_method("refresh") else null

func whisper(id: String) -> void:
	var k := id.trim_prefix("whisper_"); var node := "whisper.%s%s" % [WHISPER.get(k.left(1), "hart"), k.substr(1)]; G.dir.bark(node); Skills.gain(Skills.xp_for(G.s.lvl) * 0.06); G.s.seen["node:" + node] = 1; var set_ = G.s.stones.filter(func(x): return String(x).begins_with("whisper_" + k.left(1))).size(); G.toast("Whisperstone %d of 5" % set_, "secret")
	get_tree().create_timer(9.0, false).timeout.connect(func(): _wren_says("wren.whisper", 0.5, 60.0))
	if set_ == 5: Snd.ui("secret"); G.s.points += 1; G.toast("A whole story told. +1 ability point", "good")
	if G.s.stones.size() >= 25 and not G.done("all_stones"): G.mark("all_stones"); G.main.give("candle")

func read(id: String, kind: String) -> void:
	if kind == "lucan_letter": var n := int(id.right(1)); G.dir.bark("lucan.letter%d" % n); G.toast("Lucan's letter %d of 6" % n, "secret"); Skills.gain(40.0 * n); if n == 6 or G.s.letters.size() >= 6: G.main.give("lucans_oath")
	if kind == "lucan_letter": return
	if not id in G.s.lore: G.s.lore.append(id); Skills.gain(15.0 + 4.0 * G.s.lvl)
	var b: Dictionary = Lore.BOOK.get(id, {}); if b: G.ui.read(b.name, b.get("by", ""), b.text, b.get("look", "paper"))

func use_other(t: Thing, h: Hero) -> void:
	match t.kind:
		"ward":
			if Foe.list.any(func(f): return f.alive() and f.zone == t.it.get("zone", "") and f.dist(t) < 30.0): G.toast("The Gilded still hold this ward", "info"); Snd.ui("deny"); return
			h.face(t.global_position); h.go("use"); h.body.play("chop_2h", {speed = 1.1}); await get_tree().create_timer(0.6, false).timeout; ward(t); h.go("move")
		"bell": h.face(t.global_position); h.body.play_upper("interact"); bell(t)
		"key": t._done(); t.visible = false; h.body.play_upper("pick_up"); Snd.ui("loot"); G.toast(t.it.get("name", "Found it"), "item"); G.quest(t.it.quest, int(t.it.step)); if t.it.has("item"): G.set_flag("item_" + t.it.item, 1)
		"super": await _super(t)

func _super(t: Thing) -> void:
	var id: String = t.it.boss; t.reach = 0.0; Snd.ui("bell_wrong"); G.cam.shake(0.8); Vfx.shock(t.global_position, 12.0, "soul", true); G.quest({"unpaid_toll": "unpaid_toll", "grandmother_moth": "moth", "first_grave": "first_grave"}[id], 1); G.dir.bark({"unpaid_toll": "unpaid.intro", "grandmother_moth": "moth.intro", "first_grave": "firstgrave.intro"}[id]); await get_tree().create_timer(2.0, false).timeout; var f := boss(id, t.global_position, G.hero.facing + PI, {lv = maxi(G.s.lvl, int(t.it.get("lv", 16)))}); Vfx.appear(f.body, 1.2)

# ------------------------------------------------------------------ talk on the road, and teaching
var was_fight := false
var low_t := 0.0
var near_t := 0.0
func _wren_says(n: String, chance: float, cd: float) -> void: if G.main.with_wren() and randf() < chance: G.dir.bark(n, cd)
func _notice() -> void:
	var h: Hero = G.hero; var f: bool = h.fighting() and Foe.list.any(func(e): return e.alive() and e.awake and e.team == 1 and not e.war and e.dist(h) < 24.0)
	if f and not was_fight: _wren_says("wren.fight_boss" if Foe.list.any(func(e): return e.boss and e.awake and e.alive()) else "wren.fight_start", 0.45, 50.0)
	was_fight = f; low_t -= 0.3; near_t -= 0.3
	if f and low_t <= 0.0 and h.hp < h.max_hp * 0.28 and not h.dead: low_t = 40.0; G.dir.bark("wren.fight_low" if G.main.with_wren() and randf() < 0.7 else "hollis.low", 30.0)
	if f or near_t > 0.0 or not G.main.with_wren(): return
	near_t = 1.2; for t: Thing in Thing.list: if t.shown and not t.used and t.global_position.distance_squared_to(h.global_position) < 170.0:
		match t.kind:
			"dig": if h.dist(t) < 5.0 and G.s.seen.get("told_dig", 0) < 6: G.s.seen["told_dig"] = int(G.s.seen.get("told_dig", 0)) + 1; near_t = 90.0; _wren_says("wren.dig" if randf() < 0.5 else "wren.secret", 1.0, 80.0); return
			"whisperstone", "super": if G.s.seen.get("told_secret", 0) < 6: G.s.seen["told_secret"] = int(G.s.seen.get("told_secret", 0)) + 1; near_t = 120.0; _wren_says("wren.secret", 1.0, 100.0); return
			"npc": if t.it.get("who", "") in ["trader", "finch"] and once("wren.shop"): G.s.seen["node:wren.shop"] = 1; near_t = 60.0; _wren_says("wren.shop", 1.0, 60.0); return
func _chatter() -> void:
	_notice()
	hint_t -= 0.3; if hint_t > 0.0 or not G.main.with_wren() or G.hero.fighting() or G.dir.bark_t > 0.0: return
	hint_t = randf_range(50.0, 95.0); var r: String = G.s.region; var after: bool = Main.PLACES[r].get("hour", "") in G.s.hours; var a: String = {"amberwold": "wren.amberwold_snow" if after else "wren.amberwold", "waiting": "wren.waiting_dawn" if after else "wren.waiting", "overbloom": "wren.overbloom_quiet" if after else "wren.overbloom", "glassnoon": "wren.glassnoon_night" if after else "wren.glassnoon", "stillwater": "wren.stillwater"}.get(r, "wren.idle")
	if G.main.is_ash(G.hero.global_position): a = "wren.ashgrove"
	if randf() < 0.3: for c in ["chat.names", "chat.hat", "chat.afraid", "chat.book", "chat.cake", "chat.job", "chat.birds", "chat.queen"]: if once(c): G.s.seen["node:" + c] = 1; road_talk(c); return
	G.dir.bark(a)

## A short exchange while walking: every line in turn, without stopping play.
func road_talk(n: String) -> void:
	for l in Tale.nodes[n].lines: if l.t == "say" and (l.cond == "" or G.test(l.cond)): G.dir.bark_q.append([l, null])

## Somebody has been writing on Hollis's gravestone, and Wren has seen it.
func stone() -> void:
	while G.ui.page: await get_tree().process_frame
	await get_tree().create_timer(0.7, false).timeout; if not G.main.playing or G.dir.on or not G.main.with_wren(): return
	for q in [[1, "stone.first"], [8, "stone.more"], [18, "stone.full"]]:
		if G.s.epitaph.size() >= q[0] and once(q[1]): G.s.seen["node:" + q[1]] = 1; road_talk(q[1]); return

func lesson(id: String) -> void: G.bus.lesson.emit(id)
func _lesson(id: String) -> void:
	if id in G.s.lessons or G.bot: return
	G.s.lessons.append(id); G.ui.lesson(id)
