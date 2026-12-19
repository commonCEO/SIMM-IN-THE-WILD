// First-house bridge in browser 0.6, played with a synthetic pad.
//
// Codex asked at 11c545c for a playable bridge from an empty bag through
// gathering, the first night and the first house upgrade, with actual yields,
// costs, controller steps and failure cases for exhausted resources, a full bag
// and required stations, naming any prepared state or remaining joins.
// At e1565b5 Codex asked for a repeatable, short mining and materials path to
// the upgrade, with the first night compared on enemy count, timing, position,
// torch range, health, rest and dawn; phase D samples the night for that.
//
// One continuous new game, no save, pad input only (see pad_driver.cjs for the
// served change and the route planner):
//   A  the first tools, as in fresh_start_path.cjs, plus the station refusal
//      when crafting away from the workbench;
//   B  25 wood, 15 stone and 6 fibre for the first house, with the stump, the
//      wrong tool and the walk to farther resources once the camp ones are used;
//   C  Bronkings: the refusals for missing materials and for ordering from too
//      far, then the order itself and the refusal for a second order;
//   D  the whole first night at the camp with the torch, sampled once a second,
//      and dawn; then rests to day 4, when the house is finished, and the first
//      visit inside;
//   E  the first house upgrade (level 1 to 2: 45 wood, 12 stone slabs, 4 iron):
//      a furnace, fuel, iron ore from the forest cave, smelting, the second order
//      and the rests until it is finished, then the stairs.
// Before each later night the route rests at the camp, as a player would.
//
// Run: node gameplay/GAME-005C/fixtures/first_house_bridge.cjs [screenshot dir]
// It takes about ten minutes, five of them the first day. Environment:
//   FAST=1     skips the wait for the first night (development only; recorded);
//   UNTIL=X    stops after phase X (A to E; development only; recorded).
// Output: first_house_bridge.json next to this file.

const path = require('path');
const d = require('./pad_driver.cjs');
const {PAD, BASE, WORKBENCH, REST, BRONKINGS, CAVE, tap, wait, ev, read, record, shot, walkTo, walkPath, selectTool, craft, openTab, closeMenu, resources, nearest} = d;

const UNTIL = process.env.UNTIL || 'E';
const failures = [], yields = [];
let restBeforeNight = false;

const inv = async id => (await read()).inventory[id] || 0;
const alive = id => ev(id => { const r = window.__simm.resources.find(r => r.id === id); return !!(r && r.alive); }, id);
const toastAfter = async (fn, ms = 350) => { await ev(() => { const t = document.getElementById('toast'); t.classList.add('hidden'); t.textContent = ''; }); await fn(); await wait(ms); return (await read()).toast; };

async function failure(name, step, fn, extra) {
	const before = (await read()).inventory;
	const toast = await toastAfter(fn);
	const after = (await read()).inventory, change = {};
	for (const k of new Set([...Object.keys(before), ...Object.keys(after)])) if ((after[k] || 0) !== (before[k] || 0)) change[k] = (after[k] || 0) - (before[k] || 0);
	const r = await record('failure case: ' + name, step, {failure: name, message: toast, bag_change: change, ...(extra || {})});
	failures.push({name, message: toast, bag_change: change, at_s: r.at_s, step, ...(extra || {})});
	return toast;
}

// Rest at the camp rest spot when the evening is near, so later nights are
// slept through; the first night is played on purpose.
async function restIfLate(step) {
	if (!restBeforeNight) return;
	const s = await read();
	if (s.in_cave || s.interior || s.time < 240) return;
	await walkPath(REST.x, REST.y, 20, 34);
	await tap(PAD.a, 120, 700);
	await record('evening: A at the camp rest spot', step);
}

