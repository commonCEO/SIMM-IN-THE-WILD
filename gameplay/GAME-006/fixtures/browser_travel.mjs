// GAME-006 second slice: landings, terrain answers and on-foot reach, from the
// browser 0.6 code itself.
//
// Read-only on src/. No packages, no network. Run with Node 22:
//   node gameplay/GAME-006/fixtures/browser_travel.mjs
// Output: browser_travel.json next to this file (ASCII, non-ASCII escaped).
//
// What is real and what is a stand-in:
// - Real, imported from src/model.js: WORLD, coastAt, inWater, lakeWater,
//   biomeAt, heightAt, prefabBlocked, solidBuildingAt, freshState; tr() from
//   src/i18n.js (Estonian, the game's default).
// - Real, copied at run time out of src/game.js as exact text (each found
//   exactly once): blocked() (:457-462) and the boatExit branch of
//   extraInteract (:636). They run against a stand-in state that holds only
//   what they read: the player, boatId, buildings, interior (null), inCave
//   (false) and the home level of a fresh game. notify and save are recorded.
// - Stand-ins: none for the terrain. The on-foot reach is a breadth-first
//   search on a 16 px grid over the same terrain functions, not play: a step
//   may stay level or go down (or go up one level with a jump), water and the
//   world edge of blocked() stop it, and buildings, creatures and resources
//   are not in it.

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const srcPath = f => path.join(root, 'src', f);
const loadModule = f => import('data:text/javascript;base64,' + Buffer.from(fs.readFileSync(srcPath(f), 'utf8')).toString('base64'));
const M = await loadModule('model.js');
const I18N = await loadModule('i18n.js');
I18N.setLanguage('et');
const gameText = fs.readFileSync(srcPath('game.js'), 'utf8');
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(srcPath(f))).digest('hex');
const lineOf = at => gameText.slice(0, at).split('\n').length;
function once(needle) {
	const at = gameText.indexOf(needle);
	if (at < 0 || gameText.indexOf(needle, at + 1) >= 0) throw new Error('not found once: ' + needle.slice(0, 60));
	return at;
}
function braceEnd(open) {
	let depth = 0;
	for (let i = open; i < gameText.length; i++) {
		if (gameText[i] === '{') depth++;
		else if (gameText[i] === '}' && --depth === 0) return i;
	}
	throw new Error('unbalanced');
}
const blockedAt = once('function blocked(x,y,enemy=false,inCave=state.inCave){');
const BLOCKED = gameText.slice(blockedAt, braceEnd(gameText.indexOf('{', blockedAt)) + 1);
const exitAt = once("else if(t.kind==='boatExit'){");
const EXIT = gameText.slice(exitAt + "else if(t.kind==='boatExit')".length, braceEnd(exitAt + "else if(t.kind==='boatExit')".length) + 1);

const TILE = 32, W = M.WORLD.width, H = M.WORLD.height;
// The copied code runs inside this function with the names it reads.
function makeRunner() {
	const body = `
		const tr = I.tr, state = S, TILE = ${TILE}, W = ${W}, H = ${H}, water = M.inWater, heightAt = M.heightAt, biomeAt = M.biomeAt;
		const prefabBlocked = M.prefabBlocked, solidBuildingAt = M.solidBuildingAt;
		const worldItems = () => state.buildings, dungeonBlocked = () => true;
		const notify = m => log.push(['notify', m]), save = () => log.push(['save']);
		${BLOCKED}
		const t = {kind: 'boatExit'};
		return {blocked, exit: () => ${EXIT}};`;
	return new Function('S', 'M', 'I', 'log', body);
}
const run = makeRunner();
const fresh = M.freshState();
function stateAt(x, y, buildings = []) {
	return {player: {x, y}, boatId: 'b1', buildings: [{id: 'b1', type: 'boat', x: Math.floor(x / 32), y: Math.floor(y / 32)}, ...buildings],
		interior: null, inCave: false, home: fresh.home, homeLevel: fresh.homeLevel};
}
function landing(x, y, buildings = []) {
	const S = stateAt(x, y, buildings), log = [];
	const r = run(S, M, I18N, log);
	r.exit();
	const boat = S.buildings.find(b => b.id === 'b1');
	return {x, y, buildings: buildings.map(b => ({type: b.type, x: b.x, y: b.y})), log, boat_id: S.boatId,
		player: {x: Math.round(S.player.x * 1000) / 1000, y: Math.round(S.player.y * 1000) / 1000}, boat: {x: boat.x, y: boat.y}};
}
// Points every landing search asks about, with blocked(x, y, true) answered by
// the copied code, for replay with buildings on the beach.
function answers(x, y, buildings) {
	const S = stateAt(x, y, buildings), r = run(S, M, I18N, []), out = [];
	for (let rr = 24; rr <= 90; rr += 12) for (let i = 0; i < 16; i++) {
		const px = x + Math.cos(i * Math.PI / 8) * rr, py = y + Math.sin(i * Math.PI / 8) * rr;
		out.push([rr, i, M.inWater(px, py), r.blocked(px, py, true), M.heightAt(px, py)]);
	}
	return out;
}

