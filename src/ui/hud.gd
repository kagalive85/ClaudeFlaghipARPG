class_name Hud
extends Control
## What is on screen while playing: lantern and bars, abilities, compass, foes, numbers, prompts, tracker and tidings.

var orb: ColorRect
var orb_m: ShaderMaterial
var hp: Pen.Bar
var br: Pen.Bar
var slots := []
var pots := []
var weap := []
var lvl: Label
var pts: Label
var on_pad := false
var hp_t: Label
var over: Over
var compass: Compass
var prompt_box: HBoxContainer
var prompt_l: Label
var prompt_cap: Pen.Cap
var prompt_sw: Pen.Swash
var prompt_txt := ""
var track_box: VBoxContainer
var track_sw: Pen.Swash
var toast_box: VBoxContainer
var loot_box: VBoxContainer
var card_box: Control
var boss_box: Control
var boss_bar: Pen.Bar
var boss_poise: Pen.Bar
var boss_name: Label
var boss_sub: Label
var boss_foe: Foe
var combo_l: Label
var combo_s: Label
var combo_t := 0.0
var combo_n := 0
var buff_box: HBoxContainer
var toll_was := 0.0
var toasts := []
var toast_t := 0.0
var cards := []
var card_on := false
var clock_t := 0.0
var clock_l: Label
var reap_l: Label
var flash_br := 0.0
var alpha := 1.0

