class_name Book
extends Page
## The satchel, the paths, the journal, the map and the codex, bound together.

const TABS := [["bag", "Satchel", "bag"], ["skills", "Paths", "skills"], ["journal", "Journal", "journal"], ["map", "Map", "map"], ["codex", "Codex", "codex"]]
var body: Control
var tabs := {}

func build() -> void:
	var bar = Pen.hbox(10); add_child(bar); bar.set_anchors_and_offsets_preset(PRESET_CENTER_TOP); bar.grow_horizontal = GROW_DIRECTION_BOTH; bar.offset_top = 26; bar.alignment = BoxContainer.ALIGNMENT_CENTER
	for t in TABS: var b = Pen.Btn.new(t[1], func(): turn(t[0]), {size = 32, mid = 1, w = 210, icon = t[2], grow = false, h = 58}); b.focus_mode = FOCUS_NONE; b.mouse_entered.connect(func(): b.hot = 0.6); bar.add_child(b); tabs[t[0]] = b
	var r = Pen.Rule.new(20.0); add_child(r); r.set_anchors_and_offsets_preset(PRESET_TOP_WIDE); r.offset_top = 88; r.offset_bottom = 108; r.offset_left = 220; r.offset_right = -220; body = Control.new(); body.mouse_filter = MOUSE_FILTER_IGNORE; add_child(body); Pen.full(body); turn(what)

func turn(k: String) -> void:
	what = k; for t in tabs: tabs[t].on = t == k
	Pen.clear(body); Snd.ui("page"); match k:
		"bag": _bag()
		"skills": _skills()
		"journal": _journal()
		"map": _map()
		"codex": _codex()
	body.modulate.a = 0.0; body.create_tween().tween_property(body, "modulate:a", 1.0, 0.2)

## On the skills page the right shoulder button is held as it is in a fight: with X, Y, B or A it places the ability, alone it turns the page.
var grip := 0
func _process(dt: float) -> void:
	super(dt); if grip == 0 or Input.is_joy_button_pressed(Keys.dev, JOY_BUTTON_RIGHT_SHOULDER): return
	var alone := grip == 1; grip = 0; if alone: turn("journal")
func key(e: InputEvent) -> bool:
	var i := 0; for t in TABS: if t[0] == what: i = TABS.find(t)
	if e is InputEventJoypadButton:
		if what == "skills" and pick_ab != "" and Skills.rank(pick_ab) > 0:
			if e.button_index == JOY_BUTTON_RIGHT_SHOULDER: grip = 1; return true
			var n := [JOY_BUTTON_X, JOY_BUTTON_Y, JOY_BUTTON_B, JOY_BUTTON_A].find(e.button_index) if grip > 0 else -1; if n >= 0: grip = 2; _slot(n, pick_ab); return true
		if what == "map":
			match e.button_index:
				JOY_BUTTON_DPAD_RIGHT, JOY_BUTTON_DPAD_DOWN: chart.step(1); return true
				JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_UP: chart.step(-1); return true
				JOY_BUTTON_A: chart.walk(); return true
				JOY_BUTTON_X: var L := REGIONS.filter(func(r): return r in G.s.places); if L.size(): chart.show_region(L[wrapi(L.find(chart.region) + 1, 0, L.size())]); _legend(); Snd.ui("page"); return true
		if e.button_index == JOY_BUTTON_LEFT_SHOULDER: turn(TABS[wrapi(i - 1, 0, 5)][0]); return true
		if e.button_index == JOY_BUTTON_RIGHT_SHOULDER: turn(TABS[wrapi(i + 1, 0, 5)][0]); return true
		if e.button_index == JOY_BUTTON_X and what == "bag": _alt(); return true
		if e.button_index == JOY_BUTTON_Y and what == "bag":
			var k := 0; for c in CATS.size(): if CATS[c][0] == cat: k = c
			cat = CATS[(k + 1) % CATS.size()][0]; Snd.ui("press"); _fill(); return true
		return false
	var c = Keys.code(e); for t in TABS:
		if typeof(Keys.bind[t[0]]) == typeof(c) and Keys.bind[t[0]] == c:
			if t[0] == what: back()
			else: turn(t[0])
			return true
	if what == "skills" and pick_ab != "" and e is InputEventKey: for n in 4: if e.physical_keycode == KEY_1 + n: _slot(n, pick_ab); return true
	if what == "bag" and e is InputEventKey and e.physical_keycode == KEY_F: _alt(); return true
	return false

func box(x: float, y: float, w: float, h: float) -> Control: var c := Control.new(); c.mouse_filter = MOUSE_FILTER_IGNORE; body.add_child(c); c.set_anchors_and_offsets_preset(PRESET_CENTER_TOP); c.offset_left = x - 960; c.offset_top = y; c.offset_right = x - 960 + w; c.offset_bottom = y + h; return c
func sheet(x: float, y: float, w: float, h: float, inner: Control, o := {}) -> Pen.Sheet: var c := box(x, y, w, h); var s = Pen.Sheet.new(inner, o.get("l", 34), o.get("t", 30), o); c.add_child(s); Pen.full(s); return s

# ================================================================== the satchel
var cat := "gear"
var grid: GridContainer
var side: Control
var sel = null
var doll: Page.Stage3
var slots_ := {}
const CATS := [["gear", "All gear", "weapon"], ["weapon", "Weapons", "sword"], ["armour", "Armour", "chest"], ["jewel", "Jewellery", "ring"], ["use", "Draughts", "potion"], ["gems", "Gems", "gems"], ["mats", "Materials", "hardwood"], ["things", "Keepsakes", "letter"]]

func _bag() -> void:
	sel = null; var v = Pen.vbox(12); var h = Pen.hbox(6); for c in CATS: var t := Page.Tile.new(c[2], Pen.GOLD, 62.0); t.tooltip_text = c[1]; t.focus_mode = FOCUS_NONE; t.pressed.connect(func(): cat = c[0]; Snd.ui("press"); _fill()); h.add_child(t); t.set_meta("c", c[0])
	v.add_child(h); grid = GridContainer.new(); grid.columns = 6; grid.add_theme_constant_override("h_separation", 8); grid.add_theme_constant_override("v_separation", 8); var sc = Pen.scroll(grid); v.add_child(sc); var f = Pen.hbox(20); f.add_child(coins()); f.add_child(Pen.gap(4, true)); f.add_child(Pen.text("Level %d" % G.s.lvl, 24, Pen.DIM, "sc")); v.add_child(f); sheet(110, 126, 690, 860, v); grid.set_meta("tabs", h)
	var mid := box(820, 126, 560, 860); doll = Page.Stage3.new(400, 760); mid.add_child(doll); doll.position = Vector2(80, 30); var b := Body.create("hollis", {air = false}); doll.hold(b); doll.frame(1.9); _dress_doll(); var L := ["main", "off", "head", "chest", "hands"]; var R := ["amulet", "ring1", "ring2", "legs", "feet"]
	for i in 5: for q in [[L[i], 0.0], [R[i], 468.0]]: var c := Control.new(); mid.add_child(c); c.position = Vector2(q[1], 60 + i * 118); slots_[q[0]] = c
	_worn(); var st = Pen.text("", 21, Pen.PAPER, "num", {mid = true}); mid.add_child(st); Pen.at(st, 0, 790, 560, 60); st.set_meta("st", 1); _stats(st); side = box(1400, 126, 420, 860); _fill(); footer([["Enter", "Wear"], ["F", "Other hand / drop"], ["Esc", "Close"]] if not Keys.pad else [["A", "Wear"], ["X", "Other hand / drop"], ["Y", "Next pocket"], ["LB RB", "Turn page"], ["B", "Close"]])

