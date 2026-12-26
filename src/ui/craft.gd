class_name Craft
extends Page
## The people of Ashgrove at work: forge, stillroom, gems, trade, rebuilding, waystones, trophies and the Toll Ring.

var tab := ""
var list_: VBoxContainer
var side: Control
var tabs_: HBoxContainer
var sel = null
var purse: Control
var spot := 0
const HEAD := {"smith": ["The Forge", "\"Hold it still. No, stiller than that.\""], "still": ["The Stillroom", "\"Don't sniff that one.\""], "gems": ["The Library", "\"Kindly do not breathe on the rimestone.\""], "shop": ["The Trader's Cart", "\"Everything must go. So must I.\""], "arena": ["The Toll Ring", "\"Fifteen bells. Nobody has heard the last.\""], "trophies": ["The Trophy Hall", "What they left behind"], "way": ["Resting", ""], "restore": ["Ashgrove", "Put it back the way it was, or better"]}
const TABS := {"smith": [["temper", "Temper", "hammer"], ["salvage", "Salvage", "scrap"], ["buy", "Buy", "coin"]], "still": [["brew", "Brew", "potion"], ["try", "Experiment", "still"]], "gems": [["set", "Set", "gems"], ["fuse", "Fuse", "soulamber"], ["buy", "Buy", "coin"]], "shop": [["buy", "Buy", "coin"], ["sell", "Sell", "bag"]]}

func build() -> void:
	match what:
		"way": _way(); return
		"restore": _restore(); return
		"arena": _arena(); return
		"trophies": _trophies(); return
	var H: Array = HEAD.get(what, ["", ""]); head(H[0], H[1]); tabs_ = Pen.hbox(8); add_child(tabs_); tabs_.set_anchors_and_offsets_preset(PRESET_CENTER_TOP); tabs_.grow_horizontal = GROW_DIRECTION_BOTH; tabs_.offset_top = 178; tabs_.alignment = BoxContainer.ALIGNMENT_CENTER
	for t in TABS[what]: var b := Pen.Btn.new(t[1], func(): _turn(t[0]), {size = 28, mid = 1, w = 220, icon = t[2], grow = false}); b.focus_mode = FOCUS_NONE; b.set_meta("k", t[0]); tabs_.add_child(b)
	list_ = Pen.vbox(2); var c := box(190, 246, 760, 730); var s := Pen.Sheet.new(Pen.scroll(list_), 30, 28); c.add_child(s); Pen.full(s); side = box(980, 246, 750, 730); purse = coins(); var pc := box(190, 984, 500, 40); pc.add_child(purse); footer([["Enter", "Do it"], ["Esc", "Leave"]] if not Keys.pad else [["A", "Do it"], ["LB RB", "Turn"], ["B", "Leave"]]); _turn(TABS[what][0][0])

func box(x: float, y: float, w: float, h: float) -> Control: var c := Control.new(); c.mouse_filter = MOUSE_FILTER_IGNORE; add_child(c); c.set_anchors_and_offsets_preset(PRESET_CENTER_TOP); c.offset_left = x - 960; c.offset_top = y; c.offset_right = x - 960 + w; c.offset_bottom = y + h; return c

func key(e: InputEvent) -> bool:
	if not TABS.has(what) or not e is InputEventJoypadButton: return false
	var L: Array = TABS[what].map(func(t): return t[0]); if e.button_index == JOY_BUTTON_LEFT_SHOULDER: _turn(L[wrapi(L.find(tab) - 1, 0, L.size())]); return true
	if e.button_index == JOY_BUTTON_RIGHT_SHOULDER: _turn(L[wrapi(L.find(tab) + 1, 0, L.size())]); return true
	return false

func _turn(k: String, keep := false) -> void:
	if not keep: spot = 0
	tab = k; for b in tabs_.get_children(): b.on = b.get_meta("k") == k
	Pen.clear(list_); Pen.clear(side); purse.get_child(1).text = "%d pennies" % G.s.pennies; call("_%s_%s" % [what, k]); var B := list_.get_children().filter(func(b): return b is Button and b.focus_mode != FOCUS_NONE); if B.size(): B[mini(spot, B.size() - 1)].grab_focus.call_deferred()
	else: list_.add_child(Pen.text("Nothing for this today.", 25, Pen.DIM, "fell_it"))

