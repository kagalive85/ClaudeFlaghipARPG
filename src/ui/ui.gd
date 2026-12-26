class_name Ui
extends CanvasLayer
## Everything drawn over the world: play display, subtitles, choices, storybook, cards, menus, fades and loading.

var hud: Hud
var veil: ColorRect
var menus: Control
var page: Page = null
var scene: Control
var bars := []
var paint: ColorRect
var paint_m: ShaderMaterial
var paint_name := ""
var cap: Control
var cap_name: Label
var cap_text: RichTextLabel
var cap_sw: Pen.Swash
var cap_t := 0.0
var cap_kind := ""
var choice_box: Control
var cards: Control
var fade: ColorRect
var fade_tw: Tween
var load_box: Control
var load_paint: ColorRect
var load_l := {}
var hurt_r: ColorRect
var hurt_v := 0.0
var skip_k := 0.0
var skip_c: Control
var ring: Timing
var title_on := false
var choosing := false
var dying := false
var asking := false
var kind := ""
var banner_q := []
var banner_on := false
var sight_l: Label

func _ready() -> void:
	layer = 10; process_mode = Node.PROCESS_MODE_ALWAYS
	hurt_r = _rect(Color(0.5, 0.02, 0.0, 0.0)); var hm := ShaderMaterial.new(); hm.shader = Shader.new(); hm.shader.code = "shader_type canvas_item; global uniform sampler2D paint_noise : repeat_enable, filter_linear_mipmap; uniform float v = 0.0; void fragment(){ vec2 p = abs(UV - 0.5) * 2.0; float n = texture(paint_noise, UV * vec2(1.1, 0.7)).r; float d = pow(max(p.x, p.y), 3.0) + (n - 0.5) * 0.7; COLOR = vec4(0.34, 0.012, 0.004, smoothstep(0.55, 1.25, d) * v); }"; hurt_r.material = hm
	hud = Hud.new(); add_child(hud); Pen.full(hud); ring = Timing.new(); add_child(ring); Pen.full(ring)
	scene = _full(); for i in 2: var b := ColorRect.new(); b.color = Color(0.02, 0.014, 0.01); b.mouse_filter = Control.MOUSE_FILTER_IGNORE; scene.add_child(b); b.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE if i == 0 else Control.PRESET_BOTTOM_WIDE); bars.append(b)
	paint = _rect(Color.WHITE); paint_m = Pen.sm("ui_paint"); paint.material = paint_m; paint.visible = false
	cards = _full(); cap = _full(); cap_sw = Pen.Swash.new({"soft": 0.42, "col": Color(0.045, 0.030, 0.024, 0.90)}); cap.add_child(cap_sw); cap_sw.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); cap_name = Pen.text("", 24, Pen.GOLD, "sc", {mid = true, shade = true}); cap.add_child(cap_name); cap_name.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); cap_text = Pen.rich("", 28, Pen.PAPER, {shade = true}); cap_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; cap_text.fit_content = true; cap.add_child(cap_text); cap_text.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); cap.modulate.a = 0.0
	choice_box = _full(); skip_c = SkipRing.new(); add_child(skip_c); Pen.pin(skip_c, Control.PRESET_BOTTOM_RIGHT, -230, -76)
	veil = _rect(Color.WHITE); veil.material = Pen.sm("ui_veil", {"amount": 0.0}); veil.visible = false; menus = _full(); menus.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade = _rect(Color(0.02, 0.014, 0.01, 0.0)); _build_loading(); G.bus.place.connect(func(a: String, b: String): banner(a, b, true)); G.bus.loot.connect(_loot)

func _rect(c: Color) -> ColorRect: var r := ColorRect.new(); r.color = c; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(r); Pen.full(r); return r
func _full() -> Control: var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.theme = Pen.theme(); add_child(c); Pen.full(c); return c

