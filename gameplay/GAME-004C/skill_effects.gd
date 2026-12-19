extends RefCounted
## GAME-004C: what each browser 0.6 skill changes in play, as static functions.
##
## Every function takes the skill ranks as a Dictionary {id: rank} (missing ids count as 0)
## plus the plain facts of the moment, and returns numbers. Nothing here reads input, the
## clock or a scene, and nothing spends points. skill_rules.gd owns the progression.
##
## Source lines are browser 0.6 (sha256 in fixtures/browser_rules.json). The recorder copied
## each expression out of the source as text and ran it; the tests compare every answer.

## Recipe costs used by the probes, copied from model.js `recipes`. The cost rule works on
## any cost Dictionary; these are only the examples the trial shows.
const RECIPES := {
	"axe": {"wood": 3, "stone": 4, "fiber": 1},
	"bow": {"wood": 6, "fiber": 3},
	"rod": {"wood": 4, "fiber": 2},
	"bag": {"fiber": 12, "herbs": 2},
	"furnace": {"stone": 12, "wood": 4},
	"nest": {"wood": 8, "star": 2, "fiber": 3},
	"boat": {"wood": 25, "iron": 2, "fiber": 4},
}

## creatureHealth (model.js:240); zombies spawn with 2 (game.js:473), bats with 1 or 2.
const CREATURE_HP := {"rabbit": 1, "snowHare": 1, "deer": 3, "ibex": 3, "fox": 2, "arcticFox": 2, "wolf": 4, "bear": 7, "polarBear": 8, "skeleton": 4, "troll": 4, "jaguar": 5, "zombie": 2}

## Every resource starts with 3 hit points (game.js:89, :91, :107, :109, :117, :202).
const RESOURCE_HP := 3

## Enemy base speeds in browser pixels a second: zombies 23 (game.js:516), bats 17 (:517),
## a skeleton or troll within 210 px 29 (:644). Animals: wolf chasing 73, other animals
## chasing 55, otherwise 22 (:645).
const ZOMBIE_SPEED := 23
const BAT_SPEED := 17
const SKELETON_TROLL_SPEED := 29


static func r(skills: Dictionary, id: String) -> int:
	return int(skills.get(id, 0))


# ---------------------------------------------------------------- combat

## model.js:79.
static func max_health(skills: Dictionary, charm := false) -> int:
	return 5 + r(skills, "combat") + (1 if charm else 0) + (3 if r(skills, "guardian") > 0 else 0)


## game.js:411. The axe gear adds 1 only while the axe is the tool in hand.
static func melee_damage(skills: Dictionary, tool := "hand", gear_axe := false) -> int:
	return 1 + r(skills, "combat") + (1 if tool == "axe" and gear_axe else 0)


## bowStats (model.js:87). charge is seconds held.
static func bow(skills: Dictionary, charge: float, gear_bow := false) -> Dictionary:
	var power: float = min(1.0, max(0.0, charge) / (0.78 if r(skills, "quickdraw") > 0 else 1.2))
	return {
		"power": power, "range": 120.0 + power * 300.0, "speed": 220.0 + power * 220.0,
		"damage": 1.0 + power * 3.0 + (2.0 if gear_bow else 0.0) + r(skills, "combat") + (1.0 if r(skills, "quickdraw") > 0 else 0.0),
	}


static func full_charge_seconds(skills: Dictionary) -> float:
	return 0.78 if r(skills, "quickdraw") > 0 else 1.2


## game.js:470: seconds of protection after a hit.
static func safe_after_hit(skills: Dictionary) -> int:
	return 3 if r(skills, "guardian") > 0 else 2


## Hits and arrows to drop a creature with hp hit points. one_arrow_charge is the shortest
## hold on a 0.01 s grid that drops it with one arrow, or -1 when no hold can.
static func fight(hp: int, skills: Dictionary, gear_bow := false) -> Dictionary:
	var melee := melee_damage(skills)
	var full: float = bow(skills, 10.0, gear_bow).damage
	var tap: float = bow(skills, 0.0, gear_bow).damage
	var one := -1.0
	for k in range(0, 201):
		var t := k / 100.0
		if bow(skills, t, gear_bow).damage >= hp:
			one = t
			break
	return {"melee_hits": int(ceil(float(hp) / melee)), "full_arrows": int(ceil(hp / full)), "tap_arrows": int(ceil(hp / tap)), "one_arrow_charge": one}


# ---------------------------------------------------------------- crafting

## costFor (game.js:217): each amount × (1 − 0.1 × rank), rounded up, at least 1.
## A house service (Bronkings) keeps its price.
static func craft_cost(cost: Dictionary, skills: Dictionary, service := false) -> Dictionary:
	if service:
		return cost.duplicate()
	var out := {}
	for k in cost:
		out[k] = max(1, int(ceil(int(cost[k]) * (1.0 - 0.1 * r(skills, "craft")))))
	return out


