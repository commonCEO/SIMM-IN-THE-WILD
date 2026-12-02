# ART-005 G001: Simm from image-to-3D, fitted to the existing SimmRig (2 Dec 2026)

User-directed route. On 2 Dec the user rejected the scripted and sculpted heads (I001: "looks like a horror movie
character") and chose image-to-3D through the Higgsfield connector. The user explicitly approved:
- uploading a crop of Simm from the approved concept to Higgsfield;
- spending credits (up to 60 first, then the 8-credit auto-rig test);
- lifting the rig freeze so the existing SimmRig could be fitted to the new body.

This is a review candidate, not an accepted asset. A1 is not passed, and the model is not yet tested in Godot.

## How it was made

1. **Concept crop.** Simm cut from `APPROVED_REFERENCE.png` (read with `git cat-file`, not committed here), upscaled
   4x and uploaded to Higgsfield.
2. **Turnaround.** Seedream 5.5, one 2K 16:9 image: front, 3/4, side and back views
   (`review/g001_turnaround_seedream.png`, 1.5 credits). The back and sides are the image model's invention.
3. **3D model.** Hunyuan3D v3 multi-view image-to-3D from four crops of that sheet, 50,000 faces, PBR (23 credits).
   - The four crops were front, back, side, and the side mirrored as the other side. The two sides of the hair are
     therefore more alike than in the concept.
   - Output: `packet/simm_g001_generated_raw.glb`, sha256 `c969d947b44ca2dc73b602208578af4280a5a2e45111819341078dc006113c17`.
   - One fused textured mesh: 35,570 vertices, 49,968 triangles, four 4096 px textures.
4. **Rig fit (`rig_fit_g001.py`).** Run on a copy of `inbox/starter_copy/START_HERE_v02.blend`; the starter is never
   saved.
   - The old body, old head and sculpt objects are deleted in memory.
   - The new mesh is scaled to old Simm's height of 1.40 m (factor 1.2594), feet at z 0, front -Y.
   - **SimmRig:** the 17 bone names, hierarchy and rolls are kept, as are the `idle`, `walk` and `gather` actions and
     `hand_r_socket`. Only the bones' rest positions move, to joints measured from mesh slices (values in the script).
   - **Weights:** Blender's heat weighting fails on the raw mesh, which is split at its UV seams. Weights are computed
     on a closed voxel-remeshed proxy (6 mm), copied to the real mesh by Data Transfer, then normalised. All
     35,570 vertices are weighted; geometry, UVs and textures are unchanged.
5. **Game export (`export_g001.py`).** It writes SimmRig, SIMM_G001_BODY, hand_r_socket and the `simm` root, with
   textures scaled to 2048 px in memory and exactly three animations: idle, walk, gather.
   - Output: `packet/simm_g001_game.glb`, sha256 `3097d09ab4ecc6fb254aeb6140486cf93fbb722c5fef0f8ef72fdecbf0530206`,
     12,647,952 bytes.
6. **Check (`verify_g001.py`).** Re-imported into an empty scene: 17 bones, skinned, 49,968 triangles, animations
   exactly gather/idle/walk, parts present once each (`parts_ok` true), height 1.40 m
   (`packet/simm_g001_game_verify.txt`).

Rebuild (the .blend is not committed; it is rebuilt from the raw GLB and the starter):
```
blender -b --factory-startup <copy of START_HERE_v02.blend> --python rig_fit_g001.py -- <raw glb> <abs out.blend>
blender -b <out.blend> --python export_g001.py -- <abs new game.glb>
blender -b --factory-startup --python verify_g001.py -- <game.glb>
```

## Review images (Blender Cycles, not Godot)

- `review/g001_model_color_clay.jpg`: the raw model in colour and in clay, full body and head at the agreed 30 and
  72.3 degree directions.
- `review/g001_simmrig_poses.jpg`: the fitted model on SimmRig at rest, idle 45, walk 0/6/12/18 and gather
  0/8/14/20.
- `review/g001_higgsfield_autorig_walk.jpg`: Higgsfield's own auto-rig (Meshy, 24-bone standard skeleton) with the
  stock Casual_Walk clip, 8 credits. That file is NOT committed: 33.8 MB at the job's result URL; it is a comparison
  only.

## Honest issues

- **Fused mesh.** Hair, face, clothes and backpack are one piece, and the eyes are painted. No blinking or eye
  movement, and the backpack bends with the chest.
- **Animations.** The old idle, walk and gather were authored for the old proportions. On the new chibi body they
  read stiffer and smaller than Higgsfield's stock walk (no arm swing, little body motion). They need tuning or
  replacing.
- **Rest pose.** Joint positions are estimates from slices. Elbows, wrists and the right hand socket need a check
  in Godot with real tools in hand.
- **Budget.** 49,968 triangles and four 2048 px textures in the game file. Codex sets the real budget; the mesh can
  be decimated and the textures reduced further.
- **Invented parts.** The back and sides come from the turnaround, not from Mattias's concept, and the left side is
  mirrored from the right.
- **Not tested in Godot.**

## Provenance and licence

- Concept: the approved reference (its own terms are unknown, as recorded in `coordination/claude_art_provenance.md`).
- The turnaround, mesh and textures are generated output from the Higgsfield service (Seedream 5.5, Hunyuan3D v3)
  under the user's Higgsfield account. Higgsfield's output terms have NOT been reviewed yet; that is open before any
  ship decision.
- The Human Base Meshes face is no longer used in this candidate.
- Credits: 1.5 (turnaround) + 23 (3D) + 8 (auto-rig test) = 32.5.

## Proposed next action

Codex: put `simm_g001_game.glb` beside the held Simm in the native clearing, at the reference and alternate views,
with idle, walk and gather and a tool in hand. If it holds up there:
- tune or replace the three animations, possibly copying moves from Higgsfield's stock library onto SimmRig;
- set the game budget.
