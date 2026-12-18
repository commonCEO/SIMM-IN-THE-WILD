extends RefCounted
## FIXTURE ONLY. Named bags for the demo and tests. 20 slots, stacks of 20.
## "Tühi" is the unseeded start: an empty bag, as in a new browser 0.6 game.

const ORDER := [
	"Tühi",
	"Neli valmis",
	"Kõik kuus",
	"Anyo 340/3",
	"Anyo 320/3",
	"Anyo 320/2",
	"Salty ahel",
	"Anyo tehtud",
	"Täis kott",
]

const CASES := {
	# Unseeded: nothing in the bag, nothing done.
	"Tühi": {"bag": {}},
	# Codex's four-ready seed: three each of carrot, iron, bone and crystal, with room.
	"Neli valmis": {"bag": {"carrot": 3, "iron": 3, "bone": 3, "crystal": 3}},
	# Codex's all-six seed: the four above plus three fish and five berries.
	"Kõik kuus": {"bag": {"carrot": 3, "iron": 3, "bone": 3, "crystal": 3, "fish": 3, "berries": 5}},
	# Codex's Anyo space cases. 40 wood takes 2 slots.
	"Anyo 340/3": {"bag": {"stone": 340, "wood": 40, "crystal": 3}},
	"Anyo 320/3": {"bag": {"stone": 320, "wood": 40, "crystal": 3}},
	"Anyo 320/2": {"bag": {"stone": 320, "wood": 40, "crystal": 2}},
	# Salty to Bronkings to Anyo from three fish, the route Codex ran on PC.
	"Salty ahel": {"bag": {"fish": 3}},
	# Anyo already paid; the star metal and magic flowers have been spent.
	"Anyo tehtud": {"bag": {"stone": 20}, "completed": ["anyo"]},
	# Full bag where Leina and Anyo both have their items but no room.
	"Täis kott": {"bag": {"stone": 360, "carrot": 3, "crystal": 2}},
}

## Expected journal state per friend, worked out by hand from the slot rule.
const EXPECTED := {
	"Tühi": {"ranger": "missing", "miner": "missing", "trader": "missing", "karjon": "missing", "anyo": "missing", "diego": "missing"},
	"Neli valmis": {"ranger": "ready", "miner": "ready", "trader": "missing", "karjon": "ready", "anyo": "ready", "diego": "missing"},
	"Kõik kuus": {"ranger": "ready", "miner": "ready", "trader": "ready", "karjon": "ready", "anyo": "ready", "diego": "ready"},
	"Anyo 340/3": {"ranger": "missing", "miner": "missing", "trader": "missing", "karjon": "missing", "anyo": "space_blocked", "diego": "missing"},
	"Anyo 320/3": {"ranger": "missing", "miner": "missing", "trader": "missing", "karjon": "missing", "anyo": "space_blocked", "diego": "missing"},
	"Anyo 320/2": {"ranger": "missing", "miner": "missing", "trader": "missing", "karjon": "missing", "anyo": "ready", "diego": "missing"},
	"Salty ahel": {"ranger": "missing", "miner": "missing", "trader": "ready", "karjon": "missing", "anyo": "missing", "diego": "missing"},
	"Anyo tehtud": {"ranger": "missing", "miner": "missing", "trader": "missing", "karjon": "missing", "anyo": "completed", "diego": "missing"},
	"Täis kott": {"ranger": "space_blocked", "miner": "missing", "trader": "missing", "karjon": "missing", "anyo": "space_blocked", "diego": "missing"},
}

## Slots still needed after payment, for the blocked friends above.
const EXPECTED_SHORT := {
	"Anyo 340/3": {"anyo": 2},
	"Anyo 320/3": {"anyo": 1},
	"Täis kott": {"ranger": 1, "anyo": 1},
}


static func apply(world, name: String) -> void:
	var c: Dictionary = CASES[name]
	world.slots = 20
	world.bag = c["bag"].duplicate()
	world.chest = {}
	world.completed = {}
	for id in c.get("completed", []):
		world.completed[id] = true
	world.xp = world.XP_PER_TRADE * world.completed.size()
