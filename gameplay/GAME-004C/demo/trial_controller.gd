extends RefCounted
## DEMO ONLY. The skill trial bench: one progression, the focused node, a context of what
## exists in the world, and one trial action per skill that shows its measured effect.
## Plain state; skill_trial.gd draws it and turns keys and pad buttons into these calls.
## Nothing here reads input, files or the clock. The checkpoint is a JSON string in memory.

const Rules := preload("res://skill_rules.gd")
const Effects := preload("res://skill_effects.gd")
const DemoText := preload("res://demo/demo_text.gd")

## What exists in the world for the trial. Y or C cycles them in this order.
const CONTEXT_ORDER := ["empty", "tools", "nups_follow", "nups_nest", "reinforced"]
const CONTEXTS := {
	"empty": {},
	"tools": {"bow": true, "rod": true, "furnace": true, "fire": true},
	"nups_follow": {"bow": true, "rod": true, "furnace": true, "fire": true, "nups": true, "nups_following": true},
	"nups_nest": {"bow": true, "rod": true, "furnace": true, "fire": true, "nups": true, "nest": true},
	"reinforced": {"bow": true, "rod": true, "furnace": true, "fire": true, "nups": true, "nups_following": true, "nest": true, "charm": true, "gear_axe": true, "gear_pickaxe": true, "gear_bow": true},
}

## Start presets. Keys 1 to 4 load them; pad Start steps through them.
const START_ORDER := ["fresh", "one_point", "all_roots", "everything"]
const STARTS := {
	"fresh": {"level": 1, "points": 0, "skills": {}},
	"one_point": {"level": 2, "points": 1, "skills": {}},
	"all_roots": {"level": 9, "points": 4, "skills": {"combat": 1, "craft": 1, "gather": 1, "star": 1}},
	"everything": {"level": 23, "points": 0, "skills": {"combat": 3, "quickdraw": 1, "guardian": 1, "craft": 3, "mason": 1, "smelter": 1, "gather": 3, "logger": 1, "angler": 1, "leap": 2, "star": 3, "frost": 1, "helper": 1}},
}

## The trial each skill runs. Source lines are browser 0.6 game.js unless marked.
const TRIAL := {
	"combat": "wolf_melee", "quickdraw": "wolf_arrow", "guardian": "guard",
	"craft": "craft_costs", "mason": "slab", "smelter": "fuel",
	"gather": "chop", "logger": "chop", "angler": "fish", "leap": "jump",
	"star": "near_nups", "frost": "aura", "helper": "nest",
}

const LOG_LINES := 6

var progression: Dictionary
var focus := "combat"
var lang := "et"
var context_name := "empty"
var start_name := "one_point"
var toast := ""
var last_refusal := ""
var last_trial: Dictionary = {}
var lines: Array = []
var stock := {}
var tree_hp := Effects.RESOURCE_HP
var tree_is_stump := false
var wolf_hp := float(Effects.CREATURE_HP.wolf)
var checkpoint_text := ""


func _init() -> void:
	load_start("one_point")


func t() -> Dictionary:
	return DemoText.TEXT[lang]


func ctx() -> Dictionary:
	return CONTEXTS[context_name]


func skills() -> Dictionary:
	return progression.skills


func load_start(name: String) -> void:
	var s: Dictionary = STARTS[name]
	start_name = name
	progression = Rules.fresh()
	progression.level = int(s.level)
	progression.points = int(s.points)
	for k in s.skills:
		progression.skills[k] = int(s.skills[k])
	progression.health = Rules.max_health(progression.skills)
	focus = Rules.first_focus()
	stock = {"wood": 0, "fish": 0, "slab": 0, "berries": 0}
	tree_hp = Effects.RESOURCE_HP
	tree_is_stump = false
	wolf_hp = float(Effects.CREATURE_HP.wolf)
	toast = ""
	last_refusal = ""
	last_trial = {}
	lines.clear()
	_log(t().started % t().starts[name])


## A new game (Backspace): level 1, no points, the four roots at 0.
func reset() -> void:
	load_start("fresh")


func next_start() -> void:
	load_start(START_ORDER[(START_ORDER.find(start_name) + 1) % START_ORDER.size()])


func set_context(name: String) -> void:
	context_name = name
	_log(t().context_set % t().contexts[name])


func cycle_context(d := 1) -> void:
	set_context(CONTEXT_ORDER[posmod(CONTEXT_ORDER.find(context_name) + d, CONTEXT_ORDER.size())])


