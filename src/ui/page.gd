class_name Page
extends Control
## One open menu. Subclasses fill it in and answer keys.

var what := ""
var arg = null
var foot: HBoxContainer

func build() -> void: pass
func back() -> void: G.ui.close()
func closed() -> void: pass
func key(_e: InputEvent) -> bool: return false

## Whatever is longer than its frame moves with the wheel, Page Up and Page Down, or the right stick; where there is nothing to choose, with the arrows and the left stick too.
var told := false
var look_t := 0.2
func _process(dt: float) -> void:
	var y := Input.get_joy_axis(Keys.dev, JOY_AXIS_RIGHT_Y); var only: bool = what in ["read", "stone", "about"]
	if only: y += Input.get_joy_axis(Keys.dev, JOY_AXIS_LEFT_Y) + float(Input.is_joy_button_pressed(Keys.dev, JOY_BUTTON_DPAD_DOWN)) - float(Input.is_joy_button_pressed(Keys.dev, JOY_BUTTON_DPAD_UP))
	if absf(y) < 0.2: y = 0.0
	y += float(Input.is_key_pressed(KEY_PAGEDOWN)) - float(Input.is_key_pressed(KEY_PAGEUP)); if only: y += float(Input.is_key_pressed(KEY_DOWN)) - float(Input.is_key_pressed(KEY_UP))
	if y != 0.0: var s := _long(); if s: s.scroll_vertical += roundi(y * 1100.0 * minf(dt, 0.05))
	look_t -= dt; if look_t > 0.0 or told or not Keys.pad or foot == null: return
	look_t = 0.3; if _long(): told = true; foot.add_child(Pen.Cap.new("RS", 28.0)); foot.add_child(Pen.text("Scroll", 20, Pen.DIM, "sc"))
## The text that runs out of its frame. A list that holds the focus follows it by itself, so it comes last.
func _long() -> ScrollContainer:
	var f := get_viewport().gui_get_focus_owner(); var best: ScrollContainer = null
	for s: ScrollContainer in find_children("*", "ScrollContainer", true, false): if s.is_visible_in_tree() and s.get_child_count() and s.get_child(0).size.y > s.size.y + 2.0 and (best == null or f and best.is_ancestor_of(f)): best = s
	return best

func footer(L: Array) -> void:
	told = false; if Keys.pad: L = L.map(func(q): return [{"Esc": "B", "Enter": "A", "E": "A"}.get(q[0], q[0]), q[1]])
	if foot: foot.queue_free()
	foot = Pen.hints(L); add_child(foot); foot.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); foot.grow_horizontal = Control.GROW_DIRECTION_BOTH; foot.offset_top = -56; foot.offset_bottom = -22

func head(t: String, sub := "") -> Control:
	var c := Control.new(); c.mouse_filter = MOUSE_FILTER_IGNORE; add_child(c); c.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE); var l := Pen.text(t, 56, Pen.PAPER, "title", {mid = true, shade = true}); c.add_child(l); l.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE); l.offset_top = 34; l.offset_bottom = 104; var r := Pen.Rule.new(22.0); c.add_child(r); r.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); r.offset_left = -330; r.offset_right = 330; r.offset_top = 104; r.offset_bottom = 126
	if sub != "": var s := Pen.text(sub, 25, Pen.GOLD, "fell_it", {mid = true, shade = true}); c.add_child(s); s.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE); s.offset_top = 128; s.offset_bottom = 162
	return c

func coins() -> Control: var h := Pen.hbox(8); h.add_child(Pen.pic("coin", 26, Color("ffcf5a"))); h.add_child(Pen.text("%d pennies" % G.s.pennies, 24, Pen.PAPER, "num")); return h

