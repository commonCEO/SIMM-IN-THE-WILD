## Replays one scenario from nups_scenarios.json with nups_rules.gd and
## records frames in the same shape as fixtures/browser_nups.mjs.
##
## Simm's movement is not part of the Nups module, so the replay takes Simm's
## end-of-frame position and aim from the browser track and runs everything
## else (keys, pad, menus, scenes, defeat, save and load, the meteor, the
## greeting, commands, following and nest work) through nups_rules.gd.
## Two checks keep that honest: on frames when no walking key is held and no
## defeat is running, Simm's position after the inputs must already equal the
## browser's (so cave, house and boat moves come from the module), and after
## every frame the module's Simm must equal the browser's to the bit (so the
## morning move after a defeat comes from the module too).
extends RefCounted

const Rules := preload("res://nups_rules.gd")
const Arena := preload("res://fixtures/arena.gd")
const HOUSE_EXIT := {"x": 1032, "y": 1018}  # houseExitPoint stand-in, ARENA.house_exit
const WALK_KEYS := ["KeyW", "KeyA", "KeyS", "KeyD", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"]


static func r9(v) -> float:
	return roundf(float(v) * 1e9) / 1e9


## One double from 16 hex digits: the low 32 bits, then the high 32 bits.
static func from_bits(s: String) -> float:
	var b := PackedByteArray()
	b.resize(8)
	b.encode_u32(0, ("0x" + s.substr(0, 8)).hex_to_int())
	b.encode_u32(4, ("0x" + s.substr(8, 8)).hex_to_int())
	return b.decode_double(0)


static func to_bits(v: float) -> String:
	var b := PackedByteArray()
	b.resize(8)
	b.encode_double(0, v)
	return "%08x%08x" % [b.decode_u32(0), b.decode_u32(4)]


## The browser track as one entry per frame: Simm, aim and Nups as bit strings
## ("" for no Nups), each carried forward from the row before.
static func expand_track(track: Array, frames: int) -> Array:
	var out := []
	var cur := ["", "", ""]
	var i := 0
	for f in frames:
		if i < track.size() and int(track[i][0]) == f:
			for k in 3:
				var v = track[i][k + 1]
				if v is String:
					cur[k] = v
			i += 1
		out.append(cur.duplicate())
	return out


## The recorder's setup() (browser_nups.mjs) for one scenario.
static func make_world(s: Dictionary, names: Dictionary, item_ids: Array) -> Dictionary:
	var terrain := Arena.new()
	var st := Rules.fresh_state(item_ids)
	var w := Rules.new_world(st, terrain, names, item_ids)
	st.player = {"x": float(s.player[0]), "y": float(s.player[1]), "face": 1, "walk": 0}
	st.meteorArrived = s.get("meteorArrived", true)
	st.shelterFound = true
	st.caveDiscovered = true
	st.tools = ["hand", "axe", "pickaxe", "torch"]
	for k in s.get("skills", {}):
		st.skills[k] = s.skills[k]
	if s.has("time"):
		st.time = s.time
	if s.has("day"):
		st.day = s.day
	if s.has("bagSlots"):
		st.bagSlots = s.bagSlots
	if s.has("effects"):
		st.effects = s.effects.duplicate()
	for k in s.get("inventory", {}):
		st.inventory[k] = int(s.inventory[k])
	if s.get("scene", "") == "cave":
		st.inCave = true
		st.caveKind = "forest"
	if s.has("alien") and s.get("friend", true) != false:
		st.alienFriend = true
		st.alienFollowing = s.alien.following
		var cave: bool = (s.alien.scene == "cave") if s.alien.has("scene") else s.get("scene", "") == "cave"
		st.alien = {"x": float(s.alien.x), "y": float(s.alien.y), "inCave": cave}
	for n in s.get("nests", []):
		st.buildings.append({"type": "nest", "x": n[0], "y": n[1]})
	for r in s.get("resources", []):
		w.resources.append({"type": r[0], "x": float(r[1]), "y": float(r[2]), "alive": true, "inCave": false})
	for d in s.get("drops", []):
		var drop: Dictionary = d.duplicate()
		drop.x = float(d.x)
		drop.y = float(d.y)
		drop.amount = int(d.amount)
		st.drops.append(drop)
	if s.has("tool"):
		w.tool = int(s.tool)
	w.aim = {"x": float(s.aim[0]), "y": float(s.aim[1])}
	w.started = true
	return w


static func snapshot(w: Dictionary, f: int, events: Array) -> Dictionary:
	var st: Dictionary = w.state
	var a = st.get("alien", null)
	var drops := []
	for d in st.drops:
		drops.append([d.id, d.amount, r9(d.x), r9(d.y), bool(d.inCave), d.caveKind, d.room, r9(d.expires)])
	return {"f": f, "alien": [r9(a.x), r9(a.y), bool(a.get("inCave", false))] if a != null else null,
		"friend": bool(st.get("alienFriend", false)), "following": st.get("alienFollowing", null),
		"work": r9(st.get("alienWork", 0)), "meteor": bool(st.get("meteorArrived", false)),
		"fall": r9(w.meteor_fall.time) if w.meteor_fall != null else null,
		"star": st.inventory.star, "berries": st.inventory.berries, "drops": drops,
		"xp": st.xp, "level": st.level, "points": st.points, "paused": w.paused, "menu": w.menu_kind, "build": w.build_type,
		"dead": r9(w.death.time) if w.death != null else null, "day": st.day, "time": r9(st.time),
		"inCave": bool(st.get("inCave", false)), "caveKind": st.get("caveKind", null),
		"room": st.interior.id if st.get("interior", null) != null else null, "boat": st.get("boatId", null),
		"health": st.health,
		"target": [w.target.kind, r9(w.target.x), r9(w.target.y)] if w.target != null else null,
		"cool": r9(w.action_cooldown), "ev": events}


## Runs a scenario against the browser's recorded result `g` (for Simm's path).
## Returns the snapshots, the per-frame Nups bits and the Simm checks.
static func run(s: Dictionary, g: Dictionary, names: Dictionary, item_ids: Array) -> Dictionary:
	var w := make_world(s.setup, names, item_ids)
	var st: Dictionary = w.state
	var dt := 1.0 / float(s.fps)
	var every := int(s.every)
	var path := expand_track(g.track, int(s.frames))
	var by_frame := {}
	for e in s.events:
		var f := int(e.f)
		if not by_frame.has(f):
			by_frame[f] = []
		by_frame[f].append(e)
	var frames := []
	var nups := []
	var pad = null
	var held := {}
	var simm_checked := 0
	var simm_still_mismatch := []
	var simm_end_mismatch := []
	for f in int(s.frames):
		w.log.clear()
		for e in by_frame.get(f, []):
			w.log.append("input:" + str(e.do) + ((":" + str(e.code)) if e.has("code") else ""))
			match str(e.do):
				"keydown":
					Rules.key_down(w, e.code, e.get("repeat", false))
					if not e.get("repeat", false):
						held[e.code] = true
				"keyup":
					held.erase(e.code)
				"pad":
					pad = {"buttons": e.buttons.map(func(b): return int(b)), "axes": e.axes}
				"menu":
					Rules.open_modal(w, e.kind)
				"close":
					Rules.close_modal(w)
				"enter_cave":
					Rules.enter_cave(w, e.get("kind", "forest") == "volcano")
				"exit_cave":
					Rules.exit_cave(w)
				"enter_house":
					Rules.enter_house(w, "test-room", HOUSE_EXIT.duplicate())
				"leave_house":
					Rules.leave_house(w)
				"save":
					Rules.save(w)
				"reload":
					Rules.reload_page(w)
					held.clear()
				"hurt":
					st.health = 0
				"build":
					w.build_type = "fire"
				"board":
					st.boatId = "boat-1"
					st.player.x = float(e.x)
					st.player.y = float(e.y)
				"land":
					st.boatId = null
					st.player.x = float(e.x)
					st.player.y = float(e.y)
				"forget_following":
					st.erase("alienFollowing")
				"forget_alien":
					st.alien = null
				"take":
					for k in e.items:
						st.inventory[k] = int(e.items[k])
				_:
					push_error("unknown event " + str(e.do))
		# The browser drops held keys on a menu, the defeat and a reload.
		if w.paused or w.death != null or st.health <= 0:
			held.clear()
		Rules.read_pad(w, pad)
		var walking := false
		for k in held:
			if WALK_KEYS.has(k):
				walking = true
		if pad != null and (absf(float(pad.axes[0])) > 0.18 or absf(float(pad.axes[1])) > 0.18):
			walking = true
		var want: Array = path[f]
		var px := from_bits(want[0].substr(0, 16))
		var py := from_bits(want[0].substr(16, 16))
		if Rules.can_update(w):
			if not walking and w.death == null:
				simm_checked += 1
				if st.player.x != px or st.player.y != py:
					simm_still_mismatch.append(f)
			st.player.x = px
			st.player.y = py
			w.aim = {"x": from_bits(want[1].substr(0, 16)), "y": from_bits(want[1].substr(16, 16))}
			Rules.step(w, dt)
		if st.player.x != px or st.player.y != py:
			simm_end_mismatch.append(f)
		var a = st.get("alien", null)
		nups.append(to_bits(a.x) + to_bits(a.y) if a != null else "")
		var events := []
		for line in w.log:
			events.append(line)
		var noted := false
		for line in events:
			if not str(line).begins_with("input"):
				noted = true
		if f % every == 0 or f == int(s.frames) - 1 or noted:
			frames.append(snapshot(w, f, events))
	return {"id": s.id, "frames": frames, "nups": nups, "path": path, "simm_checked": simm_checked,
		"simm_still_mismatch": simm_still_mismatch, "simm_end_mismatch": simm_end_mismatch}
