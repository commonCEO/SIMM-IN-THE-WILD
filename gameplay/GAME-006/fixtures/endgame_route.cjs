// GAME-006 fourth slice: the last NPC request and the star beacon in browser
// 0.6, played with a synthetic pad in headless Chromium.
//
// Uses the second slice's pad_driver.cjs (src/ served unchanged, plus the
// read-only state getters it appends). Two things are read here that the
// driver does not read: the HUD objective line (#questText) and, while the
// journal is open, its rows. A MutationObserver on #toast records every text
// the game writes there, because 0.6 can write two toasts in one call
// (game.js:454) and a screenshot only shows the last.
//
// Part A, normal play: a new game; the HUD, the tracker and the journal at the
//   start; the game's own save.
// Part B, PREPARED STATE (said here and in the output): the part A save with
//   the changes listed in `prepared` below: steps 1 to 7 of the journal done,
//   five of the six NPC requests done, Leina's three carrots and the beacon's
//   materials in the bag. Then: the HUD and tracker; walk to Leina; A opens her
//   dialog; A hands the carrots in; B; the tracker; Y, the beacon row, A, place
//   it with A (moving the cursor while 0.6 refuses a tile), B; the HUD, the
//   tracker and the journal; A at Leina again; the save.
// Part C: the game's own save from the end of part B, nothing changed: the
//   HUD, the tracker, the flags and the beacon after a reload.
//
// Run: node gameplay/GAME-006/fixtures/endgame_route.cjs [screenshot dir]
// About one minute. Output: endgame_route.json next to this file.

const path = require('path');
const d = require('./pad_driver.cjs');
const {PAD, tap, wait, ev, record, shot, walkTo, walkPath, closeMenu, openTab} = d;

const LEINA = {x: 29 * 32, y: 27 * 32};          // src/model.js:172
const BEACON_COST = {wood: 10, star: 4, crystal: 2, iron: 2, copper: 2};   // src/model.js:41
const DONE_NPCS = ['miner', 'trader', 'karjon', 'anyo', 'diego'];
const cases = [];

const hud = () => ev(() => {
	const q = id => document.getElementById(id), t = e => e ? e.innerText.replace(/\s+/g, ' ').trim() : null, s = window.__simm.state;
	const m = q('modal');
	const journal = m.open && m.dataset.kind === 'journal' ? [...document.querySelectorAll('#modalContent .journal-step')].map(a => ({
		mark: t(a.querySelector('span')), title: t(a.querySelector('h3')), complete: a.classList.contains('complete'), active: a.classList.contains('active'),
		next_step_label: t(a.querySelector('small'))})) : null;
	const npc = m.open && m.dataset.kind === 'npc' ? {
		role: t(document.querySelector('.npc-dialog h4')), headline: t(document.querySelector('.npc-dialog h3')), text: t(document.querySelector('.npc-dialog p')),
		goods: [...document.querySelectorAll('.npc-dialog .npc-goods')].map(t), button: t(q('npcQuestButton')), button_disabled: !!q('npcQuestButton')?.disabled,
		focused_id: document.querySelector('.pad-focused')?.id || null, active_element: document.activeElement?.id || document.activeElement?.className || null,
		scroll: (() => { const c = q('modalContent'), p = q('npcPortrait'); const cr = c.getBoundingClientRect(), pr = p ? p.getBoundingClientRect() : null;
			return {top: Math.round(c.scrollTop), height: c.scrollHeight, client: c.clientHeight, portrait_px_above_view: pr ? Math.max(0, Math.round(cr.top - pr.top)) : null,
				portrait_height: pr ? Math.round(pr.height) : null}; })()} : null;
	return {hud: t(q('questText')), tracker: t(q('questTracker')), journal, npc,
		flags: {beaconBuilt: !!s.beaconBuilt, npcQuests: {...s.npcQuests}}, beacons: s.buildings.filter(b => b.type === 'beacon').map(b => ({id: b.id, x: b.x, y: b.y, paidWood: b.paidWood})), world_age_exact: s.worldAge,
		build_type: document.getElementById('buildInfo') && !document.getElementById('buildInfo').classList.contains('hidden') ? t(q('buildInfo')) : null};
});
async function watchToasts() {
	await ev(() => {
		window.__toasts = [];
		new MutationObserver(list => { for (const r of list) for (const n of r.addedNodes) if (n.nodeType === 3 && n.data) window.__toasts.push(n.data); })
			.observe(document.getElementById('toast'), {childList: true});
	});
}
const takeToasts = () => ev(() => { const out = window.__toasts.slice(); window.__toasts.length = 0; return out; });
async function clearToast() { await ev(() => { const t = document.getElementById('toast'); t.classList.add('hidden'); t.textContent = ''; window.__toasts.length = 0; }); }
async function step(label, part, fn, extra) {
	await clearToast();
	if (fn) await fn();
	await wait(250);
	const h = await hud(), toasts = await takeToasts();
	const r = await record(label, part, {...h, toasts_written: toasts, ...(extra || {})});
	cases.push({part, label, x: r.x, y: r.y, toast: r.toast, toasts_written: toasts, prompt: r.prompt, menu: r.menu, focused: r.focused, xp: r.xp, level: r.level,
		inventory: r.inventory, tools: r.tools, build_info: r.build_info, ...h, ...(extra || {})});
	return r;
}
async function hideAndSave() {
	await ev(() => { Object.defineProperty(document, 'hidden', {value: true, configurable: true}); document.dispatchEvent(new Event('visibilitychange')); });
	const saved = await ev(() => localStorage.getItem('simm-save-v1'));
	if (!saved) throw new Error('the game wrote no save');
	return saved;
}
async function journal(label, part, name) {
	await tap(PAD.up, 120, 400);
	await openTab('journal');
	const r = await step(label, part);
	await shot(name);
	await closeMenu();
	return r;
}

