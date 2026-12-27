class_name Front
extends Page
## Pause, settings, saved tales, reading, starting anew, the thanks page and photo mode.

var side: Control
var holder: Control
var wait_key := ""

func build() -> void:
	match what:
		"pause": _pause()
		"halt": _halt()
		"settings": _settings()
		"saves": _saves()
		"read": _read()
		"stone": _stone()
		"new": _new()
		"about": _about()
		"photo": _photo()

func box(x: float, y: float, w: float, h: float) -> Control: var c := Control.new(); c.mouse_filter = MOUSE_FILTER_IGNORE; add_child(c); c.set_anchors_and_offsets_preset(PRESET_CENTER_TOP); c.offset_left = x - 960; c.offset_top = y; c.offset_right = x - 960 + w; c.offset_bottom = y + h; return c
func back() -> void:
	if wait_key != "": wait_key = ""; _tab("keys"); return
	if what == "photo": _photo_end()
	if what in ["settings", "saves"] and G.dir.on: G.ui.open("halt"); return
	if what in ["settings", "saves"] and G.main.playing: G.ui.open("pause"); return
	G.ui.close()

# ------------------------------------------------------------------ pause
## In the middle of a scene.
func _halt() -> void:
	var v := Pen.vbox(4); v.add_child(Pen.text("Paused", 62, Pen.PAPER, "title", {mid = true})); v.add_child(Pen.text("The tale waits.", 28, Pen.GOLD, "fell_it", {mid = true})); v.add_child(Pen.Rule.new(22.0)); var first: Control = null
	for q in [["Go on", "npc", func(): G.ui.close()], ["Settings", "settings", func(): G.ui.open("settings")], ["Skip this scene", "swift", func(): G.ui.close(); G.dir.skip = true; Snd.hush_voice()]]: var b := Pen.Btn.new(q[0], q[2], {size = 34, icon = q[1], mid = 1}); v.add_child(b); if first == null: first = b
	var c := box(680, 330, 560, 400); var s := Pen.Sheet.new(v, 50, 44); c.add_child(s); Pen.full(s); s.reveal(0.35); first.grab_focus.call_deferred(); footer([["Esc", "Go on"]] if not Keys.pad else [["B", "Go on"]])
func _pause() -> void:
	var v := Pen.vbox(4); v.add_child(Pen.text("Paused", 62, Pen.PAPER, "title")); v.add_child(Pen.text(Main.PLACES[G.s.region].title, 28, Pen.GOLD, "fell_it")); v.add_child(Pen.Rule.new(22.0)); var L := [["Carry on", "npc", func(): G.ui.close()], ["Save the tale", "page", func(): G.ui.open("saves", "save")], ["Open a tale", "journal", func(): G.ui.open("saves", "load")], ["Settings", "settings", func(): G.ui.open("settings")], ["Take a picture", "photo", func(): G.ui.open("photo")], ["Lay it down", "gate", func(): _leave()]]; var first: Control = null
	for q in L: var b := Pen.Btn.new(q[0], q[2], {size = 34, icon = q[1]}); v.add_child(b); if first == null: first = b
	var c := box(190, 190, 560, 680); var s := Pen.Sheet.new(v, 50, 44); c.add_child(s); Pen.full(s); s.reveal(0.35); first.grab_focus.call_deferred(); var t := Pen.vbox(8); var S: Dictionary = G.s.stat; t.add_child(Pen.text("So far", 34, Pen.PAPER, "title")); t.add_child(Pen.Rule.new(16.0, false))
	for q in [["Level", "%d" % G.s.lvl], ["Time on the road", _time(G.s.time)], ["Laid to rest", "%d" % int(S.kills)], ["Last Rites spoken", "%d of 13" % G.s.rites.size()], ["Whisperstones", "%d of 25" % G.s.stones.size()], ["Graves and hoards dug", "%d" % int(S.dug)], ["Parries", "%d" % int(S.parries)], ["Times you got up again", "%d" % int(S.deaths)], ["Hours turned", "%d of 4" % G.hours()], ["Lines on your gravestone", "%d" % G.s.epitaph.size()] if G.s.epitaph.size() else ["Difficulty", G.diff().name]]: var h := Pen.hbox(10); h.add_child(Pen.text(q[0], 25, Pen.DIM, "body", {grow = true})); h.add_child(Pen.text(q[1], 25, Pen.PAPER, "num")); t.add_child(h)
	t.add_child(Pen.gap(6)); t.add_child(Pen.text("Change difficulty", 21, Pen.DIM, "sc")); var g := Pen.hbox(4); for k in G.DIFF: var b := Pen.Btn.new(G.DIFF[k].name, func(): G.s.diff = k; Snd.ui("equip"); G.ui.open("pause"), {size = 22, mid = 1}); b.on = G.s.diff == k; g.add_child(b)
	t.add_child(g); var c2 := box(1000, 190, 720, 680); var s2 := Pen.Sheet.new(t, 46, 40); c2.add_child(s2); Pen.full(s2); footer([["Esc", "Carry on"]] if not Keys.pad else [["B", "Carry on"]])
