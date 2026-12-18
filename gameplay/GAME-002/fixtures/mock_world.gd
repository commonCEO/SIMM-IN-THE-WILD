extends RefCounted
## FIXTURE ONLY. In-memory bag and the six friend trades from browser 0.6
## (npcData at src/model.js:171 to 177, finishNPCQuest at :179, usedSlots
## and addItem at :83 and :84). The PC game supplies its own records; this
## file stands in for it in the demo and the tests. No file access, no saves.

const STACK := 20
const XP_PER_TRADE := 35

## follow_up is the second sentence of the browser task where it points
## onward (Bronkings, Salty, Karjon). Fable's choice; the PC sets its own.
const FRIENDS := [
	{
		"id": "ranger", "name": "LEINA", "age": 13,
		"role": {"et": "Aednik", "en": "Gardener"},
		"request": {"carrot": 3}, "reward": {"herbs": 4, "wood": 8},
		"task": {"et": "KASVATA JA TOO KOLM PORGANDIT.", "en": "GROW AND BRING THREE CARROTS."},
		"follow_up": {"et": "", "en": ""},
	},
	{
		"id": "miner", "name": "BRONKINGS", "age": 22,
		"role": {"et": "Sepp", "en": "Blacksmith"},
		"request": {"iron": 2}, "reward": {"crystal": 2, "copper": 3},
		"task": {"et": "TOO KAKS RAUAKANGI. AITAN SUL SEPANA EDASI JÕUDA.", "en": "BRING TWO IRON INGOTS. I WILL HELP YOU LEARN THE CRAFT."},
		"follow_up": {"et": "AITAN SUL SEPANA EDASI JÕUDA.", "en": "I WILL HELP YOU LEARN THE CRAFT."},
	},
	{
		"id": "trader", "name": "SALTY", "age": 27,
		"role": {"et": "Kalamees", "en": "Fisherman"},
		"request": {"fish": 3}, "reward": {"iron": 3, "water": 5},
		"task": {"et": "TOO KOLM KALA. IDAS OOTAB SÕBRALIK VAAL.", "en": "BRING THREE FISH. A FRIENDLY WHALE WAITS TO THE EAST."},
		"follow_up": {"et": "IDAS OOTAB SÕBRALIK VAAL.", "en": "A FRIENDLY WHALE WAITS TO THE EAST."},
	},
	{
		"id": "karjon", "name": "KARJON", "age": 165,
		"role": {"et": "Rändur", "en": "Wanderer"},
		"request": {"bone": 3}, "reward": {"frostShard": 2, "wood": 10},
		"task": {"et": "TOO KOLM LUUD LUUKEREDELT. KOOPA JAOKS VAJAD KIRKAT JA TÕRVIKUT.", "en": "BRING THREE BONES FROM SKELETONS. YOU NEED A PICKAXE AND TORCH FOR THE CAVE."},
		"follow_up": {"et": "KOOPA JAOKS VAJAD KIRKAT JA TÕRVIKUT.", "en": "YOU NEED A PICKAXE AND TORCH FOR THE CAVE."},
	},
	{
		"id": "anyo", "name": "ANYO", "age": 36,
		"role": {"et": "Võlur", "en": "Wizard"},
		"request": {"crystal": 2}, "reward": {"star": 4, "magicFlower": 3},
		"task": {"et": "TOO KAKS KRISTALLI. TASUKS TÄHEMETALL JA VÕLULILLED.", "en": "BRING TWO CRYSTALS. YOUR REWARD IS STAR METAL AND MAGIC FLOWERS."},
		"follow_up": {"et": "", "en": ""},
	},
	{
		"id": "diego", "name": "DIEGO", "age": 7,
		"role": {"et": "Džunglipoiss", "en": "Jungle boy"},
		"request": {"berries": 5}, "reward": {"banana": 5, "fiber": 6},
		"task": {"et": "TOO VIIS MARJA MULLE JA MU ROTILE.", "en": "BRING FIVE BERRIES FOR ME AND MY RAT."},
		"follow_up": {"et": "", "en": ""},
	},
]

## Browser names (src/model.js:5) and English (src/i18n.js).
const ITEM_NAMES := {
	"et": {
		"carrot": "Porgand", "iron": "Rauakang", "fish": "Kala", "bone": "Luu",
		"crystal": "Kristall", "berries": "Marjad", "herbs": "Maitsetaim", "wood": "Puit",
		"copper": "Vasekang", "water": "Joogivesi", "frostShard": "Jääkild", "star": "Tähemetall",
		"magicFlower": "Võlulill", "banana": "Banaan", "fiber": "Taimekiud", "stone": "Kivi",
	},
	"en": {
		"carrot": "Carrot", "iron": "Iron ingot", "fish": "Fish", "bone": "Bone",
		"crystal": "Crystal", "berries": "Berries", "herbs": "Herb", "wood": "Wood",
		"copper": "Copper ingot", "water": "Drinking water", "frostShard": "Frost shard", "star": "Star metal",
		"magicFlower": "Magic flower", "banana": "Banana", "fiber": "Plant fibre", "stone": "Stone",
	},
}

