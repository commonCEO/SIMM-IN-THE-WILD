# Native frame ownership and ordering —CORE-001
Codex-owned,2December2026. Implementation contract/audit, NOT production parity.

## New observed boundary
Actual browser update(dt,pad), executed whole in a stationary neutral VM context with original advanceTime/tickEffects, records companion and arrow callback inputs. Those consumers and DOM/audio are stubs. Actual native camp._tick_inventory_state runs in a persistfalse camp with only companion/wildlife/bow nodes replaced by recording consumers. Ordinary physics owner disabled; no real AI result asserted.

Three deltas .005/.01/.05, initial world age42, peace/speed .01 and fire fuel.01:
- Browser companion sees the ALREADY decayed effects, new age, and not-yet-decayed fuel.
- Native companion/wildlife see new age but OLD effects.
- Browser arrows see decayed effects AND fuel; native arrows see OLD effects AND fuel.
- End-of-tick age/effects/fuel agree in both implementations. Aggregate final-state checks alone therefore miss a real ordering mismatch.
For dt.01 specifically: native consumer peace.01 versus browser0, native arrow fuel.01 versus browser0. This can affect protection/AI/projectile consumers, but the audit does not simulate their gameplay consequences.

22audit assertions pass by detecting those known DIFFERENCES; this is not22parity passes. Current browser source hashes are embedded/checked. Local executable evidence: work/core001/export-consumer-order.mjs, consumer-order-oracle.json, native_consumer_order_audit.gd and native-consumer-order-result.json/log. Certificate diagnostic persists. No runtime source, live game, rig or player save changes.

## Source phase order to preserve
| Phase | Browser source order | Current native observation / integration action |
|---|---|---|
| Outer frame | hidden/paused/started/assets-ready gates, timestamp clamp50ms; whale/audio separate | Define native visibility explicitly; window losing focus is not automatically document.hidden. Keep calm camera/control mapping |
| Prefix | elapsed/effects/toast/flash/invulnerability, then death/health gates | Split effects/invulnerability out of the mixed inventory tick; exactly one owner even during recovery prefix |
| Movement | player movement/aim/swing/charge, region hazard | Native inventory/world tick currently precedes movement; do not assume same fishing/AI position inputs |
| Periodic world work | worldTick/regrow/respawn before advanceTime | Native regrow currently sees already-advanced age; require explicit before/after clock inputs and boundary fixtures |
| Heat/survival pre-clock | heat/thirst/oasis/damage | Region context must be mapped from actual native scene/biome, not guessed from a test flag |
| Canonical clock | advanceTime once: age/calendar/hunger/drop expiry; house/night/dawn | Remove native direct age/drop ownership when composed; source recovery current-frame behavior must remain coherent |
| Other survival/world events | meteor/day trigger, starvation, fishing/meteor animation | Companion's current independent clock/meteor ownership cannot remain a second trigger; day>1/sleep semantics differ |
| Actors | companion, animals/predators/zombies/bats | Consume post-prefix effects and post-clock age; no independent age/effect/fuel advancement in these adapters |
| Fuel | fire/furnace decrement after actors | Preserve actors seeing pre-decay fuel; do not move this earlier merely to unify timers |
| Projectiles | arrows after fuel | Native bow currently runs before fuel/effect decay; relocate consumer explicitly |
| Tail | particles/pickups/autosave/HUD | Keep each once. Browser autosave threshold is >10, native is >=10; record rather than silently broaden this audit |

## Ownership split for the next executable study
The canonical owner writes age/calendar/hunger/drop expiry and source prefix/survival/fuel once. Native adapter applies those values and invokes each movement/scene/consumer phase once at the source's intended boundary. Existing production _tick_inventory_state must NOT also run unchanged alongside it. Its current mixed body owns age, effects, fuel, drops, consumer calls, regrowth and periodic save; combining both would double-step state and move callbacks.

The existing Combined pure prototype is NOT the whole native frame: movement, periodic-world/biome/meteor/actual AI/projectile and presentation callbacks remain omitted/stubbed. Do not treat its passing recovery/final-field fixtures as approval to drop it into production. Build the phase adapter in an isolated non-saving camp first, with counts and boundary snapshots. Native actor-restoration bridge only applies a source restoration edge; it is not an alternate clock owner.

Required acceptance before production hook: one clock/effect/fuel/drop owner; consumer observations match the source (not just final values); no ordinary-world ticks during gated recovery/menu/hidden states; no lost same-frame work after death starts; source restore edge/native spawn/hostile+companion scene mapping; additive persisted-calendar migration and synthetic failure/reload; current native save untouched; no live game restart. No camera/art/rig/controller changes bundled into that integration.


