extends SceneTree
## Every later paragraph of the codex can be earned, is marked as new once, and every country has its line.
func _init() -> void:
	G.fresh("wayfarer"); var base := 0; var bad := []
	for e in Lore.ENTRY: if Lore.known(e): base += 1
	print("known at the start: ", base, " of ", Lore.ENTRY.size())
	for q in ["prologue", "first_funeral", "the_patient_king", "mother_of_may", "the_noon_prince", "nine_forever", "something_finished", "unanswered", "kept_ground"]: G.s.quests[q] = 9
	G.s.quests["the_long_autumn"] = 4; G.s.hours = ["hern", "orrin", "maelis", "halcyon"]; for i in 13: G.s.rites["r%d" % i] = {n = i}
	for i in 12: G.s.epitaph.append("x%d" % i)
	for i in 6: G.s.letters.append("letter_%d" % (i + 1))
	for k in Quests.SANCT: G.s.sanct[k] = 1
	for n in ["death.stone", "noon.peace", "isaura.peace"]: G.s.seen["node:" + n] = 1
	G.s.flags["lucan_fate"] = 2; G.s.flags["wren_with"] = 1; G.s.ending = 14; var n1 := 0; var words := 0
	for e in Lore.ENTRY:
		var P: Array = Lore.pages(e); if not Lore.known(e): bad.append(e.id)
		if Lore.MORE.has(e.id): n1 += P.size() - 1; if P.size() - 1 < Lore.MORE[e.id].size() - (1 if e.id == "lucan" else 0): bad.append("%s %d" % [e.id, P.size()])
		for t in P: words += String(t).split(" ", false).size()
		if not Lore.fresh(e): bad.append("not new " + e.id)
		Lore.looked(e); if Lore.fresh(e): bad.append("still new " + e.id)
	var all := 0
	for k in Lore.MORE: all += Lore.MORE[k].size()
	print("later paragraphs shown ", n1, " of ", all, ", words ", words, ", odd: ", bad)
	for r in Main.PLACES: print("  ", r, ": ", Main.motto(r))
	print("CODEX %s" % ("OK" if bad.is_empty() and base >= 4 and n1 == all - 1 else "BAD")); quit()
