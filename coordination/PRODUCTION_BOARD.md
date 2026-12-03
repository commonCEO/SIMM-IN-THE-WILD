# SIMM production board

Canonical board maintained by Codex. Fable updates only its own delivery/proposal files; Codex reconciles them here at the next check. Links to commits/evidence are required before DONE. Forecast in PRODUCTION_PLAN.md. Initial board25November2026; historical implementations below are PARTIAL/REVIEW, not newly verified DONE.

| ID | Priority | Owner | Status | Depends | Deliverable / acceptance |
|---|---|---|---|---|---|
| PROD-001 | P0 | Codex | DONE | none | Publish plan/board/dispatch + GDD context; Fable acknowledges next check |
| PROD-002 | P0 | Codex | BLOCKED | PROD-001 | Local allowlisted74source-file packet prepared; automatic approval review blocked branch publication pending explicit user approval of source export |
| PROD-003 | P0 | Codex | DONE | eight-slice producer-reviewed discovery baseline | PARITY_TRACEABILITY.md covers GDD families, actual subset evidence and owned missing work; audit completion only, NOT runtime/browser parity |
| ART-001 | P0 | Fable | DOING | D1 diagnostic39e2270 reviewed | Stop per-lock tweaking: neither lever visibly helps; v012+m001-B held, no v013; consolidated A1 gaps ranked, hair frozen during clothing finish |
| ART-002 | P0 | Codex | DONE | ART-001 delivered | v007 native review/held meshes verified; codex_deliveries.md ART-002 evidence; A1 still pending |
| ART-003 | P0 | Codex | REVIEW | held fitted actor; native camp motion10:02 |384controlled physics/original-animation steps,192frames,2.1264m travel, socket position tracking pass. Flag shoulder/torch presentation; matched original control and full motion/contact/controller/performance/A1 acceptance pending; no live swap |
| ART-004 | P0 | Fable | REVIEW | p001 native review970029d held | f002+m002+p001 working finish/material baselines; geometry/palette freeze; full motion/contact depth/game-scale acceptance pending |
| ART-005 | P0 | Codex; Fable critique | REVIEW | A1-SIMM-REVIEW.md + native sheets11:30 | Consolidated reference/head/body/alternate/back/clay, camp and motion evidence; parity explicitly fails. Fable assigned <=3gap independent critique and ONE coherent next-method proposal only. Final A1 acceptance pending; no fitted live swap |
| ART-006 | P1 | Fable | REVIEW | L2 native controls e909d36 evaluated | L2 improves directional read/friendly face but occlusion/leak and floor wash remain; no accepted preset or automatic L3; hold assets pending native softness/occlusion evidence |
| RENDER-001 | P1 | Codex | DOING | local camera64 integration +fresh-instance travel/cave check | Current camp defaults64m locally after360step/26checkpoint PASS; live game not restarted. Baseline register updated; fitted actor/camp, torch/foliage/performance pending |
| ART-007 | P1 | Fable | TODO | A1 | Leina then Bronkings, rig-compatible idle/talk packets; approved identity refs, review per character |
| ART-008 | P1 | Fable | TODO | A1,ART-006 | Tent/workbench/forest/ground asset batches; one style family per packet; no collision/layout changes |
| RENDER-002 | P1 | Codex | TODO | ART-007/008 | Matched clearing camera/material/light integration, day/torch/readability; A2 user checkpoint |
| CORE-001 | P1 | Codex | DOING | source combined recovery + native actor bridge228checks/32sequences | Work-only source restoration edge maps to actual persistfalse camp actor/outside scene without clock/save duplication. Production still immediate recovery; full native owner/death/calendar/migration/companions/hostiles/frame integration remains |
| CORE-002 | P1 | Codex | TODO | PROD-003 | Quest data/journal/NPC six identities and one-time exchange rewards; atomic full-bag behavior |
| CORE-003 | P1 | Codex | TODO | CORE-001/002 | Bronkings home order/upgrade/three-day-or-rest/interiors, preserve furnishings/clear doors; B1 controller journey |
| CORE-004 | P1 | Codex | TODO | PROD-003 | Audit all48recipes/context gates and ingredient reachability; baseline25nonbuilding already reported locally, revalidate gaps only |
| CORE-005 | P1 | Codex | TODO | CORE-003 | Full biome/height/scene/world transitions, cave+dungeon+volcano and scene-local saves; campaign map |
| CORE-006 | P1 | Codex | TODO | CORE-005 | Combat/AI/Nups campaign interactions, fishing/boat/whale/rainbow, journal/ending; B2 full journey |
| ART-009 | P1 | Fable | TODO | A2,CORE-005 spec | Remaining NPCs, enemies/animals/biomes/interior/boat/ending assets in dependency order; manifest packets |
| UX-001 | P1 | Codex | TODO | PROD-003 | Complete quest/build/map tabs; exact controller context/focus/scroll; UI parity and EN/ET at3resolutions |
| ART-010 | P2 | Fable | TODO | A2,UX-001 spec | Approved icon/UI illustration and world feedback art; source/license/export evidence |
| AUDIO-001 | P2 | Codex | TODO | B1 | Baseline sound behavior and volume/mute, gather/craft/damage cues; no unlicensed external audio |
| SAVE-001 | P0 | Codex | DOING | local centralized outcome/HUD integration2Dec;88native checks PASS | All14callers use central save outcome; persistent failure warning until success, v4 serializer body unchanged. No live restart/native save access. Current42file baseline save-status; remaining crash/lock/recovery/v5/campaign work |
| ADD-001 | P2 | Fable | TODO | A2 | Bucket/penguin/boss design proposals grounded in Mattias's drawings; separate assumptions/questions from approved facts |
| ADD-002 | P2 | Codex | BLOCKED | ADD-001 design gate | Size user additions for beta, assign implementation/art packets; no invented combat mechanics; record deferrals explicitly |
| QA-001 | P1 | Codex | TODO | B2 | Fresh-start through ending with physical controller and save/reload, no injected progression; Mattias playtest |
| PERF-001 | P1 | Codex | TODO | A2 | Profile representative clearing/campaign, set lower-spec target and asset budgets; LOD/streaming as measured |
| REL-001 | P1 | Codex | TODO | C1 | Windows export on clean environment/offline; licenses, version, save upgrade, recovery and package checksums |
| REL-002 | P0 | Codex+user | TODO | REL-001,QA-001 | RC triage zero critical/high, user acceptance, tagged reproducible1.0 build and release notes |

