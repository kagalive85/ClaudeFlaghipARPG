class_name Items
## Gear, gems, materials and draughts: what exists, how it is rolled, and what it adds up to.

const RARE := {"common": {name = "Common", col = "c8c0b0", n = 0, mul = 1.0, sock = 0.10}, "fine": {name = "Fine", col = "7fc46a", n = 1, mul = 1.08, sock = 0.30}, "rare": {name = "Rare", col = "5aa0e8", n = 3, mul = 1.18, sock = 0.6}, "storied": {name = "Storied", col = "f0a83a", n = 4, mul = 1.30, sock = 0.9}, "regalia": {name = "Regalia", col = "d86ac8", n = 3, mul = 1.28, sock = 1.0}}
const SLOTS := ["main", "off", "head", "chest", "hands", "legs", "feet", "ring1", "ring2", "amulet"]
const FAM := {"sword": {name = "Longsword", path = "might", dmg = 1.0}, "great": {name = "Greatblade", path = "might", dmg = 1.75}, "sickle": {name = "Sickles", path = "finesse", dmg = 0.66}, "bow": {name = "Bow", path = "finesse", dmg = 0.95}, "staff": {name = "Staff", path = "sorcery", dmg = 1.05}, "ring": {name = "Harvest Rings", path = "sorcery", dmg = 0.78}}
const ARMOUR := {"head": 0.16, "chest": 0.34, "hands": 0.13, "legs": 0.24, "feet": 0.13}

## affix id -> [label, low, high at level 1, growth per level, where it may appear, suffix or prefix word]
const AFFIX := {
	"dmg": ["% weapon damage", 4, 8, 0.35, "weapon ring amulet hands", "Cruel"], "hp": [" health", 12, 24, 5.0, "armour ring amulet", "Hale"], "armour": ["% armour", 5, 10, 0.4, "armour", "Stout"], "breath": [" breath", 8, 14, 1.2, "head chest ring amulet staff ring_w", "Deep"], "regen": [" breath each second", 0.6, 1.2, 0.06, "head amulet ring feet staff ring_w", "Steady"],
	"crit": ["% critical chance", 2, 4, 0.12, "weapon hands ring", "Keen"], "critdmg": ["% critical damage", 8, 16, 0.6, "weapon hands amulet", "Vicious"], "speed": ["% attack speed", 3, 5, 0.12, "weapon hands", "Quick"], "move": ["% movement speed", 3, 5, 0.08, "feet legs", "Fleet"], "leech": ["% of damage returned as health", 1, 2, 0.05, "weapon amulet", "Thirsting"],
	"toll": ["% Toll gained", 6, 12, 0.4, "weapon ring amulet head", "Tolling"], "poise": ["% poise damage", 8, 14, 0.5, "great sword staff hands", "Heavy"], "might": ["% Might ability damage", 6, 11, 0.45, "ring amulet head sword great", "Warden's"], "finesse": ["% Finesse ability damage", 6, 11, 0.45, "ring amulet head sickle bow", "Nightjar's"], "sorcery": ["% Sorcery ability damage", 6, 11, 0.45, "ring amulet head staff ring_w", "Magus's"],
	"fire": [" fire damage on hit", 3, 6, 1.6, "weapon", "Ember"], "ice": [" cold damage on hit", 3, 6, 1.5, "weapon", "Rime"], "storm": [" storm damage on hit", 3, 7, 1.6, "weapon", "Storm"], "rot": [" rot damage on hit", 2, 5, 1.5, "weapon", "Blighted"], "bleed": ["% chance to bleed", 5, 10, 0.3, "weapon", "Barbed"],
	"ward": ["% less elemental damage", 4, 8, 0.25, "armour ring amulet", "Warded"], "guard": ["% guard strength", 8, 15, 0.5, "chest hands sword great", "Bulwark"], "heal": ["% healing received", 5, 10, 0.4, "chest legs amulet", "Tender"], "xp": ["% experience", 3, 6, 0.1, "head ring amulet", "Learned"], "find": ["% finer finds", 5, 10, 0.3, "ring amulet feet hands", "Lucky"], "cool": ["% faster abilities", 3, 6, 0.15, "head amulet staff ring_w", "Mindful"]}

