class_name Skills
## The three paths, their abilities and passives, the callings, and the trades.

## id -> path, tier (points needed in the path), cost in breath, cooldown, and what each rank says.
const AB := {
	"harrow": {name = "Harrow", path = "might", need = 0, cost = 24, cd = 7, ranks = ["A splitting shockwave throws foes into the air. 180% damage.", "The furrow is longer and wider. 240% damage.", "Three furrows fan out. 300% damage."]},
	"hook": {name = "Sexton's Hook", path = "might", need = 3, cost = 18, cd = 6, ranks = ["Chain a foe and haul it to you. 130% damage.", "The hook pierces and brings two. 170% damage.", "Hooked foes land staggered. 220% damage."]},
	"ironwake": {name = "Ironwake", path = "might", need = 6, cost = 26, cd = 9, ranks = ["A shoulder charge that ploughs a crowd. 200% damage.", "The charge cannot be stopped. 260% damage.", "Ends in a quake that knocks foes down. 340% damage."]},
	"bellow": {name = "Bellow", path = "might", need = 10, cost = 28, cd = 18, ranks = ["Stagger everything near you. 25% less damage taken for 8 seconds.", "35% less damage, and 15% more dealt.", "50% less damage, 25% more dealt, 12 seconds."]},
	"cairnfall": {name = "Cairnfall", path = "might", need = 15, cost = 40, cd = 16, ranks = ["Leap, and land like a tomb. 380% damage in a wide ring.", "Leaves a ring of standing stones. 480% damage.", "The ground answers twice. 620% damage."]},
	"leafstep": {name = "Leafstep", path = "finesse", need = 0, cost = 18, cd = 5, ranks = ["Dash through foes and leave cutting leaves. 150% damage.", "Two charges. 180% damage.", "The leaves linger and bleed. 230% damage."]},
	"thorns": {name = "Fan of Thorns", path = "finesse", need = 3, cost = 18, cd = 5, ranks = ["Seven thrown blades. 55% damage each.", "Nine blades that pierce. 65% each.", "Twelve blades, and all of them bleed. 75% each."]},
	"snare": {name = "Snare", path = "finesse", need = 6, cost = 22, cd = 10, ranks = ["A root trap holds foes, then bursts. 240% damage.", "Holds longer. 300% damage.", "Leaves a second trap where it burst. 360% damage."]},
	"quills": {name = "Rain of Quills", path = "finesse", need = 10, cost = 32, cd = 14, ranks = ["A volley falls for three seconds. 420% damage in all.", "Wider, and foes are slowed. 540% damage.", "The rain follows your target. 700% damage."]},
	"cuts": {name = "Thousand Cuts", path = "finesse", need = 15, cost = 40, cd = 20, ranks = ["Vanish and strike everything nearby. 450% damage.", "Ends with a finishing blow on the weakest. 560% damage.", "Kills give back half the cost. 720% damage."]},
	"ember": {name = "Emberbrand", path = "sorcery", need = 0, cost = 20, cd = 4, ranks = ["Brand a foe. Cast again to detonate it. 200% damage and burning.", "The blast is wider. 260% damage.", "Detonation brands everyone it touches. 320% damage."]},
	"rime": {name = "Rimeshard", path = "sorcery", need = 3, cost = 24, cd = 8, ranks = ["A line of ice bursts from the ground and freezes. 190% damage.", "Longer line. 250% damage.", "Frozen foes shatter for double. 320% damage."]},
	"storm": {name = "Stormcall", path = "sorcery", need = 6, cost = 26, cd = 7, ranks = ["Lightning leaps between four foes. 170% damage each.", "Six foes. 210% each.", "Eight foes, and it can return. 260% each."]},
	"ward": {name = "Mourning Ward", path = "sorcery", need = 10, cost = 30, cd = 18, ranks = ["A shell drinks damage up to a third of your health, then bursts.", "Up to half your health. The burst freezes.", "Up to two thirds. What it drinks comes back as breath."]},
	"star": {name = "Last Light", path = "sorcery", need = 15, cost = 50, cd = 24, ranks = ["Call down a star. 700% damage.", "Burns the ground it lands on. 880% damage.", "A second, smaller star follows. 1100% damage."]}}

