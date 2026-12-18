extends RefCounted
## FIXTURE ONLY. A small stand-in for the game around the cave crystal, with
## browser 0.6 bag rules: 20 slots, stacks of 20, an add is all or nothing
## (src/model.js:83 and :84). Not PC data.
##
## It plays two roles:
## - the injected transaction for crystal_claim.gd (is_flag_set, preview, apply);
## - the browser 0.6 baseline at src/game.js:386, which sets the flag, tries the
##   add, drops the whole grant on the cave floor for 600 active seconds when it
##   does not fit, and gives 55 XP either way.

const STACK := 20
const DROP_LIFETIME := 600.0
const FOODS := ["berries", "carrot", "fish", "water", "bakedPotato", "cookedFish"]

## Browser 0.6 names from src/model.js:5 and src/i18n.js.
const NAMES := {
	"et": {
		"crystal": "Kristall", "stone": "Kivi", "wood": "Puit", "fiber": "Taimekiud", "sand": "Liiv",
		"ironOre": "Rauamaak", "copperOre": "Vasemaak", "bone": "Luu", "fur": "Karusnahk", "slab": "Kiviplaat",
		"water": "Joogivesi", "berries": "Marjad", "carrot": "Porgand", "fish": "Kala", "herbs": "Maitsetaim",
		"cloth": "Kangas", "star": "Tähemetall", "gold": "Kuld",
	},
	"en": {
		"crystal": "Crystal", "stone": "Stone", "wood": "Wood", "fiber": "Plant fiber", "sand": "Sand",
		"ironOre": "Iron ore", "copperOre": "Copper ore", "bone": "Bone", "fur": "Fur", "slab": "Stone slab",
		"water": "Drinking water", "berries": "Berries", "carrot": "Carrot", "fish": "Fish", "herbs": "Herbs",
		"cloth": "Cloth", "star": "Star metal", "gold": "Gold",
	},
}

## The grant as the game would inject it (Codex at 1e93369; src/game.js:386).
var grant := {"crystal": 3}
var grant_xp := 55

var slots := 20
var bag := {}
var chest := {}
var xp := 0
var flags := {"crystal_found": false}
var drops: Array = []
var world_age := 0.0
var cave := "forest"

## Test hook: stop apply() at "after_items", "after_flag" or "after_xp".
## It covers a dry run of the mock only, not the game's save path.
var interrupt := ""

var preview_calls := 0
var apply_calls := 0
var payments := 0
var baseline_presses := 0


static func names(lang: String) -> Dictionary:
	return NAMES.get(lang, NAMES["et"])


static func used_slots(items: Dictionary) -> int:
	var n := 0
	for k in items:
		n += int(ceil(float(items[k]) / STACK))
	return n


func free_slots() -> int:
	return slots - used_slots(bag)


# ------------------------------------------------ transaction for the module

func is_flag_set(name: String) -> bool:
	return bool(flags.get(name, false))


func _try(changes: Dictionary) -> Dictionary:
	var work := bag.duplicate(true)
	var add: Dictionary = changes.get("add", {})
	for id in add:
		work[id] = int(work.get(id, 0)) + int(add[id])
	var over := used_slots(work) - slots
	return {"bag": work, "fits": over <= 0, "slots_short": maxi(over, 0)}


func preview(changes: Dictionary) -> Dictionary:
	preview_calls += 1
	var t := _try(changes)
	return {"fits": t["fits"], "slots_short": t["slots_short"]}