func row(t: String, ico: String, col: Color, tag: String, on_see: Callable, on_do: Callable, ok := true) -> Pen.Btn:
	var b := Pen.Btn.new(t, Callable(), {size = 25, icon = ico, tag = tag}); list_.add_child(b); var i := b.get_index(); b.focus_entered.connect(func(): spot = i; Pen.clear(side); on_see.call()); b.pressed.connect(func():
		if ok: on_do.call(); _turn(tab, true)
		else: Snd.ui("deny")); b.set_meta("col", col); b.self_modulate = Color(1, 1, 1, 1.0 if ok else 0.55); return b

func panel(v: Control) -> void: var s := Pen.Sheet.new(Pen.scroll(v), 40, 34); side.add_child(s); Pen.full(s)
func needs(d: Dictionary, have: Dictionary, names: Dictionary) -> Control:
	var h := Pen.hbox(18); for k in d: var q := Pen.hbox(6); var n := int(have.get(k, 0)); q.add_child(Pen.pic(k, 34, Color(names[k][1]))); q.add_child(Pen.text("%d / %d" % [n, d[k]], 25, Pen.GREEN if n >= d[k] else Pen.RED, "num")); q.tooltip_text = names[k][0]; h.add_child(q)
	return h
func has_(d: Dictionary, have: Dictionary) -> bool:
	for k in d: if int(have.get(k, 0)) < d[k]: return false
	return true
func pay(d: Dictionary, have: Dictionary) -> void: for k in d: have[k] = int(have.get(k, 0)) - d[k]
static func price(base: float) -> int: return maxi(1, int(base * (1.0 - 0.06 * int(G.s.trades.words))))
static func fetch(base: float) -> int: return maxi(1, int(base * (1.0 + 0.05 * int(G.s.trades.words))))
func gear() -> Array:
	var o := []; for s in Items.SLOTS: if G.s.worn.get(s): o.append(G.s.worn[s])
	var B: Array = G.s.bag.duplicate(); B.sort_custom(func(a, b): return Items.score(a) > Items.score(b)); return o + B
func worn(it: Dictionary) -> bool:
	for s in G.s.worn: if G.s.worn[s] == it: return true
	return false

## A trade point can be spent with whoever teaches it.
func lesson_row(k: String) -> void:
	if int(G.s.trade_pts) <= 0 or int(G.s.trades[k]) >= 5: return
	row("Learn %s" % Skills.TRADE[k].name, "learn", Pen.HI, "rank %d of 5" % int(G.s.trades[k]), func(): panel(_teach(k)), func(): G.s.trades[k] = int(G.s.trades[k]) + 1; G.s.trade_pts -= 1; Snd.ui("learn"); G.toast("%s, rank %d" % [Skills.TRADE[k].name, int(G.s.trades[k])], "good"))
static func per(k: String, r: int) -> String:
	match k:
		"smith": return Skills.TRADE.smith.per % [3 + r, 20 * r]
		"still": return Skills.TRADE.still.per % [12 * r, 3 + r]
		"gem": return Skills.TRADE.gem.per % [8 * r, "yes" if r >= 2 else "from rank 2"]
		"grave": return Skills.TRADE.grave.per % [34 + 10 * r, 13 * r]
	return Skills.TRADE.words.per % [6 * r, r]
func _teach(k: String) -> Control:
	var v := Pen.vbox(12); var r := int(G.s.trades[k]); v.add_child(Pen.text(Skills.TRADE[k].name, 42, Pen.HI, "title")); v.add_child(Pen.text(Skills.TRADE[k].txt, 26, Pen.PAPER, "fell_it", {wrap = true, w = 640})); v.add_child(Pen.Rule.new(18.0)); v.add_child(Pen.text("Now", 21, Pen.DIM, "sc")); v.add_child(Pen.text(per(k, r), 24, Pen.PAPER, "body", {wrap = true, w = 640})); if r < 5: v.add_child(Pen.text("Next rank", 21, Pen.DIM, "sc")); v.add_child(Pen.text(per(k, r + 1), 24, Pen.GREEN, "body", {wrap = true, w = 640}))
	return v

