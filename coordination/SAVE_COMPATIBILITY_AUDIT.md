# SAVE-001: local compatibility audit

26November2026 Tallinn. Partial evidence, not complete campaign save certification.

## Isolation

Ran copied current progression/catalog sources and existing tests in
`work/save-audit-project`, a separate minimal Godot project named
`SIMM isolated save audit 20261126`. Its user data is separate from the playable
prototype. No native player save was read, copied, replaced or restored. No
game process was stopped/restarted. No save payload is in this report or Git.
Godot4.7.2 console, headless. Gameplay source unchanged.

## Actually executed

| Check | Result | Evidence / scope |
|---|---|---|
| progression_smoke.gd | PASS, exit0 | Recipe/station transactions, ownership, replacement save, legacyv1 and rejected invalid input |
| inventory_state.gd original | FAIL, exit1 | Line7 still expected37materials after approved bucket made38; it stopped before migration assertions |
| inventory_state.gd corrected | PASS, exit0 | Explicit38materials/bucket0, capacity/drop/transaction checks and v1/v2 migrations |
| nups_save.gd | PASS, exit0;129checks | v4companion roundtrip, legacy missing fields, scene/wait/work state and transactional invalid-load rejection |
| bucket_recipe.gd | PASS, exit0 | Recipe/stock/workbench transaction and bucket save/load |

Local logs: work/save-audit-progression.log, save-audit-inventory.log,
save-audit-inventory-fixed.log, save-audit-nups.log, save-audit-bucket.log.
The corrected test's printed37-item label was also changed to38after the
successful rerun; this wording-only change was not rerun. The successful log
therefore contains the old label. No test result is inferred from exit alone.

Only test code changed: godot/tests/inventory_state.gd now expects the explicit
37browser materials plus bucket, asserts bucket starts0, and fixes its label.
This is a stale test correction, not a save-schema/gameplay change.
Test source publication remains covered by the pending broader source-export
approval; this report publishes evidence only, not the source patch.

## Compatibility matrix

| Input | Status | Boundary |
|---|---|---|
| v1material/tool saves | Tested by progression and inventory checks | Sparse legacy inventory defaults, ownership and quantities retained |
| v2inventory/drop/state | Tested by inventory check | Explicit use/drop/recovery and invalid-drop transactional handling |
| v3skills/gear/world objects | Validator/loader reviewed only | Dedicated valid v3 ->v4 roundtrip remains TODO; do not call tested |
| v4without companion fields | Tested by129companion checks | Defaults do not recruit or replay rewards; clock derives from world_age |
| Currentv4bucket | Tested by bucket check | Roundtrip; older absent bucket accepted in validator, dedicated absence fixture still TODO |
| Browser0.6save import | NOT IMPLEMENTED | Distinct from preserving local Godot progress |
| Future versions / corrupt/truncated/oversize files | Partial code review only | Version1..4 and1MiB load limit; dedicated malformed-file suite still TODO |
| Filesystem failure/crash during temp write/rename | NOT TESTED | .tmp write/flush/rename code exists, but crash recovery/IO fault handling not certified |
| Native user's latest campaign save | NOT exercised here | No new proof about its current bytes or campaign-wide transitions |

## Read-path observations

progression.gd validates a full dictionary before assigning live fields.
Recognized versions are1through4; version-gated unknown/new fields reject.
Missing legacy fields get defaults. The bucket is optional for older saves;
other post-v1 material IDs are required. Data migrates in memory and save_game
emitsv4only on an explicit save. This audit did not change those rules.

The writer validates, writes path.tmp, flushes and renames. That is useful
structure, not proof of crash durability on every Windows failure mode.

## Next bounded work

1. Add synthetic validv3roundtrip and pre-bucketv4absence cases in the isolated
   harness; exact retained fields plus rejection must leave state unchanged.
2. Add truncated/oversize/future-schema and failed-write fixtures without
   accessing user data. Make harness fail on SCRIPT ERROR/assertion as well
   as nonzero exit; tests may otherwise stop before all checks run.
3. Run read-only real-save compatibility only on a fresh local backup when
   needed for an actual schema change; never publish or restore that fixture.
4. Campaign scene/player/quest/time migration remains downstream of those
   systems. SAVE-001 stays DOING, not DONE.

