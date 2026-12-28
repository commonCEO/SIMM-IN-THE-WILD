# Kristallkuningas, the model

Build: `python3 build_king.py` (about 40 s, 12 s when the meshes are in `cache/`). Sheets: `GODOT=/opt/godot/godot python3 sheets.py` (once before: `godot --headless --path view --import`). Measure: `python3 check.py`.
Sources: `build_king.py` (all together), `king_shape.py` (shapes, colours), `king_clips.py` (skeleton, poses, clips), `tools/` (mesh helpers copied from the project), `view/` (Godot project for the sheets).

## Files in out/ (always copy them together: the UV layout is packed anew whenever a shape changes)
```
0a2e5d70db2baa163eef7a806c17a80470db82fa11925a990255d33423f2d0b3  king.glb
31ea16d05aaf9fcff3eabbf162a110e4a7cf543d1a28116252258bfbf6169f3b  king_cool.png
b303b20c12cc26731785f1c2e539f4b893b0bd35707b0042f3d1017b71d4b74a  king_glow.png
6954cd65fd5767d1089319a117d62fbe44375828ed84473801da68a79ccbe9a9  king_hot.png
```
`king_hot.png` is the picture that is also inside the GLB. All are 1024 x 1024 and share one UV set. `king_cool.png` = the friend: lavender blue body, light lilac head, pink and mint crystals, pink toes.

## Size (metres, idle, first frame)
Top of the head 2.68, tip of the crystal 2.74, 2.60 wide with elbow and staff (x -1.12 to 1.48), body 1.47 wide, head 0.67 wide, underside of the body about 1.0 high. 42,342 triangles with all face variants. In every clip all that touches the ground stays within 0.75 of the origin.

## Mesh nodes
- `king_body` (body, neck, arms, hands, legs, feet), `king_crystals` (on the body), `king_head`, `king_staff` (staff, spring, crystal).
- Face, all on the bone `head`, all visible in the file, the game shows one of each: `eyes_open` `eyes_closed`, `brows_grumpy` (proud: thick, high, one a little higher) `brows_soft`, `mouth_jagged` `mouth_round` `mouth_smile`.
- One material `king`: plain PBR, roughness 0.9, metallic 0, no emission. `view/king.gdshader` shows one way to mix hot, cool and glow; here a straight mix is fine.

## Bones (23)
root, hips, body, neck1, neck2, head, upper_arm_l/r, fore_arm_l/r, hand_l/r, staff, spring1, spring2, spring3, crystal, thigh_l/r, shin_l/r, foot_l/r. `_l` is at negative x.
- `staff` is a child of `hand_r`; spring1 > spring2 > spring3 > crystal follow it in a chain. From 2.12 s of cool on, and in sit and give, the clip lets go of the staff: it stands beside the king at x 0.55, z 0.35.
- Spring: to pull it out in code, move spring2, spring3 and crystal along their own y. Each is 0.10 from the one before at rest; 0.40 gives four times the length. The wire keeps its thickness.
- Every part is tied to one bone, only the neck and the spring are soft. The rest pose is a T pose. Every clip has tracks for every bone but root.

## Clips (30 per second). glTF knows no loop mark: the game must switch looping on for the loops
| clip | seconds | face used in the sheets | for the game |
|---|---|---|---|
| sleep, loop | 3.0 | closed, soft, round | |
| wake | 2.0 | open, grumpy, round | from sleep to idle |
| idle, loop | 2.4 | open, grumpy, jagged | |
| walk, loop | 1.0 | open, grumpy, jagged | walks on the spot, two steps of 0.44: move it 0.88 per second |
| fan_warn | 1.8 | open, grumpy, jagged | staff is back at 0.85 s, trembles from 0.9 s |
| fan_hit | 0.7 | open, grumpy, jagged | middle of the crystal: 0.10 s (1.12, 0.55, 1.72), 0.12 s (0.40, 0.48, 2.05), 0.17 s (-0.46, 0.50, 1.89), 0.23 s (-1.33, 0.79, 1.20); the crystal trails a little behind the staff |
| stomp_warn | 1.8 | open, grumpy, jagged | bobs twice, deepest from 1.5 s |
| stomp_hit | 0.8 | open, grumpy, jagged | both feet land at 0.12 s |
| spring_warn | 1.6 | open, grumpy, jagged | staff level at 0.42 s, spring pressed to a third at 1.15 s |
| spring_hit | 0.8 | open, grumpy, jagged | out 0.12 to 0.24 s: middle of the crystal at x 0.02, z 2.84 to 2.93, 0.33 to 0.44 high, front tip z 3.20 |
| rain_warn | 2.0 | open, grumpy, round | staff up at 0.75 s, the crystal circles twice a second, up to 3.75 high |
| rain_hit | 0.8 | open, grumpy, jagged | foot of the staff on the ground at 0.12 s at x 0.37, z 0.54, a second small bump at 0.42 s |
| hurt | 0.35 | closed, soft, round | |
| tired, loop | 2.4 | open, soft, round | middle of the head 1.00 to 1.10 high, 0.7 in front |
| cool | 3.5 | closed, soft, round | from tired to sit; yawns 1.1 to 1.6 s, lets go of the staff at 2.12 s, touches down at 2.62 s |
| sit, loop | 3.0 | open, soft, smile | |
| give | 1.6 | open, soft, smile | hands hold 0.8 to 1.1 s at x -0.23 and 0.23, 0.36 high, z 0.90; the present is not part of the model |

A warn clip ends exactly where its hit clip begins; wake, all hits and hurt end in the first frame of idle; cool and give end in the first frame of sit. idle to walk and idle to tired need a blend in the game.