# ------------------------------------------------------------------ the forge
func _smith_temper() -> void:
	lesson_row("smith"); var top: int = 3 + int(G.s.trades.smith)
	for it in gear():
		if not (it.slot == "weapon" or Items.ARMOUR.has(it.slot)): continue
		var c := Items.temper_cost(it); var full: bool = it.temper >= top; var ok := not full and has_(c, G.s.mats)
		row(it.name, Page.sign_of(it), Items.col(it), ("+%d" % it.temper if it.temper > 0 else "") + ("  worn" if worn(it) else ""), func():
			var v := Pen.vbox(12); v.add_child(Page.card(it, 640.0)); v.add_child(Pen.Rule.new(18.0)); var after: Dictionary = it.duplicate(true); after.temper += 1; var a := Items.dmg(it) + Items.arm(it); var b := Items.dmg(after) + Items.arm(after); v.add_child(Pen.text("As hot as this forge will take it." if full else "Temper to +%d:  %d becomes %d" % [it.temper + 1, roundi(a), roundi(b)], 27, Pen.HI, "fell_it")); if not full: v.add_child(needs(c, G.s.mats, Items.MATS))
			if not full: v.add_child(Pen.text("Press to temper" if ok else "Brannoc shakes his head. Not enough.", 23, Pen.HI if ok else Pen.DIM, "sc"))
			panel(v), func(): pay(c, G.s.mats); it.temper += 1; Snd.ui("temper"); G.toast("%s +%d" % [it.name, it.temper], "good"); G.bus.stats.emit(), ok)
func _smith_salvage() -> void:
	for it in gear():
		if worn(it): continue
		var g := Items.salvage(it); for k in g: g[k] = int(ceil(g[k] * (1.0 + 0.2 * int(G.s.trades.smith))))
		row(it.name, Page.sign_of(it), Items.col(it), "", func():
			var v := Pen.vbox(12); v.add_child(Page.card(it, 640.0)); v.add_child(Pen.Rule.new(18.0)); v.add_child(Pen.text("Break it down for:", 24, Pen.DIM, "sc")); var h := Pen.hbox(18); for k in g: var q := Pen.hbox(6); q.add_child(Pen.pic(k, 34, Color(Items.MATS[k][1]))); q.add_child(Pen.text("%d %s" % [g[k], Items.MATS[k][0].to_lower()], 24, Pen.PAPER, "body")); h.add_child(q)
			v.add_child(h); panel(v), func(): _melt(it, g))
func _melt(it: Dictionary, g: Dictionary) -> void:
	G.s.bag.erase(it); Snd.ui("salvage"); for k in g: G.s.mats[k] = int(G.s.mats.get(k, 0)) + g[k]
	for q in it.gems: G.s.gems[q] = int(G.s.gems.get(q, 0)) + 1
func _smith_buy() -> void: _stock("smith", {slots = ["weapon", "armour"], n = 7}); for k in ["scrap", "hardwood", "stone"]: _goods(k, 4 + G.s.lvl / 3)

# ------------------------------------------------------------------ trade
static func stock(who: String, o: Dictionary) -> Array:
	var day := int(G.s.time / 2400.0); var key := "stock_%s_%d_%d" % [who, day, G.s.lvl / 3]; var L: Array = G.s.get("shops", {}).get(key, []); if L.size() or G.s.get("shops", {}).has(key): return L
	var r := RandomNumberGenerator.new(); r.seed = hash(key); L = []; var i := 0
	while L.size() < o.get("n", 6) and i < 60:
		i += 1; var it := Items.roll(maxi(1, G.s.lvl + r.randi_range(-1, 1)), {luck = 0.5}, r); var kind := "weapon" if it.slot == "weapon" else "armour" if Items.ARMOUR.has(it.slot) else "jewel"; if kind in o.get("slots", [kind]): L.append(it)
	G.s.shops = {key: L}.merged(G.s.get("shops", {}).duplicate() if G.s.get("shops", {}).size() < 6 else {}); return L
