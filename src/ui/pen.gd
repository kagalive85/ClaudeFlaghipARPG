class_name Pen
## How the interface looks: type, colour, ink panels, gilded lines, buttons, seals and bars.

const INK := Color("100b08"); const PAPER := Color("efe3cc"); const GOLD := Color("dba650"); const HI := Color("ffdf9c"); const DIM := Color("a8987c"); const FAINT := Color("6e604c"); const RED := Color("d0452c"); const GREEN := Color("8fc46a"); const BLUE := Color("6aaade"); const SOUL := Color("ffbf63")
static var fonts := {}
static var icons := {}
static var mats := {}
static var the_theme: Theme

## fell: titles. sc: small capitals. body, bold, it. num: figures that line up.
static func font(k: String) -> Font:
	if fonts.has(k): return fonts[k]
	var file: String = {"fell": "fell", "title": "fell_sc", "fell_it": "fell_it", "body": "ale_500", "bold": "ale_700", "it": "ale_it", "sc": "ale_sc", "scb": "ale_sc_b", "num": "ale_sc_b"}.get(k, "ale_500"); var b: Font = load("res://assets/fonts/%s.woff2" % file); var v := FontVariation.new(); v.base_font = b
	if k in ["num", "body", "bold", "sc", "scb"]: v.opentype_features = {TextServerManager.get_primary_interface().name_to_tag("lnum"): 1, TextServerManager.get_primary_interface().name_to_tag("kern"): 1}
	if k == "title": v.spacing_glyph = 1
	if k in ["sc", "scb"]: v.spacing_glyph = 1
	fonts[k] = v; return v

static func icon(k: String) -> Texture2D:
	if not icons.has(k): var p := "res://assets/ui/icons/%s.svg" % k; icons[k] = load(p) if ResourceLoader.exists(p) else load("res://assets/ui/icons/leaf.svg")
	return icons[k]

static func sm(sh: String, o := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % sh); for k in o: m.set_shader_parameter(k, o[k])
	return m

static func theme() -> Theme:
	if the_theme: return the_theme
	var t := Theme.new(); t.default_font = font("body"); t.default_font_size = 22; var none := StyleBoxEmpty.new()
	for c in ["Button", "CheckBox", "OptionButton"]: for s in ["normal", "hover", "pressed", "focus", "disabled", "hover_pressed"]: t.set_stylebox(s, c, none)
	t.set_color("font_color", "Label", PAPER); t.set_color("default_color", "RichTextLabel", PAPER); t.set_font("normal_font", "RichTextLabel", font("body")); t.set_font("bold_font", "RichTextLabel", font("bold")); t.set_font("italics_font", "RichTextLabel", font("it")); t.set_font("mono_font", "RichTextLabel", font("scb"))
	for k in ["normal_font_size", "bold_font_size", "italics_font_size", "mono_font_size"]: t.set_font_size(k, "RichTextLabel", 22)
	t.set_constant("line_separation", "RichTextLabel", 3); t.set_constant("text_highlight_h_padding", "RichTextLabel", 6); t.set_constant("text_highlight_v_padding", "RichTextLabel", 2)
	var g := StyleBoxFlat.new(); g.bg_color = Color(GOLD, 0.75); g.set_corner_radius_all(2); g.content_margin_left = 3; g.content_margin_right = 3; var gh := g.duplicate(); gh.bg_color = HI; var tr := StyleBoxFlat.new(); tr.bg_color = Color(GOLD, 0.12); tr.content_margin_left = 3; tr.content_margin_right = 3; tr.set_corner_radius_all(2)
	for c in ["VScrollBar", "HScrollBar"]: t.set_stylebox("grabber", c, g); t.set_stylebox("grabber_highlight", c, gh); t.set_stylebox("grabber_pressed", c, gh); t.set_stylebox("scroll", c, tr); t.set_stylebox("scroll_focus", c, tr)
	t.set_stylebox("panel", "ScrollContainer", none); t.set_stylebox("focus", "ScrollContainer", none); t.set_stylebox("focus", "RichTextLabel", none)
	var tp := StyleBoxFlat.new(); tp.bg_color = Color(INK, 0.96); tp.border_color = Color(GOLD, 0.6); tp.set_border_width_all(1); tp.set_content_margin_all(10); t.set_stylebox("panel", "TooltipPanel", tp); t.set_color("font_color", "TooltipLabel", PAPER); the_theme = t; return t