func _stats(l: Label) -> void:
	var h: Hero = G.hero; if h == null: return
	h.refresh(); l.text = "Health %d   Breath %d   Power %d\nArmour %d%%   Critical %d%%   Toll +%d%%" % [h.max_hp, h.max_breath, h.power(), h.resist() * 100.0, h.stat("crit"), h.stat("toll")]

func _dress_doll() -> void:
	var b := doll.body; for s in ["head", "chest", "hands", "legs", "feet"]: b.wear(s, Hero.look_of(s, G.s.worn.get(s)))
	var w = G.s.worn.get("main"); if doll.has_meta("w") and is_instance_valid(doll.get_meta("w")): doll.get_meta("w").queue_free(); doll.remove_meta("w")
	if w: var m := Arms.model(Items.BASE[w.base][3]); if m: b.hold_in("l" if w.fam == "bow" else "r", m); b.hand("l" if w.fam == "bow" else "r", "grip"); doll.set_meta("w", m)

func tile_for(it: Dictionary, size_ := 92.0) -> Page.Tile: var t := Page.Tile.new(Page.sign_of(it), Items.col(it), size_, Page.look(it)); t.it = it; return t

func _worn() -> void:
	for s in slots_:
		Pen.clear(slots_[s]); var it = G.s.worn.get(s); var t: Page.Tile
		if it: t = tile_for(it, 88.0)
		else: t = Page.Tile.new({"main": "weapon", "off": "weapon", "ring1": "ring", "ring2": "ring"}.get(s, s), Color("4a3d30"), 88.0); t.seal.put("dim", 1.0)
		slots_[s].add_child(t); var sl: String = s; t.focus_entered.connect(func(): sel = {slot = sl, it = it}; _detail(it, null, "Worn")); t.pressed.connect(func(): _take_off(sl)); var c = Pen.text({"main": "First hand", "off": "Second hand"}.get(s, ""), 16, Pen.DIM, "sc", {mid = true}); slots_[s].add_child(c); Pen.at(c, -20, 88, 128, 20)

func _fill() -> void:
	Pen.clear(grid); for t in grid.get_meta("tabs").get_children(): t.seal.put("sel", 1.0 if t.get_meta("c") == cat else 0.0); t.seal.put("dim", 0.0 if t.get_meta("c") == cat else 0.6)
	var L := []
	match cat:
		"gear", "weapon", "armour", "jewel":
			var B: Array = G.s.bag.filter(func(it): return cat == "gear" or cat == "weapon" and it.slot == "weapon" or cat == "armour" and Items.ARMOUR.has(it.slot) or cat == "jewel" and it.slot in ["ring", "amulet"]); B.sort_custom(func(a, b): return Items.score(a) > Items.score(b) if a.get("isnew", false) == b.get("isnew", false) else a.get("isnew", false))
			for it in B: var t := tile_for(it); t.up = Items.score(it) > Items.score(_against(it)) + 0.5 if _against(it) else true; grid.add_child(t); t.focus_entered.connect(func(): sel = {it = it}; _detail(it, _against(it))); t.pressed.connect(func(): _wear(it, false)); L.append(t)
		"use": for k in G.s.potions: if int(G.s.potions[k]) > 0: var P: Dictionary = Items.POTIONS[k]; var t := Page.Tile.new("potion", Color(P.col)); t.n = int(G.s.potions[k]); grid.add_child(t); t.focus_entered.connect(func(): _note(P.name, P.txt, Color(P.col), "potion")); t.pressed.connect(func(): if G.hero: G.hero.drink(k); _fill()); L.append(t)
		"gems": for g in G.s.gems: if int(G.s.gems[g]) > 0: var E: Dictionary = Items.GEMS[g.get_slice(":", 0)]; var t := Page.Tile.new("gems", Color(E.col)); t.n = int(G.s.gems[g]); grid.add_child(t); t.focus_entered.connect(func():
			var s := ""; for q in [["weapon", "In a weapon"], ["armour", "In armour"], ["jewel", "In jewellery"]]:
				var e := Items.gem_fx(g, q[0]); s += "[g]%s[/g]  %s\n" % [q[1], Items.line(e[0], e[1])]
				_note(Items.gem_name(g), s, Color(E.col), "gems")); L.append(t)
		"mats":
			for k in G.s.mats: if int(G.s.mats[k]) > 0: var t := Page.Tile.new(k, Color(Items.MATS[k][1])); t.n = int(G.s.mats[k]); grid.add_child(t); t.focus_entered.connect(func(): _note(Items.MATS[k][0], "For the forge, and for rebuilding Ashgrove.", Color(Items.MATS[k][1]), k)); L.append(t)
			for k in G.s.herbs: if int(G.s.herbs[k]) > 0: var t := Page.Tile.new(k, Color(Items.HERBS[k][1])); t.n = int(G.s.herbs[k]); grid.add_child(t); t.focus_entered.connect(func(): _note(Items.HERBS[k][0], "For the stillroom.", Color(Items.HERBS[k][1]), k)); L.append(t)
		"things": for k in KEEP: if G.flag("item_" + k): var t := Page.Tile.new(KEEP[k][1], Pen.GOLD); grid.add_child(t); t.focus_entered.connect(func(): _note(KEEP[k][0], KEEP[k][2], Pen.GOLD, KEEP[k][1])); L.append(t)
	if L.size(): L[0].grab_focus.call_deferred()
	else: grid.add_child(Pen.text("  Nothing here yet.", 24, Pen.DIM, "fell_it")); _detail(null, null)
