class_name Boot
## Command line switches used by the tests: --test, --bot, --bench.
static var args := {}
static func read() -> void:
	var a := OS.get_cmdline_user_args(); var i := 0
	while i < a.size():
		if a[i].begins_with("--"): var v := true if i + 1 >= a.size() or a[i + 1].begins_with("--") else a[i + 1]; args[a[i].substr(2)] = v; i += 1 if v is bool else 2
		else: i += 1