func _process(dt0: float) -> void:
	var dt := dt0 / maxf(Engine.time_scale, 0.01); hurt_v = maxf(0.0, hurt_v - dt * 1.4); var low := 0.0; if G.hero and is_instance_valid(G.hero) and not G.hero.dead and hud.visible: low = smoothstep(0.32, 0.05, G.hero.hp / G.hero.max_hp) * (0.42 + 0.18 * sin(Time.get_ticks_msec() * 0.005))
	(hurt_r.material as ShaderMaterial).set_shader_parameter("v", clampf(maxf(hurt_v, low), 0.0, 1.0)); var bar := 1.0 if kind == "scene" or kind == "talk" else 0.0; for i in 2: var b: ColorRect = bars[i]; var h: float = lerpf(b.get_meta("h", 0.0), bar * 92.0, 1.0 - exp(-dt * 6.0)); b.set_meta("h", h); b.offset_top = 0.0 if i == 0 else -h; b.offset_bottom = h if i == 0 else 0.0
	if cap_t > 0.0: cap_t -= 0.0 if G.dir and G.dir.still() else dt; cap.modulate.a = move_toward(cap.modulate.a, 1.0, dt * 6.0)
	elif cap.modulate.a > 0.0 and cap_text.text == "" or cap_kind == "bark": cap.modulate.a = move_toward(cap.modulate.a, 0.0, dt * 5.0)
	var free: bool = title_on or page != null or choosing or dying or asking; var want := Input.MOUSE_MODE_CAPTURED if not free and G.main != null and G.main.playing else Input.MOUSE_MODE_HIDDEN if Keys.pad else Input.MOUSE_MODE_VISIBLE
	if DisplayServer.get_name() != "headless" and not G.bot and Input.mouse_mode != want and get_window().has_focus(): Input.mouse_mode = want
	Keys.on = not free

# ------------------------------------------------------------------ passed on to the play display
func prompt(t: String) -> void: hud.prompt(t)
func track() -> void: hud.track()
func boss(f) -> void: hud.boss(f)
func loot_line(t: String, c: Color, i: String) -> void: hud.loot_line(t, c, i)
func lesson(id: String) -> void: hud.lesson(id)
func number(p: Vector3, n: float, k := "") -> void: hud.over.number(p, n, k)
func no_breath() -> void: hud.flash_br = 1.0
func hurt(k: float) -> void: hurt_v = clampf(hurt_v + 0.25 + k * 2.2, 0.0, 1.0)
func clock(s: float) -> void: hud.clock_t = s; if s <= 0.0: hud.clock_l.text = ""
func skip_ring(k: float) -> void: skip_c.k = k; skip_c.queue_redraw()
func sight(on: bool) -> void:
	if on: var l = Pen.text("Gravesight", 30, Pen.HI, "title", {mid = true, shade = true}); cards.add_child(l); Pen.pin(l, Control.PRESET_CENTER_TOP, -200, 150); l.size = Vector2(400, 40); l.modulate.a = 0.0; var w = l.create_tween(); w.tween_property(l, "modulate:a", 0.9, 0.3); w.tween_interval(1.4); w.tween_property(l, "modulate:a", 0.0, 0.8); w.tween_callback(l.queue_free)

func _loot(_it: Dictionary) -> void: if G.s.bag.size() >= 1: G.bus.lesson.emit("gear")

# ------------------------------------------------------------------ fades and loading
func black(k: float, secs: float) -> void:
	if fade_tw and fade_tw.is_valid(): fade_tw.kill()
	if secs <= 0.02 or G.bot: fade.color.a = k; return
	var w := create_tween(); fade_tw = w; w.set_ignore_time_scale(true); w.tween_property(fade, "color:a", k, secs); await get_tree().create_timer(secs, true, false, true).timeout
	if fade_tw == w: w.kill(); fade.color.a = k      # the clock and the fade may end a frame apart: whoever comes next must find the fade finished