// Gather one resource type outdoors until `want` is held: nearest live one,
// planned walk, the right tool, A until it is used up.
async function gather(type, want, tool, step) {
	const skip = new Set();
	while (await inv(type) < want) {
		await restIfLate(step);
		const me = await read();
		// A careful player keeps away from the wolves' home ground: a wolf starts a
		// chase within 150 px (src/model.js predatorIntent), so resources within
		// 200 px of a predator's home are left alone.
		const dens = await ev(() => window.__simm.animals.filter(a => ['wolf', 'bear', 'jaguar', 'troll', 'polarBear'].includes(a.type) && !a.dead).map(a => [a.homeX ?? a.x, a.homeY ?? a.y]));
		const res = (await resources()).filter(r => !dens.some(([x, y]) => Math.hypot(r.x - x, r.y - y) < 200));
		const r = nearest(res, type, me, skip);
		if (!r) throw new Error('none left: ' + type);
		if (process.env.TRACE) console.log('target', type, r.id, Math.round(r.x), Math.round(r.y), 'from', me.x, me.y);
		const dist = Math.hypot(me.x - r.x, me.y - r.y) || 1;
		const walk = await walkPath(r.x + (me.x - r.x) / dist * 28, r.y + (me.y - r.y) / dist * 28, 8, 40);
		if (process.env.TRACE) console.log('walk', JSON.stringify(walk));
		if (!walk.ok) { skip.add(r.id); continue; }
		await selectTool(tool);
		const before = await inv(type);
		let hits = 0;
		while (hits < 8 && await alive(r.id)) {
			await tap(PAD.a, 120, 380); hits++;
			const opened = await ev(() => document.getElementById('modal').open && document.getElementById('modal').dataset.kind);
			if (opened) {
				await record('failure case: A at the ' + type + ' opened the ' + opened + ' menu instead; B closes it and the route takes another one', step, {target: [Math.round(r.x), Math.round(r.y)]});
				failures.push({name: 'A next to ' + (opened === 'npc' ? 'a villager' : 'a station') + ' opens its menu instead of gathering', message: null, step, target: [Math.round(r.x), Math.round(r.y)], from: [me.x, me.y], menu: opened});
				await closeMenu();
				break;
			}
		}
		const gained = await inv(type) - before;
		if (!gained) { skip.add(r.id); continue; }
		yields.push({type, at: [Math.round(r.x), Math.round(r.y)], from: [me.x, me.y], straight_px: Math.round(dist), route_px: walk.route_px, hits, gained, day: me.day});
	}
}

async function toBronkings() { return walkPath(BRONKINGS.x, BRONKINGS.y + 40, 10, 40); }

async function orderRow() {
	await tap(PAD.y, 120, 450);
	await openTab('build');
	await d.focusRow('recipe', 'house');
}

// Rest at the camp rest spot until the house reaches `level` (at most 4 rests).
async function restUntilHouse(level, step, label) {
	for (let i = 0; i < 4; i++) {
		if ((await read()).home.level >= level) return;
		await walkPath(REST.x, REST.y, 20, 34);
		await tap(PAD.a, 120, 700);
		await record(label + ' (rest ' + (i + 1) + ')', step);
	}
	if ((await read()).home.level < level) throw new Error('house not at level ' + level + ' after 4 rests');
}

async function enterHouse(step, label) {
	await tap(PAD.a, 120, 600);
	const r = await record(label, step, {room_items: await ev(() => window.__simm.state.roomItems.filter(b => b.room === 'prefab-home').map(b => [b.type, b.x, b.y, b.level]))});
	if (!r.interior) throw new Error('A at the door did not enter the house: ' + r.toast);
	return r;
}

