# Authoring source for gap_ledger.json, written by hand from the rows of
# gameplay/COVERAGE.md; build_gap_ledger.py turns it into the JSON.
# Each part: (what is left open, kind, refs or note).
R='rows'; H='here'; PC='pc'; ART='art'; FAM='family'; DES='design'; MEA='measure'; LIM='limit'; OPEN='open'
E={}
E['G3-10']=[('a stop inside a real save write', PC, 'the stop is a mock dry run; an interrupted write to disk needs the PC save code')]
E['G3-20']=[('the return landmark dependency for DESIGN-014', DES, 'a design input recorded for DESIGN-014, not a 0.6 rule')]
E['G3-21']=[('mine return landmarks, built', DES, 'DESIGN-014 offers two landmark treatments and an A/B test; Codex and the family choose before anything is built')]
E['G3-22']=[("0.6's routes into the regions", R, ['G6-98','G6-99']),
            ('new biome routes', DES, 'DESIGN-004 navigation research; no 0.6 rule to port')]
E['G3-23']=[("the cave hall's walls, exit and chests in 0.6", R, ['G6-59','G6-63','G6-103','G6-104','G6-105']),
            ('what "dungeon gaps" means', OPEN, 'not defined in AFTER_ART.md or a brief; Codex to define')]
E['G4-12']=[('an axis at exactly 0.18 in float32', LIM, 'the README explains the float32 difference; the rule itself passes')]
E['G4-17']=[('world scale, collision shapes and the height of one level', PC, 'left to the PC by the brief at cea9dfa')]
E['G4-18']=[('walls and furniture blocking inside a room', R, ['G6-60','G6-108']),
            ('no heights inside a room', R, ['G6-97']),
            ('entering, floors and the room identity', R, ['G5C-19','G5C-20','G5C-21']),
            ("room items' and the way out's ranges", R, ['G5C-01','G5B-01']),
            ('the choice among several targets (shared chooseTarget)', R, ['G4B-01','G4B-04','G4B-06']),
            ('a drop inside a room as a target (under 40 px)', OPEN, 'no package replays a drop in a room; a GAME-005C revision or a later GAME-007 slice')]
E['G4-19']=[('outside, caves and the boat', R, ['G4B-01..G4B-12']),
            ('rooms', R, ['G5C-01','G5B-01']),
            ('a drop inside a room', OPEN, 'as G4-18')]
E['G4-20']=[('the prompts and what A, E and X do', R, ['G4B-11','G4B-13']),
            ('fishing', R, ['G6-74..G6-79']),
            ('the bow charge', R, ['G4D-01','G4D-02','G4D-05','G4D-14']),
            ('build mode', R, ['G5C-22..G5C-30'])]
E['G4-21']=[('the speed potion in play: walking 1.5 times as fast for its seconds', OPEN, 'only the factor is tested; the HUD line is G7-32; a later slice with the potion route'),
            ("the potion's HUD line", R, ['G7-32'])]
E['G4-22']=[('the skill tab and the skill numbers', R, ['G4C-01..G4C-19']),
            ('the other menu tabs', R, ['G7-20','G7-23','G7-61']),
            ('the HUD', R, ['G7-30..G7-39']),
            ('the save file', R, ['G7-01','G7-02','G7-13'])]
E['G4-23']=[('enemies, weapons, damage and defeat on a stand-in arena', R, ['G4D-01..G4D-16']),
            ('real terrain', R, ['G6-59','G6-94','G6-97']),
            ('resources', R, ['G4C-15','G4B-08']),
            ('menus', R, ['G7-20','G7-23','G5B-20..G5B-23'])]
E['G4-24']=[('Nups: meteor, greeting, commands, following, nest work and saves', R, ['G4E-01..G4E-26'])]
E['G4B-16']=[("room items' and the way out's ranges", R, ['G5C-01','G5B-01']),
             ('the choice among several targets', R, ['G4B-01','G4B-04','G4B-06']),
             ('a drop inside a room', OPEN, 'as G4-18')]
E['G4B-17']=[('Space holds the bow charge and shoots on release', R, ['G4D-01','G4D-05'])]
E['G4C-08']=[('a real save file', R, ['G7-01','G7-02','G7-13'])]
E['G4C-12']=[('a physical pad', PC, 'a synthetic pad in Chromium and synthetic events in Godot; a physical controller on the PC is Codex\'s or the family\'s')]
E['G4C-20']=[('enemy AI, arrows in flight and the Space hold', R, ['G4D-01..G4D-16'])]
E['G4C-21']=[('befriending, following and commands', R, ['G4E-01..G4E-15']),
             ("Nups's speech", DES, '0.6 has no speech code for Nups; new content for the family and Codex')]
