extends SceneTree
func _init() -> void: go.call_deferred()
func go() -> void: var r := Region.new(); root.add_child(r); r.step_ms = 1e9; var t := Time.get_ticks_msec(); await r.build(OS.get_cmdline_user_args()[0]); print("total ", Time.get_ticks_msec() - t, " nodes ", get_node_count()); quit()
