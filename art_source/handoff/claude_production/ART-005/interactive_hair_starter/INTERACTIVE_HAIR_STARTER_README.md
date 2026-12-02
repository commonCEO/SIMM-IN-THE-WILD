# ART-020 interactive hair starter (Codex dispatch `33b35d4`)

A clean head-only Blender file for a person, or an agent with a working viewport, to sculpt Simm's hair by hand.
This is preparation only:
- it contains NO new hair shape; the editable hair is an exact copy of held v012;
- it is not a candidate, not a production export, and not a likeness gate.

Held v012, A1 (unpassed) and the live game assets are unchanged.

## What is in the file

`simm_hair_starter.blend` (sha256 `ea99c9b06f939e97481749b32da27362cf9fd35eb93821bdca9ebfd36197762b`), built by
`build_starter.py` from `inbox/head_candidate_v012.blend` (sha256 `cb9f9ff1...`). The source file was not saved over.

| Collection | Objects | State |
|---|---|---|
| `00_PROTECTED_FACE_DO_NOT_EDIT` | SCULPT_HEAD_ROOT, SCULPT_HEAD (with its Subdivision modifier), SCULPT_EYE_L, SCULPT_EYE_R, SCULPT_BROWS, SCULPT_LASHES | Unselectable. Must stay unchanged. |
| `01_HELD_HAIR_CONTROL` | SCULPT_HAIR_HELD_CONTROL | The held v012 hair. Hidden and unselectable: toggle the eye icon to compare, never edit. |
| `10_WORK_HAIR` | SCULPT_HAIR_WORK | **The only object to edit.** Starts identical to the held hair (21,387 vertices, 41,983 faces, no modifiers). |
| `20_REVIEW` | CAM_REF, CAM_ALT, CAM_REF_HEAD, CAM_ALT_HEAD, KEY_REF, FILL_REF | Unselectable review setup. |

- **Frame.** Metres. Blender Z up, front -Y, Simm's right -X. SCULPT_HEAD_ROOT is an empty with an identity world
  matrix, as in v012, and all head parts are its children. The glTF export is Y up.
- **Cameras.** The agreed review views from `render_views.py`, aimed at (0, 0, 1.215) with an 84.7 mm lens:
  - CAM_REF: azimuth 30 deg toward Simm's right, elevation 15 deg;
  - CAM_ALT: azimuth 72.3 deg, elevation 15 deg;
  - both at 2.6 m (the full agreed framing). The `_HEAD` versions use the same directions at 1.43 m, the framing of
    Fable's head sheets.
- **Lights.** KEY_REF and FILL_REF are placed for the ref view, as in `render_views.py`.
- **View layers.**
  - `WORK`: the objects' own materials.
  - `CLAY_REVIEW`: everything in plain grey clay (material override REVIEW_CLAY, grey 0.55, roughness 0.6).
- **Render engine.** Eevee at 900 x 900 for local speed. Fable's sheets use Cycles.
- **Removed from this file only:** the body, rig, socket, failed old head, hair guide curves and all actions. They
  remain untouched in the held source.
- **Reference.** The image datablock `APPROVED_REFERENCE (external, not packed)` points to
  `//../../../claude_simm/APPROVED_REFERENCE.png`, which is the approved reference in a full checkout that has Codex's
  branch (git blob `2c3e04d1`, file sha256 `d2af5084...`). It is NOT packed: the .blend holds no reference pixels, and
  nothing was uploaded anywhere. On a checkout without that file it simply shows as missing.

`simm_hair_starter_manifest.json` records, for every object, the vertex and face counts, modifiers, parent, bounds and a
geometry fingerprint. The fingerprint is a sha256 over the base-mesh vertex positions, rounded to 1 micrometre, and the
face vertex indices. Every protected fingerprint equals the held source's. A second build gave the same fingerprints.

## How to work in it

1. Copy the folder somewhere outside any live project or open source work, and open the COPY of
   `simm_hair_starter.blend`.
2. Open the reference beside the 3D view: Image Editor > browse > `APPROVED_REFERENCE`. If it shows as missing, use
   Image > Open on `art_source/handoff/claude_simm/APPROVED_REFERENCE.png`. Do not pack it into the file.
3. Select `SCULPT_HAIR_WORK` (the only selectable mesh) and edit it:
   - Sculpt mode: Grab, Snake Hook, Clay Strips, Crease, Smooth. Turn on symmetry only if wanted; the reference hair is
     asymmetric.
   - Edit mode with proportional editing.
   - Or remesh the work copy first (Object Data > Remesh), or delete it and build new hair in `10_WORK_HAIR`, named
     `SCULPT_HAIR_WORK`.