E['G4C-22']=[('the other menu tabs', R, ['G7-20','G7-23','G7-61']),
             ('the HUD', R, ['G7-30..G7-39']),
             ('sounds', R, ['G7-25']),
             ('the save file', R, ['G7-01','G7-02','G7-13'])]
E['G4D-21']=[('the shot after the pad comes back', LIM, 'traced from code only')]
E['G4D-23']=[('real terrain, cliffs and heights', R, ['G6-59','G6-94','G6-95','G6-97']),
             ('the cave map', R, ['G6-59','G6-63']),
             ('volcano lava outdoors', R, ['G5-08','G5-09']),
             ('resources', R, ['G4C-15','G4B-08']),
             ('menus', R, ['G7-20','G7-23']),
             ('build mode', R, ['G5C-22..G5C-30']),
             ('fishing', R, ['G6-74..G6-79']),
             ('the tab hiding', R, ['G7-45']),
             ('sound', R, ['G7-25']),
             ('the HUD', R, ['G7-30..G7-39'])]
E['G4D-24']=[('Nups beyond following and slowing', R, ['G4E-01..G4E-26'])]
E['G4E-27']=[("Simm's movement", R, ['G4-01..G4-11','G4-13','G4-14']),
             ('real terrain and heights', R, ['G6-59','G6-94','G6-97']),
             ('room targets', R, ['G5C-01','G5B-01']),
             ('the cave chests', R, ['G6-103','G6-104','G6-105']),
             ('the rainbow', R, ['G6-44..G6-47']),
             ('the prefab home', R, ['G5C-01','G5C-19','G6-106']),
             ('resting at camp', R, ['G5-13']),
             ('real resources', R, ['G4C-15','G4B-08']),
             ('menu content', R, ['G7-20','G5B-08','G5C-03','G4C-09','G6-89']),
             ("Nups's speech", DES, 'as G4C-21'),
             ('sound', R, ['G7-25']),
             ('the HUD', R, ['G7-30..G7-39']),
             ("Nups's art", ART, 'art track')]
E['G5-37']=[('the PC differences Codex reported', PC, 'Fable has not run the PC; Codex owns the PC results')]
E['G5-38']=[('the target choice for E and pad A', R, ['G4B-01..G4B-15']),
            ('crafting and cooking', R, ['G5B-08..G5B-13','G5C-06..G5C-11']),
            ('water from the lake', R, ['G5C-12','G5-06']),
            ('a well', DES, '0.6 has no well: neither "well" nor "kaev" is in src/game.js or src/model.js'),
            ('farming', R, ['G5B-03..G5B-07']),
            ('resources', R, ['G4C-15','G4B-08']),
            ('regrowth of resources', OPEN, 'regrowResources (model.js:152) is not replayed by any package; only the beacon sets a regrowth time (G6-87); a later slice'),
            ('paying for the house order', R, ['G5C-15','G5C-16']),
            ('furniture', R, ['G5C-19','G5C-27','G5C-28','G6-108']),
            ('upgrades', R, ['G5C-10','G5C-13']),
            ('potions', R, ['G7-32']),
            ('potions in play', OPEN, 'as G4-21'),
            ('sleep', R, ['G5-13','G5B-17']),
            ('the boat', R, ['G6-56..G6-65']),
            ('sound', R, ['G7-25']),
            ('the HUD', R, ['G7-30..G7-39']),
            ("the overlay's look", ART, 'art and UI')]
E['G5B-28']=[('workbench crafting', R, ['G5C-01','G5C-06..G5C-11']),
             ('the house', R, ['G5C-13..G5C-21']),
             ('furniture', R, ['G5C-19','G5C-27','G5C-28','G6-108']),
             ('upgrades', R, ['G5C-10','G5C-13']),
             ('building placement', R, ['G5C-22..G5C-30']),
             ('the chest as a target', R, ['G6-105']),
             ("the chest menu's stack moves", OPEN, 'no row covers moving stacks in and out of a chest; a later slice'),
             ('resources', R, ['G4C-15','G4B-08']),
             ('regrowth', OPEN, 'as G5-38'),
             ('water sources', R, ['G5C-12','G5-07']),
             ('eating', R, ['G5-05','G5-06']),
             ("the charm gear's heart", R, ['G5C-10','G7-30','G4C-06']),
             ('the pointer', R, ['G7-46..G7-49']),
             ('the HUD', R, ['G7-30..G7-39']),
             ('sound', R, ['G7-25']),
             ("the menus' real layout", ART, 'UI layout and art')]