const KEEP := {"seal_marshal": ["The Marshal's Seal", "seal", "Surrendered on the field, and with some relief."], "seal_cupbearer": ["The Cupbearer's Seal", "seal", "It smells of tea."], "seal_chamberlain": ["The Chamberlain's Seal", "seal", "It has been polished every day for three hundred years."], "late_letter": ["A Late Letter", "letter", "\"Captain I. Vane, Sunward Third.\""], "maelis_knife": ["The Queen's Pruning Knife", "knife", "One in three. That's the rule."], "tea": ["A Chest of Tea", "tea", "It says TEA on it."], "midwife_bag": ["A Midwife's Bag", "bag", "Hot water, clean linen. For a girl in Harrowdene, when she's needed."]}

func _against(it: Dictionary):
	var s: String = it.slot; if s == "weapon":
		var a = G.s.worn.get("main"); var b = G.s.worn.get("off"); if b and b.fam == it.fam: return b
		else: return a
	if s == "ring":
		var a = G.s.worn.get("ring1"); var b = G.s.worn.get("ring2"); if a == null or a and b and Items.score(a) < Items.score(b): return a
		else: return b
	return G.s.worn.get(s)

func _detail(it, cmp, t := "") -> void:
	Pen.clear(side); if it == null: return
	it.erase("isnew") if it is Dictionary else null; var v = Pen.vbox(14); v.add_child(Page.card(it, 340.0, cmp if cmp != it else null, t)); if cmp and cmp != it: v.add_child(Pen.Rule.new(18.0)); v.add_child(Page.card(cmp, 340.0, null, "Now wearing"))
	var s = Pen.Sheet.new(Pen.scroll(v), 34, 30); side.add_child(s); Pen.full(s)
func _note(n: String, t: String, c: Color, ico: String) -> void: Pen.clear(side); var v = Pen.vbox(10); v.add_child(Pen.pic(ico, 72, c)); v.add_child(Pen.text(n, 33, c.lerp(Pen.PAPER, 0.35), "title", {wrap = true, w = 340})); v.add_child(Pen.Rule.new(12.0, false)); v.add_child(Pen.rich(t, 23, Pen.PAPER, {w = 340})); var s = Pen.Sheet.new(v, 34, 30); side.add_child(s); s.size = Vector2(420, 380)

func _wear(it: Dictionary, other: bool) -> void:
	var s: String = it.slot; if s == "weapon":
		s = "off" if other else "main"; var o = G.s.worn.get("off" if s == "main" else "main"); if o and o.fam == it.fam and not other: s = "off" if s == "main" else "main"
	elif s == "ring": s = "ring2" if other or (G.s.worn.get("ring1") and (not G.s.worn.get("ring2") or Items.score(G.s.worn.ring2) < Items.score(G.s.worn.ring1))) else "ring1"
	var was = G.s.worn.get(s); G.s.bag.erase(it); if was: G.s.bag.append(was)
	G.s.worn[s] = it; Snd.ui("equip"); _changed()
func _take_off(s: String) -> void:
	var it = G.s.worn.get(s); if it == null or s == "main": return
	else: G.s.worn.erase(s); G.s.bag.append(it); Snd.ui("equip"); _changed()
func _changed() -> void:
	if G.hero: G.hero.dress(); G.hero.refresh()
	G.bus.stats.emit(); _dress_doll(); _worn(); for c in body.find_children("*", "Label", true, false): if c.has_meta("st"): _stats(c)
	_fill()
func _alt() -> void:
	if sel == null or not sel.get("it"): return
	if sel.has("slot"): _take_off(sel.slot); return
	if sel.it.slot in ["weapon", "ring"]: _wear(sel.it, true)

# ================================================================== the paths
var pick_ab := ""
var tree: Trees
func _skills() -> void:
	pick_ab = ""; tree = Trees.new(); tree.book = self; var c := box(80, 118, 1330, 740); c.add_child(tree); Pen.full(tree); side = box(1430, 126, 410, 860); var h = Pen.hbox(12); var cb := box(110, 868, 1290, 130); cb.add_child(h); h.position = Vector2(0, 0)
	for k in Skills.CALL:
		var C: Dictionary = Skills.CALL[k]; var r := Skills.call_rank(k); var v = Pen.vbox(2); var t := Page.Tile.new(k, Color(C.col), 78.0); t.seal.put("square", 0.0); t.seal.put("dim", 0.0 if r > 0 else 1.0); if G.s.calling == k: t.seal.put("flash", 0.35)
		v.add_child(t); v.add_child(Pen.text(C.name, 19, Pen.PAPER if r > 0 else Pen.FAINT, "sc", {mid = true, w = 150})); t.size_flags_horizontal = SIZE_SHRINK_CENTER; h.add_child(v); t.focus_entered.connect(func(): _calling(k)); t.pressed.connect(func(): if Skills.call_rank(k) > 0: G.s.calling = k; Snd.ui("equip"); G.bus.stats.emit(); turn("skills"))
	tree.build(); _weave(h.get_children().map(func(q): return q.get_child(0))); footer([["Enter", "Learn"], ["1", "to"], ["4", "Place ability"], ["Esc", "Close"]] if not Keys.pad else [["A", "Learn"], ["RB + X Y B A", "Place ability"], ["LB RB", "Turn page"], ["B", "Close"]])

## Which tile the cross goes to next. Godot's own guess leaves some of them out.
func _weave(calls: Array) -> void:
	for i in 2: await get_tree().process_frame
	if what != "skills" or not is_instance_valid(tree): return
	var T: Array = tree.tiles.values() + calls; var at := {}; for t in T: at[t] = t.global_position + t.size * 0.5
	for a in T:
		for q in [[SIDE_LEFT, Vector2.LEFT], [SIDE_RIGHT, Vector2.RIGHT], [SIDE_TOP, Vector2.UP], [SIDE_BOTTOM, Vector2.DOWN]]:
			var best: Control = null; var bs := 1e9
			for b in T:
				var d: Vector2 = at[b] - at[a]; var along := d.dot(q[1]); if along < 12.0: continue
				var s := along + absf(d.dot(q[1].orthogonal())) * 1.9; if s < bs: bs = s; best = b
			if best: a.set_focus_neighbor(q[0], a.get_path_to(best))

func _calling(k: String) -> void:
	pick_ab = ""; Pen.clear(side); var C: Dictionary = Skills.CALL[k]; var r := Skills.call_rank(k); var v = Pen.vbox(9); v.add_child(Pen.text("Calling", 21, Pen.DIM, "sc")); v.add_child(Pen.text(C.name, 40, Color(C.col).lerp(Pen.PAPER, 0.25), "title")); var need := []; for p in C.need: need.append("%d in %s" % [C.need[p], String(p).capitalize()]); v.add_child(Pen.text("Needs " + ", ".join(need), 21, Pen.GREEN if r > 0 else Pen.DIM, "sc", {wrap = true, w = 330})); v.add_child(Pen.Rule.new(14.0, false))
	for i in 3: var h = Pen.hbox(10); h.add_child(Pen.text(["I", "II", "III"][i], 24, Pen.GOLD if r > i else Pen.FAINT, "fell", {w = 36})); h.add_child(Pen.text(C.txt[i], 22, Pen.PAPER if r > i else Pen.FAINT, "body", {wrap = true, w = 280})); v.add_child(h)
	v.add_child(Pen.text("Each rank needs %d more points in every path it asks for." % C.step, 20, Pen.DIM, "it", {wrap = true, w = 330})); if r > 0: v.add_child(Pen.text("This is who you are now" if G.s.calling == k else "Press to answer it", 23, Pen.HI, "fell_it", {wrap = true, w = 330}))
	var s = Pen.Sheet.new(v, 36, 32); side.add_child(s); s.size = Vector2(410, 560)