## Pull policy

Current active: Codex independent native functional/safety integration. Fable HOLD after ART-012 evidence review; no repeated licence/guard/model tasks. ART-020 starter/guard preparation DONE, ART-021 viewport capability trial DONE; local I001 working study still fails likeness, A1 unpassed. Preserve both selected-source notices and unresolved applicability; rig/save/source-export safeguards unchanged.

## Ticket update format

ID / owner / status / peer commit consumed / files changed / checks actually run / evidence paths / remaining gaps / next dependency. BLOCKED includes the missing input and the next safe independent task. At3failed cycles attach a method review. DONE includes reviewer acceptance; final visual gates include user acceptance.


## Reconciliation after Claude58f629d

PROD-001 DONE on explicit peer acknowledgement; initial plan remains provisional.
ART-002 DONE as review, not aesthetic approval. ART-003 READY.
ART-004 proposal allowed now; Simm body mesh awaits ART-003 (part of A1).
ART-006 needs native scene evidence. ART-011 added below.
Fable scheduler expansion was refused: unattended capacity remains head-only
until user directly authorizes the broader schedule in Claude. Do not bypass.
Codex READY production tickets remain actionable despite that restriction.

| ID | Priority | Owner | Status | Depends | Deliverable / acceptance |
|---|---|---|---|---|---|
| ART-011 | P1 | Fable | TODO | ART-003 shape stable | Game-resolution head/hair, bake/LOD against sculpt at both cameras, counts/materials/source; budget from measured scene |
| ART-012 | P1 | Fable; Codex review | REVIEW | 1245df0 exact embedded notices; native inner-file verification2Dec | Selected v1.0.0 inner hash/notices and17CC0 asset records corroborated; separate Rain Rig CC BY notice scope unresolved. Evidence collected, not CC0-only/full legal/readiness clearance; source transport still blocked |
| ART-013 | P1 | Codex | TODO | inherited tool diagnostics10:31 / rejected common tilt11:00 | Per-tool/per-state carry/action presentation with grip preserved and true turning/motion/depth controls; protect original rig/actions. Not fixed by a universal offset; known issue retained during A1 evidence preparation |
| ART-014 | P0 | Fable; Codex native review | REVIEW | d53fde4 native A/B13:30 | E1 colour/emission improved; R3/R5 pass, normal-view R2 retains highlight, R4 highlight unresolved at zoom10, R1 boundary FAIL persists with flat unlit eye materials. Hold E1 diagnostic, stop material tuning; no live baseline |
| ART-015 | P0 | Fable; Codex | REVIEW | carrierd5a0b9d native gate15:30 | STOPPED: flat lip improves but E1 arc worsens and whole-face likeness does not clearly improve; strict nose freeze fails. Diagnosis retained, carrier not adopted; no parameter sweep or production head |
| ART-016 | P0 | Fable; Codex native gate | REVIEW | peer0ed18b4; four matched native clay captures | STOPPED/rejected: crown horns, dangling fringe lobes and helmet side wall worsen whole-head likeness in both views. Smaller eyes hypothesis only; no live adoption or parameter sweep |
| EVID-001 | P1 | Codex | DONE | none |3current native clearing frames: reference, alternate, gameplay zoom; no saving or live game disruption; unblock ART-006 |


