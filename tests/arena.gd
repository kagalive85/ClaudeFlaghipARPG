extends Node3D
## A flat yard for watching fights. Args after --: out dir, seconds, then foe specs "id,x,z,lvl[,elite]"; options --play script  --cam yaw,pitch,zoom --shots t1,t2,... --main weapon --off weapon --mood m
## play script: "0.5 attack1; 0.9 attack1; 2.0 ab1; 3 hold guard 0.5; 4 move 0 -1 1.0"
var war := false
var world := Node3D.new()
var t := 0.0
var acts := []
var shots := []
var out := ""
var life := 6.0
var ai := false
var log_ := []
var busy_ := false

func slow(s: float, secs: float) -> void:
	Engine.time_scale = s; get_tree().create_timer(secs, true, false, true).timeout.connect(func(): Engine.time_scale = 1.0)
func boss_phase(f: Foe, n: int, _p: Dictionary) -> void: print("%.2f phase %d of %s" % [t, n, f.kind_id])
func felled(f: Foe, h: Dictionary) -> void: print("%.2f felled %s by %s" % [t, f.kind_id, h.get("kind")])
func fallen() -> void: print("%.2f hero fell" % t); get_tree().create_timer(2.0).timeout.connect(func(): if G.hero.dead: G.hero.revive(1.0))
func rescued() -> void: G.hero.revive(0.4)
func gravesight() -> void: pass

func _ready() -> void:
	load("res://tests/soft.gd").apply(get_viewport()); G.main = self; G.fresh(); G.load_opt(); G.opt.fps = 0
	var a := OS.get_cmdline_user_args(); out = a[0]; life = float(a[1]); var o := {"main": "sword_iron", "off": "bow_iron", "cam": "180,-0.2,5", "mood": "golden", "lvl": "5"}; var foes := []; var i := 2
	while i < a.size():
		if a[i] == "--ai": ai = true; i += 1
		elif a[i].begins_with("--"): o[a[i].substr(2)] = a[i + 1]; i += 2
		else: foes.append(a[i]); i += 1
	G.s.lvl = int(o.lvl); G.s.scythe = true; G.s.ranks = {}; for k in Skills.AB: G.s.ranks[k] = int(o.get("rank", "1"))
	for q in ["main", "off"]: for b in Items.BASE: if Items.BASE[b][3] == o[q] and Items.BASE[b][0] in Items.FAM: G.s.worn[q] = Items.roll(G.s.lvl, {base = b, rarity = "rare"})
	for p in ["head", "chest", "hands", "legs", "feet"]: for b in Items.BASE: if Items.BASE[b][3] == "gravedigger" and Items.BASE[b][0] == p: G.s.worn[p] = Items.roll(G.s.lvl, {base = b})
	if o.has("slots"): G.s.slots = Array(o.slots.split(","))
	add_child(world); Vfx.root = Node3D.new(); world.add_child(Vfx.root); Vfx.root.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var fl := StaticBody3D.new(); fl.collision_layer = 1 | 64; var c := CollisionShape3D.new(); var w := WorldBoundaryShape3D.new(); c.shape = w; fl.add_child(c); var m := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(120, 120); m.mesh = pm; m.material_override = Kit.solid("stone:9a8468"); fl.add_child(m); world.add_child(fl)
	var at := Atmos.new(); add_child(at); G.atmos = at; at.mood(o.mood); Snd.setup(self)
	for k in 14: var r := Kit.spawn("nature/Rock_Medium_%d" % (1 + k % 3)); world.add_child(r); var an := k * TAU / 14.0; r.position = Vector3(sin(an) * 17, 0, cos(an) * 17); r.scale = Vector3.ONE * 1.6
	var h := Hero.new(); world.add_child(h); G.hero = h; h.build(); h.global_position = Vector3(0, 0.05, 0); at.follow = h
	var q2: PackedStringArray = o.cam.split(","); var cam := Cam.new(); world.add_child(cam); cam.hero = h; G.cam = cam; cam.make_current(); cam.zoom = float(q2[2]); cam.snap(); cam.yaw = deg_to_rad(float(q2[0])); cam.pitch = float(q2[1])
	if o.has("wren"): var wr := Wren.new(); world.add_child(wr); wr.build(); G.wren = wr; wr.global_position = Vector3(-2, 0.05, -2)
	for f in foes: var s: PackedStringArray = f.split(","); Foe.spawn(s[0], Vector3(float(s[1]), 0.05, float(s[2])), int(s[3]) if s.size() > 3 else 3, {elite = s.size() > 4 and s[4] == "elite", awake = true, zone = "a", yaw = PI, arena = true, hidden = false})
	if o.has("play"): for p in o.play.split(";"): var e: PackedStringArray = p.strip_edges().split(" ", false); if e.size() > 1: acts.append(Array(e))
	if o.has("shots"): for p in o.shots.split(","): shots.append(float(p))
	h.landed_hit.connect(func(tt, hh): log_.append("%.2f %s %d%s" % [t, tt.kind_id if tt is Foe else tt.title, int(hh.dmg), "!" if hh.crit else ""])); G.bus.hurt.connect(func(_w, hh): print("%.2f hero hurt %.0f by %s, hp %.0f" % [t, hh.dmg, hh.src.kind_id if hh.src is Foe else "?", h.hp]))
	Engine.max_fps = 0; Keys.on = true