// 1. The water edge on each tile row: the first sea tile from the west.
const edge = [];
for (let ty = 0; ty < H; ty++) {
	let tx = 0; while (tx < W && !(M.inWater((tx + .5) * 32, (ty + .5) * 32) && M.biomeAt((tx + .5) * 32, (ty + .5) * 32) === 'sea')) tx++;
	edge.push(tx);
}

// 2. Landings along the whole coast: from inside the first sea tile and 16, 48,
//    80 and 112 px further out, on every second tile row.
const coast = [];
for (let ty = 1; ty < H - 1; ty += 2) for (const off of [4, 16, 48, 80, 112]) {
	const x = edge[ty] * 32 + off, y = (ty + .5) * 32;
	if (!(M.inWater(x, y) && M.biomeAt((Math.floor(x / 32) + .5) * 32, y) === 'sea')) continue;
	coast.push(landing(x, y));
}

// 3. Blocked landings with buildings on the beach (Salty's beach, row 65, where
//    the route built its boat) and at the map edges.
const beach = {x: 5072, y: 2096};
const chest = (tx, ty) => ({type: 'chest', x: tx, y: ty, items: {}});
const bed = (tx, ty) => ({type: 'bed', x: tx, y: ty});
const rows = (a, b) => Array.from({length: b - a + 1}, (_, i) => a + i);
// solidBuildingAt (src/model.js:209) grows each box by 5 px: a chest (28 by 16)
// covers x 5021 to 5059 and y 2083 to 2109 on tile (157, 65), so chests in a
// column leave 6 px between rows; beds (26 by 30) overlap from row to row.
const buildingCases = [
	{name: 'no buildings', b: []},
	{name: 'a chest on the beach tile (157, 65) west of the boat', b: [chest(157, 65)]},
	{name: 'chests on the beach tiles (157, 64) to (157, 66)', b: rows(64, 66).map(ty => chest(157, ty))},
	{name: 'beds on the beach column 157, rows 61 to 69', b: rows(61, 69).map(ty => bed(157, ty))},
	{name: 'beds on columns 155 to 157, rows 61 to 69', b: [155, 156, 157].flatMap(tx => rows(61, 69).map(ty => bed(tx, ty)))},
].map(c => ({name: c.name, ...landing(beach.x, beach.y, c.b), answers: answers(beach.x, beach.y, c.b)}));
const edgeCases = [
	{name: 'top edge, row 1', x: edge[1] * 32 + 16, y: 48},
	{name: 'bottom edge, row 142', x: edge[142] * 32 + 16, y: 142.5 * 32},
	{name: 'east edge of the map', x: 191 * 32, y: 2096},
].map(c => ({name: c.name, ...landing(c.x, c.y), answers: answers(c.x, c.y, [])}));

// 4. Terrain answers for checking a port of the terrain functions.
const terrain = [];
let seed = 7;
const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
for (let i = 0; i < 3000; i++) {
	const x = Math.round(rnd() * W * 32 * 4) / 4, y = Math.round(rnd() * H * 32 * 4) / 4;
	terrain.push([x, y, M.inWater(x, y), M.biomeAt(x, y), M.heightAt(x, y)]);
}
for (let ty = 0; ty < H; ty += 3) for (let tx = 150; tx < W; tx++) {
	const x = (tx + .5) * 32, y = (ty + .5) * 32;
	terrain.push([x, y, M.inWater(x, y), M.biomeAt(x, y), M.heightAt(x, y)]);
}

