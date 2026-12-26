extends SceneTree
## The automatic picture size, fed with made-up cards: it must settle, never swing to and fro, and find its way back.
func _init() -> void:
	var bad := 0
	for card in [["RTX 3060 Ti as hoped", 24.0], ["a little slower", 33.0], ["half as fast", 48.0], ["an old card", 90.0], ["twice as fast", 12.0]]:
		var i := 0; var low := 0; var good := 0; var turns := 0; var last := 0; var trail := []; var worst := 0.0
		for n in 200:
			var heavy := 1.35 if n > 60 and n < 90 else 1.0; var ms: float = card[1] * heavy * (0.25 + 0.75 * pow(Main.SIZES[i], 2.0)) * pow(0.68, low); var was := i + low * 10
			var r := Main.step_size(ms, i, low, good, 3); i = r[0]; low = r[1]; good = r[2]
			var now := i + low * 10; if now != was: var d := signi(now - was); if d != last and last != 0: turns += 1
			if now != was: last = signi(now - was); trail.append("%d/%d" % [low, i])
			if n > 150: worst = maxf(worst, ms)
		var ok := worst < 29.6 and turns <= 3; bad += 0 if ok else 1; print("  %s: %s, ends at level -%d size %d, %.1f ms, %d changes of mind  %s" % [card[0], "ok" if ok else "BAD", low, int(Main.SIZES[i] * 100.0), worst, turns, " ".join(trail)])
	print("GOVERN %s" % ("OK" if bad == 0 else "BAD")); quit()