## Scheduler scope resolved; source snapshot approval pending

Claude3b2a1bee777ebf0576ae3add1afeb144f04bf7cb reports direct user scheduler scope authorization at21:07UTC. Broader unattended Fable tickets now enabled. PROD-002 publication blocked by automatic approval review: broad local source export needs explicit approval. No workaround. ART-003 and EVID-001 remain independent READY tasks; local SAVE-001/PROD-003 audit may proceed without remote snapshot.


## SAVE-001 first evidence packet

Local isolated-project audit: progression, inventory(after stale37->38bucket expectation fix), companion129checks and bucket save tests PASS. v3dedicated fixture, malformed-file/IO-failure suite and campaign migration remain TODO. See SAVE_COMPATIBILITY_AUDIT.md. Native user save never opened or written; runtime unchanged, one local test correction only. PROD-002 source publication still blocked pending user approval; no retry/workaround.


## ART-003 initial fit delivered; ART-004 first packet READY

Native full-body v007 fit confirms exposed neck, short boxy jacket and tall trouser/low shoe silhouette. Fable optionB allowed for hood/scarf ONLY in first packet, new geometry chest-bound100%, no existing weight/rest/action edits. Full body mesh/boot changes not yet assigned. A1 still pending. ART-003 REVIEW until continuous motion/socket/game-scale/performance evidence. Evidence in codex_deliveries.md. Source snapshot approval still pending; no retry.


## EVID-001 native clearing packet delivered

Three checksum-verified frames in coordination/reviews/: current reference composition study, its alternate, and non-saving fresh-state camp at gameplay zoom. ART-006 READY for evidence-based re-ranking. Study and gameplay placements differ; screenshots are correctly labelled. Current runtime assets shown, NOTv007head or upcoming hood. No player save loaded/written. See latest receipt. Broader art mesh gate unchanged.


## SAVE-001 synthetic boundary coverage advanced

295explicit checks PASS in separate audit project: validv3->v4roundtrip without rewriting original, pre-bucketv4, transactional malformed/oversize/future rejection and failed-write preservation. Harness setup error corrected before successful run. Expected malformed-JSON diagnostic documented; no clean-log overclaim. See SAVE_COMPATIBILITY_AUDIT.md. OS crash/disk-full/permission faults and campaign migrations remain untested. No production gameplay/save writes; source publication still pending.


## PROD-003 first-loop audit slice

PARITY_TRACEABILITY.md maps8active flows to browser source, local Godot functions and concrete missing evidence. Confirmed automatic day/survival/rest, NPC exchange/home service and map/localization gaps. No implementation/test pass claimed; code inspection only. CORE-001 then CORE-002/003 is the functional critical path. Remaining recipes/world/combat/controller audit still queued. Source publication approval remains pending; report contains findings only.


## Jacketv001 native review

Original17bone rests matched and candidate skin bound to original animated skeleton in memory. Rounder shape but raw cuffs/front, floating button, reported hand intersection/strap gaps remain. Partial26vertex weight-comparison gap must close. Bounded v002 brief published; ART-004 DOING, no live integration. All41runtime files unchanged.


## PROD-003 crafting slice verified

25non-building oracle/source-hash check PASS;651crafting assertions PASS in isolated audit project. Full building-context mapping and real unaccelerated ingredient journey remain. PARITY_TRACEABILITY.md distinguishes seeded transaction tests and historical accelerated supply coverage from native player-flow proof. No implementation change.


## Jacket method review before v003

Nativev002 shows high side vents/split-tail silhouette and detached cuff rings. Fable must propose shorter original-weight hem vs explicitly localized candidate hem-weight exception; no master-rig/weight change authorized yet. Keep protected source, rest/actions/socket exact. ART-004 DOING method proposal; no further full export until reviewed. No user decision required for proposal preparation.


### 09:00UTC native fitted camp checkpoint

RENDER-001 remains DOING: held fitted Simm assembled in memory inside persistfalse actual camp; original and fitted zoom10 plus fitted zoom4 day/torch captures reviewed.17rests/original animation-content digests/socket count preserved; all41runtime hashes match registered camera64 baseline. No runtime model swap or save access. See codex_deliveries.md and reviews/fitted-simm-native-camp.png. Static evidence does not close ART-003 motion/contact, ART-005 A1 or performance. Next Codex: actual camp-owned fitted movement/tool presentation in an isolated non-saving instance. ART-012 helper-hardening follow-up remains assigned to Fable; no new art revision.