func _ready() -> void:
	Pen.full(self); mouse_filter = MOUSE_FILTER_IGNORE; theme = Pen.theme(); over = Over.new(); add_child(over); Pen.full(over)
	# --- lantern and bars
	var bl := Control.new(); bl.name = "BL"; bl.mouse_filter = MOUSE_FILTER_IGNORE; add_child(bl); Pen.pin(bl, PRESET_BOTTOM_LEFT, 44, -176)
	var bw := Pen.Swash.new({"left": 1.0, "soft": 0.12}); bl.add_child(bw); Pen.at(bw, 40, 0, 560, 140); bw.modulate.a = 0.72
	hp = Pen.Bar.new(Color("b8301c"), Color("ff8a5a"), 430, 34); bl.add_child(hp); hp.position = Vector2(112, 40); br = Pen.Bar.new(Color("2f6fa8"), Color("9ad4ff"), 350, 22); bl.add_child(br); br.position = Vector2(118, 76)
	hp_t = Pen.text("", 17, Color(1, 0.94, 0.86, 0.85), "num", {shade = true}); bl.add_child(hp_t); hp_t.position = Vector2(146, 44)
	orb = ColorRect.new(); orb.mouse_filter = MOUSE_FILTER_IGNORE; orb_m = Pen.sm("ui_orb"); orb.material = orb_m; bl.add_child(orb); Pen.at(orb, 0, 0, 132, 132); var md := Medal.new(); bl.add_child(md); Pen.at(md, 46, 100, 40, 40); lvl = Pen.text("1", 22, Pen.HI, "num", {mid = true, shade = true}); bl.add_child(lvl); Pen.at(lvl, 41, 105, 50, 30)
	buff_box = Pen.hbox(6); bl.add_child(buff_box); buff_box.position = Vector2(136, 2); pts = Pen.text("", 18, Pen.HI, "sc", {shade = true}); bl.add_child(pts); pts.position = Vector2(140, 104)
	# --- abilities
	var bc := Control.new(); bc.mouse_filter = MOUSE_FILTER_IGNORE; add_child(bc); Pen.pin(bc, PRESET_CENTER_BOTTOM, -1, -132); bc.name = "BC"
	for i in 4:
		var s := Pen.Seal.new("", 74.0); bc.add_child(s); s.position = Vector2(-166 + i * 84, 14); slots.append(s); var c := Pen.Cap.new("ab%d" % (i + 1), 24.0); bc.add_child(c); c.centre(-129 + i * 84, 80)
	for i in 2:
		var s := Pen.Seal.new("", 56.0, {square = true}); bc.add_child(s); s.position = Vector2(-238 if i == 0 else 182, 26); weap.append(s); var c := Pen.Cap.new("attack%d" % (i + 1), 24.0); bc.add_child(c); c.centre(-210 if i == 0 else 210, 80)
	# --- draughts
	var rb := Control.new(); rb.mouse_filter = MOUSE_FILTER_IGNORE; add_child(rb); Pen.pin(rb, PRESET_BOTTOM_RIGHT, -44, -132); rb.name = "RB"
	for i in 2:
		var s := Pen.Seal.new(["potion_heal", "potion_breath"][i], 66.0, {tint = Color(["e0583a", "5aa4e0"][i])}); rb.add_child(s); s.position = Vector2(-152 + i * 80, 18); var c := Pen.Cap.new(["heal", "breath"][i], 24.0); rb.add_child(c); c.centre(-119 + i * 80, 80); var n := Pen.text("0", 24, Pen.PAPER, "num", {shade = true}); rb.add_child(n); n.position = Vector2(-98 + i * 80, 6); pots.append([s, n])
	# --- compass
	compass = Compass.new(); add_child(compass); Pen.pin(compass, PRESET_CENTER_TOP, -360, 22); compass.size = Vector2(720, 60)
	# --- right side
	track_sw = Pen.Swash.new({"left": 2.0, "soft": 0.1}); add_child(track_sw); Pen.pin(track_sw, PRESET_TOP_RIGHT, -560, 20); track_sw.modulate.a = 0.0; track_box = Pen.vbox(3); add_child(track_box); Pen.pin(track_box, PRESET_TOP_RIGHT, -430, 42); track_box.custom_minimum_size = Vector2(386, 0)
	loot_box = Pen.vbox(4); add_child(loot_box); loot_box.alignment = BoxContainer.ALIGNMENT_END; Pen.pin(loot_box, PRESET_BOTTOM_RIGHT, -430, -480); loot_box.custom_minimum_size = Vector2(386, 320); loot_box.size = loot_box.custom_minimum_size
	toast_box = Pen.vbox(6); add_child(toast_box); toast_box.position = Vector2(44, 44); toast_box.custom_minimum_size = Vector2(520, 0)
	card_box = Control.new(); card_box.mouse_filter = MOUSE_FILTER_IGNORE; add_child(card_box); card_box.position = Vector2(44, 230)
	# --- prompt
	prompt_sw = Pen.Swash.new({"show": 1.0}); add_child(prompt_sw); Pen.pin(prompt_sw, PRESET_CENTER_BOTTOM, -240, -328); prompt_sw.size = Vector2(480, 66); prompt_box = Pen.hbox(12); add_child(prompt_box); Pen.pin(prompt_box, PRESET_CENTER_BOTTOM, -240, -316); prompt_box.custom_minimum_size = Vector2(480, 42); prompt_box.alignment = BoxContainer.ALIGNMENT_CENTER; prompt_cap = Pen.Cap.new("use", 36.0); prompt_box.add_child(prompt_cap); prompt_l = Pen.text("", 27, Pen.PAPER, "fell", {shade = true}); prompt_box.add_child(prompt_l); prompt_box.modulate.a = 0.0; prompt_sw.modulate.a = 0.0
	# --- great foes
	boss_box = Control.new(); boss_box.mouse_filter = MOUSE_FILTER_IGNORE; add_child(boss_box); Pen.pin(boss_box, PRESET_CENTER_TOP, -460, 92); boss_box.visible = false
	boss_name = Pen.text("", 42, Pen.PAPER, "title", {mid = true, shade = true}); boss_box.add_child(boss_name); Pen.at(boss_name, 0, 0, 920, 50); boss_bar = Pen.Bar.new(Color("a82416"), Color("ffa062"), 920, 34, {"mirror": 1.0}); boss_box.add_child(boss_bar); boss_bar.position = Vector2(0, 52); boss_poise = Pen.Bar.new(Color("d8c8a0"), Color("fff6d8"), 560, 13, {"mirror": 1.0}); boss_box.add_child(boss_poise); boss_poise.position = Vector2(180, 84); boss_sub = Pen.text("", 21, Pen.DIM, "it", {mid = true, shade = true}); boss_box.add_child(boss_sub); Pen.at(boss_sub, 0, 98, 920, 28)
	# --- combo
	combo_l = Pen.text("", 64, Pen.HI, "fell", {right = true, shade = true}); add_child(combo_l); Pen.pin(combo_l, PRESET_CENTER_RIGHT, -300, -120); combo_l.size = Vector2(230, 70); combo_s = Pen.text("", 22, Pen.DIM, "sc", {right = true, shade = true}); add_child(combo_s); Pen.pin(combo_s, PRESET_CENTER_RIGHT, -300, -52); combo_s.size = Vector2(230, 30)
	clock_l = Pen.text("", 58, Pen.HI, "fell", {mid = true, shade = true}); add_child(clock_l); Pen.pin(clock_l, PRESET_CENTER_TOP, -150, 96); clock_l.size = Vector2(300, 64)
	reap_l = Pen.text("The Reaping Hour", 36, Color("ffcf8a"), "title", {mid = true, shade = true}); add_child(reap_l); Pen.pin(reap_l, PRESET_CENTER_BOTTOM, -300, -205); reap_l.size = Vector2(600, 44); reap_l.modulate.a = 0.0
	G.bus.toast.connect(toast); G.bus.stats.connect(func(): refresh())