## CORE-001 executable normal-active phase adapter —2December2026,10:29UTC

Fable61336d5 receipt/provenance correction read: earlier attribution opinion corrected as requested, no new art/native packet; HOLD unchanged. Advanced the next concrete consumer-order boundary in a WORK-ONLY native adapter. It owns normal-prefix effects/invulnerability, one canonical clock/age/hunger/drop projection, actors-before-fuel and arrows-after-fuel. It NEVER calls the old mixed inventory tick. Calendar remains an external study dictionary; no production/save-schema fields added.

43native assertions PASS/failed=false/exit0: three source-fixture deltas .005/.01/.05 now MATCH browser companion/arrow input snapshots for age/peace/fuel, not merely final aggregates. Each recording consumer invoked once, clock once; final aggregates agree. Non-saving mode makes no serializer attempt; gated normal-slice requests preserve fields/callback counts, NaN delta rejects without mutation. Dusk/dawn boundary requests are deliberately refused with needs_transition and no state mutation, since night/reward/house/meteor ownership is not yet composed. This is a declared normal-active slice, not a secretly incomplete calendar implementation.

Actual camp instance persist=false before add_child, ordinary physics/process disabled; companion/wildlife/bow nodes are RECORDING CONSUMERS as in the earlier ordering audit. No full AI/projectile/movement/region/meteor/fishing/periodic regrowth/save/autosave/death-overlay or station-light synchronization claimed. Nonempty drop/visual cleanup path exists but was not exercised in these cases. Death prefix/recovery remains a separate source-owner integration task; do not treat gated=true as a complete death-frame implementation (source effects still tick during active recovery).

Local work/core001/native_active_phase_adapter.gd and native_active_phase_audit.gd, own final r2engine log. Initial37passing assertions were broadened to43 after adding explicit safe rejection at night/day transitions. Runtime damage/recovery/frame logic unchanged; no production hook, art/rig/native player save/live game changes. Source/tests remain LOCAL behind PROD-002; only prose published.

Next: compose the source recovery prefix/restoration and explicit night/periodic/real-consumer phases without reintroducing a second clock owner, then migration and non-saving scene/campaign verification. CORE-001 remains DOING; A1/ART-021 access and Fable HOLD unchanged.


## CORE-001 post-clock night bridge in native study —2December2026,11:01UTC

Peer61336d5 unchanged, Fable HOLD/access pending. Extended the WORK-ONLY active-phase adapter with an explicit optional post-clock callback. With no callback it still refuses dusk/dawn atomically; with a callback, one canonical advance occurs before transition work and before actors. Added a post-clock night bridge that NEVER advances time: source dusk/dawn callback intents, nights-survived count, actual Progression.gain_xp(20), native set_evening lighting state and existing wildlife._update_night visibility.

Native18360checks PASS/failed=false/exit0 over33browser-derived sequences/14658steps,19dusk and18dawn events. At source checkpoints calendar age/day/time/hunger/nights and actual native XP/level/points match, callback INTENT counts match, and real native zombie nodes toggle visibility with the study calendar. Ordinary actor/projectile ticks are no-op consumers; native lighting properties are set through the real method, not visually accepted here. No serializer attempts. Default normal-slice43regression checks also pass after the callback change;42runtime baseline files unchanged.

Important remaining gap: the existing native prototype has TWO fixed zombie actors. Browser spawnZombies attempts FOUR positions260pixels around the player, with bounds/water filtering. This study deliberately tests current native2/0 visibility and source event timing, NOT zombie spawn-count/position/AI parity. finish_house/refresh/notify values are intentions, not completed house orders/UI notifications. No movement/region/meteor/fishing/periodic-world/recovery owner, station light sync, physical controller or saved-calendar integration claim.

Local work/core001/native_night_event_bridge.gd and native_night_event_bridge_audit.gd, phase adapter extension and own engine/regression logs. Calendar stays external study state; production v4 schema/frame/instant recovery unchanged. Existing certificate-store diagnostic persists. No live game restart/native player-save/art/rig access or changes. Source/tests remain LOCAL behind PROD-002; only review prose published.

Next source-owner composition must join the recovery-prefix/native restoration edge without ordinary-world work during recovery or a second clock, then actual movement/world/AI/meteor/spawn mapping and persisted-calendar migration. CORE-001 remains DOING, A1 unpassed; no new Fable task.
