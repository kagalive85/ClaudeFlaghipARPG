extends Node
## Travels through every place several times and watches what stays behind. leak.tscn -- --test --bot [--rounds 2]
func _ready() -> void:
	Boot.read(); G.bot = true; var main: Node = load("res://src/main.tscn").instantiate(); add_child(main); await get_tree().process_frame
	G.fresh(); G.s.lvl = 20; for q in ["prologue", "first_funeral"]: G.s.quests[q] = 10 if q == "prologue" else 9
	var L := ["amberwold", "hollow_oak", "waiting", "gallery", "overbloom", "cradle", "glassnoon", "mirrors", "evergold", "throne", "barrow", "stillwater"]
	for r in int(Boot.args.get("rounds", 2)):
		for p in L:
			var t0 := Time.get_ticks_msec(); await main.travel(p, "", {quiet = true}); for i in 20: await get_tree().process_frame
			print("LEAK round %d %-10s mem %4d MB  objects %6d  nodes %5d  orphans %4d  resources %5d  %4.1f s" % [r + 1, p, OS.get_static_memory_usage() / 1048576, Performance.get_monitor(Performance.OBJECT_COUNT), Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT), Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT), (Time.get_ticks_msec() - t0) / 1000.0])
	print("LEAKDONE"); get_tree().quit()
