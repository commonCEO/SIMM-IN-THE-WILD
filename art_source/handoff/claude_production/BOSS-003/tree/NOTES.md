# The tree boss, the model

Build: `python3 build_tree.py` (about 70 s, 20 s when the meshes are in `cache/`). Sheets: `GODOT=/opt/godot/godot python3 sheets.py` (once before: `godot --headless --path view --import`). Measure: `python3 check.py`, slant of the brows: `python3 brows.py`, quick look without Godot: `python3 peek.py out.png idle:0.6 sit:0:40:1`.
Sources: `build_tree.py` (all together), `tree_shape.py` (shapes, colours), `tree_clips.py` (skeleton, poses, clips), `tools/` (mesh helpers copied from the project), `view/` (Godot project for the sheets).

## Files in out/ (always copy them together: the UV layout is packed anew whenever a shape changes)
```
ffb05d31ecdf0eb0c6b9a819117b7bcc48beab1d270c4eaa9f324e6cc8777bfe  tree.glb
d42bbe0e81a301d4829905e028c1928513d3f2eaa129323a54ae458a61b4d63c  tree_cool.png
7d65afa4a3b1f1dc62d033cdb5f2e46744b3aacacc216ad03d8f0ac666c3fa0a  tree_glow.png
8e690f7d3956229da99b97d13bdcf0ce918a54db10babd7229731b50f0b59a6d  tree_hot.png
```
`tree_hot.png` is the picture that is also inside the GLB. All are 1024 x 1024 and share one UV set. `tree_cool.png` = the friend: light honey-brown bark, fresh light green crown with painted blossoms, pink fork. `tree_glow.png`: very little, the bark folds and the vine.

## Size (metres, idle, first frame)
Top of the crown 2.85, tip of the fork 2.25, crown 1.70 wide, 2.28 wide with arm and staff (x -0.95 to 1.33). 47,483 triangles with all face variants and the blossoms. In every clip the body touches the ground within 0.69 of the origin, the foot of the staff within 0.80 (the vine in vine_hit goes further, that is the attack).

## Mesh nodes
- `tree_body` (trunk, nose, arms, hands, legs, feet), `tree_crown`, `tree_staff` (stick, fork, vine).
- `blossoms`: plump flowers on the crown. Visible in the file: **the game must hide them for the boss and show them only for the friend** (in the sheets they appear in the middle of `cool`).
- Face, all on the bone `head`, all visible in the file, the game shows one of each: `eyes_open` `eyes_closed`, `brows_grumpy` (only a little higher and thicker, not needed) `brows_soft`, `mouth_jagged` `mouth_round` `mouth_smile`.
- One material `tree`: plain PBR, roughness 0.9, metallic 0, no emission. A straight mix of hot and cool is fine.

## Bones (21)
root, hips, body, head, crown, upper_arm_l/r, fore_arm_l/r, hand_l/r, staff, vine1, vine2, vine3, thigh_l/r, shin_l/r, foot_l/r. `_l` is at negative x.
- `staff` is a child of `hand_r`. From 2.12 s of cool on, and in sit and give, the clip lets go of it: it stands beside the tree with its foot at x 0.70, z -0.27.
- `head` is the upper trunk: the trunk bends softly between 1.00 and 1.29 high.
- Vine: the upper part of the vine hangs on vine1 > vine2 > vine3. At rest it winds round the staff, in vine_warn it hangs loose from the fork, in vine_hit it is 1.72 long.
- Every clip has tracks for every bone but root.

## Clips (30 per second). glTF knows no loop mark: the game must switch looping on for the loops
| clip | seconds | face used in the sheets (brows always soft) | for the game |
|---|---|---|---|
| sleep, loop | 3.0 | closed, round | 2.29 high |
| wake | 2.0 | open, round | from sleep to idle, shakes the crown from 1.05 s |
| idle, loop | 2.4 | open, jagged | |
| walk, loop | 1.0 | open, jagged | walks on the spot, two steps of 0.34: move it 0.68 per second |
| roots_warn | 1.7 | open, round | leg is up at 0.80 s, 0.76 high at the side, held to the end |
| roots_hit | 0.7 | open, jagged | the left foot lands at 0.12 s at x -0.22, z 0.26 |
| sweep_warn | 1.8 | open, round | arms wide at 0.50 s, trunk turned away at 1.20 s |
| sweep_hit | 0.8 | open, jagged | one full turn from 0.03 to 0.65 s; empty hand passes the front (+Z) at 0.10 s, the staff at about 0.28 s; reach: hand 1.62, staff 2.03, at about 1.3 high |
| vine_warn | 1.6 | open, round | rod over the shoulder at 0.80 s, vine swings loose |
| vine_hit | 0.8 | open, jagged | vine out 0.12 to 0.24 s: its end at x 0.0 to 0.06, y 0.17, z 3.02, front tip 3.17; the loose vine starts at the fork at z 1.46, y 0.71 |
| acorns_warn | 2.0 | open, round | squats at 0.45 s, the crown swings harder until 1.65 s |
| acorns_hit | 0.8 | open, jagged | a small hop, both feet 0.03 off the ground at 0.12 s, crown top 3.12; acorns that fall are not part of the clip |
| hurt | 0.35 | closed, round | |
| tired, loop | 2.4 | open, round | middle of the face 1.10 to 1.14 high, 0.68 to 0.70 in front |
| cool | 3.5 | closed, round | from tired to sit; yawns 1.1 to 1.6 s, lets go of the staff at 2.12 s, touches down at 2.62 s |
| sit, loop | 3.0 | open, smile | 2.27 high |
| give | 1.6 | open, smile | hands hold 0.8 to 1.1 s at x -0.22 and 0.22, 0.42 high, z 0.98; the present is not part of the model |

A warn clip ends exactly where its hit clip begins; wake, all hits and hurt end in the first frame of idle; cool and give end in the first frame of sit. idle to walk and idle to tired need a blend in the game.

## Known weak points
- Seen exactly from the side (90 degrees) the arms of sweep_warn and the leg of roots_warn are hidden by the trunk. At 0 and 45 degrees to both sides all four warnings are clear.
- sit: the root legs are bent in front of the body more than stretched out.
