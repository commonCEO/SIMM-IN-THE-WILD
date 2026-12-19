// GAME-006 fifth slice: heights, steps, jumps and area names, from the
// browser 0.6 code itself.
//
// Read-only on src/. No packages, no network. Run with Node 22:
//   node gameplay/GAME-006/fixtures/browser_areas.mjs
// Output: browser_areas.json next to this file (ASCII, non-ASCII escaped).
//
// What is real and what is a stand-in:
// - Real, imported from src/model.js: WORLD, biomeAt, heightAt, canStep,
//   inWater; tr() from src/i18n.js (Estonian, the game's default, and English
//   for the area names).
// - Real, copied at run time out of src/game.js as exact text (each found
//   exactly once): jump() (:61), step() (:497), isSheltered() and the area
//   name statement of updateHUD (:480). They run inside one function with the
//   names they read: state, elapsed, cliffHintUntil, TILE, W and H.
// - Stand-ins: sound only records that it ran; blocked() answers false, so
//   step() is asked only about heights; $ returns an object that keeps the
//   text written to it.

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
function fn(head) { const at = once(head); return {line: lineOf(at), text: gameText.slice(at, braceEnd(gameText.indexOf('{', at)) + 1)}; }
function statement(head) { const at = once(head); return {line: lineOf(at), text: gameText.slice(at, gameText.indexOf(';', gameText.indexOf("tr('Rohelaane mets')", at)) + 1)}; }
const COPY = {
	jump: fn('function jump(){'),
	step: fn('function step(x,y){'),
	isSheltered: fn('function isSheltered(){'),
	areaName: statement("$('areaName').textContent="),
};

function makeRunner() {
	const body = `
		const tr = I.tr, heightAt = M.heightAt, canStep = M.canStep, biomeAt = M.biomeAt, TILE = 32, W = M.WORLD.width, H = M.WORLD.height;
		let state = S, elapsed = 0, cliffHintUntil = 0;
		const sound = id => log.push(['sound', id]), blocked = () => false;
		const isOutside = () => !state.inCave && !state.interior;
		const el = {textContent: ''}, $ = () => el;
		${COPY.jump.text}
		${COPY.step.text}
		${COPY.isSheltered.text}
		return {
			jump, step, isSheltered,
			area() { ${COPY.areaName.text} return el.textContent; },
			setElapsed(t) { elapsed = t; },
			hint() { return cliffHintUntil; },
		};`;
	return new Function('M', 'I', 'S', 'log', body);
}

// freshState() has no player; the game puts Simm at the camp (WORLD.base).
function fresh() {
	const s = M.freshState();
	s.player = {x: 31 * 32, y: 29 * 32, face: 1, walk: 0};
	s.buildings = []; s.inCave = false; s.interior = null; s.boatId = null;
	return s;
}

const out = {
	about: 'GAME-006 fifth slice golden file: heights, step(), jump() and the area name from browser 0.6. Positions are browser pixels; one tile is 32 px.',
	source: {game_js_sha256: sha('game.js'), model_js_sha256: sha('model.js'), i18n_js_sha256: sha('i18n.js'),
		copied: Object.fromEntries(Object.entries(COPY).map(([k, v]) => [k, {line: v.line, sha256: crypto.createHash('sha256').update(v.text).digest('hex')}]))},
	area_grid: [], area_states: [], steps: [], jumps: [],
};

// ---------- 1. the area name and height on a grid over the whole map ----------
I18N.setLanguage('et');
{
	const s = fresh(), log = [], R = makeRunner()(M, I18N, s, log);
	for (let ty = 0; ty < M.WORLD.height; ty += 3) for (let tx = 0; tx < M.WORLD.width; tx += 3) {
		const x = tx * 32 + 16, y = ty * 32 + 16;
		s.player.x = x; s.player.y = y;
		out.area_grid.push([x, y, M.biomeAt(x, y), M.heightAt(x, y), R.area()]);
	}
}

