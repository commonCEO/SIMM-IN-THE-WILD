// GAME-006 rainbow recorder: where and when browser 0.6 puts the rainbow.
//
// Runs browser 0.6 code itself and writes browser_rainbow.json next to this
// file. The Godot tests replay every case through region_rules.tick_rainbow()
// with a terrain that answers from the recorded values.
//
// Read-only on src/. No packages, no network. Run with Node 22:
//   node gameplay/GAME-006/fixtures/browser_rainbow.mjs
//
// What is real: freshState, tickRainbow, rainbowEligible, inWater, heightAt,
// solidBuildingAt and WORLD, imported from src/model.js. The 24 candidate
// points are enumerated here with the formula of model.js:227 and checked
// against the real tickRainbow: the recorder stops if the first point that
// passes every test is not the one tickRainbow chose.
//
// Every non-ASCII character in the output is written as a \uXXXX escape.

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const modelText = fs.readFileSync(path.join(root, 'src', 'model.js'), 'utf8');
const gameText = fs.readFileSync(path.join(root, 'src', 'game.js'), 'utf8');
const m = await import('data:text/javascript;base64,' + Buffer.from(modelText).toString('base64'));
const sha = t => crypto.createHash('sha256').update(t).digest('hex');

function once(text, needle) {
	const i = text.indexOf(needle);
	if (i < 0 || text.indexOf(needle, i + 1) >= 0) throw new Error('not found exactly once: ' + needle.slice(0, 60));
	return i;
}
function lineOf(text, needle) { return text.slice(0, once(text, needle)).split('\n').length; }

// The statements this file depends on, so a changed source stops the recorder.
const anchors = {
	tick_rainbow: lineOf(modelText, 'export function tickRainbow(s){'),
	candidate_formula: lineOf(modelText, 'for(let i=0;i<24;i++){const angle=(s.day*.731+i)*2.4,x=Math.round((s.player.x+Math.cos(angle)*320)/32)*32+16,y=Math.round((s.player.y+Math.sin(angle)*320)/32)*32+16;'),
	candidate_tests: lineOf(modelText, 'if(x<80||y<80||x>(WORLD.seaX-2)*32||y>(WORLD.height-3)*32||inWater(x,y)||heightAt(x,y)!==heightAt(s.player.x,s.player.y)||solidBuildingAt(s.buildings,x,y))continue;'),
	rainbow_record: lineOf(modelText, 's.rainbow={day:s.day,x,y,until:s.worldAge+120,claimed:false};return true;'),
	world_tick: lineOf(gameText, "if(tickRainbow(state)){notify(tr('Haruldane vikerkaar! Selle l\u00f5pus peitub kuld.'));save();}"),
	target: lineOf(gameText, "if(state.rainbow&&!state.rainbow.claimed&&state.rainbow.until>state.worldAge)candidate('rainbow',state.rainbow.x,state.rainbow.y,45,tr('Otsi vikerkaare l\u00f5pust kulda'));"),
	draw: lineOf(gameText, 'function drawRainbow(){'),
};

function candidates(s) {
	const out = [];
	const ph = m.heightAt(s.player.x, s.player.y);
	for (let i = 0; i < 24; i++) {
		const angle = (s.day * .731 + i) * 2.4;
		const x = Math.round((s.player.x + Math.cos(angle) * 320) / 32) * 32 + 16;
		const y = Math.round((s.player.y + Math.sin(angle) * 320) / 32) * 32 + 16;
		const bounds = !(x < 80 || y < 80 || x > (m.WORLD.seaX - 2) * 32 || y > (m.WORLD.height - 3) * 32);
		const water = m.inWater(x, y);
		const height = m.heightAt(x, y);
		const solid = !!m.solidBuildingAt(s.buildings, x, y);
		out.push({i, x, y, bounds, water, height, solid, ok: bounds && !water && height === ph && !solid});
	}
	return out;
}

function stateFor(c) {
	const s = m.freshState();
	s.player = {x: c.player.x, y: c.player.y}; // freshState has no player; game.js:31 adds it
	s.day = c.day;
	s.time = c.time;
	s.worldAge = c.worldAge;
	s.rainbowCheckedDay = c.checkedDay;
	s.inCave = !!c.inCave;
	s.interior = c.interior || null;
	s.rainbow = c.rainbow ? {...c.rainbow} : null;
	if (c.extraBuildings) s.buildings.push(...c.extraBuildings.map(b => ({...b})));
	return s;
}

