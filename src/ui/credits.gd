class_name Credits
extends Control
## The last pages, drawn over the ending's paintings.

signal done
var ending := 1
var box: VBoxContainer
var t := 0.0
var fast := false
var bg: ColorRect
var pics := []
var at := -1
var stone: Label
var last: Label
var held := 0.0

func _ready() -> void:
	theme = Pen.theme(); mouse_filter = MOUSE_FILTER_STOP; var b := ColorRect.new(); b.color = Color(0.03, 0.02, 0.015); add_child(b); Pen.full(b); bg = ColorRect.new(); bg.material = Pen.sm("ui_paint", {"edge": 1.0}); add_child(bg); Pen.full(bg); bg.modulate = Color(0.5, 0.5, 0.5); pics = {1: ["end_turning_grave", "end_turning_lantern", "end_turning_queen", "end_turning_spring"], 2: ["end_chair_bedside", "end_chair_harvest", "end_chair_travels"], 3: ["end_autumn_valley", "end_autumn_road", "end_autumn_fire"]}.get(ending, ["wheel_of_year"])
	box = Pen.vbox(6); add_child(box); box.set_anchors_and_offsets_preset(PRESET_CENTER_TOP); box.grow_horizontal = GROW_DIRECTION_BOTH; box.custom_minimum_size.x = 1100; _w("The Long Autumn", 92, "title", Pen.HI); _w({1: "The Turning", 2: "The Reaper's Chair", 3: "The Long Autumn"}.get(ending, ""), 40, "fell_it", Pen.GOLD); box.add_child(Pen.gap(120))
	for l in FileAccess.get_file_as_string("res://data/credits.txt").split("\n"):
		if l.begins_with("# "): box.add_child(Pen.gap(60)); _w(l.substr(2), 40, "title", Pen.GOLD); box.add_child(Pen.Rule.new(20.0))
		elif l.begins_with("## "): box.add_child(Pen.gap(14)); _w(l.substr(3), 24, "sc", Pen.DIM)
		elif l.strip_edges() == "": box.add_child(Pen.gap(20))
		else: _w(l, 30, "body", Pen.PAPER)
	box.add_child(Pen.gap(420)); stone = _w("Here lies", 28, "sc", Pen.DIM); _w("Hollis Ashgrove", 78, "title", Pen.HI); _w(Epitaph.OWN, 34, "fell_it", Pen.PAPER)
	for l in Epitaph.lines(true): box.add_child(Pen.gap(26)); _w(l, 32, "fell", Pen.PAPER)
	box.add_child(Pen.gap(300)); last = _w("Nothing is left undone.", 44, "fell_it", Pen.PAPER); box.position.y = size.y; Snd.music({1: "spring", 2: "wren_farewell", 3: "autumn_ending"}.get(ending, "spring"), 2.0)
func _w(s: String, z: int, f: String, c: Color) -> Label: var l := Pen.text(s, z, c, f, {mid = true, shade = true, wrap = true, w = 1100}); box.add_child(l); return l
func _process(d: float) -> void:
	t += d; var y := size.y - t * 62.0; var low := size.y * 0.47 - last.position.y; box.position.y = maxf(y, low); if y <= low: held += d * (6.0 if fast else 1.0)   # the last line stays
	if stone and box.position.y + stone.position.y < size.y * 0.8: stone = null; pics = ["stone"]; at = -1
	fast = Input.is_anything_pressed() and t > 2.0; if fast: t += d * 9.0
	var i := int(t / 16.0) % pics.size(); if i != at: at = i; var m := bg.material as ShaderMaterial; m.set_shader_parameter("prev", m.get_shader_parameter("tex")); m.set_shader_parameter("has_prev", 1.0 if t > 1.0 else 0.0); m.set_shader_parameter("tex", Ui.pic("paint/" + pics[i])); create_tween().tween_method(func(x: float): m.set_shader_parameter("mixv", x), 0.0, 1.0, 3.0)
	var a := clampf((8.0 - held) / 2.5, 0.0, 1.0); box.modulate.a = a; bg.modulate = Color(0.5 * a, 0.5 * a, 0.5 * a)
	if held > 8.5 or G.bot: set_process(false); done.emit()