// ---------- 2. the area name in the other states, in both languages ----------
for (const lang of ['et', 'en']) {
	I18N.setLanguage(lang);
	const cases = [
		['camp, no walls', s => { s.player.x = 31 * 32; s.player.y = 29 * 32; }],
		['camp, a closed ring of eight walls around Simm', s => { s.player.x = 31 * 32 + 16; s.player.y = 29 * 32 + 16; for (const [dx, dy] of [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]]) s.buildings.push({type: 'wall', x: 31 + dx, y: 29 + dy}); }],
		['camp, the same ring with an open door', s => { s.player.x = 31 * 32 + 16; s.player.y = 29 * 32 + 16; for (const [dx, dy] of [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]]) s.buildings.push({type: dx === 0 && dy === 1 ? 'door' : 'wall', open: dx === 0 && dy === 1, x: 31 + dx, y: 29 + dy}); }],
		['snow, the ring of walls', s => { s.player.x = 94 * 32 + 16; s.player.y = 14 * 32 + 16; for (const [dx, dy] of [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]]) s.buildings.push({type: 'wall', x: 94 + dx, y: 14 + dy}); }],
		['the boat on the sea', s => { s.player.x = 170 * 32; s.player.y = 40 * 32; s.boatId = 'b1'; }],
		['the boat on the sea beside the desert latitude', s => { s.player.x = 170 * 32; s.player.y = 64 * 32; s.boatId = 'b1'; }],
		['the forest cave', s => { s.player.x = 30 * 32; s.player.y = 30 * 32; s.inCave = true; }],
		['the cave, standing at volcano coordinates', s => { s.player.x = 132 * 32; s.player.y = 112 * 32; s.inCave = true; }],
		['home, floor 1', s => { s.interior = {id: 'h', level: 0}; }],
		['home, floor 2, at volcano coordinates', s => { s.player.x = 132 * 32; s.player.y = 112 * 32; s.interior = {id: 'h', level: 1}; }],
		['the volcano', s => { s.player.x = 132 * 32; s.player.y = 104 * 32; }],
		['the snow mountains', s => { s.player.x = 94 * 32; s.player.y = 10 * 32; }],
		['the jungle', s => { s.player.x = 54 * 32; s.player.y = 105 * 32; }],
		['the desert', s => { s.player.x = 110 * 32; s.player.y = 60 * 32; }],
	];
	for (const [label, set] of cases) {
		const s = fresh(), log = [], R = makeRunner()(M, I18N, s, log);
		set(s);
		out.area_states.push({lang, label, x: s.player.x, y: s.player.y, boat: !!s.boatId, in_cave: !!s.inCave, interior: s.interior || null,
			walls: s.buildings.map(b => [b.type, b.x, b.y, !!b.open]), sheltered: R.isSheltered(), area: R.area()});
	}
}
I18N.setLanguage('et');