(async () => {
	// ---------- Part A: normal play ----------
	await d.open(process.argv[2]);
	await watchToasts();
	await tap(PAD.a, 150, 800);
	await step('title screen, A: a new game at camp; the HUD line and the tracker', 'A');
	await journal('D-pad up opens the bag, RB to the journal tab', 'A', 'game006_i_browser_journal_start');
	const savedA = await hideAndSave();
	await d.close();

	// ---------- Part B: prepared late game ----------
	const save = JSON.parse(savedA), st = save.state, prepared = [];
	for (const t of ['pickaxe', 'torch']) if (!st.tools.includes(t)) { st.tools.push(t); prepared.push('tools + ' + t); }
	st.gathered.wood = Math.max(5, st.gathered.wood || 0); prepared.push('gathered.wood = ' + st.gathered.wood);
	for (const k of ['crystalFound', 'meteorArrived', 'alienFriend', 'shelterFound']) {
		if (!(k in st)) throw new Error('not a state field: ' + k);
		st[k] = true; prepared.push(k + ' = true');
	}
	st.nightsSurvived = 3; prepared.push('nightsSurvived = 3');
	for (const id of DONE_NPCS) st.npcQuests[id] = true;
	prepared.push('npcQuests ' + DONE_NPCS.join(', ') + ' = true (ranger, Leina, left open)');
	for (const [k, n] of Object.entries({carrot: 3, ...BEACON_COST})) {
		if (!(k in st.inventory)) throw new Error('not an inventory item: ' + k);
		st.inventory[k] = (st.inventory[k] || 0) + n; prepared.push(`inventory.${k} + ${n}`);
	}
	await d.open(process.argv[2], JSON.stringify(save));
	await watchToasts();
	await tap(PAD.a, 150, 800);
	await step('PREPARED: the part A save with the listed changes; A continues', 'B', null, {prepared});
	await shot('game006_i_browser_before_leina');

	const toLeina = await walkPath(LEINA.x, LEINA.y + 34, 10, 40);
	await walkTo(LEINA.x, LEINA.y + 34, 4, 20, 200);
	await step('walked from camp to Leina: the prompt', 'B', null, {walk: toLeina});
	await step('A opens Leina\'s dialog', 'B', () => tap(PAD.a, 120, 400));
	await shot('game006_i_browser_leina_request');
	await step('A on the focused button: the carrots handed in', 'B', () => tap(PAD.a, 120, 400));
	await shot('game006_i_browser_leina_done');
	await step('B closes the dialog: the tracker moves to the journal', 'B', () => closeMenu());

	await tap(PAD.y, 120, 400);
	await d.focusRow('recipe', 'beacon');
	await step('Y opens the build menu, the beacon row, A: build mode', 'B', () => tap(PAD.a, 120, 300));
	const tries = [];
	for (const dir of [null, PAD.down, PAD.down, PAD.right, PAD.right, PAD.left, PAD.up]) {
		if (dir !== null) await tap(dir, 90, 160);
		const r = await step(dir === null ? 'A: the beacon where the cursor starts' : 'D-pad ' + Object.keys(PAD).find(k => PAD[k] === dir) + ', then A', 'B', () => tap(PAD.a, 120, 300));
		tries.push({toast: r.toast, built: !!(await hud()).flags.beaconBuilt});
		if (tries[tries.length - 1].built) break;
	}
	if (!tries[tries.length - 1].built) throw new Error('the beacon was not placed: ' + JSON.stringify(tries));
	await shot('game006_i_browser_beacon_placed');
	await step('B leaves build mode: the HUD line and the tracker', 'B', () => tap(PAD.b, 120, 250));
	await shot('game006_i_browser_after_beacon');
	await journal('D-pad up, RB to the journal tab: every row', 'B', 'game006_i_browser_journal_done');
	await step('A at Leina again', 'B', () => tap(PAD.a, 120, 400));
	await shot('game006_i_browser_leina_after');
	await closeMenu();
	const savedB = await hideAndSave();
	await d.close();

	// ---------- Part C: the reload ----------
	await d.open(process.argv[2], savedB);
	await watchToasts();
	await tap(PAD.a, 150, 800);
	await step('reload of the part B save, nothing changed; A continues', 'C');
	await shot('game006_i_browser_reload');
	await d.close();

	d.write(path.join(__dirname, 'endgame_route.json'), {
		about: 'GAME-006 fourth slice: the last NPC request, the star beacon, the HUD line, the tracker and the journal in browser 0.6, by synthetic pad.',
		prepared_state: 'Part B starts from the part A save with these changes: ' + prepared.join('; ') + '. Parts A and C are not prepared.',
		cases,
	});
	console.log('wrote endgame_route.json; page errors: ' + d.D.errors.length);
})().catch(async e => { console.error(e); try { await d.close(); } catch (_) {} process.exit(1); });