const GEMS := {
	"emberstone": {name = "Emberstone", col = "ff7a2a", weapon = ["fire", 6], armour = ["ward", 4], jewel = ["dmg", 4]}, "rimestone": {name = "Rimestone", col = "8fd8ff", weapon = ["ice", 6], armour = ["armour", 5], jewel = ["cool", 3]}, "stormglass": {name = "Stormglass", col = "b89aff", weapon = ["storm", 7], armour = ["move", 2], jewel = ["speed", 3]}, "rotpearl": {name = "Rotpearl", col = "a8d84a", weapon = ["rot", 6], armour = ["heal", 6], jewel = ["leech", 1]}, "bloodgarnet": {name = "Blood Garnet", col = "d8283a", weapon = ["bleed", 7], armour = ["hp", 24], jewel = ["critdmg", 10]},
	"sunopal": {name = "Sun Opal", col = "ffe08a", weapon = ["critdmg", 12], armour = ["regen", 0.6], jewel = ["crit", 3]}, "moonstone": {name = "Moonstone", col = "dfe6f4", weapon = ["toll", 10], armour = ["breath", 10], jewel = ["regen", 0.8]}, "tidejet": {name = "Tidejet", col = "2f8f9a", weapon = ["poise", 12], armour = ["guard", 10], jewel = ["ward", 5]}, "greenheart": {name = "Greenheart", col = "3fae5a", weapon = ["leech", 1.5], armour = ["hp", 30], jewel = ["heal", 8]}, "soulamber": {name = "Soul Amber", col = "ffb03a", weapon = ["dmg", 7], armour = ["toll", 6], jewel = ["xp", 5]}}
const GEM_TIER := ["Chipped", "Clear", "Radiant", "Perfect"]
const GEM_MUL := [1.0, 1.8, 3.0, 4.8]

const MATS := {"scrap": ["Iron scrap", "9a9086"], "hardwood": ["Hardwood", "a87a4a"], "leather": ["Leather", "8a5a3a"], "filigree": ["Fae filigree", "e8c874"], "courtgold": ["Court-gold", "ffcf5a"], "soulamber": ["Soul amber", "ff9a2a"], "stone": ["Dressed stone", "b8b0a4"], "glass": ["Noon glass", "ffe6a0"], "linen": ["Linen", "e0d4b8"], "tooth": ["Beast tooth", "efe6d0"]}
const HERBS := {"emberbloom": ["Emberbloom", "ff7a2a"], "mourncap": ["Mourncap", "8a6ab8"], "ironroot": ["Ironroot", "a86a3a"], "honeydew": ["Honeydew", "f0c04a"], "frostfern": ["Frostfern", "a8e0f0"], "snowbell": ["Snowbell", "f0f4ff"], "wailvine": ["Wailvine", "6fae4a"], "glowspore": ["Glowspore", "b8ff7a"], "sunthistle": ["Sunthistle", "ffd84a"], "glasswort": ["Glasswort", "7fe0c8"]}
const POTIONS := {
	"heal": {name = "Healing draught", col = "e0483a", need = {honeydew = 1, ironroot = 1}, txt = "Restores 45% of your health."}, "breath": {name = "Breath draught", col = "4a9ae0", need = {honeydew = 1, mourncap = 1}, txt = "Restores 60% of your breath."},
	"ember": {name = "Emberblood", col = "ff7a2a", need = {emberbloom = 2, ironroot = 1}, buff = "ember", time = 90, txt = "Weapons burn for 90 seconds."}, "stoneskin": {name = "Stoneskin", col = "a89a8a", need = {ironroot = 2, frostfern = 1}, buff = "stoneskin", time = 90, txt = "40% less damage for 90 seconds."}, "swift": {name = "Hare's Breath", col = "7fe0a0", need = {snowbell = 1, sunthistle = 1}, buff = "swift", time = 90, txt = "Move and strike 15% faster for 90 seconds."}, "keen": {name = "Nightjar's Eye", col = "b88aff", need = {mourncap = 1, glowspore = 1}, buff = "keen", time = 90, txt = "15% more critical chance for 90 seconds."}, "toll": {name = "Bell Tincture", col = "ffd06a", need = {glowspore = 1, sunthistle = 1, emberbloom = 1}, txt = "Fills half your Toll at once."}, "still": {name = "Quiet Water", col = "7fc8d8", need = {snowbell = 1, glasswort = 1}, buff = "still", time = 60, txt = "Abilities cost nothing for 60 seconds."}, "leech": {name = "Wailwine", col = "c83a5a", need = {wailvine = 2, honeydew = 1}, buff = "leech", time = 90, txt = "8% of damage returns as health for 90 seconds."}, "ward": {name = "Courtier's Ward", col = "9ab8ff", need = {frostfern = 1, glasswort = 1}, buff = "ward", time = 120, txt = "Half elemental damage for two minutes."}, "scholar": {name = "Finch's Cordial", col = "f0e0a0", need = {snowbell = 1, sunthistle = 1, mourncap = 1}, buff = "scholar", time = 600, txt = "15% more experience for ten minutes."}, "unburied": {name = "Lazarus Dram", col = "ffffff", need = {glowspore = 2, wailvine = 1, glasswort = 1}, buff = "unburied", time = 300, txt = "Once, within five minutes, refuse to die."}}

