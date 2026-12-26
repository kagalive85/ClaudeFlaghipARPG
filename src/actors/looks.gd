class_name Looks
## One tailor dresses the whole valley. These tables say which cloth, hair or skin becomes which, so that everybody with a name is their own person.

const SUN_TO_MOON := {"cloth:c85a2a": "cloth:2c5a94", "felt:c8432a": "felt:2a62a8", "gold:f0c868": "silver:e4e8f0", "bronze:d8a860": "steel:c0ccd8", "leather:8a5228": "leather:3a4254", "leather:8a5a30": "leather:39415a", "silk:f0a040": "silk:4a86c8", "gold:f0c060": "silver:e0e8f4", "gold:e8b850": "silver:d0dcec", "gold:c8963a": "silver:b8c6d8", "gold:f4cc68": "silver:eef4fc", "sunglass:ffd070:glow=1": "sunglass:9cd0ff:glow=1", "sunglass:ffd070:glow=1.5": "sunglass:9cd0ff:glow=1.5", "glow:fff0b0": "glow:c4e4ff"}
const GOLDEN := {"velvet:34507e": "velvet:8a2a24", "silk:c8d8ec": "silk:f4e4b8", "silver:c4d4e8": "gold:e8b850", "silk:9cb4d4": "silk:e8c070", "cloth:c0cce0": "cloth:f0e2c0", "silk:eef4fc": "silk:fff6e0", "silk:6a8ec0": "silk:c8743a", "silk:dce8f8": "silk:fbeccb", "crystal:8fd0ff": "amber:ffb040", "skin:young_caucasian_male:frost": "skin:young_caucasian_male:gold", "skin:young_caucasian_female:frost": "skin:young_caucasian_female:gold", "hair:dfe6ee:male02_diffuse_black": "hair:8a5a2c:male02_diffuse_black", "hair:e4eaf2:patsytex1": "hair:b0702c:patsytex1", "brows:dfe6ee:eyebrow004": "brows:8a5a2c:eyebrow004", "brows:e4eaf2:eyebrow007": "brows:b0702c:eyebrow007", "eye:ice": "eye:brownlight", "leather:2c3850": "leather:5a3020"}
const D := {
	"meridian": SUN_TO_MOON,
	"corvane": {"skin:middleage_african_male:sun": "skin:old_asian_female", "linen:f0e2c4": "linen:f6f6fa", "hair:2a1c14:short01_diffuse": "hair:c8ccd4:short01_diffuse", "brows:2a1c14:eyebrow009": "brows:c8ccd4:eyebrow009"},
	"evergold": GOLDEN,
	"footman": {"velvet:34507e": "velvet:3a4a34"},
	"tobin": {"hair:4a3020:short01_diffuse": "hair:9a9088:short01_diffuse", "beard:4a3020:beard2_texture-SMUDGE2": "beard:a8a098:beard2_texture-SMUDGE2", "brows:4a3020:eyebrow004": "brows:8a8078:eyebrow004", "wool:8a3a28": "wool:5c6248", "wool:6a4a2e": "wool:7a6a50"},
	"ines": {"wool:3a5a6a": "wool:7a2e38", "cloth:d8a040": "cloth:efe4d0", "wool:c8862c": "wool:c4b8a4"},
	"trader": {"wool:3a5a5a": "wool:6a3264", "linen:d8ccb0": "linen:e8d8a8", "skin:middleage_african_male": "skin:toigo_light_skin_male_bronze", "hair:1c1614:short02_diffuse": "hair:5a3a20:short02_diffuse", "brows:1c1614:eyebrow009": "brows:5a3a20:eyebrow009"},
	"sabbas": {"wool:3a5a5a": "silk:c8742a", "linen:d8ccb0": "linen:f8eed6", "cloth:3a3028": "cloth:e8d8b0"},
	"gardener": {"wool:3a5a5a": "wool:5f7a44", "skin:middleage_african_male": "skin:old_asian_male", "hair:1c1614:short02_diffuse": "hair:c4c0b8:short02_diffuse", "brows:1c1614:eyebrow009": "brows:b8b4ac:eyebrow009"},
	"tibb": {"wool:4a4a58": "cloth:b0502c", "felt:4a4034": "felt:c8432a", "wool:5a4a3a": "linen:ece0c4", "cloth:6a3a2a": "linen:f4ecd8"},
	"private": {"wool:4a4a58": "cloth:8a3a24", "wool:5a4a3a": "leather:6a4426", "felt:4a4034": "felt:8a3a28", "cloth:6a3a2a": "cloth:c85a2a"},
	"cupbearer": {"velvet:34507e": "velvet:6a2442", "silk:9cb4d4": "silk:dcb8c8"},
	"chamberlain": {"velvet:34507e": "velvet:26242e", "silk:9cb4d4": "silk:aab0be", "hair:dfe6ee:male02_diffuse_black": "hair:8a909c:male02_diffuse_black", "skin:young_caucasian_male:frost": "skin:old_caucasian_male:frost"},
	"marshal": {"velvet:34507e": "velvet:1f5a66", "silk:9cb4d4": "silk:9cd0cc", "skin:young_caucasian_male:frost": "skin:middleage_caucasian_male:frost"},
	"mistress": {"velvet:34507e": "velvet:54347c", "silk:6a8ec0": "silk:9478c4"},
	"beekeeper": {"linen:9a8c74": "linen:e6d49a", "linen:7a6c58": "linen:c8b078", "wool:5a4a48": "wool:8a6a30"},
	"midwife": {"linen:9a8c74": "linen:b4c4d0", "wool:5a4a48": "wool:4a5a72"},
	"lovers": {"linen:9a8c74": "linen:d8a8a8", "linen:7a6c58": "linen:b87878"},
	"watchman": {"wool:5a4c3c": "wool:3c4a5e", "linen:8a7c62": "linen:98a0a8"},
}
## Villagers: the main garments get one of these colours each, picked by where the person stands.
const WOOL := ["8a3a2c", "3a5a7a", "b8862e", "5a6a3a", "6a4a2e", "5a3a4c", "7a5a78", "a89878", "3f6a62", "9a5a34"]
const COATS := {"folk_f1": ["cloth:8a4a2a", "wool:7a5a3a"], "folk_f2": ["wool:3a5a6a", "wool:c8862c", "cloth:d8a040"], "folk_f3": ["wool:5a3a4a", "wool:8a6a4a", "wool:7a6a50"], "folk_m1": ["wool:8a3a28", "wool:6a4a2e"], "folk_m2": ["wool:3a5a5a"], "folk_m3": ["wool:4a4a58", "wool:5a4a3a", "cloth:6a3a2a"]}
const HAIR := {"folk_f1": ["hair:b07a3a:bunstex12", "brows:b07a3a:eyebrow006"], "folk_f2": ["hair:1a1412:mh_cornrowstex1", "brows:1a1412:eyebrow001"], "folk_m1": ["hair:4a3020:short01_diffuse", "beard:4a3020:beard2_texture-SMUDGE2", "brows:4a3020:eyebrow004"], "folk_m2": ["hair:1c1614:short02_diffuse", "brows:1c1614:eyebrow009"]}
const LOCKS := ["", "2a1c14", "6a3a1c", "8a4a20", "b08a4a", "1a1412"]
const SKIN := {"folk_f1": ["skin:toigo_light_skin_female_freckles", ["skin:toigo_light_skin_female_freckles", "skin:middleage_caucasian_female", "skin:toigo_light_skin_female_bronze", "skin:darthfurby_caucasian_female"]], "folk_f3": ["skin:old_asian_female", ["skin:old_asian_female", "skin:old_caucasian_female"]], "folk_m1": ["skin:middleage_caucasian_male", ["skin:middleage_caucasian_male", "skin:toigo_light_skin_male_bronze", "skin:young_caucasian_male2"]], "folk_m2": ["skin:middleage_african_male", ["skin:middleage_african_male", "skin:toigo_light_skin_male_bronze"]], "folk_m3": ["skin:old_caucasian_male", ["skin:old_caucasian_male", "skin:old_asian_male"]]}

static func of(who: String, model := "", salt := 0) -> Dictionary:
	if who == "corvane": return SUN_TO_MOON.merged(D.corvane, true)
	if who == "footman": return GOLDEN.merged(D.footman, true)
	if D.has(who): return D[who]
	if not who.begins_with("villager"): return {}
	var r := RandomNumberGenerator.new(); r.seed = salt * 7919 + hash(model); var o := {}
	for c in COATS.get(model, []): o[c] = String(c).get_slice(":", 0) + ":" + WOOL[r.randi() % WOOL.size()]
	var lock: String = LOCKS[r.randi() % LOCKS.size()]
	if lock != "":
		for c in HAIR.get(model, []): var q := String(c).split(":"); o[c] = "%s:%s:%s" % [q[0], lock, q[2]]
	if SKIN.has(model): var k: Array = SKIN[model][1]; o[SKIN[model][0]] = k[r.randi() % k.size()]
	return o