// 4b. Rims the random points above rarely hit. Tile centres along the beach
//     strip (6 tiles west of the first sea tile to 1 tile into it) and around
//     both lakes and the desert pond; points within 10 px of every cave room and
//     corridor edge; points around one building of each solid kind; and blocked()
//     for Simm in a boat at the same tile centres and 15 px off them.
const rimTiles = [];
for (let ty = 0; ty < H; ty++) for (let tx = edge[ty] - 6; tx <= edge[ty] + 1; tx++) rimTiles.push([tx, ty]);
for (const [x0, x1, y0, y1] of [[6, 24, 8, 30], [45, 61, 31, 47], [105, 115, 60, 70]])
	for (let ty = y0; ty <= y1; ty++) for (let tx = x0; tx <= x1; tx++) rimTiles.push([tx, ty]);
const rims = rimTiles.map(([tx, ty]) => { const x = (tx + .5) * 32, y = (ty + .5) * 32; return [x, y, M.inWater(x, y), M.biomeAt(x, y), M.heightAt(x, y)]; });
const caveRects = [...M.dungeonRooms, ...M.dungeonCorridors];
const cave = [];
for (let i = 0; i < 3000; i++) {
	const r = caveRects[Math.floor(rnd() * caveRects.length)], side = Math.floor(rnd() * 4), along = rnd(), off = Math.round((rnd() * 20 - 10) * 4) / 4;
	const x0 = r.x * 32, y0 = r.y * 32, x1 = (r.x + r.w) * 32, y1 = (r.y + r.h) * 32;
	const x = Math.round((side < 2 ? x0 + along * (x1 - x0) : (side === 2 ? x0 : x1) + off) * 4) / 4;
	const y = Math.round((side < 2 ? (side === 0 ? y0 : y1) + off : y0 + along * (y1 - y0)) * 4) / 4;
	cave.push([x, y, M.dungeonBlocked(x, y)]);
}
const solidLayout = [
	{type: 'wall', x: 40, y: 40}, {type: 'door', x: 41, y: 40}, {type: 'window', x: 42, y: 40},
	{type: 'wall', x: 44, y: 40}, {type: 'wall', x: 44, y: 41}, {type: 'wall', x: 44, y: 42},
	{type: 'wall', x: 46, y: 44, rotation: 1}, {type: 'door', x: 47, y: 44, open: true},
	{type: 'chest', x: 40, y: 43}, {type: 'table', x: 41, y: 45}, {type: 'bed', x: 43, y: 45}, {type: 'bed', x: 43, y: 46},
	{type: 'garden', x: 46, y: 46}, {type: 'fire', x: 40, y: 46},
];
const solid = [];
for (let i = 0; i < 3000; i++) {
	const x = Math.round((39 * 32 + rnd() * 10 * 32) * 4) / 4, y = Math.round((39 * 32 + rnd() * 9 * 32) * 4) / 4;
	solid.push([x, y, !!M.solidBuildingAt(solidLayout, x, y)]);
}
// and 400 within 4 px of the outer ends of the two beds (y 1436 and 1508 with
// the 5 px growth), where a shorter bed box would change the answer.
for (let i = 0; i < 400; i++) {
	const x = Math.round((1370 + rnd() * 48) * 4) / 4, y = Math.round(((i % 2 ? 1508 : 1436) + rnd() * 8 - 4) * 4) / 4;
	solid.push([x, y, !!M.solidBuildingAt(solidLayout, x, y)]);
}
const boatS = stateAt(rims[0][0], rims[0][1]), boatRun = run(boatS, M, I18N, []);
const boatBlocked = [];
for (const [x, y] of rims) for (const [dx, dy] of [[0, 0], [15, -15]]) boatBlocked.push([x + dx, y + dy, boatRun.blocked(x + dx, y + dy, false)]);
for (let tx = 150; tx < W; tx++) for (const y of [56, 66, 70, 74, 84]) boatBlocked.push([(tx + .5) * 32, y, boatRun.blocked((tx + .5) * 32, y, false)]);

