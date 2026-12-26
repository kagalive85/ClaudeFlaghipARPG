class_name Title
extends Control
## The front of the book.

var bg: ColorRect
var bm: ShaderMaterial
var t := 0.0
var leaves := []

func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE; theme = Pen.theme(); bg = ColorRect.new(); bm = Pen.sm("ui_paint", {"mixv": 1.0, "edge": 1.0}); bm.set_shader_parameter("tex", Ui.pic("paint/title" if ResourceLoader.exists("res://assets/ui/paint/title.jpg") else "paint/gravedigger")); bg.material = bm; bg.mouse_filter = MOUSE_FILTER_IGNORE; add_child(bg); Pen.full(bg); for i in 46: leaves.append([randf(), randf(), randf_range(14, 40), randf() * TAU, randf_range(0.6, 1.4)])
	var ov := Control.new(); ov.mouse_filter = MOUSE_FILTER_IGNORE; add_child(ov); Pen.full(ov); ov.draw.connect(func(): _leaves(ov)); set_meta("ov", ov); var sw = Pen.Swash.new({"left": 1.0, "soft": 0.0}); add_child(sw); sw.set_anchors_and_offsets_preset(PRESET_LEFT_WIDE); sw.offset_left = -200; sw.offset_right = 900; sw.offset_top = 60; sw.offset_bottom = -30
	var v = Pen.vbox(2); add_child(v); v.position = Vector2(130, 130); v.custom_minimum_size.x = 640; var l1 = Pen.text("The Long", 84, Pen.PAPER, "title", {shade = true}); var l2 = Pen.text("Autumn", 168, Pen.HI, "title", {shade = true}); l1.add_theme_constant_override("line_spacing", -20); v.add_child(l1); v.add_child(l2); l2.custom_minimum_size.y = 176; var r = Pen.Rule.new(26.0); v.add_child(r); v.add_child(Pen.text("Somebody has to dig the graves.", 32, Pen.GOLD, "fell_it", {shade = true})); v.add_child(Pen.gap(34)); var L := []; var n := G.newest()
	if n != "": L.append(["Continue", func(): G.main.continue_game(n)])
	L.append(["A new tale", func(): G.ui.open("new")]); if n != "": L.append(["Open a tale", func(): G.ui.open("saves", "load")])
	var meta := ConfigFile.new(); if meta.load("user://endings.cfg") == OK and n != "" and int(G.peek(n).get("s", {}).get("ending", 0)) > 0: L.append(["A new year", func(): _year(n)])
	L.append(["Settings", func(): G.ui.open("settings")]); L.append(["Thanks", func(): G.ui.open("about")]); L.append(["Leave", func(): get_tree().quit()]); var first: Control = null; for q in L: var b = Pen.Btn.new(q[0], q[1], {size = 40, w = 460, grow = false, h = 62}); v.add_child(b); if first == null: first = b
	first.grab_focus.call_deferred(); Pen.enter(v, 0.3, Vector2(-40, 0), 1.0); var ver = Pen.text("%s" % ProjectSettings.get_setting("application/config/version", "1.0"), 18, Pen.FAINT, "sc"); add_child(ver); ver.set_anchors_and_offsets_preset(PRESET_BOTTOM_RIGHT); ver.offset_left = -90; ver.offset_top = -40

func _year(n: String) -> void: if G.restore(n): G.main.new_year()

func _process(d: float) -> void: t += d; bm.set_shader_parameter("view", Vector4(0.5 + 0.018 * sin(t * 0.05), 0.5 + 0.012 * cos(t * 0.043), 1.07 + 0.02 * sin(t * 0.031), 1.07 + 0.02 * sin(t * 0.031))); get_meta("ov").queue_redraw()
func _leaves(o: Control) -> void:
	var tex := Fx.sprite("leaf"); for l in leaves:
		l[0] = fposmod(l[0] - get_process_delta_time() * 0.022 * l[4], 1.15); l[1] = fposmod(l[1] + get_process_delta_time() * 0.030 * l[4], 1.15); var p := Vector2(l[0] * 1.1 - 0.05 + sin(t * 0.7 * l[4] + l[3]) * 0.012, l[1] - 0.08) * size; o.draw_set_transform(p, l[3] + t * 0.5 * l[4], Vector2(cos(t * 1.3 * l[4] + l[3]), 1.0)); var z: float = l[2]; o.draw_texture_rect(tex, Rect2(-z * 0.5, -z * 0.5, z, z), false, [Color("ff9a3a"), Color("ffc85a"), Color("d8582a")][int(l[3] * 10.0) % 3] * Color(1, 1, 1, 0.75))
