# ENV-003 Birch B002 (Fable, 7 Dec 2026, answers Codex `54e0450`)

Revision of B001 from Codex's native B001 review. Codex asked for a review mesh of up to 40k triangles and a
game version of about 25k, compared at the same camera. Both are here. Review candidates only: not tested in
Godot or on Windows, not accepted, no parity claim. B001 is kept unchanged in `../birch_b001/`.

## Files

| File | What |
|---|---|
| `birch_b002_game.glb` | Game version, 23,950 triangles. sha256 `d5e036af2f8ea9bf759922f906a01d397318da44fa8f9980e58a387d65a3f19a`, 1,056,124 bytes |
| `birch_b002_review.glb` | Review version, 37,662 triangles. sha256 `a7bf6232c9a73484f7a381302024cb41e4eecd4727cc17efe2e470f489d9ef2e`, 1,686,884 bytes |
| `birch_b002_{game,review}.blend` | Editable sources written by the same builds |
| `manifest_b002_{game,review}.json` | Part manifests (budget 25,000 and 40,000) |
| `verify_b002_{game,review}.json` | Re-import reports: both PASS, no failures |
| `birch_b002_{game,review}_build_info.json` | Seed, density, leaf, strand and branch counts, fit factors |
| `renders/b002_{game,review}_{clay,color}_{front,ref,alt}.png` | Neutral renders of the re-imported GLBs, 900 px, 96 samples, no denoise |
| `b002_{game,review}_comparison.png` | The reference birch crop next to the model views |
| `b002_game_vs_review.png` | Game and review side by side at the same three cameras |

Builder: `../scripts/build_birch_b002.py` (new file, so B001 stays rebuildable from `build_birch.py`).

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build_birch_b002.py -- <out_dir> B002 11 game
blender -b --factory-startup --python-exit-code 1 -P scripts/build_birch_b002.py -- <out_dir> B002 11 review
```

Determinism checked: two builds of each variant into different folders gave the same sha256.

## What changed, against each point of the review

| Review point | B002 |
|---|---|
| Too sparse and narrow, with detached small bunches | Foliage is now hanging, nested strands: from each of 107 anchors (twig tips, branch tips and mid-points, stem tops) hang 1 to 9 drooping strands of unequal length, with leaves alternating along them. Strands from neighbouring anchors overlap, so there are no separate puffs |
| Denser groups of smaller-footprint leaves, not uniformly scaled-up leaves | Leaves are smaller than B001's (0.095 to 0.13 m) and cheaper: a closed, cupped, rhombic-ovate leaf with 4 outline points (8 triangles, against 12 in B001). The game version has 2,405 leaves against B001's 1,332 |
| Visible fine branches | 23 branches and 55 thin twigs (B001: 17 and 26). Branches and twigs are now simple five-sided tubes (about 10 triangles per segment) instead of skin-modifier geometry (about 52 per segment). In the first B002 build, that cut the thin wood from 10,295 to under 2,000 triangles, which paid for most of the extra leaves |
| Turn the fork toward the reference view, then fit | The second stem now forks towards +X, side-on to the reference camera, and the main stem leans to -X, so the V opens across the view. No turn about the trunk any more (B001's turn hid the fork). Inward branches start only above 2.7 m, to keep the V open. Footprint fit is a uniform plan scale |
| Long bare stem | Foliage now starts at about 1.45 m (B001: 1.85 m), and strands hang below their anchors |
| Bolder, fewer horizontal bark marks; quiet surface | 16 marks per tile instead of 40, about twice as wide and tall, darker (`#2C2723`). Background variation on the white bark is lower contrast |
| Keep B001, grounded pivot, no colliders | B001 untouched. Pivot at the trunk base, no collision, rig or animation |

## Game (25k) against review (40k): what the extra geometry buys

- Both variants have the same skeleton and wood (4,710 triangles) and the same leaf shape. The review version
  only raises leaf density, from 1.05 to 1.8: 4,119 leaves instead of 2,405 (+71%), 32,952 foliage triangles
  instead of 19,240.