static func _time(t: float) -> String: return "%d h %02d min" % [int(t) / 3600, int(t) / 60 % 60]
func _leave() -> void:
	if G.main.calm(): G.save()
	else: G.toast("Not saved: something here still wants you.", "info")
	G.ui.close(); G.main.to_title()

# ------------------------------------------------------------------ tales
func _saves() -> void:
	var saving: bool = arg == "save"; head("Save the tale" if saving else "Open a tale", "Six places on the shelf, and one the wind keeps for you"); var g := GridContainer.new(); g.columns = 1; g.add_theme_constant_override("v_separation", 4); var first: Control = null
	for i in ["auto", "1", "2", "3", "4", "5", "6"]:
		if saving and i == "auto": continue
		var d := G.peek(i); var t := "The wind's copy" if i == "auto" else "Place %s" % i; var sub := "Empty"; if d: var H: Dictionary = d.head; t += "   ·   %s" % Main.PLACES.get(H.region, {}).get("title", ""); sub = "Level %d   ·   %s   ·   %d of 4 hours   ·   %s   ·   %s%s" % [H.lvl, _time(H.time), H.hours, G.DIFF.get(H.diff, G.DIFF.wayfarer).name, H.when, "   ·   New year %d" % H.ng if H.ng else ""]
		var b := Pen.Btn.new(t, func(): _slot(i, d, saving), {size = 32, icon = "page", sub = sub, h = 92}); b.disabled = d.is_empty() and not saving; if b.disabled: b.focus_mode = FOCUS_NONE
		g.add_child(b); if first == null and not b.disabled: first = b
	var c := box(360, 190, 1200, 760); var s := Pen.Sheet.new(Pen.scroll(g), 44, 36); c.add_child(s); Pen.full(s); if first: first.grab_focus.call_deferred()
	footer([["Enter", "Save here" if saving else "Open"], ["Esc", "Back"]])
func _slot(i: String, _d: Dictionary, saving: bool) -> void:
	if saving: Snd.ui("quest_step"); G.toast("Saved" if G.save(i) else "That could not be saved", "good"); G.ui.open("saves", "save")
	else: G.ui.close(); G.main.continue_game(i)

