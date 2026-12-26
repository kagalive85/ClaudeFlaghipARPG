extends Node
## Every side story, rite, building, fireside, whisperstone, letter and great foe, tried one after another in a finished world.
var main: Main
var bad := []
var good := 0
var t0 := 0.0
var pick := 0

func ok(c: bool, what: String) -> void:
	if c: good += 1; print("  ok    ", what)
	else: bad.append(what); print("  FAIL  ", what)

func _ready() -> void:
	G.bot = true; main = load("res://src/main.tscn").instantiate(); add_child(main); load("res://tests/lens.gd").watch(G.dir); process_mode = Node.PROCESS_MODE_ALWAYS; G.bot_pick = _pick
	G.fresh("wayfarer"); main.start_kit(); G.s.lvl = 24; for q in ["prologue", "first_funeral", "the_patient_king", "mother_of_may", "the_noon_prince"]: G.s.quests[q] = 9
	G.s.hours = ["hern", "orrin", "maelis", "halcyon"]; G.s.flags = {wren_with = 1, peace = 1}; G.s.scythe = true; G.s.pennies = 9000; G.s.quests["kept_ground"] = 1; for m in Items.MATS: G.s.mats[m] = 200
	var only: String = Boot.args.get("only", ""); var parts := ["ashgrove", "amberwold", "waiting", "overbloom", "glassnoon", "evergold", "supers", "rest"]; if only != "": parts = Array(only.split(","))
	for p in parts: print("== ", p); await call("_" + p)
	print("SIDE %s  %d ok, %d failed %s" % ["OK" if bad.is_empty() else "BAD", good, bad.size(), bad]); print("LENSES ", load("res://tests/lens.gd").n); print("WALKDONE"); get_tree().quit(0 if bad.is_empty() else 1)

var asked := 0
## The first question of a talk gets the wanted answer; after that work down the list, so no talk goes round for ever.
func _pick(C: Array) -> int: asked += 1; return clampi(pick + asked - 1, 0, C.size() - 1)
func wait(s: float) -> void: await get_tree().create_timer(s, false).timeout
func calm() -> void:
	var k := 0.0; while (G.dir.on or G.busy > 0 or main.loading) and k < 25.0: await get_tree().process_frame; k += get_process_delta_time()
	if k >= 25.0: ok(false, "still busy after a minute: scene %s node %s busy %d loading %s" % [G.dir.on, G.dir.node, G.busy, main.loading])
func to(region: String, mark := "") -> void:
	if G.s.region != region or G.hero == null: await main.travel(region, mark); await main.quests.after_travel()
	elif mark != "": main.put_hero(main.stage_mark(mark))
	await calm(); await wait(0.5)
func near(p: Vector3) -> void: G.hero.global_position = p + Vector3(0.9, 0.2, 0.9); G.hero.velocity = Vector3.ZERO; G.hero.fall_from = p.y; await wait(0.12)
func who(w: String) -> Npc:
	for n in Npc.list: if n.who == w and n.shown: return n
	return null
func talk(w: String, choice := 0) -> bool:
	pick = choice; asked = 0; var n := who(w); if n == null: ok(false, "nobody called %s in %s" % [w, G.s.region]); return false
	await near(n.global_position); await main.quests.talk(n); await calm(); await wait(0.2); return true
func thing(id: String) -> Thing:
	for t in Thing.list: if t.id == id: return t
	return null
func use(id: String) -> bool:
	var t := thing(id); if t == null: ok(false, "no thing %s in %s" % [id, G.s.region]); return false
	await near(t.global_position); if not t.can(): ok(false, "%s cannot be used" % id); return false
	await t.use(G.hero); await calm(); await wait(0.3); return true