## base id -> [name, slot, family, model, court, level it starts to appear]
const BASE := {
	"sword_iron": ["Parish Sword", "weapon", "sword", "sword_iron", "", 1], "sword_gilded": ["Gilded Longsword", "weapon", "sword", "sword_gilded", "gilded", 5], "sword_winter": ["Rimebound Blade", "weapon", "sword", "sword_winter", "winter", 9], "sword_bloom": ["Thornblade", "weapon", "sword", "sword_bloom", "bloom", 9], "sword_noon": ["Noonblade", "weapon", "sword", "sword_noon", "noon", 9], "sword_dusk": ["Duskblade", "weapon", "sword", "sword_dusk", "dusk", 17],
	"great_iron": ["Gravespade", "weapon", "great", "great_iron", "", 1], "great_gilded": ["Gilded Greatsword", "weapon", "great", "great_gilded", "gilded", 5], "great_winter": ["Icebreaker", "weapon", "great", "great_winter", "winter", 9], "great_bloom": ["Rootcleaver", "weapon", "great", "great_bloom", "bloom", 9], "great_noon": ["Sunsplitter", "weapon", "great", "great_noon", "noon", 9], "great_dusk": ["Last Gate", "weapon", "great", "great_dusk", "dusk", 17],
	"sickle_iron": ["Hedge Sickles", "weapon", "sickle", "sickle_iron", "", 1], "sickle_gilded": ["Gilded Talons", "weapon", "sickle", "sickle_gilded", "gilded", 5], "sickle_winter": ["Frostfangs", "weapon", "sickle", "sickle_winter", "winter", 9], "sickle_bloom": ["Pruning Pair", "weapon", "sickle", "sickle_bloom", "bloom", 9], "sickle_noon": ["Sunhooks", "weapon", "sickle", "sickle_noon", "noon", 9], "sickle_dusk": ["Crescents", "weapon", "sickle", "sickle_dusk", "dusk", 17],
	"bow_iron": ["Yew Bow", "weapon", "bow", "bow_iron", "", 1], "bow_gilded": ["Gilded Bow", "weapon", "bow", "bow_gilded", "gilded", 5], "bow_winter": ["Icicle Bow", "weapon", "bow", "bow_winter", "winter", 9], "bow_bloom": ["Living Bow", "weapon", "bow", "bow_bloom", "bloom", 9], "bow_noon": ["Sunstring", "weapon", "bow", "bow_noon", "noon", 9], "bow_dusk": ["Nightstring", "weapon", "bow", "bow_dusk", "dusk", 17],
	"staff_iron": ["Hazel Staff", "weapon", "staff", "staff_iron", "", 1], "staff_gilded": ["Gilded Staff", "weapon", "staff", "staff_gilded", "gilded", 5], "staff_winter": ["Staff of Rime", "weapon", "staff", "staff_winter", "winter", 9], "staff_bloom": ["Staff of May", "weapon", "staff", "staff_bloom", "bloom", 9], "staff_noon": ["Staff of Noon", "weapon", "staff", "staff_noon", "noon", 9], "staff_dusk": ["Staff of Evening", "weapon", "staff", "staff_dusk", "dusk", 17],
	"ring_iron": ["Harvest Rings", "weapon", "ring", "ring_iron", "", 1], "ring_gilded": ["Gilded Rings", "weapon", "ring", "ring_gilded", "gilded", 5], "ring_winter": ["Rings of Rime", "weapon", "ring", "ring_winter", "winter", 9], "ring_bloom": ["Garland Rings", "weapon", "ring", "ring_bloom", "bloom", 9], "ring_noon": ["Rings of Noon", "weapon", "ring", "ring_noon", "noon", 9], "ring_dusk": ["Eclipse Rings", "weapon", "ring", "ring_dusk", "dusk", 17],
	"head_grave": ["Broad Hat", "head", "", "", "", 1], "chest_grave": ["Gravedigger's Coat", "chest", "", "", "", 1], "hands_grave": ["Work Gloves", "hands", "", "", "", 1], "legs_grave": ["Mud Trousers", "legs", "", "", "", 1], "feet_grave": ["Hobnail Boots", "feet", "", "", "", 1],
	"head_huntsman": ["Huntsman's Hood", "head", "", "huntsman", "gilded", 4], "chest_huntsman": ["Huntsman's Jack", "chest", "", "huntsman", "gilded", 4], "hands_huntsman": ["Huntsman's Bracers", "hands", "", "huntsman", "gilded", 4], "legs_huntsman": ["Huntsman's Leathers", "legs", "", "huntsman", "gilded", 4], "feet_huntsman": ["Huntsman's Boots", "feet", "", "huntsman", "gilded", 4],
	"head_winter": ["Rimebound Helm", "head", "", "winter", "winter", 9], "chest_winter": ["Rimebound Plate", "chest", "", "winter", "winter", 9], "hands_winter": ["Rimebound Gauntlets", "hands", "", "winter", "winter", 9], "legs_winter": ["Rimebound Greaves", "legs", "", "winter", "winter", 9], "feet_winter": ["Rimebound Sabatons", "feet", "", "winter", "winter", 9],
	"head_bloom": ["Everbloom Crown", "head", "", "bloom", "bloom", 9], "chest_bloom": ["Everbloom Mantle", "chest", "", "bloom", "bloom", 9], "hands_bloom": ["Everbloom Wraps", "hands", "", "bloom", "bloom", 9], "legs_bloom": ["Everbloom Greaves", "legs", "", "bloom", "bloom", 9], "feet_bloom": ["Everbloom Boots", "feet", "", "bloom", "bloom", 9],
	"head_noon": ["Noon Helm", "head", "", "noon", "noon", 9], "chest_noon": ["Noon Cuirass", "chest", "", "noon", "noon", 9], "hands_noon": ["Noon Gauntlets", "hands", "", "noon", "noon", 9], "legs_noon": ["Noon Greaves", "legs", "", "noon", "noon", 9], "feet_noon": ["Noon Sabatons", "feet", "", "noon", "noon", 9],
	"band": ["Band", "ring", "", "", "", 1], "signet": ["Signet", "ring", "", "", "", 6], "loop": ["Woven Loop", "ring", "", "", "", 12], "locket": ["Locket", "amulet", "", "", "", 1], "charm": ["Bone Charm", "amulet", "", "", "", 6], "torc": ["Torc", "amulet", "", "", "", 12]}