func _build_loading() -> void:
	load_box = _full(); load_box.visible = false; load_paint = ColorRect.new(); load_paint.mouse_filter = Control.MOUSE_FILTER_IGNORE; load_paint.material = Pen.sm("ui_paint", {"edge": 1.0, "foot": 1.0}); load_box.add_child(load_paint); Pen.full(load_paint)
	load_l.title = Pen.text("", 74, Pen.PAPER, "title", {shade = true}); load_l.sub = Pen.text("", 28, Pen.GOLD, "fell_it", {shade = true}); load_l.tip = Pen.rich("", 24, Pen.PAPER, {shade = true, w = 980}); var v = Pen.vbox(4); v.add_child(load_l.title); v.add_child(load_l.sub); v.add_child(Pen.gap(10)); v.add_child(load_l.tip); load_box.add_child(v); Pen.pin(v, Control.PRESET_BOTTOM_LEFT, 90, -262); v.size = Vector2(1000, 200); load_l.bar = LoadLeaf.new(); load_box.add_child(load_l.bar); Pen.pin(load_l.bar, Control.PRESET_BOTTOM_RIGHT, -170, -170)

func loading(on: bool, P: Dictionary) -> void:
	if on:
		var t := pic("paint/" + String(P.get("paint", ""))); var m := load_paint.material as ShaderMaterial; m.set_shader_parameter("tex", t); m.set_shader_parameter("mixv", 0.0); load_l.title.text = P.get("title", ""); load_l.sub.text = P.get("sub", ""); load_l.tip.text = Pen.bb("[dim]" + Lore.tip() + "[/dim]"); load_box.visible = true; load_box.modulate.a = 1.0; black(0.0, 0.0)
		if not G.bot: var w := create_tween(); w.set_ignore_time_scale(true); w.tween_method(func(x: float): m.set_shader_parameter("mixv", x); m.set_shader_parameter("view", Vector4(0.5 + 0.01 * x, 0.5, 1.03 + 0.02 * x, 1.03 + 0.02 * x)), 0.0, 1.0, 1.1); await get_tree().create_timer(0.7, true, false, true).timeout
	else:
		if not G.bot: var w := create_tween(); w.set_ignore_time_scale(true); w.tween_property(load_box, "modulate:a", 0.0, 0.8); await get_tree().create_timer(0.8, true, false, true).timeout
		load_box.visible = false

static var pics := {}
## Paintings live in assets/ui/paint; a quiet wash stands in when one is missing.
static func pic(n: String) -> Texture2D:
	if pics.has(n): return pics[n]
	for e in [".jpg", ".webp", ".png"]: var p := "res://assets/ui/%s%s" % [n, e]; if ResourceLoader.exists(p): pics[n] = load(p); return pics[n]
	var g := GradientTexture2D.new(); var c := Gradient.new(); c.colors = PackedColorArray([Color("5a3316"), Color("2c1a10"), Color("120b08")]); c.offsets = PackedFloat32Array([0.0, 0.5, 1.0]); g.gradient = c; g.fill = GradientTexture2D.FILL_RADIAL; g.fill_from = Vector2(0.62, 0.36); g.fill_to = Vector2(1.1, 1.0); g.width = 480; g.height = 270; pics[n] = g; return g

## A slowly turning leaf that says the machine is still thinking.
class LoadLeaf extends Control:
	var t := 0.0
	func _init() -> void: custom_minimum_size = Vector2(96, 96); size = custom_minimum_size; mouse_filter = MOUSE_FILTER_IGNORE
	func _process(d: float) -> void: if is_visible_in_tree(): t += d / maxf(Engine.time_scale, 0.01); queue_redraw()
	func _draw() -> void: draw_set_transform(Vector2(48, 48 + sin(t * 1.7) * 5.0), sin(t * 1.1) * 0.6, Vector2(cos(t * 1.4), 1.0)); draw_texture_rect(Pen.icon("quest"), Rect2(-34, -34, 68, 68), false, Color(Pen.GOLD, 0.9))
class SkipRing extends Control:
	var k := 0.0
	func _init() -> void: custom_minimum_size = Vector2(200, 50); mouse_filter = MOUSE_FILTER_IGNORE
	func _draw() -> void:
		if k <= 0.02: return
		draw_arc(Vector2(24, 24), 17, 0, TAU, 32, Color(Pen.GOLD, 0.3), 3.0, true); draw_arc(Vector2(24, 24), 17, -PI * 0.5, -PI * 0.5 + TAU * minf(k, 1.0), 32, Pen.HI, 4.0, true); draw_string(Pen.font("sc"), Vector2(54, 31), "Hold to skip", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Pen.PAPER)