# ------------------------------------------------------------------ words
static func text(s: String, size := 22, col := PAPER, f := "body", o := {}) -> Label:
	var l := Label.new(); l.text = s; l.add_theme_font_override("font", font(f)); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col); l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if o.get("wrap", false): l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if o.has("w"): l.custom_minimum_size.x = o.w
	if o.get("mid", false): l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if o.get("right", false): l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	if o.get("grow", false): l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if o.get("shade", false): shade(l, size)
	return l
static func shade(l: Control, size: int) -> void:
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.75)); l.add_theme_constant_override("shadow_offset_x", 1); l.add_theme_constant_override("shadow_offset_y", maxi(1, size / 16)); l.add_theme_constant_override("shadow_outline_size", maxi(3, size / 5))

## [k]E[/k] draws a key. [g]..[/g] is gold, [i] italic.
static func bb(s: String) -> String: return s.replace("[k]", "[bgcolor=#3b2a18][color=#ffe2a6][b] ").replace("[/k]", " [/b][/color][/bgcolor]").replace("[g]", "[color=#dba650]").replace("[/g]", "[/color]").replace("[dim]", "[color=#a8987c]").replace("[/dim]", "[/color]")
static func rich(s: String, size := 22, col := PAPER, o := {}) -> RichTextLabel:
	var r := RichTextLabel.new(); r.bbcode_enabled = true; r.fit_content = true; r.scroll_active = false; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.add_theme_color_override("default_color", col); r.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for k in ["normal_font_size", "bold_font_size", "italics_font_size", "mono_font_size"]: r.add_theme_font_size_override(k, size)
	if o.has("font"): r.add_theme_font_override("normal_font", font(o.font))
	if o.has("w"): r.custom_minimum_size.x = o.w
	if o.get("nowrap", false): r.autowrap_mode = TextServer.AUTOWRAP_OFF
	if o.get("shade", false): shade(r, size)
	r.text = bb(s); return r

static func pic(k: String, size := 28.0, col := GOLD) -> TextureRect:
	var t := TextureRect.new(); t.texture = icon(k); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; t.custom_minimum_size = Vector2(size, size); t.modulate = col; t.mouse_filter = Control.MOUSE_FILTER_IGNORE; t.size_flags_vertical = Control.SIZE_SHRINK_CENTER; return t

# ------------------------------------------------------------------ boxes
static func vbox(gap := 8) -> VBoxContainer: var v := VBoxContainer.new(); v.add_theme_constant_override("separation", gap); v.mouse_filter = Control.MOUSE_FILTER_IGNORE; return v
static func hbox(gap := 8) -> HBoxContainer: var h := HBoxContainer.new(); h.add_theme_constant_override("separation", gap); h.mouse_filter = Control.MOUSE_FILTER_IGNORE; return h
static func gap(h := 8.0, grow := false) -> Control:
	var c := Control.new(); c.custom_minimum_size = Vector2(h, h); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; if grow: c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	return c
static func pad(c: Control, l := 24, t := 18, r := -1, b := -1) -> MarginContainer:
	var m := MarginContainer.new(); m.mouse_filter = Control.MOUSE_FILTER_IGNORE; m.add_theme_constant_override("margin_left", l); m.add_theme_constant_override("margin_top", t); m.add_theme_constant_override("margin_right", l if r < 0 else r); m.add_theme_constant_override("margin_bottom", t if b < 0 else b); m.add_child(c); return m
static func scroll(c: Control) -> ScrollContainer:
	var s := ScrollContainer.new(); s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; s.size_flags_vertical = Control.SIZE_EXPAND_FILL; s.size_flags_horizontal = Control.SIZE_EXPAND_FILL; s.follow_focus = true; c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; s.add_child(c); return s
static func full(c: Control) -> Control: c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); c.set_offsets_preset(Control.PRESET_FULL_RECT); return c
## Hang something from a corner or an edge: x and y count from there.
static func pin(c: Control, preset: int, x: float, y: float) -> Control: c.set_anchors_preset(preset); var s := c.get_combined_minimum_size(); c.offset_left = x; c.offset_top = y; c.offset_right = x + s.x; c.offset_bottom = y + s.y; return c
static func at(c: Control, x: float, y: float, w: float, h: float) -> Control: c.position = Vector2(x, y); c.size = Vector2(w, h); c.custom_minimum_size = Vector2(w, h); return c

## A sheet of inked paper with a gilded edge; whatever is put in it is padded.
class Sheet extends PanelContainer:
	var back: ColorRect
	var m: ShaderMaterial
	func _init(inner: Control = null, l := 34, t := 28, o := {}) -> void:
		add_theme_stylebox_override("panel", StyleBoxEmpty.new()); back = ColorRect.new(); m = Pen.sm("ui_panel", {"seed": randf(), "paper": o.get("paper", 0.0), "line": o.get("line", 1.0)}); back.material = m; back.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(back); back.resized.connect(func(): m.set_shader_parameter("size", back.size))
		if inner: add_child(Pen.pad(inner, l, t))
	func reveal(t := 0.5) -> void: m.set_shader_parameter("open", 0.0); create_tween().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC).tween_method(func(v: float): m.set_shader_parameter("open", v), 0.0, 1.0, t)

