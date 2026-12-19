"""Writes production_scenarios.json, the input list both recorders replay.

Run from anywhere: python3 gameplay/GAME-005B/fixtures/make_scenarios.py
Positions are browser pixels (32 per tile) on the real 0.6 map near the camp.
Frame numbers count from 0; an input listed for frame f arrives before frame f
is updated. Pad buttons use the standard mapping the browser reads: 0 A, 1 B,
2 X, 3 Y, 4 LB, 5 RB, 6 LT, 7 RT, 8 View, 9 Menu, 12 to 15 the D-pad. Axes
are left x, left y, right x, right y.

Each place below has exactly one thing in reach, so the target choice of
GAME-004B does not decide anything here.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GARDEN = (28, 33)          # tile; centre (912, 1072)
FIRE = (34, 33)            # tile; centre (1104, 1072)
FURNACE = (36, 33)         # tile; centre (1168, 1072)
CHEST = (32, 35)           # tile; centre (1040, 1136), 73 px from AT_FIRE
FAR_FIRE = (20, 40)        # tile; an outdoor fire out of reach that still burns
ROOM_FIRE = (4, 4)         # tile in the test room; centre (144, 144)
AT_GARDEN = (912, 1100)    # 28 px from the bed (garden reach 42 px, game.js:369)
AT_FIRE = (1104, 1100)     # 28 px from the fire (station reach 48 px, game.js:374)
AT_FURNACE = (1168, 1100)  # 28 px from the furnace, 70 px from the fire
AT_REST = (940, 950)       # 16 px from the camp rest spot (937, 934), reach 35 px
IN_ROOM = (144, 180)       # 36 px from the room fire (indoor reach 45 px, game.js:621)


def pad(f, buttons, hold=2):
    return [{"f": f, "do": "pad", "buttons": buttons}, {"f": f + hold, "do": "pad", "buttons": []}]


def stick(f, axes, frames):
    return [{"f": f, "do": "pad", "buttons": [], "axes": axes}, {"f": f + frames, "do": "pad", "buttons": []}]


def key(f, code, hold=2):
    return [{"f": f, "do": "keydown", "code": code}, {"f": f + hold, "do": "keyup", "code": code}]


def bed(crop=None, planted=None, at=GARDEN):
    b = {"type": "garden", "x": at[0], "y": at[1]}
    if crop:
        b["crop"] = crop
        b["planted"] = planted
    return b


def station(kind, fuel, at, room=False):
    b = {"type": kind, "x": at[0], "y": at[1], "fuel": fuel}
    if room:
        b["room"] = "test-room"
    return b


S = []


def add(id, about, frames, setup, events=(), every=6, fps=60):
    S.append({"id": id, "about": about, "fps": fps, "frames": frames, "every": every,
              "setup": setup, "events": sorted(events, key=lambda e: e["f"])})


A, B, MENU, LT, RT, UP, DOWN = [0], [1], [9], [6], [7], [12], [13]

add("pad_garden_route",
    "Controller only: walk to an empty bed, A opens it, D-pad down to potato, A plants, A on the unripe bed "
    "closes the menu, play on until the potato is ripe, A opens, A harvests, B closes.",
    14560, {"player": [912, 1160], "buildings": [bed()]},
    stick(5, [0, -1, 0, 0], 30) + pad(40, A) + pad(50, DOWN) + pad(60, A) + pad(70, A)
    + pad(14500, A) + pad(14510, A) + pad(14520, B), every=120)

add("keys_garden_route",
    "Keyboard only: W to the bed, E opens it, two arrow downs to berries, E does nothing inside the menu, "
    "Enter plants, Escape closes, play on until ripe, E opens, Enter harvests, Escape closes.",
    12760, {"player": [912, 1160], "buildings": [bed()]},
    key(5, "KeyW", 30) + key(40, "KeyE") + key(50, "ArrowDown") + key(56, "ArrowDown") + key(62, "KeyE")
    + key(68, "Enter") + key(74, "Escape") + key(12700, "KeyE") + key(12710, "Enter") + key(12720, "Escape"), every=120)

add("menu_open_freezes",
    "A growing carrot and a burning fire while the garden menu stays open for 30 s: both clocks stop until B.",
    2400, {"player": list(AT_GARDEN), "worldAge": 0, "buildings": [bed("carrot", 0), station("fire", 100, FAR_FIRE)]},
    pad(10, A) + pad(1810, B), every=30)

add("rest_jumps_crops_not_fuel",
    "Rest at the camp spot at 100 s: the carrot's clock jumps to the morning, the fire keeps its fuel.",
    300, {"player": list(AT_REST), "time": 100, "worldAge": 100,
          "buildings": [bed("carrot", 50), station("fire", 200, FAR_FIRE)]},
    pad(10, A), every=30)

add("dawn_in_play",
    "Play through the dawn at 360 s: the day turns, the night counts, the carrot and the fire carry on.",
    600, {"player": [940, 1100], "time": 355, "worldAge": 1795,
          "buildings": [bed("carrot", 1700), station("fire", 30, FAR_FIRE)]}, every=30)

add("defeat_freezes",
    "A defeat at 200 s: the defeat screen stops both clocks, A and E do nothing during it, the morning "
    "after it turns the day without moving the crop clock.",
    400, {"player": list(AT_GARDEN), "time": 200, "worldAge": 200,
          "buildings": [bed("carrot", 100), station("fire", 50, FAR_FIRE)]},
    [{"f": 30, "do": "hurt"}] + pad(40, A) + key(50, "KeyE"), every=6)

add("reload_last_save",
    "Plant with the pad, play 14 s, reload: the bed and fire come back as the last save had them. "
    "Then a window blur saves, and a reload right after loses nothing.",
    1100, {"player": list(AT_GARDEN), "worldAge": 0, "buildings": [bed(), station("fire", 100, FAR_FIRE)]},
    pad(10, A) + pad(20, A) + pad(30, B) + [{"f": 900, "do": "reload"}, {"f": 960, "do": "blur"},
                                            {"f": 1020, "do": "reload"}], every=30)

add("harvest_full_bag",
    "A ripe carrot with a full bag: 19 stacks of stone and 19 carrots. The 3 carrots would need a new "
    "stack, so the harvest is refused whole; the crop stays ripe and the menu stays open.",
    60, {"player": list(AT_GARDEN), "worldAge": 1000, "inventory": {"stone": 380, "carrot": 19},
         "buildings": [bed("carrot", 0)]},
    pad(10, A) + pad(20, A) + pad(30, B))

add("harvest_exact_fit",
    "A ripe carrot with 19 stacks of stone and 17 carrots: the 3 carrots fill the last stack to 20. "
    "The menu reopens on the crop list with carrot focused, so a second A plants carrot again.",
    60, {"player": list(AT_GARDEN), "worldAge": 1000, "inventory": {"stone": 380, "carrot": 17},
         "buildings": [bed("carrot", 0)]},
    pad(10, A) + pad(20, A) + pad(30, A) + pad(40, B))

add("interrupted_harvest",
    "Ripe magic flowers: A opens, B closes without harvesting, walk away and back, A opens, Menu closes, "
    "A opens, A harvests, B closes.",
    200, {"player": list(AT_GARDEN), "worldAge": 1000, "buildings": [bed("magicFlower", 0)]},
    pad(10, A) + pad(20, B) + stick(30, [0, 1, 0, 0], 40) + stick(80, [0, -1, 0, 0], 40)
    + pad(130, A) + pad(140, MENU) + pad(150, A) + pad(160, A) + pad(170, B))

add("cook_pad_route",
    "Controller only at an empty fire: walk up, A opens with the fuel button focused, A adds wood, down to "
    "roast, A twice cooks two roasts, a third A is refused for meat, down to baked potato, A cooks it, RT "
    "twice through the filters, B, A reopens, D-pad held down repeats, B.",
    240, {"player": [1104, 1160], "inventory": {"wood": 2, "meat": 2, "potato": 1},
          "buildings": [station("fire", 0, FIRE)]},
    stick(5, [0, -1, 0, 0], 30) + pad(40, A) + pad(50, A) + pad(60, DOWN) + pad(70, A) + pad(80, A)
    + pad(90, A) + pad(100, DOWN) + pad(110, A) + pad(120, RT) + pad(130, RT) + pad(140, B) + pad(150, A)
    + pad(160, DOWN, hold=40) + pad(210, B))

add("cook_keys_route",
    "Keyboard at a fire with 30 s of fuel and no wood: E opens on roast, Space cooks it, three arrow downs "
    "to cooked fish, Enter cooks it, PageDown and PageUp change the filter, Escape closes.",
    100, {"player": list(AT_FIRE), "inventory": {"meat": 1, "fish": 1}, "buildings": [station("fire", 30, FIRE)]},
    key(10, "KeyE") + key(20, "Space") + key(30, "ArrowDown") + key(36, "ArrowDown") + key(42, "ArrowDown")
    + key(50, "Enter") + key(60, "PageDown") + key(70, "PageUp") + key(80, "Escape"))

add("cook_full_bag",
    "A roast with a full bag: 19 stacks of stone and 20 meat. The meat is paid, the roast needs a new "
    "stack, so everything is put back: no roast, no fuel spent, no XP.",
    50, {"player": list(AT_FIRE), "inventory": {"stone": 380, "meat": 20}, "buildings": [station("fire", 50, FIRE)]},
    pad(10, A) + pad(20, A) + pad(30, B))

add("cook_from_chest",
    "19 stacks of stone and no meat in the bag, 3 meat in a chest 73 px away: two roasts are cooked from "
    "the chest's meat and fill the last bag stack.",
    60, {"player": list(AT_FIRE), "inventory": {"stone": 380},
         "buildings": [station("fire", 50, FIRE), {"type": "chest", "x": CHEST[0], "y": CHEST[1], "items": {"meat": 3}}]},
    pad(10, A) + pad(20, A) + pad(30, A) + pad(40, B))

add("furnace_skills",
    "Furnace with 3 s of fuel and the craft 3, smelter and mason skills: iron costs 2 ore, the smelt "
    "takes the fuel to 0, the next A is refused for fuel, up to the fuel button, A adds 240 s, D-pad held "
    "down repeats to glass, up to slab, A makes 2 slabs from 2 stone, B.",
    150, {"player": list(AT_FURNACE), "skills": {"craft": 3, "smelter": 1, "mason": 1},
          "inventory": {"ironOre": 4, "stone": 4, "wood": 1}, "buildings": [station("furnace", 3, FURNACE)]},
    pad(10, A) + pad(20, A) + pad(30, A) + pad(40, UP) + pad(50, A) + pad(60, DOWN, hold=40) + pad(110, UP)
    + pad(120, A) + pad(130, B))

add("interior_fire",
    "A fire inside a room and one outside, 50 s of fuel each: after 20 s the room fire still has 50 and "
    "the outdoor fire 30. E opens the room fire, Enter cooks a roast for 5 s of fuel, Escape closes.",
    1260, {"player": list(IN_ROOM), "scene": "house", "inventory": {"meat": 1},
           "buildings": [station("fire", 50, ROOM_FIRE, room=True), station("fire", 50, FAR_FIRE)]},
    key(1210, "KeyE") + key(1220, "Enter") + key(1230, "Escape"), every=30)

CHEST_EDGE = (30, 34)      # tile; centre (976, 1104)

add("garden_reach_edge",
    "Simm 42 px below the bed centre: E finds nothing (reach is under 42 px). One frame of walking up "
    "(1.75 px) and E opens the garden.",
    40, {"player": [912, 1114], "buildings": [bed()]},
    key(2, "KeyE") + key(10, "KeyW", hold=1) + key(20, "KeyE") + key(30, "Escape"))

add("fire_reach_edge",
    "Simm 48 px below the fire centre: E finds nothing (reach is under 48 px). One frame of walking up "
    "and E opens the fire.",
    40, {"player": [1104, 1120], "buildings": [station("fire", 50, FIRE)]},
    key(2, "KeyE") + key(10, "KeyW", hold=1) + key(20, "KeyE") + key(30, "Escape"))

add("chest_radius_edge",
    "A chest exactly 120 px away counts (model.js:129 uses <= 120): a roast is cooked from its meat. B, one "
    "frame of walking right puts it 121.75 px away, and the next roast is refused for missing meat.",
    80, {"player": [1096, 1104], "inventory": {"stone": 380},
         "buildings": [station("fire", 50, FIRE), {"type": "chest", "x": CHEST_EDGE[0], "y": CHEST_EDGE[1], "items": {"meat": 2}}]},
    pad(5, A) + pad(15, A) + pad(25, B) + key(35, "KeyD", hold=1) + pad(45, A) + pad(55, A) + pad(65, B))

add("cook_bag_before_chest",
    "1 meat in the bag and 2 in a nearby chest: the first roast takes the bag's meat, the second the "
    "chest's (model.js:131 pays from the bag first).",
    50, {"player": list(AT_FIRE), "inventory": {"meat": 1},
         "buildings": [station("fire", 50, FIRE), {"type": "chest", "x": CHEST[0], "y": CHEST[1], "items": {"meat": 2}}]},
    pad(5, A) + pad(15, A) + pad(25, A) + pad(35, B))

add("cook_full_bag_chest_refund",
    "A full bag (20 stacks of stone) and 3 meat in a nearby chest: the roast does not fit, so the meat "
    "taken from the chest is put back and no fuel or XP is spent.",
    40, {"player": list(AT_FIRE), "inventory": {"stone": 400},
         "buildings": [station("fire", 50, FIRE), {"type": "chest", "x": CHEST[0], "y": CHEST[1], "items": {"meat": 3}}]},
    pad(5, A) + pad(15, A) + pad(25, B))

add("stew_missing",
    "1 meat and 1 potato: the stew row says what is missing, in cost order, with the amount still needed.",
    40, {"player": list(AT_FIRE), "inventory": {"meat": 1, "potato": 1}, "buildings": [station("fire", 50, FIRE)]},
    pad(5, A) + pad(12, DOWN) + pad(18, DOWN) + pad(25, A) + pad(32, B))

add("furnace_missing_ore",
    "1 iron ore and no wood: nothing is ready, the disabled fuel button is not focusable, the focus starts "
    "on iron, and A says 1 ore is missing (the cost is 2).",
    30, {"player": list(AT_FURNACE), "inventory": {"ironOre": 1}, "buildings": [station("furnace", 50, FURNACE)]},
    pad(5, A) + pad(15, A) + pad(22, B))

add("menu_repeat_timing",
    "1000 frames a second, so the menu repeat is measured to the millisecond: D-pad down held from 20 ms "
    "moves at once, again after 260 ms and then every 85 ms until the last crop. Then the stick held at "
    "0.399 up does not move (it must be over 0.40) and at 0.401 up it does. Both values keep their side of "
    "0.40 as 32-bit floats, which is how Godot hands a stick value to the demo.",
    800, {"player": list(AT_GARDEN), "buildings": [bed()]},
    pad(5, A) + [{"f": 20, "do": "pad", "buttons": DOWN}, {"f": 560, "do": "pad", "buttons": []}]
    + stick(600, [0, -0.399, 0, 0], 50) + stick(700, [0, -0.401, 0, 0], 50) + pad(780, B), every=10, fps=1000)

add("autosave_edge",
    "64 frames a second, so dt is exact: the autosave runs on the frame its timer passes 10 s "
    "(game.js:522 uses > 10), which is the 641st frame, not the 640th.",
    700, {"player": list(AT_GARDEN), "buildings": [bed()]}, every=64, fps=64)

with open(os.path.join(HERE, "production_scenarios.json"), "w") as fh:
    json.dump({"about": "GAME-005B scenarios; see make_scenarios.py.", "scenarios": S}, fh, indent=1)
    fh.write("\n")
print(len(S), "scenarios")