# ------------------------------------------------------------------ scenes, subtitles, paintings
func scene_on(k: String) -> void: kind = k; cap.modulate.a = 0.0; cap_text.text = ""
func scene_off() -> void: kind = ""; cap.modulate.a = 0.0; cap_text.text = ""; cap_t = 0.0; painting("")

func line(who: String, t: String, secs: float, k: String) -> void:
	if t == "": if k != "bark": cap_text.text = ""; cap_t = 0.0; cap.modulate.a = 0.0
	if t == "" or not G.opt.sub and k != "paint": return
	cap_kind = k; var S: int = [24, 29, 36, 44][int(G.opt.sub_size)]; for q in ["normal_font_size", "bold_font_size", "italics_font_size"]: cap_text.add_theme_font_size_override(q, S)
	cap_name.add_theme_font_size_override("font_size", int(S * 0.84)); var W := 1180.0 if k != "bark" else 900.0; cap_text.custom_minimum_size.x = W; cap_text.size = Vector2(W, 0); cap_text.add_theme_font_override("normal_font", Pen.font("fell" if k == "paint" else "body")); cap_text.text = Pen.bb(t); var h := cap_text.get_content_height(); var y := {"paint": -92.0, "bark": -236.0, "scene": -108.0}.get(k, -108.0) as float
	cap_text.position = Vector2(-W * 0.5, y - h) + Vector2(cap.size.x * 0.5, cap.size.y); cap_name.text = who if who != "" and k != "paint" else ""; cap_name.size = Vector2(W, S * 1.2); cap_name.position = Vector2(-W * 0.5, y - h - S * 1.18) + Vector2(cap.size.x * 0.5, cap.size.y); cap_sw.position = Vector2(-W * 0.66, y - h - S * 2.0) + Vector2(cap.size.x * 0.5, cap.size.y); cap_sw.size = Vector2(W * 1.32, h + S * 3.5); cap_sw.visible = true; cap_t = secs + 0.1; cap.modulate.a = maxf(cap.modulate.a, 0.35)

func painting(n: String) -> void:
	if n == paint_name: return
	paint_name = n
	if n == "" or n == "none":
		paint_name = ""; if paint.visible: var w := create_tween(); w.tween_property(paint, "modulate:a", 0.0, 0.5 if not G.bot else 0.0); w.tween_callback(func(): paint.visible = paint_name != "")
		return
	paint_m.set_shader_parameter("prev", paint_m.get_shader_parameter("tex")); paint_m.set_shader_parameter("has_prev", 1.0 if paint.visible else 0.0); paint_m.set_shader_parameter("view2", paint_m.get_shader_parameter("view") if paint.visible else Vector4(0.5, 0.5, 1, 1)); paint_m.set_shader_parameter("tex", pic("paint/" + n)); paint.visible = true; paint.modulate.a = 1.0; var a := Vector2(randf_range(-0.03, 0.03), randf_range(-0.02, 0.02)); var w := create_tween().set_parallel(true); w.tween_method(func(x: float): paint_m.set_shader_parameter("mixv", x), 0.0, 1.0, 1.8); w.tween_method(func(x: float): var z := 1.06 + 0.10 * x; paint_m.set_shader_parameter("view", Vector4(0.5 + a.x * x, 0.5 + a.y * x, z, z)), 0.0, 1.0, 22.0)