func fell_all(r := 90.0, secs := 60.0) -> void:
	var k := 0.0; var B = main.boss_foe
	while k < secs:
		if int(k * 5.0) % 50 == 0: print("    %.0f s: %s, hero %.0f dead %s" % [k, Foe.list.filter(func(f): return is_instance_valid(f) and f.alive()).map(func(f): return "%s %s %.0f/%.0f d%.0f min %.0f" % [f.kind_id, f.st, f.hp, f.max_hp, G.hero.dist(f), f.min_hp]).slice(0, 5), G.hero.hp, G.hero.dead])
		var L := Foe.list.filter(func(f): return is_instance_valid(f) and f.alive() and not f.scene_only and f.team == 1 and not f.war and (f.awake or f.boss) and G.hero.dist(f) < r); if L.is_empty(): break
		G.hero.hp = G.hero.max_hp; G.hero.inv = 1.0; for f in L: if f.st == "hidden": f.st = "idle"
		Hits.strike(G.hero, L[0], {mul = L[0].max_hp * 0.12 / G.hero.power(), poise = 20.0}); await wait(0.2); k += 0.2
	if B and is_instance_valid(B) and B.alive(): print("    stopped at %.1f s with %s still up: %s hp %.0f/%.0f min %.0f d%.0f at %s scene %s team %d war %s awake %s hold %s; hero at %s dead %s, busy %d scene %s" % [k, B.kind_id, B.st, B.hp, B.max_hp, B.min_hp, G.hero.dist(B), B.global_position, B.scene_only, B.team, B.war, B.awake, B.hold_ai, G.hero.global_position, G.hero.dead, G.busy, G.dir.node])
	else: print("    done at %.1f s; the boss: %s" % [k, "gone" if not is_instance_valid(B) else ("dead" if B.dead else "out of the world")])

func _ashgrove() -> void:
	await to("amberwold", "ash_forge"); for k in Quests.SANCT: ok(await main.quests.restore(k), "rebuild the " + k)
	await wait(1.0); await calm(); ok(G.q("kept_ground") == 9, "Ashgrove finished")
	for k in ["chapel", "still", "library", "ring"]: print("  to ", k); main.put_hero(main.stage_mark("ash_" + k)); main.quests.tick(); print("  ticked ", G.dir.node); await calm(); await wait(0.3)
	for w in ["brannoc", "odile", "nettle", "finch", "isaura", "death", "pell"]: ok(await talk(w), "talk to " + w)
	for i in 4: ok(main.quests.fire_ready(), "fire %d ready" % (i + 1)); await main.quests.fireside(); await calm()
	ok(G.s.fires.size() == 4, "four firesides"); ok(G.s.bag.any(func(i): return i.get("uniq", "") == "elspeth"), "Elspeth's gift")

func _amberwold() -> void:
	await to("amberwold", "tansy_bed"); await talk("baker"); ok(G.q("warm_bread") == 1, "warm bread begun"); await wait(0.3); await talk("tobin"); ok(G.q("warm_bread") == 2 and G.s.rites.has("tobin"), "Tobin's rite"); await talk("baker"); ok(G.q("warm_bread") == 9, "warm bread done")
	await talk("duellist_a"); ok(G.q("duel_at_dawn") == 1, "duel begun"); await talk("duellist_a", 1); ok(G.q("duel_at_dawn") >= 9 or G.flag("duel_end"), "duel ended (%s, %d)" % [G.flag("duel_end"), G.q("duel_at_dawn")])
	for w in ["spearman", "midwife", "dog"]: await talk(w); ok(G.s.rites.has(w), "rite: " + w)
	for i in 5: await talk("pell"); 
	ok(G.q("nine_forever") == 9, "nine forever done (%d)" % G.q("nine_forever"))
	for w in ["villager_f1", "villager_m2", "trader"]: await talk(w)
	if int(G.s.sanct.get("forge", 0)) == 0: await main.quests.restore("forge"); await wait(0.5)
	await talk("brannoc"); await talk("brannoc"); ok(G.q("something_finished") >= 1, "Brannoc's sword begun"); await talk("brannoc"); ok(G.q("something_finished") >= 2, "Brannoc has what he needs"); main.put_hero(main.stage_mark("ash_forge")); main.quests.tick(); await calm(); await wait(0.5); ok(G.q("something_finished") == 9, "the sword is finished")
	if int(G.s.sanct.get("chapel", 0)) == 0: await main.quests.restore("chapel"); await wait(0.5)
	await talk("odile"); await talk("odile"); ok(G.q("unanswered") == 1, "Odile asks")
	await things()