func refresh() -> void:
	if G.s.is_empty(): return
	lvl.text = str(G.s.lvl); orb_m.set_shader_parameter("xp", clampf(G.s.xp / float(Skills.xp_for(G.s.lvl)), 0.0, 1.0)); on_pad = Keys.pad; pts.text = ("%d ability point%s  ·  %s" % [G.s.points, "" if G.s.points == 1 else "s", Keys.label("skills")]) if G.s.points > 0 else ""
	for i in 4: var a: String = G.s.slots[i]; slots[i].set_icon(a); if a != "": slots[i].put("tint", PATH[Skills.def(a).path])
	for i in 2:
		var it = G.s.worn.get(["main", "off"][i]); weap[i].set_icon((it.fam if it.fam != "ring" else "ring_w") if it else ""); weap[i].put("gold", Items.col(it) if it else Pen.GOLD); weap[i].put("tint", Items.col(it) if it else Pen.GOLD)
	pots[0][1].text = str(int(G.s.potions.get("heal", 0))); pots[1][1].text = str(int(G.s.potions.get("breath", 0)))
const PATH := {"might": Color("e0703a"), "finesse": Color("8cc860"), "sorcery": Color("8f9cff")}

func _process(dt0: float) -> void:
	var dt := dt0 / maxf(Engine.time_scale, 0.01); var h: Hero = G.hero; var show_: bool = h != null and is_instance_valid(h) and G.main != null and G.main.playing and not G.dir.on and G.busy == 0; alpha = move_toward(alpha, 1.0 if show_ else 0.0, dt * 4.0); modulate.a = alpha; visible = alpha > 0.01; if h == null or not is_instance_valid(h) or not visible: _feed(dt); return
	if on_pad != Keys.pad: refresh()
	hp.to(clampf(h.hp / h.max_hp, 0.0, 1.0), dt); br.to(clampf(h.breath / h.max_breath, 0.0, 1.0), dt); hp.m.set_shader_parameter("pulse", 1.0 if h.hp < h.max_hp * 0.3 else 0.0); flash_br = maxf(0.0, flash_br - dt * 2.0); br.m.set_shader_parameter("pulse", flash_br * 2.0); hp_t.text = "%d" % ceilf(h.hp)
	var reaping: bool = h.reap_t > 0.0; orb_m.set_shader_parameter("fill", clampf(h.toll / 100.0, 0.0, 1.0) if not reaping else clampf(h.reap_t / maxf(h.reap_len, 0.1), 0.0, 1.0)); orb_m.set_shader_parameter("full", 1.0 if h.toll >= 100.0 or reaping else 0.0); reap_l.modulate.a = move_toward(reap_l.modulate.a, 1.0 if reaping else 0.0, dt * 3.0)
	for i in 4:
		var a: String = G.s.slots[i]; if a == "": slots[i].put("cool", 0.0); slots[i].put("dim", 1.0); continue
		var cd: float = h.cds.get(a, 0.0); var full: float = Skills.AB[a].cd; slots[i].put("cool", clampf(cd / full, 0.0, 1.0)); slots[i].put("dim", 1.0 if h.breath < Skills.AB[a].cost else 0.0)
		var was: float = slots[i].get_meta("was", 0.0); if was > 0.0 and cd <= 0.0: slots[i].set_meta("fl", 1.0); Snd.ui("ready", -14.0)
		slots[i].set_meta("was", cd); var fl: float = maxf(0.0, slots[i].get_meta("fl", 0.0) - dt * 2.5); slots[i].set_meta("fl", fl); slots[i].put("flash", fl)
	for i in 2: pots[i][0].put("dim", 1.0 if int(G.s.potions.get(["heal", "breath"][i], 0)) <= 0 else 0.0)
	prompt_box.modulate.a = move_toward(prompt_box.modulate.a, 1.0 if prompt_txt != "" else 0.0, dt * 8.0); prompt_sw.modulate.a = prompt_box.modulate.a
	combo_t -= dt; var ca := clampf(combo_t * 2.0, 0.0, 1.0); combo_l.modulate.a = ca; combo_s.modulate.a = ca; combo_l.scale = combo_l.scale.lerp(Vector2.ONE, 1.0 - exp(-dt * 12.0)); if h.combo_n != combo_n: combo_n = h.combo_n; if combo_n >= 3: combo_l.text = str(combo_n); combo_s.text = "hits"; combo_t = 2.2; combo_l.pivot_offset = Vector2(230, 40); combo_l.scale = Vector2(1.3, 1.3)
	if boss_foe and is_instance_valid(boss_foe): boss_bar.to(clampf(boss_foe.hp / boss_foe.max_hp, 0.0, 1.0), dt); boss_poise.to(clampf(1.0 - boss_foe.poise / maxf(boss_foe.max_poise, 1.0), 0.0, 1.0) if "max_poise" in boss_foe else 0.0, dt)
	if clock_t > 0.0: clock_t -= dt; clock_l.text = "%d" % ceilf(clock_t); clock_l.modulate.a = clampf(clock_t * 3.0, 0.0, 1.0)
	_buffs(h); _feed(dt)