const SETS := {
	"grave": {name = "The Gravedigger's Due", pieces = ["head_grave", "chest_grave", "hands_grave", "legs_grave", "feet_grave"], two = ["hp", 40, "40 health"], three = ["toll", 25, "25% more Toll"], five = "Executions and Final Rites heal you fully."}, "huntsman": {name = "The Huntsman", pieces = ["head_huntsman", "chest_huntsman", "hands_huntsman", "legs_huntsman", "feet_huntsman"], two = ["crit", 6, "6% critical chance"], three = ["move", 8, "8% movement speed"], five = "A perfect dodge makes your next three hits critical."}, "winter": {name = "The Winter Court", pieces = ["head_winter", "chest_winter", "hands_winter", "legs_winter", "feet_winter"], two = ["armour", 15, "15% armour"], three = ["guard", 30, "30% guard strength"], five = "Parries freeze the attacker and everyone close by."}, "bloom": {name = "The Everbloom", pieces = ["head_bloom", "chest_bloom", "hands_bloom", "legs_bloom", "feet_bloom"], two = ["heal", 25, "25% healing received"], three = ["regen", 3, "3 breath each second"], five = "Kills sprout healing blossoms."}, "noon": {name = "The Noon", pieces = ["head_noon", "chest_noon", "hands_noon", "legs_noon", "feet_noon"], two = ["dmg", 10, "10% weapon damage"], three = ["critdmg", 25, "25% critical damage"], five = "Every tenth hit bursts into sunlight."}}