## A stroke of ink behind words.
class Swash extends ColorRect:
	var m: ShaderMaterial
	func _init(o := {}) -> void: m = Pen.sm("ui_swash", {"seed": randf()}.merged(o)); material = m; mouse_filter = Control.MOUSE_FILTER_IGNORE; resized.connect(func(): m.set_shader_parameter("size", size))
	func show_to(v: float, t := 0.6) -> Tween: var w := create_tween().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); w.tween_method(func(x: float): m.set_shader_parameter("show", x), 1.0 - v, v, t); return w

## Two tapering gold lines with a leaf between them.
class Rule extends Control:
	var col := Pen.GOLD
	var leaf := true
	var k := 1.0
	var left := false   # begins with the leaf at the left edge, for words that begin there too
	func _init(h := 18.0, l := true) -> void: custom_minimum_size = Vector2(40, h); leaf = l; mouse_filter = Control.MOUSE_FILTER_IGNORE; size_flags_horizontal = Control.SIZE_EXPAND_FILL
	func _draw() -> void:
		var y := size.y * 0.5; var m := size.x * 0.5 if not left else 12.0; var g := 16.0 if leaf else 0.0; var w := (m if not left else size.x - m) * k
		for s in ([-1.0, 1.0] if not left else [1.0]):
			draw_colored_polygon(PackedVector2Array([Vector2(m + s * g, y - 1.1), Vector2(m + s * maxf(w, g + 1.0), y), Vector2(m + s * g, y + 1.1)]), Color(col, 0.9))
			if leaf: draw_colored_polygon(PackedVector2Array([Vector2(m + s * (g + 10), y - 4), Vector2(m + s * (g + 14), y), Vector2(m + s * (g + 10), y + 4), Vector2(m + s * (g + 6), y)]), col)
		if leaf: var z := 17.0; draw_texture_rect(Pen.icon("quest"), Rect2(m - z * 0.5, y - z * 0.5, z, z), false, Pen.HI)