var slots := 20
var bag := {}
var chest := {}
var completed := {}
var xp := 0

## Call counters for the tests. Not part of any save.
var offer_calls := 0
var preview_calls := 0
var complete_calls := 0
var payments := 0


static func friend(id: String) -> Dictionary:
	for f in FRIENDS:
		if f["id"] == id:
			return f
	return {}


static func used_slots(items: Dictionary) -> int:
	var n := 0
	for k in items:
		n += int(ceil(int(items[k]) / float(STACK)))
	return n


static func can_pay(items: Dictionary, cost: Dictionary) -> bool:
	for k in cost:
		if int(items.get(k, 0)) < int(cost[k]):
			return false
	return true


func count(item: String) -> int:
	return int(bag.get(item, 0))


## Ingredient check only, like the PC offer check and browser canPay.
func offer(id: String) -> bool:
	offer_calls += 1
	var f := friend(id)
	return not f.is_empty() and can_pay(bag, f["request"])


## Dry run on a copy: pay, then add both rewards. Never changes the bag.
func preview(id: String) -> Dictionary:
	preview_calls += 1
	var f := friend(id)
	if f.is_empty() or not can_pay(bag, f["request"]):
		return {"fits": false, "slots_short": 0}
	var after := _after_trade(f)
	return {"fits": after["fits"], "slots_short": after["slots_short"]}


## The one place that pays. All or nothing, once per friend, +35 XP.
## interrupt=true stops after the copy is built and before anything is kept,
## the point where a crash or quit would land in a single-threaded game.
func complete(id: String, interrupt := false) -> bool:
	complete_calls += 1
	var f := friend(id)
	if f.is_empty() or bool(completed.get(id, false)) or not can_pay(bag, f["request"]):
		return false
	var after := _after_trade(f)
	if not after["fits"]:
		return false
	if interrupt:
		return false
	bag = after["bag"]
	completed[id] = true
	xp += XP_PER_TRADE
	payments += 1
	return true


func _after_trade(f: Dictionary) -> Dictionary:
	var next: Dictionary = bag.duplicate()
	var request: Dictionary = f["request"]
	var reward: Dictionary = f["reward"]
	for k in request:
		next[k] = int(next.get(k, 0)) - int(request[k])
		if next[k] == 0:
			next.erase(k)
	for k in reward:
		next[k] = int(next.get(k, 0)) + int(reward[k])
	var used := used_slots(next)
	return {"bag": next, "fits": used <= slots, "slots_short": maxi(0, used - slots)}


## Records in the shape journal.gd reads. Calls offer and preview, never complete.
func records(lang: String) -> Array:
	var out: Array = []
	for f in FRIENDS:
		var id: String = f["id"]
		var have := {}
		for k in f["request"]:
			have[k] = count(k)
		var p := preview(id)
		out.append({
			"id": id,
			"name": f["name"],
			"role": f["role"].get(lang, f["role"]["et"]),
			"task": f["task"].get(lang, f["task"]["et"]),
			"where": "",
			"follow_up": f["follow_up"].get(lang, f["follow_up"]["et"]),
			"request": f["request"].duplicate(),
			"have": have,
			"reward": f["reward"].duplicate(),
			"completed": bool(completed.get(id, false)),
			"offer_ok": offer(id),
			"fits_after_payment": p["fits"],
			"slots_short": p["slots_short"],
		})
	return out


static func names(lang: String) -> Dictionary:
	return ITEM_NAMES.get(lang, ITEM_NAMES["et"])


## Adds items only if the bag has room after adding. Returns false otherwise.
func add(item: String, amount: int) -> bool:
	var next: Dictionary = bag.duplicate()
	next[item] = int(next.get(item, 0)) + amount
	if used_slots(next) > slots:
		return false
	bag = next
	return true


## Removes up to amount (spending, eating, dropping). Returns how many left the bag.
func take(item: String, amount: int) -> int:
	var n := mini(amount, count(item))
	if n <= 0:
		return 0
	bag[item] = count(item) - n
	if bag[item] == 0:
		bag.erase(item)
	return n


func move_to_chest(item: String, amount: int) -> int:
	var n := take(item, amount)
	if n > 0:
		chest[item] = int(chest.get(item, 0)) + n
	return n


func biggest_item() -> String:
	var best := ""
	for k in bag:
		if best == "" or int(bag[k]) > int(bag[best]):
			best = k
	return best


func snapshot() -> Dictionary:
	return {
		"slots": slots,
		"bag": bag.duplicate(),
		"chest": chest.duplicate(),
		"completed": completed.duplicate(),
		"xp": xp,
	}


func restore(snap: Dictionary) -> void:
	slots = int(snap["slots"])
	bag = snap["bag"].duplicate()
	chest = snap["chest"].duplicate()
	completed = snap["completed"].duplicate()
	xp = int(snap["xp"])
