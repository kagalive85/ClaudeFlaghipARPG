extends Node
## The first thing that runs. The finished game keeps its content in several packs in the "content" folder beside the
## program, so that no single file is too large to download with git. They are opened here, then the game proper begins.
func _ready() -> void:
	var dir := OS.get_executable_path().get_base_dir().path_join("content"); var want: Array = []
	if FileAccess.file_exists("res://data/packs.json"): want = JSON.parse_string(FileAccess.get_file_as_string("res://data/packs.json"))
	var lost: Array = []
	for f in want:
		if not ProjectSettings.load_resource_pack(dir.path_join(f), false): lost.append(f)
	if not lost.is_empty(): sorry(dir, lost); return
	get_tree().change_scene_to_file.call_deferred("res://src/main.tscn")

func sorry(dir: String, lost: Array) -> void:
	var l := Label.new(); add_child(l); l.set_anchors_preset(Control.PRESET_FULL_RECT); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.add_theme_font_size_override("font_size", 28)
	l.text = "The Long Autumn cannot find all of its files.\n\nMissing: %s\n\nThey belong in this folder:\n%s\n\nPlease copy the whole game folder again, or start \"Play The Long Autumn.bat\" again.\n\nPress Escape to close." % [", ".join(lost), dir]
	push_error("missing packs: %s" % [lost])
func _unhandled_key_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and e.keycode == KEY_ESCAPE: get_tree().quit(1)