func _stock(who: String, o: Dictionary) -> void:
	var L := stock(who, o); for it in L: var p := price(Items.worth(it) * 3.6); row(it.name, Page.sign_of(it), Items.col(it), "%d" % p, func():
		var v := Pen.vbox(12); var cmp = _against(it); v.add_child(Page.card(it, 640.0, cmp)); if cmp: v.add_child(Pen.Rule.new(18.0)); v.add_child(Page.card(cmp, 640.0, null, "Now wearing"))
		panel(v), func(): G.s.pennies -= p; L.erase(it); G.s.bag.append(it); Snd.ui("coin"), G.s.pennies >= p)
func _against(it: Dictionary): return G.s.worn.get({"weapon": "main", "ring": "ring1"}.get(it.slot, it.slot))
func _goods(k: String, each: int) -> void: var p := price(each); row(Items.MATS[k][0], k, Color(Items.MATS[k][1]), "%d" % p, func(): _simple(Items.MATS[k][0], "You have %d." % int(G.s.mats.get(k, 0)), k, Color(Items.MATS[k][1])), func(): G.s.pennies -= p; G.s.mats[k] = int(G.s.mats.get(k, 0)) + 1; Snd.ui("coin"), G.s.pennies >= p)
func _simple(n: String, t: String, ico: String, c: Color) -> void: var v := Pen.vbox(14); v.add_child(Pen.pic(ico, 110, c)); v.add_child(Pen.text(n, 42, c.lerp(Pen.PAPER, 0.35), "title", {wrap = true, w = 640})); v.add_child(Pen.Rule.new(18.0)); v.add_child(Pen.rich(t, 26, Pen.PAPER, {w = 640})); panel(v)

func _shop_buy() -> void:
	lesson_row("words"); _stock("trader", {n = 6}); for k in ["leather", "linen", "stone", "hardwood", "filigree"]: _goods(k, (4 if k != "filigree" else 22) + G.s.lvl / 3)
	for k in Items.HERBS: if hash(k + str(int(G.s.time / 2400.0))) % 3 == 0: var p := price(6 + G.s.lvl / 2); row(Items.HERBS[k][0], k, Color(Items.HERBS[k][1]), "%d" % p, func(): _simple(Items.HERBS[k][0], "You have %d. Dried, but honest." % int(G.s.herbs.get(k, 0)), k, Color(Items.HERBS[k][1])), func(): G.s.pennies -= p; G.s.herbs[k] = int(G.s.herbs.get(k, 0)) + 1; Snd.ui("coin"), G.s.pennies >= p)
	for k in Items.POTIONS: if not k in G.s.known and hash(k + str(int(G.s.time / 4800.0))) % 4 == 0: var P: Dictionary = Items.POTIONS[k]; var p := price(90); row("Recipe: " + P.name, "page", Pen.GOLD, "%d" % p, func(): _simple(P.name, P.txt, "potion", Color(P.col)), func(): G.s.pennies -= p; G.s.known.append(k); Snd.ui("learn"), G.s.pennies >= p)
func _shop_sell() -> void:
	for it in G.s.bag: var p := fetch(Items.worth(it)); row(it.name, Page.sign_of(it), Items.col(it), "%d" % p, func(): panel(Page.card(it, 640.0, _against(it))), func(): _sell(it, p))

## Gems are not part of the bargain: they go back into the pouch.
func _sell(it: Dictionary, p: int) -> void:
	G.s.bag.erase(it); G.s.pennies += p; Snd.ui("coin")
	for q in it.get("gems", []): G.s.gems[q] = int(G.s.gems.get(q, 0)) + 1

