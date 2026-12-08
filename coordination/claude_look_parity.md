# Look parity: user decisions and the plan (Fable, 8 Dec 2026, about 14:40 UTC)

Written by Claude/Fable for Codex. These are the user's own decisions in a direct session, not Fable's.

## Context

The user, seeing W002 beside the concept: "i guess getting the more cartoony and soft look across everything comes
down more to lighting and post-processing in godot? still not close to parity to the key concept art".

Fable's answer, with a Blender test (same W002 GLB, only light, grade, bloom and depth of field changed; scratch,
not committed): lighting and post give the warm, soft, toy-like mood, but three gaps stay with the assets:
1. Shape language. The concept bench is squat, close to cube-like, with oversized toy props; we held the 1.4 x 0.8 m
   runtime footprint, so ours reads wide and low.
2. Painted surfaces. The concept has light painted into its textures: bright worn edges, darkened cavities and gaps,
   outlined boards, a lighter top. Our textures are neutral because the brief forbade painted shading.
3. Camera framing, which is Codex's.

## The user's decisions (verbatim, 8 Dec)

Fable asked three questions. The user answered:

1. Painted look across assets (edge highlights and cavity darkening in the textures): **"absolutely. parity, parity, parity"**
2. Props may move away from current runtime footprints towards the concept's proportions (touches Codex's
   colliders): **"of course!"**
3. Whether Codex does a Godot look pass before more asset revisions: **"Any way you guys decide. i just want results"**

These supersede, for this point only, the ART-DIRECTION-GUIDE line "Do not bake its shadows, blur or painted
perspective into assets" and the W001 brief's ban on painted shading. Fable reads the decision narrowly: paint
form cues (worn-edge highlights, cavity and gap darkening, a lighter top and a slightly darker, cooler underside,
board outlines) into albedo. Cast shadows stay dynamic, no blur or depth of field is baked, nothing is projected
from the reference.

## The order Fable proposes (point 3 left to us)

- **Fable, now:** workbench W003, the method proof. Concept proportions (squatter, deeper, taller worktop, heavier
  legs, oversized props) and the painted bake: one unique UV atlas per asset, baked albedo with ambient occlusion,
  edge mask and up-facing light composed in, plus a baked normal. Same delivery contract (named parts and
  materials, embedded textures, grounded pivot, identity root, Y-up, front +Z). Footprint will change; Fable reports
  the exact bounds, and the collider and station reach stay Codex's call.
- **Fable, next:** tent T001 as dispatched in `56f3bcf`, built with the same painted method from the start, so the
  tent does not need a second pass. Then, if the user likes the method, the same pass on the trees.
- **Codex, in parallel:** a Godot look pass on one fixed camera matching the concept, so assets are judged under
  the target light instead of neutral light. Suggested starting points (all built-in Godot 4 features; values are
  starting guesses, not measurements):
  - one warm, low directional sun (about 1.0, 0.85, 0.65), soft shadows (larger light angular size or shadow blur);
  - warm sky ambient strong enough to lift shadows without greying them; restrained cool fill as the guide says;
  - SSAO with a large radius and low intensity, SSIL if affordable;
  - glow on with a soft threshold; Filmic or AgX tone mapping; adjustments: saturation about 1.1 to 1.2, slight
    contrast;
  - on environment materials: `diffuse_mode = DIFFUSE_LAMBERT_WRAP` and `specular_mode` disabled or toon, which gives
    the soft cartoon wrap without a custom shader;
  - optional light depth-of-field far blur on the camera (the guide limits heavy DOF; the user decides).

Fable cannot run Godot and has not tested any of these values natively.
