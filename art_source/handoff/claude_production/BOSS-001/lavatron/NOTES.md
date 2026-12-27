# Lavatron, the model

Build: `python3 build_lavatron.py` (about 40 s, 15 s when the meshes are in `cache/`). Sheets: `GODOT=/opt/godot/godot python3 sheets.py`. Measure: `python3 check.py`.
Sources: `build_lavatron.py` (all together), `lava_shape.py` (shapes, colours), `lava_clips.py` (skeleton, poses, clips), `tools/` (mesh helpers copied from the project), `view/` (Godot project for the sheets).

## Files in out/ (always copy them together: the UV layout is packed anew in every build)
```
cb861f672a325dd64bc1208b2ffef5be7f8b6a2ff696045d387daa853b481a71  lavatron.glb
9877c73c494dbcc80d870daccc4ed6a9d69986da02dc4f3292ca85ecf4897811  lavatron_cool.png
6073c3005740be421b54f9896e916608020ee184f399ae167234ec426a707c8f  lavatron_glow.png
f80f0bb5a8318ba541d2612d71b722a8fd2016a5582d551605d91843b15e5de3  lavatron_hot.png
```
`lavatron_hot.png` is the picture that is also inside the GLB. All are 1024 x 1024 and share one UV set.

## Size (metres, idle, first frame)
2.40 high, 2.99 wide with the blades, body 1.35 wide, head 0.70 wide, feet within 0.58 of the origin. 44,362 triangles with all face variants.

## Mesh nodes
- `lava_body` (red body, spikes, neck, arms, legs), `lava_head`, `lava_blades`.
- Face, all on the bone `head`, all visible in the file, the game shows one of each: `eyes_open` `eyes_closed`, `brows_grumpy` `brows_soft`, `mouth_jagged` `mouth_round` `mouth_smile`.
- One material `lavatron`: plain PBR, roughness 0.9, metallic 0, no emission. `view/lava.gdshader` shows one way to mix hot, cool and glow; it goes through dark crust, because a straight mix is pink halfway.

## Bones (24)
root, hips, body, neck1, neck2, head, upper_arm_l/r, fore_arm_l/r, blade_l/r, low_arm_l/r, low_fore_l/r, low_blade_l/r, thigh_l/r, shin_l/r, foot_l/r. `_l` is at negative x. Every part is tied to one bone, only the neck is soft.
The rest pose is a T pose. Every clip has tracks for every bone but root. body, head and the bones on the body carry scale (breathing); some poses slide the shoulder and hip balls along the body.

## Clips (30 per second). glTF knows no loop mark: the game must switch looping on for the loops
| clip | seconds | face used in the sheets | for the game |
|---|---|---|---|
| sleep, loop | 3.0 | closed, soft, round | |
| wake | 2.0 | open, grumpy, round | from sleep to idle |
| idle, loop | 2.4 | open, grumpy, jagged | |
| walk, loop | 1.0 | open, grumpy, jagged | walks on the spot, two steps of 0.45 m: move it 0.9 m per second |
| slam_warn | 1.6 | open, grumpy, jagged | raised at 0.68 s, trembles from 0.7 s |
| slam_hit | 0.7 | open, grumpy, jagged | blades on the ground 0.12 to 0.34 s, at x 0.40 to 0.81 on both sides, z 0.83 to 1.62 |
| spin_warn | 1.8 | open, grumpy, jagged | |
| spin_hit | 0.9 | open, grumpy, jagged | turns 0 to 0.68 s, reaches 1.85 m from the middle |
| line_warn | 1.5 | open, grumpy, jagged | right foot and lower right blade up |
| line_hit | 0.7 | open, grumpy, jagged | stamps at 0.12 s, blade tip at z 1.60, about 0.6 m high |
| drops_warn | 2.0 | open, grumpy, round | belly is full at 1.5 s |
| drops_hit | 0.8 | open, grumpy, round | spits at 0.12 and 0.38 s, mouth near (0, 2.0, -0.3) |
| hurt | 0.35 | closed, soft, round | |
| tired, loop | 2.4 | open, soft, round | middle of the head 1.23 to 1.45 m high, 0.9 m in front |
| cool | 3.5 | closed, soft, round | from tired to sit; yawns 1.2 to 1.75 s, touches down at 2.68 s |
| sit, loop | 3.0 | open, soft, smile | |
| give | 1.6 | open, soft, smile | blades hold 0.8 to 1.1 s, x 0.24 to 0.54 on both sides, 0.4 to 0.57 m high, z up to 1.07; the present is not part of the model |

A warn clip ends exactly where its hit clip begins; wake, all hits and hurt end in the first frame of idle; cool and give end in the first frame of sit.