func toggle_lang() -> void:
	lang = "en" if lang == "et" else "et"


func move(dx: int, dy: int) -> void:
	focus = Rules.move_focus(focus, dx, dy)


## A / Enter / Space: the browser's upgrade with the menu's refusal reasons.
func learn() -> bool:
	var res := Rules.learn(progression, focus, Effects.flag(ctx(), "charm"))
	if res.ok:
		progression = res.progression
		last_refusal = ""
		toast = Rules.TEXT[lang].learned
		_log(t().learned % [Rules.TEXT[lang].names[focus], Rules.rank(progression, focus), int(Rules.node(focus).max)])
		return true
	last_refusal = res.reason
	_log(t().refused % [Rules.TEXT[lang].names[focus], t().refusals[res.reason]])
	return false


## P / RT: demo XP, not a browser source.
func give_xp(amount := 35) -> void:
	var before := int(progression.level)
	progression = Rules.gain_xp(progression, amount)
	_log(t().demo_xp % [amount, int(progression.level) - before])


func save_checkpoint() -> void:
	checkpoint_text = JSON.stringify(Rules.to_checkpoint(progression))
	_log(t().saved)


func load_checkpoint() -> bool:
	if checkpoint_text == "":
		_log(t().nothing_saved)
		return false
	var d = JSON.parse_string(checkpoint_text)
	if not d is Dictionary:
		return false
	progression = Rules.from_checkpoint(d)
	_log(t().loaded)
	return true


## X / pad X: run the focused skill's trial in the current context.
func trial() -> Dictionary:
	var kind: String = TRIAL[focus]
	var need := Effects.needs(focus, ctx())
	if not need.is_empty():
		last_trial = {"kind": kind, "skill": focus, "needs": need}
		var names := []
		for n in need:
			names.append(t().needs[n])
		_log(t().trial_needs % [Rules.TEXT[lang].names[focus], ", ".join(names)])
		return last_trial
	var s := skills()
	var c := ctx()
	match kind:
		"chop":
			last_trial = _chop()
		"wolf_melee":
			var dmg := Effects.melee_damage(s)
			last_trial = _hit_wolf(kind, dmg)
			_log(t().trial.wolf_melee % [dmg, hp_text(last_trial.wolf_hp), Effects.fight(int(Effects.CREATURE_HP.wolf), s).melee_hits])
		"wolf_arrow":
			var gear_bow := Effects.flag(c, "gear_bow")
			var full: float = Effects.bow(s, Effects.full_charge_seconds(s), gear_bow).damage
			var f := Effects.fight(int(Effects.CREATURE_HP.wolf), s, gear_bow)
			last_trial = _hit_wolf(kind, full)
			last_trial.merge({"full_charge_s": Effects.full_charge_seconds(s), "one_arrow_charge_s": f.one_arrow_charge})
			_log(t().trial.wolf_arrow % [Effects.full_charge_seconds(s), full, num_text(f.one_arrow_charge)])
		"guard":
			last_trial = {"kind": kind, "hearts": Effects.max_health(s, Effects.flag(c, "charm")), "safe_s": Effects.safe_after_hit(s)}
			_log(t().trial.guard % [last_trial.hearts, last_trial.safe_s])
		"craft_costs":
			last_trial = {"kind": kind}
			for id in ["axe", "bag", "furnace", "boat"]:
				last_trial[id] = Effects.units(Effects.craft_cost(Effects.RECIPES[id], s))
				last_trial[id + "_base"] = Effects.units(Effects.RECIPES[id])
			_log(t().trial.craft_costs % [last_trial.bag_base, last_trial.bag, last_trial.furnace_base, last_trial.furnace, last_trial.boat_base, last_trial.boat])
		"slab":
			var made := Effects.slabs_per_smelt(s)
			stock.slab += made
			last_trial = {"kind": kind, "made": made}
			_log(t().trial.slab % [made, stock.slab])
		"fuel":
			last_trial = {"kind": kind, "seconds": Effects.fuel_seconds_per_wood(s), "minutes_text": Effects.fuel_minutes_text(s)}
			_log(t().trial.fuel % [last_trial.seconds, last_trial.minutes_text])
		"fish":
			var n := Effects.fish_per_catch(s)
			stock.fish += n
			var lv := int(progression.level)
			progression = Rules.gain_xp(progression, 8)
			last_trial = {"kind": kind, "fish": n, "xp": 8}
			_log(t().trial.fish % [n, stock.fish] + _point_note(lv))
		"jump":
			last_trial = {"kind": kind, "from": 0, "ceiling": Effects.jump_ceiling(0, s)}
			_log(t().trial.jump % last_trial.ceiling)
		"near_nups":
			last_trial = {
				"kind": kind,
				"zombie_speed": Effects.enemy_speed(Effects.ZOMBIE_SPEED, true, s),
				"wolf_speed": Effects.animal_speed("wolf", true, true),
				"nest_interval": Effects.nest_interval(s),
			}
			_log(t().trial.near_nups % [last_trial.zombie_speed, last_trial.wolf_speed, last_trial.nest_interval])
		"aura":
			last_trial = {"kind": kind, "radius": Effects.slow_radius(s), "zombie_at_130": Effects.nups_slows(s, true, true, true, 130.0)}
			_log(t().trial.aura % [last_trial.radius, t().yes if last_trial.zombie_at_130 else t().no])
		"nest":
			var run := Effects.nest_run(s, 60.0)
			stock.berries += int(run.berries)
			last_trial = {"kind": kind, "seconds": 60, "deliveries": run.deliveries, "berries": run.berries, "interval": Effects.nest_interval(s)}
			_log(t().trial.nest % [last_trial.interval, run.deliveries, run.berries])
	return last_trial