func _buffs(h: Hero) -> void:
	var B := []; for k in G.s.buffs: if G.s.buffs[k] > 0.0: B.append([Items.POTIONS[k].col if Items.POTIONS.has(k) else "e8c070", G.s.buffs[k], "potion" if Items.POTIONS.has(k) else "buff"])
	for k in h.status: B.append([{"burn": "ff7a2a", "chill": "8fd8ff", "shock": "c8a8ff", "rot": "a8d84a", "bleed": "e0404a"}.get(k, "ffffff"), h.status[k].t, k])
	while buff_box.get_child_count() < B.size(): buff_box.add_child(Pen.pic("buff", 26))
	for i in buff_box.get_child_count(): var c: TextureRect = buff_box.get_child(i); c.visible = i < B.size(); if i < B.size(): c.texture = Pen.icon(B[i][2]); c.modulate = Color(B[i][0]); c.modulate.a = 1.0 if B[i][1] > 4.0 or B[i][2] not in ["potion", "buff"] else 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.01)

func prompt(t: String) -> void:
	if t == prompt_txt: return
	else: prompt_txt = t; if t != "": prompt_l.text = t

func boss(f: Foe) -> void:
	boss_foe = f; if f == null: if boss_box.visible: var w := boss_box.create_tween(); w.tween_interval(1.4); w.tween_property(boss_box, "modulate:a", 0.0, 0.8); w.tween_callback(func(): boss_box.visible = boss_foe != null)
	if f == null: return
	boss_box.visible = true; boss_box.modulate.a = 0.0; boss_box.create_tween().tween_property(boss_box, "modulate:a", 1.0, 0.8); boss_name.text = f.title; boss_sub.text = f.def.get("sub", ""); boss_bar.v = 1.0; boss_bar.lag = 1.0

# ------------------------------------------------------------------ tidings
func toast(t: String, kind := "info") -> void: toasts.append([t, kind])
func _feed(dt: float) -> void:
	toast_t -= dt; if toasts.size() and toast_t <= 0.0 and toast_box.get_child_count() < 5:
		var q: Array = toasts.pop_front(); toast_t = 0.35; var c: Color = {"good": Pen.GREEN, "bad": Color("e8795a"), "combat": Pen.PAPER, "rite": Color("d8c8ff"), "item": Pen.GOLD, "calling": Pen.HI, "secret": Color("a8d0ff")}.get(q[1], Pen.PAPER); var P := PanelContainer.new(); P.mouse_filter = MOUSE_FILTER_IGNORE; P.add_theme_stylebox_override("panel", StyleBoxEmpty.new()); var sw := Pen.Swash.new({"left": 1.0}); P.add_child(sw); var h := Pen.hbox(10); h.add_child(Pen.pic({"good": "check", "bad": "skull", "rite": "rite", "item": "seal", "calling": "crown", "secret": "sight"}.get(q[1], "quest"), 24, c)); h.add_child(Pen.text(q[0], 23, c.lerp(Pen.PAPER, 0.4), "fell", {shade = true, wrap = true, w = 470.0} if q[0].length() > 44 else {shade = true})); P.add_child(Pen.pad(h, 14, 7)); toast_box.add_child(P); sw.show_to(1.0, 0.5); Snd.ui({"bad": "deny"}.get(q[1], "toast"), -10.0); P.modulate.a = 0.0; var w := P.create_tween(); w.tween_property(P, "modulate:a", 1.0, 0.25); w.tween_interval(3.8 + q[0].length() * 0.03); w.tween_property(P, "modulate:a", 0.0, 0.6); w.tween_callback(P.queue_free)