func _new() -> void:
	head("A new tale", "How hard should the year be?"); var h := Pen.hbox(24); var c := box(160, 230, 1600, 600); c.add_child(h); Pen.full(h); var i := 0
	for k in G.DIFF:
		var D: Dictionary = G.DIFF[k]; var v := Pen.vbox(14); v.add_child(Pen.pic(["lantern", "npc", "skullmark", "scythe"][i], 110, [Color("8fc46a"), Pen.GOLD, Color("e0803a"), Color("d0452c")][i])); v.add_child(Pen.text(D.name, 42, Pen.PAPER, "title", {mid = true})); v.add_child(Pen.Rule.new(18.0)); v.add_child(Pen.text(D.note, 27, Pen.DIM, "fell_it", {wrap = true, mid = true, w = 300})); v.add_child(Pen.gap(4, true)); var b := Pen.Btn.new("Begin", func(): G.ui.close(); G.main.new_game(k), {size = 32, mid = 1}); v.add_child(b); if k == "wayfarer": b.grab_focus.call_deferred()
		v.get_child(0).size_flags_horizontal = SIZE_SHRINK_CENTER; var s := Pen.Sheet.new(v, 36, 40); s.size_flags_horizontal = SIZE_EXPAND_FILL; h.add_child(s); i += 1
	footer([["Esc", "Back"]]); var n := Pen.text("You can change your mind at any time.", 24, Pen.DIM, "fell_it", {mid = true}); add_child(n); n.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM); n.grow_horizontal = GROW_DIRECTION_BOTH; n.offset_top = -120; n.offset_bottom = -90

# ------------------------------------------------------------------ reading
func _read() -> void:
	var d: Dictionary = arg; var v := Pen.vbox(18); v.add_child(Pen.text(d.name, 54, Color("4a2c14"), "title", {wrap = true, w = 780, mid = true})); if d.by != "": v.add_child(Pen.text(d.by, 27, Color("7a5a36"), "fell_it", {mid = true, wrap = true, w = 780}))
	v.add_child(Pen.Rule.new(24.0)); v.get_child(-1).col = Color("7a5228"); var t := Pen.rich(d.text, 30, Color("33200f"), {w = 780, font = "fell"}); v.add_child(t); var c := box(500, 90, 920, 880); var s := Pen.Sheet.new(Pen.scroll(v), 70, 60, {paper = 1.0}); c.add_child(s); Pen.full(s); s.reveal(0.6); footer([["E", "Close"]] if not Keys.pad else [["A", "Close"]])
## His own gravestone, as far as it has been written.
func _stone() -> void:
	var bg := ColorRect.new(); bg.material = Pen.sm("ui_paint", {"mixv": 1.0, "edge": 0.8}); bg.material.set_shader_parameter("tex", Ui.pic("paint/stone")); bg.mouse_filter = MOUSE_FILTER_IGNORE; add_child(bg); move_child(bg, 0); Pen.full(bg)
	var v := Pen.vbox(0); v.add_child(cut("HERE LIES", 30, "sc")); v.add_child(cut("Hollis Ashgrove", 66, "title")); v.add_child(cut(Epitaph.OWN, 31, "fell")); var L := Epitaph.lines(); if L.size(): v.add_child(Pen.gap(10)); v.add_child(Pen.Rule.new(26.0)); v.get_child(-1).col = Color(0.95, 0.89, 0.76, 0.55)
	for i in L.size(): v.add_child(Pen.gap(12)); v.add_child(cut(L[i], 28, "fell"))
	v.add_child(Pen.gap(30)); var c := box(620, 250, 680, 610); var s := Pen.scroll(v); c.add_child(s); Pen.full(s); footer([["E", "Leave it be"]] if not Keys.pad else [["A", "Leave it be"]])
## Letters cut into stone and laid out in pale paint, so that they can be read.
static func cut(t: String, z: int, f: String) -> Label:
	var l := Pen.text(t, z, Color(0.95, 0.89, 0.76, 0.96), f, {mid = true, wrap = true, w = 640}); l.add_theme_color_override("font_shadow_color", Color(0.05, 0.04, 0.03, 0.80)); l.add_theme_constant_override("shadow_offset_x", 1); l.add_theme_constant_override("shadow_offset_y", 2); l.add_theme_constant_override("line_spacing", -2); return l
