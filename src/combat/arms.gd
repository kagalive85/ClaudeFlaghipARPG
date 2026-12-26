class_name Arms
## Weapon models, how each family swings, and where it rests when it is not in the hand.

const HUE := {"iron": ["fff0d8", "ffd9a0"], "gilded": ["ffe2a0", "ffb648"], "winter": ["e0f4ff", "7fc8ff"], "bloom": ["f4ffd8", "8fe06a"], "noon": ["fff8d8", "ffd24a"], "dusk": ["e8d8ff", "a86aff"]}
## chain: clips for each press. mul: damage of each. hold: the charged move. dash: after a dodge. reach in metres, arc is half the swing in radians.
const FAM := {
	"sword": {chain = ["sword_1", "sword_2", "sword_3", "sword_4"], mul = [1.0, 1.0, 1.15, 1.75], poise = [12, 12, 14, 30], hold = "sword_launch", hmul = 1.6, dash = "sword_dash", dmul = 1.35, reach = 1.75, arc = 1.25, tip = [0.25, 1.05], stop = 0.055, lift = 7.6},
	"great": {chain = ["great_1", "great_2", "great_3"], mul = [1.0, 1.05, 1.55], poise = [28, 28, 60], hold = "great_hold", hmul = 2.5, dash = "great_spin", dmul = 0.62, reach = 2.35, arc = 1.45, tip = [0.4, 1.5], stop = 0.09, lift = 0.0},
	"sickle": {chain = ["sickle_1", "sickle_2", "sickle_3", "sickle_4", "sickle_5"], mul = [0.9, 0.9, 1.0, 1.15, 1.9], poise = [7, 7, 8, 10, 24], hold = "sickle_hold", hmul = 0.75, dash = "sickle_4", dmul = 1.5, reach = 1.45, arc = 1.35, tip = [0.12, 0.62], stop = 0.035, lift = 0.0},
	"scythe": {chain = ["scythe_1", "scythe_2", "scythe_3"], mul = [2.6, 2.6, 4.2], poise = [45, 45, 90], hold = "scythe_3", hmul = 4.2, dash = "scythe_1", dmul = 2.8, reach = 3.1, arc = 1.9, tip = [0.7, 1.75], stop = 0.07, lift = 0.0},
	"bow": {chain = ["bow_1", "bow_2", "bow_3"], mul = [1.0, 1.0, 0.8], poise = [8, 8, 10], hold = "bow_draw", hmul = 2.6, dash = "bow_3", dmul = 0.85, reach = 26.0, arc = 0.6, tip = [0.0, 0.8], stop = 0.03, lift = 0.0},
	"staff": {chain = ["staff_1", "staff_2", "staff_3"], mul = [1.0, 1.0, 1.7], poise = [10, 10, 24], hold = "staff_hold", hmul = 2.3, dash = "staff_3", dmul = 1.7, reach = 16.0, arc = 0.7, tip = [0.5, 1.0], stop = 0.04, lift = 0.0},
	"ring": {chain = ["ring_1", "ring_2", "ring_3"], mul = [0.75, 0.75, 1.0], poise = [8, 8, 14], hold = "ring_hold", hmul = 0.55, dash = "ring_3", dmul = 1.1, reach = 14.0, arc = 0.7, tip = [0.0, 0.3], stop = 0.03, lift = 0.0}}
const MELEE := ["sword", "great", "sickle", "scythe"]

static func model(n: String) -> Node3D:
	if n == "" or not Kit.has("arms/" + n): return null
	var m := Kit.spawn("arms/" + n); for c in m.get_children(): if c is MeshInstance3D: c.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	return Kit.dry(m)

static func court(m: String) -> String: var c := m.get_slice("_", 1); return c if HUE.has(c) else "iron"
static func hue(m: String) -> Color: return Color(HUE[court(m)][1])

## Where a sheathed weapon hangs: bone, place (from that bone, metres), and how it is turned: lean (over the back), turn (about its own shaft), tilt (to the side), in degrees.
const REST := {"sword": ["pelvis", Vector3(0.265, 0.06, 0.13), Vector3(218, 0, -9)], "great": ["spine_03", Vector3(-0.15, 0.05, -0.175), Vector3(179, -90, -14)], "sickle": ["pelvis", Vector3(0.27, 0.03, 0.03), Vector3(196, 0, -11)], "bow": ["spine_03", Vector3(0.0, -0.06, -0.19), Vector3(-13, 90, -36)], "staff": ["spine_03", Vector3(0.0, -0.12, -0.195), Vector3(-17, 90, -33)], "ring": ["pelvis", Vector3(0.275, 0.03, -0.05), Vector3(188, 0, -13)]}
static func hang(n: Node3D, body: Body, fam: String, second := false, lean := 0.0) -> bool:
	if not REST.has(fam): n.visible = false; return false
	if n.get_parent(): n.get_parent().remove_child(n)
	var R: Array = REST[fam]; body.anchor(R[0]).add_child(n); var p: Vector3 = R[1]; var r: Vector3 = R[2] * PI / 180.0
	p *= body.size
	if second: p.x = -p.x; r.z = -r.z
	n.transform = Transform3D(body.skel.get_bone_global_rest(body.bones[R[0]]).basis.inverse(), Vector3.ZERO) * Transform3D(Basis(Vector3.RIGHT, r.x + deg_to_rad(lean)) * Basis(Vector3.BACK, r.z) * Basis(Vector3.UP, r.y), p); n.visible = true; return true