static func units(cost: Dictionary) -> int:
	var n := 0
	for k in cost:
		n += int(cost[k])
	return n


## cook and craftItem (model.js:85, :140): a slab recipe makes twice its quantity.
static func slabs_per_smelt(skills: Dictionary, quantity := 1) -> int:
	return quantity * (2 if r(skills, "mason") > 0 else 1)


## game.js:277, :316: seconds of fuel from 1 wood; game.js:315 shows it in minutes.
static func fuel_seconds_per_wood(skills: Dictionary) -> int:
	return 120 * (2 if r(skills, "smelter") > 0 else 1)


static func fuel_minutes_text(skills: Dictionary) -> int:
	return 4 if r(skills, "smelter") > 0 else 2


# ---------------------------------------------------------------- gathering

## game.js:351. Berries, herbs and cactus always take 3. gear: "", "axe" or "pickaxe"
## (the reinforced tool), which adds 1 on its own resource. The tool in hand is not read here.
static func resource_hit(type: String, skills: Dictionary, gear := "") -> int:
	if type in ["berries", "herbs", "cactus"]:
		return 3
	return 1 + r(skills, "gather") + (1 if type == "wood" and gear == "axe" else 0) + (1 if type in ["stone", "ironOre", "copperOre"] and gear == "pickaxe" else 0)


static func hits_to_fell(type: String, skills: Dictionary, gear := "") -> int:
	var hp := RESOURCE_HP
	var hits := 0
	while hp > 0:
		hp -= resource_hit(type, skills, gear)
		hits += 1
	return hits


## game.js:352: wood 5, stone 4, everything else 3, + Metsa sõber rank, + 2 wood with Puuraidur.
static func resource_yield(type: String, skills: Dictionary) -> int:
	return (5 if type == "wood" else 4 if type == "stone" else 3) + r(skills, "gather") + (2 if type == "wood" and r(skills, "logger") > 0 else 0)


## game.js:350.
static func stump_wood(skills: Dictionary) -> int:
	return 3 if r(skills, "logger") > 0 else 2


## game.js:511.
static func fish_per_catch(skills: Dictionary) -> int:
	return 2 if r(skills, "angler") > 0 else 1


## canStep while jumping (model.js:124): the highest level a jump from `origin` may land on.
## GAME-004 owns the full step rule; this is the Leap number only.
static func jump_ceiling(origin: int, skills: Dictionary) -> int:
	return origin + 1 + r(skills, "leap")


# ---------------------------------------------------------------- Nups

## slowed (game.js:474): Nups is a friend, follows, is in the same place (cave or outside)
## and is closer than 100 px, or 160 px with Täheudu.
static func slow_radius(skills: Dictionary) -> int:
	return 160 if r(skills, "frost") > 0 else 100


static func nups_slows(skills: Dictionary, friend: bool, following: bool, same_place: bool, distance: float) -> bool:
	return friend and following and same_place and distance < slow_radius(skills)


## moveEnemy (game.js:475): zombies, bats, skeletons and trolls. Täheleiutaja rank sets the
## factor 0.60 − 0.08 × rank, at least 0.25.
static func enemy_speed(base: float, slowed: bool, skills: Dictionary) -> float:
	return base * (max(0.25, 0.6 - 0.08 * r(skills, "star")) if slowed else 1.0)


## Animals (game.js:645): slowed is a fixed 0.45. No skill rank changes it.
static func animal_speed(type: String, chasing: bool, slowed: bool) -> float:
	return (((73.0 if type == "wolf" else 55.0) if chasing else 22.0)) * (0.45 if slowed else 1.0)


## game.js:476: Nups works only while not following, outside, within 120 px of a nest.
static func nest_works(nups_in_cave: bool, distance_to_nest: float) -> bool:
	return not nups_in_cave and distance_to_nest < 120.0


static func nest_interval(skills: Dictionary) -> float:
	return 35.0 / (1.0 + r(skills, "star") * 0.5)


static func nest_berries(skills: Dictionary) -> int:
	return 4 if r(skills, "helper") > 0 else 2


## The browser adds each frame's dt and sets the counter to 0 when it passes the interval,
## so frame rate changes the count. Run here at a fixed frame rate.
static func nest_run(skills: Dictionary, seconds: float, fps := 60) -> Dictionary:
	var work := 0.0
	var deliveries := 0
	var dt := 1.0 / fps
	var interval := nest_interval(skills)
	for f in range(int(round(seconds * fps))):
		work += dt
		if work >= interval:
			work = 0.0
			deliveries += 1
	return {"deliveries": deliveries, "berries": deliveries * nest_berries(skills)}


