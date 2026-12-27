class_name Keys
## Every control in one table: keyboard, mouse and pad, rebindable, with the names to show on screen.

const LIST := [
	["fwd", "Walk forward", KEY_W, "", "move"], ["back", "Walk back", KEY_S, "", "move"], ["left", "Walk left", KEY_A, "", "move"], ["right", "Walk right", KEY_D, "", "move"],
	["attack1", "Primary weapon", "m1", "x", "fight"], ["attack2", "Secondary weapon", "m2", "y", "fight"], ["dodge", "Dodge, hold to sprint", KEY_SHIFT, "b", "move"], ["jump", "Jump", KEY_SPACE, "a", "move"], ["guard", "Guard and parry", KEY_CTRL, "lb", "fight"],
	["ab1", "Ability 1", KEY_1, "rb+x", "fight"], ["ab2", "Ability 2", KEY_2, "rb+y", "fight"], ["ab3", "Ability 3", KEY_3, "rb+b", "fight"], ["ab4", "Ability 4", KEY_4, "rb+a", "fight"], ["reap", "Reaping Hour", KEY_R, "lt+rt", "fight"],
	["use", "Interact", KEY_E, "a", "world"], ["heal", "Healing draught", KEY_Q, "up", "world"], ["breath", "Breath draught", KEY_X, "down", "world"], ["sight", "Gravesight", KEY_V, "left", "world"], ["lantern", "Lantern", KEY_F, "right", "world"], ["lock", "Lock on", "m3", "r3", "fight"], ["swap", "Switch target", KEY_TAB, "", "fight"], ["walk", "Walk slowly", KEY_C, "", "move"],
	["bag", "Satchel", KEY_I, "view", "menu"], ["skills", "Paths and callings", KEY_K, "", "menu"], ["journal", "Journal", KEY_J, "", "menu"], ["map", "Map", KEY_M, "", "menu"], ["codex", "Codex", KEY_L, "", "menu"], ["pause", "Pause", KEY_ESCAPE, "start", "menu"], ["photo", "Photo mode", KEY_P, "", "menu"]]
