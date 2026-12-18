extends RefCounted
## GAME-003. A cave crystal that waits in the world until the whole grant fits.
##
## Static functions only. The game injects the shared crystal flag, the grant
## (today 3 crystal and 55 XP) and one transaction object. This file holds no
## stock, no slot arithmetic, no drops, no chests, no timers and no state.
##
## The transaction object must provide:
##   is_flag_set(name: String) -> bool
##   preview(changes: Dictionary) -> Dictionary   # read-only: {fits, slots_short}
##   apply(changes: Dictionary) -> Dictionary     # all or nothing:
##       {ok: true} or {ok: false, reason: "no_room" | "flag_set" | "interrupted", slots_short}
##
## The rule: items, flag and XP travel in one change set, so the flag and the
## XP can only be given in the same step as the items. A refused claim changes
## nothing, so the gem stays visible in both caves and can be tried again.

const FLAG := "crystal_found"
const CAVES := ["forest", "volcano"]

const WAITING := "waiting"
const READY := "ready"
const TAKEN := "taken"

const R_TAKEN := "taken"
const R_WAITING := "waiting"
const R_ALREADY := "already_taken"
const R_FAILED := "failed"

## New strings by Fable are marked NEW and need review. The others are the
## browser 0.6 strings from src/game.js:366 and :386 and src/i18n.js.
const TEXT := {
	"et": {
		"prompt": "Võta metsakristall",
		"found": "Metsakristall leitud! Sinu esimene suur seiklus on tehtud.",
		"waits": "Kristall ootab siin.", # NEW
		"free_one": "Vabasta veel 1 koht.", # NEW, wording from Codex at 1e93369
		"free_many": "Vabasta veel %d kohta.", # NEW, wording from Codex at 1e93369
		"free_unknown": "Tee kotis ruumi.", # NEW
		"already": "Kristall on juba võetud.", # NEW
		"failed": "Ei õnnestunud. Midagi ei muutunud.", # NEW
		"state_waiting": "OOTAB", # NEW
		"state_ready": "MAHUB KOTTI", # NEW
		"state_taken": "VÕETUD", # NEW
		"reward": "TASU: ", # NEW
		"journal_step": "Metsa saladus",
		"journal_open": "avatud", # NEW
		"journal_done": "tehtud", # NEW
		"forest": "Metsakoobas", # NEW
		"volcano": "Vulkaanikoobas", # NEW
	},
	"en": {
		"prompt": "Collect forest crystal",
		"found": "Forest crystal found! Your first great adventure is complete.",
		"waits": "The crystal waits here.",
		"free_one": "Free 1 more slot.",
		"free_many": "Free %d more slots.",
		"free_unknown": "Make room in the bag.",
		"already": "The crystal is already taken.",
		"failed": "That did not work. Nothing changed.",
		"state_waiting": "WAITING",
		"state_ready": "FITS IN THE BAG",
		"state_taken": "TAKEN",
		"reward": "REWARD: ",
		"journal_step": "Forest secret",
		"journal_open": "open",
		"journal_done": "done",
		"forest": "Forest cave",
		"volcano": "Volcano cave",
	},
}


static func text(lang: String, key: String) -> String:
	var table: Dictionary = TEXT.get(lang, TEXT["et"])
	return str(table.get(key, TEXT["et"].get(key, key)))


## The one change set for a claim. The game's transaction applies all of it or
## none of it. Nothing else in this file can give items, set the flag or add XP.
static func change_set(grant: Dictionary, xp: int) -> Dictionary:
	return {
		"require_false": FLAG,
		"add": grant.duplicate(true),
		"set_true": FLAG,
		"xp": xp,
	}


## Read-only check for the prompt. Never pays. The result can go stale; claim()
## does not trust it and lets the transaction check again.
static func preview(tx, grant: Dictionary, xp: int) -> Dictionary:
	if tx.is_flag_set(FLAG):
		return {"found": true, "fits": false, "slots_short": 0}
	var p: Dictionary = tx.preview(change_set(grant, xp))
	return {
		"found": false,
		"fits": bool(p.get("fits", false)),
		"slots_short": int(p.get("slots_short", 0)),
	}


static func state_of(check: Dictionary) -> String:
	if check.get("found", false):
		return TAKEN
	return READY if check.get("fits", false) else WAITING


## Both caves read the same flag, so the gem shows in both or in neither.
static func gem_visible(check: Dictionary, cave: String) -> bool:
	return cave in CAVES and not check.get("found", false)


## One claim per fresh A press. A refused or stopped claim leaves the game as
## it was: no flag, no XP, no drop, no spending, no chest transfer.
static func claim(tx, grant: Dictionary, xp: int) -> Dictionary:
	if tx.is_flag_set(FLAG):
		return {"result": R_ALREADY}
	var r: Dictionary = tx.apply(change_set(grant, xp))
	if r.get("ok", false):
		return {"result": R_TAKEN}
	match str(r.get("reason", "")):
		"no_room":
			return {"result": R_WAITING, "slots_short": int(r.get("slots_short", 0))}
		"flag_set":
			return {"result": R_ALREADY}
	return {"result": R_FAILED}


static func space_line(slots_short: int, lang: String) -> String:
	if slots_short == 1:
		return text(lang, "free_one")
	if slots_short > 1:
		return text(lang, "free_many") % slots_short
	return text(lang, "free_unknown")


static func reward_line(grant: Dictionary, xp: int, names: Dictionary, lang: String) -> String:
	var parts := PackedStringArray()
	for k in grant:
		parts.append("%s ×%d" % [str(names.get(k, k)), int(grant[k])])
	parts.append("%d XP" % xp)
	return text(lang, "reward") + ", ".join(parts)


## What the prompt area shows at the gem.
static func view(check: Dictionary, cave: String, grant: Dictionary, xp: int, names: Dictionary, lang: String) -> Dictionary:
	var state := state_of(check)
	var visible := gem_visible(check, cave)
	var space := ""
	if state == WAITING:
		space = space_line(int(check.get("slots_short", 0)), lang)
	return {
		"state": state,
		"label": text(lang, "state_" + state),
		"gem_visible": visible,
		"prompt": text(lang, "prompt") if visible else "",
		"space": space,
		"reward": reward_line(grant, xp, names, lang) if visible else "",
		"cave": text(lang, cave),
		"journal": "%s: %s" % [text(lang, "journal_step"), text(lang, "journal_done" if state == TAKEN else "journal_open")],
	}


## The line shown after a claim.
static func message(result: Dictionary, lang: String) -> String:
	match str(result.get("result", "")):
		R_TAKEN:
			return text(lang, "found")
		R_WAITING:
			return "%s %s" % [text(lang, "waits"), space_line(int(result.get("slots_short", 0)), lang)]
		R_ALREADY:
			return text(lang, "already")
	return text(lang, "failed")