func choices(L: Array, cb: Callable) -> void:
	Pen.clear(choice_box); choosing = L.size() > 0; if L.is_empty(): return
	var v = Pen.vbox(8); choice_box.add_child(v); v.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); v.custom_minimum_size = Vector2(860, 0); v.position = Vector2(choice_box.size.x * 0.5 - 430, choice_box.size.y - 236 - 58 * L.size()); var i := 0
	for t in L: var k := i; var b = Pen.Btn.new(("%d.  " % (k + 1) if L.size() > 1 and not Keys.pad else "") + Tale.plain(t), func(): cb.call(k), {size = 27, mid = 1, h = 50}); var s = Pen.Swash.new({"soft": 0.05}); s.show_behind_parent = true; b.add_child(s); b.move_child(s, 0); Pen.full(s); v.add_child(b); Pen.enter(b, 0.06 * i); i += 1
	if Keys.pad or true: v.get_child(0).grab_focus.call_deferred()

# ------------------------------------------------------------------ cards
func banner(a: String, b := "", place := false) -> void: banner_q.append([a, b, place]); _banner()
func _banner() -> void:
	if banner_on or banner_q.is_empty(): return
	if G.dir and G.dir.on or load_box.visible: await get_tree().create_timer(0.5).timeout; _banner(); return
	banner_on = true; var q: Array = banner_q.pop_front(); var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; cards.add_child(c); c.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); c.position = Vector2(cards.size.x * 0.5 - 600, 190 if q[2] else 176); c.size = Vector2(1200, 190); var sw = Pen.Swash.new({}); c.add_child(sw); Pen.at(sw, 0, 0, 1200, 170); var l = Pen.text(q[0], 68 if q[2] else 50, Pen.PAPER, "title", {mid = true, shade = true}); c.add_child(l); Pen.at(l, 0, 22, 1200, 76); var r = Pen.Rule.new(20.0); c.add_child(r); Pen.at(r, 330, 102 if q[2] else 88, 540, 20); r.k = 0.0; var s = Pen.text(q[1], 26, Pen.GOLD, "fell_it", {mid = true, shade = true}); c.add_child(s); Pen.at(s, 0, 124 if q[2] else 108, 1200, 34)
	sw.show_to(1.0, 1.0); l.modulate.a = 0.0; s.modulate.a = 0.0; var w := c.create_tween(); w.tween_property(l, "modulate:a", 1.0, 0.7); w.parallel().tween_method(func(x: float): r.k = x; r.queue_redraw(), 0.0, 1.0, 1.0).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); w.parallel().tween_property(s, "modulate:a", 1.0, 0.7).set_delay(0.5); w.tween_interval(2.4 if q[2] else 1.8); w.tween_property(c, "modulate:a", 0.0, 0.8); w.tween_callback(func(): c.queue_free(); banner_on = false; _banner())

func title_card(a: String, b := "") -> void:
	var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; cards.add_child(c); Pen.full(c); var l = Pen.text(a, 104, Pen.PAPER, "title", {mid = true, shade = true}); c.add_child(l); l.set_anchors_and_offsets_preset(Control.PRESET_CENTER); Pen.at(l, cards.size.x * 0.5 - 900, cards.size.y * 0.5 - 110, 1800, 120); var r = Pen.Rule.new(26.0); c.add_child(r); Pen.at(r, cards.size.x * 0.5 - 360, cards.size.y * 0.5 + 14, 720, 26); var s = Pen.text(b, 34, Pen.GOLD, "fell_it", {mid = true, shade = true}); c.add_child(s); Pen.at(s, cards.size.x * 0.5 - 900, cards.size.y * 0.5 + 48, 1800, 44)
	c.modulate.a = 0.0; var w := c.create_tween(); w.tween_property(c, "modulate:a", 1.0, 0.9); w.parallel().tween_method(func(x: float): r.k = x; r.queue_redraw(), 0.0, 1.0, 1.6).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); w.tween_interval(1.7); w.tween_property(c, "modulate:a", 0.0, 0.9); w.tween_callback(c.queue_free)