// 5. On-foot reach from the camp start (992, 992), not play: see the header.
const C = 16;
const free = (x, y) => !(x < 60 || y < 70 || x > W * TILE - 38 || y > H * TILE - 60) && !M.inWater(x, y);
function reach(up) {
	const key = (a, b) => a * 1000 + b, dist = new Map(), start = [Math.round(992 / C), Math.round(992 / C)], q = [start];
	dist.set(key(...start), 0);
	for (let i = 0; i < q.length; i++) {
		const [a, b] = q[i], h = M.heightAt(a * C, b * C), d = dist.get(key(a, b));
		for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
			const na = a + u, nb = b + v, k = key(na, nb);
			if (dist.has(k) || !free(na * C, nb * C) || M.heightAt(na * C, nb * C) > h + up) continue;
			dist.set(k, d + C); q.push([na, nb]);
		}
	}
	const biomes = {}, total = {};
	for (let b = 0; b * C < H * TILE; b++) for (let a = 0; a * C < W * TILE; a++) {
		if (!free(a * C, b * C)) continue;
		const bio = M.biomeAt(a * C, b * C);
		total[bio] = (total[bio] || 0) + 1;
		const d = dist.get(key(a, b));
		if (d === undefined) continue;
		biomes[bio] = biomes[bio] || {cells: 0, nearest_px: 1e9, at: null};
		biomes[bio].cells++;
		if (d < biomes[bio].nearest_px) { biomes[bio].nearest_px = d; biomes[bio].at = [a * C, b * C]; }
	}
	let shore = null;
	for (const [k, d] of dist) {
		const a = Math.floor(k / 1000), b = k % 1000;
		if (M.inWater((a + 1) * C, b * C) && M.biomeAt((Math.floor((a + 1) * C / 32) + .5) * 32, b * C) === 'sea' && (!shore || d < shore.path_px)) shore = {at: [a * C, b * C], path_px: d};
	}
	const at = (x, y) => dist.get(key(Math.round(x / C), Math.round(y / C))) ?? null;
	return {up, land_cells: total, reached: biomes, nearest_sea_shore: shore,
		path_px: {cave_mouth: at(2080, 976), volcano_entrance: at(132 * 32, 112 * 32 + 48), salty: at(4992, 2048)}};
}

const out = {
	generator: 'gameplay/GAME-006/fixtures/browser_travel.mjs',
	node: process.version,
	source_sha256: {'src/game.js': sha('game.js'), 'src/model.js': sha('model.js'), 'src/i18n.js': sha('i18n.js')},
	copied: {blocked: {line: lineOf(blockedAt), text: BLOCKED}, boat_exit: {line: lineOf(exitAt), text: EXIT}},
	world: {width: W, height: H, sea_x: M.WORLD.seaX, whale: M.WORLD.whale, cave: M.WORLD.cave, volcano: M.WORLD.volcano, dungeon_spawn: M.dungeonSpawn},
	sea_edge_tile_per_row: edge,
	coast_landings: coast,
	building_cases: buildingCases,
	edge_cases: edgeCases,
	terrain_samples: terrain,
	rim_samples: rims,
	cave_wall_samples: cave,
	solid_layout: solidLayout,
	solid_samples: solid,
	boat_blocked_samples: boatBlocked,
	on_foot_reach: [reach(0), reach(1)],
};
const ascii = JSON.stringify(out).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
fs.writeFileSync(path.join(here, 'browser_travel.json'), ascii + '\n');
const landed = coast.filter(c => c.boat_id === null).length;
console.log('coast landings', coast.length, 'landed', landed, 'refused', coast.length - landed);
console.log('building cases', buildingCases.map(c => [c.name, c.boat_id === null ? [c.player.x, c.player.y] : c.log]));
console.log('edge cases', edgeCases.map(c => [c.name, c.boat_id === null ? [c.player.x, c.player.y] : c.log]));
console.log('reach', JSON.stringify(out.on_foot_reach.map(r => [r.up, r.nearest_sea_shore, r.path_px])));
console.log('sha', crypto.createHash('sha256').update(ascii + '\n').digest('hex').slice(0, 12));