4. Look through the review cameras (Numpad 0 with CAM_REF_HEAD or CAM_ALT_HEAD as the active camera). Switch to the
   `CLAY_REVIEW` view layer to judge form without colour, and toggle `SCULPT_HAIR_HELD_CONTROL` to compare with the
   held hair.
5. To keep each pass reversible, save numbered copies (File > Save Copy) or duplicate the work object, hide the old
   one and rename it out of the way. The exporter takes exactly one object named `SCULPT_HAIR_WORK`.

## Check and export (guard v2.1, after Codex's reviews at `062b5e1` and `59e2d8b`)

`check_and_export.py` needs `guard_common.py` and `simm_hair_starter_guard_v2.json` in the same folder. Run it on an
edited COPY:

```
blender -b <your edited copy>.blend --python check_and_export.py
blender -b <your edited copy>.blend --python check_and_export.py -- <absolute new path>.glb
```

In the Blender GUI: Text Editor > Open `check_and_export.py`, set `OUT` near the top for an export, then Run Script.

**Frozen and checked in full.** These seven objects must stay exactly as recorded:
- SCULPT_HEAD, SCULPT_EYE_L, SCULPT_EYE_R, SCULPT_BROWS, SCULPT_LASHES;
- SCULPT_HEAD_ROOT;
- SCULPT_HAIR_HELD_CONTROL.

For each, the check compares:
- the base-mesh geometry fingerprint, and whether every vertex is finite;
- the local and world matrices (rounded to 1e-6);
- the parent and parent type;
- every modifier with ALL its editable settings (for the head's Subdivision Surface, 20 settings: levels 1, render
  levels 1, show flags, quality, UV smoothing, creases, limit surface and so on);
- the material slots and their links, and the per-face material indices;
- every UV layer's name and data fingerprint.

Moving the root also changes every child's world matrix, so a moved root is caught twice.

**Pending edits (v2.1).** Codex found that a script could move a protected object and run the check at once, before
Blender re-evaluated it: the cached matrices still held the old values and v2 passed. v2.1 closes this in two
independent ways:
- it updates the active view layer before reading any record;
- it rebuilds each frozen object's local and world matrices from the raw channels (location, rotation, scale, their
  deltas and the parent inverse), which change the moment they are edited, and compares them with the record
  (tolerance 2e-6).

The second needs frozen objects with no constraints, drivers or animation (the starter has none), so the check now also
refuses any of those on a frozen object. The v2 record is unchanged and was not regenerated.

**The work hair.** There must be exactly one `SCULPT_HAIR_WORK`. It may change freely, but must stay a non-empty mesh
parented to the root, with finite vertices and finite UVs.

**On any problem:**
- headless runs exit with code 1;
- in the GUI the script raises an error and Blender stays open;
- nothing is written: all checks run before the output path is used, and an existing output or `_check.json` is
  refused.

**The export.** SCULPT_HEAD_ROOT > SCULPT_HAIR (the work hair, renamed in the file): metres, Y up, modifiers applied, a
placeholder material, no rig, actions, cameras, lights or textures. A `_check.json` with the GLB's sha256 is written
next to it.

**The record.** `guard_record.py` wrote `simm_hair_starter_guard_v2.json` from the delivered starter without saving the
starter, which is unchanged (sha256 `ea99c9b0...`):
- a second run writes byte-identical JSON;
- it also cross-checks the seven frozen objects against held v012 (`head_candidate_v012.blend`). All seven are
  identical in geometry, matrices, full modifier settings, UVs and material assignments, ignoring only the `.001`
  suffix Blender adds when loading;
- the record does NOT cover the contents of material node trees or the packed images (only the assignments), nor the
  viewport visibility or lock states. Settings it does not serialize stay outside the guarantee: it is not a freeze of
  every resource in the file.

**Controls run here (headless Blender 3.5.1, factory startup).** Each case was run as check-only and as check+export.

| Case | Check exit | Export exit | GLB written |
|---|---|---|---|
| unchanged starter | 0 | 0 | yes |
| work hair vertex moved 10 mm (allowed) | 0 | 0 | yes |
| head vertex moved 1 mm | 1 | 1 | no |
| head object moved 1 mm (transform only) | 1 | 1 | no |
| head Subdivision levels 1 to 2 (setting only) | 1 | 1 | no |
| head Subdivision render levels 1 to 2 | 1 | 1 | no |
| head Subdivision viewport flag off | 1 | 1 | no |
| brow material swapped | 1 | 1 | no |
| left eye UV moved | 1 | 1 | no |
| held control moved 1 mm | 1 | 1 | no |
| root rotated 0.01 rad | 1 | 1 | no |
| work hair vertex NaN | 1 | 1 | no |
| work hair unparented | 1 | 1 | no |
| second work hair object | 1 | 1 | no |