## Hand written pieces. base, name, lore, fixed affixes, special rule.
const UNIQUE := {
	"unfinished": {base = "sword_iron", name = "Unfinished", lvl = 6, lore = "Brannoc worked on it for three hundred years. The last inch took him one afternoon.", fix = {dmg = 14, crit = 6, speed = 6}, rule = "Each kill hones it: 1% more damage, up to 30%, until you rest."}, "ninth_spade": {base = "great_iron", name = "The Ninth Ashgrove", lvl = 3, lore = "Nine names are cut into the haft. There is room for one more.", fix = {poise = 18, hp = 40, toll = 12}, rule = "Slams open the ground for a moment. Foes caught in it are mortal and afraid."}, "last_stroke": {base = "sickle_gilded", name = "Quarter to Never", lvl = 8, lore = "Made from the hands of the Harrowdene clock.", fix = {speed = 10, crit = 5, bleed = 12}, rule = "A perfect dodge stops the clock for half a second longer."}, "love_letter": {base = "bow_winter", name = "Return to Sender", lvl = 11, lore = "Strung with a hair she sent him. He never got the letter.", fix = {ice = 22, critdmg = 24, crit = 6}, rule = "Arrows that miss turn round and try again."}, "choir_bell": {base = "ring_winter", name = "The Held Note", lvl = 12, lore = "Forty voices, one breath, three centuries.", fix = {storm = 24, toll = 18, regen = 2}, rule = "Rings hum louder with every foe they touch."}, "apology": {base = "sickle_bloom", name = "I'm Sorry, I'm Sorry", lvl = 11, lore = "The gardener named each blade for the thing he regretted most. It is the same thing.", fix = {rot = 20, bleed = 14, leech = 2.5}, rule = "Bleeding foes also rot."}, "motherwort": {base = "staff_bloom", name = "Motherwort", lvl = 13, lore = "It will not stop budding. You learn to be firm with it.", fix = {breath = 30, regen = 2.4, sorcery = 18}, rule = "Spells have a chance to leave a healing blossom."}, "teatime": {base = "great_noon", name = "Four O'Clock", lvl = 12, lore = "Struck from the armistice gong. Both sides signed it.", fix = {poise = 26, guard = 22, hp = 80}, rule = "Guarding with it slowly restores breath."}, "shade": {base = "bow_noon", name = "The Only Shade", lvl = 12, lore = "Cut from the last tree in the Glassnoon to cast a shadow.", fix = {fire = 24, finesse = 20, move = 6}, rule = "Standing still for a moment hides you from foes."}, "lucans_oath": {base = "sword_gilded", name = "Lucan's Oath", lvl = 16, lore = "It says SERVE on one side. The other side has been scratched out.", fix = {dmg = 20, critdmg = 30, guard = 20}, rule = "Your first strike after a parry hits twice."}, "elspeth": {base = "bow_dusk", name = "Draft Forty-Two", lvl = 18, lore = "There was no forty-two. She left the page blank for you.", fix = {crit = 10, critdmg = 40, toll = 25}, rule = "Wren's shots mark foes for twice as long."}, "undertow": {base = "great_dusk", name = "Undertow", lvl = 20, lore = "The ferryman's oar. The ferry is not coming back for it.", fix = {ice = 40, poise = 34, leech = 3}, rule = "Heavy attacks drag nearby foes towards you."}, "candle": {base = "staff_dusk", name = "The Fifth Candle", lvl = 20, lore = "There are only four seasons. Death will not say what this one was for.", fix = {fire = 38, sorcery = 34, cool = 12}, rule = "Every fourth spell burns all foes nearby."},
	"tansys_thimble": {base = "band", name = "Tansy's Thimble", lvl = 5, lore = "It has been pushing the same needle since before your grandfather's grandfather.", fix = {hp = 50, heal = 15, armour = 8}, rule = "Draughts also mend you slowly for ten seconds."}, "wedding_band": {base = "band", name = "Warm Bread", lvl = 6, lore = "He proposed with a loaf. The ring was inside. She nearly broke a tooth.", fix = {leech = 2, hp = 45}, rule = "Kills restore a little health."}, "nine": {base = "locket", name = "Notch at Four Foot Two", lvl = 9, lore = "Cut from a doorframe. Pell says he does not need it now.", fix = {xp = 20, move = 6, find = 15}, rule = "You find a little more of everything."}, "dog_collar": {base = "charm", name = "Good Boy", lvl = 7, lore = "The name has worn away. He answers to anything, if you sound pleased.", fix = {crit = 6, find = 18, toll = 12}, rule = "A ghostly hound sometimes joins the fight."}, "moth_dust": {base = "torc", name = "Grandmother's Dust", lvl = 15, lore = "She was here before the seasons. She did not think much of them.", fix = {cool = 14, breath = 40, ward = 14}, rule = "Dodging leaves a cloud that slows foes."}, "ferrymans_due": {base = "signet", name = "Two Pennies", lvl = 21, lore = "One for each eye. He says keep them.", fix = {toll = 30, dmg = 18, leech = 2}, rule = "The Reaping Hour lasts four seconds longer."}, "first_nail": {base = "charm", name = "The First Nail", lvl = 22, lore = "From the first coffin. It has never rusted. It has never liked you.", fix = {dmg = 22, critdmg = 30, hp = 120}, rule = "Below a third of your health, you strike 40% harder."}, "ysmeres_leaf": {base = "torc", name = "The Last Leaf", lvl = 20, lore = "It let go on its own, in the end.", fix = {sorcery = 24, finesse = 24, might = 24, regen = 3}, rule = "Abilities return 10% of your health."}}