func show_skill(id: String) -> void:
	pick_ab = id if Skills.AB.has(id) else ""; Pen.clear(side); var D := Skills.def(id); var r := Skills.rank(id); var top := Skills.top(id); var col: Color = Hud.PATH[D.path]; var v = Pen.vbox(9); v.add_child(Pen.pic(id, 84, col.lerp(Pen.PAPER, 0.3))); v.add_child(Pen.text(D.name, 38, col.lerp(Pen.PAPER, 0.35), "title", {wrap = true, w = 330})); v.add_child(Pen.text("%s  ·  rank %d of %d" % [String(D.path).capitalize(), r, top], 21, Pen.DIM, "sc")); v.add_child(Pen.Rule.new(14.0, false))
	if Skills.AB.has(id):
		v.add_child(Pen.text("%d breath   ·   %d seconds" % [D.cost, D.cd], 22, Pen.BLUE, "num")); for i in 3: var h := Pen.hbox(10); h.add_child(Pen.text(["I", "II", "III"][i], 24, Pen.GOLD if r > i else Pen.FAINT, "fell", {w = 36})); h.add_child(Pen.text(D.ranks[i], 22, Pen.PAPER if r > i else Pen.DIM if r == i else Pen.FAINT, "body", {wrap = true, w = 280})); v.add_child(h)
	else: v.add_child(Pen.text(D.txt, 23, Pen.PAPER, "body", {wrap = true, w = 330}))
	v.add_child(Pen.gap(4)); if r < top: var ok = Skills.spent(D.path) >= D.need; v.add_child(Pen.text("Press to learn" if Skills.can(id) else "No points to spend" if ok else "Needs %d points in %s" % [D.need, String(D.path).capitalize()], 23, Pen.HI if Skills.can(id) else Pen.DIM, "fell_it", {wrap = true, w = 330}))
	if r > 0 and Skills.AB.has(id):
		v.add_child(Pen.text("Place it on", 21, Pen.DIM, "sc")); var h := Pen.hbox(10); for n in 4:
			var t := Page.Tile.new(G.s.slots[n], Hud.PATH[Skills.def(G.s.slots[n]).path] if G.s.slots[n] != "" else Pen.FAINT, 68.0); t.seal.put("square", 0.0); if G.s.slots[n] == id: t.seal.put("sel", 1.0)
			t.focus_mode = FOCUS_NONE; t.pressed.connect(func(): _slot(n, id)); var w := Pen.vbox(2); w.add_child(t); var cp := Pen.Cap.new("ab%d" % (n + 1), 24.0); cp.size_flags_horizontal = SIZE_SHRINK_CENTER; w.add_child(cp); h.add_child(w)
		v.add_child(h)
	var s := Pen.Sheet.new(v, 36, 32); side.add_child(s); s.size = Vector2(410, 720)

func _slot(n: int, id: String) -> void:
	if Skills.rank(id) <= 0: return
	for i in 4: if G.s.slots[i] == id: G.s.slots[i] = G.s.slots[n]
	G.s.slots[n] = id; Snd.ui("equip"); G.bus.stats.emit(); show_skill(id)

## Three trees that leaf as you spend points in them.
class Trees extends Control:
	var book: Book
	var pos := {}
	var tiles := {}
	const P := ["might", "finesse", "sorcery"]
	func _init() -> void: mouse_filter = MOUSE_FILTER_IGNORE
	func build() -> void:
		var W := 1330.0; var H := 740.0; for pi in 3:
			var p: String = P[pi]; var cx := W * (0.17 + 0.33 * pi); var ab := Skills.AB.keys().filter(func(k): return Skills.AB[k].path == p); var pa := Skills.PASSIVE.keys().filter(func(k): return Skills.PASSIVE[k].path == p); var i := 0
			for k in ab: pos[k] = Vector2(cx + (26.0 if i % 2 else -26.0), _y(Skills.AB[k].need)); i += 1
			i = 0; for k in pa:
				var s := -1.0 if i % 2 else 1.0; var n: int = Skills.PASSIVE[k].need; pos[k] = Vector2(cx + s * (150.0 + 26.0 * sin(i * 2.1)), _y(n + 0.6)); if n >= 16: pos[k] = Vector2(cx, 46.0)
				i += 1
			for k in ab + pa:
				var big = k in ab; var z := 84.0 if big else 62.0; var t := Page.Tile.new(k, Hud.PATH[p], z); t.seal.put("square", 0.0); add_child(t); t.position = pos[k] - Vector2(z, z) * 0.5; tiles[k] = t; t.focus_entered.connect(func(): book.show_skill(k)); t.pressed.connect(func():
					if Skills.learn(k): Snd.ui("learn"); G.hero.refresh() if G.hero else null; Vfxl.pop(self, pos[k], Hud.PATH[p]); refresh(); book.show_skill(k)
					else: Snd.ui("deny"))
			var l := Pen.text(["Might", "Finesse", "Sorcery"][pi], 36, Hud.PATH[p].lerp(Pen.PAPER, 0.3), "title", {mid = true, shade = true}); add_child(l); Pen.at(l, cx - 150, H - 42, 300, 44)
		var pt := Pen.text("", 27, Pen.HI, "fell_it", {shade = true}); add_child(pt); pt.position = Vector2(20, 4); pt.name = "Pts"; refresh(); tiles[Skills.AB.keys()[0]].grab_focus.call_deferred()
	func _y(n: float) -> float: return lerpf(636.0, 92.0, n / 15.6)
	func refresh() -> void:
		for k in tiles: var D := Skills.def(k); var r := Skills.rank(k); var open: bool = Skills.spent(D.path) >= D.need; tiles[k].seal.put("dim", 0.0 if r > 0 else 0.45 if open else 1.0); tiles[k].n = r; tiles[k].seal.put("flash", 0.0); tiles[k].get_meta("o").queue_redraw()
		get_node("Pts").text = "%d points to spend" % G.s.points if G.s.points > 0 else "Nothing to spend. Go and learn something."; queue_redraw()
	func _draw() -> void:
		for pi in 3:
			var p: String = P[pi]; var col: Color = Hud.PATH[p]; var cx := size.x * (0.17 + 0.33 * pi); var sp := Skills.spent(p); var bark := Color("3a2a1c"); var lit := bark.lerp(col, 0.42); var pts := []; for i in 41: var u := i / 40.0; pts.append(Vector2(cx + sin(u * 7.0 + pi) * 13.0 * u, lerpf(692.0, 60.0, u)))
			for i in 40: var u := i / 40.0; var w := lerpf(20.0, 2.5, pow(u, 0.7)); var on := u * 16.5 < sp + 0.5; draw_line(pts[i], pts[i + 1], (lit if on else bark).lerp(Color.BLACK, 0.1), w, true); draw_line(pts[i] - Vector2(w * 0.22, 0), pts[i + 1] - Vector2(w * 0.2, 0), Color(col.lerp(Color.WHITE, 0.2), 0.35 if on else 0.08), maxf(1.0, w * 0.22), true)
			for s in [-1.0, 1.0]: for j in 3: var a := pts[0] as Vector2; var b: Vector2 = a + Vector2(s * (30 + 34 * j), 14 + 3 * j); draw_line(a, a.lerp(b, 0.5) + Vector2(0, -3), bark, 9.0 - j * 2.0, true); draw_line(a.lerp(b, 0.5) + Vector2(0, -3), b, bark, 4.0, true)
			for k in pos:
				if Skills.def(k).path != p or not Skills.PASSIVE.has(k): continue
				var e: Vector2 = pos[k]; var y0 := minf(e.y + 52.0, 680.0); var st: Vector2 = pts[clampi(int((692.0 - y0) / 632.0 * 40.0), 0, 40)]; var c1 := st.lerp(e, 0.45) + Vector2(0, 24); var last := st; var on := Skills.rank(k) > 0; for i in range(1, 15): var u := i / 14.0; var q := st.lerp(c1, u).lerp(c1.lerp(e, u), u); draw_line(last, q, lit if on else bark, lerpf(8.0, 2.0, u), true); last = q
				if on: for i in 3 + 3 * Skills.rank(k): var u := 0.35 + 0.6 * fmod(i * 0.377, 1.0); var q := st.lerp(c1, u).lerp(c1.lerp(e, u), u); var a := i * 2.4 + pi; var z := 17.0 + 7.0 * fmod(i * 0.61, 1.0); draw_set_transform(q + Vector2(cos(a) * 17.0, sin(a) * 13.0 - 4.0), a, Vector2.ONE); draw_texture_rect(Pen.icon("leaf" if p != "sorcery" else "quest"), Rect2(-z * 0.5, -z * 0.5, z, z), false, Color(col.lerp(Color("f0b04a"), 0.35 + 0.3 * sin(i * 1.7)), 0.85)); draw_set_transform(Vector2.ZERO)