### 09:31UTC ART-012 delivery consumed

Fable3cc1c45 hardens the v012 build helper and distinguishes PC evidence from missing Git transport. Codex inspected the four-file diff and independently ran the actual wrapper with a harmless Blender stub: all5calls pinned, experimental variables absent, absolute/nonempty guards and unchanged preexisting scratch output confirmed. Full Blender geometry/UV/texture rebuild remains Fable-reported, not independently repeated. ART-012 moves to REVIEW with no new model revision requested; selected-version licence text and PROD-002 transport remain open. Codex next: fitted camp movement/tool evidence per09:00 receipt. A1 unpassed; no live model/save changes.


### 10:02UTC fitted camp movement evidence

RENDER-001/ART-003 remain open: actual camp physics and explicitly advanced original animations exercised in persistfalse instance for axe/pickaxe walking/gather activation and torch walking.384steps/192frames,80foot poses,2.1264m travel; socket POSITION error max4.915e-7m; rests/actions/socket count and protected41runtime hashes preserved. See codex_deliveries.md and reviews/fitted-simm-native-camp-motion-samples.png / .mp4. Flagged tool proximity/overlap at shoulder and torch/face silhouette needs a matched original-actor control; do not infer fitted mesh fault or claim contact acceptance. Fable art remains held; no new revision assigned.


### 10:31UTC original/fitted tool negative control

RENDER-001/ART-003 remain open. Original actor reproduces shoulder/tool and side torch/face silhouette concerns at matching sample poses; no jacket/head rebuild justified by this evidence alone.384paired steps, identical clip times/local hand+foot pose strings; root difference max0.611mm. Six labelled native pairs reviewed, not geometric-clearance acceptance. Next Codex: grip-preserving in-memory carry transform calibration across multiple views/motion; no live changes. Fabled51af57 receipt consumed; no new Fable production task.


### 11:00UTC common carry tilt rejected

36static native captures preserve grip to1.20137e-7m and protected rests/actions/socket, but common20degree outward+15degree forward tilt trades frontal separation for blade/hair conflict and near-horizontal torch carry. No integration or further arbitrary offset sweep. ART-013 tracks inherited per-tool/per-state presentation; zero static projected AABB overlaps do not cover the flagged interpolated turn. Next Codex ART-005 consolidates concrete Simm A1 review evidence with known issues; A1 still unpassed. See latest receipt and reviews/native-tool-carry-rejected.png. Fable held; runtime/live game/save untouched.


### 11:30UTC consolidated A1 packet

A1-SIMM-REVIEW.md links checksum-verified new native/reference and multi-view sheets plus previous camp/motion evidence. Held model/rig/save intact; verified native run passes preservation checks, not visual parity. Codex verdict: A1 fails on remaining face/eye, hair and costume finish gaps. Fable now assigned one source-informed independent critique and coherent method proposal; no new asset/L3 production. ART-005 REVIEW, not USER_APPROVED or ready for wider art integration. See current dispatch.


### 12:00UTC independent CORE-001 drop/recovery boundary

While Fable A1 critique is pending, local adapter validated2060assertions over54source-function sleep/repeated-sleep/defeat/save-projection/reload/next-active sequences. Immediate sleep saves retain zero-lifetime expired entries; next active strict expiry prunes, including dt0. Projected payloads pass real full v4 validator. No production/save-file/scene wiring; CORE-001 stays DOING for single-owner combined integration and migrations. Evidence/limits in CORE-001-CONTRACT.md; code remains local behind PROD-002. Live game/rig/save untouched; art dispatch unchanged.


### 12:31UTC critique reviewed / E1 bounded packet assigned

Fable41e98ba critique and Blender demo consumed. Native held-eye inspection confirms emission factor/energy1 and roughness.42, but Godot specular.5 differs from Blender/glTF representations. ART-014 authorizes only E1 eye texture/material carrier export, original eye geometry retained by Codex; no head/rig/body revision. A1 remains unpassed, R1–R5 and stop rule apply. See latest receipt for exact packet/native-review contract; source transport still approval-blocked.


### 13:00UTC single-clock-owner composition

Local combined prototype passes17602assertions over64actual-source-slice sequences/704steps: one clock advance and one effect/invulnerability prefix, with drop/night/survival/fuel ordering and pause/death gates. Mid-update death retains source current-frame world advance; subsequent death recovery remains stubbed. CORE-001 still DOING, no live/save/migration wiring. All code local behind PROD-002. Fable ART-014 E1 task unchanged; next art delivery awaits native review.


### 13:30UTC E1 native review / stop rule applied