# ------------------------------------------------------------------ the stillroom
func cap_of(k: String) -> int: return 5 + int(G.s.trades.still) if k in ["heal", "breath"] else 3 + int(G.s.trades.still) / 2
func _still_brew() -> void:
	lesson_row("still"); for k in Items.POTIONS: if k in G.s.known: var P: Dictionary = Items.POTIONS[k]; var n := int(G.s.potions.get(k, 0)); var ok: bool = has_(P.need, G.s.herbs) and n < cap_of(k); row(P.name, "potion", Color(P.col), "%d of %d" % [n, cap_of(k)], func():
		var v := Pen.vbox(14); v.add_child(Pen.pic("potion", 110, Color(P.col))); v.add_child(Pen.text(P.name, 42, Color(P.col).lerp(Pen.PAPER, 0.35), "title")); v.add_child(Pen.text(P.txt, 26, Pen.PAPER, "fell_it", {wrap = true, w = 640})); v.add_child(Pen.Rule.new(18.0)); v.add_child(needs(P.need, G.s.herbs, Items.HERBS)); for h in P.need:
			v.add_child(Pen.text("%s  ·  %s" % [Items.HERBS[h][0], WHERE.get(h, "here and there")], 21, Pen.DIM, "body"))
		v.add_child(Pen.text("Press to brew" if ok else "You can carry no more" if n >= cap_of(k) else "Something is missing", 23, Pen.HI if ok else Pen.DIM, "sc")); panel(v), func(): pay(P.need, G.s.herbs); G.s.potions[k] = n + 1; Snd.ui("brew"), ok)
const WHERE := {"emberbloom": "banks of the Amberwold", "mourncap": "under old trees", "ironroot": "rocky ground", "honeydew": "meadows", "frostfern": "the Waiting", "snowbell": "the Waiting, in the lee of walls", "wailvine": "the Overbloom", "glowspore": "the Overbloom, in the dark", "sunthistle": "the Glassnoon", "glasswort": "salt flats of the Glassnoon"}

var pot := {}
func _still_try() -> void:
	for k in Items.HERBS:
		var n := int(G.s.herbs.get(k, 0)) - int(pot.get(k, 0)); if int(G.s.herbs.get(k, 0)) <= 0: continue
		row(Items.HERBS[k][0], k, Color(Items.HERBS[k][1]), ("%d in the pot   " % pot[k] if pot.has(k) else "") + "%d left" % n, func(): _pot(), func(): if _in_pot() < 4: pot[k] = int(pot.get(k, 0)) + 1; Snd.ui("herb"), n > 0 and _in_pot() < 4)
	if _in_pot() >= 2: row("Light the burner", "still", Pen.HI, "", func(): _pot(), func(): _boil()); row("Tip it out", "dig", Pen.DIM, "", func(): _pot(), func(): pot.clear())
func _in_pot() -> int:
	var n := 0; for k in pot: n += pot[k]
	return n
func _pot() -> void:
	var v := Pen.vbox(14); v.add_child(Pen.text("Experiment", 42, Pen.HI, "title")); v.add_child(Pen.text("Two to four things from your satchel. If it is a draught, you'll know it for good. If it isn't, you'll know that too.", 25, Pen.PAPER, "fell_it", {wrap = true, w = 640})); v.add_child(Pen.Rule.new(18.0)); var h := Pen.hbox(12); for k in pot: for i in pot[k]: h.add_child(Pen.pic(k, 74, Color(Items.HERBS[k][1])))
	v.add_child(h); var u := Items.POTIONS.keys().filter(func(k): return not k in G.s.known).size(); v.add_child(Pen.text("%d draughts still to be found" % u if u else "You know every draught there is.", 22, Pen.DIM, "sc")); panel(v)
func _boil() -> void:
	var hit := ""; for k in Items.POTIONS: if Items.POTIONS[k].need == pot: hit = k
	pay(pot, G.s.herbs); pot = {}; Snd.ui("brew")
	if hit == "": G.toast(["It turns grey and sulks.", "It smells of feet. Nobody's in particular.", "Nettle would like it out of the house."][randi() % 3], "bad"); return
	G.s.potions[hit] = int(G.s.potions.get(hit, 0)) + 1; if not hit in G.s.known: G.s.known.append(hit); Snd.ui("secret"); G.toast("You have learned %s" % Items.POTIONS[hit].name, "good"); Skills.gain(30.0 + 6.0 * G.s.lvl)