func boss_card(a: String, b: String) -> void:
	var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; cards.add_child(c); c.position = Vector2(90, cards.size.y - 330); var sw = Pen.Swash.new({"left": 1.0}); c.add_child(sw); Pen.at(sw, -90, -20, 1300, 190); sw.show_to(1.0, 0.9); var l = Pen.text(a, 86, Pen.PAPER, "title", {shade = true}); c.add_child(l); Pen.at(l, 0, 0, 1300, 100); var s = Pen.text(b, 32, Pen.GOLD, "fell_it", {shade = true}); c.add_child(s); Pen.at(s, 6, 96, 1200, 44); l.modulate.a = 0.0; s.modulate.a = 0.0; Snd.ui("boss_card")
	var w := c.create_tween(); w.tween_property(l, "modulate:a", 1.0, 0.4); w.parallel().tween_property(l, "position:x", 0.0, 0.7).from(-60.0).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); w.parallel().tween_property(s, "modulate:a", 1.0, 0.5).set_delay(0.35); w.tween_interval(2.0); w.tween_property(c, "modulate:a", 0.0, 0.6); w.tween_callback(c.queue_free)

func level_up(n: int) -> void: banner("Level %d" % n, "%d points to spend" % G.s.points)

func found(it: Dictionary) -> void:
	var v = Pen.vbox(6); v.add_child(Pen.text({"storied": "A storied thing", "regalia": "Regalia"}.get(it.rarity, "Found"), 22, Pen.DIM, "sc")); v.add_child(Pen.text(it.name, 36, Items.col(it), "title")); var u: Dictionary = Items.UNIQUE.get(it.get("uniq", ""), {}); if u: v.add_child(Pen.text(u.lore, 21, Pen.PAPER, "it", {wrap = true, w = 440}))
	var S = Pen.Sheet.new(v, 34, 26); cards.add_child(S); S.position = Vector2(cards.size.x - 590, 300); S.reveal(0.7); var w = S.create_tween(); w.tween_interval(5.2); w.tween_property(S, "modulate:a", 0.0, 0.7); w.tween_callback(S.queue_free)

## A page to read. The world waits.
func read(n: String, by: String, text: String, look := "paper") -> void: open("read", {name = n, by = by, text = text, look = look})

# ------------------------------------------------------------------ falling
func death() -> void:
	if dying: return
	dying = true; Snd.muffle(0.6); var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; cards.add_child(c); Pen.full(c); var bg := ColorRect.new(); bg.color = Color(0.02, 0.012, 0.01, 0.0); c.add_child(bg); Pen.full(bg); var l = Pen.text(["Not yet, gravedigger", "The lantern is still lit", "Up you get", "Nothing is left undone. Except that"][randi() % 4], 74, Pen.PAPER, "title", {mid = true, shade = true}); c.add_child(l); Pen.at(l, 0, cards.size.y * 0.40, cards.size.x, 90); var r = Pen.Rule.new(24.0); c.add_child(r); Pen.at(r, cards.size.x * 0.5 - 300, cards.size.y * 0.40 + 100, 600, 24); l.modulate.a = 0.0; r.modulate.a = 0.0; var w := c.create_tween(); w.tween_property(bg, "color:a", 0.86, 1.2); w.parallel().tween_property(l, "modulate:a", 1.0, 1.4).set_delay(0.4); w.parallel().tween_property(r, "modulate:a", 1.0, 1.4).set_delay(0.8); await get_tree().create_timer(1.5, true, false, true).timeout
	var v = Pen.vbox(6); c.add_child(v); v.custom_minimum_size.x = 420; v.position = Vector2(cards.size.x * 0.5 - 210, cards.size.y * 0.40 + 160); var done := [0]; var b1 = Pen.Btn.new("Get up", func(): done[0] = 1, {size = 34, mid = 1}); v.add_child(b1); v.add_child(Pen.Btn.new("Leave the tale", func(): done[0] = 2, {size = 26, mid = 1})); b1.grab_focus()
	while done[0] == 0: await get_tree().process_frame; if G.bot: done[0] = 1
	dying = false; Snd.muffle(0.0)
	if done[0] == 1: await G.main.rise_again()
	else: G.main.to_title()
	c.queue_free()