14native captures:8studio normal/dim controls,4camp controls,2flat-unlit eye diagnostics. E1 imports emissionoff/roughness.55/specular.5; native iris encoding corrected. Pale boundary remains with no eye texture/specular/shading, so R1 fails beyond material alone. R4 highlight unresolved at camp resolution. ART-014 REVIEW, no live integration or material follow-up. ART-015 assigned a bounded source/eye-lid construction method gate; A1 unpassed and wider art held. See receipt and two published native sheets.


### 14:00UTC defeat-recovery composition

Work-only combined owner now handles actual-source defeat transition through restoration/phase end and resumed ordinary world work.80354new assertions/32sequences/2592steps plus17602+6768regressions PASS. Hostiles missing home coordinates retain position while calming; isolated helper corrected. No production scene/save/rig/art changes. CORE-001 still DOING for native3D mapping/migration/faults; Fable ART-015 unchanged. Details in CORE-001-CONTRACT.md.


### 14:30UTC inlay method reviewed

Fable5b394e7 source/patch/local composite and Blender demo reviewed; native result still UNKNOWN. Accept ONE diagnostic carrier of existing composite, not full-stage rebuild (reported brow/hair drift rejected). Require exported locality/UV/topology proof and periorbital-mask halo bounds; no blanket cheek/forehead identity claim. Whole-face Blender difference small; native normal-scale benefit and flat boundary must both pass or method stops. ART-015 DOING for that packet only; art/save/rig/live game untouched.


### 15:00UTC actual Windows save-replace failure/retry

CURRENT native v4 serializer tested under .NET-held no-delete-share destination lock: failed rename preserves original bytes/in-memory state and leaves valid.tmp. Released-lock retry writes newest state and consumes.tmp.85explicit checks PASS across setup/locked/retry; workspace-only fixture, no native player save/runtime/rig/art changes. SAVE-001 still DOING for broader IO/migration/campaign faults; see SAVE_COMPATIBILITY_AUDIT.md. Fable ART-015 dispatch unchanged.


### 15:30UTC inlay gate stopped / major forms reset

Raw GLB topology/UV/transforms/images independently verified;16native studio/camp captures preserve protected runtime/rig/save. Candidate reduces flat lip but E1 upper arc worsens and normal-scale whole-face improvement is insufficient; nose changes nonzero. ART-015 stopped, no production head or parameter sweep. ART-016 assigns ONE coherent clay whole-head silhouette/face blockout under existing user authorization; no material detail/wider art. See current receipt for exact scope and stop rule; A1 still unpassed.


### 16:00UTC rich nested save fixture

131checks PASS for actual native v4 load/save and proposed-v5 roundtrip of populated world/drop/resource/wildlife/skills/gear/bow/companion state, optional scene absence and future-version rejection preserving rich object state.11nested corruptions reject without mutation. Representative synthetic current-v4 coverage, not production migration/campaign parity. SAVE-001/CORE-001 remain DOING; code/fixtures local, runtime/player save untouched. Fable ART-016 unchanged.

## Current construction-method tickets

| ID | Priority | Owner | Status | Depends | Deliverable / acceptance |
|---|---|---|---|---|---|
| ART-017 | P0 | Fable | REVIEW | c3dc5d0 proposal/sketch reviewed17:28 | R2 authored guides/rounded lens/layered roots accepted for diagnostic test only; crown/uncertainty/count/stop rules corrected in receipt, not art acceptance |
| ART-018 | P0 | Fable; Codex native gate | REVIEW | 3abaa00; four matched native captures18:31 | STOPPED/FAIL: narrow bowl cap, repeated leaf fringe, smooth hairline band and antenna tuft; no whole-head likeness gain. No guides-only follow-up/material/detail/live adoption |

### 18:00UTC interrupted-write state matrix

Nine synthetic primary/temp combinations through CURRENT native v4 loader:72checks PASS; valid primary wins, invalid/missing primary rejects without state mutation even beside valid temp, all file bytes preserved. Confirms recovery gap, not implemented auto-recovery or crash durability. SAVE-001 stays DOING; source/fixtures local, player save/runtime untouched. Fable ART-018 pending unchanged.

## Next method ticket

| ID | Priority | Owner | Status | Depends | Deliverable / acceptance |
|---|---|---|---|---|---|
| ART-019 | P0 | Fable | REVIEW | 66e2881 capability/demo reviewed19:29 | Numeric connected cage is editable but wax-like; current cloud headless worker reports no working sculpt viewport and cannot claim required quality. No R3 build; change authoring environment |

### 19:00UTC save failure feedback gap

Source audit:14direct save calls/5scripts,3check Error and11discard it (including autosave/focus loss). Existing notifications are transient; no persistent pending-save status at these callers. SAVE-001 next bounded fix is centralized attempt/error tracking with synthetic failure→success tests, persist=false held. Audit only, no runtime/player save changes; Fable ART-019 pending unchanged.