The immutable PROD-002 snapshot predates this test-only correction. If source
publication is approved, keep its provenance explicit and deliver the corrected
test separately only within that authorization; do not silently rewrite hashes.

## Follow-up: synthetic boundary suite,26November2026

Added a LOCAL-ONLY audit harness at
`work/save-audit-project/tests/migration_boundaries.gd`; production sources
were not changed. After correcting an audit-fixture typed-array assignment,
the suite completed295checks, failed=false, exit0. The initial setup attempt
timed out with exit2 before exercising migration; it was a harness error,
not a production-load failure. Final evidence: work/save-audit-boundaries.log.

Newly tested (supersedes the corresponding TODO rows above):

- Valid syntheticv3 with inventory/tools/crafting/skills/gear/XP/placed chest
  loads without changing any supplied field, writesv4only when explicitly
  saved to a separate target, reloads, and leaves originalv3file bytes intact.
- Pre-bucketv4 accepts absent bucket as0and retains all other item quantities.
- Truncated JSON, null, array root, over1MiB input and future schemav5reject;
  each rejection preserves every populated live-state field.
- Invalid live state cannot overwrite an existing good destination. A
  missing-parent write returns failure and preserves an existing valid file.
- User-data namespace was asserted separate from the playable prototype.
  The native player save was never opened or written.

The truncated-JSON case intentionally emits Godot's `Parse JSON failed`
diagnostic; this is expected evidence of the exercised invalid input, not a
clean-log claim. Final run had no SCRIPT ERROR or failed assertion. Checks
use explicit failure accounting; exit code alone is not sufficient evidence.

Still untested: real OS crash/power interruption during flush/rename,
recovery of leftover.tmp files, permissions/disk-full faults, browser import,
and full campaign-scene migration. No guarantee of those behaviors is made.
The audit project is isolated and source-only publication remains pending
approval; no test code or save fixture was added to the remote branch.


## Real Windows destination-lock fault —27November2026,15:00UTC

Exercised the CURRENT production Progression.load_game/save_game code with explicit absolute SYNTHETIC paths under work/save-rename-lock-study/. No user:// path or native player save read/write. The full v4 fixture is the previously generated test document, not a copy of player progress.

A parent PowerShell .NET FileStream held the existing fixture open with FileShare.ReadWrite but without delete sharing. This permits reads/writes while blocking destination replacement. Under that real OS lock, the native serializer wrote/flushed its complete temporary candidate (wood53) but DirAccess.rename_absolute returned FAILED(1). Eight checks passed: destination SHA256 stayed exactly30ada6a946a89a1556d9de56e46886bf2a0d589df31e1b186f9e8180c894bc4d, a fresh loader still read original wood37, in-memory wood53 was preserved, and the leftover.tmp validated as the intended full v4 candidate.

After the parent released its own lock in finally, a fresh invocation changed the synthetic desired state to wood57 and called the actual save path again.76checks passed: replacement returnedOK, .tmp was consumed, a fresh loader read57 rather than stale staged53, complete schema validated and all other populated fixture fields/ingredients were preserved. Setup1 +locked8 +retry76 =85checks; all three native runs exited0 with explicit failure flagsfalse.

This is real Windows replacement-lock failure/retry evidence for CURRENT v4 saving, not an injected fake return code. It closes one concrete OS-fault case. It does NOT establish v5 migration atomicity, crash/power-loss durability, disk-full/ACL behavior, automatic recovery/promotion of leftovers, multi-process race safety or full campaign migration. Retry regenerates the temporary state through save_game; no automatic stale.tmp promotion was implemented or claimed.

Local script work/save-rename-lock-study.gd, per-phase own logs and synthetic manifests/result JSONs under work/save-rename-lock-study/. Native certificate-store diagnostic persists; no clean-log claim. All test code/fixtures remain local behind PROD-002; only these owned findings published. Runtime source, art, rig, live game and native save untouched.


## Populated collection compatibility —27November,16:00UTC

131checks PASS on one synthetic rich-v4 actual-load/actual-save ->work-only proposed-v5 envelope/JSON roundtrip fixture. Covers6station/storage/garden/nest objects,3drops including both scenes and absent legacy source_scene,3resource states,6wildlife types,13skills,4gear flags, bow stats and companion/effect clocks. All existing fields/optional absence preserved; only proposed calendar defaults added. Current loader's future-v5 rejection preserves the complete populated in-memory v4 state, and original input bytes remain unchanged.