func key(e: InputEvent) -> bool:
	if what in ["read", "stone"]: var c = Keys.code(e); if typeof(c) == typeof(Keys.bind.use) and c == Keys.bind.use or e is InputEventKey and e.keycode in [KEY_ENTER, KEY_SPACE] or e is InputEventJoypadButton and e.button_index in [JOY_BUTTON_A, JOY_BUTTON_X]: G.ui.close(); return true
	if what == "settings" and e is InputEventJoypadButton and e.button_index in [JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER]: var L := TABS.map(func(t): return t[0]); _tab(L[wrapi(L.find(tab) + (1 if e.button_index == JOY_BUTTON_RIGHT_SHOULDER else -1), 0, L.size())]); return true
	return false

# ------------------------------------------------------------------ settings
const TABS := [["picture", "Picture", "brush"], ["sound", "Sound", "sound"], ["play", "Play", "sword"], ["comfort", "Comfort", "comfort"], ["keys", "Keys", "keyboard"]]
var tab := "picture"
var tabs_: HBoxContainer
var note: Label
func _settings() -> void:
	head("Settings"); tabs_ = Pen.hbox(8); add_child(tabs_); tabs_.set_anchors_and_offsets_preset(PRESET_CENTER_TOP); tabs_.grow_horizontal = GROW_DIRECTION_BOTH; tabs_.offset_top = 140; tabs_.alignment = BoxContainer.ALIGNMENT_CENTER
	for t in TABS: var b := Pen.Btn.new(t[1], func(): _tab(t[0]), {size = 28, mid = 1, w = 210, icon = t[2], grow = false}); b.focus_mode = FOCUS_NONE; b.set_meta("k", t[0]); tabs_.add_child(b)
	holder = box(400, 214, 1120, 720); note = Pen.text("", 24, Pen.DIM, "fell_it", {mid = true, wrap = true}); add_child(note); note.set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE); note.offset_top = -122; note.offset_bottom = -70; note.offset_left = 300; note.offset_right = -300; _tab(arg if arg is String and arg != "" else "picture"); footer([["A", ""], ["D", "Change"], ["Esc", "Back"]] if not Keys.pad else [["left", ""], ["right", "Change"], ["B", "Back"]])