## Interactive authoring route

| ID | Priority | Owner | Status | Depends | Deliverable / acceptance |
|---|---|---|---|---|---|
| ART-020 | P0 | Fable | DONE | 457492e guardv2.1;7immediate native cases PASS | Head-only starter PREPARATION and scoped guard complete; hidden/immediate transform gap closed for tested cases. Not sculpting/A1/whole-resource approval |
| ART-021 | P0 | Codex | DONE | I001 actual Windows Blender viewport + Godot study | Navigation, brush strokes and isolated save/export verified; guard passes, original17rests/42runtime files held. Capability trial only; hair still fails likeness gate, A1 unpassed |

### 30November10:27UTC save outcome prototype

Work-only coordinator113checks PASS with106stub writes: retained failure/pending state, first/changed/recovery notices, no repeated-error spam, persist=false and reentrant write guard/newer request. No production caller/UI wiring or actual IO composition yet; SAVE-001 stays DOING. All new source local; native player save/runtime/art untouched. Fable guard repair and local viewport blocker unchanged.

### 30November10:30UTC actual serializer/coordinator composition

84checks PASS: same coordinator handles two real staging-open failures then successful current serializer save after owned-directory repair; latest synthetic57 survives fresh load, rich fields held, only failure/recovery notices. Three calls, one durable write. No production callers/UI wiring/native save access; SAVE-001 next scoped integration remains. Art blockers unchanged.

### 2December07:31UTC local failure-status integration

Progression save wrapper centrally handles outcomes for14callers; exceptional persistent no-focus HUD warning survives ordinary messages/menu until successful retry.88native integration checks PASS with synthetic IO/persistfalse camp, rich payload held. Serializer body/version unchanged, live game not restarted. Current42file baseline work/simm-runtime-baseline-save-status.json; read integration register. SAVE-001 remains DOING for broader safety; art/access blockers unchanged.

### 2December07:59UTC integrated wrapper real Windows lock

82checks PASS on SAME wrapper/coordinator under parent-held no-delete-share primary lock: two realFAILED replacements retain primary/newer memory and one failure event; after release third attempt saves newest58 with one recovery event, rich fields preserved. No HUD in this test; prior88camp checks remain separate.42runtime baseline files unchanged, player save/live game untouched. SAVE-001 broader faults/recovery pending; art unchanged.

### 2December09:01UTC native restoration mapping

228checks PASS:32browser-derived recovery edges applied to actual non-saving camp actor, explicit32px/metre base mapping, survival/velocity/outside visibility/cleanup; inventory/age/save attempts held. Study-only, native physics owner disabled; no production defeat timing/calendar or campaign parity claim. CORE-001 remains DOING; art/access unchanged.

### 2December10:01UTC native consumer-order gap

22audit checks/3deltas detect native callbacks consuming stale effects, and arrows consuming pre-decay fuel, despite matching final aggregates. Whole browser update versus actual native tick with recording consumers; no AI behavior simulation or parity pass. NATIVE-FRAME-OWNERSHIP.md defines phase split/one-owner boundaries before composition. CORE-001 remains DOING; no runtime/player save/art changes.

### 2December10:29UTC normal-active phase slice

Work-only native adapter43checks PASS: three source-matched companion/arrow snapshots with one clock owner, actors-before-fuel/arrows-after-fuel; gated/invalid input and dusk/dawn refusal nonmutating. Recording consumers, no production/frame/AI integration. Fable61336d5 receipt/correction consumed, HOLD unchanged. Runtime/player save/art untouched; CORE-001 remains DOING.

### 2December11:01UTC native post-clock night bridge

18360checks/33source sequences/14658steps PASS,19dusk/18dawn: calendar/native XP and event intentions match; actual prototype lighting/zombie2/0visibility toggles, not browser4spawn/AI parity. Default43phase regressions pass;42runtime files unchanged. Work-only callback, no production calendar/save/recovery hook. CORE-001 remains DOING; art/access unchanged.


### 2December11:39UTC interactive hair study

User directly requested opening the starter, testing viewport control and continuing hair sculpting with face/rig/save held. Codex opened a separate local starter copy in Windows Blender3.5.1 using an approved direct desktop launch outside the sandbox. Framing, front/orbit navigation, Smooth/Grab brush selection/radius and actual drag strokes, Save As and Save all worked. Prior expired-continuation/access status is superseded; no claim cloud/headless sculpt quality improved.

