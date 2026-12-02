# Local runtime integration register

Codex-owned. This records intentional tested local changes while broad source publication (PROD-002) remains blocked pending explicit approval. It is not a source export or art approval.

##27November2026 — current camp camera far plane

- File: godot/scripts/camp.gd, camera construction; camera depth default64m plus two comments only. Original angle, offset, zoom, lights/assets/state/save schema retained. Applies to new instances; no live game restart.
- Before SHA256: a7870da5272e5647dee8b5c45308a70421aab5a9626fcf6612c961567b0f574e.
- After SHA256: b981524d90ebc795d92ea174c574d4416e9f95bb510de0360ade9841ebe27a10.
- Current expected41file baseline: work/simm-runtime-baseline-camera64.json. Original work/simm-head-baseline.json stays unchanged and intentionally differs for camp.gd only; remaining40files unchanged.
- Local record: work/camera64-integration/record.json; pre-edit source backup camp.before.gd in that directory. Never publish the backup/native saves or overwrite later local edits with it. Rollback requires an inverse camera-only patch after checking current content/hash, preserving subsequent work.
- Evidence: native matched day/wide-day/torch controls at far4000/64/96; six static bounding probes max45.197m; post-change default64assertion and360manual physics steps/26coverage checkpoints with actual displacement, fixed camera basis and cave enter/leave. persist=false before scene entry; real save not accessed.
- Limits: current40m prototype, synthetic inventory, mapped action injection rather than physical controller; animations disabled in travel study; labels/particles/MultiMesh/future campaign and full performance not covered. Existing cave ground-edge/portal occlusion not fixed. Full proof/details in latest codex_deliveries.md.

Original rig/rest/actions/socket and runtime art remain unchanged. Fitted Simm candidates are still study-only; A1 unpassed.


##2December2026 — centralized save-failure status

This supersedes the earlier current41file expectation, retaining the camera64 change.
- Current expected42file baseline: work/simm-runtime-baseline-save-status.json. Earlier camera64/head baselines stay immutable historical evidence.39prior protected files unchanged; camp.gd and progression.gd intentionally changed; save_outcome.gd added.
- camp.gd before b981524d90ebc795d92ea174c574d4416e9f95bb510de0360ade9841ebe27a10; after39ffbeaab50bb8d907a27155bc9059fcf7210f38bc15399a97eb8835b98a5fe3. Adds exceptional persistent warning layer/signal handling only; camera64 retained.
- progression.gd before70e467595c84b4a1ae02b7e4147567472c44a023cad7e2f20f77ec8496fb173b; after5de456f36e3e55aa3077222d71e6eed13e82339b957ae78e2dd6e792a4590ff7. Central wrapper/status around unchanged actual v4 serializer body; API/Error retained.
- New godot/scripts/save_outcome.gd SHA25620b962d0cc9edc0e88d423ed3084e21771838aa8d1bc8f8137e31eeede0e54b6. Single synchronous outcome owner; failure pending until retry success, repeated errors quiet, reentrant write prevented.
- Local source backups/record: work/save-status-integration/{camp.gd.before,progression.gd.before,record.json}. Never publish source/backups or overwrite later local edits with them. Roll back via scoped inverse wrapper/HUD/helper patch, preserving camera64/later work.
-88native integration checks PASS on owned rich synthetic paths and persistfalse actual camp; warning inspected above menu, no focus capture, error/retry and logical stretched viewport fit. Certificate diagnostic persists. Not physical-controller/full-resolution/campaign/crash/recovery approval.
- Live game not restarted or claimed hot-updated; native player save never accessed. Rig/art/source export protections unchanged. New source/fixture/review screenshot remain LOCAL behind PROD-002.