(async () => {
	await d.open(process.argv[2]);
	await tap(PAD.a, 150, 600);
	await record('title screen, A: a new game starts', 'A');

	// A: required station. The craft tab away from the workbench refuses the pickaxe.
	await tap(PAD.view, 120, 400);
	await openTab('craft');
	await d.focusRow('recipe', 'pickaxe');
	await failure('crafting the pickaxe away from the workbench', 'A', () => tap(PAD.a, 120, 200));
	await closeMenu();

	// A: the first tools, as in fresh_start_path.cjs.
	await selectTool('axe');
	const tree = {x: BASE.x - 95, y: BASE.y + 60};
	await walkTo(tree.x + 30, tree.y + 4, 8, 45);
	for (let i = 0; i < 3; i++) await tap(PAD.a, 120, 420);
	const firstTree = await ev(([x, y]) => window.__simm.resources.find(r => r.type === 'wood' && Math.hypot(r.x - x, r.y - y) < 4)?.id, [tree.x, tree.y]);
	await record('A three times on the camp tree', 'A');
	// Exhausted resource: the felled tree is now a stump with its own prompt.
	const stump = await read();
	await failure('the felled camp tree is a stump', 'A', () => tap(PAD.a, 120, 300), {prompt_before: stump.prompt, regrows_at_world_age: await ev(id => window.__simm.state.regrowth[id], firstTree), world_age: stump.world_age});
	for (let i = 0; i < 8 && await inv('stone') < 3; i++) {
		const loose = await ev(() => window.__simm.resources.filter(r => r.type === 'pebble' && r.alive).map(r => ({id: r.id, x: r.x, y: r.y, type: r.type, alive: true})));
		const pebble = nearest(loose, 'pebble', await read());
		await walkTo(pebble.x, pebble.y, 12, 30);
		await tap(PAD.a, 120, 420);
	}
	const herbs = {x: BASE.x + 65, y: BASE.y + 150};
	await walkTo(herbs.x, herbs.y + 26, 6, 30);
	await tap(PAD.a, 120, 420);
	await record('three small stones and the camp herbs', 'A');
	await walkTo(WORKBENCH.x, WORKBENCH.y + 34, 8, 44);
	await tap(PAD.a, 120, 500);
	await craft('fiber');
	await craft('pickaxe');
	await craft('torch');
	await craft('fiber', 2);
	await record('workbench: fibre, pickaxe, torch, then fibre from the last two herbs', 'A');
	await closeMenu();
	await tap(PAD.view, 120, 400);
	await openTab('skills');
	const points = await ev(() => window.__simm.state.points);
	for (let i = 0; i < 3 && await ev(() => window.__simm.state.points) === points; i++) await tap(PAD.a, 120, 400);
	await closeMenu();
	await record('first skill point spent', 'A');
	if (UNTIL === 'A') return finish();

	// C (early): Bronkings refuses an order without the materials.
	await toBronkings();
	await orderRow();
	await failure('ordering the first house without the materials', 'C', () => tap(PAD.a, 120, 200), {cost: {wood: 25, stone: 15, fiber: 6}});
	await closeMenu();

	// B: materials for the first house.
	await gather('wood', 25, 'axe', 'B');
	await record('25 wood or more', 'B');
	// Wrong tool at a rock.
	const rock = nearest(await resources(), 'stone', await read());
	const rd = Math.hypot(rock.x - BASE.x, rock.y - BASE.y);
	await walkPath(rock.x + (BASE.x - rock.x) / rd * 28, rock.y + (BASE.y - rock.y) / rd * 28, 8, 40);
	await selectTool('axe');
	await failure('the axe at a rock', 'B', () => tap(PAD.a, 120, 200));
	await gather('stone', 15, 'pickaxe', 'B');
	await record('15 stone or more', 'B');
	await shot('b_materials');
	if (UNTIL === 'B') return finish();

	// C: the order.
	await walkPath(WORKBENCH.x, WORKBENCH.y + 34, 8, 44);
	await orderRow();
	await failure('ordering from the workbench, too far from Bronkings', 'C', () => tap(PAD.a, 120, 200), {distance_px: Math.round(Math.hypot((await read()).x - BRONKINGS.x, (await read()).y - BRONKINGS.y))});
	await closeMenu();
	await toBronkings();
	await orderRow();
	await tap(PAD.a, 120, 400);
	await record('A on the first house row next to Bronkings', 'C');
	await shot('c_order');
	await failure('a second order while the first is being built', 'C', () => tap(PAD.a, 120, 200));
	await closeMenu();
	if (UNTIL === 'C') return finish();

	// D: the first night with the torch, then rests until the house is finished.
	await walkPath(REST.x + 20, REST.y + 4, 6, 34);
	await selectTool('torch');
	await record('waiting at the camp rest spot with the torch', 'D');
	while (!process.env.FAST && await ev(() => window.__simm.state.time < 300 && window.__simm.state.day === 1)) await wait(500);
	await wait(400);
	await record('nightfall', 'D');
	// The whole first night with the torch in hand, sampled once a second of
	// game time: zombie count, positions and distances, health; then dawn.
	const night = [];
	let closest = 1e9, lowest = 99, xpDusk = (await read()).xp;
	for (let i = 0; i < 200 && !process.env.FAST; i++) {
		const z = await ev(() => { const s = window.__simm.state; return {day: s.day, t: Math.round(s.time * 10) / 10, h: s.health, xp: s.xp, z: window.__simm.zombies.map(z => [Math.round(z.x), Math.round(z.y), Math.round(Math.hypot(z.x - s.player.x, z.y - s.player.y))])}; });
		if (z.day !== 1) break;
		const dmin = Math.min(1e9, ...z.z.map(q => q[2]));
		closest = Math.min(closest, dmin); lowest = Math.min(lowest, z.h);
		if (!night.length || z.t - night[night.length - 1].t >= 1) night.push({t: z.t, health: z.h, zombies: z.z.length, distances: z.z.map(q => q[2]), positions: z.z.map(q => [q[0], q[1]])});
		if (night.length === 12) await shot('d_night');
		await wait(300);
	}
	await wait(500);
	await record('dawn after the whole night with the torch', 'D', {closest_zombie_px: Math.round(closest), lowest_health: lowest, xp_at_dusk: xpDusk, night_samples: night});
	await shot('d_dawn');
	await restUntilHouse(1, 'D', 'A at the camp rest spot');
	restBeforeNight = true;
	await shot('d_house_ready');
	const door = {x: 24.5 * 32, y: 34 * 32};
	await walkPath(door.x, door.y + 12, 10, 40);
	await record('at the new house door', 'D');
	await enterHouse('D', 'A at the door: inside the first house');
	await shot('d_inside');
	await tap(PAD.a, 120, 600);
	await record('A at the room exit: outside again', 'D');
	if (UNTIL === 'D') return finish();

	// E: the first house upgrade, Suur metsamaja: 45 wood, 12 stone slabs, 4 iron.
	// A furnace (12 stone, 4 wood) smelts each slab from 2 stone and each iron bar
	// from 2 iron ore, using 5 s of fuel per item; 1 wood adds 120 s of fuel.
	await gather('stone', 12 + 24, 'pickaxe', 'E');
	await gather('wood', 45 + 4 + 3, 'axe', 'E');
	await record('stone for the furnace and twelve slabs; wood for the upgrade, the furnace and fuel', 'E');
	await restIfLate('E');
	const site = {x: BASE.x + 8, y: BASE.y + 120};
	await walkPath(site.x, site.y, 10, 30);
	await tap(PAD.y, 120, 450);
	await openTab('build');
	await d.focusRow('recipe', 'furnace');
	await tap(PAD.a, 120, 400);
	await record('furnace row chosen: build mode with the placement cursor', 'E');
	let placedAt = null;
	for (let i = 0; i < 10 && !placedAt; i++) {
		const msg = await toastAfter(() => tap(PAD.a, 120, 200));
		placedAt = await ev(() => { const b = window.__simm.state.buildings.find(b => b.type === 'furnace'); return b ? [b.x, b.y] : null; });
		if (!placedAt) {
			if (!failures.some(f => f.name === 'furnace placement refused')) {
				const r = await record('failure case: furnace placement refused', 'E', {failure: 'furnace placement refused', message: msg});
				failures.push({name: 'furnace placement refused', message: msg, at_s: r.at_s, step: 'E', cursor_moves: i});
			}
			await tap(i % 2 ? PAD.down : PAD.right, 90, 150);
		}
	}
	await tap(PAD.b, 120, 300);
	await record('furnace placed; B ends build mode', 'E', {furnace_tile: placedAt});
	await shot('e_furnace');
	const furnace = {x: (placedAt[0] + .5) * 32, y: (placedAt[1] + .5) * 32};
	const useFurnace = async () => {
		for (const [ox, oy] of [[0, 30], [-24, 22], [24, 22], [0, -30]]) {
			await walkPath(furnace.x + ox, furnace.y + oy, 8, 40);
			await tap(PAD.a, 120, 500);
			const kind = await ev(() => document.getElementById('modal').open && document.getElementById('modal').dataset.kind);
			if (kind === 'furnace') return;
			await record('A beside the furnace did something else (' + (kind || 'no menu') + '); the route steps round it', 'E', {menu_opened: kind || null});
			await closeMenu();
		}
		throw new Error('furnace menu not opened');
	};
	await useFurnace();
	await d.focusRow('recipe', 'slab');
	await failure('smelting with no fuel in the furnace', 'E', () => tap(PAD.a, 120, 200));
	await d.focusRow('key', 'fuel');
	await tap(PAD.a, 120, 350);
	await record('A on the fuel button: 1 wood in', 'E', {fuel: await ev(() => window.__simm.state.buildings.find(b => b.type === 'furnace').fuel)});
	await craft('slab', 12);
	await record('twelve stone slabs smelted', 'E', {fuel: await ev(() => window.__simm.state.buildings.find(b => b.type === 'furnace').fuel)});
	await closeMenu();

	// The forest cave for iron ore: the entrance east of the camp; inside, the
	// nearest iron deposits; out through the light arch where Simm came in.
	if ((await read()).time > 180) { restBeforeNight = true; const s = await read(); if (s.time > 180) { await walkPath(REST.x, REST.y, 20, 34); await tap(PAD.a, 120, 700); await record('A at the camp rest spot before the cave trip', 'E'); } }
	const toCave = await walkPath(CAVE.x, CAVE.y + 36, 16, 50);
	await record('at the forest cave entrance', 'E', {walk: toCave});
	await tap(PAD.a, 120, 900);
	await record('A at the entrance: inside the forest cave', 'E');
	await shot('e_cave');
	const caveSkip = new Set();
	while (await inv('ironOre') < 8) {
		const me = await read();
		const ore = (await resources()).filter(r => r.inCave && r.caveKind === 'forest' && r.type === 'ironOre' && r.alive && !caveSkip.has(r.id)).sort((a, b) => Math.hypot(a.x - me.x, a.y - me.y) - Math.hypot(b.x - me.x, b.y - me.y))[0];
		if (!ore) throw new Error('no iron ore left in the forest cave');
		const dist = Math.hypot(me.x - ore.x, me.y - ore.y) || 1;
		await selectTool('torch');
		const walk = await walkPath(ore.x + (me.x - ore.x) / dist * 26, ore.y + (me.y - ore.y) / dist * 26, 8, 40);
		if (!walk.ok) { caveSkip.add(ore.id); continue; }
		await selectTool('pickaxe');
		const before = await inv('ironOre');
		let hits = 0;
		while (hits < 8 && await alive(ore.id)) { await tap(PAD.a, 120, 380); hits++; }
		const gained = await inv('ironOre') - before;
		if (!gained) { caveSkip.add(ore.id); continue; }
		const after = await read();
		yields.push({type: 'ironOre', in_cave: true, at: [Math.round(ore.x), Math.round(ore.y)], from: [me.x, me.y], straight_px: Math.round(dist), route_px: walk.route_px, hits, gained, day: me.day, health_before: me.health, health_after: after.health, bats_near: after.bats_near, hostiles_near: after.hostiles_near});
	}
	await selectTool('torch');
	await record('eight iron ore or more', 'E');
	await walkPath(1024, 928, 30, 46);
	await tap(PAD.a, 120, 900);
	await record('A at the light arch: back in the forest', 'E');
	await useFurnace();
	const fuelBack = await ev(() => window.__simm.state.buildings.find(b => b.type === 'furnace').fuel);
	if (fuelBack < 25) {
		const r = await record('failure case: the furnace burnt its fuel while Simm was away', 'E', {failure: 'fuel burns while away', fuel: Math.round(fuelBack * 10) / 10});
		failures.push({name: 'the furnace burns its fuel while Simm is away (1 s of fuel per second, src/game.js main loop)', message: null, at_s: r.at_s, step: 'E', fuel_on_return: Math.round(fuelBack * 10) / 10});
		await d.focusRow('key', 'fuel');
		await tap(PAD.a, 120, 350);
		await record('A on the fuel button: 1 wood in', 'E', {fuel: await ev(() => window.__simm.state.buildings.find(b => b.type === 'furnace').fuel)});
	}
	await craft('iron', 4);
	await record('four iron bars smelted', 'E', {fuel: await ev(() => window.__simm.state.buildings.find(b => b.type === 'furnace').fuel)});
	await closeMenu();
	await restIfLate('E');
	await toBronkings();
	await orderRow();
	await tap(PAD.a, 120, 400);
	const ordered = await record('A on the Suur metsamaja row next to Bronkings', 'E');
	await closeMenu();
	if (!ordered.home.order) throw new Error('upgrade not ordered: ' + ordered.toast);
	await restUntilHouse(2, 'E', 'A at the camp rest spot');
	await walkPath(door.x, door.y + 12, 10, 40);
	await enterHouse('E', 'A at the door: inside the upgraded house');
	await walkTo(9.5 * 32, 6.5 * 32 + 30, 8, 40);
	await tap(PAD.a, 120, 600);
	const up = await record('A at the stairs: the upper floor', 'E');
	if (!up.interior || up.interior.level !== 1) throw new Error('stairs did not lead up: ' + JSON.stringify(up.interior));
	await shot('e_upstairs');
	await walkTo(6 * 32, 7.5 * 32, 10, 40);
	await tap(PAD.a, 120, 600);
	const down = await record('A at the stair exit: down again', 'E');
	if (!down.interior || down.interior.level !== 0) throw new Error('exit did not lead down: ' + JSON.stringify(down.interior));
	await walkTo(6 * 32, 7.5 * 32, 10, 40);
	await tap(PAD.a, 120, 600);
	const out = await record('A at the room exit: outside', 'E');
	if (out.interior) throw new Error('exit did not lead outside');
	finishLater();
})().catch(async e => { console.error(e); try { await record('stopped: ' + String(e.message || e), 'error'); finish(); } catch (_) { process.exit(1); } });

let finished = false;
function finishLater() { return finish(); }
async function finish() {
	if (finished) return; finished = true;
	d.write(path.join(__dirname, 'first_house_bridge.json'), {
		generator: 'gameplay/GAME-005C/fixtures/first_house_bridge.cjs',
		chromium: d.D.browser.version(), viewport: [1280, 720],
		fast: !!process.env.FAST, until: UNTIL,
		failures, yields,
	});
	console.log('steps', d.D.steps.length, 'failures', failures.length, 'yields', yields.length, 'errors', d.D.errors.length);
	await d.close();
}