static func rng(seed := -1) -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new()
	if seed >= 0: r.seed = seed
	else: r.randomize()
	return r

## How strong anything of a given level is, compared with level one.
static func power(l: float) -> float: return 1.0 + 0.22 * (l - 1.0) + 0.012 * (l - 1.0) * (l - 1.0)

static func kinds(it: Dictionary) -> Array:
	var b: Array = BASE[it.base]; var k := [b[1]]
	if b[1] == "weapon": k.append("ring_w" if b[2] == "ring" else b[2])
	elif ARMOUR.has(b[1]): k.append("armour")
	return k

static func allowed(it: Dictionary) -> Array:
	var ks := kinds(it); var out := []
	for a in AFFIX:
		for w in String(AFFIX[a][4]).split(" "): if w in ks: out.append(a); break
	return out

static func value(a: String, lvl: float, u: float) -> float: var d: Array = AFFIX[a]; var v: float = lerpf(d[1], d[2], u) + d[3] * (lvl - 1.0) * lerpf(0.8, 1.1, u); return snappedf(v, 0.1) if v < 4.0 else roundf(v)

static func pick_rarity(r: RandomNumberGenerator, luck := 0.0) -> String:
	var x := r.randf() / (1.0 + luck); if x < 0.022: return "regalia"
	if x < 0.13: return "rare"
	if x < 0.45: return "fine"
	return "common"

