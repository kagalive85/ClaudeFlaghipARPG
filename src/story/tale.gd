class_name Tale
## Reads the .tale scripts: nodes of spoken lines, choices and stage directions.

const WHO := {"hollis": "Hollis", "wren": "Wren", "death": "Death", "ysmere": "Ysmere", "lucan": "Ser Lucan Vey", "tansy": "Mother Tansy", "pell": "Pell", "brannoc": "Brannoc", "odile": "Sister Odile", "finch": "Finch", "nettle": "Nettle", "isaura": "Captain Isaura", "hern": "Hern", "orrin": "King Orrin", "maelis": "Maelis", "halcyon": "Halcyon", "marga": "Marga the Baker", "tobin": "Tobin", "cass": "Cass", "edric": "Edric", "sabbas": "Sabbas", "gardener": "The Gardener", "cupbearer": "The Cupbearer", "mistress": "The Choir Mistress", "chamberlain": "The Chamberlain", "tibb": "Tibb", "ines": "Ines", "marshal": "The Marshal", "lover": "The Lovers", "watchman": "The Watchman", "footman": "The Footman", "spearman": "The Spearman", "beekeeper": "The Beekeeper", "midwife": "The Midwife", "private": "The Private", "corvane": "Commander Corvane", "wren_old": "Wren", "elspeth": "A voice", "gilded": "Gilded", "enchanter": "Court Enchanter", "lingerer": "Lingerer", "legionary": "Legionary", "courtier": "Courtier", "trader": "Trader", "villager_m": "Villager", "villager_f": "Villager"}
static var nodes := {}

static func boot() -> void:
	if nodes.size(): return
	var L := []; for f in DirAccess.get_files_at("res://data/story"): if f.ends_with(".tale"): L.append(f)
	L.sort(); for f in L: read(FileAccess.get_file_as_string("res://data/story/" + f))

static func read(txt: String) -> void:
	var re := RegEx.create_from_string("^([a-z_0-9]+)(?: \\[(\\w+)\\])?(?: \\{([^}]*)\\})?: (.+)$"); var cur := {}
	for l in txt.split("\n"):
		l = l.strip_edges(false, true)
		if l.begins_with("==="):
			var p := l.substr(4).split("|"); cur = {name = p[0].strip_edges(), kind = p[1].strip_edges() if p.size() > 1 else "scene", lines = []}; nodes[cur.name] = cur; continue
		if l == "" or l.begins_with("#") or cur.is_empty(): continue
		if l.begins_with("@"):
			var a := l.substr(1).split(" ", false); cur.lines.append({t = "cmd", c = a[0], a = a.slice(1), raw = l.substr(1 + a[0].length()).strip_edges()})
		elif l.begins_with("* "):
			var to := l.substr(2).split("->"); var tx := to[0].strip_edges(); var c := ""; if tx.contains("{"): c = tx.get_slice("{", 1).trim_suffix("}"); tx = tx.get_slice("{", 0).strip_edges()
			cur.lines.append({t = "choice", text = tx, cond = c, to = to[1].strip_edges() if to.size() > 1 else "END"})
		elif l.begins_with("->"): cur.lines.append({t = "go", to = l.substr(2).strip_edges()})
		else:
			var m := re.search(l); if m == null: push_warning("tale: " + l); continue
			cur.lines.append({t = "say", who = m.get_string(1), tone = m.get_string(2), cond = m.get_string(3), text = m.get_string(4), id = line_id(m.get_string(1), m.get_string(4))})

static func line_id(who: String, text: String) -> String: return (who + "|" + text.replace("*", "").strip_edges()).sha1_text().substr(0, 10)
static func has(n: String) -> bool: return nodes.has(n)
static func kind(n: String) -> String: return nodes[n].kind if nodes.has(n) else ""
static func who(k: String) -> String: return WHO.get(k, k.capitalize())

## One line at random from a bark node, among those whose condition holds. Avoids repeating the last one.
static var said := {}
static func pick(n: String) -> Dictionary:
	if not nodes.has(n): return {}
	var L: Array = nodes[n].lines.filter(func(l): return l.t == "say" and (l.cond == "" or G.test(l.cond))); if L.is_empty(): return {}
	if L.size() > 1 and said.has(n): L = L.filter(func(l): return l.id != said[n])
	var r: Dictionary = L[randi() % L.size()]; said[n] = r.id; return r

## Emphasis marks become italics on screen.
static func plain(t: String) -> String: return t.replace("*", "")
static func rich(t: String) -> String:
	var o := ""; var on := false
	for p in t.split("*"): o += ("[i]" + p + "[/i]") if on else p; on = not on
	return o