## A panel that shows one piece of gear, with the one it would replace.
static func card(it, w := 460.0, compare = null, title_ := "") -> Control:
	var v := Pen.vbox(6); v.custom_minimum_size.x = w; if it == null or it.is_empty(): v.add_child(Pen.text("Nothing", 24, Pen.DIM, "fell_it")); return v
	if title_ != "": v.add_child(Pen.text(title_, 20, Pen.DIM, "sc"))
	var R: Dictionary = Items.RARE[it.rarity]; var B: Array = Items.BASE[it.base]; var n := Pen.text(it.name + (" +%d" % it.temper if it.temper > 0 else ""), 33, Items.col(it), "title", {wrap = true, w = w}); v.add_child(n); var kind: String = Items.FAM[it.fam].name if it.fam != "" else {"head": "Headwear", "chest": "Body", "hands": "Gloves", "legs": "Legs", "feet": "Boots", "ring": "Ring", "amulet": "Amulet"}.get(it.slot, it.slot); v.add_child(Pen.text("%s %s  ·  level %d" % [R.name, kind.to_lower(), it.lvl], 21, Pen.DIM, "sc")); v.add_child(Pen.Rule.new(12.0, false))
	var d := Items.dmg(it); var a := Items.arm(it); if d > 0.0: v.add_child(_big("%d" % roundi(d), "damage", d - Items.dmg(compare) if compare else 0.0, compare != null))
	if a > 0.0: v.add_child(_big("%d" % roundi(a), "armour", a - Items.arm(compare) if compare else 0.0, compare != null))
	for k in it.aff: v.add_child(Pen.text(Items.line(k, it.aff[k]), 22, Pen.PAPER, "body"))
	for i in it.sock:
		var h := Pen.hbox(8); if i < it.gems.size(): var g: String = it.gems[i]; var e := Items.gem_fx(g, Items.gem_kind(it)); h.add_child(Pen.pic("gems", 22, Color(Items.GEMS[g.get_slice(":", 0)].col))); h.add_child(Pen.text("%s: %s" % [Items.gem_name(g), Items.line(e[0], e[1])], 21, Color(Items.GEMS[g.get_slice(":", 0)].col).lerp(Pen.PAPER, 0.4)))
		else: h.add_child(Pen.pic("gems", 22, Pen.FAINT)); h.add_child(Pen.text("Empty socket", 21, Pen.FAINT, "it"))
		v.add_child(h)
	if it.has("uniq"): var u: Dictionary = Items.UNIQUE[it.uniq]; v.add_child(Pen.text(u.rule, 22, Pen.HI, "body", {wrap = true, w = w})); v.add_child(Pen.text(u.lore, 21, Pen.DIM, "it", {wrap = true, w = w}))
	if it.has("set"):
		var S: Dictionary = Items.SETS[it["set"]]; var c: int = Items.worn_set().get(it["set"], 0); v.add_child(Pen.text("%s  %d of 5" % [S.name, c], 22, Items.col(it), "sc")); for q in [[2, S.two[2]], [3, S.three[2]], [5, S.five]]: v.add_child(Pen.text("%d pieces: %s" % [q[0], q[1]], 20, Pen.GREEN if c >= q[0] else Pen.FAINT, "body", {wrap = true, w = w}))
	v.add_child(Pen.text("Worth %d pennies" % Items.worth(it), 19, Pen.FAINT, "body")); return v

static func _big(n: String, l: String, diff: float, on: bool) -> Control:
	var h := Pen.hbox(10); h.add_child(Pen.text(n, 44, Pen.PAPER, "num")); var t := Pen.text(l, 23, Pen.DIM, "sc"); t.size_flags_vertical = Control.SIZE_SHRINK_END; h.add_child(t); if on and absf(diff) >= 0.5: var q := Pen.text("%s%d" % ["+" if diff > 0 else "", roundi(diff)], 25, Pen.GREEN if diff > 0 else Pen.RED, "num"); q.size_flags_vertical = Control.SIZE_SHRINK_END; h.add_child(q)
	return h

## Painted picture of a piece of gear if there is one, or its sign.
static func look(it: Dictionary) -> Texture2D:
	var B: Array = Items.BASE[it.base]; for n in [it.get("uniq", ""), it.base]: var p := "res://assets/ui/gear/%s.png" % n; if n != "" and ResourceLoader.exists(p): return load(p)
	return null
static func sign_of(it: Dictionary) -> String: return "ring_w" if it.fam == "ring" else it.fam if it.fam != "" else it.slot