# ------------------------------------------------------------------ the rite: say the next line
const RITE := ["Here is the earth that fed you.", "Here is the hand that knew you.", "Nothing is owed. Nothing is left undone.", "Go on ahead. I'll keep the lantern lit."]
const WRONG := [["Here is the hat that fitted you.", "Here is the bill for the coffin."], ["Here is the hand that hit you.", "Here is the road you came by.", "Here is a list of your faults."], ["Nothing is owed, except the ferryman.", "Everything is forgiven, more or less.", "Something is owed. We'll send it on."], ["Mind the step. It's dark.", "Go on ahead. I'll catch you up.", "Go on. Before the kettle boils."]]
func rite_words() -> int:
	asking = true; G.hold("rite"); var good := 0; var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; cards.add_child(c); Pen.full(c); var sw = Pen.Swash.new({"soft": 0.0}); c.add_child(sw); Pen.at(sw, cards.size.x * 0.5 - 820, cards.size.y - 720, 1640, 640); var v = Pen.vbox(6); c.add_child(v); v.custom_minimum_size.x = 1100; v.position = Vector2(cards.size.x * 0.5 - 550, cards.size.y - 520); v.add_child(Pen.text("Say the words", 26, Pen.GOLD, "sc", {mid = true, shade = true})); var said = Pen.vbox(2); v.add_child(said); var opts = Pen.vbox(4); v.add_child(opts); Pen.enter(v)
	for i in 4:
		if i > 0 or G.s.rites.size() > 0:
			Pen.clear(opts); var W: Array = WRONG[i].duplicate(); W.shuffle(); var L := [RITE[i]] + W.slice(0, 1 if G.s.rites.size() < 2 else 2); L.shuffle(); var pick := [""]
			for t in L: var b = Pen.Btn.new(t, func(): pick[0] = t, {size = 29, mid = 1}); opts.add_child(b); Pen.enter(b)
			opts.get_child(0).grab_focus.call_deferred(); while pick[0] == "": await get_tree().process_frame
			if pick[0] == RITE[i]: good += 1
			else: Snd.ui("deny"); G.toast("Not quite. Dad's hand on your shoulder: \"%s\"" % RITE[i], "info")
		Pen.clear(opts); var l = Pen.text(RITE[i], 30, Pen.PAPER, "fell_it", {mid = true, shade = true}); said.add_child(l); Pen.enter(l, 0.0, Vector2.ZERO, 0.6); G.dir.bark_q.clear(); var t := 0.0; for q in Tale.nodes.get("rite.%d" % (i + 1), {}).get("lines", []): t = Snd.say(q.who, q.id)
		Snd.ui("rite_line", -6.0); await get_tree().create_timer(maxf(t, 1.5) + 0.2).timeout
	var w := c.create_tween(); w.tween_property(c, "modulate:a", 0.0, 0.8); w.tween_callback(c.queue_free); asking = false; G.let_go("rite"); Keys.clear(); return mini(good, 3)

## The finishing ring: press as it closes on the mark.
func timing(secs: float) -> bool: return await ring.run(secs)
class Timing extends Control:
	var t := -1.0
	var len := 1.0
	var hit := 0
	func _init() -> void: mouse_filter = MOUSE_FILTER_IGNORE
	func run(s: float) -> bool:
		len = s; t = 0.0; hit = 0; Snd.ui("rite_start"); Keys.press.erase("use"); Keys.press.erase("attack1")
		while t < len:
			await get_tree().process_frame; t += get_process_delta_time() / maxf(Engine.time_scale, 0.01); queue_redraw()
			if hit == 0 and (Keys.tap("use") or Keys.tap("attack1") or G.bot and t > len * 0.86): hit = 1 if t > len * 0.68 else -1; Snd.ui("perfect" if hit == 1 else "deny"); Keys.rumble(0.6 if hit == 1 else 0.12)
		t = -1.0; queue_redraw(); return hit == 1
	func _draw() -> void:
		if t < 0.0: return
		var c := size * Vector2(0.5, 0.5); var u := t / len; var r := lerpf(190.0, 46.0, u); var col = Pen.HI if hit == 0 else Color("b8ff9a") if hit == 1 else Pen.RED; draw_arc(c, 62.0, 0, TAU, 48, Color(Pen.GOLD, 0.55), 11.0, true); draw_arc(c, 62.0, 0, TAU, 48, Color(1, 1, 1, 0.25), 1.5, true); draw_arc(c, r, 0, TAU, 64, Color(col, 0.95), 4.0, true); if hit == 1: draw_circle(c, 66.0, Color(1, 0.95, 0.7, 0.28 * (1.0 - u) * 6.0))
		if hit == 0: var f = Pen.font("scb"); var s := Keys.label("use"); var w = f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x; draw_string(f, c + Vector2(-w * 0.5, 12), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 34, Color(Pen.PAPER, clampf(u * 4.0, 0.0, 1.0)))

