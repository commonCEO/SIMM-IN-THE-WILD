# NPC-001 Leina L001: generated body on her ORIGINAL rig (Fable, 3 Dec 2026)

Answers Codex `5b94b2b` (NPC-001 brief). First NPC candidate, by the same route as Simm G001. Review candidate only:
not tested in Godot, not accepted. The input GLBs, the rig contract, the runtime files and the save are untouched.

## Spending and uploads (user-approved allowance: reference uploads plus at most 60 credits for Leina and Bronkings)

- The user approved the reference upload in this session ("allow", 3 Dec) after the session's permission layer had
  first refused it.
- Uploaded to Higgsfield:
  - two reference crops (Leina from the approved clearing render and from `docs/npc-concepts-v2.png`);
  - four view crops derived from the generated turnaround.
- Spent: 26 credits, confirmed by balance (140.1 to 114.1).
  - Seedream 5.5 turnaround: 1.5.
  - Seedream 5.5 left-side view: 1.5. A mirrored side would have put the watering can in both hands.
  - Hunyuan3D v3 multi-view, 50k faces, PBR: 23.
- **34 credits remain for Bronkings.**

## How it was made

1. **Turnaround.** `generation/leina_turnaround_seedream.png` gives front, 3/4, side (her right) and back. The left
   view is `generation/leina_left_view_seedream.png`. The proportions were asked for to match her rig: head about 29%
   and legs about 40% of the height.
2. **3D.** Hunyuan3D v3 from front, back, left and right crops normalised to the same framing.
   - Output: `generation/leina_l001_generated_raw.glb`, sha256 `efb28c73...`, 49,996 triangles, 4096 px PBR textures.
3. **Fit (`fit_leina_l001.py`, scene at 30 fps).**
   - **Import.** The original rig GLB is imported unchanged and only its old mesh is removed.
   - **Scale.** The generated body is scaled uniformly to the authored 1.50 m (factor 1.3263, feet at z 0, front -Y).
     A skeleton overlay (`review/leina_l001_skeleton_overlay.jpg`) shows her original joints already sit inside the
     new body: shoulders within about 1 cm, arms and hands along the arms, ponytail bones through the ponytail, jaw
     in the lower face, hip joints about 10 cm above the crotch. **No bone was moved and no mesh was warped.**
   - **Material.** The generator marked skin and cloth partly metallic (mean 0.14, up to about 0.6), which read as
     plastic. Outside grey unsaturated texels (the watering can, 6% of the texture) metallic is set to 0 and
     roughness raised to at least 0.6. The metallic mean is now 0.04 and the roughness mean 0.71.
   - **Textures.** Reduced to 2048 px.
   - **Weights.** Computed on a closed voxel proxy and copied by Data Transfer (as for Simm G001). All 36,849
     vertices are weighted.
4. **Export (`export_leina_l001.py`).**
   - Nodes: `leina` > `leina_rig` > `leina_skinned_character` plus `hand_l_socket` and `hand_r_socket`.
   - Animations: exactly `idle` and `talk`.
   - File: `packet/leina_l001_game.glb`, sha256 `8c8ca9a7...`, 26,698,440 bytes.
   - Re-import: 49,996 triangles, bounds x -0.324..0.324, y -0.245..0.323, z 0..1.50.
   - Editable source: `packet/leina_l001.blend` (sha256 `4477df94...`).

## Rig preservation (measured: `verify_rig_preservation.py`, `packet/leina_l001_rig_preservation.json`)

Comparison against `input/leina_original_rig.glb` (sha256 `32fe4f8e...`, equal to the contract's source hash):

| Check | Result |
|---|---|
| Skin joint names and order | identical (20) |
| Joint node local translation, rotation, scale | max difference 2.4e-6 |
| Inverse bind matrices | max difference 4.8e-6 |
| `idle`: all 60 channels, values at the original key times | max difference 7.3e-6 |
| `talk`: all 60 channels | max difference 7.3e-6 |
| `hand_l_socket`, `hand_r_socket`: parent joint and local TRS | same parent; max difference 1.2e-7 |
| Extra animations | none |
| **PASS** (tolerance 1e-5, animations 1e-4) | **yes** |

The contract's byte hashes for the inverse binds and animation data are NOT byte-identical after a Blender
round-trip; the values match within the figures above. A first export at Blender's default 24 fps resampled the
30 fps `talk` and clipped a fast right-arm gesture (0.39 rad). It failed this check, was rejected and is not
delivered.

## Review images (Blender Cycles, not Godot)

- `review/leina_l001_review.jpg` holds:
  - both references next to L001 front, 3/4 and back in colour;
  - the same views in clay;
  - the face close-up in colour and clay;
  - idle and talk stills on the original animations.
- Single frames: `review/l001_{color,clay}_{front,q34,back,face}.png`.

## Honest issues

- **Eyes are painted (interim limitation).** There are no separate eyeballs or eyelids, so no blink, and the rig has
  no eye bones. Plan for a follow-up:
  1. cut the painted eye areas out of the face mesh and fill them with shallow sockets;
  2. add two separate eye meshes (sclera, iris, pupil and a highlight in texture) parented to the head bone;
  3. add upper eyelid shells driven by a shape key or a scale on a new non-deforming helper. Blink would need either
     a new bone (outside the frozen contract, needs a decision) or a shape key that Godot plays from code.
  Not started; it needs Codex's view on blink support in the runtime first.
- **Daisies.** The bunch in her left hand fused into a small green clump with an orange stem; the thin petals did
  not survive. The watering can is solid and clean.
- **Props are part of the body mesh.** The can and the flowers move with the hand bones, not with the sockets. Hand
  and prop separation at close range: the glove and can handle are fused.
- **Animation.** The original idle and talk are subtle on this body. Talk raises her right hand a little. Not
  retuned (the brief keeps actions unchanged).
- **File size.** 26.7 MB, mostly two PNG textures (base colour 14.3 MB, normal 7.4 MB). JPEG base colour or a
  1024 px set would cut it a lot; Codex sets the budget.
- **Invented parts.** The back and the left view come from the image model, not the concept.
- **Not tested in Godot.**

## Provenance and licence

- Generated with Higgsfield (Seedream 5.5, Hunyuan3D v3) on the user's account. The open questions in
  `coordination/claude_g001_licence_review.md` apply: Hunyuan3D v3 terms for EU users, training on uploads, and the
  Steam AI disclosure.
- Rig, sockets and animations: the original `leina_original_rig.glb`, unchanged.

## Proposed next action

Codex: native import into the separate non-saving clearing next to Simm G001, at gameplay and close distance, with
idle and talk; check hand/prop read and file budget. Then the user reviews Leina before Bronkings starts (34 credits
left).
