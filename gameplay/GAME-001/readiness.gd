extends RefCounted
## GAME-001 crafting readiness.
##
## One reason string for a crafting, smelting or cooking recipe. The recipe
## row, the details panel, focus moves and confirm all show this same result.
## Build and home recipes keep their own flow and do not use this script.
##
## state must answer two questions:
##   recipe_reason(id: String, context: Dictionary) -> String
##       "" when the prerequisites are met, otherwise the message to show.
##   can_craft(id: String, context: Dictionary) -> bool
##       true when the craft would succeed now, including room in the bag
##       after paying, crafted limits and special output quantities.
##
## Returns "" when the recipe can be made now. Otherwise returns the
## prerequisite message unchanged, or FULL_BAG when only can_craft says no.
## Reads only: it never pays, never writes to state and never edits context.

const FULL_BAG := "Seljakott on täis. Tee ruumi või kasuta hoiukasti."


static func reason(state, id: String, context: Dictionary) -> String:
	var prerequisite: String = state.recipe_reason(id, context)
	if prerequisite != "":
		return prerequisite
	if state.can_craft(id, context):
		return ""
	return FULL_BAG
