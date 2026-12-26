extends Node
## The small animals: do they live where they should, run and fly when somebody comes, land where they meant to, and go with the seasons?
var main: Main
var bad := []
var good := 0

func ok(c: bool, what: String) -> void:
	if c: good += 1; print("  ok    ", what)
	else: bad.append(what); print("  FAIL  ", what)
func wait(s: float) -> void: await get_tree().create_timer(s, false).timeout
func life() -> Critters: return G.region.get_node_or_null("Critters")
func stand(p: Vector3) -> void: G.hero.global_position = p + Vector3(0, 0.1, 0); G.hero.velocity = Vector3.ZERO; G.hero.reset_physics_interpolation(); G.cam.snap()

func _ready() -> void:
	G.bot = true; main = load("res://src/main.tscn").instantiate(); add_child(main); G.fresh("wayfarer"); main.start_kit(); G.s.lvl = 24
	for q in ["prologue", "first_funeral"]: G.s.quests[q] = 9
	await main.travel("amberwold", "way_harrowdene", {quiet = true}); G.hero.inv = 1e9; var L := life(); ok(L != null, "animals in the Amberwold"); if L == null: get_tree().quit(1); return
	var f: Dictionary = L.flocks[0]; stand(f.c + Vector3(9, 0, 0)); await wait(4.0)
	ok(f.placed, "the hens are out"); var out := 0; for b in f.birds: if Vector2(b.p.x - f.c.x, b.p.z - f.c.z).length() > f.r * 1.2: out += 1
	ok(out == 0, "every hen near its yard (%d strayed)" % out); var h: Critters.Bird = f.birds[1]; var a := h.p; stand(h.p + Vector3(0.6, 0, 0)); await wait(0.25); ok(h.st == "run", "a hen runs from the hero"); await wait(2.6); ok(h.p.distance_to(a) > 0.8, "and gets away (%.1f m)" % h.p.distance_to(a)); ok(h.st != "run", "and calms down again")
	var W := {}; for i in 900: await get_tree().process_frame; for b in f.birds: W[b.st] = W.get(b.st, 0) + 1
	print("        what hens do: ", W); ok(W.get("peck", 0) > 200 and W.get("walk", 0) > 100, "hens peck and walk"); out = 0; for b in f.birds: if absf(b.p.y - G.region.h(b.p.x, b.p.z)) > 0.1 or not is_finite(b.p.x): out += 1
	ok(out == 0, "all of them on the ground")
	var crows := 0; for b in L.perched: if b.k == "crow": crows += 1
	ok(crows > 20, "crows about: %d on %d perches" % [crows, L.seats.size()]); var c: Critters.Bird = null; for b in L.perched: if b.k == "crow" and Vector2(b.p.x - 82, b.p.z - 214).length() < 18.0: c = b; break
	ok(c != null, "a crow in the turnip field"); stand(c.p + Vector3(30, 0, 0)); await wait(1.0); ok(c.st != "fly", "it stays while nobody is near (%s)" % c.st); var was := c.p; stand(Vector3(c.p.x + 1.5, G.region.h(c.p.x + 1.5, c.p.z), c.p.z)); await wait(0.5); ok(c.st == "fly", "it flies up (%s)" % c.st)
	var top := 0.0; var t := 0.0; while c.st == "fly" and t < 25.0: await get_tree().process_frame; t += get_process_delta_time(); top = maxf(top, c.p.y - was.y)
	ok(c.st == "sit" and c.seat >= 0 and c.p.distance_to(L.seats[c.seat].p) < 0.05, "and lands on a perch %.0f m away after %.1f s, highest %.1f m" % [c.p.distance_to(was), t, top]); var twice := {}; var clash := 0; for b in L.perched: if b.seat >= 0: if twice.has(b.seat): clash += 1; twice[b.seat] = 1
	ok(clash == 0, "no two crows on one perch"); ok(L.skein.size() == 17, "the geese are still trying to leave"); ok(L.has_node("butterfly") or L.find_children("butterfly*", "", true, false).size() > 0, "butterflies in the gardens")
	print("        geese at height %.0f" % (L.skein[0].p.y - G.region.h(L.skein[0].p.x, L.skein[0].p.z)))
	# after the first snow
	G.s.hours = ["hern"]; G.set_flag("hollis_grave"); await main.travel("amberwold", "hollis_grave", {quiet = true}); G.hero.inv = 1e9; L = life(); await wait(5.0); ok(L.leaving and L.skein.size() == 17 and G.flag("geese_gone"), "the geese set off, once"); var z0: float = L.skein[0].p.z; await wait(3.0); ok(L.skein[0].p.z > z0 + 30.0, "southwards, %.0f m up" % (L.skein[0].p.y - G.hero.global_position.y)); await main.travel("amberwold", "hollis_grave", {quiet = true}); G.hero.inv = 1e9; L = life(); await wait(1.0); ok(L.skein.is_empty(), "and are gone for good"); ok(L.find_children("butterfly*", "", true, false).is_empty(), "no butterflies in the snow"); var w: Critters.Bird = null; for b in L.perched: if b.k == "wren": w = b
	ok(w != null, "the wren stays"); if w: ok(L.seats[w.home].p.distance_to(main.stage_mark("hollis_grave").origin) < 2.6, "on Hollis's own stone"); stand(Vector3(w.p.x + 0.8, G.region.h(w.p.x + 0.8, w.p.z), w.p.z)); await wait(4.0); ok(w.st != "fly" and w.st != "gone", "it hops to another stone (%s)" % w.st)
	for r in ["waiting", "glassnoon", "overbloom", "evergold", "stillwater"]:
		G.s.hours = ["hern", "maelis"]; await main.travel(r, "", {quiet = true}); L = life(); await wait(0.6); var n := {}
		if L: for k in L.get_children(): if k is MultiMeshInstance3D: n[String(k.name).rstrip("0123456789@_")] = n.get(String(k.name).rstrip("0123456789@_"), 0) + k.multimesh.instance_count
		print("        ", r, ": ", n if L else "none"); ok((L == null) == (r == "stillwater"), "life in %s" % r)
	print("LIFE %s  %d ok, %d failed %s" % ["OK" if bad.is_empty() else "BAD", good, bad.size(), bad]); get_tree().quit(0 if bad.is_empty() else 1)