const PASSIVE := {
	"sturdy": {name = "Sturdy Stock", path = "might", need = 0, max = 3, txt = "+8% health per rank."}, "edge": {name = "Whetstone Habits", path = "might", need = 2, max = 3, txt = "+6% longsword and greatblade damage per rank."}, "poise": {name = "Heavy Hands", path = "might", need = 4, max = 3, txt = "+15% poise damage per rank."}, "bulwark": {name = "Bulwark", path = "might", need = 6, max = 2, txt = "Guarding costs 25% less breath per rank."}, "riposte": {name = "Riposte", path = "might", need = 8, max = 2, txt = "The hit after a parry deals 50% more per rank."}, "momentum": {name = "Momentum", path = "might", need = 10, max = 3, txt = "Each hit in a combo adds 1% damage per rank, up to 20 hits."}, "quake": {name = "Aftershock", path = "might", need = 12, max = 2, txt = "Charged heavy hits send a ripple for 40% damage per rank."}, "unburied": {name = "Unburied", path = "might", need = 16, max = 1, txt = "Once every two minutes, refuse to die."},
	"light": {name = "Light Feet", path = "finesse", need = 0, max = 3, txt = "Dodges cost 15% less breath per rank."}, "edge2": {name = "Paper Cuts", path = "finesse", need = 2, max = 3, txt = "+6% sickle and bow damage per rank."}, "keen": {name = "Keen Eye", path = "finesse", need = 4, max = 3, txt = "+3% critical chance per rank."}, "open": {name = "Open Veins", path = "finesse", need = 6, max = 3, txt = "Bleeds deal 25% more per rank."}, "patience": {name = "Patience", path = "finesse", need = 8, max = 2, txt = "A perfect dodge gives a sure critical, 25% stronger per rank."}, "behind": {name = "From Behind", path = "finesse", need = 10, max = 2, txt = "+20% damage from behind per rank."}, "flurry": {name = "Flurry", path = "finesse", need = 12, max = 3, txt = "Criticals raise attack speed 4% per rank for four seconds. Stacks three times."}, "last": {name = "Last Leaf", path = "finesse", need = 16, max = 1, txt = "Below 30% health you dodge for free and strike 25% faster."},
	"deep": {name = "Deep Breath", path = "sorcery", need = 0, max = 3, txt = "+12 breath per rank."}, "edge3": {name = "Lit Wick", path = "sorcery", need = 2, max = 3, txt = "+6% staff and ring damage per rank."}, "flow": {name = "Even Flow", path = "sorcery", need = 4, max = 3, txt = "Breath returns 10% faster per rank."}, "linger": {name = "Lingering", path = "sorcery", need = 6, max = 2, txt = "Burning, chill and shock last 25% longer per rank."}, "conduct": {name = "Conduction", path = "sorcery", need = 8, max = 2, txt = "+10% elemental damage per rank."}, "siphon": {name = "Siphon", path = "sorcery", need = 10, max = 2, txt = "Weapon hits return 1 breath per rank."}, "brittle": {name = "Brittle", path = "sorcery", need = 12, max = 2, txt = "Frozen foes take 25% more per rank."}, "echo": {name = "Echo", path = "sorcery", need = 16, max = 1, txt = "One spell in five is cast twice."}}

const CALL := {
	"warden": {name = "Warden", need = {might = 6}, step = 7, txt = ["Parries heal 6% of your health.", "Heavy hits quake for 50% damage.", "You cannot be knocked down."], col = "d8683a"}, "nightjar": {name = "Nightjar", need = {finesse = 6}, step = 7, txt = ["Criticals give back a dodge.", "The first hit from behind on an unaware foe is lethal.", "+25% critical damage."], col = "7fc46a"}, "magus": {name = "Magus", need = {sorcery = 6}, step = 7, txt = ["Every fourth spell is free.", "And it lands twice as hard.", "+20 breath, and faster return."], col = "8a9aff"},
	"reaver": {name = "Reaver", need = {might = 4, finesse = 4}, step = 5, txt = ["Damage to bleeding foes heals you for 4%.", "Heavy hits always bleed.", "+12% speed while a foe bleeds."], col = "d8283a"}, "spellblade": {name = "Spellblade", need = {might = 4, sorcery = 4}, step = 5, txt = ["Weapon hits carry the last element you cast.", "Weapon hits shorten cooldowns.", "+15% elemental damage."], col = "ff9a4a"}, "shadowmage": {name = "Shadowmage", need = {finesse = 4, sorcery = 4}, step = 5, txt = ["Dodge becomes a blink that leaves a shade.", "The shade bursts for 120% damage.", "Two blinks in a row."], col = "a86ad8"}, "sexton": {name = "Sexton", need = {might = 4, finesse = 4, sorcery = 4}, step = 4, txt = ["Toll fills 25% faster.", "The Reaping Hour lasts 3 seconds longer.", "Final Rites return all breath."], col = "e8d8a0"}}