func _process(dt: float) -> void: Snd.tick(dt); Keys.tick(dt)

func _physics_process(dt: float) -> void:
	t += dt; RenderingServer.render_loop_enabled = busy_ or (shots.size() > 0 and t > shots[0] - 0.30)   # draw only just before each picture
	for e in acts.duplicate():
		if t < float(e[0]): continue
		acts.erase(e)
		match e[1]:
			"hold": Keys.fake(e[2]); Keys.forced[e[2]] = true; var k: String = e[2]; get_tree().create_timer(float(e[3])).timeout.connect(func(): Keys.forced.erase(k))
			"move": Keys.stick = Vector2(float(e[2]), float(e[3])); get_tree().create_timer(float(e[4])).timeout.connect(func(): Keys.stick = Vector2.ZERO)
			"toll": G.hero.toll = 100.0
			"rite": for f in Foe.list: if f.alive(): G.hero.final_rite(f); break
			_: Keys.fake(e[1])
	if ai and not G.hero.dead: _bot(dt)
	if shots.size() and t >= shots[0] and not busy_:
		var s: float = shots.pop_front(); busy_ = true; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/a_%05.2f.png" % [out, s]); print("shot %.2f" % s); busy_ = false
	if t > life: print("hits: ", log_.size(), " ", " ".join(log_.slice(0, 40))); for f in Foe.list: print(f.kind_id, " hp %.0f/%.0f st %s poise %.0f at %s" % [f.hp, f.max_hp, f.st, f.poise, f.global_position])
	if t > life: print("hero hp %.0f/%.0f st %s toll %.0f" % [G.hero.hp, G.hero.max_hp, G.hero.st, G.hero.toll]); print("missing sounds: ", " ".join(Snd.lost.keys())); get_tree().quit()

var bt := 0.0
func _bot(dt: float) -> void:
	bt -= dt; var h: Hero = G.hero; var e: Actor = null; var bs := INF
	for f in Foe.list: if f.alive() and f.st != "hidden" and h.dist(f) < bs: bs = h.dist(f); e = f
	if e == null: Keys.stick = Vector2.ZERO; return
	var d := h.flat_to(e.global_position); var l := Basis(Vector3.UP, -G.cam.yaw) * d.normalized(); Keys.stick = Vector2(l.x, l.z) if d.length() > 2.0 + e.radius else Vector2.ZERO
	for f in Foe.list: if f.st == "atk" and f.alive() and f.mv.has("hs") and f.mv.t < f.mv.hs and f.mv.t > f.mv.hs - 0.16 and h.dist(f) < 5.0 and randf() < 0.25: Keys.fake("dodge"); return
	if bt <= 0.0: bt = 0.22; if d.length() < 3.4 + e.radius: Keys.fake("attack1" if randf() < 0.7 else "attack2")
	if bt <= 0.0 or randf() < 0.004: Keys.fake("ab%d" % randi_range(1, 4))
	if h.toll >= 100.0: Keys.fake("reap")
