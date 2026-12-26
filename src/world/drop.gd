class_name Drop
extends Node3D
## Something a fallen foe leaves behind. It lies there glowing until the hero comes near, then flies to hand.

var got: Callable
var v := Vector3.ZERO
var t := 0.0
var floor_y := 0.0
var spin: Node3D

static func make(p: Vector3, col: Color, beam: bool, big: float, f: Callable) -> void:
	if Vfx.root == null: return
	var d := Drop.new(); d.got = f; Vfx.root.add_child(d); d.global_position = p + Vector3(0, 0.9, 0); d.v = Vector3(randf_range(-2.4, 2.4), randf_range(3.6, 5.0), randf_range(-2.4, 2.4)); d.floor_y = p.y
	var s := Sprite3D.new(); s.texture = Fx.sprite("dot"); s.billboard = BaseMaterial3D.BILLBOARD_ENABLED; s.modulate = col; s.pixel_size = 0.0045 * big; s.shaded = false; s.transparent = true; s.no_depth_test = false; var m := Fx.pmat("dot", "add"); m = m.duplicate(); m.albedo_color = col * 1.5; s.material_override = m; d.add_child(s); d.spin = s
	var pt := Fx.parts({tex = "dot", n = 10, life = 1.2, size = [0.03, 0.07], cols = [col.lightened(0.5), Color(col.r, col.g, col.b, 0.0)], vel = [0.2, 0.7], mode = "add", box = Vector3(0.15, 0.05, 0.15)}); if pt: d.add_child(pt)
	if beam: var b := Vfx.strip(p, p + Vector3(0, 5.5, 0), 0.22, col, 600.0, 0.0, true); if b: d.set_meta("beam", b); Snd.ui("loot_rare", -4.0)
	if beam: var l := OmniLight3D.new(); l.light_color = col; l.light_energy = 1.6; l.omni_range = 4.0; d.add_child(l)

static func item(p: Vector3, it: Dictionary) -> void: make(p, Items.col(it), it.rarity in ["rare", "storied", "regalia"], 1.5, func(): G.main.give_item(it))
static func pennies(p: Vector3, n: int) -> void: if n > 0: make(p, Color("ffcf5a"), false, 0.8, func(): G.main.give_pennies(n); Snd.ui("coin", -8.0))
static func gem(p: Vector3, g: String) -> void: make(p, Color(Items.GEMS[g.get_slice(":", 0)].col), false, 1.2, func(): G.main.give_gem(g); Snd.ui("gem", -4.0))

func _process(dt: float) -> void:
	t += dt; if G.hero == null or not is_instance_valid(G.hero): return
	var h: Vector3 = G.hero.chest(); var to := h - global_position
	if t > 0.75 and to.length() < 4.2 and not G.hero.dead: v = v.lerp(to.normalized() * 13.0, 1.0 - exp(-dt * 9.0)); global_position += v * dt; if to.length() < 0.75: got.call(); Vfx.puff("spark", global_position, "gold", {k = 0.5}); if has_meta("beam") and is_instance_valid(get_meta("beam")): get_meta("beam").queue_free()
	if to.length() < 0.75 and t > 0.75: queue_free(); return
	if t <= 0.75 or to.length() >= 4.2:
		v.y -= 14.0 * dt; global_position += v * dt; var g := floor_y + 0.35 + sin(t * 2.4) * 0.07
		if global_position.y < g: global_position.y = g; v = Vector3.ZERO