const TRADE := {"smith": {name = "Smithing", txt = "Better tempering, and more from salvage.", per = "Temper up to +%d. Salvage returns %d%% more."}, "still": {name = "Stillcraft", txt = "Stronger draughts, and carry more.", per = "Draughts are %d%% stronger. Carry %d healing draughts."}, "gem": {name = "Gemcraft", txt = "Finer gems.", per = "%d%% chance a fusion climbs two tiers. Pull gems out unbroken: %s."}, "grave": {name = "Gravecraft", txt = "See what is buried. Say the words well.", per = "Gravesight reaches %d metres. Last Rites give %d%% more."}, "words": {name = "Persuasion", txt = "Find the right thing to say.", per = "Prices %d%% kinder. %d hidden replies open."}}

static func rank(id: String) -> int: return int(G.s.ranks.get(id, 0))
static func spent(path: String) -> int:
	var n := 0; for id in G.s.ranks: var d: Dictionary = AB.get(id, PASSIVE.get(id, {})); if d.get("path", "") == path: n += int(G.s.ranks[id])
	return n
static func def(id: String) -> Dictionary: return AB.get(id, PASSIVE.get(id, {}))
static func top(id: String) -> int: return 3 if AB.has(id) else PASSIVE[id].max
static func can(id: String) -> bool: return G.s.points > 0 and rank(id) < top(id) and spent(def(id).path) >= def(id).need
static func learn(id: String) -> bool:
	if not can(id): return false
	G.s.ranks[id] = rank(id) + 1; G.s.points -= 1
	if AB.has(id) and rank(id) == 1:
		for i in 4: if G.s.slots[i] == "": G.s.slots[i] = id; break
	_callings(); G.bus.stats.emit(); return true
static func call_rank(c: String) -> int:
	var d: Dictionary = CALL[c]; var r := 3; for p in d.need: r = mini(r, 1 + int(floor((spent(p) - d.need[p]) / float(d.step))) if spent(p) >= d.need[p] else 0)
	return r
static func _callings() -> void:
	for c in CALL:
		var r := call_rank(c); var k := "%s%d" % [c, r]
		if r > 0 and not k in G.s.callings: G.s.callings.append(k); G.toast(("Calling unlocked: %s" if r == 1 else "Calling grows: %s") % CALL[c].name, "calling")
	if G.s.calling == "":
		for c in CALL: if call_rank(c) > 0: G.s.calling = c; break
	elif call_rank(G.s.calling) == 0: G.s.calling = ""
static func calling(c: String, r := 1) -> bool: return G.s.calling == c and call_rank(c) >= r
static func respec() -> void:
	var n := 0; for id in G.s.ranks: n += int(G.s.ranks[id])
	G.s.points += n; G.s.ranks = {}; G.s.slots = ["", "", "", ""]; G.s.calling = ""; G.s.callings = []; G.bus.stats.emit()

static func xp_for(l: int) -> int: return int(90.0 * pow(l, 1.55))
static func cap() -> int: return 50 if G.s.ng > 0 else 30
static func gain(n: float) -> void:
	if G.s.lvl >= cap(): return
	G.s.xp += int(n)
	while G.s.lvl < cap() and G.s.xp >= xp_for(G.s.lvl):
		G.s.xp -= xp_for(G.s.lvl); G.s.lvl += 1; G.s.points += 3; if G.s.lvl % 2 == 0: G.s.trade_pts += 1
		G.bus.level.emit(G.s.lvl)
	G.bus.stats.emit()