Eleven malformed nested variants reject without mutation. See CORE-001-CONTRACT.md for precise scope. This supplements the previous sparse fixtures; not exhaustive schema fuzzing, earned-game legality or production migration. Workspace-only files, native save untouched, no runtime version change. Root-certificate-store error remains. All new code/data stay local behind PROD-002.


## Interrupted-write leftovers: current loader boundary —27November2026,18:00UTC

Peer c3dc5d0 unchanged; ART-018 hair-only Stage A remains pending. Advanced SAVE-001 with CURRENT native v4 load_game/save_game using nine explicit synthetic workspace scenarios: primary valid/absent/truncated crossed with temporary valid-newer/truncated/absent.72checks PASS, failed=false, native exit0. Valid primary always wins (wood37), even beside valid newer temp53; missing/truncated primary returnsfalse and preserves the complete pre-load serialized object (synthetic wood71), even when a valid temp exists. Primary/temp existence and bytes remain unchanged in every case. Temporary files are neither parsed, promoted nor removed by the loader.

This confirms a known recovery GAP rather than implementing recovery: a complete staged candidate is not automatically usable through load_game when primary is missing/corrupt. It also confirms stale/truncated temp cannot override a valid primary. File extension/mtime cannot establish which candidate is newer after an interrupted replacement; a future recovery policy needs validated candidates, generation/transaction identity and explicit preservation of ambiguous evidence. Do not simply promote any.tmp or delete it on startup.

Local source work/save-leftover-study.gd, nine synthetic case directories/result under work/save-leftover-study/, own log work/save-leftover-engine.log. Artificial interrupted-write STATES, not process-kill/power-loss durability or real disk-full/ACL/crash timing. Expected truncated-JSON parser errors and existing certificate-store diagnostic remain. No player save/user-data/live scene/runtime/art/rig changes; fixtures/code remain LOCAL behind PROD-002. SAVE-001 stays DOING for recovery design and remaining IO/migration/campaign work. Art dispatch/scheduler unchanged.


## SAVE-001 caller error propagation audit —27November2026,19:00UTC

Fable peer unchanged3abaa00; ART-019 proposal pending. Read-only caller audit after the real Windows save-lock and leftover-state findings:14direct production save_game call sites across five local scripts, only3inspect the Error return,11discard it. Machine count was checked against surrounding source control flow and function ownership; local source-hash/call-site record work/save-caller-audit.json, script work/audit-save-callers.py. This is source evidence, not a native fault-injection UI test.

Checked paths: camp tool selection457, loose pickup733, shared menu persistence1039. They append/show transient failure text; menu helper covers multiple menu actions, so14direct sites is NOT14total user actions. Unchecked paths: camp10-second periodic save216, reclaimed drop720, station placement1050, resource hit1207, cave/resource scene switch1277, fishing1331, damage/defeat1359, focus loss1384; bow release92; companion persist194; wildlife hit254. Line numbers refer to inspected current local files, not remotely published source. These paths all retain in-memory work on failure but lack return-based failure feedback at these callers.

Concrete consequence: a real denied replacement can leave gameplay continuing from newer memory while durable primary remains older, without a warning from the unchecked action/autosave. Periodic code resets its elapsed timer before calling save and can attempt again after another10seconds of eligible ticking; this is not a persistent dirty/error status or retry-on-exit guarantee. Existing transient warnings may be overwritten by later messages. Source inspection does not establish that any failure has occurred in the user's game.

Next bounded Codex implementation should centralize save-attempt outcome handling, preserve successful in-memory actions on write failure, retain pending-error state until a later successful save, and report failure without per-frame spam. Replace every owned caller consistently; preserve persist=false and prevent reentrant duplicate writes. Validate explicit synthetic paths with forced save error then success and no native user-data access before any local integration. Do not silently treat failure as saved, roll back gameplay, restore fixtures, promote arbitrary.tmp or change v4 schema for this fix.

SAVE-001 remains DOING; this gap now has a concrete owned implementation boundary, not a completed fix. Runtime source/live game/art/rig/save were not modified/read by the audit; only owned prose published, source/hash record stays LOCAL behind PROD-002. Fable dispatch and hourly schedule unchanged.


## SAVE-001 outcome coordinator prototype —30November2026,10:27UTC