# ---------------------------------------------------------------- the trial

## The context of the moment. Missing keys count as false.
##   bow, rod, furnace, fire: built or owned; nups: befriended; nups_following;
##   nest: built; charm, gear_axe, gear_pickaxe, gear_bow: reinforced gear.
static func flag(ctx: Dictionary, k: String) -> bool:
	return bool(ctx.get(k, false))


## What has to exist before a skill's effect can show (DESIGN-006, from the source above).
## An empty list means the effect works as soon as the skill is learned.
static func needs(id: String, ctx: Dictionary) -> Array:
	var out := []
	match id:
		"quickdraw":
			if not flag(ctx, "bow"):
				out.append("bow")
		"mason":
			if not flag(ctx, "furnace"):
				out.append("furnace")
		"smelter":
			if not (flag(ctx, "fire") or flag(ctx, "furnace")):
				out.append("fire_or_furnace")
		"angler":
			if not flag(ctx, "rod"):
				out.append("rod")
		"star":
			if not flag(ctx, "nups"):
				out.append("nups")
			elif not flag(ctx, "nups_following") and not flag(ctx, "nest"):
				out.append("nups_following_or_nest")
		"frost":
			if not flag(ctx, "nups"):
				out.append("nups")
			if not flag(ctx, "nups_following"):
				out.append("nups_following")
		"helper":
			if not flag(ctx, "nups"):
				out.append("nups")
			if not flag(ctx, "nest"):
				out.append("nest")
			if flag(ctx, "nups_following"):
				out.append("nups_waiting")
	return out


## The numbers the trial measures. Keys are stable; the PC can compute the same keys.
static func probe(skills: Dictionary, ctx: Dictionary = {}) -> Dictionary:
	var gear_bow := flag(ctx, "gear_bow")
	var wolf := fight(CREATURE_HP.wolf, skills, gear_bow)
	var bear := fight(CREATURE_HP.bear, skills, gear_bow)
	var tree_gear := "axe" if flag(ctx, "gear_axe") else ""
	var stone_gear := "pickaxe" if flag(ctx, "gear_pickaxe") else ""
	return {
		"hearts": max_health(skills, flag(ctx, "charm")),
		"safe_after_hit_s": safe_after_hit(skills),
		"melee_damage": melee_damage(skills),
		"zombie_hits": fight(CREATURE_HP.zombie, skills).melee_hits,
		"wolf_hits": wolf.melee_hits,
		"bow_full_charge_s": full_charge_seconds(skills),
		"bow_full_damage": bow(skills, 10.0, gear_bow).damage,
		"bow_tap_damage": bow(skills, 0.0, gear_bow).damage,
		"wolf_arrows": wolf.full_arrows,
		"bear_arrows": bear.full_arrows,
		"wolf_one_arrow_charge_s": wolf.one_arrow_charge,
		"tree_hits": hits_to_fell("wood", skills, tree_gear),
		"tree_wood": resource_yield("wood", skills),
		"stump_wood": stump_wood(skills),
		"stone_hits": hits_to_fell("stone", skills, stone_gear),
		"stone_yield": resource_yield("stone", skills),
		"berries_yield": resource_yield("berries", skills),
		"ore_yield": resource_yield("ironOre", skills),
		"cost_axe": units(craft_cost(RECIPES.axe, skills)),
		"cost_bag": units(craft_cost(RECIPES.bag, skills)),
		"cost_furnace": units(craft_cost(RECIPES.furnace, skills)),
		"cost_boat": units(craft_cost(RECIPES.boat, skills)),
		"slabs_per_smelt": slabs_per_smelt(skills),
		"fuel_s_per_wood": fuel_seconds_per_wood(skills),
		"fish_per_catch": fish_per_catch(skills),
		"jump_ceiling_from_0": jump_ceiling(0, skills),
		"zombie_speed_near_nups": enemy_speed(ZOMBIE_SPEED, true, skills),
		"wolf_speed_near_nups": animal_speed("wolf", true, true),
		"slow_radius": slow_radius(skills),
		"nest_interval_s": nest_interval(skills),
		"nest_berries": nest_berries(skills),
		"nest_berries_10min": nest_run(skills, 600.0).berries,
	}


## The probes a purchase changes: [{probe, before, after}] in probe order.
static func trace(before: Dictionary, after: Dictionary, ctx: Dictionary = {}) -> Array:
	var a := probe(before, ctx)
	var b := probe(after, ctx)
	var out := []
	for k in a:
		if a[k] != b[k]:
			out.append({"probe": k, "before": a[k], "after": b[k]})
	return out
