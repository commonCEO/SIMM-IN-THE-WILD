extends RefCounted
## GAME-002 quest journal view model. Read-only: plain data in, plain data out.
##
## Input is one Dictionary per friend, built by the game (or by the fixture):
##   id: String                 canonical friend id, see ORDER
##   name: String               display name, for example "ANYO"
##   request: {item: need}      what the friend asks for
##   have: {item: count}        bag counts for the requested items
##   reward: {item: count}      what the friend gives, or gave
##   completed: bool            the game's saved one-time flag
##   offer_ok: bool             the game's own ingredient check
##   fits_after_payment: bool   the game's dry run on a copy: pay, then add both rewards
##   slots_short: int           optional: free slots still needed after payment
##   role, task, where, follow_up: String, optional display text
##
## Output is display data only. Nothing here pays, saves, pins, picks a
## target for the player or works out bag space. The four states come only
## from completed, offer_ok and fits_after_payment. Counts are shown the
## browser 0.6 way, min(have, need)/need, so the state word and the space
## line are what tell a ready Anyo from a blocked one.

const ORDER := ["ranger", "miner", "trader", "karjon", "anyo", "diego"]

const MISSING := "missing"
const SPACE_BLOCKED := "space_blocked"
const READY := "ready"
const COMPLETED := "completed"
const STATES := [MISSING, SPACE_BLOCKED, READY, COMPLETED]

const TEXT := {
	"et": {
		"title": "ÜLESANDED",
		"journal": "Seikluspäevik",
		"missing": "PUUDU",
		"space_blocked": "KOTT ON TÄIS",
		"ready": "VALMIS ANDMA",
		"completed": "TEHTUD",
		"reward": "TASU: ",
		"gave": "ANDIS: ",
		"still_bring": "TOO VEEL: ",
		"short_one": "KOTT ON TÄIS. TASU JAOKS TEE VEEL 1 KOHT VABAKS.",
		"short_many": "KOTT ON TÄIS. TASU JAOKS TEE VEEL %d KOHTA VABAKS.",
		"short_unknown": "KOTT ON TÄIS. TEE SELJAKOTIS RUUMI.",
		"row_short_one": "VAJA 1 KOHT",
		"row_short_many": "VAJA %d KOHTA",
		"ready_line": "VALMIS ANDMA. MINE TEMA JUURDE.",
		"tracker_ready": "VALMIS ANDMA: %d",
		"tracker_blocked": "KOTT ON TÄIS: %d",
		"header": "VALMIS ANDMA: %d · KOTT ON TÄIS: %d · TEHTUD: %d/%d",
	},
	"en": {
		"title": "QUESTS",
		"journal": "Adventure journal",
		"missing": "MISSING",
		"space_blocked": "BAG FULL",
		"ready": "READY TO HAND IN",
		"completed": "DONE",
		"reward": "REWARD: ",
		"gave": "GAVE: ",
		"still_bring": "STILL BRING: ",
		"short_one": "BAG FULL. FREE 1 MORE SLOT FOR THE REWARD.",
		"short_many": "BAG FULL. FREE %d MORE SLOTS FOR THE REWARD.",
		"short_unknown": "BAG FULL. MAKE ROOM IN YOUR BACKPACK.",
		"row_short_one": "NEED 1 SLOT",
		"row_short_many": "NEED %d SLOTS",
		"ready_line": "READY TO HAND IN. GO AND SEE THEM.",
		"tracker_ready": "READY TO HAND IN: %d",
		"tracker_blocked": "BAG FULL: %d",
		"header": "READY TO HAND IN: %d · BAG FULL: %d · DONE: %d/%d",
	},
}


static func text(lang: String, key: String) -> String:
	var table: Dictionary = TEXT.get(lang, TEXT["et"])
	return str(table.get(key, TEXT["et"].get(key, key)))


## completed wins; then the game's ingredient check; then its fit check.
static func state_of(record: Dictionary) -> String:
	if bool(record.get("completed", false)):
		return COMPLETED
	if not bool(record.get("offer_ok", false)):
		return MISSING
	if bool(record.get("fits_after_payment", false)):
		return READY
	return SPACE_BLOCKED


## Canonical friends first in ORDER, then any other ids in input order.
## Empty and repeated ids are skipped (the first record with an id is used).
static func ordered_ids(records: Array) -> Array:
	var present := {}
	var extra: Array = []
	for r in records:
		var id := str(r.get("id", ""))
		if id == "" or present.has(id):
			continue
		present[id] = true
		if not ORDER.has(id):
			extra.append(id)
	var out: Array = []
	for id in ORDER:
		if present.has(id):
			out.append(id)
	out.append_array(extra)
	return out


static func find(records: Array, id: String) -> Dictionary:
	for r in records:
		if str(r.get("id", "")) == id:
			return r
	return {}


static func item_name(names: Dictionary, item: String) -> String:
	return str(names.get(item, item))


## "Tähemetall ×4, Võlulill ×3", in the order the game gave the items.
static func item_list(items: Dictionary, names: Dictionary) -> String:
	var parts := PackedStringArray()
	for k in items:
		parts.append("%s ×%d" % [item_name(names, str(k)), int(items[k])])
	return ", ".join(parts)


