extends Node
## Drops the hero into the great gorge in several ways and checks that he is always brought back. fall.tscn -- --test --bot
func _ready() -> void:
	Boot.read(); G.bot = true; var main: Node = load("res://src/main.tscn").instantiate(); add_child(main); await get_tree().process_frame
	G.fresh(); G.s.lvl = 20; for q in ["prologue", "first_funeral"]: G.s.quests[q] = 10 if q == "prologue" else 9
	await main.travel("waiting", "", {quiet = true}); var bad := 0
	for c in ([[200.0, -88.0, -1.0, "down the high wall"]] if Boot.args.has("trace") else [[60.0, -68.0, -1.0, "over the south edge"], [60.0, -124.0, 1.0, "over the north edge"], [200.0, -88.0, -1.0, "down the high wall"], [-300.0, -30.0, -1.0, "from the west"], [330.0, -120.0, -1.0, "from the east"], [120.0, -108.0, 0.0, "set down on the very bottom"]]):
		var h: Hero = G.hero; h.global_position = G.region.at(c[0], c[1]) + Vector3(0, 0.3, 0); var from := h.global_position; h.velocity = Vector3.ZERO; h.safe_at = G.region.at(-60.0, -44.0) + Vector3(0, 0.2, 0); h.safe_next = h.safe_at; h.go("move"); var low := 999.0; var ok := false; h.hp = h.max_hp
		for i in 900:
			await get_tree().physics_frame; if c[2] != 0.0 and h.is_on_floor() and h.global_position.y > 20.0: h.global_position += Vector3(0, 0, c[2] * 0.1)
			if Boot.args.has("trace") and i > 600 and i % 30 == 0: print("   ", h.st, " ", h.global_position, " floor ", h.is_on_floor(), " wall ", h.is_on_wall(), " v ", h.velocity, " wedged ", h.wedged, " st_t ", h.st_t)
			low = minf(low, h.global_position.y); if (low < from.y - 10.0 or h.global_position.distance_to(from) > 12.0) and h.global_position.distance_to(h.safe_at) < 1.5 and not main.falling: ok = true; break
		print("FALL %-28s %s (lowest %.1f, now at %.1f, health %.0f %%) %s on the floor %s at %s" % [c[3], "brought back" if ok else "LOST", low, h.global_position.y, 100.0 * h.hp / h.max_hp, h.st, h.is_on_floor(), h.global_position.round()]); if not ok: bad += 1
	print("FALLDONE %d bad" % bad); get_tree().quit()