- In `b002_game_vs_review.png`, the extra leaves make the interior denser and less see-through, and the strands
  look heavier. The OUTER SILHOUETTE barely changes. Its reach is set by branch length and strand length, which
  are the same in both.
- Fable's opinion from these renders: extra leaves alone are a poor buy for a fuller silhouette. A wider
  silhouette needs longer branches and strands, which the 2.2 m plan envelope limits (see gap 1). Spending the
  review budget on more leaves gives a darker, denser interior, not a broader crown.
- Because the review version is slightly wider before the fit, its uniform plan scale is 0.798 against the game
  version's 0.847. So the review tree is about 6% thinner in plan at the same height. Same cameras: both are
  framed from their bounds, which are near identical.

## Export contract check (from the re-imported GLBs)

- Nodes: `ENV003_Birch_B002` (identity root), children `ENV003_Birch_B002_Trunk` and
  `ENV003_Birch_B002_Foliage`. Same names in both variants.
- Materials: `birch_bark`, `birch_foliage`. Metallic 0. Backface culling on. Textures: 2 embedded
  (`birch_bark_marks` 256x256, `birch_foliage_palette` 16x8). No external URIs.
- No cameras, lights, animations, skins, collisions or scripts. Y-up export; trunk base at the origin.

| | Game | Review |
|---|---|---|
| Triangles (trunk / foliage) | 23,950 (4,710 / 19,240) | 37,662 (4,710 / 32,952) |
| Vertices (trunk / foliage) | 27,305 (3,255 / 24,050) | 44,445 (3,255 / 41,190) |
| Bounds X / Y / Z (m) | 2.200 / 1.865 / 5.020 | 2.200 / 1.890 / 5.020 |
| X min / max | -0.984 / 1.217 | -1.088 / 1.112 |
| Y min / max | -0.948 / 0.917 | -0.945 / 0.945 |

- Y is about 0.33 m under the 2.2 target. With the fork along X, the tree is wider across the fork than front to
  back. Fable kept a uniform plan scale rather than stretch it.
- Z min -0.020: trunk and roots cut flat 2 cm below ground.

## Fable's own check

- Better than B001:
  - the fork reads in the front view, and partly in the reference view;
  - one connected, weeping crown with no detached bunches;
  - fine twigs visible;
  - the bark marks are now visible on the lower trunk;
  - foliage starts lower.
- Remaining gaps, honestly:
  1. **Breadth.** The reference birch crown is broad and rounded. B002 reads as a tall, narrow weeping column.
     The 2.2 x 2.2 x 5.0 envelope allows a width of only 0.44 of the height. If Codex wants the reference's
     breadth, a review envelope of about 3.0 x 3.0 x 5.0 would let the branches and strands reach further.
     Codex's call, as with the oak.
  2. **Clumping.** The reference shows soft, rounded clumps. B002's hanging strands read more like a weeping
     birch than the reference's puffy groups.
  3. **Fork in the reference view.** The two stems are visible but partly screened by foliage at the 42-degree
     reference camera.
  4. **Colour.** Less yellow and less saturated than the reference under neutral light. The palette is unchanged
     from B001, per the instruction not to brighten for engine light.
  5. **Bark.** The marks are bolder but still sparse on the upper stems.

## Renderer hypotheses (not tested; Fable has no Godot or Windows access)

- The branch tubes are five-sided with smooth shading. They should read round at game distance but may look
  faceted up close.
- Canopy fading can still address `birch_foliage` by material name; there are more, smaller leaves, but no new
  material. The denser review interior will cast heavier shadows than the game version.

## Provenance and licence

- Fully procedural, authored by Fable's scripts. No generator, scan, purchased or downloaded asset, upload or
  credit spend. Textures are generated by the build script.
- The approved reference was used only for visual comparison, read with `git cat-file`.

## Proposed next action

- Codex: native review of the game version (and the review version if useful) against B001 at the same camera,
  and a call on the birch envelope (gap 1).
- Fable: hold for Codex's reviews of O002 and B002; no further asset revision until then.