func _tab(k: String) -> void:
	tab = k; for b in tabs_.get_children(): b.on = b.get_meta("k") == k
	Pen.clear(holder); var v := Pen.vbox(2)
	match k:
		"picture":
			var now: int = G.main.auto_i if G.main is Main and G.opt.scale < 0.01 else 0; var auto := "Automatic" if now == 0 else "Automatic: %d%%" % roundi(Main.SIZES[now] * 100.0)
			_opt(v, "Quality", "quality", [[0, "Low"], [1, "Medium"], [2, "High"], [3, "Extreme"]], "How much light, leaf and mist to draw. Extreme is what this game was painted for.")
			_opt(v, "Frame limit", "fps", [[30, "30"], [40, "40"], [45, "45"], [60, "60"], [0, "None"]], "A steady 40 often feels better than an uneven 60.")
			_opt(v, "Render size", "scale", [[0.0, auto], [0.5, "50%"], [0.59, "59%"], [0.67, "67%"], [0.77, "77%"], [0.87, "87%"], [1.0, "100%"]], "Draw smaller and sharpen up. Lower is faster. Automatic shrinks only when the graphics card cannot keep up.")
			_opt(v, "Vertical sync", "vsync", [[false, "Off"], [true, "On"]], "Stops the picture tearing."); _opt(v, "Window", "full", [[0, "Windowed"], [1, "Full screen"], [2, "Borderless"]], "Full screen answers fastest; borderless changes faster to other programs. Alt+Enter: a window and back.")
			_bar(v, "Brightness", "bright", 0.7, 1.4, 0.05, "%d%%", 100, ""); _bar(v, "Paint", "paint", 0.0, 1.0, 0.1, "%d%%", 100, "How much the world looks brushed on rather than photographed."); _bar(v, "Field of view", "fov", 50.0, 85.0, 1.0, "%d°", 1, "")
			v.add_child(Pen.Btn.new("Measure this machine and choose for me", func(): G.ui.close(); Bench.run(), {size = 26, icon = "hammer"}))
		"sound": for q in [["vol_master", "Everything"], ["vol_music", "Music"], ["vol_sfx", "Effects"], ["vol_voice", "Voices"], ["vol_amb", "The world itself"]]: _bar(v, q[1], q[0], 0.0, 1.0, 0.05, "%d%%", 100, "")
		"play":
			_bar(v, "Mouse speed", "mouse", 0.2, 3.0, 0.1, "%d%%", 100, ""); _opt(v, "Look up and down", "inv_y", [[false, "Normal"], [true, "Inverted"]], ""); _opt(v, "Sprint", "hold_sprint", [[true, "Hold"], [false, "Press once"]], ""); _opt(v, "Damage numbers", "numbers", [[false, "Off"], [true, "On"]], ""); _opt(v, "In the background", "away", [[true, "Pause"], [false, "Carry on"]], "What happens when another window comes to the front.")
		"comfort":
			_opt(v, "Subtitles", "sub", [[false, "Off"], [true, "On"]], ""); _opt(v, "Subtitle size", "sub_size", [[0, "Small"], [1, "Medium"], [2, "Large"], [3, "Huge"]], ""); _opt(v, "Colour vision", "filter", [[0, "Unchanged"], [1, "Red-weak"], [2, "Green-weak"], [3, "Blue-weak"]], "Shifts colours that are easily confused apart.")
			_bar(v, "Camera shake", "shake", 0.0, 1.5, 0.1, "%d%%", 100, ""); _bar(v, "Controller rumble", "rumble", 0.0, 1.5, 0.1, "%d%%", 100, ""); _bar(v, "Hit pause", "hitstop", 0.0, 1.5, 0.1, "%d%%", 100, "The tiny freeze when a blow lands.")
		"keys":
			var grp := ""; var L: Array = []; for g in ["move", "fight", "world", "menu"]: L += Keys.LIST.filter(func(a): return a[4] == g)
			for a in L:
				if a[4] != grp: grp = a[4]; v.add_child(Pen.text({"move": "Walking", "fight": "Fighting", "world": "The world", "menu": "Menus"}[grp], 23, Pen.GOLD, "sc"))
				var id: String = a[0]; var b := Pen.Btn.new(a[1], func(): wait_key = id; note.text = "Press the new key, or Esc to leave it", {size = 25, tag = Keys.label(id) if not Keys.pad else ""}); v.add_child(b)
			v.add_child(Pen.Btn.new("Put them all back", func(): Keys.reset(); G.save_opt(); _tab("keys"), {size = 26}))
	var s := Pen.Sheet.new(Pen.scroll(v), 46, 36); holder.add_child(s); Pen.full(s); for c in v.get_children(): if c is Control and c.focus_mode == FOCUS_ALL: c.grab_focus.call_deferred(); break

func _opt(v: Control, n: String, k: String, L: Array, tip: String) -> void: v.add_child(Pick.new(self, n, k, L, tip))
func _bar(v: Control, n: String, k: String, a: float, b: float, st: float, f: String, m: float, tip: String) -> void:
	var L := []; var x := a; while x <= b + st * 0.5: L.append([snappedf(x, 0.001), f % roundi(x * m)]); x += st
	var p := Pick.new(self, n, k, L, tip); p.bar = true; v.add_child(p)
func _input(e: InputEvent) -> void:
	if wait_key == "" or not (e is InputEventKey or e is InputEventMouseButton) or not e.is_pressed(): return
	get_viewport().set_input_as_handled(); if e is InputEventKey and e.keycode == KEY_ESCAPE: wait_key = ""; _tab("keys"); note.text = ""; return
	if e is InputEventMouseButton and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: return
	var c = Keys.code(e); for a in Keys.bind: if typeof(Keys.bind[a]) == typeof(c) and Keys.bind[a] == c: Keys.bind[a] = Keys.bind[wait_key]
	Keys.bind[wait_key] = c; wait_key = ""; note.text = ""; Snd.ui("equip"); G.save_opt(); _tab("keys")