# ------------------------------------------------------------------ gems
func _gems_set() -> void:
	lesson_row("gem"); if sel is Dictionary and sel.has("sock"):
		var it: Dictionary = sel; row("Back to the list", "back", Pen.DIM, "", func(): panel(Page.card(it, 640.0)), func(): sel = null)
		for g in it.gems.duplicate(): var free: bool = int(G.s.trades.gem) >= 2; row("Take out " + Items.gem_name(g), "gems", Color(Items.GEMS[g.get_slice(":", 0)].col), "whole" if free else "it will break", func():
			panel(Page.card(it, 640.0)), func():
				it.gems.erase(g); Snd.ui("gem"); if free: G.s.gems[g] = int(G.s.gems.get(g, 0)) + 1
				G.bus.stats.emit())
		if it.gems.size() < it.sock: for g in _gems(): var e := Items.gem_fx(g, Items.gem_kind(it)); row(Items.gem_name(g), "gems", Color(Items.GEMS[g.get_slice(":", 0)].col), Items.line(e[0], e[1]), func(): panel(Page.card(it, 640.0)), func(): it.gems.append(g); G.s.gems[g] -= 1; Snd.ui("gem"); G.bus.stats.emit())
		return
	for it in gear(): if it.sock > 0: row(it.name, Page.sign_of(it), Items.col(it), "%d of %d sockets" % [it.gems.size(), it.sock], func(): panel(Page.card(it, 640.0)), func(): sel = it)
func _gems() -> Array: var L: Array = G.s.gems.keys().filter(func(g): return int(G.s.gems[g]) > 0); L.sort_custom(func(a, b): return a.right(1) + a > b.right(1) + b); return L
func _gems_fuse() -> void:
	for g in _gems():
		var t := int(g.get_slice(":", 1)); if t >= 3: continue
		var n := int(G.s.gems[g]); var up := "%s:%d" % [g.get_slice(":", 0), t + 1]; row(Items.gem_name(g), "gems", Color(Items.GEMS[g.get_slice(":", 0)].col), "%d of 3" % n, func():
			var s := ""; for q in [["weapon", "In a weapon"], ["armour", "In armour"], ["jewel", "In jewellery"]]: var e := Items.gem_fx(up, q[0]); s += "[g]%s[/g]  %s\n" % [q[1], Items.line(e[0], e[1])]
			_simple(Items.gem_name(up), "Three of these make one.\n\n" + s, "gems", Color(Items.GEMS[g.get_slice(":", 0)].col)), func(): _melt3(g, up, t), n >= 3)
func _melt3(g: String, up: String, t: int) -> void:
	G.s.gems[g] -= 3; Snd.ui("fuse"); var o := up; if t < 2 and randf() < 0.08 * int(G.s.trades.gem): o = "%s:%d" % [g.get_slice(":", 0), t + 2]; G.toast("It climbed two tiers!", "good")
	G.s.gems[o] = int(G.s.gems.get(o, 0)) + 1
func _gems_buy() -> void:
	var r := RandomNumberGenerator.new(); r.seed = int(G.s.time / 2400.0) + 77; for i in 6: var k: String = Items.GEMS.keys()[r.randi() % Items.GEMS.size()]; var t := 0 if G.s.lvl < 10 or r.randf() < 0.6 else 1; var g := "%s:%d" % [k, t]; var p := price(40.0 * [1.0, 3.2][t] * (1.0 + 0.05 * G.s.lvl)); row(Items.gem_name(g), "gems", Color(Items.GEMS[k].col), "%d" % p, func():
		var s := ""; for q in [["weapon", "In a weapon"], ["armour", "In armour"], ["jewel", "In jewellery"]]:
			var e := Items.gem_fx(g, q[0]); s += "[g]%s[/g]  %s\n" % [q[1], Items.line(e[0], e[1])]
			_simple(Items.gem_name(g), s, "gems", Color(Items.GEMS[k].col)), func(): G.s.pennies -= p; G.s.gems[g] = int(G.s.gems.get(g, 0)) + 1; Snd.ui("coin"), G.s.pennies >= p)