const PADS := {"a": JOY_BUTTON_A, "b": JOY_BUTTON_B, "x": JOY_BUTTON_X, "y": JOY_BUTTON_Y, "lb": JOY_BUTTON_LEFT_SHOULDER, "rb": JOY_BUTTON_RIGHT_SHOULDER, "l3": JOY_BUTTON_LEFT_STICK, "r3": JOY_BUTTON_RIGHT_STICK, "up": JOY_BUTTON_DPAD_UP, "down": JOY_BUTTON_DPAD_DOWN, "left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT, "view": JOY_BUTTON_BACK, "start": JOY_BUTTON_START}
static var bind := {}      # action -> keyboard or mouse code
static var pad := false    # last device used
static var info := {}
static var press := {}     # action -> msec of the last press
static var held := {}
static var forced := {}    # the test player presses keys here
static var stick := Vector2.ZERO
static var look := Vector2.ZERO
static var wheel := 0
static var now := 0.0       # milliseconds of real play, advanced by tick()
static func tick(dt: float) -> void: now += dt * 1000.0 / maxf(Engine.time_scale, 0.01)
static var on := true      # false while menus or scenes own the input
static var dev := 0        # the controller in his hands
static var buzz := Vector2.ZERO    # when the last rumble ends (msec), and how strong it was

## The controller feels every shake of the camera: light blows in the small motor, heavy ones in the big one as well. A weak one never cuts a strong one short.
static func rumble(a: float) -> void:
	var k := minf(a * float(G.opt.get("rumble", 1.0)), 1.3); var t := float(Time.get_ticks_msec()); if not pad or k < 0.03 or (t < buzz.x and k < buzz.y): return
	var s := clampf(0.07 + k * 0.30, 0.07, 0.42); buzz = Vector2(t + s * 1000.0, k); Input.start_joy_vibration(dev, clampf(0.12 + k * 0.8, 0.0, 1.0), clampf((k - 0.18) * 1.2, 0.0, 1.0), s)

static func setup(saved := {}) -> void:
	for q in [["ui_accept", JOY_BUTTON_A], ["ui_cancel", JOY_BUTTON_B]]:
		# menus answer to the pad as well
		var e := InputEventJoypadButton.new(); e.button_index = q[1]; e.device = -1; if not InputMap.action_has_event(q[0], e): InputMap.action_add_event(q[0], e)
	for a in LIST: info[a[0]] = a; bind[a[0]] = saved.get(a[0], a[2])

## The controller is unplugged, or its battery is flat.
static func gone(d: int) -> bool:
	if d != dev or not pad: return false
	pad = false; stick = Vector2.ZERO; raw.clear(); clear(); return true

static func reset() -> void: for a in LIST: bind[a[0]] = a[2]

static func code(e: InputEvent):
	if e is InputEventMouseButton: return "m%d" % {MOUSE_BUTTON_LEFT: 1, MOUSE_BUTTON_RIGHT: 2, MOUSE_BUTTON_MIDDLE: 3, MOUSE_BUTTON_XBUTTON1: 4, MOUSE_BUTTON_XBUTTON2: 5}.get(e.button_index, 0)
	if e is InputEventKey: return e.physical_keycode if e.physical_keycode else e.keycode
	return null

static func feed(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		look += e.screen_relative if e.screen_relative != Vector2.ZERO else e.relative; if e.relative.length() > 2.0: pad = false
	elif e is InputEventMouseButton or e is InputEventKey:
		pad = false
		if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: wheel += 1 if e.button_index == MOUSE_BUTTON_WHEEL_UP else -1; return
		if e is InputEventKey and e.echo: return
		var c = code(e); for a in bind: if typeof(bind[a]) == typeof(c) and bind[a] == c: set_down(a, e.pressed)
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_XBUTTON1: set_down("guard", e.pressed)
	elif e is InputEventJoypadButton: pad = true; dev = e.device; _pad(e.button_index, e.pressed)
	elif e is InputEventJoypadMotion:
		if absf(e.axis_value) > 0.25: pad = true; dev = e.device
		match e.axis:
			JOY_AXIS_LEFT_X: stick.x = e.axis_value
			JOY_AXIS_LEFT_Y: stick.y = e.axis_value
			JOY_AXIS_TRIGGER_LEFT: _trig("lt", e.axis_value > 0.5)
			JOY_AXIS_TRIGGER_RIGHT: _trig("rt", e.axis_value > 0.5)

static var raw := {}
static func _trig(t: String, d: bool) -> void:
	if raw.get(t, false) == d: return
	raw[t] = d; if raw.get("lt", false) and raw.get("rt", false): set_down("reap", true)
	else: set_down("reap", false)

static func _pad(b: int, d: bool) -> void:
	var n := ""; for k in PADS: if PADS[k] == b: n = k
	raw[n] = d
	for a in LIST:
		var p: String = a[3]; if p == "": continue
		if p == n and not (raw.get("rb", false) and n in ["a", "b", "x", "y"] and d): set_down(a[0], d)
		elif p == "rb+" + n: set_down(a[0], d and raw.get("rb", false))

static func set_down(a: String, d: bool) -> void:
	if d and not held.get(a, false): press[a] = now
	held[a] = d

static func down(a: String) -> bool: return on and (held.get(a, false) or forced.get(a, false))

## True once per press, within a short memory so early taps still count.
static func tap(a: String, memory := 0.18) -> bool:
	if not on or not press.has(a): return false
	if now - press[a] <= memory * 1000.0: press.erase(a); return true
	return false

static func peek(a: String, memory := 0.18) -> bool: return on and press.has(a) and now - press[a] <= memory * 1000.0

static func fake(a: String) -> void: press[a] = now

static func clear() -> void: press.clear(); held.clear(); forced.clear(); look = Vector2.ZERO; wheel = 0

static func move() -> Vector2:
	if not on: return Vector2.ZERO
	var v := Vector2(float(down("right")) - float(down("left")), float(down("back")) - float(down("fwd")))
	if v == Vector2.ZERO and stick.length() > 0.2: v = stick.normalized() * clampf((stick.length() - 0.2) / 0.7, 0.0, 1.0)
	return v.limit_length(1.0)

## A quick push of the right stick to one side: -1, 1, or 0 when there was none.
static var flicked := false
static func flick() -> float:
	var x := Input.get_joy_axis(dev, JOY_AXIS_RIGHT_X); if absf(x) < 0.35: flicked = false; return 0.0
	if flicked or absf(x) < 0.75 or not on: return 0.0
	flicked = true; return signf(x)

## One stick or trigger of the controller, for menus and photo mode.
static func axis(a: int) -> float: var v := Input.get_joy_axis(dev, a); return v if absf(v) > 0.18 else 0.0
static func keys(a: int, b: int) -> float: return float(Input.is_physical_key_pressed(b)) - float(Input.is_physical_key_pressed(a))

static func aim(dt: float) -> Vector2:
	var r := look; look = Vector2.ZERO; var j := Vector2(Input.get_joy_axis(dev, JOY_AXIS_RIGHT_X), Input.get_joy_axis(dev, JOY_AXIS_RIGHT_Y)); if j.length() > 0.18: r += j * j.length() * 1500.0 * dt
	return r if on else Vector2.ZERO

const NAMES := {"m1": "Left Mouse", "m2": "Right Mouse", "m3": "Middle Mouse", "m4": "Mouse 4", "m5": "Mouse 5"}
## What to call things that have no button of their own on a controller: the book opens with View, photo mode is on the pause page.
const PADSAY := {"swap": "Right Stick", "skills": "View", "journal": "View", "map": "View", "codex": "View", "bag": "View", "photo": "Start", "pause": "Start", "up": "D-pad up", "heal": "D-pad up", "breath": "D-pad down", "sight": "D-pad left", "lantern": "D-pad right"}
static var said := {}   # what is printed on each key
static func label(a: String) -> String:
	if pad: return PADSAY[a] if PADSAY.has(a) else String(info[a][3]).to_upper() if info.has(a) and info[a][3] != "" else "-"
	var b = bind.get(a, 0); if b is String: return NAMES.get(b, b)
	if not said.has(b): said[b] = {KEY_CTRL: "Ctrl", KEY_SHIFT: "Shift", KEY_ESCAPE: "Esc", KEY_SPACE: "Space", KEY_TAB: "Tab"}.get(b, OS.get_keycode_string(DisplayServer.keyboard_get_keycode_from_physical(b) if DisplayServer.get_name() != "headless" else b))
	return said[b]