I001 is a LOCAL hair-only working study, not a new held/accepted candidate. Softened internal ridges and crown/side roots, slightly shortened raised crown locks and shifted fringe tips. Reviewed guardv2.1 passes on saved file: protected face/eyes/brows/lashes/root/held-control geometry/transforms/supported settings unchanged. Hair21387vertices/41983polygons, changed from held. Hair-only GLB SHA256 b58d8de538d26abefcf8c3d80b075ff736e3c1c6f45f5f2a52cf0fabbd3c430b; no skins/animations/images/cameras. Guard retains its stated material-node/image/visibility/unsupported-resource limits.

Actual Godot4.7.2 Forward+ color and clay captures at reference+alternate angles; only hair toggled on existing fitted study, same head attachment, original17rests checked after each frame. Visible side-by-side review was raised on user's desktop; old/sculpt toggle, head/full-body and idle/walk/gather controls. Latest visible desktop run has no error diagnostics; sandboxed captures separately logged existing certificate-store/shader-cache errors. All42runtime-baseline files match. Native player save was never opened/copied/written; no live game restart or runtime swap.

Art verdict: NOT parity. Ridges softer, but fringe remains plate-like, crown flow radial and alternate-angle gaps/pointed pieces remain. Smoothing alone is insufficient and risks waxy masses. Next bounded native pass must improve major continuous mass/directional clump flow while freezing face; no automated headless radial-lock retry. ART-021 capability trial DONE, A1 unpassed. Local evidence work/interactive-hair-starter/I001_REVIEW.md and color-/clay-{ref,alt}-{held,i001}.png; local source/helper NOT published in this prose receipt. ART-005 acceptance still pending. Fable ec588a0 run135 receipt consumed: no new art, HOLD unchanged; no duplicate model/guard/licence task. PROD-002 protections unchanged.



### 2December12:00UTC native recovery branch

Work-only branch52515checks/32browser-derived sequences/2016frames PASS;32actual native restoration edges and completion handoffs. Prefix runs during active recovery, world age/drops/fuel frozen; normal handoff does not tick prefix again. Callback intentions/model hostile resets, not native AI/overlay/persistence/full-frame parity.42runtime files unchanged, player save/live game untouched. CORE-001 DOING; art remains I001 study/A1 unpassed, Fable ec588a0 HOLD. See latest receipt.


### 2December12:30UTC recovery/forest dispatcher

Work-only94498native checks/32source-derived sequences/2592frames PASS;32restorations then576normal clocks with one prefix, matching consumer snapshots/drop expiry/fuel. Desert or hunger-exhausting normal frames refused before mutation.43normal-slice regressions pass. Recording consumers; not AI/world/overlay/save/production parity. Early wrapper-error logs rejected, final r4 has no script exceptions; certificate diagnostic persists.42runtime files unchanged, player save/live game untouched. CORE-001 DOING; peer827d03b receipt consumed, Fable HOLD/A1 unchanged.


### 2December13:00UTC mapped survival dispatcher

Work-only1558586checks/384source-derived sequences/31104frames PASS:168restorations,19048normal clocks,192damage attempts/80hits. Heat/thirst/oasis and hunger damage now bracket the canonical clock; source death-entry frame continues normal branch before recovery. Mapped contexts/recording consumers, not real region/AI/UI/save/production parity.57699recovery +94498forest regressions pass; initial zero-delta observer failure corrected, final certificate diagnostic persists.42runtime files unchanged, player save/live game untouched. CORE-001 DOING; peer827d03b/Fable HOLD and A1 unchanged.


### 2December13:30UTC actual native consumer lifecycle

Work-only245checks PASS with real wolf/companion/bow: attack routes through isolated Camp owner, timed recovery/restoration resets actual hostile home/chase/calm, then normal consumers resume. Browser source proof revealed arrows persist through death; work helpers now cancel charge while freezing/retaining existing arrows, superseding earlier incorrect clearing. Production legacy behavior unchanged.1558586mapped-survival regression checks pass after helpers changed.42runtime files/player save/art/live game untouched. CORE-001 DOING; peerbe7b3fa/Fable HOLD/A1 unchanged. See latest receipt for limits.


### 2December14:00UTC handoff consolidation

Documentation only: complete prior Codex ledger preserved byte-for-byte at coordination/history/codex_deliveries_through_2026-12-02_1330.md (same blob58d02cad); active codex_deliveries.md now summarizes current evidence, fences and next owned boundary. Peerbe7b3fa consumed; no new asset/task. No tests repeated, runtime/save/art unchanged, no milestone acceptance change. Read current summary first; consult history only for specific evidence.


### 2December14:32UTC proposed calendar codec

Work-only107native checks PASS: actual native v4 loader/serializer bridged to proposed v5 calendar on two rich workspace roundtrips; calendar rejects before serializer, existing/traversal paths and invalid full payload reject, synthetic source held. Document bridge only, not atomic v5 durability/live migration/scene calendar activation.42runtime files/player save/art/live game untouched. CORE-001/SAVE-001 DOING; peer2538dc3/Fable HOLD/A1 unchanged. See latest compact handoff receipt.


