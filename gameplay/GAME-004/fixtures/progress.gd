extends RefCounted
## FIXTURE. Only the two skill nodes this item needs, copied from browser 0.6
## src/model.js:68 (gather, max 3), :73 (leap, max 2, needs gather) and the
## canUpgrade / upgrade rules at :80-81. Health and the other eleven skills
## are not modelled. Walking and jumping never call anything in this file.

const NODES := {
	"gather": {"max": 3, "requires": ""},
	"leap": {"max": 2, "requires": "gather"},
}

const NAME := {
	"et": {"gather": "Metsa sõber", "leap": "Kõrge hüpe"},
	"en": {"gather": "Forest friend", "leap": "High jump"},
}


static func make(points: int, gather := 0, leap := 0) -> Dictionary:
	return {"level": 1, "xp": 0, "points": points, "skills": {"gather": gather, "leap": leap}}


static func rank(p: Dictionary, id: String) -> int:
	return int(p.skills.get(id, 0))


static func can_upgrade(p: Dictionary, id: String) -> bool:
	if not NODES.has(id):
		return false
	var node: Dictionary = NODES[id]
	if int(p.points) <= 0 or rank(p, id) >= int(node.max):
		return false
	return node.requires == "" or rank(p, node.requires) > 0


static func upgrade(p: Dictionary, id: String) -> bool:
	if not can_upgrade(p, id):
		return false
	p.points = int(p.points) - 1
	p.skills[id] = rank(p, id) + 1
	return true


## The demo's spend key: Gathering first (Leap needs it), then Leap.
static func spend_next(p: Dictionary) -> String:
	for id in ["gather", "leap"]:
		if id == "gather" and rank(p, "gather") > 0:
			continue
		if upgrade(p, id):
			return id
	return ""