func loot_line(t: String, col: Color, ico: String) -> void:
	for c in loot_box.get_children():
		if c.get_meta("base", "") == t.get_slice("×", 0).strip_edges() and t.contains("×") and c.has_meta("n"): var n: int = c.get_meta("n") + int(t.get_slice("×", 1)); c.set_meta("n", n); c.get_meta("l").text = "%s ×%d" % [c.get_meta("base"), n]; c.set_meta("t", 3.5); _live(c); return
		if ico == "coin" and c.get_meta("base", "") == "coin": var n: int = c.get_meta("n") + int(t); c.set_meta("n", n); c.get_meta("l").text = "%d pennies" % n; _live(c); return
	var P := PanelContainer.new(); P.mouse_filter = MOUSE_FILTER_IGNORE; P.add_theme_stylebox_override("panel", StyleBoxEmpty.new()); P.size_flags_horizontal = SIZE_SHRINK_END; var sw := Pen.Swash.new({"left": 2.0, "soft": 0.12}); P.add_child(sw)
	var h := Pen.hbox(9); h.alignment = BoxContainer.ALIGNMENT_END; var l := Pen.text(t, 22, col.lerp(Pen.PAPER, 0.42), "fell", {shade = true}); h.add_child(l); h.add_child(Pen.pic({"mat": "scrap", "gem": "gems"}.get(ico, ico), 26, col.lerp(Color.WHITE, 0.15))); P.add_child(Pen.pad(h, 60, 3, 10, 3)); P.set_meta("l", l); P.set_meta("base", t.get_slice("×", 0).strip_edges() if ico != "coin" else "coin"); if t.contains("×") or ico == "coin": P.set_meta("n", int(t.get_slice("×", 1)) if t.contains("×") else int(t))
	loot_box.add_child(P); while loot_box.get_child_count() > 9: var o := loot_box.get_child(0); loot_box.remove_child(o); o.queue_free()
	P.modulate.a = 0.0; _live(P)
func _live(h: Control) -> void:
	if h.has_meta("tw") and h.get_meta("tw").is_valid(): h.get_meta("tw").kill()
	var w := h.create_tween(); w.tween_property(h, "modulate:a", 1.0, 0.2); w.tween_interval(3.6); w.tween_property(h, "modulate:a", 0.0, 0.7); w.tween_callback(h.queue_free); h.set_meta("tw", w)