## Words you can press.
class Btn extends Button:
	var hot := 0.0
	var on := false
	var big := false
	var ico := ""
	var sub := ""
	var tag := ""
	var fsize := 26
	var align := 0          # 0 left, 1 middle
	var sw: Pen.Swash
	var kind := "row"
	func _init(t: String, cb := Callable(), o := {}) -> void:
		text = ""; set_meta("t", t); fsize = o.get("size", 26); ico = o.get("icon", ""); sub = o.get("sub", ""); tag = o.get("tag", ""); align = o.get("mid", 0); kind = o.get("kind", "row"); custom_minimum_size = Vector2(o.get("w", 0.0), o.get("h", fsize * 1.75 + (18.0 if sub != "" else 0.0))); size_flags_horizontal = Control.SIZE_EXPAND_FILL if o.get("grow", true) else Control.SIZE_SHRINK_BEGIN; focus_mode = Control.FOCUS_ALL; mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		sw = Pen.Swash.new({"col": Color(0.86, 0.52, 0.18, 0.34), "left": 0.0 if align == 1 else 1.0, "soft": 0.2}); sw.show_behind_parent = true; add_child(sw); Pen.full(sw); sw.modulate.a = 0.0
		if cb.is_valid(): pressed.connect(func(): Snd.ui("press"); cb.call())
		mouse_entered.connect(func(): if not disabled and not Keys.pad and focus_mode != Control.FOCUS_NONE: grab_focus())
		focus_entered.connect(func(): Snd.ui("hover", -8.0)); set_process(true)
	func say(t: String) -> void: set_meta("t", t); queue_redraw()
	func _process(dt: float) -> void:
		var w := 1.0 if (has_focus() or on) and not disabled else 0.0; if absf(hot - w) > 0.002: hot = lerpf(hot, w, 1.0 - exp(-dt * 14.0)); sw.modulate.a = hot * (1.0 if has_focus() else 0.6); queue_redraw()
	func _draw() -> void:
		var f := Pen.font("title" if kind != "small" else "sc"); var t := Pen.words(String(get_meta("t"))); var c := Pen.PAPER.lerp(Pen.HI, hot) if not disabled else Pen.FAINT; var x := 14.0 + hot * 8.0; var tw := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fsize).x; var hh := size.y - (fsize * 0.8 if sub != "" else 0.0); var y := hh * 0.5 + fsize * 0.33
		if align == 1: x = (size.x - tw - (fsize * 1.4 if ico != "" else 0.0)) * 0.5
		if ico != "": var z := fsize * 1.12; draw_texture_rect(Pen.icon(ico), Rect2(x, hh * 0.5 - z * 0.5, z, z), false, Color(c if disabled else Pen.GOLD.lerp(Pen.HI, hot), 1.0)); x += fsize * 1.45
		draw_string(f, Vector2(x + 1, y + 2), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, Color(0, 0, 0, 0.7)); draw_string(f, Vector2(x, y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, c)
		if tag != "": var g := Pen.font("num"); var gw := g.get_string_size(tag, HORIZONTAL_ALIGNMENT_LEFT, -1, int(fsize * 0.78)).x; draw_string(g, Vector2(size.x - gw - 14.0, y), tag, HORIZONTAL_ALIGNMENT_LEFT, -1, int(fsize * 0.78), Pen.GOLD if not disabled else Pen.FAINT)
		if sub != "": draw_string(Pen.font("body"), Vector2(x, size.y - 9.0), sub, HORIZONTAL_ALIGNMENT_LEFT, size.x - x - 10.0, int(maxf(17.0, fsize * 0.66)), Pen.DIM.lerp(Pen.PAPER, hot * 0.5))
		if hot > 0.02: var ly := size.y - 2.0; var a := 0.0 if align == 0 else size.x * 0.5 * (1.0 - hot); var b := size.x * hot if align == 0 else size.x * 0.5 * (1.0 + hot); draw_line(Vector2(a, ly), Vector2(b, ly), Color(Pen.GOLD, 0.75 * hot), 1.0, true)

static func words(t: String) -> String: return t

## A round or square seal that can hold an ability, an item or a mark.
class Seal extends Control:
	var m: ShaderMaterial
	var r: ColorRect
	func _init(ico: String, size_ := 64.0, o := {}) -> void:
		custom_minimum_size = Vector2(size_, size_); size = custom_minimum_size; mouse_filter = Control.MOUSE_FILTER_IGNORE; r = ColorRect.new(); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; m = Pen.sm("ui_slot", {"seed": randf(), "square": 1.0 if o.get("square", false) else 0.0, "tint": o.get("tint", Pen.GOLD), "gold": o.get("rim", Pen.GOLD), "zoom": o.get("zoom", 0.62)}); r.material = m; add_child(r); Pen.full(r); set_icon(ico, o.get("tex", null))
	func set_icon(k: String, tex: Texture2D = null) -> void: var on := k != "" or tex != null; m.set_shader_parameter("has_icon", 1.0 if on else 0.0); if on: m.set_shader_parameter("icon", tex if tex else Pen.icon(k))
	func put(k: String, v) -> void: m.set_shader_parameter(k, v)

## A key, drawn as a small raised cap (or a mouse with the right button lit).
class Cap extends Control:
	var a := ""
	var h := 30.0
	var last := ""
	var mid := false
	var mid_x := 0.0
	const FACE := {"A": "8fc46a", "B": "e2705a", "X": "6fa6e6", "Y": "ecc456"}
	func _init(action: String, height := 30.0) -> void: a = action; h = height; mouse_filter = Control.MOUSE_FILTER_IGNORE; size_flags_vertical = Control.SIZE_SHRINK_CENTER; fit()
	func fit() -> void:
		last = name_(); var w := Pen.font("scb").get_string_size(last, HORIZONTAL_ALIGNMENT_LEFT, -1, int(h * 0.60)).x + h * 0.55
		custom_minimum_size = Vector2(h if cross() else maxf(h, w) if not mouse() else h * 0.8, h)
		if mid: position.x = mid_x - custom_minimum_size.x * 0.5
		queue_redraw()
	func name_() -> String: return Keys.label(a) if Keys.info.has(a) else a
	func mouse() -> bool: return not Keys.pad and last.ends_with("Mouse")
	func cross() -> bool: return Keys.pad and last.begins_with("D-pad")
	## Keeps the cap centred on x, whatever is written on it.
	func centre(x: float, y: float) -> void: mid = true; mid_x = x; position = Vector2(x - custom_minimum_size.x * 0.5, y)
	func _process(_d: float) -> void: if name_() != last: fit()
	func _draw() -> void:
		var b := StyleBoxFlat.new(); b.bg_color = Color("2a1d12"); b.border_color = Color(Pen.GOLD, 0.9); b.set_border_width_all(1); b.border_width_bottom = 3; b.set_corner_radius_all(int(h * (0.18 if not Keys.pad else 0.5))); b.anti_aliasing = true; var R := Rect2(Vector2.ZERO, custom_minimum_size)
		if mouse():
			b.set_corner_radius_all(int(h * 0.36)); b.border_width_bottom = 1; draw_style_box(b, R); var w := R.size.x; var c := Pen.HI; var q := StyleBoxFlat.new(); q.bg_color = c; q.anti_aliasing = true
			if last.begins_with("Left"): q.corner_radius_top_left = int(h * 0.3); draw_style_box(q, Rect2(2, 2, w * 0.5 - 3, h * 0.42))
			elif last.begins_with("Right"): q.corner_radius_top_right = int(h * 0.3); draw_style_box(q, Rect2(w * 0.5 + 1, 2, w * 0.5 - 3, h * 0.42))
			else: q.set_corner_radius_all(2); draw_style_box(q, Rect2(w * 0.5 - 2.5, h * 0.12, 5, h * 0.3))
			draw_line(Vector2(1, h * 0.47), Vector2(w - 1, h * 0.47), Color(Pen.GOLD, 0.8), 1.0); return
		if cross():
			var m := R.size * 0.5; var l := h * 0.46; var w := h * 0.17; var dark := Color("2a1d12"); var rim := Color(Pen.GOLD, 0.9)
			for g in [1.2, 0.0]:
				var q: Color = rim if g > 0.0 else dark; draw_rect(Rect2(m.x - l - g, m.y - w - g, (l + g) * 2.0, (w + g) * 2.0), q); draw_rect(Rect2(m.x - w - g, m.y - l - g, (w + g) * 2.0, (l + g) * 2.0), q)
			var d: Vector2 = {"up": Vector2.UP, "down": Vector2.DOWN, "left": Vector2.LEFT, "right": Vector2.RIGHT}.get(last.get_slice(" ", 1), Vector2.ZERO)
			if d != Vector2.ZERO: var a0 := m + d * (w + 1.0); var a1 := m + d * (l - 1.5); var o := Vector2(d.y, d.x).abs() * (w - 1.5); draw_rect(Rect2(Vector2(minf(a0.x, a1.x), minf(a0.y, a1.y)) - o, (a1 - a0).abs() + o * 2.0), Pen.HI)
			return
		var ink: Color = Color(FACE[last]) if Keys.pad and FACE.has(last) else Pen.HI
		if ink != Pen.HI: b.border_color = Color(ink, 0.95); b.set_border_width_all(2)
		draw_style_box(b, R); var f := Pen.font("scb"); var fs := int(h * 0.60); var tw := f.get_string_size(last, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x; draw_string(f, Vector2((R.size.x - tw) * 0.5, h * 0.67), last, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, ink)

## Brush bar with a trailing loss.
class Bar extends ColorRect:
	var m: ShaderMaterial
	var v := 1.0
	var lag := 1.0
	var hold := 0.0
	func _init(c: Color, c2: Color, w: float, h: float, o := {}) -> void:
		custom_minimum_size = Vector2(w, h); size = custom_minimum_size; mouse_filter = Control.MOUSE_FILTER_IGNORE; m = Pen.sm("ui_bar", {"col": c, "col2": c2, "size": size, "seed": randf()}.merged(o)); material = m; resized.connect(func(): m.set_shader_parameter("size", size))
	func to(x: float, dt: float) -> void:
		if x < v - 0.0005: hold = 0.55
		v = x; hold -= dt; if lag < v: lag = v
		elif hold <= 0.0: lag = maxf(v, lag - dt * maxf(0.25, (lag - v) * 2.2))
		m.set_shader_parameter("fill", v); m.set_shader_parameter("lag", lag)

## A row in a list of hints: [E] Open   [Esc] Back
static func hints(L: Array) -> HBoxContainer:
	var h := hbox(10)
	for q in L:
		h.add_child(Cap.new(q[0], 28.0)); if q[1] == "": continue   # keys that belong together share the next label
		h.add_child(text(q[1], 20, DIM, "sc")); h.add_child(gap(12))
	return h

static func clear(c: Node) -> void: for q in c.get_children(): c.remove_child(q); q.queue_free()

## Everything slides in gently.
static func enter(c: Control, d := 0.0, off := Vector2(0, 18), t := 0.35) -> void:
	c.modulate.a = 0.0; var w := c.create_tween().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC).set_parallel(true); w.tween_property(c, "modulate:a", 1.0, t).set_delay(d)
	if not (c.get_parent() is Container): var p := c.position; c.position = p + off; w.tween_property(c, "position", p, t).set_delay(d)