## o: base, slot, rarity, luck, court, fam
static func roll(lvl: int, o := {}, r: RandomNumberGenerator = null) -> Dictionary:
	if r == null: r = rng()
	var rar: String = o.get("rarity", pick_rarity(r, o.get("luck", 0.0))); var c := []
	if o.has("base"): c = [o.base]
	else:
		for b in BASE:
			var d: Array = BASE[b]; if d[5] > lvl or (o.has("slot") and d[1] != o.slot) or (o.has("fam") and d[2] != o.fam): continue
			if o.has("court") and d[4] != "" and d[4] != o.court: continue
			if rar == "regalia" and not (ARMOUR.has(d[1])): continue
			if rar != "regalia" and d[3] in ["huntsman", "winter", "bloom", "noon"] and rar == "common": continue
			var w := 1; if d[1] == "weapon": w = 2
			elif d[1] in ["ring", "amulet"]: w = 3
			if d[4] == "" and lvl > 9 and d[1] == "weapon": w = 1
			for i in w: c.append(b)
	if c.is_empty(): c = ["sword_iron"]
	var base: String = c[r.randi() % c.size()]; var D: Array = BASE[base]; var it := {id = _uid(), base = base, slot = D[1], fam = D[2], rarity = rar, lvl = lvl, aff = {}, sock = 0, gems = [], temper = 0, name = D[0], isnew = true}
	var pool := allowed(it); var n: int = RARE[rar].n
	for i in n:
		if pool.is_empty(): break
		var a: String = pool[r.randi() % pool.size()]; pool.erase(a); it.aff[a] = value(a, lvl, r.randf())
	var cap := 2 if D[1] == "weapon" or D[1] == "chest" else 1; for i in cap: if r.randf() < RARE[rar].sock * (1.0 if i == 0 else 0.45): it.sock += 1
	if rar == "regalia": it["set"] = D[3] if D[3] != "" else "grave"
	it.name = _name(it, r); return it

static func unique(u: String, lvl := 0) -> Dictionary:
	var d: Dictionary = UNIQUE[u]; var B: Array = BASE[d.base]; var l: int = maxi(d.lvl, lvl); var it := {id = _uid(), base = d.base, slot = B[1], fam = B[2], rarity = "storied", lvl = l, aff = {}, sock = 2 if B[1] == "weapon" else 1, gems = [], temper = 0, name = d.name, uniq = u, isnew = true}
	for a in d.fix: it.aff[a] = d.fix[a] + snappedf(AFFIX[a][3] * maxf(0, l - d.lvl), 0.1)
	return it

static func _uid() -> int: var n: int = G.s.get("uid", 1); G.s.uid = n + 1; return n

const TAIL := ["of the Last Leaf", "of the Long Watch", "of Small Hours", "of the Quiet Year", "of Unfinished Business", "of the Ninth Bell", "of Turned Earth", "of the Kept Promise", "of the Empty Chair", "of First Frost", "of Borrowed Time", "of the Open Gate", "of the Lit Lantern"]
static func _name(it: Dictionary, r: RandomNumberGenerator) -> String:
	var b: String = BASE[it.base][0]; var k: Array = it.aff.keys(); if it.rarity == "regalia" or k.is_empty(): return b
	var n: String = AFFIX[k[0]][5] + " " + b; if it.rarity == "rare": n += " " + TAIL[r.randi() % TAIL.size()]
	return n

static func dmg(it: Dictionary) -> float: return 12.0 * FAM[it.fam].dmg * power(it.lvl) * RARE[it.rarity].mul * (1.0 + 0.08 * it.temper) if it.slot == "weapon" else 0.0
static func arm(it: Dictionary) -> float: return 36.0 * ARMOUR[it.slot] * power(it.lvl) * RARE[it.rarity].mul * (1.0 + 0.08 * it.temper) if ARMOUR.has(it.slot) else 0.0
static func worth(it: Dictionary) -> int: return int((8.0 + 6.0 * it.lvl) * {"common": 1.0, "fine": 1.8, "rare": 3.6, "storied": 9.0, "regalia": 7.0}[it.rarity] * (1.0 + 0.2 * it.temper))
static func col(it: Dictionary) -> Color: return Color(RARE[it.rarity].col)
static func gem_kind(it: Dictionary) -> String: return "weapon" if it.slot == "weapon" else "armour" if ARMOUR.has(it.slot) else "jewel"

