extends RefCounted
## FIXTURE ONLY. Bags and saves for the cave crystal. Browser 0.6 rules, not
## PC data. Scenario names exist in Estonian and English.

const ORDER := [
	"room", "full_17", "full_18", "full_none", "volcano_18",
	"taken", "old_drop", "old_lost", "hand_drop",
]

const TITLES := {
	"et": {
		"room": "Kotis on ruumi",
		"full_17": "Täis kott, 17 kristalli",
		"full_18": "Täis kott, 18 kristalli",
		"full_none": "Täis kott, kristalli pole",
		"volcano_18": "Vulkaan, täis kott, 18 kristalli",
		"taken": "Kristall juba võetud",
		"old_drop": "Vana salvestus: kristall maas",
		"old_lost": "Vana salvestus: kristall kadunud",
		"hand_drop": "Käsitsi maha pandud kristall",
	},
	"en": {
		"room": "Room in the bag",
		"full_17": "Full bag, 17 crystals",
		"full_18": "Full bag, 18 crystals",
		"full_none": "Full bag, no crystals",
		"volcano_18": "Volcano, full bag, 18 crystals",
		"taken": "Crystal already taken",
		"old_drop": "Old save: crystal on the floor",
		"old_lost": "Old save: crystal lost",
		"hand_drop": "Crystal dropped by hand",
	},
}

## 19 stacks in 20 slots. The food stacks of one can be eaten to free a slot.
const FULL_19 := {
	"stone": 100, "wood": 80, "fiber": 20, "sand": 20, "ironOre": 20, "copperOre": 20,
	"bone": 20, "fur": 20, "slab": 20, "water": 1, "berries": 1, "carrot": 1,
}
const ROOM := {"stone": 40, "wood": 40, "berries": 3, "water": 2}

## Trial state at the gem before any press, and slots to free when waiting.
const EXPECTED := {
	"room": ["ready", 0],
	"full_17": ["ready", 0],
	"full_18": ["waiting", 1],
	"full_none": ["waiting", 1],
	"volcano_18": ["waiting", 1],
	"taken": ["taken", 0],
	"old_drop": ["taken", 0],
	"old_lost": ["taken", 0],
	"hand_drop": ["ready", 0],
}


static func title(id: String, lang: String) -> String:
	return str(TITLES.get(lang, TITLES["et"]).get(id, id))


static func apply(w, id: String) -> void:
	w.slots = 20
	w.chest = {"stone": 30}
	w.flags = {"crystal_found": false}
	w.drops = []
	w.world_age = 200.0
	w.cave = "forest"
	w.xp = 40
	w.interrupt = ""
	w.preview_calls = 0
	w.apply_calls = 0
	w.payments = 0
	w.baseline_presses = 0
	match id:
		"room":
			w.bag = ROOM.duplicate()
		"full_17":
			w.bag = FULL_19.duplicate()
			w.bag["crystal"] = 17
		"full_18":
			w.bag = FULL_19.duplicate()
			w.bag["crystal"] = 18
		"full_none":
			w.bag = FULL_19.duplicate()
			w.bag["fish"] = 1
		"volcano_18":
			w.bag = FULL_19.duplicate()
			w.bag["crystal"] = 18
			w.cave = "volcano"
		"taken":
			w.bag = ROOM.duplicate()
			w.bag["crystal"] = 3
			w.flags["crystal_found"] = true
			w.xp = 95
		"old_drop":
			# A browser 0.6 save after a full-bag harvest: flag set, XP given,
			# the three crystal on the forest cave floor with 120 s left.
			w.bag = FULL_19.duplicate()
			w.bag["fish"] = 1
			w.flags["crystal_found"] = true
			w.xp = 95
			w.drops = [{"id": "crystal", "amount": 3, "cave": "forest", "expires": 320.0}]
		"old_lost":
			# The same save after the drop expired. Nothing records the loss.
			w.bag = ROOM.duplicate()
			w.flags["crystal_found"] = true
			w.xp = 95
			w.world_age = 900.0
		"hand_drop":
			# One crystal from a chest, put down by hand in the forest cave.
			w.bag = ROOM.duplicate()
			w.drops = [{"id": "crystal", "amount": 1, "cave": "forest", "expires": 500.0}]
		_:
			push_error("unknown scenario " + id)