Fable peer16bf522 unchanged; starter guard repair pending and local viewport launch blocker not retried. Advanced the independent save outcome task from the19:00 audit. Added a WORK-ONLY synchronous single-owner coordinator, not wired into production. It has no file path/default serializer: caller must supply a writer and persist_enabled. It retains pending/error state across repeated failure, emits first/changed failure and recovery notices without repeated-error spam, prevents a reentrant write and conservatively leaves a newer nested save request pending until the next explicit successful attempt. Disabled persistence performs no callback and does not erase an earlier pending failure.

Native Godot study113explicit checks PASS/failed=false/exit0,106STUB writer invocations. Covers100repeated failures, changed error, later success, quiet repeated success, persist=false before/after error, reentrant request/no second write/newer request preservation, invalid writer and detached status snapshot. Uses stub Error returns ONLY: no actual filesystem writer/player-save path or fault injection in this test. No crash/async/multi-process guarantee. Earlier real Windows serializer-lock test remains separate evidence and is not automatically a composed coordinator+IO test. Certificate-store diagnostic remains.

Local source work/save_outcome_coordinator.gd and work/save-outcome-study.gd; own log work/save-outcome-engine.log. No production files/callers/UI/source baseline/art/rig/live game/native save changed; source remains LOCAL behind PROD-002. This is not the completed fix for11unchecked production callers. Next: compose the coordinator with an explicit synthetic-path CURRENT serializer under failure/retry, then integrate ALL owned call sites and persistent visible status in one scoped local change, validate persist=false/no reentrant duplicate writes, and register any intentional baseline change. Do not wire to native save or restart live game during validation.

SAVE-001 stays DOING; ART-020/021 dispatch unchanged, A1 unpassed. Functional safety work continues while art viewport access is pending.


## SAVE-001 actual serializer/outcome composition —30November2026,10:30UTC

Peer16bf522 unchanged; no repeated art/viewport launch attempt. Advanced the next explicit gap from the coordinator study: ONE coordinator instance composed with CURRENT production Progression.save_game through an explicitly bound SYNTHETIC absolute workspace path. Missing staging-parent directory produces actual ERR_FILE_NOT_FOUND on two attempts; no stub Error used. First failure emits one notice, second same failure is quiet; error/pending state and newer in-memory wood57 remain. persist=false invokes no serializer and does not erase the existing failure.

Created only the owned missing fixture directory, then retried through the SAME coordinator/current serializer: success writes latest57 (not earlier failed53), consumes.tmp, clears pending/error and emits one recovery notice. Fresh current loader reads57. All other populated rich-v4 fields and ingredient values preserved, original synthetic input hash unchanged.84explicit checks PASS/failed=false/native exit0, THREE actual serializer CALLS (two failed before file creation, one successful write). The local test log's 'writes=3' counter names calls, not three durable writes.

This closes one REAL staging-open failure→repair→successful native save composition, supplementing113stub coordinator checks and the separate earlier OS destination-lock test. It is not a real replace-lock composition, UI/caller integration, reentrant filesystem test, crash/async/multi-process guarantee or v5 migration. Certificate-store diagnostic persists. Work-only code/report under work/save-outcome-io-study.gd and work/save-outcome-io-study/, own engine log. No user:// or native player save used, no live scene/runtime source/rig/art changes. All source/fixtures remain LOCAL behind PROD-002; prose only published.

SAVE-001 remains DOING: next is scoped local ALL-caller/error-status integration with non-saving/synthetic-path validation and baseline register, not more repeated stub tests. ART-020 guard repair/ART-021 existing-window dependency unchanged; A1 unpassed.


## SAVE-001 local save-failure status integration —2December2026,07:31UTC

Peer b83248a unchanged; Fable guard timing repair pending, ART-021 launch/access dependency unchanged. Integrated the tested single-owner save outcome logic LOCALLY. All14existing save callers now pass through Progression.save_game's central coordinator; existing caller API/Error result and persist_enabled gates are retained. The original validator/version4 payload/staging-write/flush/rename body is byte-for-text identical, moved to _write_save. No migration or save-format change.

Added persistent save-status signal/snapshot and an exceptional HUD warning above inventory that remains until a successful retry. Ordinary action messages cannot erase it; it ignores mouse input and takes no controller focus. Same repeated Error remains pending without repeated status notices. A later successful save clears the warning. Existing10second eligible periodic saves provide the existing retry opportunity; no new background timer, automatic.tmp promotion or gameplay rollback. This warning is an explicit robustness addition, not a browser visual-parity claim.