class Vfxl extends Control:
	var t := 0.0
	var c := Color.WHITE
	static func pop(on: Control, p: Vector2, col: Color) -> void: var v := Vfxl.new(); v.c = col; v.position = p; v.mouse_filter = MOUSE_FILTER_IGNORE; on.add_child(v)
	func _process(d: float) -> void: t += d; queue_redraw(); if t > 0.8: queue_free()
	func _draw() -> void:
		var u := t / 0.8; draw_arc(Vector2.ZERO, 40.0 + 70.0 * u, 0, TAU, 48, Color(c.lerp(Color.WHITE, 0.4), 1.0 - u), 5.0 * (1.0 - u) + 0.5, true); for i in 14: var a := i * TAU / 14.0; var r := 34.0 + 120.0 * sqrt(u); var z := 18.0 * (1.0 - u); draw_set_transform(Vector2(cos(a), sin(a)) * r + Vector2(0, 40.0 * u * u), a + u * 4.0, Vector2.ONE); draw_texture_rect(Pen.icon("leaf"), Rect2(-z * 0.5, -z * 0.5, z, z), false, Color(c, 1.0 - u))

# ================================================================== the journal
func _journal() -> void:
	var v := Pen.vbox(2); var first: Control = null; var right := box(700, 126, 1120, 860)
	for grp in [["The Long Autumn", func(b, id): return b.get("main", false) and Quests.running(id)], ["Errands", func(b, id): return not b.get("main", false) and Quests.running(id)], ["Finished", func(_b, id): return G.q(id) >= Quests.last(id)]]:
		var ids := Quests.BOOK.keys().filter(func(id): return grp[1].call(Quests.BOOK[id], id)); if ids.is_empty(): continue
		v.add_child(Pen.text(grp[0], 22, Pen.DIM, "sc")); for id in ids: var b := Pen.Btn.new(Quests.BOOK[id].name, func(): if Quests.running(id): G.s.tracked = id; Snd.ui("equip"); turn("journal"), {size = 27, icon = "quest" if G.s.tracked == id else "", tag = ""}); v.add_child(b); b.focus_entered.connect(func(): _quest(right, id)); if first == null or G.s.tracked == id: first = b
		v.add_child(Pen.gap(10))
	sheet(110, 126, 570, 860, Pen.scroll(v)); if first: first.grab_focus.call_deferred()
	footer([["Enter", "Follow"], ["Esc", "Close"]] if not Keys.pad else [["A", "Follow"], ["B", "Close"]])

func _quest(c: Control, id: String) -> void:
	Pen.clear(c); var b: Dictionary = Quests.BOOK[id]; var n := G.q(id); var v := Pen.vbox(12); v.add_child(Pen.text(b.name, 50, Color("4a2c14"), "title")); v.add_child(Pen.text(b.note, 27, Color("5c4026"), "fell_it", {wrap = true, w = 940})); v.add_child(Pen.Rule.new(20.0)); v.get_child(2).col = Color("7a5228")
	for k in b.steps:
		if k > n: continue
		var h := Pen.hbox(14); var past: bool = k < n; h.add_child(Pen.pic("check" if past else "quest", 28, Color("7a6a50") if past else Color("b0561c"))); h.add_child(Pen.text(b.steps[k][0] if past else G.main.quests.goal(id)[0], 26, Color("85735a") if past else Color("2e1c0e"), "body", {wrap = true, w = 860})); v.add_child(h)
	if n >= Quests.last(id): v.add_child(Pen.text("Nothing is left undone.", 27, Color("6a4a2a"), "fell_it"))
	v.add_child(Pen.gap(8, true)); if n < Quests.last(id): v.add_child(Pen.text("You are following this" if G.s.tracked == id else "Press to follow", 23, Color("8a5a28"), "sc"))
	var s := Pen.Sheet.new(v, 70, 58, {paper = 1.0}); c.add_child(s); Pen.full(s)

