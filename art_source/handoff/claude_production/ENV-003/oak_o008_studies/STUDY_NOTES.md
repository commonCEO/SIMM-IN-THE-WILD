# ENV-003 oak: crown study after O008 (proposal evidence, not an asset)

Fable, 10 December 2026. Made on the user's instruction to keep working towards parity while O008 waited for native
review. Codex did not ask for it. It was built before Codex's BK001 dispatch (0c1cb0c) arrived, and that dispatch
says no crown revision follows automatically: this is evidence for a later decision and nothing more. No GLB, no blend
and no packet is stored here. O008 as delivered is unchanged. Not tested in Godot. No parity claim.

Sheet: `study_fan_clumps.png`. Builder: `../scripts/build_oak_tuft_study.py` (a copy of the O008 builder with the
changes below; it writes to a scratch folder). Sheet script: `../scripts/o008_tuft_study_sheet.py`.

## Why

Codex's native review of O008 (E043) names what remains in the crown: broad smooth paddles that read as scales,
weaker deep separation between clumps, some repeated star clusters on top. I read the approved reference's left oak
at 3x to see how it builds a clump:

- About 20 clumps show from the front. Each is a ball about 0.8 to 0.95 m across. O008 has 42 clumps about 0.65 m
  across, and they merge.
- A clump has two parts. On its upper side a fan of narrow leaflets (about 0.23 m long and 0.10 m wide) runs out
  from one point. Under the fan is a deeper green body with a scalloped lower rim.
- Every O008 leaf is the same broad paddle: width 0.78 to 0.84 of its length. The reference's fan leaflets are under
  half as wide as they are long.

## What the study changes

| | O008 | Study |
|---|---|---|
| Clumps | 42, radius 0.25 to 0.39 m | 28, radius 0.30 to 0.42 m (lobe clump radius x 1.08, spacing 0.90, fill pass 0.80) |
| Leaves on a clump | one spiral of broad paddles from the pole | a fan of narrow leaflets from the pole down to 52 degrees (0.26 m long, width 0.50 of length), then a body of broad leaves (0.26 m, width 0.78) down to under the rim |
| Leaf size | set by the clump's radius | set in metres, with a mild scale by clump size |
| Body paint | the profile's light | 0.88 of the profile's light |
| Inner tier | 5 leaves in two belts | 6 leaves in three belts |
| Hub | two cap leaves | three short cap leaflets |

Held from O008: trunk, bark, envelope fit, lobe plan, pole direction (to the sky), leaf mesh code, profile table,
ramp and every other paint factor, atlas and bake method. The first two layouts I tried are not in the builder: small
fans set on a ball of broad leaves read as yellow flowers, and a clump of narrow leaflets alone lost the ball shape
when the leaflets were made large enough to match the reference's count.

Figures of the study build: 28 clumps, 1,162 leaves (408 fan leaflets, 80 cap leaflets, 535 body leaves, 139 inner
tier), 130,060 triangles in all against O008's 154,860, UV overlap 0 texels, atlas coverage 81.6 %, 248 px/m.
Envelope fit 1.025, 1.027, 0.999.

## What I see (opinion, Blender only)

- Clumps: the study reads as separate round clumps with dark gaps between them at both cameras and at gameplay
  scale. O008 reads as one leafy mass. This is the largest step towards the reference's crown structure I have
  rendered so far.
- Leaves: the fan of narrow leaflets on top of each clump is the reference's motif, and the broad paddles are now
  only in the darker body, where they read as mass.
- What is worse than O008: the study is darker and harder. Bands at Codex's close camera (same tool as before,
  hue 45 to 130): reference 0.16, 0.25, 0.36, 0.56, 0.80, 0.93; O008 0.11, 0.17, 0.32, 0.54, 0.74, 0.85; study 0.11,
  0.16, 0.26, 0.41, 0.63, 0.81. Each leaflet has a light middle and a dark rim, so the crown is busier than the
  reference's soft clumps. That is paint (rim and occlusion terms on a narrower leaf), and it would need its own
  tuning.
- What is unchanged: the outline is O006's, and the light tops sit evenly over the crown where the reference has them
  on the sunlit side (that is light, not albedo).
- Risk: every clump now has the same build (fan over body). In clay the fans read as stars on some clumps from above.

## Proposal (nothing here is started)

If a crown pass is wanted after BK001: one bounded O009 that takes the clump size, count and the fan-over-body
layout from this study, and tunes the leaf paint for the narrower leaflet so the mid bands come back up to O008's.
Codex's native check of O008 against this sheet should decide whether the clump separation is worth the busier
surface before anything is built.
