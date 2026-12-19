"""Writes combat_scenarios.json, the input list both recorders replay.

Run from anywhere: python3 gameplay/GAME-004D/fixtures/make_scenarios.py
Positions are browser pixels (32 per tile). Frame numbers count from 0; an input
listed for frame f arrives before frame f is updated. Pad buttons use the
standard mapping the browser reads: 0 A, 1 B, 2 X, 3 Y, 4 LB, 5 RB, 6 LT, 7 RT,
8 View, 9 Menu, 12 to 15 the D-pad. Axes are left x, left y, right x, right y.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WOLF = (1280, 1024)          # the early wolf's home, tile (40, 32)
SPAWN_IN_CAVE = (1024, 880)  # dungeonSpawn (32, 29) minus 48 px in y
BOW = ["hand", "axe", "bow"]


def tap(f, code="Space", hold=2):
    return [{"f": f, "do": "keydown", "code": code}, {"f": f + hold, "do": "keyup", "code": code}]


def wolf(x=WOLF[0], y=WOLF[1], **kw):
    d = {"type": "wolf", "x": x, "y": y, "homeX": WOLF[0], "homeY": WOLF[1]}
    d.update(kw)
    return d


S = []


def add(id, about, frames, setup, events=(), fps=60, every=6):
    S.append({"id": id, "about": about, "fps": fps, "frames": frames, "every": every,
              "setup": setup, "events": sorted(events, key=lambda e: e["f"])})


# ---------- wolf: contact, immunity, defeat and morning ----------
for fps, every in ((60, 6), (30, 3), (144, 12)):
    add("wolf_bites_until_defeat_%dfps" % fps,
        "Simm stands 100 px west of the early wolf with the hand and 5 hearts and never moves.",
        int(fps * 16), {"player": [1180, 1024], "animals": [wolf()]}, fps=fps, every=every)

add("wolf_melee_hand",
    "Hand swings every 0.4 s at a chasing wolf: 4 hits of 1, knockback 12 px along the aim, loot on the ground, 8 XP.",
    360, {"player": [1180, 1024], "aim": [1, 0], "animals": [wolf()]},
    [e for k in range(8) for e in tap(30 + 24 * k)])

add("wolf_bow_full_charge_keyboard",
    "Space held 1.2 s (72 frames) and released at a wolf 280 px away: power 1, range 420, one arrow of 4 kills it.",
    150, {"player": [1000, 1024], "aim": [1, 0], "tools": BOW, "tool": "bow", "animals": [wolf()]},
    tap(10, hold=72))

add("wolf_bow_taps_four_arrows",
    "Four Space taps 4 frames apart with the bow at a chasing wolf: four short arrows, up to three in the air at once, all four hit.",
    120, {"player": [1180, 1024], "aim": [1, 0], "tools": BOW, "tool": "bow", "animals": [wolf()]},
    [e for k in range(4) for e in tap(10 + 4 * k, hold=1)])

add("wolf_bow_held_key_repeat",
    "Space held with key repeat events: repeats are ignored, so one charge and one arrow.",
    120, {"player": [1000, 1024], "aim": [1, 0], "tools": BOW, "tool": "bow", "animals": [wolf()]},
    [{"f": 10, "do": "keydown", "code": "Space"}] + [{"f": f, "do": "keydown", "code": "Space", "repeat": True} for f in range(20, 70, 5)]
    + [{"f": 70, "do": "keyup", "code": "Space"}])

add("arrow_target_dies_before_impact",
    "Two arrows 4 frames apart at a wolf with 1 health and a rabbit 60 px behind it: the first kills the wolf, the second flies on.",
    90, {"player": [1180, 1024], "aim": [1, 0], "tools": BOW, "tool": "bow",
         "animals": [wolf(1250, 1024, hp=1), {"type": "rabbit", "x": 1310, "y": 1024, "dir": 0, "timer": 5}]},
    tap(10, hold=30) + tap(44, hold=1))

add("arrow_knockback_follows_current_aim",
    "A short arrow is in flight east; Simm turns south with the arrow keys before it lands, and the wolf is pushed south.",
    60, {"player": [1180, 1024], "aim": [1, 0], "tools": BOW, "tool": "bow", "animals": [wolf(1240, 1024)]},
    tap(2, hold=1) + [{"f": 5, "do": "keydown", "code": "ArrowDown"}, {"f": 30, "do": "keyup", "code": "ArrowDown"}])

add("wolf_melee_held_key_repeat",
    "Hand, Space held 1 s at a wolf in reach with key repeat events every 2 frames: repeats are ignored, so one swing.",
    180, {"player": [1180, 1024], "aim": [1, 0], "animals": [wolf()]},
    [{"f": 60, "do": "keydown", "code": "Space"}] + [{"f": f, "do": "keydown", "code": "Space", "repeat": True} for f in range(62, 122, 2)]
    + [{"f": 122, "do": "keyup", "code": "Space"}])

add("bow_aim_holds_while_charging",
    "Simm walks north and back south while charging the bow: walking does not turn the aim during a charge, so the arrow flies east.",
    120, {"player": [1100, 1024], "aim": [1, 0], "tools": BOW, "tool": "bow", "animals": [wolf()]},
    [{"f": 10, "do": "keydown", "code": "Space"}, {"f": 20, "do": "keydown", "code": "ArrowUp"}, {"f": 30, "do": "keyup", "code": "ArrowUp"},
     {"f": 30, "do": "keydown", "code": "ArrowDown"}, {"f": 40, "do": "keyup", "code": "ArrowDown"}, {"f": 50, "do": "keyup", "code": "Space"}])

add("arrow_grazes_rabbit_20fps",
    "At 20 fps a full-charge arrow passes 19.5 px from a rabbit. Each 22 px frame of flight is tested in 4 steps of 5.5 px, so it hits.",
    50, {"player": [1000, 1024], "aim": [1, 0], "tools": BOW, "tool": "bow",
         "animals": [{"type": "rabbit", "x": 1136.25, "y": 1043.5, "dir": 0, "timer": 5}]},
    [{"f": 2, "do": "keydown", "code": "Space"}, {"f": 32, "do": "keyup", "code": "Space"}], fps=20, every=2)

# ---------- pad routes ----------
add("pad_route_bow",
    "Pad: left stick toward the wolf, right stick aims east, RT held 1 s and released, then two X taps with the bow.",
    240, {"player": [960, 1024], "aim": [0, 1], "tools": BOW, "tool": "bow", "animals": [wolf()]},
    [{"f": 0, "do": "pad", "axes": [0.625, 0, 0, 0]},
     {"f": 30, "do": "pad", "axes": [0, 0, 1, 0]},
     {"f": 40, "do": "pad", "buttons": [7], "axes": [0, 0, 1, 0]},
     {"f": 100, "do": "pad", "axes": [0, 0, 1, 0]},
     {"f": 110, "do": "pad", "buttons": [2], "axes": [0, 0, 1, 0]},
     {"f": 112, "do": "pad", "axes": [0, 0, 1, 0]},
     {"f": 120, "do": "pad", "buttons": [2], "axes": [0, 0, 1, 0]},
     {"f": 122, "do": "pad", "axes": [0, 0, 0, 0]}])

add("pad_route_melee",
    "Pad with the axe: RT held for 1 s swings once, X swings, LB and RB change tools, the left stick walks away.",
    240, {"player": [1200, 1024], "aim": [1, 0], "tools": ["hand", "axe", "pickaxe"], "tool": "axe", "gear": {"axe": True},
          "animals": [wolf()]},
    [{"f": 10, "do": "pad", "buttons": [7]},
     {"f": 70, "do": "pad"},
     {"f": 80, "do": "pad", "buttons": [2]},
     {"f": 82, "do": "pad"},
     {"f": 104, "do": "pad", "buttons": [2]},
     {"f": 106, "do": "pad"},
     {"f": 120, "do": "pad", "buttons": [5]},
     {"f": 122, "do": "pad"},
     {"f": 130, "do": "pad", "buttons": [4]},
     {"f": 132, "do": "pad", "axes": [-1, 0, 0, 0]},
     {"f": 200, "do": "nopad"}])

# ---------- interruptions ----------
add("menu_interrupts_charge_keyboard",
    "Space held, Escape opens the pause menu, Space released while paused, menu closed: no arrow; a new press then shoots.",
    150, {"player": [1000, 1024], "aim": [1, 0], "tools": BOW, "tool": "bow", "animals": [wolf()]},
    [{"f": 10, "do": "keydown", "code": "Space"}, {"f": 40, "do": "keydown", "code": "Escape"},
     {"f": 50, "do": "keyup", "code": "Space"}, {"f": 50, "do": "keyup", "code": "Escape"},
     {"f": 70, "do": "close"}] + tap(90, hold=20))

add("menu_interrupts_charge_pad",
    "RT held, View opens the bag, B closes it while RT is still held, RT released: no arrow; a new RT press shoots.",
    160, {"player": [1000, 1024], "aim": [1, 0], "tools": BOW, "tool": "bow", "animals": [wolf()]},
    [{"f": 10, "do": "pad", "buttons": [7]},
     {"f": 40, "do": "pad", "buttons": [7, 8]},
     {"f": 42, "do": "pad", "buttons": [7]},
     {"f": 60, "do": "pad", "buttons": [7, 1]},
     {"f": 62, "do": "pad", "buttons": [7]},
     {"f": 90, "do": "pad"},
     {"f": 100, "do": "pad", "buttons": [7]},
     {"f": 130, "do": "pad"}])

add("tool_change_and_blur_clear_charge",
    "Charge cancelled by Digit1 (hand) and, on a second try, by the window losing focus: no arrow either time.",
    120, {"player": [1000, 1024], "aim": [1, 0], "tools": BOW, "tool": "bow", "animals": [wolf()]},
    [{"f": 10, "do": "keydown", "code": "Space"}, {"f": 30, "do": "keydown", "code": "Digit1"}, {"f": 32, "do": "keyup", "code": "Digit1"},
     {"f": 40, "do": "keyup", "code": "Space"}, {"f": 50, "do": "keydown", "code": "Digit4"}, {"f": 52, "do": "keyup", "code": "Digit4"},
     {"f": 60, "do": "keydown", "code": "Space"}, {"f": 80, "do": "blur"}, {"f": 90, "do": "keyup", "code": "Space"}])

add("scene_change_cave_clears",
    "An arrow in flight and a second charge in progress when Simm enters the cave: both are gone.",
    100, {"player": [1000, 1024], "aim": [1, 0], "tools": BOW + ["pickaxe", "torch"], "tool": "bow"},
    tap(10, hold=30) + [{"f": 45, "do": "keydown", "code": "Space"}, {"f": 60, "do": "enter_cave"}, {"f": 70, "do": "keyup", "code": "Space"}])

add("scene_change_house",
    "Charge, enter the house (cleared); shoot inside; leave the house while that arrow flies.",
    120, {"player": [1000, 1024], "aim": [1, 0], "tools": BOW, "tool": "bow"},
    [{"f": 5, "do": "keydown", "code": "Space"}, {"f": 20, "do": "enter_house"}, {"f": 25, "do": "keyup", "code": "Space"}]
    + tap(40, hold=1) + [{"f": 44, "do": "leave_house"}])

add("defeat_in_cave_with_arrow_in_flight",
    "In the cave at 1 heart, a short arrow flies west, a bat bites, Simm is defeated; the arrow waits through the overlay and then flies on.",
    300, {"scene": "cave", "player": list(SPAWN_IN_CAVE), "health": 1, "invulnerable": 0.5, "aim": [-1, 0], "tools": BOW, "tool": "bow",
          "batPos": [[1, 1024, 898], [0, 860, 880]], "batHp": [[0, 1]]},
    tap(0, hold=6), every=3)

add("resume_at_one_heart",
    "One heart, just bitten (2 s of protection), wolf chasing 30 px away; the game is saved and loaded at once.",
    240, {"player": [1180, 1024], "health": 1, "invulnerable": 2, "animals": [wolf(1210, 1024, chasing=True)]},
    [{"f": 0, "do": "save"}, {"f": 1, "do": "reload"}], every=3)

add("resume_at_one_heart_without_reload",
    "The same moment without saving and loading: the 2 s of protection runs out first.",
    240, {"player": [1180, 1024], "health": 1, "invulnerable": 2, "animals": [wolf(1210, 1024, chasing=True)]}, every=3)

add("resume_at_night",
    "Saved and loaded at night with 1 heart: start() puts four zombies 260 px away.",
    120, {"player": [1600, 700], "health": 1, "time": 320},
    [{"f": 0, "do": "save"}, {"f": 1, "do": "reload"}])

# ---------- cave enemy: bats ----------
add("bat_melee_and_reload",
    "Cave, hand: swings kill the nearest bats (1 cloth on the ground, 8 XP each); after a save and load every bat is back at full health.",
    300, {"scene": "cave", "player": [960, 700], "aim": [-1, 0]},
    tap(5) + tap(30) + tap(55) + [{"f": 120, "do": "save"}, {"f": 121, "do": "reload"}] + tap(130) + tap(155) + tap(180))

add("bat_bites_and_torch",
    "Cave: bats close in at 17 px/s and bite under 25 px; with the torch in hand they back away at 55 px/s.",
    480, {"scene": "cave", "player": [960, 760], "tools": ["hand", "axe", "pickaxe", "torch"], "tool": "hand"},
    [{"f": 240, "do": "keydown", "code": "Digit5"}, {"f": 242, "do": "keyup", "code": "Digit5"}], every=6)

add("bat_bow_two_hits",
    "Cave, bow: a deep bat with 2 health takes a short arrow, then a second.",
    150, {"scene": "cave", "player": [1024, 880], "aim": [1, 0], "tools": BOW, "tool": "bow", "batPos": [[3, 1110, 890]]},
    tap(5, hold=1) + tap(40, hold=1))

# ---------- skills, gear, Nups ----------
add("guardian_combat_axe",
    "Vapper seikleja 1 and Kindel süda: 9 hearts and 3 s of protection; the reinforced axe hits for 3 only while it is in hand.",
    420, {"player": [1200, 1024], "aim": [1, 0], "skills": {"combat": 1, "guardian": 1}, "gear": {"axe": True},
          "tools": ["hand", "axe"], "tool": "hand", "animals": [wolf()]},
    tap(60) + [{"f": 90, "do": "keydown", "code": "Digit2"}, {"f": 92, "do": "keyup", "code": "Digit2"}] + tap(100) + tap(130))

add("campfire_wolf_and_zombie",
    "A burning campfire: the zombie stays away, the wolf still bites.",
    420, {"player": [1200, 1024], "time": 310, "fires": [{"x": 37, "y": 31, "fuel": 100}],
          "animals": [wolf()], "zombies": [{"x": 1100, "y": 1024}]}, every=6)

add("nups_slows_wolf",
    "Nups follows Simm; the chasing wolf runs at 0.45 of 73 px/s inside 100 px of Nups at Täheleiutaja 2.",
    300, {"player": [1150, 1024], "skills": {"star": 2}, "alien": {"x": 1120, "y": 1040, "following": True}, "animals": [wolf()]},
    [{"f": 30, "do": "keydown", "code": "KeyA"}, {"f": 200, "do": "keyup", "code": "KeyA"}])

add("wolf_notices_at_150",
    "Simm stands 155 px from the wolf at home for 1 s, then steps 7 px closer: the wolf starts the chase only under 150 px.",
    150, {"player": [1125, 1024], "animals": [wolf()]},
    [{"f": 60, "do": "keydown", "code": "ArrowRight"}, {"f": 64, "do": "keyup", "code": "ArrowRight"}])

add("bear_home_range_125",
    "Simm stands 127 px from a bear's home for 1 s, then steps 7 px closer: the bear chases only while Simm is under 125 px from its home.",
    240, {"player": [1153, 1024], "animals": [{"type": "bear", "x": 1280, "y": 1024, "homeX": 1280, "homeY": 1024}]},
    [{"f": 60, "do": "keydown", "code": "ArrowRight"}, {"f": 64, "do": "keyup", "code": "ArrowRight"}])

add("outrun_wolf",
    "Simm walks west at 105 px/s from a chasing wolf at 73 px/s; the chase stops past 350 px and the wolf walks home at 22 px/s.",
    900, {"player": [1180, 1024], "animals": [wolf()]},
    [{"f": 0, "do": "keydown", "code": "KeyA"}, {"f": 520, "do": "keyup", "code": "KeyA"}], every=10)

add("peace_wolf_and_troll",
    "A peace potion running: the wolf turns home, the troll within 210 px still walks in and bites.",
    300, {"player": [1200, 1024], "effects": {"peace": 30},
          "animals": [wolf(), {"type": "troll", "x": 1200, "y": 900}]}, every=6)

add("sheltered_skeleton_and_wolf",
    "Sheltered: the skeleton stands still and nobody bites; the wolf still walks up to Simm.",
    240, {"player": [1200, 1024], "sheltered": True,
          "animals": [wolf(), {"type": "skeleton", "x": 1200, "y": 900}]}, every=6)

add("rabbit_beside_wolf",
    "A rabbit closer than the wolf takes the swing; its meat goes straight to the bag.",
    120, {"player": [1200, 1024], "aim": [1, 0],
          "animals": [wolf(1260, 1024), {"type": "rabbit", "x": 1220, "y": 1040, "dir": 0, "timer": 5}]},
    tap(2))

add("rabbit_full_bag",
    "Full bag (2 slots used of 2): the rabbit's meat lands on the ground with the full-bag toast.",
    60, {"player": [1200, 1024], "aim": [1, 0], "bagSlots": 2, "inventory": {"wood": 20, "stone": 20},
          "animals": [{"type": "rabbit", "x": 1220, "y": 1024, "dir": 0, "timer": 5}]},
    tap(2))

add("dusk_zombies",
    "Dusk: four zombies appear 260 px around Simm, walk in at 23 px/s and bite.",
    780, {"player": [1600, 700], "time": 299.9}, every=12)

add("dawn_clears_zombies",
    "Dawn: zombies vanish, 20 XP for the night.",
    30, {"player": [1600, 700], "time": 359.95, "zombies": [{"x": 1700, "y": 700}, {"x": 1600, "y": 800}]}, every=1)

add("zombie_hits",
    "A zombie with 2 health: two hand swings kill it, 2 cloth and 1 bone on the ground.",
    120, {"player": [1600, 700], "time": 310, "aim": [1, 0], "zombies": [{"x": 1640, "y": 700}]},
    tap(2) + tap(30))

doc = {"about": "GAME-004D combat scenarios. Written by fixtures/make_scenarios.py; replayed by fixtures/browser_combat.mjs and tests/run_tests.gd.",
       "scenarios": S}
with open(os.path.join(HERE, "combat_scenarios.json"), "w") as f:
    json.dump(doc, f, indent=1)
    f.write("\n")
print(len(S), "scenarios")
