extends SceneTree
## Writes the licence of the engine and of everything inside it. Usage: godot --headless --path . --script tools/build/licences.gd -- OUT.txt
func _init() -> void:
	var f := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE); f.store_string("The Long Autumn uses Godot Engine.\r\n\r\n" + Engine.get_license_text().replace("\r", "").replace("\n", "\r\n") + "\r\n\r\nThird-party parts of the engine\r\n===============================\r\n\r\n")
	for c in Engine.get_copyright_info():
		f.store_string(c.name + "\r\n")
		for p in c.parts: f.store_string("    " + "; ".join(p.copyright) + "\r\n    Licence: " + p.license + "\r\n")
		f.store_string("\r\n")
	var L := Engine.get_license_info(); for k in L: f.store_string("---- " + k + "\r\n\r\n" + String(L[k]).replace("\r", "").replace("\n", "\r\n") + "\r\n\r\n")
	f.close(); quit()
