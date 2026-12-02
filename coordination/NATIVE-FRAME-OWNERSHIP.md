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