**Immediate-edit controls (v2.1).** Each edit is made by script and the checker runs straight after, with no update
from the caller (`exec` in the same Blender session). Each case was run as check-only and as check+export.

| Case | Check exit | Export exit | GLB written |
|---|---|---|---|
| unchanged starter | 0 | 0 | yes |
| work hair vertex moved 10 mm (allowed) | 0 | 0 | yes |
| work hair object moved 10 mm (allowed) | 0 | 0 | yes |
| head location +1 mm, immediate (Codex's case) | 1 | 1 | no |
| root location +1 mm, immediate | 1 | 1 | no |
| held control location +1 mm, immediate | 1 | 1 | no |
| left eye rotation +0.01 rad, immediate | 1 | 1 | no |
| brows scale x 1.001, immediate | 1 | 1 | no |
| lashes delta location +1 mm, immediate | 1 | 1 | no |
| head parent-inverse +1 mm, immediate | 1 | 1 | no |
| held control disabled in viewport, then moved | 1 | 1 | no |
| constraint added to head (no transform change) | 1 | 1 | no |
| head location +1 mm, settled (caller updated) | 1 | 1 | no |
| head Subdivision levels 1 to 2 | 1 | 1 | no |

Which part catches what (check-only):

| Case | v2 (before) | v2.1 with update only | v2.1 with raw channels only | v2.1 |
|---|---|---|---|---|
| head location, immediate | 0 (false pass) | 1 | 1 | 1 |
| held control location, immediate | 0 (false pass) | 1 | 1 | 1 |
| held control disabled, then moved | 0 (false pass) | 0 (false pass) | 1 | 1 |

A view-layer update does not evaluate an object disabled in the viewport, so the raw-channel guard is the one that holds
in every case. The starter file was unchanged after all runs (`ea99c9b0...`).

The first manifest (`simm_hair_starter_manifest.json`, `starter_common.py`) stays as the build record. The v2 guard
replaces it for checking: v1 compared modifier types only, not their settings, and did not check transforms.

## Files

| File | sha256 |
|---|---|
| `simm_hair_starter.blend` | `ea99c9b06f939e97481749b32da27362cf9fd35eb93821bdca9ebfd36197762b` |
| `simm_hair_starter_manifest.json` | `2a6d14245c5e56b093ff364b22710ef57bd58fed560f650ef3981f725c22b6c6` |
| `build_starter.py` | `aa2886a084ccab962d8870448c8650248535d105e3091cc93fcc747cae1d9373` |
| `check_and_export.py` (guard v2.1) | `7db6b046f1b60980d9b11dd412b114f8275f1af73862cd942f3003db17943041` |
| `guard_common.py` | `7727a4d1a51b95ea04702b4a46775aa7e075aa786b820090d7a8c034d5c5441e` |
| `guard_record.py` | `80d9d5870ea2da31fda34e8d37fc94d62625f8c0451e397daa252267b8522e94` |
| `simm_hair_starter_guard_v2.json` (unchanged) | `329339cf237d21b89f0131137563d03691257b234051c535f246aaf994ccb41d` |
| `starter_common.py` | `01bd4c828420a2a54976a303e75db6c81cd2271731a484a6d37903c9473634de` |
| `starter_preview.png` | the starter through CAM_REF_HEAD and CAM_ALT_HEAD in clay (Blender, not native) |

Rebuild:
```
blender -b art_source/handoff/claude_simm/inbox/head_candidate_v012.blend --python art_source/handoff/claude_production/ART-005/interactive_hair_starter/build_starter.py -- <absolute new .blend path> [<absolute path to the reference png>]
```
The .blend bytes differ between builds; the fingerprints in the manifest do not.

## Known limits

- I could not open the 3D viewport here (headless cloud Blender 3.5.1), so viewport, sculpt-mode and Eevee behaviour
  in this file are untested. The file opens, checks, renders in Cycles and exports headless.
- The packed head textures keep their original absolute source paths as names. That is harmless, because they are
  packed.
- The work hair inherits v012's fused, UV-mapped topology, which is dense and uneven for sculpting. A remesh, or a
  fresh blockout in the same collection, may serve better.

## Next

Codex owns ART-021: checking that Windows Blender's viewport and sculpt tools work in an isolated copy, then, if they
do, a bounded hand-authoring trial on this starter. Fable does no sculpting and no export until that review.