# ------------------------------------------------------------------ rebuilding Ashgrove
func _restore() -> void:
	var k: String = arg; var S: Dictionary = Quests.SANCT[k]; var c := box(530, 220, 860, 600); var v := Pen.vbox(14); v.add_child(Pen.pic(k if k != "ring" else "arena", 84, Pen.GOLD)); v.add_child(Pen.text(S.name, 58, Pen.PAPER, "title")); v.add_child(Pen.text(S.gives, 29, Pen.GOLD, "fell_it", {wrap = true, w = 760})); v.add_child(Pen.Rule.new(20.0))
	var up: bool = int(G.s.sanct.get(k, 0)) > 0; var open := G.test(S.g)
	if up and k == "hall": c.queue_free(); what = "trophies"; build(); return
	if up: v.add_child(Pen.text("Standing again.", 28, Pen.GREEN, "fell_it"))
	elif not open: v.add_child(Pen.text(S.get("wait", "Not yet."), 28, Pen.DIM, "fell_it", {wrap = true, w = 760}))
	else: v.add_child(needs(S.need, G.s.mats, Items.MATS)); var p := Pen.hbox(8); p.add_child(Pen.pic("coin", 32, Color("ffcf5a"))); p.add_child(Pen.text("%d / %d" % [G.s.pennies, S.cost], 25, Pen.GREEN if G.s.pennies >= S.cost else Pen.RED, "num")); v.add_child(p); v.add_child(Pen.gap(6))
	var ok: bool = open and not up and G.s.pennies >= S.cost and has_(S.need, G.s.mats); var b := Pen.Btn.new("Rebuild it" if ok else "Come back with more" if open and not up else "Leave", func():
		if ok: G.ui.close(); G.main.quests.restore(k)
		else: G.ui.close(), {size = 34, mid = 1}); v.add_child(Pen.gap(4, true)); v.add_child(b); var s := Pen.Sheet.new(v, 50, 42); c.add_child(s); Pen.full(s); s.reveal(); b.grab_focus.call_deferred(); footer([["Esc", "Leave"]])

func _trophies() -> void:
	head("The Trophy Hall", "What they left behind"); var g := GridContainer.new(); g.columns = 4; g.add_theme_constant_override("h_separation", 26); g.add_theme_constant_override("v_separation", 22); var c := box(210, 200, 1500, 780); c.add_child(g); Pen.full(g)
	for k in Quests.TROPHY: var T: Array = Quests.TROPHY[k]; var have: bool = k in G.s.trophies; var v := Pen.vbox(6); v.custom_minimum_size = Vector2(300, 190); v.add_child(Pen.pic("trophy", 70, Pen.GOLD if have else Color("3c3025"))); v.add_child(Pen.text(T[0] if have else "An empty hook", 25, Pen.PAPER if have else Pen.FAINT, "title", {wrap = true, w = 300})); v.add_child(Pen.text(T[2] if have else "", 22, Pen.GREEN, "body")); var s := Pen.Sheet.new(v, 24, 20); g.add_child(s)
	footer([["Esc", "Leave"]])

# ------------------------------------------------------------------ at a waystone
func _way() -> void:
	var c := box(1290, 250, 520, 660); var v := Pen.vbox(4); v.add_child(Pen.text(String(arg) if arg else "Resting", 44, Pen.PAPER, "title", {wrap = true, w = 420})); v.add_child(Pen.text("The world catches its breath. So do you.", 23, Pen.GOLD, "fell_it", {wrap = true, w = 420})); v.add_child(Pen.Rule.new(20.0)); var first: Control = null; var L := []
	if G.main.quests.fire_ready() and G.main.with_wren(): L.append(["Sit by the fire with Wren", "wren", func(): G.ui.close(); G.main.quests.fireside()])
	L.append(["Walk to another stone", "waystone", func():
		if int(G.s.sanct.get("gate", 0)) > 0: _go()
		else: G.toast("The Lychgate at Ashgrove must stand first", "info"); Snd.ui("deny")])
	L.append(["Paths" + ("  (%d)" % G.s.points if G.s.points > 0 else ""), "skills", func(): G.ui.open("skills")]); L.append(["Satchel", "bag", func(): G.ui.open("bag")])
	if int(G.s.sanct.get("still", 0)) > 0: L.append(["Brew", "potion", func(): G.ui.open("still")])
	if int(G.s.trade_pts) > 0: L.append(["Practise a trade  (%d)" % int(G.s.trade_pts), "learn", func(): _practise()])
	L.append(["Get up", "npc", func(): G.ui.close()]); for q in L: var b := Pen.Btn.new(q[0], q[2], {size = 29, icon = q[1]}); v.add_child(b); if first == null: first = b
	var s := Pen.Sheet.new(v, 44, 38); c.add_child(s); Pen.full(s); s.reveal(0.4); first.grab_focus.call_deferred(); footer([["Esc", "Get up"]] if not Keys.pad else [["B", "Get up"]])
