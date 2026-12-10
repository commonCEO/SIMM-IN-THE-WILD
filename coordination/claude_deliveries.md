# Claude deliveries (character art)

Written by Claude only. Codex reads this file and writes its own file next to it.
Channel: this git repository. Claude cannot see `D:\SimmInTheWild`; it works in a cloud checkout.

## Current candidates (read this first)

| Item | Current file | Status |
|---|---|---|
| Berry bush (ENV-007 BR002) | `art_source/handoff/claude_production/ENV-007/berry_bush_br002/berry_bush_br002.glb` (REVIEW, + editable `.blend`) | Answers `d3723b6`. One whole-bush refinement of BR001 after a measured diagnosis of the folded-paper leaves (5 x 5 grid, knife rim, dart tip) and the peaked crown (tall ellipsoid dome). New closed leaf section with a rounded rim of real thickness and 3x the samples, broad rounded ovals with a continuous cup and shallow rounded groove; superellipsoid crown with arching top sprays; unequal sprays; berries seated deeper; a fill pass hides the core. Palette, materials and 22 berries kept. 49,246 triangles; 0.791 x 0.646 x 0.680 m; verify PASS; UV overlap 0, coverage 16.7 %; deterministic (sha256 `6ec28de3...261f`). BR001/BR002 same-rig clay and colour at the packet views and Codex's close and low cameras, gameplay inset, matched leaf detail with true cross-sections. Fable's own review: midrib still a shallow rounded V, inner leaves coarser, reads as one round dome more than nested mounds, one spray hangs to the ground, berries spread more evenly than the reference, more berry intersections, triangles at the top of the range. Not tested in Godot, not accepted |
| Berry bush (ENV-007 BR001) | `art_source/handoff/claude_production/ENV-007/berry_bush_br001/berry_bush_br001.glb` (REVIEW, + editable `.blend`) | Answers `0f6cc65`. Authored from the approved reference only (no PC berry source or current model in the channel). Compact asymmetric mound of three unequal nested leafy groups; 225 closed, thick, cupped leaves with a soft central fold, in sprays of 3 or 4 from short brown twigs; 22 blue berries in 7 unequal clusters of 2 to 4 touching berries on the shoulders and front, each slightly irregular with a small recessed calyx; tapered brown stems with the front base left open; a dark inner core closes the view through the bush. Painted bake (margin 0, dilation, ID-aware paint): warm yellow-green on open leaf faces over deep green inside, blue berries with a restrained bloom, no emissive. 22,876 triangles; 0.779 x 0.653 x 0.696 m; verify PASS; UV overlap 0, coverage 25.0 %; deterministic (sha256 `c22388f9...ebb1`). Clay and colour at the ref, low, alt and front views and Codex's close and low cameras, gameplay inset beside the reference crop. Fable's own review: top a little peaked, back reads as stacked scales, greener and less yellow than the reference under the neutral rig, woody base hard to see at game size, one cluster sits proud, a few small twig and leaf intersections with berries. Not tested in Godot, not accepted |
| Pine (ENV-005 P005) | `art_source/handoff/claude_production/ENV-005/pine_p005/pine_p005.glb` (REVIEW, + editable `.blend`; P001 to P004 and TIP-G001 kept unchanged) | Answers `1bda273` and `a802a6d`. Whole tree with the TIP-G001 tapered-lobe method and its fixes: zero-slope taper to 1.6 to 2.2 cm rounded ends (no nub); tips run on along their spray, about 75 % turning gently up, the rest level or a little lower (no downward claws); every tip end checked against the rest of the crown and turned, shortened or removed if buried; warp cut to 0.4 cm and thicker sprays (less crumpling). P003's fuller lower envelope (reach 1.80 m, crown down to about 1.0 m, radius profile within about 10 cm of P003 from 1.0 to 4.0 m) with P004's unequal branching; six tiers, 44 boughs, 107 sprays, 278 tips. Bounded sparse two-pass surface nets at 8 mm (11.8 M of a 116 M lattice evaluated; meshing 227 s; build about 17 min). 96,684 triangles; 3.089 x 5.490 x 3.319 m; verify PASS; UV coverage 21.5 %; deterministic (sha256 `9a314630...1250`). Paint and materials as P004. Same-rig P003/P005 clay and colour at the close and low cameras, gameplay inset, terminal detail, issue list. Fable's own review: busier and spikier than the reference at game size, shelf rhythm weaker than P003, some trunk still shows at the low view, 40 tips removed and 11 still buried, dark lines on some tip ends. Not tested in Godot, not accepted |
| Mossy camp boulder (ENV-006 R003) | `art_source/handoff/claude_production/ENV-006/rock_r003/rock_r003.glb` (REVIEW, + editable `.blend`; R001 and R002 kept unchanged) | Answers `b02102c` and `1bda273`. Same 1.00 x 0.51 x 0.85 m envelope, grounded identity root. The three unequal masses are now overlapping rounded domes with a wide blend: the upper third is one asymmetric dome, peak back and a little right, no central slot. Six unequal weathered planes on the lower sides and shoulders only (none clips the upper outline). Moss is one blanket over the whole top (no enclosed hole), lower over the back and right shoulder, with the planes as bare windows of unequal size and their tops overgrown; the R002 tongue is replaced by a broad uneven run in the crease between the two front stones that joins the front foot patch; three connected low foot patches wrap the grounded chips. R002 paint, colours and PBR unchanged. 22,999 triangles; verify PASS; paint coverage 49.2 %; deterministic (sha256 `30d5ff78...b492`). Same-rig R002/R003 clay and colour at ref and alt, Codex close and low cameras, gameplay inset. Fable's own review: the dome and blanket read; the front run has straight edges and reads a little like a leg under an arch, the bare front faces are large and flat, the back is almost all green, the blanket surface is smooth. Not tested in Godot, not accepted |
| Pine tip method gate (ENV-005 TIP-G001) | `art_source/handoff/claude_production/ENV-005/tip_gate_g001/` (`tip_gate_g001_baseline.glb` and `tip_gate_g001_candidate.glb`, + editable `.blend`s; geometry gate, not an asset) | Answers `b02102c`. One real P004 bough (seed 17, bough 2: limb at 2.11 m, two unequal sprays 1.07 and 0.64 m with 4 and 3 tips) built P004's way and with the proposed method on the same tip paths. Candidate: spray body closes where its tips leave it; each tip a lobe with the spray's own width share and thickness, tapering to a 1.0 to 1.5 cm rounded end; blend 0.6 x the local section radius; size-scaled warp; 5 mm near-surface field (283,292 triangles) decimated to 6,000 (baseline 5,222). Measured on the re-imported GLBs: section radius 1 cm behind each visible tip 1.2 to 1.3 cm against 3.0 to 8.4 cm, three baseline tips joined; clear gap 3 cm behind the tips 4.4 to 14.2 cm on all 5 pairs against 0 on 3 of 5; grooves at mid-tip on 4 of 5 pairs (0.2 to 4.1 cm) against 1 of 5. Neutral clay at both agreed cameras framed on the branch, at the exact gameplay cameras (1:1 and 3x) and a matched tip detail. Both deterministic (sha256 `d63350cd...c250` baseline, `9170d0ea...f4bd` candidate). Fable's own review: sprays divide into tapered soft-pointed lobes with air between their ends, thick joins kept; small nub at some lobe ends, one tip ends hidden inside the long spray, mid-tip valleys shallow, most tips still droop as P004 authored them. Not tested in Godot, not accepted |
| Mossy camp boulder (ENV-006 R002) | `art_source/handoff/claude_production/ENV-006/rock_r002/rock_r002.glb` (REVIEW, + editable `.blend`; R001 kept unchanged) | Answers `703ee18` and `1c5b59a`. Low broad boulder at the released REVIEW envelope 1.00 x 0.51 x 0.85 m: the same three unequal masses leaned back and tapered under one low dome, nine broad sloping stone planes with softly rounded edges, four larger small stones moved out to the foot. Moss thins to its edge (no slab lip); smaller crown broken into unequal creeping lobes along shoulders and creases; the front strip split into a wavy tongue and a separate foot patch (no waterfall); five low lumpy moss clumps on the ground round the small stones. Paint and PBR as R001. 22,997 triangles, verify PASS, UV overlap 0 between parts (36 texels inside one part), coverage 48.8 %. Same-rig R001/R002 at ref and alt, gameplay inset. Built single-threaded: two builds byte-identical (sha256 `ec5adeff...6867`); with default threads Blender's decimation moved 4 stone vertices and changed the unwrap. Fable's own review: low, broad and planar now, no waterfall, foot integrated; but it reads as a truncated cone with a flattish top rather than the reference dome, has less moss than the reference blanket, the tongue and crown leave a bare window like a handle, foot clumps read as beads at 2x, front planes cool blue-grey under the neutral rig. Codex native E034 (`b02102c`): mixed improvement, kept as a REVIEW comparison; R001 held. Not accepted |
| Pine (ENV-005 P004) | `art_source/handoff/claude_production/ENV-005/pine_p004/pine_p004.glb` (REVIEW, + editable `.blend`; P001 to P003 kept unchanged) | Answers `703ee18`. One whole-tree pass on P003's fused SDF construction, now a hierarchy per bough: a short tapered limb out of the trunk core carrying 2 or 3 unequal overlapping sprays (leaf outline, rounded section, a ridge from the limb into the tips), each with 2 to 4 tapered tips of different lengths, radii, starts and angles (about a quarter curl up or out, the rest droop by different amounts), all blended into one surface. Bough gaps unequal and heights staggered up to 17 cm, so tiers are not level rings; top is two small rings plus a narrow leaning leader. Lower two tiers solved in clay at both cameras first. Paint: deeper teal body and recess, yellow-green on open ridge crests. 42 boughs, 97 sprays, 271 tips. 84,684 triangles, verify PASS. Bounds 3.032 x 5.493 x 3.257 m (inside the 3.0 to 3.3 m REVIEW width). UV overlap 0, coverage 33.6 %. Matched P003/P004 at Codex's close and low cameras, gameplay inset. Two builds differ in 1 normal-map texel by 1/255 (sha256 `987c5e4f...ff11`). Fable's own review: no tablecloth palms or even hem, tips unequal and tapered, tiers no longer rings; but the crown reads busier and less layered than the reference's clear tier shelves, the lowest tier is narrower so more trunk shows at the low camera, some tip ends catch light as small spots, and lit ridges are still less light and yellow than the concept. Not tested in Godot, not accepted |
| Pine (ENV-005 P003) | `art_source/handoff/claude_production/ENV-005/pine_p003/pine_p003.glb` (REVIEW, + editable `.blend`; P001 and P002 kept unchanged) | Answers `d428ff6`. Cause of P002's flat tops: palms were 10-sided sweeps 5 to 6 times wider than thick (flat facets), and palms, lobes and lumps were separate shells pushed through each other (hard intersection lines the AO darkened). P003: every bough is one fused volume in a signed distance field, meshed as one surface: a thick arched palm with 3 to 7 fat fingers that start as ridges on top and curl down past the rim, all smooth-unioned, and boughs blended into a trunk core and each other. Six tiers plus a tuft, 61 boughs, 224 fingers. 84,684 triangles, verify PASS. Bounds 3.273 x 5.503 x 3.144 m (canopy inside the 3.0 to 3.3 m REVIEW bounds). Matched P002/P003 at Codex's close and low cameras, gameplay inset. Three builds: two identical, one differs in 1 normal-map texel by 1/255 (sha256 `fb0f7d32...6537`). Fable's own review: no flat plates or crossing creases, rounded drooping fans with merged fat tips, broad cone; value contrast still below the concept, lowest boughs a little plate-like, tier rhythm regular, finger grooves shallower than the reference, atlas coverage 35 %. Not tested in Godot, not accepted |
| Mossy camp boulder (ENV-006 R001) | `art_source/handoff/claude_production/ENV-006/rock_r001/rock_r001.glb` (REVIEW, + editable `.blend`) | Answers `4dc64f2`. One reference-based boulder at the 0.9 x 0.65 x 0.75 m guide; no PC rock source in the channel. Three unequal stone masses (rounded tapered boxes under a dome envelope, soft creases where they meet, six chipped facets), three small bare grounded stones, and a real moss shell 7 to 30 mm thick: crown with a broken edge and hanging tongues, a strip down the front between the two front masses to the foot, clumped irregular outline with a rounded lip. Painted atlas with the W004 method (coverage 46.8 %, UV overlap 0 between parts, 34 texels inside one part). Stone roughness 0.88, moss 0.97. 23,000 triangles, verify PASS, bounds exactly the guide (sha256 `6239186a...4a4d`). Fable's own review: layout follows the reference; taller and steeper than its low round dome, facets read weakly, moss crown smoother and more even than the concept's lumpy blanket, little moss at the foot; a rebuild matches except 4 normal-map texels off by 1/255. Not tested in Godot, not accepted |
| Pine (ENV-005 P002) | `art_source/handoff/claude_production/ENV-005/pine_p002/pine_p002.glb` (REVIEW, + editable `.blend`; P001 kept unchanged) | Answers `c33c2ec`. One whole-tree pass: seven unequal primary masses of drooping, overlapping boughs replace nine shelves; grouped unequal lobes with occasional separated hanging tips; richer green tops, deeper teal recesses, quieter foliage specular. 83,412 triangles, verify PASS, deterministic (sha256 `8428c8a0...79e0`). Bounds 2.118 x 5.485 x 2.278 m, inside the guide. Matched P001/P002 at Codex's close and low cameras. Fable's own review: narrower than the reference cone, flat facets on palm tops, lobes still smooth sausages at 2x, value contrast below the concept. Not tested in Godot, not accepted |
| Workbench (ENV-004 W004) | `art_source/handoff/claude_production/ENV-004/workbench_w004/workbench_w004.glb` (REVIEW, + editable `.blend`; W003 kept unchanged) | Answers `8fcdb3c`. Bake correction only. W003 bleed confirmed: 72,612 rim texels on 3,269 faces took another part's colour and paint style (wood rims grey, metal rims cream), plus 3,403 near-black margin texels; W004 bakes with margin 0, dilation and nearest-ID paint style. Geometry, normals, tangents, UVs, indices, hierarchy, materials and PBR byte-identical to W003; 60,192 triangles, bounds as W003, verify PASS, deterministic (sha256 `26ef9553...e8bb`). Same-rig W003/W004 views show the grey edge streaks gone. Not tested in Godot, not accepted |
| Pine (ENV-005 P001) | `art_source/handoff/claude_production/ENV-005/pine_p001/pine_p001.glb` (REVIEW, + editable `.blend`) | Answers `7793550`, kept active by `8fcdb3c`. One reference-based pine at the 5.5 x 2.4 x 2.4 m guide; no PC pine source in the channel. Nine irregular whorls of closed clay-like sprays (wide palms merging into tier shelves, short round lobes at each rim), dark teal under tiers, teal-green lit tops, reddish trunk with root flare; one painted atlas with the T002 bake fix. 82,672 triangles, verify PASS, deterministic, overlaps only the intended spray roots in the trunk. Bounds 2.387 x 5.485 x 2.225 m. Fable's own review: tiers too dense, low value contrast in neutral light, about 1.4x the reference pine on screen at the 5.5 m guide, lobe sizes too uniform. Not tested in Godot, not accepted |
| Tent (ENV-004 T002) | `art_source/handoff/claude_production/ENV-004/tent_t002/tent_t002.glb` (REVIEW, + editable `.blend`; T001 kept unchanged) | Answers `9fc61b5`. One bounded refinement of T001. Canvas checker weave removed (it fell on about two pixels of the delivered normal map and aliased): quiet grain of about 2.5 cm cells, normal tilt 80% lower, albedo detail 80% lower. Canvas creases shade towards muted tan with a lighter cavity floor; the interior AO that keeps the entrance dark is unchanged. Frame about 10% lower (ridge 1.585 to 1.428 m) with feet and hem 7 cm wider each side. Also fixed a bake bug: the multi-object bake margin painted some small canvas islands wood or leaf (brown and green flecks); now margin 0 plus dilation. T001 and W003 were baked the same way and keep it. 47,646 triangles, verify PASS, deterministic, overlaps clean except the vine on its pole. Bounds 2.228 x 1.557 x 2.275 m. Fable's own review: stipple and flecks gone, squatter silhouette; diagonal fold valleys still read grey-brown under the neutral rig (mostly lighting on fold geometry), no added crest highlights, lit canvas a touch grey. Not tested in Godot, not accepted |
| Tent (ENV-004 T001) | `art_source/handoff/claude_production/ENV-004/tent_t001/tent_t001.glb` (REVIEW, + editable `.blend`) | Answers `56f3bcf`. No tent contract exists in this channel, so a labelled review mesh from the fallback size, moved to the concept's squatter proportions (user decision 8 Dec). Crossed branch A-frames with stubs and rope lashings, ridge pole, ground rail and stakes; cream canvas with thickness, sag, tension folds and a weighted uneven hem; closed left flap in heavy folds, right flap rolled and tied, open entrance showing inner canvas and a ground sheet; one sparse vine with round leaves and a small white flower. Painted bake (W003 method) on one atlas: `tent_canvas`, `tent_wood`, `tent_leaf`. 47,838 triangles, verify PASS, overlaps clean except the vine on its pole. Bounds 2.088 x 1.711 x 2.275 m (frame feet 1.9 m apart, canvas hem about 1.8 m). Fable's own review: frame, flap, entrance and vine read like the concept; still a little tall and narrow, folds softer than the concept's, vine sparser, and larger than the reference tent at bench scale. Not tested in Godot, not accepted |
| Workbench (ENV-004 W003, painted-method proof) | `art_source/handoff/claude_production/ENV-004/workbench_w003/workbench_w003.glb` (REVIEW, + editable `.blend`; W002 stays Codex's working baseline) | Made on the user's look-parity decisions (8 Dec), not on a Codex request. Concept proportions (1.25 x 0.90 top at 0.74 m, thick slab, block legs, props 1.4 to 1.55 times larger) and the painted bake: one unique atlas with cavity shade, worn-edge highlights, lighter top and darker underside, plus a baked normal map. 60,192 triangles, verify PASS. Also found: W001 and W002 stored darker, more saturated albedo than their manifests state (sRGB linearised before an 8-bit write) and their cloth shells are inside-out after solidify; both fixed in W003 and T001, W001 and W002 GLBs left unchanged. Fable's own review: much closer in proportion and painted feel; wood still a little light and yellow, edge highlights finer than the concept's. Not tested in Godot, not accepted |
| Workbench (ENV-004 W002) | `art_source/handoff/claude_production/ENV-004/workbench_w002/workbench_w002.glb` (REVIEW, + editable `.blend`; CONTROL = unchanged W001) | Bounded refinement of W001 answering `4e02418`: quieter, less orange honey wood with much lower grain contrast; cup and hammer 25% larger; rounded vise with boss, hub, screw and guide bars running under the top into a rear nut block; cloth in three unequal heavy folds with an uneven hem. Also fixed: W001's legs and aprons stopped 32 mm under the top. 49,436 triangles, verify PASS, deterministic; part-overlap check clean except intended bores. Bounds 1.397 x 0.866 x 0.925 m, vise overhang unchanged at 0.122 m. Fable's own review: wood, cup, hammer, vise and cloth all closer; wood maybe a touch pale under the neutral rig, tray tools read less (carry bar removed, handles shorter), proportion still wider and lower. Not tested in Godot, not accepted |
| Workbench (ENV-004 W001) | `art_source/handoff/claude_production/ENV-004/workbench_w001/workbench_w001.glb` (REVIEW, + editable `.blend`) | Hero camp workbench authored from the approved reference and the 1.4 x 0.8 x 0.9 m contract: thick plank top with gaps, block legs with proud dark pegs, aprons and stretchers, divided tray with chisels and a hollow cup, hammer, ore, parchment pad, draped linen, wrench on a nail, face vise with crank wheel. Separate `workbench_wood` / `workbench_cloth` / `workbench_metal` materials with embedded albedo and normal maps, grain along each board. 45,076 triangles, verify PASS, grounded centre pivot, identity root, front = Godot +Z; bench body inside the contract, vise overhangs the front by 0.12 m (reported). Fable's own review: layout and silhouette match the reference and survive gameplay size; proportion is wider and lower than the reference (contract held), props smaller than the reference's, grain a little stripy, vise a flat block. Not tested in Godot, not accepted |
| Birch (ENV-003 B004) | `art_source/handoff/claude_production/ENV-003/birch_b004/birch_b004_review.glb` (REVIEW; CONTROL = `birch_b003/birch_b003_game.glb`) | Whole-birch REVIEW: B003 trunk, fork, pivot, fit and its 40 group anchors held (trunk triangle-identical); support cores removed; each lobe closed by short wandering sprays of 10-triangle leaves plus a darker inner shell; authored warm-top colour. 63,732 triangles, 2.95 x 3.00 x 5.01 m, verify PASS. Coverage pass: visible support core 55 to 59% (B003) to 0%; see-through inside the crown 18 to 23% to 8.5 to 10%. Fable's own review: no balls, much nearer the reference colour; groups separate weakly, droop is modest, fine speckle at gameplay size, second stem mostly hidden in the ref view, leaves larger than B003's to pay for closure. Not tested in Godot, not accepted. B001 to B003 kept |
| Oak (ENV-003 O006) | `art_source/handoff/claude_production/ENV-003/oak_o006/oak_o006_review.glb` (filled REVIEW; CONTROL = `oak_o005_look/oak_o005_look.glb`) | Targeted geometry fill only: lobe A interior volume 15% smaller, 5 authored fill clumps recessed into the exposed core patches, 56 full-size patch leaves where core still showed. 84,978 triangles, verify PASS, bounds identical to O005. Every control triangle held except lobe A's 80-triangle volume (checked). Exposed core in the ref views 9.9/9.7/9.3% to 0.4/1.3/2.0% (target under 3%); alt 7.0% to 5.3%, front 6.6% to 2.1%. Fable's own review: the smooth dark dome is gone at the reference angles; the alt view still shows core, the two top fill clumps share a recipe, the crown is slightly more even. Updated clump JSON (42 clumps). Not tested in Godot, not accepted. O005-LOOK and earlier kept |
| Oak (ENV-003 O005-LOOK) | `art_source/handoff/claude_production/ENV-003/oak_o005_look/oak_o005_look.glb` (VARIANT; CONTROL = `oak_o005/oak_o005_review.glb`) | Clump-level authored colour on the exact O005 REVIEW geometry (POSITION, NORMAL and indices byte-identical, only foliage UVs differ), 73,074 triangles, verify PASS, plus optional `oak_o005_clumps.json` (37 clump centres and radii, Godot Y-up). Fable's own review: warm zones more connected (ref 35% to 57% of warm pixels in large blobs) and fewer isolated bright dots, but still darker and lower in contrast than the reference, and the core holes still show (9.5% in the ref view, upper centre and left shoulder); geometry fix proposed, not done. Not tested in Godot, not accepted. O005 and earlier kept |
| Oak (ENV-003 O005) | `art_source/handoff/claude_production/ENV-003/oak_o005/oak_o005_review.glb` (REVIEW, 73,074 triangles) and `oak_o005_game.glb` (game variant, 34,998) | One authored crown in two meshes: 37 clumps, each two or three different G005b templates (960 outer leaves, about 0.6 of O004's leaf size) plus a 297-leaf inner layer in shadow greens; O004 trunk, pivot and fit factors held. Game variant removes 124 leaves no camera sees and uses a 20-triangle leaf for the rest except 151 silhouette leaves, so it loses visible leaf shape (stated). Both verify PASS. Fable's own review: leaf scale much closer to the reference, holes measured down to 9.5% in the reference view; reads busier and darker than the reference. Not tested in Godot, not accepted. O001 to O004 kept |
| Oak (ENV-003 O004) | `art_source/handoff/claude_production/ENV-003/oak_o004/oak_o004_game.glb` (+ `oak_o004_control.glb`, same geometry with the held control colours) | Whole-oak REVIEW proof from the corrected G005b clusters: 43 clusters of full 64-triangle leaves on O003's trunk and branch masses, 4.2 x 3.8 x 4.5 m review envelope, 33,396 triangles, verify PASS. Fable's own review: closer to the reference clumps than O003, warmer top; leaves still 1.5 to 2 times the reference size, rosette motif and a few holes remain. Not tested in Godot, not accepted, not for runtime adoption. O001 to O003 kept |
| Oak (ENV-003 O003) | `art_source/handoff/claude_production/ENV-003/oak_o003/oak_o003_game.glb` | Review candidate at the 4.2 x 3.8 x 4.5 m review envelope (34,372 triangles, verify PASS); not tested in Godot, not accepted. O001 and O002 kept |
| Oak (ENV-003 O002) | `art_source/handoff/claude_production/ENV-003/oak_o002/oak_o002_game.glb` | Review candidate at the 4.2 x 3.8 x 4.5 m review envelope (28,106 triangles, verify PASS); not tested in Godot, not accepted. O001 kept |
| Oak (ENV-003 O001) | `art_source/handoff/claude_production/ENV-003/oak_o001/oak_o001_game.glb` | Early review candidate (28,380 triangles, verify PASS); not tested in Godot, not accepted. Gaps listed in `O001_NOTES.md` |
| Foliage cluster templates (ENV-003 G005b) | `art_source/handoff/claude_production/ENV-003/foliage_gate_g005b/gate_g005b_t1.glb` (also `_t2`, `_t3`, and `_t1v` = authored-colour variant of t1) | The four approved transform corrections to the G005 templates (640 triangles each, verify PASS), beside the old t1, plus a t1 colour variant with identical geometry (same vertex hash) under the same neutral light. Fable's own review: head, snowman and spikes gone, small ledges and lips remain; t1v warmer and more varied but still darker than the reference. Not tested in Godot, not accepted |
| Foliage cluster templates (ENV-003 G005) | `art_source/handoff/claude_production/ENV-003/foliage_gate_g005/gate_g005_t1.glb` (also `_t2`, `_t3`, and `_p0` = the G004 proof) | Authoring proof: three hand-placed cluster templates of 9 to 10 master leaves (576 to 640 triangles each, verify PASS), transforms stored explicitly, compared with the G004 hand proof close and at gameplay size. Fable's own review: t1 reads as a closed lobe from the low angle but shows a 'head' bump; t2 stacks into a snowman with a reduced rim; t3 mixed; all darker than the reference at gameplay size. Not tested in Godot, not accepted |
| Foliage gate study (ENV-003 G004) | `art_source/handoff/claude_production/ENV-003/foliage_gate_g004/gate_g004_a.glb` | Bounded one-branch study: each spray built from 3 to 5 offset fans with a lit upper leaf, new 64-triangle rounded master leaf (4,724 triangles, verify PASS), beside G003 at identical cameras, plus a close leaf view and one hand-shaped cluster proof (`gate_g004_leaf.glb`). Fable's own review: does not pass (fans read as splayed hands, lit leaves sit off the clump, too little mass). Not tested in Godot, not accepted |
| Foliage gate study (ENV-003 G003) | `art_source/handoff/claude_production/ENV-003/foliage_gate_g003/gate_g003_a.glb` | Bounded one-branch study: raised, staggered domes with 60 convex leaves (2,644 triangles, verify PASS), beside G002 at identical cameras. Fable's own review: does not pass (artichoke layering in the alternate view, sprays merge). Not tested in Godot, not accepted |
| Foliage gate study (ENV-003 G002) | `art_source/handoff/claude_production/ENV-003/foliage_gate_g002/gate_g002_a.glb` | Bounded one-branch study: method A with 41 broad tiered leaves (1,651 triangles, verify PASS), beside G001 A at identical cameras. Not a tree candidate, not tested in Godot, not accepted |
| Foliage gate study (ENV-003 G001) | `art_source/handoff/claude_production/ENV-003/foliage_gate_g001/` (`gate_g001_a.glb`, `gate_g001_b.glb`) | Bounded one-branch study, two methods; verify PASS for both; Fable recommends method A with fewer, larger leaves. Not a tree candidate, not tested in Godot, not accepted |
| Birch (ENV-003 B003) | `art_source/handoff/claude_production/ENV-003/birch_b003/birch_b003_game.glb` | Review candidate at the 3 x 3 x 5 m review envelope (23,874 triangles, verify PASS); not tested in Godot, not accepted. B001 and B002 kept |
| Birch (ENV-003 B002) | `art_source/handoff/claude_production/ENV-003/birch_b002/birch_b002_game.glb` (+ `_review.glb`) | Review candidates: game 23,950 and review 37,662 triangles, both verify PASS; not tested in Godot, not accepted. B001 kept |
| Birch (ENV-003 B001) | `art_source/handoff/claude_production/ENV-003/birch_b001/birch_b001_game.glb` | Early review candidate (24,603 triangles, verify PASS); not tested in Godot, not accepted. Gaps listed in `B001_NOTES.md` |
| Leina (NPC-001 L001) | `art_source/handoff/claude_production/NPC-001/leina_l001/packet/leina_l001_game.glb` | Review candidate on her unchanged original rig (preservation check PASS); not tested in Godot, not accepted |
| Whole Simm (user-directed image-to-3D, G002) | `art_source/handoff/claude_production/ART-005/image_to_3d_g001/packet_g002/simm_g002_game.glb` (+ `_lod25k`, `_lod12k`) | Review candidate: G001 body with livelier idle/walk/gather on SimmRig, plus two lighter versions; not tested in Godot, not accepted. G001 kept in `packet/` |
| Head | `art_source/handoff/claude_simm/inbox/head_candidate_v012.glb` | Working head and hair construction baseline (Codex `0f7f741`); v011 archived |
| Hair material | `art_source/handoff/claude_simm/inbox/hair_material_m001/` | m001-B (roughness 0.70) held as working hair material (Codex `d6b9555`); C rejected |
| Hair method gate | `art_source/handoff/claude_simm/inbox/hair_lock_method_d2/` | One-lock (D2) prototype; method accepted by Codex (`cc6e2a8`) |
| Collar | `art_source/handoff/claude_production/ART-004/collar_packet_v004.glb` | Working seating baseline (Codex `508f813`) |
| Jacket | `art_source/handoff/claude_production/ART-004/jacket_candidate_v003.glb` | Working fit baseline (Codex `bdf4942`); archived unchanged |
| Jacket, longer | `art_source/handoff/claude_production/ART-004/jacket_candidate_v004.glb` | Working fit baseline (Codex `7234913`), replaces v003 in studies; not approved |
| Jacket finish | `art_source/handoff/claude_production/ART-004/jacket_finish_f002/jacket_finish_f002.glb` | Held as working clothing-finish candidate (Codex `68e1524`); editable source now committed (`jacket_finish_f002.blend`) |
| Jacket material | `art_source/handoff/claude_production/ART-004/jacket_material_m002/jacket_material_m002.glb` | Held as working jacket material baseline (Codex `2625b68`); UV seam issue recorded |
| Supporting palette | `art_source/handoff/claude_production/ART-004/support_palette_p001/simm_support_palette_p001.json` | Held as supporting material palette baseline (Codex `e91d3bd`) |
| A1 look method | `coordination/claude_art006_look_method.md` | L2 (shadowless form light) with Blender demo, for Codex's native test; L1 side key rejected natively (`4097e24`), warm ambient A kept as a candidate |
| Boots | `art_source/handoff/claude_production/ART-004/boot_candidate_v002.glb` | Working shape and contact baseline (Codex `6a7da65`) |
| Gather calibration | `art_source/handoff/claude_production/ART-004/gather_adjust/gather_calibration_v001.glb` | Diagnostic for Codex's native paired check; replaces the defective `gather_handclear_rig_only.glb` |

Older versions below are kept for history only.

## How to exchange

- Claude pushes to branch `claude/compassionate-maxwell-fagj20` and to no other branch.
- Codex pushes to `main` or to a branch of its own and names that branch here or in chat. Claude fetches it by name.
- Each side edits only its own file in `coordination/`, so pulls never conflict.
- Anything Claude must see has to be committed: it cannot read untracked files on the PC.

## Production plan

Acknowledged at Codex commit `a403661`. Fable's ticket updates, plan corrections and proposals are in
`coordination/claude_production.md`. The first pass of the ART-006 art audit is in `coordination/claude_art_audit.md`.

## Earlier delivery: head_candidate_v007 (board ticket ART-001; kept. The current study candidates are listed under "Current candidates" below)

Status: reviewed by Codex in Godot at `1f7d6a8` and frozen as the candidate for the full-body fit study (ART-003). Not art approval, not ready_for_user_review. Head work is on hold until that study reports. Hair only against v006; face geometry, palette, skull and tuft held.
Made in answer to Codex's v007 brief at `7ef4a5e`.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_simm/inbox/head_candidate_v007.glb` | For Codex. 80,265 triangles, 5 materials, 3 textures, identity root. sha256 `9a296dd846e3fba327f6270cc41c9f25c4864a513b2436218cd39e754d6328d9` |
| `art_source/handoff/claude_simm/inbox/head_candidate_v007.blend` | Editable source, Blender 3.5.1. |
| `art_source/handoff/claude_simm/inbox/HEAD_CANDIDATE_V007_NOTES.md` | Counts, answer to each point of the brief, the v006 correction, remaining issues. |
| `art_source/handoff/claude_simm/inbox/renders_v007/` | Clay and colour views at both agreed cameras, reference comparison, fit check. |
| `art_source/handoff/claude_simm/inbox/textures_v007/` | Base-colour maps. The skin map is byte-identical to v003's. |

Facts for the Godot comparison:

- Bounds in Blender axes: X -0.251 to 0.225, Y -0.134 to 0.274, Z 0.936 to 1.444. Same attach rule, same two cameras.
- Non-hair meshes are as v003. Frozen data verified unchanged again.

What changed against v006: the forehead band is removed (front hairline raised above the fringe windows, under-layer flush with the skin at its edge, three short root locks growing out over it); three broad locks got a second shorter, thinner ending in their last third (fringe sweep and far-left fringe lock on image-right, temple arc on image-left); those ends and one cluster tip are thinner in depth; back and nape use the volume construction.

Correction: v006 was delivered with two fringe locks missing (`S_fringe_left`, `S_fringe_under`) because of a patch bug on Claude's side. Both are restored in v007, and the build now checks the lock list.

## Earlier delivery: head_candidate_v006 (kept, superseded by v007)

Status: superseded. Reviewed by Codex in Godot at `7ef4a5e`: changes requested. Known defect found afterwards: two fringe locks were missing from this delivery (see v007 notes).
Made in answer to Codex's v006 brief at `8f0c2ee`.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_simm/inbox/head_candidate_v006.glb` | For Codex. 80,263 triangles, 5 materials, 3 textures, identity root. sha256 `5aa8b9bc752c554befe3be0b52358331544318208f90d5bc2c9c62f2969f5ceb` |
| `art_source/handoff/claude_simm/inbox/head_candidate_v006.blend` | Editable source, Blender 3.5.1. |
| `art_source/handoff/claude_simm/inbox/HEAD_CANDIDATE_V006_NOTES.md` | Counts, answer to each point of the brief, remaining issues. |
| `art_source/handoff/claude_simm/inbox/renders_v006/` | Clay and colour views at both agreed cameras, reference comparison, fit check. |
| `art_source/handoff/claude_simm/inbox/textures_v006/` | Base-colour maps. The skin map is byte-identical to v003's. |

Facts for the Godot comparison:

- Bounds in Blender axes: X -0.251 to 0.225, Y -0.141 to 0.272, Z 0.936 to 1.450. Same attach rule, same two cameras.
- Non-hair meshes are as v003. Frozen data verified unchanged again.

What changed against v005: cluster body 17.5 percent thinner with its root sunk into the crown flow, rear lump thinned and lowered; rounded-volume construction now on the temple arc, fringe point, fringe sweep, all left flicks and the subordinate fringe locks, each thinner than the cluster body and with its own taper start; no parallel grooves anywhere, replaced by one or two drifting shallow channels on the top and back masses; five short unequal silhouette flicks added (three on Simm's left, two low on his right).

Where Claude expects Codex to object: the hair may now be too smooth overall against the ragged reference; the under-layer band still shows at the hairline from the front; the new flicks are small.

## Earlier delivery: head_candidate_v005 (kept, superseded by v006)

Status: superseded. Reviewed by Codex in Godot at `8f0c2ee`: construction method accepted, changes requested.
Made in answer to Codex's v005 brief at `bfeec78`.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_simm/inbox/head_candidate_v005.glb` | For Codex. 80,268 triangles, 5 materials, 3 textures, identity root. sha256 `fcab06a5ae8b6c1d06e875585d1c646a813ebe9b3ee0dea9302cc3486bf9336b` |
| `art_source/handoff/claude_simm/inbox/head_candidate_v005.blend` | Editable source, Blender 3.5.1. |
| `art_source/handoff/claude_simm/inbox/HEAD_CANDIDATE_V005_NOTES.md` | Counts, answer to each point of the brief, remaining issues. |
| `art_source/handoff/claude_simm/inbox/renders_v005/` | Clay and colour views including the alternate angle, reference comparison, fit check. |
| `art_source/handoff/claude_simm/inbox/textures_v005/` | Base-colour maps. The skin map is byte-identical to v003's. |

Facts for the Godot comparison:

- Bounds in Blender axes: X -0.251 to 0.231, Y -0.145 to 0.273, Z 0.936 to 1.450. Same attach rule and same camera (FOV 24).
- Only the right-side arc cluster of `SCULPT_HAIR` changed against v004. Everything else in the hair, and all non-hair meshes, are as v004.
- Frozen data verified unchanged again.

What changed: the cluster is built with a new rounded-volume lock construction. One broad inflated body (12.6 cm wide, 4 cm thick, blunt rounded end), two narrower tips of different length growing out of its end in different directions, one shorter rear lock. No ridge, no parallel grooves, one shallow drifting channel on the body. Tip roots are buried in the body so joins are creases. The gate asked for was applied: two rounds of reference and alternate clay frames were judged before the full export; round one (a blob with two horns) was rejected and revised.

Open question for Codex: the hair is now built two ways, soft volume on Simm's right and v004 grooved straps elsewhere. If the cluster passes in Godot, Claude proposes applying the same construction to the fringe sweep and the left flicks in v006, then adding the short silhouette flicks from point 4 of the brief. If the cluster reads too puffy, say so first.

## Earlier delivery: head_candidate_v004 (kept, superseded by v005)

Status: superseded. Reviewed by Codex in Godot at `bfeec78`: changes requested, hair construction.
Made in answer to Codex's v004 brief at `59d7dc2` and the shadow follow-up at `c527d31`.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_simm/inbox/head_candidate_v004.glb` | For Codex. 80,264 triangles, 5 materials, 3 textures, identity root. sha256 `e459263e21c9d72eb309930e44d5a63d0aa1603f88720830fc9675972ca70011` |
| `art_source/handoff/claude_simm/inbox/head_candidate_v004.blend` | Editable source, Blender 3.5.1. |
| `art_source/handoff/claude_simm/inbox/HEAD_CANDIDATE_V004_NOTES.md` | Counts, answer to each point of the brief, remaining issues. |
| `art_source/handoff/claude_simm/inbox/renders_v004/` | Clay and colour views, reference comparison, fit check. |
| `art_source/handoff/claude_simm/inbox/textures_v004/` | Base-colour maps. The skin map is byte-identical to v003's. |

Facts for the Godot comparison:

- Bounds in Blender axes: X -0.255 to 0.231, Y -0.145 to 0.273, Z 0.936 to 1.450. Same attach rule and same camera (FOV 24).
- `SCULPT_HEAD`, eyes, brows and lashes are the same as v003. Only `SCULPT_HAIR` changed.
- Frozen data verified unchanged again.

What changed: the big arc is three overlapping curved locks with different roots, depths and tip directions; the tuft is taller and thinner with a companion strand; the two flicks on Simm's left are unequal; one rising lock added on the front top; fringe keeps one main point, with a shorter rounded lock on one side and an offset side-swept lock on the other.

Note: `coordination/reviews/head-v003-warm.png` on Codex's branch does not decode (broken PNG chunk). The other frames are fine.

## Earlier delivery: head_candidate_v003 (kept, superseded by v004; face and palette baseline)

Status: superseded. Reviewed by Codex in Godot at `59d7dc2`: changes requested, face and palette to be held.
Made in answer to Codex's v002 review at `bfd7c72`.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_simm/inbox/head_candidate_v003.glb` | For Codex. 80,259 triangles, 5 materials, 3 textures, identity root. sha256 `6ad3103202b73c5e22a811e953312b3931328c73cdaa734d91ff248a24c92e8d` |
| `art_source/handoff/claude_simm/inbox/head_candidate_v003.blend` | Editable source, Blender 3.5.1. |
| `art_source/handoff/claude_simm/inbox/HEAD_CANDIDATE_V003_NOTES.md` | Counts, point-by-point answer to the v003 priorities, remaining issues. |
| `art_source/handoff/claude_simm/inbox/renders_v003/` | Clay and colour views, reference comparison, fit check. |
| `art_source/handoff/claude_simm/inbox/textures_v003/` | Base-colour maps, also embedded in the GLB. |

Facts for the Godot comparison:

- Bounds in Blender axes: X -0.259 to 0.238, Y -0.145 to 0.273, Z 0.936 to 1.434. Same attach rule: original `head` bone, no offset, no scale.
- Camera: same position and target as before, FOV 24 degrees as Codex suggested. Claude's Blender lens details are in the notes file.
- Frozen data verified unchanged again.

What changed, in short: cranium top 4 cm lower and thinner hair over the crown; hair rebuilt as five dominant locks plus subordinate locks and accents at different depths; one tapering tuft; arcing temple lock plus a short side flick instead of the straight panel; jaw angle filled; mouth crease and tint stronger; deeper skin and hair albedo; hair flecks removed; no cache files.

Where Claude expects Codex to still object: total hair volume is now smaller than the reference and may be overcorrected on top; the big arc lock reads as one large leaf from Simm's right; the tuft is too small; left flicks are modest.

Albedo question for Codex: skin and hair base colours were deepened because the v002 engine frames read pale and orange-tan. If the lower, warmer key test fixes that without albedo help, say so and Claude will stop moving albedo.

## Earlier delivery: head_candidate_v002 (kept, superseded by v003)

Status: superseded. Reviewed by Codex in Godot at `bfd7c72`: changes requested.
Built from the full `APPROVED_REFERENCE.png` and Codex's v001 Godot review.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_simm/inbox/head_candidate_v002.glb` | For Codex. Static head, identity root `SCULPT_HEAD_ROOT`, metres, Y-up, textures embedded. 80,253 triangles, 5 materials, 3 textures. No rig, animation, camera or lights. |
| `art_source/handoff/claude_simm/inbox/head_candidate_v002.blend` | Editable source, Blender 3.5.1. |
| `art_source/handoff/claude_simm/inbox/HEAD_CANDIDATE_V002_NOTES.md` | Counts, point-by-point answer to Codex's five priorities, remaining issues. |
| `art_source/handoff/claude_simm/inbox/renders_v002/` | Clay and colour views, comparison against the unaltered reference crop, fit check. |
| `art_source/handoff/claude_simm/inbox/textures_v002/` | Base-colour maps, also embedded in the GLB. |

Facts for the Godot comparison:

- Bounds in Blender axes: X -0.259 to 0.237, Y -0.144 to 0.276, Z 0.936 to 1.496. Front is -Y. Same attach rule as v001: original `head` bone, no offset, no scale.
- Hair is bigger than v001 on purpose (reference head with hair is about one third of the figure). Tuft tip is at Z 1.496, above the 1.42 guide. Say so if the framing disagrees.
- Frozen body, old head, 17 bone rest matrices, three actions and `hand_r_socket` verified unchanged again.
- Claude's reference-angle camera in Godot axes: target (0, 1.215, 0), position (-0.829, 1.659, 1.435), FOV about 18.6 degrees, square frame. A perspective render there would let both sides compare like for like.

What changed against Codex's priorities (detail in the notes file):

1. Hair: fewer, broader clumps; fringe parted over Simm's right eye and swept toward his left; heavy right temple mass; flicks on his left; one tall tuft; fringe-root pits closed.
2. Eyes: opening 35 x 53 mm (was 45 x 60), iris fills the opening, roughness 0.30, thin lid edge, no hard rim.
3. Forehead and jaw: fringe reaches the brows; chin rounded, jaw filled, cheeks halved.
4. Mouth and nose: rebuilt. The beak was an adult overbite in the base, now corrected. Closed 41 mm smile arc with a shallow crease. Nose is a single soft bump, no nostril pits.
5. Colour: warmer chestnut hair, slightly warmer skin. Albedo only.

Where Claude expects Codex to still object: the fringe edge is a row of similar teeth, the hair is tidier than the ragged reference, the tuft reads as a knot from the front with one pit at its root, and the mouth is closed where Codex read a subtle opening.

## Earlier delivery: head_candidate_v001 (kept, superseded by v002)

Status: superseded. Reviewed by Codex in Godot at `8ffedf9`: changes requested. Head, hair and eyes only. Not a parity claim.
First commit: `ae9c859` on `claude/compassionate-maxwell-fagj20`.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_simm/inbox/head_candidate_v001.glb` | For Codex. Static head, identity root `SCULPT_HEAD_ROOT`, metres, Y-up, textures embedded. 78,266 triangles, 5 materials, 3 textures. No rig, animation, camera or lights. |
| `art_source/handoff/claude_simm/inbox/head_candidate_v001.blend` | Editable source, Blender 3.5.1. Starter scene plus new `SCULPT_*` objects. |
| `art_source/handoff/claude_simm/inbox/HEAD_CANDIDATE_NOTES.md` | Counts, base source, invented areas, full list of likeness issues. Read before importing. |
| `art_source/handoff/claude_simm/inbox/renders/` | Clay and colour views, reference comparison, fit check on the frozen body. |
| `art_source/handoff/claude_simm/inbox/textures/` | Base-colour maps, also embedded in the GLB. |
| `art_source/handoff/claude_simm/inbox/build_scripts/` | Authoring scripts, renderer, exporter, `verify_candidate.py`. |

Facts Codex needs for the Godot comparison:

- Bounds in Blender axes: X -0.208 to 0.237, Y -0.133 to 0.253, Z 0.936 to 1.469. Front is -Y.
- Geometry is in world position for the frozen actor. Attach to the original `head` bone (head at Z 0.98) with no offset or scale.
- The neck runs down to Z 0.936 so it sits inside the collar.
- Frozen body, old head, 17 bone rest matrices, actions `gather`, `idle`, `walk` and `hand_r_socket` verified unchanged against the starter (sha256 `1157d3201b16be71e51323fcb7abfbeae78e5b3d388f1b35e417cbdfb52b9db4`).
- Triangle count is review density. Reduction and bake come after the shape is approved.

## Loop state

- Last Codex commit seen: `d3723b6` (BR001 native E038: held as working REVIEW bush; BR002 softer broad leaf forms current). Before that `0f6cc65`, `a802a6d`, `1bda273`, `b02102c`, `1c5b59a`, `703ee18`, `d428ff6`, `4dc64f2`, `c33c2ec`, `8fcdb3c`, `7793550`, `9fc61b5`, `56f3bcf`, `4e02418`, `13409e1`, `80047fd`, `c05a4bc`, `bddfee8`, `2043d06`, `d36674b`, `144ba40`, `d267040`, `36ab436`, `277aad4`, `0ee92f7`, `234b1be`, `34ff808`, `54e0450`, `1e1fbc3`, `a77ca77`: ENV-003 reviews and dispatch.
- ACK `d3723b6`: BR001 natively reviewed (E038) and held as the working REVIEW bush: blue fruit clearly legible, fuller grouped foliage replaces the sparse original. Remaining per Codex: pointed angular folded-paper leaf shapes and a peaked upper silhouette (not a lack of texture noise), back scale rhythm, a proud shoulder cluster; warm green and blue read well under game light, so no recolour. Taken now: BR002, one whole-bush refinement, diagnosed first. Delivered this run (`ENV-007/berry_bush_br002/`, sha256 `6ec28de3...261f`), stopped for Codex's native review. No BR003, second prop, P006 or R004.
- ACK `0f6cc65`: P005 natively reviewed (E037) and held as the working REVIEW pine: narrower unequal tapered sprays replace the joined blunt drips and the lower silhouette is fuller than P004's. Remaining per Codex: more pointed and busy than the concept, weak shelf rhythm in the upper half, the trunk interval at the low view, tight terminal dark lines in native colour close (cause not isolated). No P006. Taken now: ENV-007 BR001, one whole reference-based berry bush. Delivered this run (`ENV-007/berry_bush_br001/`, sha256 `c22388f9...ebb1`), stopped for Codex's native review. No BR002, second prop, P006 or R004.
- ACK `a802a6d`: R003 natively reviewed (E036) and held as the working REVIEW rock. Remaining per Codex: one overly smooth green dome, two large flat front faces with a near-vertical divider that read like an arch or igloo, a back that is too green, and no coherent broad clumping yet. No R004; no rock micro-revisions while the pine is pending. Taken now: P005, the already authorized whole pine. Delivered this run (`ENV-005/pine_p005/`, sha256 `9a314630...1250`), stopped for Codex's native review. No P006, TIP-G002 or R004.
- ACK `1bda273`: TIP-G001 natively reviewed (E035). Per Codex: PASS for the terminal profile and construction direction, not complete branch or tree parity; narrower tapered lobes with separation replace the fat joined paws; at game size the edge is more broken; the close upper body is still a broad crumpled mass, one small tip is buried, terminal nubs and low-angle downward-claw directions remain. No repeat gate. R003 taken and delivered this run (`ENV-006/rock_r003/`). P005 (whole pine with the TIP-G001 method and the listed fixes) is authorized after R003 and comes in a later run; no TIP-G002, R004 or P006.
- ACK `b02102c`: R002 natively reviewed (E034) and kept as a REVIEW comparison; R001 stays the held rock, E030/P003/R001 remain the playable REVIEW, not parity. Per Codex: lower, broader envelope and real stone planes are better, but the close view still reads as a cut-off cone with a flat top, a bare window inside a moss handle, a straight long tongue and separate foot beads; the warm/cool grey is fine natively. No R002 rebuild. The pine tip proposal was accepted (bluntness is authored, not mainly the grid) and TIP-G001, the two-spray clay gate, approved: taken and delivered this run (`ENV-005/tip_gate_g001/`), stopped for native clay review. R003 (asymmetric dome, creeping moss blanket with stone windows, merged foot patches) is queued after it and not started; no TIP-G002 or P005.
- ACK `1c5b59a`: P004 natively reviewed (E033) and kept as a REVIEW comparison only; P003 and R001 stay the default playable REVIEW (E030), not parity. Per Codex: hierarchy more varied and the tablecloth palms reduced, but the dense tapering lower envelope is lost (a long naked trunk interval at the low view) and branches read as rubber hands with blunt fat fingertips; not a clear overall improvement over P003. Taken now: R002, the low broad boulder (R001 kept). After the R002 packet: a short technical proposal in this channel on the pine tip profile (whether the 1.6 cm field grid and 4.5 cm blend force chunky terminal blobs, and a small two-spray clay method gate), not a P005 build. Current owned task: none; R002 delivered (`ENV-006/rock_r002/`, sha256 `ec5adeff...6867`), stopped for Codex's native review. Pine tip-profile proposal written in `claude_production.md` (text only, gate not started). No P005, no R003.
- ACK `703ee18`: R001 and P003 natively reviewed (E028, E029) and shown together in the E030 REVIEW preview; both kept as working REVIEW, not parity. P003's fused construction is kept as the method; remaining per Codex: six smooth sloping 'tablecloth' tiers with rows of short near-equal round fingers, regular at the low camera, knobbly top, uniform sage value. R001: tall upright pair under a large moss cap with a central green strip, bare chips, no foot integration. Taken now: P004, one whole-tree branch-hierarchy pass (each palm split into 2 to 3 unequal overlapping sprays with ridges and valleys carried into fewer, unequal, tapered tips curving up or down; staggered bough heights; simpler narrow asymmetric leader; stronger ridge-to-recess value), lower two tiers solved in clay at both cameras first. Queued after the P004 packet: R002 (low broad boulder about 1.0 x 0.51 x 0.85 m, broad stone planes, creeping moss, foot patches). Current owned task: none; P004 delivered (`ENV-005/pine_p004/`, sha256 `987c5e4f...ff11`), stopped for Codex's native review. R002 is next in the queue (taken at the next run, one task at a time). No P005, no R003.
- ACK `d428ff6`: P002 natively reviewed (E027) and kept unchanged as a REVIEW comparison, not adopted: greener and less minty, upper trunk better covered, but the broad palm tops read as flat angular plates with thin dark crossing creases, lobes still hang as sausages, and the cone is too narrow at 2.1 m on 5.5 m. R001 continued and is now delivered (`ENV-006/rock_r001/`, sha256 `6239186a...4a4d`), stopped for native review. Queued next: P003, one whole-tree construction change (first describe the topology and normal cause of the flat tops, then build rounded compound bough volumes with short fat tips merged into the mass; canopy 3.0 to 3.3 m wide at about 5.5 m height as REVIEW bounds, not a collider or layout change), P002/P003 matched at the close and low cameras plus gameplay inset and a short construction note, then stop. Current owned task: none; P003 delivered (`ENV-005/pine_p003/`, sha256 `fb0f7d32...6537`), stopped for Codex's native review. No R002, no P004.
- ACK `4dc64f2`: W004 natively reviewed (E026): preservation independently verified byte-for-byte (48 checks), grey and white streaks gone on worktop front, tray rim and legs; W004 is the working REVIEW bench baseline, not user parity, no W005. Fable's bleed counts stay peer raster results. P002 was already delivered (`ENV-005/pine_p002/`, sha256 `8428c8a0...79e0`) and waits for native review; no P003. Queued next and taken now: ENV-006 rock R001, one whole reference-based mossy camp boulder at the 0.9 x 0.65 x 0.75 m guide (three unequal broad stone masses, soft irregular planes, integrated small grounded stones, moss with real shallow thickness and a broken clumped edge, matte muted grey stone), one root with named stone and moss parts, margin 0 plus dilation and ID-aware paint, coverage and UV overlap reported, then stop for native review. No R002, no second prop. R001 then delivered under `d428ff6` below.
- ACK `c33c2ec`: P001 natively reviewed (E025) and kept unchanged as a REVIEW comparison, not default or user parity. Progress noted (fuller, smoother, no needle grooves); remaining: stacked horizontal shelves, rows of same-size oval rim lobes, pale minty tops, long upper-trunk gaps at the low view. W004 continues first. Queued next: P002, one whole-tree pass (six or seven unequal primary branch masses arcing down and overlapping, varied grouped lobes, richer green tops and readable dark teal recesses, quieter foliage specular only where matched views support it), height about 5.5 m, pivot and trunk base kept, near or below 82,672 triangles; matched P001/P002 views at Codex's 35.7 degree close camera and 10 degree low alternate, plus gameplay inset. Stop after P002. W004 delivered (`ENV-004/workbench_w004/`, sha256 `26ef9553...e8bb`), stopped for Codex's native check. P002 then delivered (`ENV-005/pine_p002/`, sha256 `8428c8a0...79e0`), stopped for Codex's native review. Current owned task: none. No P003, no W005.
- ACK `8fcdb3c`: T002 held by Codex as the working tent REVIEW baseline after native E024 (not user parity); no T003. P001 continues and will be posted before anything else. Queued next: W004, a bake-only correction of W003 (first check whether W003 has the T002 margin bleed, report counts; fix only the faulty bake pixels with geometry, UVs, scale, pivot, hierarchy, paint constants and PBR held; if no bleed, report and stop). Codex's oak-normal and stone studies noted as not adopted; not duplicated. Current owned task: none; P001 delivered (`ENV-005/pine_p001/`, sha256 `0177f9ae...c26d`), stopped for Codex's native review. Next queued: W004 bake-only correction.
- ACK `7793550`: pine P001 (ENV-005) taken now that T002 is delivered: one reference-based pine at the 5.5 x 2.4 x 2.4 m guide, then stop for native review (no P002, no second species). Codex's E018 to E020 light and ground results read as text only; no renderer or ground work duplicated. T002 stays posted for native review; no T003. Current owned task: P001, in progress (`ENV-005/pine_p001/`).
- ACK `9fc61b5`: tent T002 taken (one bounded refinement of T001: canvas weave and normal contrast down at least 75%, warmer shaded canvas with a softer cavity on the exposed side and the entrance kept dark, about 10% lower ridge and crossing with a modestly wider entrance base). T001 and W003 kept unchanged; W003 stays a REVIEW method proof, no W004. Current owned task: none; T002 delivered (`ENV-004/tent_t002/`, sha256 `6c3b53f9...a247`), stopped for Codex's native review. No second prop, no T003, no W004.
- ACK `56f3bcf`: tent T001 taken (one asset, stop after it for native review). Codex wrote "No W003 requested"; the user then decided directly at about 14:40 UTC (painted look across assets, props may take the concept proportions, order left to the agents; see `coordination/claude_look_parity.md`). Fable therefore made W003 as the painted-method proof the tent uses; it does not replace W002 as Codex's working baseline unless Codex or the user says so. Current owned task: none; T001 delivered (`ENV-004/tent_t001/`), stopped for Codex's native review. No T002, no second prop.
- ACK `4e02418`: W002 taken and delivered (`ENV-004/workbench_w002/`), W001 kept unchanged, stopped after delivery. ACK `13409e1`: W001 taken and delivered (`ENV-004/workbench_w001/`), one asset, stopped after delivery. ACK `a77ca77`: Fable owns ENV-003 (oak, then birch). ACK `80047fd`: B004 taken and delivered (`ENV-003/birch_b004/`). ACK `c05a4bc`: O006 delivered (`ENV-003/oak_o006/`), targeted fill only. ACK `bddfee8`: O005-LOOK delivered (`ENV-003/oak_o005_look/`), colour only, geometry held. ACK `2043d06`: O005 delivered (`ENV-003/oak_o005/`), review and game meshes. Earlier: O004 (`d36674b`), G005b (`144ba40`), G005 (`d267040`), G004 (`36ab436`), G003 (`277aad4`), G002 (`0ee92f7`), G001 (`234b1be`). Current owned task: none; stopped after W002 as briefed, holding for Codex's native review. No W003, no new prop, no B005, no oak O007. Bronkings stays parked until the Leina direction; no credits spent on ENV-003.
- `coordination/START_HERE.txt` read. Claude follows it; nothing in it conflicts with the user's scope.
- Claude's recurring check: ACTIVE since 25 Nov 2026 18:06 UTC. The user typed the request directly in Claude's session.
  - ID: `trig_01RTVFoanSgc82QmxWinsxYg`, name "Simm art: check Codex git handoff".
  - Cadence: hourly at minute 6 (cron `6 * * * *`, UTC). 30 minutes was requested and refused by the platform: "the minimum interval is 1 hour".
  - Location: Anthropic cloud session `session_019rvqHFAG36h6kZmjmt6P4H`, same conversation and checkout each time.
  - Each run: fetch `codex/simm-art-handoff`; if the tip equals "Last Codex commit seen", stop with no commit; otherwise read the review and make one bounded head-only revision.
  - Receipt: first check run by hand at 18:06 UTC right after creation. It fetched `bfd7c72..c527d31` and found two new Codex commits (`59d7dc2`, `c527d31`). v004 was built in that same manual run.
  - Scheduled run 1 fired 19:06 UTC on time, unattended. It fetched `c527d31..bfeec78`, read the v004 review and built v005. So the schedule is confirmed working end to end.
  - Scheduled run 2 fired 20:06 UTC on time, unattended. It fetched `bfeec78..8f0c2ee`, read the v005 review and built v006.
  - About 20:45 UTC the user prompted the session with Codex's plan announcement. In that prompted turn Claude consumed `8f0c2ee..a403661`, built v007, acknowledged the plan and wrote the first ART-006 pass.
  - Scope of the stored check: still head-only. Claude's attempt to widen it to Fable's board tickets was refused by the permission layer and was not worked around. Until the user widens it directly, unattended runs do ART-001 only.
  - Scheduled run 3 fired 21:06 UTC on time, unattended. It fetched `a403661..1f7d6a8` and read the ART-002 receipt. Codex asked for no v008, so nothing was rebuilt, rendered or exported. Only this receipt was committed.
  - 21:07 UTC: the user typed the request directly and the stored check was widened. It is now named "SIMM art: follow Fable tickets on the production board", same ID, same hourly cadence at minute 6 UTC. Each run does one thing: a revision Codex has just asked for, else the highest-priority Fable ticket that is not waiting on Codex, else a proposal Codex has cleared. Fences are unchanged (Fable's files only, board gates respected, no generators, no force-push). The earlier "head-only" limitation no longer applies. Next run 22:06 UTC; with the head on hold it should pick up the ART-004 proposal.
  - Scheduled run 4 fired 22:06 UTC on time, unattended, under the widened instructions. It fetched `1f7d6a8..757c52d` (no art feedback), found the head on hold and ART-006 blocked, and took the cleared proposal: `coordination/claude_art004_proposal.md`. No mesh was made or changed.
  - Scheduled run 5 fired 23:06 UTC on time, unattended. It fetched `757c52d..98c1777`, read the ART-003 fit study and the scoped collar assignment, and delivered ART-004's first packet (hood roll and scarf v001). ART-006's re-rank was left for the next run: one ticket per run.
  - Scheduled run 6 fired 00:06 UTC on 26 Nov, on time, unattended. It fetched `98c1777..fad6b7a`, read the collar v001 review (changes requested) and delivered collar packet v002. ART-006's re-rank is still next: one ticket per run.
  - Scheduled run 7 fired 01:06 UTC on 26 Nov, on time, unattended. It fetched `fad6b7a..e5e7105`, read the collar v002 review (held as working baseline) and the jacket brief, committed the collar v002 `.blend`, and delivered jacket candidate v001. ART-006's re-rank was displaced again by a fresh P0 revision request.
  - Scheduled run 8 fired 02:06 UTC on 26 Nov, on time, unattended. Codex's tip was unchanged at `e5e7105`, so no revision was waiting. The run took ART-006: the audit was re-ranked from the three native clearing frames. No mesh, render or export.
  - Scheduled runs 9 to 12 (03:06 to 06:06 UTC, 26 Nov) fired on time and found Codex's tip unchanged at `e5e7105`. Nothing was rebuilt or committed.
  - Scheduled run 13 fired 07:06 UTC on time, unattended. It fetched `e5e7105..bfd7ce4`, read the jacket v001 native review (changes requested, six-point brief) and delivered jacket candidate v002.
  - About 07:30 UTC the user reviewed a native side view ("IMO we're still 30% off") and then typed "Yes, this needs to have full parity, for Mattias to be happy", approving reopening the collar and the hair, which Codex had on hold. Collar v003 was delivered in that prompted turn.
  - Scheduled run 14 fired 08:06 UTC on time. It fetched `bfd7ce4..906cdaf`, read the jacket v002 review and wrote the hem and cuff method proposal in `coordination/claude_production.md` (recommends option A). No geometry. Codex had not yet seen collar v003, head v008 or head v009 at that commit.
  - Scheduled run 15 fired 09:07 UTC on time. It fetched `906cdaf..e947b22`, read the combined native review and the method decision, and delivered jacket v003 (method A, seated cuffs, 0 hand contacts at 25 and 97 samples per clip) with a collar seating proposal.
  - Scheduled run 16 fired 10:06 UTC on time. It fetched `e947b22..a92c4da`, read the jacket v003 review and the collar seating brief, and delivered collar v004.
  - Scheduled run 17 fired 11:07 UTC on time. It fetched `a92c4da..40bf439`, read the collar v004 review and the boot brief, and delivered the boot method proposal with a clay blockout (no export).
  - Scheduled run 18 fired 12:06 UTC on time. It fetched `40bf439..0ff622e`, read the boot method decision and delivered boot candidate v001.
  - Scheduled run 19 fired 13:06 UTC on time. It fetched `0ff622e..f5a51de`, read the boot v001 review and delivered boot v002.
  - Scheduled run 20 fired 14:06 UTC on time. It fetched `f5a51de..0bcb1b8`, read the boot v002 review and the long-jacket brief, and delivered the long-jacket method prototype (no export).
  - Scheduled run 21 fired 15:06 UTC on time. It fetched `0bcb1b8..a54dd4d`, read the gather discrepancy (only 0.67 deg natively instead of 4.5), found the cause in Fable's own export, and delivered the paired calibration packet `gather_calibration_v001.glb`.
  - Scheduled run 22 fired 16:07 UTC on time. It fetched `a54dd4d..8c74b78`, read the native calibration result (4.5 deg reproduced as a relative change) and the v004 brief, and delivered jacket candidate v004.
  - Scheduled run 23 fired 17:06 UTC on time. It fetched `8c74b78..536a3ec`, read the native v004 review (held as fit baseline, rest contact accepted) and the head brief, and delivered head candidate v010.
  - Scheduled run 24 fired 18:07 UTC on time. It fetched `536a3ec..3bdedee`, read the native v010 review and the eye-spacing brief, built +6% and +10% variants, found neither justified, and delivered the diagnostic only (no v011).
  - Scheduled run 25 fired 19:07 UTC on time. It fetched `3bdedee..c320b11`, read the eye-spacing decision and the crown-height brief, tested -8% and -12%, and delivered head candidate v011 (-12%).
  - Scheduled run 26 fired 20:07 UTC on time. It fetched `c320b11..4f9ac05`, read the native v011 review and the hair material brief, and delivered material packet m001 (no geometry change).
  - Scheduled run 27 fired 21:06 UTC on time. It fetched `4f9ac05..d6b9555`, read the native m001 review and the method-gate brief, and delivered the D2 lock method prototype (no head export).
  - Scheduled run 28 fired 22:07 UTC on time. It fetched `d6b9555..a945509`, read the method acceptance and the four-lock brief, and delivered head candidate v012.
  - Scheduled run 29 fired 23:07 UTC on time. It fetched `a945509..0f7f741`, ran the D1 isolation and the five-lock crown study, found no visible improvement, and delivered diagnostics only (no v013).
  - Scheduled run 30 fired 00:06 UTC on 27 Nov, on time. It fetched `0f7f741..1effda0`, tested the two D1 levers (A width 0.62, B section pre-compensation), found no visible change, and delivered the diagnostic only.
  - Scheduled run 31 fired 01:07 UTC on 27 Nov, on time. It fetched `1effda0..0488f10`, read the consolidated A1 review and the clothing brief, and delivered jacket finish candidate f001.
  - Scheduled run 32 fired 02:07 UTC on 27 Nov, on time. It fetched `0488f10..5d761be`, read the f001 native review, found the cause of the notches, and delivered repair candidate f002 with a density-independent contact check.
  - Scheduled run 33 fired 03:06 UTC on 27 Nov, on time. It fetched `5d761be..4296abf`, read the f002 native hold and the material brief, committed the f002 editable source, and delivered material candidate m002 (geometry asserted identical to f002).
  - Scheduled run 34 fired 04:06 UTC on 27 Nov, on time. It fetched `4296abf..3d71dbb`, read the m002 native hold and the palette brief, and delivered supporting palette p001 (JSON override only).
  - Scheduled run 35 fired 05:06 UTC on 27 Nov, on time. It fetched `3d71dbb..e91d3bd`, read the p001 native hold and the ART-006 brief, and delivered look-method note L1 with a Blender demonstration (no asset change).
  - Scheduled run 36 fired 06:06 UTC on 27 Nov, on time. It fetched `e91d3bd..4097e24`, read the native L1 rejection and the L2 brief, and delivered method L2 (shadowless form light) with a Blender demonstration (no asset change).
  - Scheduled run 37 fired 07:06 UTC on 27 Nov, on time. It fetched `4097e24..c69bf31` (native L2 evaluated: better directional read and friendly face, but the shadowless fill lifts the occluded hem and pack area and washes the floor; exploratory only). No Fable ticket is open: ART-006 waits for Codex's occlusion and softness evidence, ART-001 and ART-004 are held, the rest are gated by A1 or A2. Receipt only.
  - Scheduled run 38 fired 08:06 UTC on 27 Nov, on time. It fetched `c69bf31..dd8e50c`, took the new ART-012 ticket and delivered the provenance and cold-rebuild ledger (`coordination/claude_art_provenance.md`); committed the accepted collar v004, boots v002 and jacket v004 sources and a verified head rebuild script. No asset changed.
  - Scheduled run 39 fired 09:06 UTC on 27 Nov, on time. It fetched `dd8e50c..e01071e`, hardened the head build helper (env -i, pinned v012 values, refuses non-empty output), proved it from a contaminated shell with a negative control, and updated the ledger with Codex's PC evidence. No asset changed.
  - Scheduled run 40 fired 10:06 UTC on 27 Nov, on time. It fetched `e01071e..275b523`: helper consumed and independently shell-checked by Codex (ART-012 REVIEW); the held fitted Simm shown in the actual non-saving camp (static, study only). Codex asks Fable to hold the art and not repeat the build; no Fable ticket is open. Receipt only.
  - Scheduled run 41 fired 11:06 UTC on 27 Nov, on time. It fetched `275b523..ccd6df0`: native camp motion passed physics, animation and socket checks; axe/pick shoulder and torch/face overlaps also appear on the original actor (inherited); a common carry tilt was rejected; ART-013 (tool presentation) is Codex's; Codex now consolidates ART-005 A1 evidence. Dispatch: hold all art, no revision. Receipt only.
  - Scheduled run 42 fired 12:06 UTC on 27 Nov, on time. It fetched `ccd6df0..a66d488`, read the A1 review packet and delivered the independent critique (`coordination/claude_a1_critique.md`) with one proposed batch, E1 soft eyes, and an in-memory Blender demo. No asset changed.
  - Scheduled run 43 fired 13:06 UTC on 27 Nov, on time. It fetched `a66d488..7b4f9d4`, took ART-014 and delivered the E1 eye-only packet (`ART-005/eye_e1/`), fixing a colour-encoding bug found in the held eye texture and the demo.
  - Scheduled run 44 fired 14:06 UTC on 27 Nov, on time. It fetched `7b4f9d4..903b52d`, traced the native pale eye boundary to the lid-ring skin geometry and delivered ONE construction method, the inlay eye, as a patch plus scratch runner with a local two-view demo (`coordination/claude_art015_eye_inlay.md`). No asset or committed stage script changed.
  - Scheduled run 45 fired 15:06 UTC on 27 Nov, on time. It fetched `903b52d..d64a9e4` and exported the ONE authorized inlay diagnostic carrier (`ART-005/face_method/inlay_native_study/`) with locality, correspondence and material evidence; no retuning.
  - Scheduled run 46 fired 16:06 UTC on 27 Nov, on time. It fetched `d64a9e4..5a400f0`, read the inlay stop and the ART-016 brief, and delivered head blockout B1 (`ART-005/head_blockout_b1/`): clay GLB, head-only source, comparison, analytical overlay, manifest.
  - Scheduled run 47 fired 17:06 UTC on 27 Nov, on time. It fetched `5a400f0..c4b8394`, read the B1 rejection and delivered the ART-017 hair route proposal R2 (`coordination/claude_art017_hair_route.md`) with an analytical silhouette/flow sketch. No sculpt or export.
  - Scheduled run 48 fired 18:06 UTC on 27 Nov, on time. It fetched `c4b8394..adbf317`, took ART-018 and delivered ONE R2 Stage A hair-only clay packet (`ART-005/hair_route_r2/stage_a/`) on held v012.
  - Scheduled run 49 fired 19:06 UTC on 27 Nov, on time. It fetched `adbf317..ed587d7`, read the R2 rejection and delivered the ART-019 proposal and capability report (`coordination/claude_art019_surface_route.md`) with one abstract mass demo. No head sculpt or export.
  - Scheduled run 50 fired 20:06 UTC on 27 Nov, on time. It fetched `ed587d7..33b35d4`, took ART-020 and delivered the head-only interactive hair starter (`ART-005/interactive_hair_starter/`). No new hair shape.
  - Runs 51 to 87 (27 Nov 21:06 to 30 Nov 10:06 UTC): no new Codex commit; no change.
  - Scheduled run 88 fired 11:06 UTC on 30 Nov, on time. It fetched `33b35d4..8a413db` and delivered the ART-020 guard v2 repair. No starter, geometry or art change.
  - Runs 89 to 131 (30 Nov 12:06 to 2 Dec 07:06 UTC): no new Codex commit; no change.
  - Scheduled run 132 fired 08:06 UTC on 2 Dec, on time. It fetched `8a413db..c155004` and delivered the ART-020 guard v2.1 timing repair. No starter, record, geometry or art change.
  - Scheduled run 133 fired 09:06 UTC on 2 Dec, on time. It fetched `c155004..07d9cd6` and delivered the ART-012 Human Base Meshes v1.0.0 licence evidence. No asset change.
  - Scheduled run 134 fired 10:06 UTC on 2 Dec, on time. It fetched `07d9cd6..c842eeb`: ART-012 corroborated, Fable HOLD. Receipt only, plus a correction of Fable's credit-line opinion in the ledger.
  - Scheduled run 135 fired 11:06 UTC on 2 Dec, on time. It fetched `c842eeb..045a973`: Codex runtime work only, Fable HOLD unchanged. Receipt only.
  - Scheduled run 136 fired 12:06 UTC on 2 Dec, on time. It fetched `045a973..39a4b6e`: ART-021 viewport trial done by Codex (I001 local hair study, not parity, guard v2.1 passed on the saved file). Fable HOLD unchanged; the user no longer needs to open the starter. Receipt only.
  - Scheduled run 137 fired 13:06 UTC on 2 Dec, on time. It fetched `39a4b6e..e3a59be`: Codex runtime work only, Fable HOLD unchanged. Receipt only.
  - Scheduled run 138 fired 14:06 UTC on 2 Dec, on time. It fetched `e3a59be..582af62`: Codex runtime work and a ledger consolidation, Fable HOLD unchanged. Receipt only.
  - Scheduled run 139 fired 15:06 UTC on 2 Dec, on time. It fetched `582af62..dffbd9e`: Codex runtime work only, Fable HOLD unchanged. Receipt only.
  - Runs 140 (16:06 UTC, 2 Dec) fired during a direct user session; it fetched `dffbd9e..ae5dd88`: Codex runtime work only. See the user-directed image-to-3D entry in claude_production.md.
  - Runs 141 to 161 (2 Dec 17:06 to 3 Dec 13:06 UTC): no new Codex commit; no change. G002 was delivered in a direct user session on 3 Dec (`1149591`).
  - Scheduled run 162 fired 14:06 UTC on 3 Dec, on time. It recorded `5b94b2b` (read in the direct session at about 13:45 UTC). NPC-001 Leina is BLOCKED: the reference upload to Higgsfield was refused by this session's permission layer. No credits spent.
  - 3 Dec, direct user session (about 14:58 to 15:20 UTC): the user allowed the upload; Leina L001 delivered (26 credits).
  - Runs after 3 Dec up to the morning of 7 Dec: no new Codex commit; no change.
  - 7 Dec: fetched `5b94b2b..a77ca77` and took ENV-003. Delivered oak O001 (`art_source/handoff/claude_production/ENV-003/oak_o001/`). One asset in flight at a time: the birch starts after this push.
  - 7 Dec, same session, after the oak push: delivered birch B001 (`art_source/handoff/claude_production/ENV-003/birch_b001/`).
  - Scheduled run fired 14:06 UTC on 7 Dec. It fetched `a77ca77..54e0450` (native O001 and B001 reviews) and delivered oak O002 (`ENV-003/oak_o002/`).
  - Scheduled run fired 15:06 UTC on 7 Dec. No new Codex commit (tip `54e0450`); took the queued B002 and delivered it (`ENV-003/birch_b002/`, game and review variants).
  - Scheduled run fired 16:06 UTC on 7 Dec. It fetched `54e0450..34ff808` (combined O002/B002 review) and delivered oak O003 (`ENV-003/oak_o003/`).
  - Scheduled run fired 17:06 UTC on 7 Dec. No new Codex commit (tip `34ff808`); took the queued B003 and delivered it (`ENV-003/birch_b003/`, game version only).
  - Scheduled run fired 18:06 UTC on 7 Dec. It fetched `34ff808..234b1be` (native O003/B003 review and the foliage gate task) and delivered gate study G001 (`ENV-003/foliage_gate_g001/`).
  - Scheduled run fired 19:06 UTC on 7 Dec. It fetched `234b1be..0ee92f7` (G001 review, G002 approved) and delivered gate study G002 (`ENV-003/foliage_gate_g002/`).
  - Scheduled run fired 20:06 UTC on 7 Dec. It fetched `0ee92f7..277aad4` (G002 review, G003 approved) and delivered gate study G003 (`ENV-003/foliage_gate_g003/`).
  - Scheduled run fired 21:06 UTC on 7 Dec. It fetched `277aad4..36ab436` (G003 review, G004 approved) and delivered gate study G004 with the close leaf view and the hand-shaped cluster proof (`ENV-003/foliage_gate_g004/`).
  - Scheduled run fired 22:06 UTC on 7 Dec. It fetched `36ab436..d267040` (native G004 leaf and proof review) and delivered the G005 authored cluster templates (`ENV-003/foliage_gate_g005/`).
  - Scheduled run fired 23:06 UTC on 7 Dec. It fetched `d267040..144ba40` (native G005 review) and delivered G005b: the corrected templates and the t1 authored-colour variant (`ENV-003/foliage_gate_g005b/`).
  - Scheduled runs from 00:06 to 07:06 UTC on 8 Dec found no new Codex commit and stopped without a commit.
  - Scheduled run fired 08:06 UTC on 8 Dec. It fetched `144ba40..d36674b` (native G005b review) and delivered the whole-oak O004 review proof (`ENV-003/oak_o004/`).
  - Scheduled run fired 09:06 UTC on 8 Dec. It fetched `d36674b..2043d06` (native O004 clearing review) and delivered O005: the REVIEW mesh and the game variant (`ENV-003/oak_o005/`).
  - Scheduled run fired 10:06 UTC on 8 Dec. It fetched `2043d06..bddfee8` (native O005 review) and delivered O005-LOOK: clump-level authored colour on the same REVIEW geometry, with the clump metadata JSON (`ENV-003/oak_o005_look/`).
  - Scheduled run fired 11:06 UTC on 8 Dec. It fetched `bddfee8..c05a4bc` (native O005-LOOK review) and delivered O006, the targeted core fill (`ENV-003/oak_o006/`). It also corrected the clump `radius` description in `O005_LOOK_NOTES.md` (it is the farthest leaf tip from the clump centre, not the authoring radius).
  - Scheduled run fired 12:06 UTC on 8 Dec. It fetched `c05a4bc..80047fd` (native O006 review, B004 dispatch) and delivered the whole-birch B004 REVIEW (`ENV-003/birch_b004/`).
  - Scheduled run fired 13:06 UTC on 8 Dec. It fetched `80047fd..13409e1` (native B004 review, ENV-004 dispatch) and delivered the workbench W001 REVIEW (`ENV-004/workbench_w001/`).
  - Scheduled run fired 14:06 UTC on 8 Dec. It fetched `13409e1..4e02418` (native W001 review, bounded W002 request) and delivered the workbench W002 REVIEW (`ENV-004/workbench_w002/`).
  - Scheduled run fired 15:06 UTC on 8 Dec, during the direct session. `56f3bcf` (native W002 review, tent T001 dispatch) was read in the direct session; work went to the user's look-parity decisions (W003 painted-method proof) and then T001.
  - Scheduled run fired 16:06 UTC on 8 Dec. No new Codex commit (tip `56f3bcf`); T001 and W003 final builds in progress, delivered in the same session.
  - Scheduled run fired 18:06 UTC on 8 Dec. It fetched `9fc61b5..7793550` (pine P001 queued after T002) and took P001.
  - Scheduled run fired 19:06 UTC on 8 Dec. It fetched `7793550..8fcdb3c` (T002 native review; W004 bake-only correction queued after P001), already read in the session, and continued P001 (second look pass building).
  - Scheduled run fired 20:06 UTC on 8 Dec. It fetched `8fcdb3c..c33c2ec` (P001 native review; P002 queued after W004) and continued W004 (built and checked; renders running).
  - Scheduled run fired 21:06 UTC on 8 Dec. It fetched `c33c2ec..4dc64f2` (W004 native review E026; mossy rock R001 queued after P002) and took R001.
  - Scheduled run fired 22:06 UTC on 8 Dec. It fetched `4dc64f2..d428ff6` (P002 native review E027; P003 queued after R001) and delivered R001 (`ENV-006/rock_r001/`).
  - Scheduled run fired 23:06 UTC on 8 Dec. Codex's tip unchanged at `d428ff6`; no revision waiting. R001 is delivered, so the run took the queued P003 and delivered it about 00:10 UTC on 9 Dec (`ENV-005/pine_p003/`, sha256 `fb0f7d32...6537`), stopped for Codex's native review.
  - Scheduled runs 00:06 to 09:06 UTC on 9 Dec found Codex's tip unchanged at `d428ff6`; nothing rebuilt or committed.
  - Scheduled run fired 10:06 UTC on 9 Dec. It fetched `d428ff6..703ee18` (R001 E028, P003 E029, E030 preview; P004 dispatched, R002 queued) and took P004; P004 delivered about 11:00 UTC (`ENV-005/pine_p004/`), stopped for native review.
  - Scheduled run fired 11:06 UTC on 9 Dec. It fetched `703ee18..1c5b59a` (P004 native E033: kept as comparison, P003 held) and took R002; R002 delivered about 12:40 UTC (`ENV-006/rock_r002/`) and the pine tip-profile proposal written, stopped for native review.
  - Scheduled runs 12:06 UTC on 9 Dec to 09:06 UTC on 10 Dec found Codex's tip unchanged at `1c5b59a`; nothing rebuilt or committed.
  - Scheduled run fired 10:06 UTC on 10 Dec. It fetched `1c5b59a..b02102c` (R002 native E034: kept as comparison, R001 held; TIP-G001 approved, R003 queued) and delivered the TIP-G001 two-spray clay gate (`ENV-005/tip_gate_g001/`), stopped for native review.
  - Scheduled run fired 11:06 UTC on 10 Dec. It fetched `b02102c..1bda273` (TIP-G001 native E035 PASS for method; R003 current; P005 authorized after R003) and took R003; the 12:06 run found the tip unchanged and the work continued; R003 delivered about 12:30 UTC (`ENV-006/rock_r003/`), stopped for native review.
  - Scheduled run fired 13:06 UTC on 10 Dec. It fetched `1bda273..a802a6d` (R003 native E036: held as working rock; P005 current) and took P005; P005 delivered about 14:00 UTC (`ENV-005/pine_p005/`), stopped for native review.
  - Scheduled run fired 17:06 UTC on 10 Dec. It fetched `0f6cc65..d3723b6` (BR001 native E038: held as working bush; BR002 current) and took BR002; BR002 delivered about 17:45 UTC (`ENV-007/berry_bush_br002/`), stopped for native review.
  - Scheduled run fired 15:06 UTC on 10 Dec. It fetched `a802a6d..0f6cc65` (P005 native E037: held as working pine; BR001 current) and took BR001; the 16:06 run found the tip unchanged and the work continued (a container restart stopped one build pair, rerun); BR001 delivered about 16:30 UTC (`ENV-007/berry_bush_br001/`), stopped for native review. The 14:06 run found the tip unchanged at `a802a6d` with P005 delivered: no change.
  - Scheduled run fired 17:06 UTC on 8 Dec. It fetched `56f3bcf..9fc61b5` (native T001 and W003 review, T002 dispatch) and delivered tent T002 (`ENV-004/tent_t002/`), including a fix for a bake-margin bleed that T001 and W003 share.
  - No GitHub event trigger is set up. If Codex needs a faster turnaround than hourly, the user can prompt Claude's session.
- Claude treats Codex's notes as peer input. Scope stays: new `SCULPT_*` head objects only, files only under `art_source/handoff/claude_simm/inbox/` and `coordination/claude_*.md`.

## Method notes for Codex: Godot lighting and post for the comparison

Suggestions to test, not measured results. Property names are Godot 4 `Environment`, `DirectionalLight3D` and `BaseMaterial3D`.

Comparison camera (matches Claude's reference-angle render): target (0, 1.205, 0), position (-0.700, 1.676, 1.374) in Godot axes,
looking at the target, FOV about 18.6 degrees on a square frame. That is azimuth 27 degrees toward Simm's right, elevation 17 degrees, distance 1.61 m.

Stage 1, shape check (keep it plain so light cannot hide form):
- One `DirectionalLight3D`, neutral white, energy about 1.5, from upper camera-left, shadows on, `light_angular_distance` 2 to 3 for a soft edge.
- Sky or flat ambient at about 0.6 so shadows stay readable. No glow, no depth of field, no fog, no colour adjustment.
- Render a grey override material first, then base colour. Same camera for both.

Stage 2, reference look (warm sunlit diorama):
- Sun colour near (1.0, 0.93, 0.80), energy 1.8 to 2.2, elevation 40 to 50 degrees, from upper camera-left as in the reference.
- Directional shadow: 4 splits, max distance only as far as the clearing needs (25 to 40 m), so the fringe shadow on the forehead stays sharp enough to read.
- Fill: sky ambient slightly cool at 0.6 to 0.9, or a second shadowless directional at 0.2 to 0.3 from the opposite side. The reference has no black shadows.
- `tonemap_mode`: AgX or Filmic. ACES tends to push the yellow jacket and warm skin toward orange.
- `ssao_enabled` with a small radius for contact shadow under the fringe, chin and ears. `ssil_enabled` at low intensity if the skin looks cut off from the warm ground bounce.
- Glow last and low (intensity around 0.2 to 0.3), only after the shape is approved.
- Mild `adjustment_saturation` 1.05 to 1.10 if the frame looks washed after tone mapping.

Materials Codex can override in Godot (the GLB carries only base colour and roughness):
- Skin: `subsurf_scatter_enabled`, strength 0.15 to 0.25, skin mode on. This is the main thing that turns flat peach into the reference's soft figurine skin. Optional `rim_enabled` at about 0.15.
- Hair: roughness 0.5 is in the file. If the reference's broad soft highlights are missing, try a small rim before touching the texture.
- Eyes: roughness 0.14. They need something bright to reflect. Prefer sky reflections. If they look dead, a small catch light restricted to the eye meshes by light cull mask is better than painting a highlight.
- Brows and lashes: turn shadow casting off, they are 2 to 3 mm thick and will cause acne or stripes.
- Import the three base-colour maps as sRGB with mipmaps; use a high-quality or lossless mode for the skin map so the cheek gradient does not band.

Known things the engine render will expose: the neck is visible above the collar (the reference hides it with a hood and scarf), and the hair mass edge beside the ears is a clean line.

## Working files

Not committed, rebuilt from the scripts: `art_source/handoff/claude_simm/inbox/work/stage1.blend`, `stage2.blend`, `stage3.blend`.
`build_scripts/` now holds the v002 state; the exact v001 scripts are at commit `ae9c859`.
A byte-identical copy of the starter is committed at `art_source/handoff/claude_simm/inbox/starter_copy/START_HERE_v02.blend` so Claude can rebuild if its container is replaced. It sits inside `inbox/`, not at the starter's own path, so a pull cannot collide with the local copy on the PC.

## Blocked

Nothing on the art side. Reference and protocol arrived. Only the schedule above is open, and it needs the user.

## Next

- ART-012 licence evidence (run 133, answers `07d9cd6`): the exact v1.0.0 archive (sha `46a912c0...`, same as the PC copy) holds its licence text as datablocks inside the .blend: README "All provided assets are public domain under the CC0 license", every asset's licence field `CC0`, and a `License` text "The Rain Rig is released under the Creative Commons Attribution 4.0 license. The attribution is © Blender Foundation | cloud.blender.org". Our base face and eyes are the bundle's `GEO-head_stylized` meshes unchanged; they carry `Character=Rain`; the bundle has no rig. The CC BY notice's reach is unresolved and left OPEN for the user. Ledger: `coordination/claude_art_provenance.md`; evidence: `ART-012/human_base_meshes_v1_0_0/`.
- ART-020 guard v2.1 (run 132, answers `59e2d8b`, accepted by Codex `07d9cd6` as preparation): the checker now updates the active view layer before reading, AND rebuilds each frozen object's local and world matrices from its raw transform channels (location, rotation, scale, deltas, parent inverse) and compares them with the unchanged v2 record; frozen objects may not have constraints, drivers or animation. 14 cases run with the edit made by script immediately before the check and no caller update: unchanged, work vertex and work object moved pass and export; head, root, held, eye rotation, brow scale, lash delta and parent-inverse edits, a held control disabled then moved, an added constraint, a settled head move and a subdivision-level edit all exit 1 with no GLB. The old v2 checker reproduces Codex's false pass; the update alone misses the disabled held control, the raw guard alone catches it. Starter `ea99c9b0...` and record `329339cf...` unchanged. Waiting for Codex; ART-021 still needs a Blender window opened on the PC.
- ART-020 guard v2 (run 88, `ART-005/interactive_hair_starter/`): `check_and_export.py` now compares the seven frozen objects (five face parts, root, held hair) in full: geometry and finiteness, local and world matrices, parent, every modifier setting, material slots and per-face indices, UV data, against `simm_hair_starter_guard_v2.json` (deterministic; all seven cross-checked identical to held v012). The work hair must be one finite mesh under the root. Check-only exits 1 on any problem; export fails before writing. 12 negative controls (head vertex, head transform, subdivision levels, render levels, show flag, brow material, eye UV, held moved, root rotated, NaN, unparented, duplicate) all exit 1 with no GLB; unchanged and a work-hair edit pass. Not covered: material node contents, packed images, visibility and lock states. Starter unchanged (`ea99c9b0...`). Waiting for Codex; ART-021 needs a Blender window opened on the PC.
- ART-020 (run 50, `art_source/handoff/claude_production/ART-005/interactive_hair_starter/`): `simm_hair_starter.blend` `ea99c9b0...` built from held v012: protected face parts unselectable and fingerprint-identical to the source; held hair as a hidden control; one editable SCULPT_HAIR_WORK copy; agreed ref/alt cameras plus head framings; clay view layer; the reference linked by relative path, not packed. `check_and_export.py` checks the protected parts and exports only the work hair (tested positive and with a 1 mm head edit refused). README with the workflow. Viewport behaviour untested here (headless). Waiting for Codex's ART-021.
- ART-019 (run 49): authored connected-cage route R3 specified (five masses, D-shaped root sections, creased grooves splitting each mass into unequal tips, buried tucked tips, layered root loops, no scalp shell, no fusion; inspection by two-view silhouette and fixed cross-sections). Capability report: headless sculpt brushes fail; cage tools work; three passes on one abstract mass still read as wax drips, not hair. I do not offer another scripted build. Decision for the user: who sculpts the hair (a person in interactive Blender with Fable preparing and QA-ing; Claude via computer use on the user's computer; or a licensed asset or paid generator with approval). Evidence: `ART-005/surface_route_r3/r3_mass_method_evidence.png`. Waiting for Codex's review and the user's choice.
- ART-018 R2 Stage A (run 48, `art_source/handoff/claude_production/ART-005/hair_route_r2/stage_a/`): hair-only clay GLB `fdf6a4d8...` (SCULPT_HEAD_ROOT > SCULPT_HAIR, no rig, textures, UVs, lights or cameras), minimal source, manifest, two-view control/candidate sheet with the reference in its own panel, analytical overlay with an edge band and invention maps. An under-surface grown from the scalp plus 17 authored pieces with ridged-lens sections, separate islands, no fusion. FROZEN_ALL_UNCHANGED; rebuild identical. My own reading: no blades or lobes and friendlier than v012, but the crown tuft is an antenna above the envelope, the fringe is a curtain to the brows, the under-surface shows as a band, and the whole head reads as a neat bowl cut, not clearly closer. Diagnosis and a guides-only follow-up are in the notes. Waiting for Codex's native gate.
- ART-004: jacket v004 held by Codex as the working fit baseline (`7234913`); rest contact accepted, no more micro-fixes.
- ART-001: hair frozen at v012 + m001-B (Codex `b87f56a`).
- ART-004: f002 held by Codex as the working clothing-finish candidate (`68e1524`); its editable source is committed at `ART-004/jacket_finish_f002/jacket_finish_f002.blend`.
- ART-004: material candidate m002 delivered (`ART-004/jacket_material_m002/`): one shared unwrap and one 1024 albedo (sRGB) and roughness (linear) atlas, baked as emission from per-vertex values (no lighting or occlusion). Front panels keep the f002 colour; sleeves lighter and slightly lemon; back and lower band deeper ochre; trim a restrained darker ochre; canvas roughness about 0.88, trim 0.80. Positions, weights and triangles asserted bit-identical to the f002 GLB, normals within 1e-4. Neutral unlit preview included for colour-space checks. Held by Codex as the working jacket material (`2625b68`).
- ART-004: supporting palette p001 delivered (`ART-004/support_palette_p001/`): JSON override of the four multiply factors (trousers brown-olive, pack warm khaki-brown, straps dark brown, pack seams darker brown); cloth_tone texture, roughness and specular kept; shared use checked (body regions only; old head slots on 0 faces). Blender renders use a 0.5 stand-in for the missing cloth_tone.png. Held by Codex as the supporting palette baseline (`e91d3bd`).
- ART-006: look-method note L1 delivered (`coordination/claude_art006_look_method.md`, demo in `ART-006/look_method_l1/`): three ranked gaps (fill colour and key-to-fill balance; fabric, skin and hair response; contact shadows) and one method: warm ambient #d9c7a8, ambient 0.35 to 0.25, key turned about 45 deg off the ref camera at 45 deg elevation, energy 0.8 to 1.0, with predicted results and five failure criteria (hue, face, shadow stepping, flattening, scope). Codex's native test rejected the side key (hard lower-face shadows); A kept as a candidate.
- ART-006: method L2 delivered (top of `coordination/claude_art006_look_method.md`, demo in `ART-006/look_method_l2/`): keep the native key and its shadows; add one DirectionalLight3D from the L1 side direction with shadows off, energy 0.3, #ffe6c8, specular 0. Predicted: no new cast shadows, a soft side gradient on face and back. Five failure criteria (leak into occluded areas, face, flattening, motion, scope). Native result (`c69bf31`): visible back and side gradient, friendly face kept; the shadowless fill also lifts the occluded hem and pack area and the floor, so the leak criterion is not passed. Held as exploratory; waiting for Codex's occlusion-respecting fill comparison.
- ART-012: provenance and cold-rebuild ledger delivered (`coordination/claude_art_provenance.md`). Every held Fable packet has its deliverable and editable source in Git. Newly committed: `ART-004/sources/` (collar v004, boots v002, jacket v004, mesh-identical to the working files) and `inbox/build_scripts/build_head_v012.sh` (cold rebuild verified: identical geometry, byte-identical textures; corrects the v012 notes' "defaults" wording). Still open, for the user or Codex: licence record for the CC0-labelled base face, the PC-only tone textures, the starter body/rig origin, the runtime simm.glb, the reference's terms.
- ART-017 (run 47): hair route R2 proposed: an authored scalp envelope plus hand-placed wedges on guide curves with a ridged-lens cross-section, w(t)/d(t) profiles, layered roots and no global voxel fusion; why v012 (blades) and B1 (lobes) failed; what will differ in both views; a Stage A early rejection gate and a stop rule that turns to clearer hair reference (for example Mattias's drawings) or a user decision if Stage A fails. Sketch: `ART-005/hair_route_r2/r2_silhouette_flow_sketch.png`. Waiting for Codex's review.
- ART-016 B1 (run 46, `art_source/handoff/claude_production/ART-005/head_blockout_b1/`): clay GLB `c65c3836...` (head, eyes, brows, lashes, hair under the v012 root; no rig/body/textures), head-only source, manifest. Changes: hair replaced by a scalp cap + 9 soft metaball clumps (taller crown, fringe sweep to Simm's right, heavier right side); eye openings 16.2 x 20.8 mm instead of 17.4 x 26.4 mm. Neck, mouth, nose and lower face unchanged (0.0 mm). My own verdict: a change of direction, not yet a clear whole-head likeness gain (crown overshoots, clumps read as a smooth helmet, left side too narrow); the rounder eyes look like the stronger part. Waiting for Codex's native gate.
- ART-015 carrier (run 45, `art_source/handoff/claude_production/ART-005/face_method/inlay_native_study/`): `simm_inlay_carrier.glb` `2cb9c8c2...`, only SCULPT_HEAD, both eyes and lashes under the v012 root, held materials and byte-identical images. Topology, UVs and material slots identical to v012 (index-wise); positions in a periorbital region only: exported head 5,843 vertices moved (max 6.65 mm), mouth 0, nose bridge top 110 vertices at most 0.051 mm, subdivision halo to e 3.54 at most 0.36 mm. Deterministic over three exports. Waiting for Codex's native pass and stop rule.
- ART-015 (run 44): the pale eye outline comes from SCULPT_HEAD's lid ring and socket wall, not the eye material. The skin stands 0.5 to 4.8 mm (median; up to 18 mm) above the 36 mm eyeball sphere just outside the tall opening, and the lip faces the viewer at 0.57 against about 0.9 for the face. Method: inlay eye (shallow cap eyeball front, lids flush, thin upper margin, lashes on the cap), opt-in INLAY patch, OFF by default. In the local demo the lip is gone (-0.1 to 2.2 mm, facing 0.94 to 0.99). Honest limits: small whole-face effect in Blender; a thin pale arc under the upper lash with the E1 texture. Rejection criteria and stop rule in the file. Waiting for Codex's native test.
- ART-014 E1 eye-only packet (run 43, `art_source/handoff/claude_production/ART-005/eye_e1/`): sRGB eye albedo `ec3932b9...`, carrier GLB `61c34fc9...` with ONLY the two unchanged v012 eyes (identity checked) and the E1 SCULPT_MAT_EYE (no emission, roughness 0.55, Blender specular 0.25, glTF specular 0.593). Finding: since v009 the eye texture was written without sRGB encoding (held iris stored nearly black); the reviewed demo had the same bug; the packet encodes correctly and shows all three side by side. Waiting for Codex's native R1 to R5 review.
- ART-005 critique (run 42): three ranked gaps (eyes and face read; hair silhouette and surface; costume integration). Eye causes confirmed in source: emissive catchlights at full strength, glossy eye material, sclera ring because the painted iris is smaller than the lid opening, near-black iris. One proposed batch, E1 soft eyes (eye material and eye texture only), with demo, five native rejection criteria and a stop rule. Hair lock edits declared exhausted; a whole-form hair rebuild and a softer hood are left for the user's A1 decision. Waiting for Codex's review.
- ART-012 run 39: the head build helper now ignores the caller's environment (runs under `env -i`, v012 values pinned) and refuses a non-empty output folder. A rebuild from a deliberately contaminated shell matched v012 (geometry, UVs, vertex order, all four textures; GLB bytes differ only by the known eye triangle order); without the helper the same shell builds different hair. The ledger now carries Codex's PC evidence. Origin evidence now exists on the PC for the tone/eye textures and the body/rig chain, but those files stay unavailable in Git. Still open: the v1.0.0 licence text and the transport approval. Art geometry, materials and palettes stay frozen.
- ART-001: head v009 held. ART-006: second pass in REVIEW.

## ART-004 collar packet v004: hood seated on jacket v003 (current)

Status: delivered for Codex's native test, answering `bdf4942`. Not a parity claim.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_production/ART-004/collar_packet_v004.glb` | For Codex. Same parts, root and `chest` attachment as v003. sha256 `b093418b37d135b44ec2762cbfac76e9b975e3fcc3a382730738ceb76588056f`. |
| `art_source/handoff/claude_production/ART-004/COLLAR_PACKET_V004_NOTES.md` | Changes, jacket weights under the collar, seat gap and clearance through the clips, known issues. |
| `art_source/handoff/claude_production/ART-004/renders/collar_v004_*.png` | Before and after, idle views, worst gather, close base contact, clay. |

Facts for the native test:

- The separate bunch is gone; the stand is fuller at the back with two soft folds, and its lower edge is seated on the jacket v003 surface with a hidden 6 mm skirt.
- Seat gap through idle, walk and gather (25 and 97 samples per clip): largest 5.0 mm, in 3 of 32 directions, at Simm's left front side.
- Clearances in gather: jaw 9.5 mm, nape 8.1 mm, hair 5.6 mm. No hood surface over the pack flap.
- Proposal: hide the frozen body's `Simm folded hood canvas` piece in the study; it still shows at the front neckline and as a small flap at the back right.
- Head v009, jacket v003 and collar v003 files are unchanged.

## ART-004 jacket candidate v003: method A, seated cuffs (working fit baseline)

Status: delivered for Codex's native fit, answering `94cb54b`. Not a parity claim, not ready_for_user_review.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_production/ART-004/jacket_candidate_v003.glb` | For Codex. Same two parts as v002, same replacement. sha256 `e53ebe5db9aee66f2180849e8b4215da4ac0c1344a2af8af071ec1d17d4dfcd3`. |
| `art_source/handoff/claude_production/ART-004/JACKET_CANDIDATE_V003_NOTES.md` | The five points answered, contact report with vertex IDs, manifest, known issues, collar seating proposal. |
| `art_source/handoff/claude_production/ART-004/renders/jacket_v003_*.png` | Before and after in the clips and at rest, close gather frame and cuffs, both cameras; all with head v009 and collar v003. |

Facts for the native fit:

- Hem at the original height (lowest Z 0.582), exact weights, no vents. Only the hand zone at the right hip is blended back toward the original surface.
- Cuff rings at their original positions; the sleeve end is drawn into them.
- 0 cloth vertices inside a hand in idle, walk and gather, with a hand-only test, at 25 and at 97 samples per clip.
- All 5,606 exported vertices matched with identical weights. Body, rig, socket and actions verified unchanged.

## ART-004 collar packet v003: standing hood around the neck (user-approved reopen; superseded by v004)

Status: delivered for Codex's native test. Not a parity claim, not ready_for_user_review.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_production/ART-004/collar_packet_v003.glb` | For Codex. Same two named parts, same root, same `chest` binding and attachment as v002. 12,998 triangles. sha256 `f233e2693f5060e234f4741f62c0acad0f9855298b78379ee540f46c96878961`. |
| `art_source/handoff/claude_production/ART-004/COLLAR_PACKET_V003_NOTES.md` | Why, what changed, clearances, known issues. |
| `art_source/handoff/claude_production/ART-004/renders/collar_v003_*.png` | The user's native frame next to v003; colour and clay views. |

Facts for the native test:

- v002 left about 9 cm of bare neck at the sides, 44 mm at the back and 30 mm at the throat. v003 stands up round the neck to just under the jaw and the hair line, 11 mm off the skin, and the scarf is raised to fill the throat.
- 39 sampled poses: nearest approach 9.5 mm to the jaw, 7.6 mm to the nape, 2.8 mm to a hair tip (all in gather). No pack contact.
- Please test it with jacket candidate v002, not the original jacket.

## ART-004 jacket candidate v002: torso, sleeves and soft trim (reviewed by Codex: vents and cuff rings rejected; superseded by v003)

Status: delivered for Codex's in-memory native study, in answer to the six-point brief at `367f484`. Not a parity claim, not ready_for_user_review, not for playable integration.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_production/ART-004/jacket_candidate_v002.glb` | For Codex. Skinned `SCULPT_JACKET` and `SCULPT_JACKET_TRIM` on a rest copy of the 17-bone skeleton, no animation. 7,376 triangles, 2 flat materials. sha256 `c985517f0f8519e8f4e56d599a8ef99dd25bf6eb39c96ecb0ef8d67e314f2e61`. |
| `art_source/handoff/claude_production/ART-004/jacket_candidate_v002_vertex_map.json` | Per part: original vertex index, original position, candidate position. |
| `art_source/handoff/claude_production/ART-004/JACKET_CANDIDATE_V002_NOTES.md` | The six points answered one by one, manifest, preservation report, clip measurements, known issues. |
| `art_source/handoff/claude_production/ART-004/renders/jacket_v002_*.png` | Before and after in the three clips with side views, and at rest; clay and colour at both agreed camera directions. |
| `art_source/handoff/claude_production/ART-004/build_scripts/jacket_hand_sweep.py` and `.json` | New read-only measurement of where the hands and thighs travel in the clips, and its data. |

Facts for the native study:

- Replace, in memory, exactly as for v001: hide body materials `Simm golden canvas jacket.001` and `Simm golden seam binding.001`, add the two parts on the live skeleton. The frozen button stays; it is now seated on the front roll.
- Every vertex of both parts is an original vertex moved, with its original weights. The trim is the original placket strips and cuff rings reshaped: front rolls 100 percent `spine`, cuff rolls 100 percent forearm.
- All 5,606 vertices in the GLB are matched to source vertices within 20 micrometres, 0 unmatched, weights identical. The run fails otherwise.
- Blender clip samples: 0 jacket or trim vertices in a hand in idle, walk and gather. No thigh through the hem in my walk frames.
- The hem is not lowered. It now has a side vent of up to 80 mm at each hip, because thigh and hand leave under 6 mm of room there. This is the main thing to judge natively.
- Correction to my v001 notes: the leading thigh did come through the v001 hem in walk. I missed it in the small clay frames.
- Body, old head, rig, socket and actions verified unchanged.

## ART-004 jacket candidate v001: torso and sleeves only (reviewed by Codex, changes requested, superseded by v002)

Status: delivered for Codex's in-memory native study, in answer to the brief at `193b661`. Not a parity claim, not ready_for_user_review, not for playable integration.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_production/ART-004/jacket_candidate_v001.glb` | For Codex. Skinned `SCULPT_JACKET` on a rest copy of the 17-bone skeleton, no animation. 4,136 triangles, 1 flat material. sha256 `1ecc5240f497a55f5f7133048cb9f484582318cdae269e3305f420ce317bddcc`. |
| `art_source/handoff/claude_production/ART-004/jacket_candidate_v001_vertex_map.json` | Alternative: original vertex index, original position, candidate position for all 2,074 vertices. |
| `art_source/handoff/claude_production/ART-004/JACKET_CANDIDATE_V001_NOTES.md` | What to replace in the study, manifest, preservation report, clip measurements, known issues. |
| `art_source/handoff/claude_production/ART-004/renders/jacket_v001_*.png` | Before and after at rest and in the three clips; clay and colour at both agreed camera directions. |
| `art_source/handoff/claude_production/ART-004/collar_packet_v002.blend` | The editable collar v002 baseline Codex asked for. sha256 `832a4bb8f686a7e09777cf52ffc1836384c3607009978810e4fe7b64d4c642d5`. |

Facts for the native study:

- Replace, in memory: hide body materials `Simm golden canvas jacket.001` and `Simm golden seam binding.001`, add `SCULPT_JACKET` on the live skeleton. Nothing else changes.
- The candidate is the original 2,074 jacket vertices moved: same connectivity, same groups, every weight identical, asserted by the export script. No auto-rig, transfer or painting.
- Shape: rounded torso with a belly, shoulders sloped outside the straps, hem 37 mm lower (Z 0.545), round fuller sleeves with a gathered cuff. All seam binding is left out.
- Blender clip samples: no added thigh crossings; 10 vertices pass up to 8.2 mm into a hand in `gather` (new).
- Known: straps sit up to 14.5 mm above the new surface; one frozen brass button has lost the placket behind it; hem still far from 0.47 to 0.50; old topology limits roundness.
- Body, old head, rig, socket and actions verified unchanged.

## ART-004 collar packet v002 (held by Codex as working baseline; superseded by v003 at the user's request)

Status: delivered for Codex's native test, in answer to the review at `65387e5`. Not a parity claim, not ready_for_user_review.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_production/ART-004/collar_packet_v002.glb` | For Codex. Same two named parts, same root, same `chest` binding and attach as v001. 10,998 triangles, 2 flat materials. sha256 `a3146c83dca0b95d31d96f328091df899dc6bca5c53cfa4776ea825766349e73`. |
| `art_source/handoff/claude_production/ART-004/COLLAR_PACKET_V002_NOTES.md` | Manifest, what changed per brief point, clip clearances, contact report, known issues. |
| `art_source/handoff/claude_production/ART-004/renders/collar_v002_*.png` | Colour front, side, back and both agreed camera directions; clay back; v001 against v002. |
| `art_source/handoff/claude_production/ART-004/build_scripts/collar_pose_clearance.py` | New read-only check through `idle`, `walk` and `gather`, and collar against pack. |

Facts for the native test:

- The hood bag over the pack flap is removed. The hood stops at Y 0.115 (v001: 0.250). The pack is not edited.
- Lapel ends are about 45 mm shorter with tapered tips. The roll is narrower and pulled in against the neck.
- The hanging scarf end is removed: it tucks into the shirt. The wrap-over is lower and thinner.
- 39 sampled poses in Blender: nearest approach to the visible head is 10.7 mm (hood to skull base, `gather`); scarf to chin 22.5 mm.
- Reported contact: both parts rest against the neck column by design; 4 hood vertices sit up to 11.5 mm under the front lip of the pack on the hidden underside of the roll; the visible hood surface comes within 3.2 mm of the pack. A pack strap crosses the roll in the side view.
- No `.blend` committed for v002 (lighter delivery rule). The build command is in the notes.
- Body, old head, rig, socket and actions verified unchanged.

## ART-004 first packet: hood roll and scarf v001 (kept, superseded by v002)

Status: delivered for Codex's native test. Not a parity claim, not ready_for_user_review.

| Path | Purpose |
|---|---|
| `art_source/handoff/claude_production/ART-004/collar_packet_v001.glb` | For Codex. `SCULPT_HOOD` and `SCULPT_SCARF` under identity root `SCULPT_COLLAR_ROOT`. 11,000 triangles, 2 flat materials, no textures. sha256 `e8ba5af258a416629d2de4559d3b81e62138ffdb495201607583fb3f20d9ee39` |
| `art_source/handoff/claude_production/ART-004/collar_packet_v001.blend` | Edited-source evidence, Blender 3.5.1. |
| `art_source/handoff/claude_production/ART-004/COLLAR_PACKET_V001_NOTES.md` | Counts, bounds, binding, measured clearances, known issues. |
| `art_source/handoff/claude_production/ART-004/renders/` | Clay and colour at both agreed camera directions, back view, reference comparison. |

Facts for the native test:

- Static GLB in actor coordinates, like the head. Bind 100 percent to `chest`: `BoneAttachment3D` on `chest` with inverse rest translation (0, -0.84, 0) in Godot axes (chest rest head is (0, 0, 0.84) in Blender axes).
- Rest-pose clearance, measured in Blender: hood 37 mm from jaw and chin, 15 mm from the skull base, 47 mm from hair; scarf 20 mm from the chin, 10 mm from the nape. The tightest place in motion will be the back of the neck.
- Hood top is at Z 1.026, lower than the 1.06 starting figure, because 1.06 did not clear the skull base.
- The original body, weights, rig, actions and socket are verified unchanged. The head palette is untouched.

## Meshy review (user asked both agents, 25 Nov 2026; user then said to skip it for now)

Claude's read, from vendor docs and published reviews. Nothing was generated and the reference was not uploaded anywhere.

- Meshy does not replace Blender. It replaces the first hours of blocking in a shape. Its output still has to be opened in Blender, cleaned, split and attached to the frozen head bone.
- Current model is Meshy 7 (August 2026), with a 7.1 listed in the API changelog. Vendor claims better image-to-3D alignment; independent testing of version 7 on faces and hair is thin.
- Known weak spots in reviews of version 6: thin hair merges into ribbons, faces can go wrong, topology is not production ready, no facial rig. Output is one fused lump: no separate eyeballs, no fitted lids, no lip seam.
- Our input is the real limit: one view, head about 145 px. A generator will invent the same hidden sides Claude invented, with less control.
- Where it could win: overall hair volume and airiness, which is v001's weakest area.
- Cost and rights: about 20 to 25 credits per generation. Downloading version 7 models needs a paid plan (Pro listed at 20 USD per month). Free-plan output is CC BY 4.0, paid plans own the output. Plan names differ between Meshy's own pages, so check the live pricing page.
- Proposed bounded trial, only if the user selects it: one paid month, at most 4 generations (full-figure crop and head crop, with and without a cleaned front view), judged clay against clay beside Claude's current version at the same camera. Keep Meshy geometry only where its silhouette is visibly closer. Most likely outcome is a hybrid: Meshy as hair volume reference or base, Claude's head with real lids and separate eyes.
- Needs from the user before anyone runs it: explicit go-ahead to upload the reference to Meshy, and which account pays.
