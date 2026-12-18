extends RefCounted
## FIXTURE ONLY. Named starting states for the demo and the tests.
##
## C1 to C6 are Codex's PC fibre checks (coordination note 0fb8bad):
## 20 slots, stacks of 20, one herb makes three fibre, bag pays first.
## Values are (stone, bag herbs, bag fibre, chest herbs) and the expected fit.

const CASES := {
	"Algus": {"bag": {"stone": 340, "herbs": 2, "wood": 5, "meat": 1},
		"chest": {"herbs": 1, "wood": 4, "ironOre": 4, "fish": 1},
		"near": ["bench"]},
	"C1": {"bag": {"stone": 380, "herbs": 1}, "chest": {}},
	"C2": {"bag": {"stone": 380, "herbs": 2}, "chest": {}},
	"C3": {"bag": {"stone": 400}, "chest": {"herbs": 1}},
	"C4": {"bag": {"stone": 380, "herbs": 1}, "chest": {"herbs": 1}},
	"C5": {"bag": {"stone": 380, "fiber": 17}, "chest": {"herbs": 1}},
	"C6": {"bag": {"stone": 380, "fiber": 18}, "chest": {"herbs": 1}},
}

const EXPECTED_FIT := {"C1": true, "C2": false, "C3": false, "C4": true, "C5": true, "C6": false}

const ORDER := ["Algus", "C1", "C2", "C3", "C4", "C5", "C6"]


## Loads a case into state and returns the matching context.
static func apply(state, name: String) -> Dictionary:
	var c: Dictionary = CASES[name]
	state.slots = int(c.get("slots", 20))
	state.bag = (c.bag as Dictionary).duplicate(true)
	state.chest = (c.chest as Dictionary).duplicate(true)
	state.tools = (c.get("tools", []) as Array).duplicate()
	state.fuel = (c.get("fuel", {"fire": 0.0, "furnace": 0.0}) as Dictionary).duplicate(true)
	return {"near": (c.get("near", []) as Array).duplicate(), "chest": true}