func things() -> void:
	var n := {}; for t in Thing.list.duplicate(): if is_instance_valid(t) and t.kind in ["whisperstone", "lore", "lucan_letter", "herb", "dig", "chest", "waystone"] and t.shown and t.can():
		await near(t.global_position); await t.use(G.hero); await calm(); n[t.kind] = int(n.get(t.kind, 0)) + 1; if G.ui.page: G.ui.close()
	print("  used ", n)

func _waiting() -> void:
	await to("waiting"); await talk("ines"); ok(G.q("letter_eventually") == 1, "Ines's letter"); await talk("mistress"); ok(G.q("choir_under_ice") == 1, "choir begun")
	for i in 4: await use("ice_bell_%d" % i)
	ok(G.q("choir_under_ice") == 2, "bells rung"); await talk("mistress"); ok(G.q("choir_under_ice") == 9 and G.s.rites.has("choir"), "choir at rest")
	for w in ["watchman", "lovers"]: await talk(w); ok(G.s.rites.has(w), "rite: " + w)
	await things()
func _overbloom() -> void:
	await to("overbloom"); await talk("gardener"); ok(G.q("gardeners_apology") == 1, "gardener begun"); await use("prune_knife"); ok(G.q("gardeners_apology") == 2, "knife found"); await talk("gardener"); ok(G.q("gardeners_apology") == 9 and G.s.rites.has("gardener"), "gardener at rest")
	await talk("beekeeper"); ok(G.s.rites.has("beekeeper"), "rite: beekeeper")
	if G.q("unanswered") == 0: G.quest("unanswered", 1)
	main.put_hero(main.stage_mark("mercy_shrine")); main.quests.tick(); await calm(); ok(G.q("unanswered") == 2, "the shrine answered"); await things()
	await to("amberwold", "ash_chapel"); if int(G.s.sanct.get("chapel", 0)) == 0: await main.quests.restore("chapel"); await wait(0.5)
	await talk("odile"); ok(G.q("unanswered") == 9, "Odile answered")
func _glassnoon() -> void:
	await to("glassnoon"); await talk("tibb"); ok(G.q("tea_at_battle") == 1, "tea begun"); await use("tea_chest"); ok(G.q("tea_at_battle") == 2, "tea chest"); await talk("tibb"); ok(G.q("tea_at_battle") == 9, "tea served")
	if G.q("letter_eventually") == 0: G.quest("letter_eventually", 1)
	if int(G.s.sanct.get("ring", 0)) == 0: await talk("isaura"); ok(G.q("letter_eventually") == 9, "letter delivered")
	await talk("sabbas"); ok(G.s.rites.has("sabbas"), "rite: sabbas"); await talk("private"); ok(G.s.rites.has("private"), "rite: private"); await talk("corvane"); await things()
func _evergold() -> void:
	G.s.quests["the_long_autumn"] = 3; await to("evergold"); await talk("footman"); ok(G.s.rites.has("footman"), "rite: footman"); await things()
func _supers() -> void:
	for q in [["unpaid_toll", "drowned_bell"], ["grandmother_moth", "moth_ring"], ["first_grave", "grave_ring"]]:
		G.s.lvl = maxi(G.s.lvl, 28); await to("amberwold", q[1]); await use("super_" + q[0]); for i in 7: G.hero.hp = G.hero.max_hp; G.hero.inv = 1.0; await wait(0.5)   # a beginner in starting clothes would not live to see the test begin
		ok(main.boss_foe != null, q[0] + " rises"); await fell_all(120.0, 90.0); await wait(4.5); await calm(); ok(q[0] in G.s.trophies, q[0] + " falls")
func _rest() -> void:
	print("  rites %d, stones %d, letters %d, lore %d, trophies %s, bag %d, level %d" % [G.s.rites.size(), G.s.stones.size(), G.s.letters.size(), G.s.lore.size(), G.s.trophies, G.s.bag.size(), G.s.lvl]); print("  unique things: ", G.s.bag.filter(func(i): return i.get("uniq", "") != "").map(func(i): return i.uniq)); print("  sounds missing: ", Snd.lost.size())
	if Boot.args.has("only"): return
	ok(G.s.rites.size() == 12, "all twelve rites of the side stories (the thirteenth is Tansy's, in the main story)"); ok(G.s.stones.size() == 25, "all whisperstones"); ok(G.s.letters.size() == 6, "all letters")