# ------------------------------------------------------------------ menus
func open(n: String, arg = null) -> void:
	if G.bot and n != "title": return
	if page: page.queue_free(); page = null
	else: G.hold("page"); Snd.ui("open")
	var P: Page
	match n:
		"bag", "skills", "journal", "map", "codex": P = Book.new()
		"pause", "halt", "settings", "saves", "read", "stone", "new", "about", "photo": P = Front.new()
		_: P = Craft.new()
	P.what = n; P.arg = arg; page = P; menus.add_child(P); Pen.full(P); if not title_on: get_tree().paused = true
	_veil(n not in ["photo", "way"] or false, 0.25); P.theme = Pen.theme(); P.build(); P.modulate.a = 0.0; P.create_tween().tween_property(P, "modulate:a", 1.0, 0.18); Snd.muffle(0.35 if not title_on else 0.0)

var veil_tw: Tween
func _veil(on: bool, t: float) -> void:
	if veil_tw and veil_tw.is_valid(): veil_tw.kill()
	var m := veil.material as ShaderMaterial; veil.visible = true; veil_tw = create_tween(); var w := veil_tw; w.tween_method(func(x: float): m.set_shader_parameter("amount", x), float(m.get_shader_parameter("amount")), 1.0 if on else 0.0, t); if not on: w.tween_callback(func(): veil.visible = false)

func close() -> void:
	if page == null: return
	var p = page; page = null; Snd.ui("close"); p.closed(); p.queue_free(); G.let_go("page"); get_tree().paused = false; _veil(false, 0.2); Snd.muffle(0.0); Keys.clear(); if G.hero and is_instance_valid(G.hero): G.hero.refresh()
	hud.refresh(); hud.track(); if title_on: show_title()

func _input(e: InputEvent) -> void:
	if choosing and page == null and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode >= KEY_1 and e.physical_keycode <= KEY_9 and choice_box.get_child_count():
		var B := choice_box.get_child(0).get_children(); var n: int = e.physical_keycode - KEY_1; if n < B.size() and B[n] is Button: get_viewport().set_input_as_handled(); (B[n] as Button).pressed.emit()
		return
	if page == null: return
	if page is Book and page.grip > 0 and e is InputEventJoypadButton and e.pressed and page.key(e): get_viewport().set_input_as_handled(); return
	if e.is_action_pressed("ui_cancel"): get_viewport().set_input_as_handled(); page.back(); return
	if e is InputEventKey and e.pressed and not e.echo or e is InputEventJoypadButton and e.pressed: if page.key(e): get_viewport().set_input_as_handled()

# ------------------------------------------------------------------ title and end
var title_c: Title
func show_title() -> void:
	title_on = true; if title_c: title_c.queue_free()
	title_c = Title.new(); add_child(title_c); move_child(title_c, veil.get_index()); Pen.full(title_c); black(0.0, 1.2); hud.modulate.a = 0.0; Snd.music("title", 2.0); Snd.muffle(0.0)
func hide_title() -> void: title_on = false; if title_c: title_c.queue_free(); title_c = null
func credits(e := 0) -> void: var c := Credits.new(); c.ending = e; add_child(c); move_child(c, fade.get_index()); Pen.full(c); G.hold("credits"); black(0.0, 2.0); await c.done; G.let_go("credits"); c.queue_free(); Keys.clear()