## Gems are stored as "rimestone:2" (kind and tier).
static func gem_fx(g: String, kind: String, lvl := 1) -> Array:
	var k := g.get_slice(":", 0); var t := int(g.get_slice(":", 1)); var e: Array = GEMS[k][kind]; var v: float = e[1] * GEM_MUL[t]; return [e[0], snappedf(v, 0.1)]
static func gem_name(g: String) -> String: return GEM_TIER[int(g.get_slice(":", 1))] + " " + GEMS[g.get_slice(":", 0)].name

static func line(a: String, v: float) -> String: var L: String = AFFIX[a][0]; return "+%s%s" % [str(snappedf(v, 0.1)).trim_suffix(".0"), L]

## Every bonus on one piece, gems included.
static func bonuses(it: Dictionary) -> Dictionary:
	var o: Dictionary = it.aff.duplicate(); for g in it.gems: var e := gem_fx(g, gem_kind(it)); o[e[0]] = o.get(e[0], 0.0) + e[1]
	return o

static func score(it: Dictionary) -> float:
	var v: float = dmg(it) * 1.4 + arm(it) * 1.3 + 6.0 * it.sock + 14.0 * (1 if it.has("uniq") else 0); var b := bonuses(it); for a in b: v += b[a] / maxf(1.0, (AFFIX[a][2] + AFFIX[a][3] * (it.lvl - 1.0))) * 6.0 * power(it.lvl)
	return v

static func worn_set() -> Dictionary:
	var c := {}; for sl in G.s.worn: var it = G.s.worn[sl]; if it and it.has("set"): c[it["set"]] = c.get(it["set"], 0) + 1
	return c

## Loot table. tier: scrap, common, good, great, boss.
static func drop(tier: String, lvl: int, court := "", seed := -1) -> Array:
	var r := rng(seed); var out := []; var luck: float = G.hero.stat("find") / 100.0 if G.hero else 0.0; var o := {luck = luck}; if court != "": o.court = court
	match tier:
		"scrap":
			if r.randf() < 0.10: out.append(roll(lvl, o, r))
		"common":
			if r.randf() < 0.24: out.append(roll(lvl, o, r))
		"good":
			out.append(roll(lvl, {luck = luck + 0.8}.merged(o), r))
			if r.randf() < 0.35: out.append(roll(lvl, o, r))
		"great": out.append(roll(lvl + 1, {rarity = "rare"}.merged(o), r)); out.append(roll(lvl, {luck = luck + 1.0}.merged(o), r))
		"boss": out.append(roll(lvl + 1, {rarity = "regalia"}.merged(o), r)); out.append(roll(lvl + 1, {rarity = "rare"}.merged(o), r)); out.append(roll(lvl + 1, {rarity = "rare"}.merged(o), r))
	return out

static func pennies(tier: String, lvl: int) -> int: return int(randf_range(0.7, 1.3) * {"scrap": 3.0, "common": 6.0, "good": 22.0, "great": 60.0, "boss": 160.0}.get(tier, 5.0) * (1.0 + 0.16 * lvl))

static func gem_drop(lvl: int, r: RandomNumberGenerator = null) -> String:
	if r == null: r = rng()
	var t := 0; if lvl > 10 and r.randf() < 0.35: t = 1
	if lvl > 20 and r.randf() < 0.3: t = 2
	return GEMS.keys()[r.randi() % GEMS.size()] + ":%d" % t

static func salvage(it: Dictionary) -> Dictionary:
	var o := {}; var n: int = 1 + it.lvl / 8
	match it.slot:
		"weapon": o.scrap = 2 * n; o.hardwood = n
		"ring", "amulet": o.filigree = n
		_: o.leather = 2 * n; o.scrap = n
	if it.rarity in ["rare", "storied", "regalia"]: o.filigree = o.get("filigree", 0) + 1 + n
	if it.rarity in ["storied", "regalia"]: o.courtgold = 1; o.soulamber = 1
	return o

static func temper_cost(it: Dictionary) -> Dictionary:
	var t: int = it.temper + 1; var o := {scrap = 3 * t, hardwood = 2 * t}
	if t >= 3: o.filigree = t - 1
	if t >= 5: o.courtgold = 1; o.soulamber = 1
	return o