func track() -> void:
	if G.main == null or G.main.quests == null or G.s.is_empty(): return
	Pen.clear(track_box); track_sw.modulate.a = 0.0; var id: String = G.s.tracked; var q: Quests = G.main.quests; if id == "" or not Quests.BOOK.has(id) or G.q(id) >= Quests.last(id): return
	var g := q.goal(id); if g[0] == "": return
	var sw := Pen.text(Quests.BOOK[id].name, 27, Pen.GOLD, "title", {right = true, shade = true}); track_box.add_child(sw); var r := Pen.Rule.new(10.0, false); track_box.add_child(r); r.col = Color(Pen.GOLD, 0.6); track_box.add_child(Pen.text(g[0], 21, Pen.PAPER, "body", {right = true, wrap = true, shade = true, w = 386})); track_sw.modulate.a = 0.8; track_sw.size = Vector2(560, 96 + 27 * int(Pen.font("body").get_string_size(g[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x / 380.0))

## A lesson: shown once, kept in the codex.
func lesson(id: String) -> void: if Lore.LESSON.has(id): cards.append(id); _next_card()
func _next_card() -> void:
	if card_on or cards.is_empty(): return
	card_on = true; var id: String = cards.pop_front(); var L: Dictionary = Lore.LESSON[id]; var v := Pen.vbox(6); var h := Pen.hbox(12); h.add_child(Pen.pic(L.icon, 34)); h.add_child(Pen.text(L.name, 28, Pen.HI, "title")); v.add_child(h); v.add_child(Pen.rich(Lore.fill(L.text), 21, Pen.PAPER, {w = 380})); var S := Pen.Sheet.new(v, 28, 22); card_box.add_child(S); S.position = Vector2(-30, 0); S.reveal(0.6); Snd.ui("lesson", -4.0); S.modulate.a = 0.0; var w := S.create_tween(); w.tween_property(S, "modulate:a", 1.0, 0.3); w.parallel().tween_property(S, "position:x", 0.0, 0.4).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); w.tween_interval(6.0 + L.text.length() * 0.035); w.tween_property(S, "modulate:a", 0.0, 0.5); w.tween_callback(func(): S.queue_free(); card_on = false; _next_card())

# ------------------------------------------------------------------ the strip of sky at the top
class Compass extends Control:
	func _init() -> void: mouse_filter = MOUSE_FILTER_IGNORE
	func _process(_d: float) -> void: queue_redraw()
	func _draw() -> void:
		var h: Hero = G.hero; var cam = G.cam; if h == null or cam == null or not is_instance_valid(h) or G.region == null: return
		var f = -cam.global_basis.z; var yaw := atan2(f.x, f.z); var W := size.x; var mid := W * 0.5; var y := 26.0; var span := deg_to_rad(150.0); var font := Pen.font("scb")
		for i in 40: var a := absf(i - 19.5) / 20.0; draw_rect(Rect2(i * W / 40.0, y - 11, W / 40.0 + 1.0, 26), Color(0.05, 0.035, 0.025, 0.55 * (1.0 - a * a)))
		draw_polygon(PackedVector2Array([Vector2(0, y + 16), Vector2(mid, y + 15), Vector2(W, y + 16), Vector2(mid, y + 17)]), PackedColorArray([Color(Pen.GOLD, 0.0), Pen.GOLD, Color(Pen.GOLD, 0.0), Pen.GOLD])); draw_colored_polygon(PackedVector2Array([Vector2(mid - 6, y + 22), Vector2(mid, y + 15), Vector2(mid + 6, y + 22)]), Pen.HI)
		for i in 16:
			var a := i * TAU / 16.0; var d := wrapf(yaw - (PI - a), -PI, PI) * -1.0; var u := d / span * 2.0; if absf(u) > 1.0: continue
			var x := mid + u * mid; var al := 1.0 - pow(absf(u), 2.5); if i % 4 == 0: var t: String = ["N", "E", "S", "W"][i / 4]; var tw := font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x; draw_string(font, Vector2(x - tw * 0.5, y + 9), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color(Pen.PAPER, al))
			else: draw_line(Vector2(x, y + 5), Vector2(x, y + 13), Color(Pen.GOLD, 0.5 * al), 1.5)
		var p := h.global_position; var M := []
		for t in Thing.list:
			if not t.visible: continue
			var d := t.global_position.distance_to(p); if t.kind == "waystone" and d < 260.0: M.append(["waystone", t.global_position, Pen.PAPER if t.id in G.s.way else Pen.DIM, 20.0])
			elif t.kind in ["gate", "door"] and d < 160.0: M.append(["gate", t.global_position, Pen.DIM, 20.0])
			elif t.hot and t.kind != "waystone": M.append([{"chest": "chestbox", "whisperstone": "whisper", "dig": "dig", "herb": "herb", "lore": "lore"}.get(t.kind, "sight"), t.global_position, Pen.HI, 20.0])
		for n in Npc.list: if n.visible and n.node != "" and n.global_position.distance_to(p) < 45.0: M.append(["talk", n.global_position, Pen.PAPER, 18.0])
		for e in Foe.list: if e.awake and e.alive() and e.global_position.distance_to(p) < 50.0: M.append(["", e.global_position, Pen.RED, 6.0])
		var q: Quests = G.main.quests; for id in Quests.BOOK:
			var n := G.q(id); if n <= 0 or n >= Quests.last(id) or (id != G.s.tracked): continue
			var g := q.goal(id); if g[1] != null: M.append(["quest", g[1], Pen.HI, 28.0, 1])
		for m in M:
			var to: Vector3 = m[1] - p; to.y = 0.0; var a := atan2(to.x, to.z); var d := wrapf(yaw - a, -PI, PI); var u := clampf(d / span * 2.0, -1.0 if m.size() > 4 else -9.0, 1.0 if m.size() > 4 else 9.0); if absf(u) > 1.0: continue
			var x := mid + u * mid * (0.97 if m.size() > 4 else 1.0); var al := 1.0 - pow(absf(u), 4.0) * (0.35 if m.size() > 4 else 1.0); var z: float = m[3]
			if m[0] == "": draw_circle(Vector2(x, y + 1), 4.0, Color(m[2], al)); continue
			draw_texture_rect(Pen.icon(m[0]), Rect2(x - z * 0.5 + 1, y + 2 - z * 0.5, z, z), false, Color(0, 0, 0, 0.6 * al)); draw_texture_rect(Pen.icon(m[0]), Rect2(x - z * 0.5, y - z * 0.5, z, z), false, Color(m[2], al))
			if m.size() > 4: var t := "%d m" % int(to.length()); var nf := Pen.font("num"); var tw := nf.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x; draw_string(nf, Vector2(x - tw * 0.5 + 1, y + 41), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(0, 0, 0, 0.8)); draw_string(nf, Vector2(x - tw * 0.5, y + 40), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Pen.HI)

# ------------------------------------------------------------------ things that live over the world: foe bars, numbers, lock, threats
class Over extends Control:
	var nums := []            # {p, n, k, t, v, s}
	var bars := {}            # foe -> lagging health
	func _init() -> void: mouse_filter = MOUSE_FILTER_IGNORE
	func number(p: Vector3, n: float, k: String) -> void:
		if not G.opt.numbers or (n < 0.5 and k != "xp"): return
		for q in nums: if q.k == k and q.t < 0.12 and q.p.distance_to(p) < 0.6 and k != "crit": q.n += n; q.t = 0.0; return
		if nums.size() > 40: nums.pop_front()
		nums.append({p = p, n = n, k = k, t = 0.0, v = Vector2(randf_range(-26, 26), -92.0 - randf() * 34.0), o = Vector2.ZERO})
	func _process(dt0: float) -> void:
		var dt := dt0 / maxf(Engine.time_scale, 0.05); for q in nums: q.t += dt; q.o += q.v * dt; q.v *= exp(-dt * 3.4)
		nums = nums.filter(func(q): return q.t < (1.0 if q.k != "xp" else 1.5)); queue_redraw()
	func _draw() -> void:
		var cam: Camera3D = G.cam; if cam == null or not cam.is_inside_tree() or G.hero == null or not is_instance_valid(G.hero): return
		var h: Hero = G.hero; var lockf = h.lock if h.lock and is_instance_valid(h.lock) else null; var hf := Pen.font("num"); var S := size
		for f in Foe.list:
			if not f.alive() or f.boss or f.st == "hidden" or f.scene_only: continue
			var d := f.dist(h); if d > 32.0: continue
			var hurt: bool = f.hp < f.max_hp - 0.5; if not hurt and f != lockf and not (f.awake and d < 16.0): continue
			var p := f.head() + Vector3(0, 0.42, 0); if cam.is_position_behind(p): continue
			var q := cam.unproject_position(p); if not Rect2(-60, -20, S.x + 120, S.y + 40).has_point(q): continue
			var k := clampf(1.25 - d / 40.0, 0.5, 1.0); var w := (62.0 if not f.big and not f.elite else 104.0) * k; var a := clampf((32.0 - d) / 8.0, 0.0, 1.0) * (1.0 if hurt or f == lockf else 0.75); var u := clampf(f.hp / f.max_hp, 0.0, 1.0); bars[f] = maxf(u, move_toward(bars.get(f, 1.0), u, 0.012)); var R := Rect2(q.x - w * 0.5, q.y, w, 7.0 * k)
			_stroke(R.grow(2.0), Color(0.04, 0.028, 0.02, 0.82 * a)); _stroke(Rect2(R.position, Vector2(w * bars[f], R.size.y)), Color(1.0, 0.9, 0.7, 0.9 * a)); _stroke(Rect2(R.position, Vector2(w * u, R.size.y)), Color(Color("c83a22") if f.team != 0 else Pen.GREEN, a))
			var pq := clampf(1.0 - f.poise / maxf(f.max_poise, 1.0), 0.0, 1.0) if "max_poise" in f else 0.0; if pq > 0.02: draw_rect(Rect2(q.x - w * 0.5, q.y + 9.0 * k, w * pq, 2.4 * k), Color(1.0, 0.94, 0.74, 0.95 * a))
			if f.elite: var t: String = f.title; var tw := Pen.font("fell").get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(21 * k)).x; draw_string(Pen.font("fell"), q + Vector2(-tw * 0.5 + 1, -5), t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(21 * k), Color(0, 0, 0, 0.8 * a)); draw_string(Pen.font("fell"), q + Vector2(-tw * 0.5, -6), t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(21 * k), Color(Pen.GOLD, a))
			if f.lvl > G.s.lvl + 3: draw_texture_rect(Pen.icon("skull"), Rect2(q.x - w * 0.5 - 24 * k, q.y - 8 * k, 20 * k, 20 * k), false, Color(Pen.RED, a))
			var sx := q.x - w * 0.5; for s in f.status: draw_texture_rect(Pen.icon(s), Rect2(sx, q.y + 14.0 * k, 17.0 * k, 17.0 * k), false, Color({"burn": "ff8a3a", "chill": "9fdcff", "shock": "ccb0ff", "rot": "b4e05a", "bleed": "f0505a"}.get(s, "ffffff"), a)); sx += 19.0 * k
		for f in bars.keys(): if not is_instance_valid(f): bars.erase(f)
		if lockf and not cam.is_position_behind(lockf.chest()):
			var q := cam.unproject_position(lockf.chest()); var r := 17.0 + 2.0 * sin(Time.get_ticks_msec() * 0.005)
			if Rect2(Vector2.ZERO, S).grow(80.0).has_point(q):
				for i in 4:
					var a := i * PI * 0.5 + Time.get_ticks_msec() * 0.0006; var dv := Vector2(cos(a), sin(a)); var sd := Vector2(-dv.y, dv.x)
					draw_colored_polygon(PackedVector2Array([q + dv * r, q + dv * (r + 9.0) + sd * 4.0, q + dv * (r + 13.0), q + dv * (r + 9.0) - sd * 4.0]), Color(1.0, 0.86, 0.55, 0.95))
		# blows on the way from outside the picture
		for f in Foe.list:
			if not f.alive() or not f.awake or f.st != "atk" or f.mv.get("t", 9.0) > f.mv.get("hs", 0.0): continue
			var p := f.chest(); var beh := cam.is_position_behind(p); var q := cam.unproject_position(p); if not beh and Rect2(40, 40, S.x - 80, S.y - 80).has_point(q): continue
			var to := f.global_position - h.global_position; var fw := -cam.global_basis.z; var a := atan2(to.x, to.z) - atan2(fw.x, fw.z); var dv := Vector2(-sin(a), -cos(a)); var c := S * 0.5 + dv * Vector2(S.y * 0.44, S.y * 0.40); var sd := Vector2(-dv.y, dv.x); draw_colored_polygon(PackedVector2Array([c + dv * 20.0, c - sd * 26.0 - dv * 8.0, c - dv * 1.0, c + sd * 26.0 - dv * 8.0]), Color(1.0, 0.36, 0.2, 0.75))
		for q in nums:
			if cam.is_position_behind(q.p): continue
			var life := 1.0 if q.k != "xp" else 1.5; var a := clampf((life - q.t) * 3.0, 0.0, 1.0); var c: Color = {"crit": Color("ffd257"), "fire": Color("ff9448"), "ice": Color("a8e2ff"), "storm": Color("d0b6ff"), "rot": Color("b8e85a"), "bleed": Color("ff6a6a"), "heal": Color("9ae86a"), "xp": Color("e8d8b0"), "block": Color("c8c0b0"), "hero": Color("ff6a4a")}.get(q.k, Color("fff4e0")); var fs := {"crit": 44, "heal": 28, "xp": 21, "bleed": 24, "fire": 27, "rot": 24, "block": 24}.get(q.k, 31) as int; var pop := 1.0 + 0.75 * maxf(0.0, 1.0 - q.t * 7.0); fs = int(fs * pop); var t := ("+%d" if q.k == "heal" else "+%d xp" if q.k == "xp" else "%d") % roundi(q.n); if q.k == "crit": t += "!"
			var at = cam.unproject_position(q.p) + q.o; var tw := hf.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x; at.x -= tw * 0.5; draw_string_outline(hf, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 7, Color(0.06, 0.03, 0.02, 0.8 * a)); draw_string(hf, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(c, a))
	func _stroke(R: Rect2, c: Color) -> void:
		if R.size.x < 1.0: return
		var e := minf(R.size.y * 0.7, R.size.x * 0.4); draw_colored_polygon(PackedVector2Array([R.position + Vector2(e, 0), R.position + Vector2(R.size.x, 0), R.position + Vector2(R.size.x - e, R.size.y), R.position + Vector2(0, R.size.y)]), c)

## The little coin under the lantern that carries the level.
class Medal:
	extends Control
	func _init() -> void: mouse_filter = MOUSE_FILTER_IGNORE
	func _draw() -> void:
		var c := size * 0.5; draw_circle(c, 19.0, Color(0.05, 0.03, 0.02, 0.55), true, -1.0, true); draw_circle(c, 17.0, Color(0.13, 0.085, 0.055), true, -1.0, true); draw_arc(c, 17.0, 0.0, TAU, 48, Pen.GOLD, 2.2, true); draw_arc(c, 14.0, 0.0, TAU, 40, Color(Pen.GOLD, 0.35), 1.0, true)