// ---------- 3. step(): one move from a point to a neighbour ----------
// Start points on and around the edges where the height changes, in every
// area, plus the forest hills. For each: the eight neighbours 6 px away, with
// no jump, with a jump from here, with a jump that took off one level lower,
// and with Leap 1 and 2.
{
	const starts = [];
	for (let ty = 1; ty < M.WORLD.height - 1; ty++) for (let tx = 1; tx < M.WORLD.seaX; tx++) {
		const x = tx * 32 + 29, y = ty * 32 + 29, h = M.heightAt(x, y);
		if (M.inWater(x, y)) continue;
		const hr = M.heightAt(x + 6, y), hd = M.heightAt(x, y + 6), hdr = M.heightAt(x + 6, y + 6);
		if (hr !== h || hd !== h || hdr !== h) starts.push([x, y]);
	}
	// every 14th edge point keeps the file small and still covers each area
	const picked = starts.filter((_, i) => i % 14 === 0);
	const variants = [
		['walking', s => { s.jump = 0; s.jumpOrigin = undefined; }],
		['jumping from here', s => { s.jump = 0.4; s.jumpOrigin = M.heightAt(s.player.x, s.player.y); }],
		['jumping, took off one level lower', s => { s.jump = 0.4; s.jumpOrigin = M.heightAt(s.player.x, s.player.y) - 1; }],
		['jumping, no take-off level stored', s => { s.jump = 0.4; s.jumpOrigin = undefined; }],
		['jumping with Leap 1', s => { s.jump = 0.4; s.jumpOrigin = M.heightAt(s.player.x, s.player.y); s.skills.leap = 1; }],
		['jumping with Leap 2', s => { s.jump = 0.4; s.jumpOrigin = M.heightAt(s.player.x, s.player.y); s.skills.leap = 2; }],
	];
	for (const [x, y] of picked) for (const [vname, set] of variants) {
		const s = fresh(), log = [], R = makeRunner()(M, I18N, s, log);
		s.player.x = x; s.player.y = y; set(s); R.setElapsed(10);
		const answers = [];
		for (const [dx, dy] of [[6, 0], [-6, 0], [0, 6], [0, -6], [6, 6], [-6, 6], [6, -6], [-6, -6]]) {
			const ok = R.step(x + dx, y + dy);
			answers.push([dx, dy, M.heightAt(x + dx, y + dy), ok ? 1 : 0]);
		}
		out.steps.push({x, y, h: M.heightAt(x, y), biome: M.biomeAt(x, y), variant: vname, jump: s.jump, jump_origin: s.jumpOrigin ?? null, leap: s.skills.leap || 0,
			answers, hint_until: R.hint()});
	}
	// inside a cave and in a room step() never asks for heights. The cave start
	// is on the hall floor (room 49,23) 2 px below a tile edge, so the step
	// north reaches the tile above at height 1, which walking outside would
	// refuse; all four steps stay on the floor. Room coordinates run from 64 to
	// 320 px across and 64 to 256 px down, where heightAt is 0 everywhere.
	for (const [label, set, x, y] of [['in the cave', s => { s.inCave = true; }, 49 * 32 + 16, 27 * 32 + 2],
		['in a room', s => { s.interior = {id: 'h', level: 0}; }, 6 * 32, 5 * 32]]) {
		const s = fresh(), log = [], R = makeRunner()(M, I18N, s, log);
		s.player.x = x; s.player.y = y; set(s); R.setElapsed(10);
		const answers = [];
		for (const [dx, dy] of [[6, 0], [-6, 0], [0, 6], [0, -6]]) answers.push([dx, dy, M.heightAt(x + dx, y + dy), R.step(x + dx, y + dy) ? 1 : 0]);
		out.steps.push({x, y, h: M.heightAt(x, y), biome: M.biomeAt(x, y), variant: label, jump: 0, jump_origin: null, leap: 0, answers, hint_until: R.hint()});
	}
}

// ---------- 4. jump(): what a press stores ----------
for (const [label, set] of [
	['on the ground at height 0', s => { s.player.x = 31 * 32; s.player.y = 29 * 32; }],
	['on a snow slope', s => { s.player.x = 94 * 32 + 16; s.player.y = 14 * 32 + 16; }],
	['while a jump runs', s => { s.player.x = 94 * 32 + 16; s.player.y = 14 * 32 + 16; s.jump = 0.3; s.jumpOrigin = 2; }],
	['in the boat', s => { s.player.x = 170 * 32; s.player.y = 40 * 32; s.boatId = 'b1'; }],
	['jump just ended', s => { s.player.x = 94 * 32 + 16; s.player.y = 14 * 32 + 16; s.jump = 0; s.jumpOrigin = 9; s.jumps = 4; }],
]) {
	const s = fresh(), log = [], R = makeRunner()(M, I18N, s, log);
	set(s);
	const before = {jump: s.jump, jump_origin: s.jumpOrigin ?? null, jumps: s.jumps || 0};
	R.jump();
	out.jumps.push({label, x: s.player.x, y: s.player.y, h: M.heightAt(s.player.x, s.player.y), boat: !!s.boatId, before,
		after: {jump: s.jump, jump_origin: s.jumpOrigin ?? null, jumps: s.jumps || 0}, log});
}

// One line per top-level scalar and one line per array element.
const lines = ['{'];
const keys = Object.keys(out);
keys.forEach((k, i) => {
	const v = out[k], comma = i < keys.length - 1 ? ',' : '';
	if (Array.isArray(v)) lines.push(JSON.stringify(k) + ': [\n' + v.map(e => JSON.stringify(e)).join(',\n') + '\n]' + comma);
	else lines.push(JSON.stringify(k) + ': ' + JSON.stringify(v) + comma);
});
lines.push('}');
const json = lines.join('\n').replace(/[\u0080-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
fs.writeFileSync(path.join(here, 'browser_areas.json'), json + '\n');
console.log(`area grid ${out.area_grid.length}, area states ${out.area_states.length}, step starts ${out.steps.length}, jumps ${out.jumps.length}`);