function run(c) {
	const s = stateFor(c);
	const before = JSON.parse(JSON.stringify({rainbow: s.rainbow, checkedDay: s.rainbowCheckedDay}));
	const list = candidates(s);
	const returned = m.tickRainbow(s);
	const first = list.find(p => p.ok) || null;
	const gatesOpen = !(c.time < 90 || before.checkedDay === c.day) && m.rainbowEligible(c.day) && !c.inCave && !c.interior;
	if (gatesOpen) {
		if (returned !== !!first) throw new Error('enumeration disagrees with tickRainbow in ' + c.name);
		if (first && (s.rainbow.x !== first.x || s.rainbow.y !== first.y)) throw new Error('chosen point differs in ' + c.name);
	}
	return {
		...c,
		buildings: s.buildings.map(b => ({...b})),
		player_height: m.heightAt(s.player.x, s.player.y),
		player_water: m.inWater(s.player.x, s.player.y),
		eligible: m.rainbowEligible(c.day),
		candidates: gatesOpen ? list : [],
		returned,
		after: {rainbow: s.rainbow, checkedDay: s.rainbowCheckedDay},
	};
}

const camp = {x: 992, y: 992};
const cases = [];
const add = c => cases.push(run({worldAge: 500, checkedDay: 0, time: 90, ...c}));

// Placement on eligible days around the camp and in other places.
for (const day of [10, 23, 34, 36, 60, 73, 86, 97]) add({name: 'camp day ' + day, player: camp, day});
add({name: 'snow near the skeletons, day 10', player: {x: 49 * 32 + 16, y: 13 * 32 + 16}, day: 10});
add({name: 'near the coast, day 23', player: {x: 156 * 32 + 16, y: 64 * 32 + 16}, day: 23});
add({name: 'by the lake, day 34', player: {x: 110 * 32 + 16, y: 68 * 32 + 16}, day: 34});
add({name: 'volcano slope, day 36', player: {x: 4240, y: 3480}, day: 36});
add({name: 'world corner, day 60', player: {x: 96, y: 112}, day: 60});
add({name: 'jungle, day 73', player: {x: 43 * 32 + 16, y: 80 * 32 + 16}, day: 73});
add({name: 'at sea in a boat, day 86', player: {x: 180 * 32 + 16, y: 64 * 32 + 16}, day: 86});
// Found by searching the map: the first dry point at Simm's height is refused
// only by the east bound (x 5200 > 162 tiles) or the south bound (y 4528 > 141 tiles).
add({name: 'east bound refuses a dry point, day 10', player: {x: 5040, y: 112}, day: 10});
add({name: 'south bound refuses a dry point, day 23', player: {x: 336, y: 4368}, day: 23});
// A table (a solid building, model.js:207) on the point camp day 10 would use.
{
	const first = cases[0].after.rainbow;
	add({name: 'camp day 10 with a table on the first point', player: camp, day: 10,
		extraBuildings: [{type: 'table', x: Math.floor(first.x / 32), y: Math.floor(first.y / 32)}]});
}
// Gates.
add({name: 'time 89.9', player: camp, day: 10, time: 89.9});
add({name: 'day already checked', player: camp, day: 10, checkedDay: 10});
add({name: 'in a cave at the check', player: camp, day: 10, inCave: true});
add({name: 'inside a house at the check', player: camp, day: 10, interior: {id: 'home', level: 0}});
add({name: 'day 11 is not eligible', player: camp, day: 11});
add({name: 'day 1', player: camp, day: 1});
add({name: 'expired rainbow is cleared before the gates', player: camp, day: 12, time: 50, checkedDay: 12,
	rainbow: {day: 10, x: 1200, y: 1000, until: 500, claimed: false}});
add({name: 'rainbow one second from expiry stays', player: camp, day: 12, time: 50, checkedDay: 12,
	rainbow: {day: 10, x: 1200, y: 1000, until: 501, claimed: false}});
add({name: 'a claimed rainbow is replaced on the next eligible day', player: camp, day: 23,
	rainbow: {day: 10, x: 1200, y: 1000, until: 9999, claimed: true}});

const golden = {
	recorder: 'gameplay/GAME-006/fixtures/browser_rainbow.mjs',
	source_sha256: {'src/model.js': sha(modelText), 'src/game.js': sha(gameText)},
	anchors,
	world: {seaX: m.WORLD.seaX, height: m.WORLD.height, width: m.WORLD.width},
	cases,
};

const text = JSON.stringify(golden, null, '\t').replace(/[\u0080-\uffff]/g, ch => '\\u' + ch.charCodeAt(0).toString(16).padStart(4, '0')) + '\n';
fs.writeFileSync(path.join(here, 'browser_rainbow.json'), text);
console.log('browser_rainbow.json', cases.length, 'cases', sha(text).slice(0, 12));