E['G5C-41']=[('the four unreachable branches of openModal', H, 'test_gap_menu_branches_unreachable')]
E['G5C-44']=[('player-built houses', R, ['G5C-33']),
             ('the chest menu', R, ['G6-105','G7-51']),
             ("the chest menu's stack moves", OPEN, 'as G5B-28'),
             ('the garden menu', R, ['G5B-03..G5B-07']),
             ('talking to Bronkings', R, ['G5C-02','G2-19','G6-06','G6-07']),
             ('gathering', R, ['G4C-15','G4B-08']),
             ('regrowth timing', OPEN, 'as G5-38'),
             ('zombies', R, ['G5-02','G4D-08','G4D-12','G4D-13']),
             ('eating', R, ['G5-05']),
             ('the pointer', R, ['G7-46..G7-49']),
             ('the camera turn', R, ['G7-50','G4-13']),
             ('height', R, ['G6-94','G6-95','G6-97']),
             ('the HUD', R, ['G7-30..G7-39']),
             ('sound', R, ['G7-25']),
             ("the menus' real layout", ART, 'UI layout and art')]
E['G6-37']=[('water travel', R, ['G6-56..G6-65']),
            ('the caves and the volcano', R, ['G6-59','G6-63','G5-08']),
            ('the jungle', R, ['G6-98','G6-99']),
            ('NPC stories and the endgame', R, ['G6-84..G6-90']),
            ('other events', R, ['G6-74..G6-79','G6-44..G6-47','G4E-01']),
            ('heights and cliffs', R, ['G6-94..G6-99']),
            ('the real target choice', R, ['G6-64','G4B-01..G4B-15']),
            ('the journal screen', R, ['G6-89','G2-01..G2-08']),
            ('the bucket', FAM, 'a family addition with no 0.6 code'),
            ('Kristallkuningas and the tree boss', FAM, 'family additions; see G6-43 and the opt-in stand-in G6-35')]
E['G6-40']=[('the second half: keep the release button until the bag has room', FAM, 'a proposal for Codex and the family')]
E['G6-43']=[('boss health, attacks, warnings, rewards and the reset on defeat', FAM, 'an open question for the family')]
E['G6-50']=[('the rainbow as drawn', ART, 'the drawing is read from source only')]
E['G6-54']=[("the rainbow check's order inside one world second", PC, 'a documented difference; the PC port decides the order')]
E['G6-61']=[('the stop at the water edge', LIM, 'within 1.5 px of the recorded x')]
E['G6-63']=[('the volcano cave in the browser', LIM, 'read from source and replayed in the module, not recorded in the browser')]
E['G6-66']=[('which tile wins a tie', OPEN, 'no recorded load had two tiles at the same distance; a GAME-006 revision')]
E['G6-71']=[('path lengths', MEA, 'a measurement, not a rule; kept for DESIGN-004')]
E['G6-74']=[('the shore points to the last bit', LIM, 'within 1e-9 px; 3,002 of 3,473 equal to the last bit')]
E['G6-77']=[('A on a chest with X in one pad read', OPEN, 'chests are another module in GAME-006; a GAME-006 revision')]
E['G6-80']=[("the fishing check's order", PC, 'a documented difference; the PC port decides the order')]
E['G6-91']=[('the dialog layout at 1280 x 720', ART, 'UI layout')]
E['G6-93']=[('the portraits, sprites, map markers and the beacon', ART, 'art track'),
            ('the build menu and its cursor', R, ['G5C-22..G5C-25'])]
E['G6-102']=[('lava and heat near the crater', R, ['G5-08','G5-09']),
             ('the cliff faces, heights and ledge hint as drawn', ART, 'drawing'),
             ("creatures in the route's replay", R, ['G4D-07..G4D-09'])]
E['G6-105']=[('the chest menu', R, ['G7-51']),
             ("the chest menu's stack moves", OPEN, 'as G5B-28')]
E['G6-106']=[('entering the home', R, ['G5C-19'])]
E['G6-107']=[('the garden menu', R, ['G5B-03..G5B-07'])]
E['G6-112']=[("the cave bats in the route's replay", R, ['G4D-09']),
             ('what A opens at a chest', R, ['G6-105','G7-51']),
             ('what A opens at the door', R, ['G5C-19']),
             ('what A opens at a bed', R, ['G5-13','G5B-17']),
             ('targets inside a room', R, ['G5C-01','G5B-01']),
             ('a drop inside a room', OPEN, 'as G4-18'),
             ('the chests and furniture as drawn', ART, 'drawing')]
