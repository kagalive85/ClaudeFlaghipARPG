class_name Hits
## The rules of a blow: how much, what it does to the one struck, and how it feels.

## Hero (and Wren) striking a foe. o: {mul, poise, push, launch, heavy, kind, path, tag, at, crit (force), status}
static func strike(src: Actor, t: Actor, o: Dictionary) -> Dictionary:
	var h := G.hero as Hero; var mine: bool = src == h; var kind: String = o.get("kind", "phys"); var path: String = o.get("path", "")
	var d: float = h.power() * o.get("mul", 1.0) * (1.0 if mine else 0.42); var cc: float = h.stat("crit") + o.get("cc", 0.0); var cd: float = 1.6 + h.stat("critdmg") / 100.0
	if path != "": d *= 1.0 + h.stat(path) / 100.0
	if kind != "phys": d *= 1.0 + 0.10 * Skills.rank("conduct") + (0.15 if Skills.calling("spellblade", 3) else 0.0)
	if t.mark_t > 0.0: d *= 1.15; cc += 15.0
	if t.has("shock"): d *= 1.2
	if t.has("frozen"): d *= 1.35 + 0.25 * Skills.rank("brittle"); cc += 100.0 if o.get("heavy", false) else 0.0
	if t.st in ["stagger", "down"]: d *= 1.25
	var twice := false; var crit: bool = o.get("crit", false) or randf() * 100.0 < cc; var back := src.dir().dot(t.dir()) > 0.45
	if mine:
		if h.sure_crit > 0: crit = true; d *= 1.0 + 0.25 * Skills.rank("patience")
		if h.riposte > 0.0: twice = h.uniq("lucans_oath"); crit = true; d *= 1.0 + 0.5 * Skills.rank("riposte"); h.riposte = 0.0
		if back: d *= 1.0 + 0.2 * Skills.rank("behind")
		if back and Skills.calling("nightjar", 2) and t is Foe and not t.awake and not t.boss: d = maxf(d, t.max_hp * 1.2); crit = true
		d *= 1.0 + 0.01 * Skills.rank("momentum") * mini(h.combo_n, 20); if h.set_five("noon") and h.combo_n % 10 == 9: Hazards.burst(t.global_position, 3.0, 1.2, "sun", h)
		if h.uniq("first_nail") and h.hp < h.max_hp / 3.0: d *= 1.4
		d *= 1.0 + 0.01 * h.honed
	if crit: d *= cd
	if Arena.now: d *= Arena.has("dmg", 1.0) * (Arena.has("ab", 1.0) if not o.get("weapon", false) else 1.0) * (0.0 if Arena.has("near") and t.dist(h) > Arena.has("near") else 1.0)
	d *= randf_range(0.94, 1.06); var stat := {}
	if o.has("status"): stat = o.status.duplicate()
	if mine and o.get("weapon", false):
		for e in [["fire", "burn"], ["ice", "chill"], ["storm", "shock"], ["rot", "rot"]]:
			var v: float = h.stat(e[0]); if v > 0.0: d += v * minf(1.0, o.get("mul", 1.0)); stat[e[1]] = maxf(stat.get(e[1], 0.0), v * (0.6 if e[0] in ["fire", "rot"] else 0.0) + (18.0 if e[0] == "ice" else 0.0) + (1.0 if e[0] == "storm" else 0.0))
		if randf() * 100.0 < h.stat("bleed") or (o.get("heavy", false) and Skills.calling("reaver", 2)) or o.get("bleeds", false): stat["bleed"] = maxf(stat.get("bleed", 0.0), h.power() * 0.10 * (1.0 + 0.25 * Skills.rank("open")))
		if h.uniq("apology") and t.has("bleed"): stat["rot"] = maxf(stat.get("rot", 0.0), h.power() * 0.12)
		if h.has_buff("ember"): stat["burn"] = maxf(stat.get("burn", 0.0), h.power() * 0.2)
		if Skills.calling("spellblade") and h.last_el != "": stat[{"fire": "burn", "ice": "chill", "storm": "shock", "rot": "rot"}[h.last_el]] = {"fire": h.power() * 0.2, "ice": 14.0, "storm": 1.0, "rot": h.power() * 0.15}[h.last_el]
	var hit := {src = src, dmg = d, kind = kind, poise = o.get("poise", 10.0) * (1.0 + h.stat("poise") / 100.0 + 0.15 * Skills.rank("poise")) * (1.4 if back else 1.0), push = o.get("push", src.dir() * 2.0), launch = o.get("launch", 0.0), crit = crit, heavy = o.get("heavy", false), at = o.get("at", t.chest()), status = stat, tag = o.get("tag", ""), back = back}
	t.take(hit)
	if mine: h.landed(t, hit, o)
	if twice: Hazards.later(0.13, func(): if is_instance_valid(t) and t.alive(): Vfx.puff("bigstar", t.chest(), "gold", {k = 0.9}); Snd.at("crit", t.chest(), -2.0); t.take(hit.duplicate()))
	return hit

## A foe's blow against whoever it can reach.
static func foe_hit(src: Actor, t: Actor, o: Dictionary) -> void:
	var d: float = o.get("dmg", 10.0) * randf_range(0.93, 1.07)
	if src and src.has("rot"): d *= 0.75
	if src is Foe and t is Foe and src.war: d *= 0.10      # a battle that has gone on for three hundred and eleven years
	t.take({src = src, dmg = d, kind = o.get("kind", "phys"), poise = o.get("poise", 20.0), push = o.get("push", src.dir() * 4.0 if src else Vector3.ZERO), launch = o.get("launch", 0.0), crit = false, heavy = o.get("heavy", false), at = o.get("at", t.chest()), status = o.get("status", {}), tag = o.get("tag", ""), red = o.get("red", false), shot = o.get("shot", false)})