# ================================================================== the map
var chart: Chart
func _map() -> void:
	chart = Chart.new(); var c := box(110, 126, 1330, 860); var fr := Pen.Sheet.new(null, 0, 0); c.add_child(fr); Pen.full(fr); c.add_child(chart); Pen.full(chart); chart.offset_left = 20; chart.offset_top = 20; chart.offset_right = -20; chart.offset_bottom = -20; chart.clip_contents = true; side = box(1460, 126, 360, 860); chart.go = arg if arg is Callable else Callable(); chart.show_region(G.s.region if Main.PLACES[G.s.region].mood != "indoors" else Main.PLACES[G.s.region].from); _legend(); footer([["Left Mouse", "Drag"], ["Wheel", "Closer"], ["Esc", "Close"]] if not Keys.pad else [["LS", "Move"], ["RS", "Closer"], ["D-pad", "Next stone"]] + ([["A", "Walk there"]] if chart.go.is_valid() else []) + [["X", "Next region"], ["LB RB", "Turn page"], ["B", "Close"]])

const REGIONS := ["amberwold", "waiting", "overbloom", "glassnoon", "stillwater", "evergold"]
func _legend() -> void:
	Pen.clear(side); var v := Pen.vbox(6); v.add_child(Pen.text("Places", 22, Pen.DIM, "sc")); for r in REGIONS: if r in G.s.places: var b := Pen.Btn.new(Main.PLACES[r].title, func(): chart.show_region(r); _legend(), {size = 25, icon = "npc" if r == G.s.region else ""}); b.on = chart.region == r; b.focus_mode = FOCUS_NONE; v.add_child(b)
	v.add_child(Pen.Rule.new(22.0)); var T := chart.tally(); for q in T: var h := Pen.hbox(10); h.add_child(Pen.pic(q[0], 26, Pen.GOLD)); h.add_child(Pen.text(q[1], 22, Pen.PAPER, "body", {grow = true})); h.add_child(Pen.text("%d of %d" % [q[2], q[3]], 22, Pen.GREEN if q[2] >= q[3] else Pen.DIM, "num")); v.add_child(h)
	var s := Pen.Sheet.new(v, 30, 28); side.add_child(s); Pen.full(s)

class Chart extends Control:
	var region := ""
	var data := {}
	var tex: Texture2D
	var zoom := 1.0
	var off := Vector2.ZERO
	var lo := Vector2(-512, -512)
	var span := 1024.0
	var hover := ""
	var go := Callable()          # travelling from a waystone
	static var files := {}
	func _init() -> void: mouse_filter = MOUSE_FILTER_STOP; focus_mode = FOCUS_ALL
	static func info(r: String) -> Dictionary:
		if G.region and G.s.region == r: return G.region.data
		if not files.has(r): var p := "res://assets/world/%s/region.json" % r; files[r] = JSON.parse_string(FileAccess.get_file_as_string(p)) if FileAccess.file_exists(p) else {}
		return files[r]
	func show_region(r: String) -> void:
		region = r; data = info(r); var p := "res://assets/world/%s/map.jpg" % r; tex = load(p) if ResourceLoader.exists(p) else null; span = float(data.get("size", 1024)); lo = Vector2(-span * 0.5, -span * 0.5); zoom = 1.35; off = Vector2.ZERO; if r == G.s.region and G.hero and is_instance_valid(G.hero): off = -(_uv(G.hero.global_position) - Vector2(0.5, 0.5)); off = off.clamp(Vector2(-0.4, -0.4), Vector2(0.4, 0.4))
		queue_redraw()
	func _uv(p: Vector3) -> Vector2: return (Vector2(p.x, p.z) - lo) / span
	func _at(p: Vector3) -> Vector2: return (_uv(p) - Vector2(0.5, 0.5) + off) * size.y * zoom + size * 0.5
	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseMotion:
			if e.button_mask & 1: off += e.relative / (size.y * zoom); off = off.clamp(Vector2(-0.6, -0.6), Vector2(0.6, 0.6))
			else: hover = ""; for w in _ways(): if _at(w[1]).distance_to(e.position) < 26.0: hover = w[0]
			queue_redraw()
		elif e is InputEventMouseButton and e.pressed:
			if e.button_index == MOUSE_BUTTON_WHEEL_UP: zoom = minf(zoom * 1.15, 5.0)
			elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN: zoom = maxf(zoom / 1.15, 0.9)
			elif e.button_index == MOUSE_BUTTON_LEFT: walk()
			queue_redraw()
	func walk() -> void: if hover != "" and go.is_valid() and hover in G.s.way: go.call(region, hover)
	## With a controller there is no pointer. The middle of the chart is the pointer, and the cross goes from stone to stone.
	func step(n: int) -> void:
		var L := _ways().filter(func(w): return w[0] in G.s.way); if L.is_empty(): return
		L.sort_custom(func(a, b): return a[1].x < b[1].x); var i := -1; for k in L.size(): if L[k][0] == hover: i = k
		i = wrapi(i + n, 0, L.size()) if i >= 0 else 0 if n > 0 else L.size() - 1; hover = L[i][0]; Snd.ui("hover"); create_tween().tween_property(self, "off", -(_uv(L[i][1]) - Vector2(0.5, 0.5)), 0.22).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	func _process(d: float) -> void:
		var v := Vector2(Keys.axis(JOY_AXIS_LEFT_X) + Keys.keys(KEY_A, KEY_D) + Keys.keys(KEY_LEFT, KEY_RIGHT), Keys.axis(JOY_AXIS_LEFT_Y) + Keys.keys(KEY_W, KEY_S) + Keys.keys(KEY_UP, KEY_DOWN)); if v != Vector2.ZERO: off = (off - v * d * 0.8 / zoom).clamp(Vector2(-0.6, -0.6), Vector2(0.6, 0.6))
		zoom = clampf(zoom * exp(-Keys.axis(JOY_AXIS_RIGHT_Y) * d * 1.8), 0.9, 5.0)
		if Keys.pad:
			hover = ""; var bd := 46.0; for w in _ways(): var q := _at(w[1]).distance_to(size * 0.5); if q < bd: bd = q; hover = w[0]
		queue_redraw()
	func _ways() -> Array:
		var o := []; for it in data.get("items", []): if it.k == "play/waystone": o.append([it.id, Vector3(it.x, 0, it.z), it.get("name", "")])
		return o
	func tally() -> Array:
		var o := []; var I: Array = data.get("items", []); for q in [["waystone", "Waystones", "play/waystone"], ["chestbox", "Chests", "play/chest"], ["whisper", "Whisperstones", "play/whisperstone"], ["dig", "Disturbed earth", "play/dig"], ["letter", "Lucan's letters", "play/lucan_letter"], ["lore", "Pages", "play/lore"]]: var L := I.filter(func(i): return i.k == q[2]); if L.size(): o.append([q[0], q[1], L.filter(func(i): return i.get("id", "") in G.s.way or i.get("id", "") in G.s.lore or G.s.done.has(i.get("id", ""))).size(), L.size()])
		return o
	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("14100c")); var S := size.y * zoom; var o := size * 0.5 + (off - Vector2(0.5, 0.5)) * S; if tex: draw_texture_rect(tex, Rect2(o, Vector2(S, S)), false, Color(1.0, 0.94, 0.82))
		else: draw_string(Pen.font("fell_it"), size * 0.5 - Vector2(160, 0), "Nobody has drawn this place.", HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Pen.DIM)
		var f := Pen.font("fell_it"); var z := clampf(24.0 * sqrt(zoom), 22.0, 44.0)
		for p in data.get("places", []): var q := _at(Vector3(p[1], 0, p[2])); _word(f, q, p[0], 26, Pen.PAPER)
		for it in data.get("items", []):
			var k: String = String(it.k).get_file(); var id: String = it.get("id", ""); var p := Vector3(it.x, 0, it.z); if not G.test(it.get("g", "")): continue
			match k:
				"waystone": var on: bool = id in G.s.way; _mark("waystone", p, z * (1.25 if hover == id else 1.0), Pen.HI if on else Pen.FAINT); if on and (hover == id or zoom > 1.8): _word(f, _at(p) + Vector2(0, z * 0.95), it.get("name", ""), 22, Pen.HI)
				"shrine": _mark("shrine", p, z, Pen.HI if G.done(id) else Pen.PAPER)
				"gate": _mark("gate", p, z * 1.1, Pen.GOLD); _word(f, _at(p) + Vector2(0, z), it.get("name", ""), 22, Pen.PAPER)
				"door": if G.s.places.has(it.get("to", "")) or not it.has("hide"): _mark("door", p, z * 0.9, Pen.PAPER)
				"heartbloom": _mark("flower", p, z, Color("ff8ac0") if not G.done(id) else Pen.FAINT)
				"chest", "whisperstone", "dig", "lucan_letter": if G.done(id): _mark({"chest": "chestbox", "whisperstone": "whisper", "dig": "dig", "lucan_letter": "letter"}[k], p, z * 0.62, Color(Pen.DIM, 0.8))
		if region == G.s.region and G.main and G.region and G.hero:
			for id in Quests.BOOK: if Quests.running(id): var g: Array = G.main.quests.goal(id); if g[1] != null: _mark("quest", g[1], z * (1.4 if id == G.s.tracked else 0.95), Pen.HI if id == G.s.tracked else Color("d88a4a"))
			for n in Npc.list: if n.visible and n.node != "" and n.who not in ["", "x"] and not String(n.who).begins_with("villager"): _mark("talk", n.global_position, z * 0.62, Pen.PAPER)
			var h: Vector2 = _at(G.hero.global_position); var a: float = G.hero.facing; var d := Vector2(sin(a), cos(a)); var s := Vector2(-d.y, d.x); draw_circle(h, 17.0, Color(1.0, 0.5, 0.2, 0.22 + 0.1 * sin(Time.get_ticks_msec() * 0.005))); draw_colored_polygon(PackedVector2Array([h + d * 17.0, h - d * 10.0 + s * 10.0, h - d * 5.0, h - d * 10.0 - s * 10.0]), Color("ff7a3a")); draw_polyline(PackedVector2Array([h + d * 17.0, h - d * 10.0 + s * 10.0, h - d * 5.0, h - d * 10.0 - s * 10.0, h + d * 17.0]), Color("fff0d0"), 1.6, true)
		if Keys.pad: _aim()
	func _aim() -> void: var c := size * 0.5; draw_arc(c, 21.0, 0.0, TAU, 40, Color(0.06, 0.04, 0.03, 0.7), 5.0, true); draw_arc(c, 21.0, 0.0, TAU, 40, Pen.HI if hover != "" else Pen.GOLD, 2.0, true); for a in 4: var d := Vector2.RIGHT.rotated(a * PI * 0.5); draw_line(c + d * 21.0, c + d * 29.0, Pen.GOLD, 2.0, true)
	func _mark(i: String, p: Vector3, z: float, c: Color) -> void: var q := _at(p); draw_circle(q, z * 0.62, Color(0.05, 0.035, 0.025, 0.55 * c.a)); draw_texture_rect(Pen.icon(i), Rect2(q - Vector2(z, z) * 0.5, Vector2(z, z)), false, c)
	func _word(f: Font, q: Vector2, t: String, s: int, c: Color) -> void: var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, s).x; draw_string_outline(f, q + Vector2(-w * 0.5, 8), t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, 9, Color(0.06, 0.04, 0.03, 0.75)); draw_string(f, q + Vector2(-w * 0.5, 8), t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, c)