## All or nothing. The work happens on copies and is kept only at the end, so
## a stop at any step keeps nothing.
func apply(changes: Dictionary) -> Dictionary:
	apply_calls += 1
	var flag := str(changes.get("require_false", ""))
	if flag != "" and is_flag_set(flag):
		return {"ok": false, "reason": "flag_set"}
	var t := _try(changes)
	if not t["fits"]:
		return {"ok": false, "reason": "no_room", "slots_short": t["slots_short"]}
	if _stop("after_items"):
		return {"ok": false, "reason": "interrupted"}
	var new_flags := flags.duplicate(true)
	var set_flag := str(changes.get("set_true", ""))
	if set_flag != "":
		new_flags[set_flag] = true
	if _stop("after_flag"):
		return {"ok": false, "reason": "interrupted"}
	var new_xp := xp + int(changes.get("xp", 0))
	if _stop("after_xp"):
		return {"ok": false, "reason": "interrupted"}
	bag = t["bag"]
	flags = new_flags
	xp = new_xp
	payments += 1
	return {"ok": true}


func _stop(point: String) -> bool:
	if interrupt == point:
		interrupt = ""
		return true
	return false


# ------------------------------------------------ browser 0.6 baseline

## One A press at the crystal spot in browser 0.6. While the flag is false the
## gem is the target (src/game.js:366, :386). After that, a crystal drop in this
## cave is the target (src/game.js:364, :384): pickup is all or nothing, no XP.
## Returns the browser message key.
func browser_press() -> String:
	baseline_presses += 1
	if not is_flag_set("crystal_found"):
		flags["crystal_found"] = true
		var added := add(grant.keys()[0], int(grant.values()[0]))
		if not added:
			for id in grant:
				drops.append({"id": id, "amount": int(grant[id]), "cave": cave, "expires": world_age + DROP_LIFETIME})
		xp += grant_xp
		payments += 1
		return "found" if added else "dropped"
	return pickup_drop()


## The existing drop pickup, unchanged by the trial (src/game.js:364, :384):
## the first drop in this cave, all or nothing, no XP.
func pickup_drop() -> String:
	for d in drops:
		if d["cave"] == cave:
			if add(d["id"], int(d["amount"])):
				drops.erase(d)
				return "picked_up"
			return "bag_full"
	return ""


## Active play time. A drop leaves when world time reaches its expiry
## (src/model.js:82). Menus and the PC's rest do not count; the browser's rest
## does, which is not modelled here.
func advance(seconds: float) -> void:
	world_age += seconds
	var keep: Array = []
	for d in drops:
		if d["expires"] > world_age:
			keep.append(d)
	drops = keep


func drop_seconds_left(d: Dictionary) -> int:
	return int(ceil(d["expires"] - world_age))


func crystal_total() -> int:
	var n := int(bag.get("crystal", 0)) + int(chest.get("crystal", 0))
	for d in drops:
		if d["id"] == "crystal":
			n += int(d["amount"])
	return n


# ------------------------------------------------ the player's own actions

## Pick up items: all or nothing, like src/model.js:84.
func add(id: String, n: int) -> bool:
	var work := bag.duplicate()
	work[id] = int(work.get(id, 0)) + n
	if used_slots(work) > slots:
		return false
	bag = work
	return true


func take(id: String, n: int) -> bool:
	if int(bag.get(id, 0)) < n:
		return false
	bag[id] = int(bag[id]) - n
	if bag[id] == 0:
		bag.erase(id)
	return true


## Eat or drink one food item, the player's own choice. Returns the item or "".
func eat_one() -> String:
	for id in FOODS:
		if int(bag.get(id, 0)) > 0:
			take(id, 1)
			return id
	return ""


# ------------------------------------------------ checkpoints

func snapshot() -> Dictionary:
	return {
		"bag": bag.duplicate(true), "chest": chest.duplicate(true), "drops": drops.duplicate(true),
		"flags": flags.duplicate(true), "slots": slots, "world_age": world_age, "xp": xp,
	}


func restore(s: Dictionary) -> void:
	bag = s["bag"].duplicate(true)
	chest = s["chest"].duplicate(true)
	drops = s["drops"].duplicate(true)
	flags = s["flags"].duplicate(true)
	slots = int(s["slots"])
	world_age = float(s["world_age"])
	xp = int(s["xp"])
