# ART-005 G002: G001 Simm with livelier animations, plus lighter versions (3 Dec 2026)

User-directed, as a follow-up to G001: the user asked for (1) a licence review of the generated asset, (2) lighter
game versions and (3) livelier animations for the new proportions ("Absolutely, get crackin!", 3 Dec). Review
candidate only: not tested in Godot, not accepted, A1 not passed. G001 stays in `packet/` for comparison.

## Animations (`anim_g002.py`)

Run on the G001 blend; writes a new file. It rebuilds idle, walk and gather from the ORIGINAL SimmRig curves. The
names, frame ranges (walk and gather 24 frames, idle 90) and 30 fps stay the same, and every loop still closes. The
starter's actions are untouched.

| Action | Change |
|---|---|
| walk | body bob 12 to 19 mm; arm swing 0.32 to 0.45 rad (forearms x1.5); chest side tilt x1.6; head bobble x2; new hip twist of about 0.06 rad with the stride; small constant forward lean; head nods with the bob |
| idle | spine breathing x2.5 plus chest breathing; head tilt 0.018 to 0.054 rad; arm sway x2; small weight shift (4 mm, twice per loop) |
| gather | spine bend 0.2 to 0.32 rad, chest x1.75, head x1.6, reaching arm x1.25; crouch: hips drop 18 to 36 mm, knees 0.08 to 0.2 rad, thighs forward about 0.1 rad |

Checked in Blender renders (`review/g002_anim_old_vs_new.jpg`, `review/g002_keyposes_old_vs_new.jpg`) and by
tracking the hands. The walk's arm swing moves each hand about 15 cm forward and back, angled slightly across the
body. The gather reaches forward at chest height, not down to the ground; that is the original design, kept.

## Lighter versions (`lod_g001.py`)

Merges seam duplicates, collapse-decimates the body, clears the imported custom normals (smooth shading at 60 deg),
scales the textures, then runs `export_g001.py` unchanged. Skin weights are interpolated by the decimator.

| File (`packet_g002/`) | Triangles | Textures | Bytes | sha256 |
|---|---|---|---|---|
| `simm_g002_game.glb` | 49,968 | 2048 px | 12,647,952 | `3c0bf7e7271550257babbc873b19bad76b55f2ecfe099950d7e3cac73eb26fad` |
| `simm_g002_lod25k.glb` | 25,000 | 2048 px | 11,772,192 | `a9db1e97d091fb04ef2f84fcc57bda40b30bad2d3de2559d76c6f72cd57b760f` |
| `simm_g002_lod12k.glb` | 12,000 | 1024 px | 3,930,676 | `d9b2f609ef6a7218812b5ef1cec3b04c90e4d5faf5e1d6f6acc0268e802c1258` |

All three pass `verify_g001.py`: parts present once, 17 bones, skinned, animations exactly gather/idle/walk
(`*_verify.txt`). In `review/g001_lod_compare.jpg` the 25k version is practically identical to the full one; the
12k version shows small flat facets on the cheeks and nose in close-up. File size is mostly textures (PNG); the
triangle count matters for the GPU, the texture size for download and memory.

Rebuild:
```
blender -b <simm_g001.blend> --python anim_g002.py -- <abs simm_g002.blend>
blender -b <simm_g002.blend> --python export_g001.py -- <abs simm_g002_game.glb>
blender -b <simm_g002.blend> --python lod_g001.py -- 25000 2048 <abs simm_g002_lod25k.glb>
blender -b <simm_g002.blend> --python lod_g001.py -- 12000 1024 <abs simm_g002_lod12k.glb>
```

## Honest issues

- The animations are tuned by numbers and checked in still frames, not watched in motion in the game. Codex should
  judge them in Godot at play speed.
- The hip twist and head bobble directions were checked in renders; their size is a guess at "cute", not measured
  against any reference.
- Everything in the G001 notes still applies: fused mesh, painted eyes, invented back and sides, licence questions
  (see `coordination/claude_g001_licence_review.md`).

## Proposed next action

Codex: in the native clearing, compare `simm_g002_game.glb` with G001 and the held Simm, at play speed, with a tool
in hand. Choose a budget (25k looks safe). Fable makes no further revision until that review.