# ================================================================== the codex
var shelf := "beasts"
const SHELVES := [["beasts", "Bestiary", "beast"], ["people", "People", "people"], ["places", "Places", "place"], ["year", "The Year", "year"], ["pages", "Pages", "page"], ["voices", "Voices", "whisper"], ["rites", "Last Rites", "rite"], ["lessons", "Lessons", "lesson"]]
func _codex() -> void:
	var v := Pen.vbox(2); for s in SHELVES: var b := Pen.Btn.new(s[1], func(): shelf = s[0]; turn("codex"), {size = 26, icon = s[2], tag = _count(s[0])}); b.on = s[0] == shelf; v.add_child(b)
	sheet(110, 126, 330, 860, v, {l = 24}); var L := Pen.vbox(0); side = box(850, 126, 970, 860); var first: Control = null
	for e in _entries(shelf):
		var b := Pen.Btn.new(e.name if e.known else "Not yet", func(): if e.has("play"): e.play.call(), {size = 24, icon = e.get("icon", "")}); b.disabled = not e.known; if not e.known: b.focus_mode = FOCUS_NONE
		if e.get("fresh", false): b.tag = "•"
		L.add_child(b); b.focus_entered.connect(func(): _entry(e); if e.has("of"): Lore.looked(e.of); b.tag = ""; b.queue_redraw()); if first == null and e.known: first = b
	sheet(455, 126, 380, 860, Pen.scroll(L), {l = 22}); if first: first.grab_focus.call_deferred()
	else: side.add_child(Pen.text("Nothing written here yet.", 28, Pen.DIM, "fell_it"))
	footer([["Enter", "Listen"], ["Esc", "Close"]] if shelf == "voices" and not Keys.pad else [["Esc", "Close"]] if not Keys.pad else [["LB RB", "Turn page"], ["B", "Close"]])