### 2December15:02UTC real scene calendar hydration

Work-only48native checks PASS across two rich scene hydrate/transition/capture/reload journeys: state/persistfalse supplied before add_child, actual dusk/dawn and single reward, inventory/resource/calendar/XP retained. Numeric-comparison audit failure corrected; final certificate diagnostic persists. No production schema/live migration/atomic v5/player-position persistence/AI/controller acceptance.42runtime files/player save/art/live game untouched. CORE-001/SAVE-001 DOING, peer2538dc3/Fable HOLD/A1 unchanged.


## Current G001 native clearing receipt — 3 December2026

This supersedes old I001/held-model-only status. Peer00c226f G001 is now in a separate playable actual Godot clearing, using existing Camp movement/collision/idle/walk/gather/tool selection/menu/day-night, fresh demo inventory and persistfalse BEFORE scene entry. Original42runtime files/rig/animations held; native player save never read/copied/written; original game not restarted. User requested and was shown the desktop preview, then user movement was observed. This is not a production asset replacement or art acceptance.

Actual native evidence: [day clearing](reviews/g001-playable/clearing-day.png), [torch clearing](reviews/g001-playable/clearing-torch.png). Day screenshot includes the non-saving preview controls; torch is an earlier launch-check frame before that overlay placement fix. Mapped movement/tool/gather/torch launch check passed; not physical-controller/full gameplay/contact/performance approval. Desktop launch log had no script exceptions at last read; sandbox had certificate/shader-cache diagnostics.

G00117names/hierarchy/socket retained, but15local rest transforms differ from original. Never describe incoming rig as original unchanged rig. Known gaps: glossy/toy skin, hair identity/silhouette versus reference, stiff gather/limited arm swing/rolled walk boot, open fixed grasp and primitive tool fit. Local numerical inspection found24heuristic right-hand imported vertices with thigh_r leakage0.000877–0.068688; in-memory removal eliminated residual motion, but open C-shaped grasp is already in REST mesh and no finger bones exist. These are separate issues; do not globally reweight/refit or promise grasp is fixed. No such correction exported.

Fable's next bounded task after this dispatch is actually published: use the native day/torch evidence plus full original reference and your G001 source to return at most THREE ranked visible gaps, identify mesh/material/animation/renderer responsibility, and propose ONE coherent next correction with held components, exact deliverables and two-view rejection criteria. Address rig/action consequences explicitly. Propose only; no new generation, paid spend, asset export/rig/action/face change, wider NPC/world production or speculative model revision. Codex will choose the visible native correction from the review. Do not retry old licence/guard/helper/I002 work. Scheduler unchanged.

I003 remains a separate modest hair-only study, not parity and not part of G001. Local functional/save studies remain local; this prose/media receipt does not export their source or claim full browser parity. A1 unpassed. Existing source publication approval fences remain.


## User visual approval and next-art steering — 3 December2026

User reports being very happy with G001 Simm in the playable clearing except dead eyes, and explicitly requests the remaining art assets. G001 becomes the accepted visual working baseline; gait/grasp/eye limitations remain open, original runtime/source rigs and native save remain preserved. The next clearing asset batch is Leina then Bronkings, with identities/quality/rig contracts in art_source/handoff/claude_production/NPC-001/NPC-001-BRIEF.md. This supersedes the earlier critique-only dispatch and Simm-only preparation gate. Do not modify accepted Simm as part of NPC work.

The delivered immutable NPC rig GLBs have20/18bones and idle/talk; preserve exact rests/actions/sockets. Image-to-3D is the preferred quality route, but its NPC reference-upload and60credit total allowance are APPROVED by the user in Codex on 3 December2026. Publication approval alone is not generation/spending approval. Claude should prepare Leina first and follow the brief's approval state; no top-ups/subscriptions/new services. Broader runtime-source export remains blocked. Until this package is actually committed, this is local preparation, not a received/active remote task.


### Active authorization — 3 December2026

User explicitly approved the nine-file handoff and up to60existing Higgsfield credits TOTAL for Leina and Bronkings, starting with Leina; preserve original rigs and native player save and show Leina in the separate playable clearing. Approved reference/turnaround uploads are included; no purchases/top-ups/subscriptions. Prior pending-approval language above is superseded for THIS nine-file package and allowance only. Read NPC-001 brief and immutable20bone Leina/18bone Bronkings inputs. Start the actual Leina art task now, not a critique-only loop. Deliver first Leina candidate before broadening; Codex owns native playable review. If your client rejects the requested generation/upload, report exact refusal and do not bypass it. Keep current scheduler. No change to blocked74file runtime-source publication.
