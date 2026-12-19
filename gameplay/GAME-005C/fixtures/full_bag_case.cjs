// Full-bag failure case in browser 0.6, played with a synthetic pad.
//
// Codex asked at e1565b5 for the full-bag failure case. A fresh route does not
// fill 20 bag slots of 20 items each early on (first_house_bridge.json records
// the peak), so this case starts from PREPARED STATE, said here and in the
// output: a new game is started and saved by the game itself (its own save on a
// hidden tab, simulated by one visibilitychange event); the script then
// replaces only state.inventory in that save with 20 full slots (20 wood, 19
// fibre, 2 herbs and 17 single items, three of them food) and opens the game
// again with that save. Everything else is the game's own fresh state. From
// there the pad is the only input:
//   1  A on the title continues the save;
//   2  the axe on the camp tree: the wood falls to the ground with the bag-full
//      message, and the drop gets an expiry time;
//   3  A at the drop: the stump on the same spot is chosen first and its 2
//      wood drop too; A again on the drops: refused while the bag is full;
//   4  fibre at the workbench: refused because the result needs a new slot;
//   5  LT eats one food item, which frees a slot; A on the drops picks up one;
//   6  the next tree's wood fits the part-full wood stack (a full bag refuses
//      only what needs a new slot); two rests at the camp pass the other
//      drop's 600 s of world age and it is gone.
//
// Run: node gameplay/GAME-005C/fixtures/full_bag_case.cjs [screenshot dir]
// About one minute. Output: full_bag_case.json next to this file.

const path = require('path');
const d = require('./pad_driver.cjs');
const {PAD, BASE, WORKBENCH, REST, tap, wait, ev, read, record, shot, walkTo, walkPath, selectTool, craft, closeMenu, resources, nearest} = d;

const PREPARED = {wood: 20, fiber: 19, herbs: 2, stone: 1, berries: 1, banana: 1, roast: 1, bone: 1, cloth: 1, fang: 1, fur: 1, gold: 1, ironOre: 1, copperOre: 1, iron: 1, copper: 1, slab: 1, trollMoss: 1, crystal: 1, star: 1};
const cases = [];

const drops = () => ev(() => window.__simm.state.drops.map(x => ({id: x.id, amount: x.amount, x: Math.round(x.x), y: Math.round(x.y), expires: Math.round(x.expires * 10) / 10})));
async function act(label, step, fn) {
	await ev(() => { const t = document.getElementById('toast'); t.classList.add('hidden'); t.textContent = ''; });
	const before = (await read()).inventory;
	await fn();
	await wait(350);
	const s = await read(), change = {};
	for (const k of new Set([...Object.keys(before), ...Object.keys(s.inventory)])) if ((s.inventory[k] || 0) !== (before[k] || 0)) change[k] = (s.inventory[k] || 0) - (before[k] || 0);
	const r = await record(label, step, {message: s.toast, bag_change: change, drops: await drops()});
	cases.push({step, label, message: s.toast, bag_change: change, used_slots: s.used_slots, bag_slots: s.bag_slots, drops: r.drops, world_age: s.world_age});
	return r;
}

async function chopNearestTree(step, label) {
	await selectTool('axe');
	const me = await read();
	const tree = nearest(await resources(), 'wood', me);
	const dist = Math.hypot(me.x - tree.x, me.y - tree.y) || 1;
	await walkPath(tree.x + (me.x - tree.x) / dist * 28, tree.y + (me.y - tree.y) / dist * 28, 8, 40);
	return act(label, step, async () => { for (let i = 0; i < 3; i++) await tap(PAD.a, 120, 420); });
}

(async () => {
	// Prepare: a fresh game saved by the game itself, then only the bag replaced.
	await d.open();
	await tap(PAD.a, 150, 800);
	// The game saves when the tab is hidden (src/game.js visibilitychange handler).
	await ev(() => { Object.defineProperty(document, 'hidden', {value: true, configurable: true}); document.dispatchEvent(new Event('visibilitychange')); });
	const saved = await ev(() => localStorage.getItem('simm-save-v1'));
	if (!saved) throw new Error('the game wrote no save');
	await d.close();
	const save = JSON.parse(saved);
	const fresh = {...save.state.inventory};
	save.state.inventory = Object.fromEntries(Object.keys(fresh).map(k => [k, PREPARED[k] || 0]));
	for (const k of Object.keys(PREPARED)) if (!(k in fresh)) throw new Error('not an inventory item: ' + k);
	d.D.steps.length = 0;

	await d.open(process.argv[2], JSON.stringify(save));
	await tap(PAD.a, 150, 800);
	const start = await record('title screen, A: the prepared save continues', 1, {drops: await drops()});
	if (start.used_slots !== 20) throw new Error('prepared bag is not full: ' + start.used_slots);
	await shot('f_full_bag');

	await chopNearestTree(2, 'axe on the nearest tree with a full bag');
	const drop = (await drops())[0];
	await walkTo(drop.x, drop.y + 20, 8, 30);
	await act('A at the drop: the stump on the same spot is chosen first', 3, () => tap(PAD.a, 120, 200));
	await act('A at the drop again while the bag is full', 3, () => tap(PAD.a, 120, 200));

	await walkPath(WORKBENCH.x, WORKBENCH.y + 34, 8, 44);
	await tap(PAD.a, 120, 500);
	await d.focusRow('recipe', 'fiber');
	await act('fibre at the workbench with a full bag', 4, () => tap(PAD.a, 120, 200));
	await closeMenu();

	await act('LT eats one food item', 5, () => tap(PAD.lt, 120, 200));
	await walkPath(drop.x, drop.y + 20, 8, 30);
	await act('A on the dropped wood with one slot free', 5, () => tap(PAD.a, 120, 200));
	await shot('f_picked_up');

	await chopNearestTree(6, 'axe on the next tree: the wood fits the part-full stack');
	await walkPath(REST.x, REST.y, 20, 34);
	await act('A at the camp rest spot (1 of 2)', 6, () => tap(PAD.a, 120, 700));
	await act('A at the camp rest spot (2 of 2)', 6, () => tap(PAD.a, 120, 700));

	d.write(path.join(__dirname, 'full_bag_case.json'), {
		generator: 'gameplay/GAME-005C/fixtures/full_bag_case.cjs',
		chromium: d.D.browser.version(), viewport: [1280, 720],
		prepared_state: 'a new game saved by the game itself, with state.inventory replaced by ' + JSON.stringify(PREPARED) + '; nothing else changed',
		cases,
	});
	console.log('cases', cases.length, 'errors', d.D.errors.length);
	await d.close();
})().catch(e => { console.error(e); process.exit(1); });