func _count(s: String) -> String: var E := _entries(s); return ("•  " if E.any(func(e): return e.get("fresh", false)) else "") + "%d/%d" % [E.filter(func(e): return e.known).size(), E.size()]
func _entries(s: String) -> Array:
	var o := []
	match s:
		"beasts": for k in Bestiary.D: var d: Dictionary = Bestiary.D[k]; if d.has("moves") and d.get("tier", "") != "" and k != "stag": o.append({name = d.name, known = int(G.s.seen.get(k, 0)) > 0, beast = k, text = d.get("lore", "")})
		"people", "places", "year": for e in Lore.ENTRY: if e.shelf == s: o.append({name = e.name, known = Lore.known(e), text = "\n\n".join(Lore.pages(e)), paper = true, fresh = Lore.fresh(e), of = e})
		"pages": for k in Lore.BOOK: var b: Dictionary = Lore.BOOK[k]; o.append({name = b.name, known = k in G.s.lore, text = b.text, by = b.by, paper = true})
		"voices":
			for q in [["a", "hart", "The Hart"], ["w", "king", "The King"], ["o", "may", "The Mother"], ["g", "sun", "The Prince"], ["b", "boots", "The Boots"]]: for i in 5: var id := "whisper_%s%d" % [q[0], i + 1]; var n := "whisper.%s%d" % [q[1], i + 1]; o.append({name = "%s, %s" % [q[2], ["one", "two", "three", "four", "five"][i]], known = id in G.s.stones, icon = "whisper", text = _said(n), paper = true, play = func(): _speak(n)})
			for i in 6: var n := "lucan.letter%d" % (i + 1); o.append({name = "Lucan's letter, %s" % ["one", "two", "three", "four", "five", "six"][i], known = "letter_%d" % (i + 1) in G.s.letters, icon = "letter", text = _said(n), paper = true, play = func(): _speak(n)})
		"rites": for k in EPITAPH: o.append({name = EPITAPH[k][0], known = G.s.rites.has(k), text = EPITAPH[k][1], stone = true, icon = "rite"})
		"lessons": for k in Lore.LESSON: var l: Dictionary = Lore.LESSON[k]; o.append({name = l.name, known = k in G.s.lessons, text = Lore.fill(l.text), icon = l.icon})
	return o
func _said(n: String) -> String:
	var t := ""; for l in Tale.nodes.get(n, {}).get("lines", []): if l.t == "say": t += Tale.rich(l.text) + "\n\n"
	return t.strip_edges()
func _speak(n: String) -> void: for l in Tale.nodes.get(n, {}).get("lines", []): if l.t == "say": Snd.say(l.who, l.id); return
const EPITAPH := {"tansy": ["Mother Tansy Oakley", "MOTHER TANSY OAKLEY\n\nShe did not look well.\nShe looked finished,\nand was pleased with it."], "tobin": ["Tobin Baxter", "TOBIN BAXTER\n\nMILLER\n\nIt was never the bread."], "choir": ["The Choir of Alder Mere", "TWELVE VOICES\n\nIN THE KEY OF THE LAKE\n\nThey got to the end."], "gardener": ["Joss", "JOSS\n\nHEAD GARDENER\n\nOne in three.\nHe was the third."], "sabbas": ["Sabbas", "SABBAS\n\nHere, at last,\nis some shade."], "spearman": ["The Spearman", "A SPEARMAN\n\nEverybody minded the spear.\nHe didn't."], "watchman": ["The Watchman", "A WATCHMAN\n\nRelieved."], "beekeeper": ["The Beekeeper", "A KEEPER OF BEES\n\nThey have been told."], "dog": ["An Old Dog", "GOOD DOG"], "private": ["The Private", "A PRIVATE SOLDIER\n\nEverybody won."], "lovers": ["The Lovers", "TWO PEOPLE\n\nOne stone.\nThey asked for it narrow."], "midwife": ["The Midwife", "A MIDWIFE\n\nShe was there for the start.\nIt seemed only fair\nto be here."], "footman": ["The Footman", "A FOOTMAN\n\nThe tray has been taken."]}

func _entry(e: Dictionary) -> void:
	Pen.clear(side); if e.has("beast"): _beast(e); return
	var stone: bool = e.get("stone", false); var paper: bool = e.get("paper", false); var v := Pen.vbox(16); v.add_child(Pen.text(e.name, 46, Color("4a2c14") if paper else Pen.PAPER, "title", {wrap = true, w = 800, mid = stone})); if e.has("by"): v.add_child(Pen.text(e.by, 25, Color("7a5a36"), "fell_it"))
	v.add_child(Pen.Rule.new(20.0)); if paper: v.get_child(-1).col = Color("7a5228")
	if stone: v.add_child(Pen.text(e.text, 36, Color("cfc8bc"), "fell", {mid = true, wrap = true, w = 800}))
	else: v.add_child(Pen.rich(e.text, 28, Color("33200f") if paper else Pen.PAPER, {w = 800, font = "fell" if paper else "body"}))
	if e.has("play"): v.add_child(Pen.text("Press to listen", 23, Color("8a5a28"), "sc"))
	var s := Pen.Sheet.new(Pen.scroll(v), 72, 58, {paper = 1.0 if paper else 0.0}); side.add_child(s); Pen.full(s)

func _beast(e: Dictionary) -> void:
	var k: String = e.beast; var d: Dictionary = Bestiary.D[k]; var n := int(G.s.seen.get(k, 0)); var s := Pen.Sheet.new(null); side.add_child(s); Pen.full(s); var st := Page.Stage3.new(900, 560); side.add_child(st); st.position = Vector2(35, 20)
	if d.get("model", "") != "":
		var f := Foe.portrait(k); st.hold(f[0]); st.frame(f[1], f[2])
	var v := Pen.vbox(8); side.add_child(v); v.position = Vector2(60, 590); v.custom_minimum_size.x = 850; v.add_child(Pen.text(d.get("title", d.name), 44, Pen.PAPER, "title", {shade = true})); v.add_child(Pen.text("%d laid to rest" % n, 22, Pen.GOLD, "sc")); v.add_child(Pen.text(d.get("lore", ""), 26, Pen.PAPER, "fell_it", {wrap = true, w = 850})); var t := ""
	for q in [["weak", "Fears", ""], ["res", "Shrugs off", ""]]: if d.has(q[0]): var L: Array = d[q[0]] if d[q[0]] is Array else d[q[0]].keys() if d[q[0]] is Dictionary else [d[q[0]]]; t += "[g]%s[/g] %s.   " % [q[1], ", ".join(L.map(func(x): return {"fire": "fire", "ice": "cold", "storm": "storm", "rot": "rot", "bleed": "bleeding", "phys": "steel", "soul": "the scythe"}.get(x, x)))]
	if t != "" and (n >= 3 or d.get("tier", "") == "boss"): v.add_child(Pen.rich(t, 24, Pen.PAPER, {w = 850}))
	elif t != "": v.add_child(Pen.text("Meet a few more, and you'll learn what they mind.", 22, Pen.FAINT, "it"))