## One setting: a name on the left, a value on the right that goes round or slides.
class Pick extends Control:
	var page: Front
	var n := ""
	var k := ""
	var L := []
	var tip := ""
	var bar := false
	var hot := 0.0
	var sw: Pen.Swash
	func _init(p: Front, name_: String, key_: String, list: Array, tip_: String) -> void:
		page = p; n = name_; k = key_; L = list; tip = tip_; focus_mode = FOCUS_ALL; custom_minimum_size = Vector2(0, 54); mouse_default_cursor_shape = CURSOR_POINTING_HAND; sw = Pen.Swash.new({"col": Color(0.86, 0.52, 0.18, 0.34), "left": 1.0, "soft": 0.2}); sw.show_behind_parent = true; add_child(sw); Pen.full(sw); sw.modulate.a = 0.0
		mouse_entered.connect(func(): if not Keys.pad: grab_focus()); focus_entered.connect(func(): page.note.text = tip; Snd.ui("hover", -8.0)); size_flags_horizontal = SIZE_EXPAND_FILL
	func at() -> int:
		var b := 0; for i in L.size():
			if typeof(L[i][0]) in [TYPE_BOOL, TYPE_INT] and typeof(G.opt[k]) != TYPE_FLOAT:
				if L[i][0] == G.opt[k]: b = i
			elif absf(float(L[i][0]) - float(G.opt[k])) < absf(float(L[b][0]) - float(G.opt[k])): b = i
		return b
	func put(i: int) -> void:
		var j := clampi(i, 0, L.size() - 1) if bar else wrapi(i, 0, L.size()); if j == at(): return
		else: G.opt[k] = L[j][0]; Snd.ui("press", -6.0); G.main.apply_opt(); G.save_opt(); queue_redraw()
	func _gui_input(e: InputEvent) -> void:
		if e.is_action_pressed("ui_left", true) or e is InputEventKey and e.pressed and e.physical_keycode == KEY_A: put(at() - 1); accept_event()
		elif e.is_action_pressed("ui_right", true) or e.is_action_pressed("ui_accept") or e is InputEventKey and e.pressed and e.physical_keycode == KEY_D: put(at() + 1); accept_event()
		elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT or bar and e is InputEventMouseMotion and e.button_mask & 1:
			var x: float = (e.position.x - size.x * 0.52) / (size.x * 0.36); if bar: put(roundi(clampf(x, 0.0, 1.0) * (L.size() - 1)))
			else: put(at() + (-1 if x < 0.3 else 1))
			accept_event()
	func _process(dt: float) -> void: var w := 1.0 if has_focus() else 0.0; if absf(hot - w) > 0.002: hot = lerpf(hot, w, 1.0 - exp(-dt * 14.0)); sw.modulate.a = hot; queue_redraw()
	func _draw() -> void:
		var c := Pen.PAPER.lerp(Pen.HI, hot); var y := size.y * 0.5 + 9.0; draw_string(Pen.font("title"), Vector2(16 + 8 * hot, y), n, HORIZONTAL_ALIGNMENT_LEFT, -1, 27, c); var i := at(); var t: String = L[i][1]; var f := Pen.font("num")
		if bar: var x0 := size.x * 0.52; var w := size.x * 0.36; var u := float(i) / maxf(1, L.size() - 1); draw_line(Vector2(x0, size.y * 0.5), Vector2(x0 + w, size.y * 0.5), Color(Pen.GOLD, 0.25), 3.0, true); draw_line(Vector2(x0, size.y * 0.5), Vector2(x0 + w * u, size.y * 0.5), Pen.GOLD.lerp(Pen.HI, hot), 5.0, true); draw_circle(Vector2(x0 + w * u, size.y * 0.5), 9.0 + 2.0 * hot, Pen.INK); draw_circle(Vector2(x0 + w * u, size.y * 0.5), 7.0 + 2.0 * hot, Pen.HI); draw_string(f, Vector2(x0 + w + 24, y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, c); return
		var m := size.x * 0.75; var tw := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 25).x; draw_string(f, Vector2(m - tw * 0.5, y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 25, c); for s in [-1.0, 1.0]: var x: float = m + s * 150.0; draw_colored_polygon(PackedVector2Array([Vector2(x + s * 8, size.y * 0.5), Vector2(x - s * 4, size.y * 0.5 - 8), Vector2(x - s * 4, size.y * 0.5 + 8)]), Color(Pen.GOLD, 0.35 + 0.65 * hot))
		for j in L.size(): if L.size() <= 6: draw_circle(Vector2(m + (j - (L.size() - 1) * 0.5) * 14.0, size.y - 7.0), 2.4, Pen.HI if j == i else Color(Pen.GOLD, 0.3))

# ------------------------------------------------------------------ thanks
func _about() -> void:
	head("Thanks", "Everything borrowed, and from whom"); var t := FileAccess.get_file_as_string("res://data/thanks.txt"); var c := box(360, 190, 1200, 770); var s := Pen.Sheet.new(Pen.scroll(Pen.rich(t, 24, Pen.PAPER, {w = 1060})), 56, 46); c.add_child(s); Pen.full(s); footer([["Esc", "Back"]])

# ------------------------------------------------------------------ photo mode
var eye: Camera3D
var ph := {yaw = 0.0, pitch = 0.0, fov = 50.0, roll = 0.0, blur = 0.0, look = 0}
const LOOKS := [["As it is", {}], ["Ink", {"mono": 0.92}], ["Heavy paint", {"paint": 1.6}], ["Reaping", {"reap": 0.8}]]
func _photo() -> void:
	var c: Cam = G.cam; eye = Camera3D.new(); eye.process_mode = PROCESS_MODE_ALWAYS; G.main.add_child(eye); eye.global_transform = c.get_camera_transform(); eye.fov = c.fov; eye.far = c.far; eye.near = c.near; eye.attributes = CameraAttributesPractical.new(); ph.fov = c.fov; var r := eye.global_transform.basis.get_euler(); ph.yaw = r.y; ph.pitch = r.x; eye.make_current(); G.ui.hud.visible = false; footer([["W A S D", "Fly"], ["Space C", "Up and down"], ["Wheel", "Closer"], ["Q E", "Tilt"], ["F", "Blur"], ["L", "Style"], ["Enter", "Take it"], ["Esc", "Done"]] if not Keys.pad else [["LS", "Fly"], ["LT RT", "Down and up"], ["RS", "Look"], ["D-pad", "Closer"], ["LB RB", "Tilt"], ["X", "Blur"], ["Y", "Style"], ["A", "Take it"], ["B", "Done"]])
func _photo_end() -> void:
	if eye: eye.queue_free(); eye = null
	G.cam.make_current(); G.ui.hud.visible = true; G.main.apply_opt(); for k in ["mono", "reap"]: G.atmos.pp(k, 0.0)
func closed() -> void: if what == "photo" and eye: _photo_end()
func _process(dt: float) -> void:
	super(dt)
	if eye == null: return
	var v := Vector3(Keys.axis(JOY_AXIS_LEFT_X) + Keys.keys(KEY_LEFT, KEY_RIGHT), Keys.axis(JOY_AXIS_TRIGGER_RIGHT) - Keys.axis(JOY_AXIS_TRIGGER_LEFT), Keys.axis(JOY_AXIS_LEFT_Y) + Keys.keys(KEY_UP, KEY_DOWN)); for q in [[KEY_W, Vector3(0, 0, -1)], [KEY_S, Vector3(0, 0, 1)], [KEY_A, Vector3(-1, 0, 0)], [KEY_D, Vector3(1, 0, 0)], [KEY_SPACE, Vector3(0, 1, 0)], [KEY_C, Vector3(0, -1, 0)]]: if Input.is_physical_key_pressed(q[0]): v += q[1]
	ph.roll += (Keys.keys(KEY_E, KEY_Q) + _joy(JOY_BUTTON_LEFT_SHOULDER) - _joy(JOY_BUTTON_RIGHT_SHOULDER)) * dt * 0.5; ph.yaw -= Keys.axis(JOY_AXIS_RIGHT_X) * dt * 1.7 * ph.fov / 60.0; ph.pitch = clampf(ph.pitch - Keys.axis(JOY_AXIS_RIGHT_Y) * dt * 1.3 * ph.fov / 60.0, -1.45, 1.45); ph.fov = clampf(ph.fov * exp((_joy(JOY_BUTTON_DPAD_DOWN) - _joy(JOY_BUTTON_DPAD_UP)) * dt * 0.9), 12.0, 95.0)
	eye.global_basis = Basis.from_euler(Vector3(ph.pitch, ph.yaw, ph.roll)); var n := eye.global_position + eye.global_basis * v * dt * (9.0 if Input.is_physical_key_pressed(KEY_SHIFT) or _joy(JOY_BUTTON_LEFT_STICK) > 0.0 else 3.0); if G.hero and n.distance_to(G.hero.global_position) < 22.0 and n.y > G.main.floor_at(n + Vector3(0, 3, 0)) + 0.2: eye.global_position = n
	eye.fov = lerpf(eye.fov, ph.fov, 1.0 - exp(-dt * 8.0)); var a: CameraAttributesPractical = eye.attributes; var d := eye.global_position.distance_to(G.hero.global_position + Vector3(0, 1.2, 0)) if G.hero else 6.0; a.dof_blur_far_enabled = ph.blur > 0.0; a.dof_blur_far_distance = d + 1.5; a.dof_blur_far_transition = 6.0; a.dof_blur_near_enabled = ph.blur > 0.0; a.dof_blur_near_distance = maxf(0.3, d - 1.6); a.dof_blur_near_transition = 1.0; a.dof_blur_amount = maxf(ph.blur, 0.01)
func _gui_input(e: InputEvent) -> void: if eye and e is InputEventMouseMotion and e.button_mask & 3: ph.yaw -= e.relative.x * 0.003; ph.pitch = clampf(ph.pitch - e.relative.y * 0.003, -1.45, 1.45)
func _joy(b: int) -> float: return float(Input.is_joy_button_pressed(Keys.dev, b))
func _blur() -> void: ph.blur = 0.0 if ph.blur > 0.15 else ph.blur + 0.09
func _style() -> void:
	ph.look = (ph.look + 1) % LOOKS.size(); for k in ["mono", "reap"]: G.atmos.pp(k, 0.0)
	G.atmos.pp("paint", G.opt.paint); for k in LOOKS[ph.look][1]: G.atmos.pp(k, LOOKS[ph.look][1][k])
func _unhandled_input(e: InputEvent) -> void:
	if eye == null: return
	if e is InputEventJoypadButton and e.pressed:
		match e.button_index:
			JOY_BUTTON_A: _snap()
			JOY_BUTTON_X: _blur()
			JOY_BUTTON_Y: _style()
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_UP: ph.fov = maxf(12.0, ph.fov * 0.92)
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_DOWN: ph.fov = minf(95.0, ph.fov / 0.92)
	if e is InputEventKey and e.pressed and not e.echo:
		if e.physical_keycode == KEY_F: _blur()
		elif e.physical_keycode == KEY_L: _style()
		elif e.keycode in [KEY_ENTER, KEY_P]: _snap()
func _snap() -> void: foot.visible = false; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); DirAccess.make_dir_recursive_absolute("user://pictures"); var p := "user://pictures/%s.png" % Time.get_datetime_string_from_system().replace(":", "-"); im.save_png(p); foot.visible = true; Snd.ui("snap"); G.toast("Kept: " + ProjectSettings.globalize_path(p), "good")