E['G7-13']=[('the save text byte for byte', LIM, 'the same JSON value as 0.6, not the same text')]
E['G7-16']=[("the question's body text", ART, 'UI copy shown as written; G7-12 tests the texts that change'),
            ('the title drawing', ART, 'art track'),
            ('the 14 random rabbits and deer', LIM, 'random in 0.6; counted, not placed'),
            ('recoverShorePosition', R, ['G6-66']),
            ('spawnZombies', R, ['G5-02','G5C-31']),
            ('a GAME-007 demo scene', OPEN, 'GAME-007 has no demo scene; a later GAME-007 slice')]
E['G7-25']=[('sound heard', PC, 'headless Chromium; nobody listened')]
E['G7-29']=[("the pause menu's own scroll", R, ['G7-74']),
            ('toasts', R, ['G7-34','G7-40']),
            ('the bag', R, ['G7-36','G7-63','G5-06']),
            ('the skills', R, ['G4C-09..G4C-12']),
            ('the journal', R, ['G6-89','G2-01..G2-08']),
            ('the benches', R, ['G5B-08','G5C-03..G5C-05']),
            ("the skill tree's up and down rule", R, ['G4C-11']),
            ('a GAME-007 demo scene', OPEN, 'as G7-16')]
E['G7-31']=[('the bar width past 6 significant digits', LIM, 'Chromium keeps 6 significant digits')]
E['G7-35']=[('the HUD with Simm down in the browser', LIM, 'Node only for Simm down')]
E['G7-42']=[("the prompt's text and target", R, ['G4B-13','G4B-14','G6-78']),
            ('the build panel', R, ['G5C-22','G5C-05']),
            ('the area name', R, ['G6-98']),
            ("the tracker's text", R, ['G6-05','G6-86','G6-88']),
            ('the text of each toast', R, ['G7-34','G7-39']),
            ('the tool and item art', ART, 'art track'),
            ('the HUD with Simm down in the browser', LIM, 'as G7-35'),
            ('window sizes other than 1280 x 720', LIM, 'one window size'),
            ('a GAME-007 demo scene', OPEN, 'as G7-16')]
E['G7-45']=[('a real loss of focus and a real hidden page', LIM, 'the four events were dispatched by the script')]
E['G7-46']=[('heights above 0 under the pointer in the browser', LIM, 'the browser points were at height 0; Node covers the heights')]
E['G7-48']=[('a press while building in the browser', LIM, 'Node only')]
E['G7-49']=[('a menu pointer move in the browser', LIM, 'Node only')]
E['G7-54']=[('a real loss of focus, a real hidden page and a real pointer cancel', LIM, 'as G7-45'),
            ('a press while building in the browser', LIM, 'as G7-48'),
            ('heights above 0 under the pointer in the browser', LIM, 'as G7-46'),
            ('touch and pen', PC, 'whether the PC port reads touch or pen is Codex\'s'),
            ('window sizes other than 1280 x 720', LIM, 'one window size'),
            ('the action', R, ['G4D-01','G4D-04','G4D-05']),
            ('placing', R, ['G5C-25..G5C-29']),
            ("the whale game's rules", R, ['G6-16..G6-19']),
            ("the chest's stack moves", OPEN, 'as G5B-28'),
            ('the draw after a camera turn and how cam follows Simm', ART, 'drawing and camera; Codex\'s PC camera'),
            ('a GAME-007 demo scene', OPEN, 'as G7-16')]
E['G7-58']=[('the texts in the browser', LIM, 'Node only; G7-60 reads the page copy in the browser')]
E['G7-59']=[('the data strings in the browser', LIM, 'Node only')]
E['G7-70']=[('a screen reader', PC, 'no screen reader was run; Codex or the family on the PC'),
            ('contrast and text size', ART, 'UI'),
            ("the other menus' attributes and the language list in the browser", R, ['G7-72','G7-73']),
            ("the 12 tr calls with other arguments", OPEN, 'listed, not run; a GAME-007 i18n revision'),
            ('window sizes and browser zoom', LIM, 'two window sizes, the second for the pause menu only'),
            ("the right stick's scroll of the journal, map and help pages", OPEN, 'not used by the seventh slice route; a later GAME-007 route'),
            ('a menu that opens again at a remembered scroll above 0', OPEN, 'not reached by the seventh slice route; a later GAME-007 route'),
            ("Godot's own translation system", PC, "Codex's port"),
            ('a GAME-007 demo scene', OPEN, 'as G7-16')]