## A square tile holding one thing.
class Tile extends Button:
	var seal: Pen.Seal
	var it = null
	var n := 0
	var up := false
	var ring_ := 0.0
	func _init(ico: String, tint: Color, size_ := 92.0, tex: Texture2D = null) -> void:
		custom_minimum_size = Vector2(size_, size_); focus_mode = FOCUS_ALL; mouse_default_cursor_shape = CURSOR_POINTING_HAND; seal = Pen.Seal.new(ico, size_, {square = true, tint = tint, rim = tint.lerp(Pen.GOLD, 0.25), tex = null, zoom = 0.62}); add_child(seal); Pen.full(seal); if tex: seal.put("has_icon", 0.0); var t := TextureRect.new(); t.texture = tex; t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; t.mouse_filter = MOUSE_FILTER_IGNORE; add_child(t); Pen.full(t); t.offset_left = size_ * 0.1; t.offset_top = size_ * 0.1; t.offset_right = -size_ * 0.1; t.offset_bottom = -size_ * 0.1
		mouse_entered.connect(func(): if not Keys.pad: grab_focus()); focus_entered.connect(func(): Snd.ui("hover", -10.0)); var o := Control.new(); o.mouse_filter = MOUSE_FILTER_IGNORE; add_child(o); Pen.full(o); o.draw.connect(func(): _top(o)); set_meta("o", o)
	func _process(dt: float) -> void: var w := 1.0 if has_focus() else 0.0; if absf(ring_ - w) > 0.01: ring_ = lerpf(ring_, w, 1.0 - exp(-dt * 16.0)); seal.put("sel", ring_)
	func _top(o: Control) -> void:
		var f := Pen.font("num"); var S := size
		if n > 0: var t := str(n); var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x; o.draw_string_outline(f, Vector2(S.x - w - 10, S.y - 10), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, 6, Color(0, 0, 0, 0.8)); o.draw_string(f, Vector2(S.x - w - 10, S.y - 10), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Pen.PAPER)
		if it: o.draw_string_outline(f, Vector2(10, S.y - 10), str(it.lvl), HORIZONTAL_ALIGNMENT_LEFT, -1, 18, 5, Color(0, 0, 0, 0.8)); o.draw_string(f, Vector2(10, S.y - 10), str(it.lvl), HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Pen.DIM)
		if up: o.draw_colored_polygon(PackedVector2Array([Vector2(S.x - 24, 24), Vector2(S.x - 17, 13), Vector2(S.x - 10, 24)]), Pen.GREEN)
		if it and it.get("isnew", false): o.draw_circle(Vector2(16, 17), 4.5, Pen.HI)
		if it: for i in it.sock: var c := Color(Items.GEMS[it.gems[i].get_slice(":", 0)].col) if i < it.gems.size() else Color(0.1, 0.08, 0.06); o.draw_circle(Vector2(S.x - 14 - i * 13, S.y - 34 if n > 0 else S.y - 15), 5.0, Pen.GOLD); o.draw_circle(Vector2(S.x - 14 - i * 13, S.y - 34 if n > 0 else S.y - 15), 3.6, c)

## A small lit stage for looking at a figure.
class Stage3 extends SubViewportContainer:
	var vp: SubViewport
	var body: Body
	var spin := 0.35
	var cam: Camera3D
	var root: Node3D
	var tall := 1.85
	func _init(w: int, h: int) -> void:
		custom_minimum_size = Vector2(w, h); size = custom_minimum_size; stretch = false; vp = SubViewport.new(); vp.size = Vector2i(w, h); vp.own_world_3d = true; vp.transparent_bg = true; vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(vp); root = Node3D.new(); vp.add_child(root); var we := WorldEnvironment.new(); var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(0, 0, 0, 0); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color("8a7a6a"); e.ambient_light_energy = 0.55; e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_exposure = 1.15; we.environment = e; vp.add_child(we)
		for q in [[Vector3(-35, 40, 0), Color("ffd9a8"), 2.1], [Vector3(-12, 205, 0), Color("ff9a4a"), 2.6], [Vector3(-20, -70, 0), Color("7a9ad8"), 0.8]]: var l := DirectionalLight3D.new(); l.rotation_degrees = q[0]; l.light_color = q[1]; l.light_energy = q[2]; l.shadow_enabled = q[2] > 2.0; vp.add_child(l)
		cam = Camera3D.new(); cam.fov = 26.0; vp.add_child(cam); cam.position = Vector3(0, 1.0, 4.9); gui_input.connect(func(ev: InputEvent): if ev is InputEventMouseMotion and ev.button_mask & 1: spin += ev.relative.x * 0.01)
	func frame(h: float, wide := 1.0) -> void: tall = h; cam.position = Vector3(0, h * 0.53, h * 2.45 * wide); cam.look_at_from_position(cam.position, Vector3(0, h * 0.52, 0)); cam.near = 0.05; cam.far = 80.0
	func hold(b: Body) -> void:
		if body: body.queue_free()
		body = b; root.add_child(b)
	func _process(dt: float) -> void: root.rotation.y = lerp_angle(root.rotation.y, spin, 1.0 - exp(-dt * 8.0))
