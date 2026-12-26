class_name Epitaph
## What is written on Hollis's gravestone. He cut the first lines himself. The others appear once he has earned them, and nobody has ever seen by whose hand.

const OWN := "who dug this himself\nand was not consulted\nabout the timing"
const LINES := {
	"woke": "It did not take.",
	"tansy": "Gave Mother Tansy the last word.\nShe had earned it.",
	"hern": "Let the leaves finish falling.",
	"orrin": "Told a patient king\nthat it was his turn.",
	"maelis": "Pruned the spring,\nbecause she asked him to.",
	"halcyon": "Showed the sun the way down.",
	"lucan_kill": "Remembered his murderer's whole name\nand said it properly.",
	"lucan_spare": "Forgave his own murderer,\nwhich is more than anybody asked.",
	"husks": "Put a hundred restless things to rest.\nSome of them said thank you.",
	"husks_more": "Then four hundred more.\nHe lost count. The stone did not.",
	"parry": "Met fifty blows halfway,\nand was civil about it.",
	"combo": "Once landed fifty blows in one breath\nand hoped that nobody was looking.",
	"died": "Died ten times that we know of.\nGot up ten times that we know of.",
	"dug": "Could never walk past\nloose earth.",
	"rites": "Buried five of them properly.\nIt is harder than it looks.",
	"rites_all": "Left nobody waiting.",
	"fires": "Sat up four nights with a friend\nand said the difficult things.",
	"roof": "Mended a roof or two.",
	"home": "Found a ruin.\nLeft a home.",
	"stones": "Listened to every stone\nthat had something to say.",
	"letters": "Read another man's letters. All six.\nHe was sorry afterwards.",
	"callings": "Never could decide\nwhat to be when he grew up.",
	"bell": "Rang for trouble ten times\nand answered it himself.",
	"great": "Opened three graves\nthat should have been left alone.",
	"pell": "Measured a boy against a door\nuntil there was something to measure.",
	"bread": "Is owed a loaf in Harrowdene\nfor as long as there is flour.",
	"duel": "Settled a duel at dawn,\nonly three hundred years late.",
	"choir": "Stayed to hear the end of the song.",
	"tea": "Took tea between two armies\nand did not spill.",
	"walked": "Walked twenty miles in one coat.",
	"pennies": "Died with money in his pocket,\nwhich is poor planning.",
	"trade": "Was the best gravedigger alive.\nIt was a short list.",
	"hens": "Was never forgiven\nby the hens of Harrowdene.",
	"crows": "The crows knew his step.\nThey left anyway.",
	"hard": "Took the hard road.\nNobody had asked him to.",
	"again": "Did the whole year twice.",
	"end_1": "Walked a friend to the end of the road\nand kept the lantern lit.",
	"end_2": "Sat down in a tall chair\nso that somebody else could get up.",
	"end_3": "Put down his spade.\nThe leaves have not stopped since."}

static func stat(k: String) -> float: return float(G.s.stat.get(k, 0))

static func earned(k: String) -> bool:
	match k:
		"woke": return G.q("first_funeral") >= 1
		"tansy": return G.q("first_funeral") >= 9
		"hern", "orrin", "maelis", "halcyon": return k in G.s.hours
		"lucan_kill": return int(G.flag("lucan_fate")) == 1
		"lucan_spare": return int(G.flag("lucan_fate")) == 2
		"husks": return stat("kills") >= 100
		"husks_more": return stat("kills") >= 500
		"parry": return stat("parries") >= 50
		"combo": return stat("best") >= 50
		"died": return stat("deaths") >= 10
		"dug": return stat("dug") >= 10
		"rites": return G.s.rites.size() >= 5
		"rites_all": return G.s.rites.size() >= 13
		"fires": return G.s.fires.size() >= 4
		"roof": return _built() >= 3
		"home": return _built() >= Quests.SANCT.size()
		"stones": return G.s.stones.size() >= 25
		"letters": return G.s.letters.size() >= 6
		"callings": return G.s.callings.size() >= 6
		"bell": return int(G.s.arena.get("best", 0)) >= 10
		"great": return G.q("unpaid_toll") >= 9 and G.q("moth") >= 9 and G.q("first_grave") >= 9
		"pell": return G.q("nine_forever") >= 9
		"bread": return G.q("warm_bread") >= 9
		"duel": return G.q("duel_at_dawn") >= 9
		"choir": return G.q("choir_under_ice") >= 9
		"tea": return G.q("tea_at_battle") >= 9
		"walked": return stat("steps") >= 32000.0
		"pennies": return int(G.s.pennies) >= 3000
		"trade": return int(G.s.lvl) >= 20
		"hens": return stat("hens") >= 12
		"crows": return stat("crows") >= 40
		"hard": return G.s.diff == G.DIFF.keys()[-1] and G.hours() >= 2
		"again": return int(G.s.ng) >= 1
		"end_1", "end_2", "end_3": return int(G.flag("ending")) == int(k.right(1))   # only while the ending is being told
	return false

static func _built() -> int: return G.s.sanct.values().filter(func(v): return int(v) > 0).size()

## The next line that has been earned and is not on the stone yet.
static func next() -> String:
	for k in LINES: if not k in G.s.epitaph and earned(k): return k
	return ""

static func carve(k: String) -> void:
	G.s.epitaph.append(k); Snd.ui("carve"); G.toast(("Somebody has been at your gravestone: " if G.s.epitaph.size() == 1 else "On your gravestone: ") + LINES[k].replace("\n", " "), "rite")

## The whole stone, in the order in which it was written. At the very end everything that is still owed is written at once.
static func lines(finish := false) -> Array:
	var out := []; for k in G.s.epitaph: if LINES.has(k): out.append(LINES[k])
	if finish: for k in LINES: if not k in G.s.epitaph and earned(k): out.append(LINES[k])
	return out
