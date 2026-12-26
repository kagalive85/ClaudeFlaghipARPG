extends Node
## What a crowd of clothed people costs the processor each frame. crowd.tscn -- [--n 12] [--who ysmere]
func _ready() -> void:
	Boot.read(); var cam := Camera3D.new(); add_child(cam); cam.position = Vector3(0, 2, 8); cam.make_current(); var n := int(Boot.args.get("n", 12)); var B: Array[Body] = []
	for i in n:
		var b := Body.create(str(Boot.args.get("who", "courtier_f"))); add_child(b); b.position = Vector3((i % 6) * 1.4 - 3.5, 0, -int(i / 6.0) * 2.0); b.play("walk", {fade = 0.1}); B.append(b)
	for i in 30: await get_tree().process_frame
	for mode in ["all of it", "without the leg rule", "without springs either"]:
		if mode == "without the leg rule": for b in B: var h := b.find_child("Hem", true, false); if h: h.active = false
		if mode == "without springs either": for b in B: for s in b.find_children("*", "SpringBoneSimulator3D", true, false): s.active = false
		for i in 20: await get_tree().process_frame
		await get_tree().create_timer(1.2).timeout; var sum := 0.0; for i in 4: await get_tree().create_timer(1.05).timeout; sum += Performance.get_monitor(Performance.TIME_PROCESS) * 250.0
		print("CROWD %d %s: %.2f ms a frame (%s)" % [n, Boot.args.get("who", "courtier_f"), sum, mode])
	get_tree().quit()
