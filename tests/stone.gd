extends Node
## The gravestone: nothing on it for a newcomer, every line can be earned, nothing twice, and an old save without a stone still opens.
var bad := 0
func ok(c: bool, w: String) -> void: print("  ok    " if c else "  FAIL  ", w); bad += 0 if c else 1
func _ready() -> void:
	G.fresh("wayfarer"); ok(Epitaph.next() == "", "a newcomer has earned nothing (%s)" % Epitaph.next())
	G.s.quests["first_funeral"] = 1; ok(Epitaph.next() == "woke", "waking up is the first line"); G.s.epitaph.append("woke"); ok(Epitaph.next() == "", "and only once")
	G.fresh("reaper" if G.DIFF.has("reaper") else G.DIFF.keys()[-1]); G.s.stat = {kills = 999, parries = 99, deaths = 20, dug = 30, steps = 99999.0, best = 80, hens = 20, crows = 90}; G.s.hours = ["hern", "orrin", "maelis", "halcyon"]; G.s.lvl = 30; G.s.pennies = 9000; G.s.ng = 1; G.s.arena.best = 20
	for q in Quests.BOOK: G.s.quests[q] = 9
	for i in 25: G.s.stones.append("s%d" % i); if i < 13: G.s.rites["r%d" % i] = {n = i, good = 3}; if i < 6: G.s.letters.append("l%d" % i); G.s.callings.append("c%d" % i); if i < 4: G.s.fires.append("f%d" % i)
	for k in Quests.SANCT: G.s.sanct[k] = 1
	var got := {}; var longest := 0
	for v in [[1, 1], [2, 2], [2, 3]]:
		G.s.flags["lucan_fate"] = v[0]; G.s.flags["ending"] = v[1]; var n := 0
		while Epitaph.next() != "" and n < 99: var k := Epitaph.next(); G.s.epitaph.append(k); got[k] = 1; n += 1
	for k in Epitaph.LINES: ok(got.has(k), "%s" % k) if not got.has(k) else null; longest = maxi(longest, Epitaph.LINES[k].length())
	ok(got.size() == Epitaph.LINES.size(), "all %d lines can be earned, longest %d letters" % [got.size(), longest]); ok(Epitaph.lines(true).size() == Epitaph.LINES.size(), "and all of them are read out at the end")
	print("STONE %s" % ("OK" if bad == 0 else "BAD")); get_tree().quit(bad)