## One hit on the test tree (game.js:351-352), then one hit on its stump (game.js:350).
func _chop() -> Dictionary:
	var s := skills()
	var lv := int(progression.level)
	if tree_is_stump:
		var w := Effects.stump_wood(s)
		stock.wood += w
		progression = Rules.gain_xp(progression, 4)
		tree_is_stump = false
		tree_hp = Effects.RESOURCE_HP
		_log(t().trial.stump % [w, stock.wood] + _point_note(lv))
		return {"kind": "chop", "stump": true, "wood": w, "xp": 4}
	var gear := "axe" if Effects.flag(ctx(), "gear_axe") else ""
	var hit := Effects.resource_hit("wood", s, gear)
	tree_hp -= hit
	if tree_hp > 0:
		_log(t().trial.chop % [hit, tree_hp])
		return {"kind": "chop", "hit": hit, "felled": false, "tree_hp": tree_hp}
	var n := Effects.resource_yield("wood", s)
	stock.wood += n
	progression = Rules.gain_xp(progression, 10)
	tree_is_stump = true
	# The browser's felling toast (game.js:352) is the only one that names the new point.
	toast = (t().fell_toast % n) + (Rules.TEXT[lang].new_point if int(progression.level) > lv else "")
	_log(t().trial.fell % [hit, n, stock.wood] + _point_note(lv))
	return {"kind": "chop", "hit": hit, "felled": true, "wood": n, "xp": 10}


## The training wolf has 4 hit points (model.js:240); dropping it gives 8 XP (game.js:417).
func _hit_wolf(kind: String, damage: float) -> Dictionary:
	var lv := int(progression.level)
	wolf_hp -= damage
	var dropped := wolf_hp <= 0
	if dropped:
		progression = Rules.gain_xp(progression, 8)
		wolf_hp = float(Effects.CREATURE_HP.wolf)
		if int(progression.level) > lv:
			_log(t().level_up)
	return {"kind": kind, "damage": damage, "dropped": dropped, "wolf_hp": wolf_hp}


func hp_text(hp: float) -> String:
	return num_text(hp)


## Whole numbers without decimals, others with two; -1 (no hold can) as words.
func num_text(v) -> String:
	if typeof(v) == TYPE_FLOAT and v < 0.0:
		return t().impossible
	if typeof(v) == TYPE_FLOAT and v != floor(v):
		return ("%.2f" % v).rstrip("0").rstrip(".")
	return str(int(v))


func _point_note(level_before: int) -> String:
	return t().point_note if int(progression.level) > level_before else ""


## The probes the focused skill changes: its next rank against the current one, or for a
## full skill, its last rank against the one before. [{probe, before, after}].
func focus_trace() -> Array:
	var s := skills().duplicate()
	var r := Rules.rank(progression, focus)
	var n := Rules.node(focus)
	var a := s.duplicate()
	var b := s.duplicate()
	if r >= int(n.max):
		a[focus] = r - 1
	else:
		b[focus] = r + 1
		if n.requires != "" and Rules.rank(progression, n.requires) == 0:
			a[n.requires] = 1
			b[n.requires] = 1
	return Effects.trace(a, b, ctx())


func _log(line: String) -> void:
	lines.append(line)
	while lines.size() > LOG_LINES:
		lines.pop_front()