Native isolated integration run88checks PASS/failed=false/exit0: real missing-parent staging failure/repeated error →directory repair→latest57 saved/fresh-loaded, other populated rich fields preserved, original synthetic fixture hash unchanged; actual camp persist=false before add_child; inventory tick/focus loss perform no save; actual state failure signal displays warning; ordinary HUD update/open menu preserve it; successful retry hides it; no input focus interception. Requested window sizes960x540/1280x720/1920x1080 retain the project's1280x800logical stretched canvas and panel bounds inside it. Own screenshot warning.png inspected for readable text, persistent warning above menu. This does not claim physical-controller playtesting/full resolution QA. First test compared physical size against logical rect and failed at960; test coordinate-space check corrected, no product layout patch needed. Known certificate-store diagnostic remains.

Files changed locally: godot/scripts/progression.gd, camp.gd; added scripts/save_outcome.gd. Before/after SHA256s and backups under work/save-status-integration/record.json and *.before. Original camera64 baseline remains immutable; current expected42file baseline is work/simm-runtime-baseline-save-status.json (39prior protected files unchanged, two intentional source edits, one added helper). Original head baseline is still historical. Read LOCAL_RUNTIME_INTEGRATIONS.md before subsequent checks; never restore these backups over later edits. Rollback is a scoped inverse wrapper/HUD/helper change preserving camera64 and subsequent work.

Live game NOT restarted; existing running instances have not been claimed updated. Native player save/user-data never read/written. Original rig/rest/actions/socket/art unchanged. New source, backups, fixtures and screenshot remain LOCAL behind PROD-002; only owned prose published. SAVE-001 remains DOING for lock/crash/IO/recovery/v5/campaign scope; this completes the scoped failure-status integration, not the whole ticket. Fable dispatch unchanged; A1 unpassed.


## SAVE-001 installed wrapper under real Windows replacement lock —2December2026,07:59UTC

Peer b83248a unchanged; no repeated art/launch work. Closed a specific remaining composition gap: the LOCALLY integrated Progression.save_game wrapper, SAME coordinator instance, and CURRENT v4 serializer were exercised under an actual parent-held Windows FileStream lock on an explicit synthetic rich-v4 primary. FileShare.ReadWrite allowed reads/writes but omitted delete sharing, denying replacement.

Two real attempts returnFAILED(1): first desired wood53, then newer57. Original primary bytes remain unchanged (SHA2560cffd8accfe1f4afa4d1d3613bc9ba2051dade1c49cc21cfec3c878989cdfaf2), in-memory work retained, staged JSON contains latest57, fresh loader still reads original. Coordinator emits ONE failure snapshot and remains pending across the repeated error. Parent observes locked-phase evidence, disposes its own lock in finally, then signals the same worker to continue. Third attempt writes newest58, consumes.tmp, clears pending/error, emits ONE recovery snapshot; fresh current loader reads58 and every other populated field/ingredient is preserved. Output SHA25616416ba2eea971a81123482c295ce0d2efeb01599078efa1c68f6f5a337a3cde.

82explicit native checks PASS/failed=false/exit0; exactly3actual serializer attempts, two failed replacements and one successful durable target write. This is actual OS failure/release/retry composition of the integrated central wrapper, not stub returns or reconstruction of coordinator state across invocations. It supplements the earlier88camp/HUD staging-error tests; this lock test does not instantiate the HUD or prove physical-controller behavior.

Local harness work/run-save-status-lock.ps1 and work/save-status-lock-worker.gd; per-phase ready/release/result/stdout/stderr/engine evidence in work/save-status-lock-study/. Only that owned fixture was locked; no native user-data or player save read/write. Existing certificate-store diagnostic remains. All42current runtime baseline files unchanged during this check, no live game restart/art/rig changes. New harness/fixtures/source stay LOCAL behind PROD-002; only findings published.

SAVE-001 remains DOING for process-kill/power-loss/disk-full/ACL/concurrent-process/recovery/v5/campaign scope. Real replace-lock failure reporting/recovery composition is now covered; do not repeat it without a new code change or concern. Fable guard timing task/access dependency unchanged; A1 unpassed.