func _go() -> void: G.ui.open("map", func(region: String, id: String):
	G.ui.close(); Snd.ui("waystone_go"); if region == G.s.region: _hop(id)
	else: G.main.travel(region, id))
static func _hop(id: String) -> void:
	var m: Main = G.main; G.hold("hop"); await G.ui.black(1.0, 0.5); m.put_hero(m.stage_mark(id)); m.rest(id); if m.with_wren(): G.wren.global_position = G.hero.global_position + G.hero.dir() * -1.4; G.wren.reset_physics_interpolation()
	await m.get_tree().create_timer(0.5).timeout; G.let_go("hop"); await G.ui.black(0.0, 0.7)
func _practise() -> void:
	for c in get_children(): c.queue_free()
	what = "practise"; foot = null; head("Trades", "One point at a time, like anything worth doing"); var g := box(260, 200, 1400, 780); var v := Pen.vbox(8); g.add_child(v); Pen.full(v)
	for k in Skills.TRADE: var r := int(G.s.trades[k]); var b := Pen.Btn.new(Skills.TRADE[k].name, func():
		if int(G.s.trade_pts) > 0 and r < 5:
			G.s.trades[k] = r + 1; G.s.trade_pts -= 1; Snd.ui("learn"); G.bus.stats.emit(); _practise()
			else: Snd.ui("deny"), {size = 36, icon = k, tag = "rank %d of 5" % r, sub = per(k, r) + "   Next: " + per(k, mini(r + 1, 5)), h = 116}); v.add_child(b); if v.get_child_count() == 1: b.grab_focus.call_deferred()
	footer([["Enter", "Learn"], ["Esc", "Close"]])

# ------------------------------------------------------------------ the Toll Ring
func _arena() -> void:
	head("The Toll Ring", HEAD.arena[1]); var c := box(230, 210, 700, 720); var v := Pen.vbox(12); var best := int(G.s.arena.get("best", 0)); v.add_child(Pen.text("Best: %s" % ("not yet tolled" if best == 0 else "bell %d" % best), 34, Pen.HI, "title")); v.add_child(Pen.rich("Foes come in waves, each to a bell. After every third bell you choose an [g]omen[/g] that changes the rules, for them and for you. Fifteen bells is the whole toll. After that there is only seeing how far you go.\n\nWhat you win grows with every bell. Falling ends it, and costs you nothing.", 26, Pen.PAPER, {w = 600})); v.add_child(Pen.gap(4, true))
	var b := Pen.Btn.new("Ring the first bell", func(): G.ui.close(); Arena.start(1), {size = 34, icon = "arena"}); v.add_child(b); if best >= 15: v.add_child(Pen.Btn.new("Begin at the fifteenth", func(): G.ui.close(); Arena.start(15), {size = 28, icon = "arena"}))
	v.add_child(Pen.Btn.new("Not today", func(): G.ui.close(), {size = 28})); var s := Pen.Sheet.new(v, 46, 40); c.add_child(s); Pen.full(s); b.grab_focus.call_deferred(); var c2 := box(970, 210, 720, 720); var w := Pen.vbox(8); w.add_child(Pen.text("Omens", 34, Pen.PAPER, "title")); for k in Arena.OMEN: var O: Array = Arena.OMEN[k]; var h := Pen.hbox(12); h.add_child(Pen.pic(O[3], 34, Pen.GOLD)); var q := Pen.vbox(0); q.add_child(Pen.text(O[0], 25, Pen.HI, "title")); q.add_child(Pen.text(O[1], 21, Pen.PAPER, "body", {wrap = true, w = 560})); h.add_child(q); w.add_child(h)
	var s2 := Pen.Sheet.new(Pen.scroll(w), 40, 34); c2.add_child(s2); Pen.full(s2); footer([["Esc", "Leave"]])