## One line per requested item: shown = min(have, need) as in browser 0.6.
static func request_lines(record: Dictionary, names: Dictionary) -> Array:
	var out: Array = []
	var request: Dictionary = record.get("request", {})
	var have: Dictionary = record.get("have", {})
	for k in request:
		var item := str(k)
		var need := int(request[k])
		var got := int(have.get(item, 0))
		var shown := mini(got, need)
		out.append({
			"item": item,
			"name": item_name(names, item),
			"have": got,
			"shown": shown,
			"need": need,
			"remaining": need - shown,
			"text": "%s %d/%d" % [item_name(names, item), shown, need],
		})
	return out


## The journal list: every friend, canonical order, one line each.
static func rows(records: Array, names: Dictionary, lang: String) -> Array:
	var out: Array = []
	for id in ordered_ids(records):
		var r := find(records, id)
		var st := state_of(r)
		var parts := PackedStringArray([str(r.get("name", id))])
		if st == COMPLETED:
			parts.append(text(lang, st))
			parts.append(text(lang, "gave") + item_list(r.get("reward", {}), names))
		else:
			var where := str(r.get("where", ""))
			if where != "":
				parts.append(where)
			var counts := PackedStringArray()
			for line in request_lines(r, names):
				counts.append(line["text"])
			parts.append(", ".join(counts))
			parts.append(text(lang, st))
			var short := int(r.get("slots_short", 0))
			if st == SPACE_BLOCKED and short == 1:
				parts.append(text(lang, "row_short_one"))
			elif st == SPACE_BLOCKED and short > 1:
				parts.append(text(lang, "row_short_many") % short)
		out.append({"id": id, "state": st, "label": text(lang, st), "text": " · ".join(parts)})
	return out


## The selected friend: target, what is still missing, reward or the reward
## already given, one action line for the state, and the follow-up.
static func details(record: Dictionary, names: Dictionary, lang: String) -> Dictionary:
	if record.is_empty():
		return {}
	var st := state_of(record)
	var reward: Dictionary = record.get("reward", {})
	var lines: Array = []
	if st != COMPLETED:
		lines = request_lines(record, names)
	var remaining := {}
	var remaining_total := 0
	var targets := PackedStringArray()
	for line in lines:
		targets.append(line["text"])
		if int(line["remaining"]) > 0:
			remaining[line["item"]] = int(line["remaining"])
			remaining_total += int(line["remaining"])
	var action := ""
	match st:
		MISSING:
			if remaining.is_empty():
				action = text(lang, MISSING)
			else:
				action = text(lang, "still_bring") + item_list(remaining, names)
		SPACE_BLOCKED:
			var short := int(record.get("slots_short", 0))
			if short == 1:
				action = text(lang, "short_one")
			elif short > 1:
				action = text(lang, "short_many") % short
			else:
				action = text(lang, "short_unknown")
		READY:
			action = text(lang, "ready_line")
		COMPLETED:
			action = text(lang, "gave") + item_list(reward, names)
	return {
		"id": str(record.get("id", "")),
		"state": st,
		"label": text(lang, st),
		"name": str(record.get("name", record.get("id", ""))),
		"role": str(record.get("role", "")),
		"task": str(record.get("task", "")),
		"where": str(record.get("where", "")),
		"target": ", ".join(targets),
		"lines": lines,
		"remaining": remaining,
		"remaining_total": remaining_total,
		"reward_title": text(lang, "gave" if st == COMPLETED else "reward"),
		"reward_text": item_list(reward, names),
		"action": action,
		"follow_up": str(record.get("follow_up", "")),
	}


## Counts for the journal header and the HUD tracker. The tracker names
## nobody, so one ready friend cannot hide another; it is empty when nothing
## can be handed in or made ready by freeing space.
static func summary(records: Array, lang: String) -> Dictionary:
	var counts := {MISSING: 0, SPACE_BLOCKED: 0, READY: 0, COMPLETED: 0}
	var ready_ids: Array = []
	var blocked_ids: Array = []
	var ids := ordered_ids(records)
	for id in ids:
		var st := state_of(find(records, id))
		counts[st] += 1
		if st == READY:
			ready_ids.append(id)
		elif st == SPACE_BLOCKED:
			blocked_ids.append(id)
	var tracker_parts := PackedStringArray()
	if counts[READY] > 0:
		tracker_parts.append(text(lang, "tracker_ready") % counts[READY])
	if counts[SPACE_BLOCKED] > 0:
		tracker_parts.append(text(lang, "tracker_blocked") % counts[SPACE_BLOCKED])
	if not tracker_parts.is_empty():
		tracker_parts.append(text(lang, "journal"))
	return {
		"total": ids.size(),
		"ready": counts[READY],
		"space_blocked": counts[SPACE_BLOCKED],
		"missing": counts[MISSING],
		"completed": counts[COMPLETED],
		"ready_ids": ready_ids,
		"blocked_ids": blocked_ids,
		"tracker": " · ".join(tracker_parts),
		"header": text(lang, "header") % [counts[READY], counts[SPACE_BLOCKED], counts[COMPLETED], ids.size()],
	}


## Focus is held as an id. Moving clamps at both ends and never wraps.
static func move_focus(ids: Array, focus_id: String, delta: int) -> String:
	if ids.is_empty():
		return ""
	var i := ids.find(focus_id)
	if i < 0:
		return str(ids[0])
	return str(ids[clampi(i + delta, 0, ids.size() - 1)])


## Keeps the same friend after any refresh. Falls back to the first row only
## when that id is gone; it never jumps to a ready friend on its own.
static func keep_focus(ids: Array, focus_id: String) -> String:
	if ids.has(focus_id):
		return focus_id
	if ids.is_empty():
		return ""
	return str(ids[0])
