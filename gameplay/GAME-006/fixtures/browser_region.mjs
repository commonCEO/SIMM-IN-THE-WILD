// GAME-006 region recorder.
//
// Runs browser 0.6 code itself and writes browser_region.json next to this file.
// The Godot tests compare region_rules.gd with every recorded value.
//
// Read-only on src/. No packages, no network. Run with Node 22:
//   node gameplay/GAME-006/fixtures/browser_region.mjs
//
// What is real:
// - Imported from src/model.js: freshState, questSteps, firstPickaxeStep,
//   npcData, finishNPCQuest, canPay, addItem, gainXP, whaleStep, rainbowEligible,
//   claimRainbow, creatureHealth, creatureLoot, hostileTypes, biomeAt, heightAt,
//   inWater, names, WORLD.
// - Copied at run time out of src/game.js as exact text, each found exactly
//   once: the placed hostiles (game.js:97), the region wildlife list
//   (game.js:100) and trackedQuest (game.js:581-585).
// - Stand-ins: tr() returns its text unchanged (the Estonian 0.6 strings) and
//   localizedData() returns the step unchanged.
//
// Every non-ASCII character in the output is written as a \uXXXX escape.

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const srcPath = f => path.join(root, 'src', f);
const modelText = fs.readFileSync(srcPath('model.js'), 'utf8');
const gameText = fs.readFileSync(srcPath('game.js'), 'utf8');
const m = await import('data:text/javascript;base64,' + Buffer.from(modelText).toString('base64'));
const sha = t => crypto.createHash('sha256').update(t).digest('hex');

function once(text, needle) {
	const i = text.indexOf(needle);
	if (i < 0 || text.indexOf(needle, i + 1) >= 0) throw new Error('not found exactly once: ' + needle.slice(0, 60));
	return i;
}
function lineOf(text, needle) { return text.slice(0, once(text, needle)).split('\n').length; }

// ------------------------------------------------------------ placed creatures
const hostileLine = "for(const[type,x,y]of[['wolf',24,22],['wolf',40,32],['bear',39,12],['skeleton',49,12],['skeleton',52,8]])";
const regionLine = "for(const[type,tx,ty]of[['fox',42,45],['fox',58,48],['snowHare',66,18],['snowHare',77,12],['arcticFox',86,18],['polarBear',84,10],['ibex',62,12],['ibex',93,13],['troll',72,20],['troll',90,9],['jaguar',43,77],['fox',15,68]])";
once(gameText, hostileLine);
once(gameText, regionLine);
const listOf = line => JSON.parse(line.slice(line.indexOf('of[') + 2, line.lastIndexOf(']') + 1).replace(/'/g, '"'));
const placed = [];
for (const [type, x, y] of listOf(hostileLine)) placed.push({type, tx: x, ty: y, x: x * 32, y: y * 32, source: 'game.js:' + lineOf(gameText, hostileLine)});
for (const [type, x, y] of listOf(regionLine)) placed.push({type, tx: x, ty: y, x: x * 32 + 16, y: y * 32 + 16, source: 'game.js:' + lineOf(gameText, regionLine)});
const hostileHp = t => t === 'bear' ? 7 : 4; // game.js:97 sets hp itself for the first five
const region = placed.map((a, i) => ({
	...a,
	hp: i < 5 ? hostileHp(a.type) : m.creatureHealth(a.type),
	health_table: m.creatureHealth(a.type),
	loot: m.creatureLoot(a.type),
	hostile: m.hostileTypes.includes(a.type),
	biome: m.biomeAt(a.x, a.y),
	height: m.heightAt(a.x, a.y),
	water: m.inWater(a.x, a.y),
}));

// --------------------------------------------------------------- objectives
const tqStart = once(gameText, 'function trackedQuest(){');
const tqEnd = gameText.indexOf('\n}', tqStart) + 2;
const trackedText = gameText.slice(tqStart, tqEnd);
const tr = (s, ...v) => Array.isArray(s) ? s.reduce((a, b, i) => a + b + (i < v.length ? v[i] : ''), '') : s;
const trackedQuest = new Function('state', 'firstPickaxeStep', 'npcData', 'names', 'questSteps', 'tr', trackedText + '\nreturn trackedQuest();');
const tracked = s => trackedQuest(s, m.firstPickaxeStep, m.npcData, m.names, m.questSteps, tr);
const view = s => ({steps: m.questSteps(s).map(q => ({title: q.title, text: q.text, done: !!q.done})), tracked: tracked(s)});

const edits = [
	['fresh', s => {}],
	['wood 4', s => { s.gathered.wood = 4; s.inventory.wood = 4; }],
	['wood 5', s => { s.gathered.wood = 5; s.inventory.wood = 5; }],
	['herbs 1', s => { s.inventory.herbs = 1; }],
	['chest with 3 stone 50 px away', s => { s.buildings.push({type: 'chest', x: 31, y: 30, items: {stone: 3}}); }],
	['that chest 300 px away', s => { s.buildings[0].x = 40; }],
	['pickaxe', s => { s.tools.push('pickaxe'); }],
	['torch', s => { s.tools.push('torch'); }],
	['leina done', s => { s.npcQuests.ranger = true; }],
	['bronkings done', s => { s.npcQuests.miner = true; }],
	['salty done', s => { s.npcQuests.trader = true; }],
	['bone 1', s => { s.inventory.bone = 1; }],
	['bone 4', s => { s.inventory.bone = 4; }],
	['karjon done', s => { s.npcQuests.karjon = true; s.inventory.bone = 1; }],
	['crystal found', s => { s.crystalFound = true; }],
	['night 1', s => { s.nightsSurvived = 1; }],
	['nups friend', s => { s.alienFriend = true; }],
	['anyo done', s => { s.npcQuests.anyo = true; }],
	['diego done', s => { s.npcQuests.diego = true; }],
	['shelter found', s => { s.shelterFound = true; }],
	['night 3', s => { s.nightsSurvived = 3; }],
	['beacon built', s => { s.beaconBuilt = true; }],
	['gathered wood back to 0', s => { s.gathered.wood = 0; }],
	['pickaxe lost', s => { s.tools = s.tools.filter(t => t !== 'pickaxe'); }],
];
const objectives = [];
{
	const s = m.freshState();
	s.player = {x: 31 * 32, y: 29 * 32};
	for (const [label, edit] of edits) { edit(s); objectives.push({label, inventory: {wood: s.inventory.wood, herbs: s.inventory.herbs, bone: s.inventory.bone}, gathered_wood: s.gathered.wood, tools: [...s.tools], npcQuests: {...s.npcQuests}, chests: s.buildings.map(b => ({x: b.x, y: b.y, items: {...b.items}})), flags: {crystalFound: s.crystalFound, alienFriend: s.alienFriend, shelterFound: s.shelterFound, nightsSurvived: s.nightsSurvived, beaconBuilt: s.beaconBuilt}, ...view(s)}); }
}

// ----------------------------------------------------------------- hand-ins
function bagState(s) { return {inventory: Object.fromEntries(Object.entries(s.inventory).filter(([, v]) => v)), xp: s.xp, level: s.level, points: s.points, npcQuests: {...s.npcQuests}, used: m.usedSlots(s)}; }
const npc = id => m.npcData.find(n => n.id === id);
const handCases = [
	{label: 'karjon, no bones', npc: 'karjon', inventory: {}},
	{label: 'karjon, two bones', npc: 'karjon', inventory: {bone: 2}},
	{label: 'karjon, three bones', npc: 'karjon', inventory: {bone: 3}},
	{label: 'karjon, four bones and iron ore', npc: 'karjon', inventory: {bone: 4, ironOre: 2}},
	{label: 'karjon, three bones, already done', npc: 'karjon', inventory: {bone: 3}, done: ['karjon']},
	{label: 'karjon, bag full: paying frees no slot and two rewards need two', npc: 'karjon', inventory: {bone: 23}, fill: 18},
	{label: 'karjon, bag full: three bones free their slot, two rewards need two', npc: 'karjon', inventory: {bone: 3}, fill: 19},
	{label: 'karjon, one slot short after paying', npc: 'karjon', inventory: {bone: 3, wood: 15}, fill: 18},
	{label: 'karjon, wood stack has room for 10', npc: 'karjon', inventory: {bone: 3, wood: 5}, fill: 18, frost: 0},
	{label: 'karjon, level up from the 35 XP', npc: 'karjon', inventory: {bone: 3}, xp: 20},
	{label: 'leina, three carrots', npc: 'ranger', inventory: {carrot: 3}},
	{label: 'bronkings, two iron', npc: 'miner', inventory: {iron: 2}},
	{label: 'salty, three fish', npc: 'trader', inventory: {fish: 3}},
	{label: 'anyo, two crystals', npc: 'anyo', inventory: {crystal: 2}},
	{label: 'diego, five berries', npc: 'diego', inventory: {berries: 5}},
	{label: 'karjon, three bones in a nearby chest only', npc: 'karjon', inventory: {}, chest: {bone: 3}},
];
const fillers = ['stone', 'herbs', 'meat', 'fur', 'fang', 'cloth', 'sand', 'gold', 'banana', 'salve', 'roast', 'stew', 'copperOre', 'slab', 'glass', 'trollMoss', 'magicFlower', 'fiber', 'water', 'healPotion', 'speedPotion', 'peacePotion'].filter(k => Object.hasOwn(m.names, k));
const handIns = handCases.map(c => {
	const s = m.freshState();
	s.player = {x: 31 * 32, y: 29 * 32}; // freshState has no player; game.js:31 places Simm at camp
	for (const [k, v] of Object.entries(c.inventory)) s.inventory[k] = v;
	for (let i = 0; i < (c.fill || 0); i++) s.inventory[fillers[i]] = 20;
	if (c.xp) s.xp = c.xp;
	for (const id of c.done || []) s.npcQuests[id] = true;
	if (c.chest) s.buildings.push({type: 'chest', x: Math.floor(s.player.x / 32), y: Math.floor(s.player.y / 32) + 1, items: {...c.chest}});
	const before = bagState(s);
	const canPay = m.canPay(s, npc(c.npc).request);
	const result = m.finishNPCQuest(s, npc(c.npc));
	return {label: c.label, npc: c.npc, setup: {inventory: before.inventory, xp: s.xp === before.xp ? before.xp : before.xp, done: c.done || [], chest: c.chest || null, bagSlots: s.bagSlots}, before, can_pay: canPay, result, after: bagState(s)};
});

// -------------------------------------------------------------------- whale
const DT = 1 / 60;
const policies = {
	never: () => false,
	always: () => true,
	follow: g => g.marker < g.target,
	follow_late: (g, t) => t >= 10 && g.marker < g.target,
	pulse: (g, t) => Math.floor(t * 2) % 2 === 0,
	follow_then_drop: (g, t) => t < 2 && g.marker < g.target,
};
const whale = Object.entries(policies).map(([name, held]) => {
	const g = {time: 0, marker: .5, target: .5, progress: 0, status: 'playing'};
	const frames = [];
	let result = 'playing', frame = 0;
	while (result === 'playing') {
		const h = held(g, g.time);
		result = m.whaleStep(g, DT, h);
		frame++;
		if (frame % 30 === 0 || result !== 'playing') frames.push({frame, held: h, time: g.time, marker: g.marker, target: g.target, progress: g.progress, result});
		if (frame > 5000) throw new Error('whale did not end');
	}
	return {policy: name, dt: DT, end_frame: frame, result, frames};
});

// ------------------------------------------------------------------ rainbow
const eligibleDays = [];
for (let d = 1; d <= 400; d++) if (m.rainbowEligible(d)) eligibleDays.push(d);
const rainbowCases = [
	{label: 'in range', dist: 44.9},
	{label: 'edge 45', dist: 45},
	{label: 'just out', dist: 45.01},
	{label: 'claimed', dist: 10, claimed: true},
	{label: 'expired', dist: 10, until: 0},
	{label: 'in cave', dist: 10, inCave: true},
	{label: 'in a room', dist: 10, interior: true},
	{label: 'bag full', dist: 10, fill: 20},
	{label: '19 slots used with gold 18: 21 gold takes the 20th slot', dist: 10, fill: 19, gold: 18},
	{label: '20 slots used with gold 18: 21 gold needs a 21st slot', dist: 10, fill: 20, gold: 18},
	{label: '20 slots used with gold 17: 20 gold still fits one stack', dist: 10, fill: 20, gold: 17},
	{label: 'twice in a row', dist: 10, twice: true},
].map(c => {
	const s = m.freshState();
	s.player = {x: 31 * 32, y: 29 * 32};
	s.worldAge = 50;
	s.rainbow = {day: 2, x: s.player.x + c.dist, y: s.player.y, until: c.until ?? 170, claimed: !!c.claimed};
	if (c.inCave) s.inCave = true;
	if (c.interior) s.interior = {id: 'prefab-home', level: 0};
	const fill = fillers.filter(k => k !== 'gold');
	for (let i = 0; i < (c.fill || 0) - (c.gold ? 1 : 0); i++) s.inventory[fill[i]] = 20;
	if (c.gold) s.inventory.gold = c.gold;
	const first = m.claimRainbow(s);
	const second = c.twice ? m.claimRainbow(s) : null;
	return {label: c.label, setup: {dist: c.dist, claimed: !!c.claimed, until: s.rainbow.until, worldAge: 50, inCave: !!c.inCave, interior: !!c.interior, fill: c.fill || 0, gold: c.gold || 0}, first, second, gold: s.inventory.gold, xp: s.xp, claimed: s.rainbow.claimed};
});

// -------------------------------------------------------------------- write
const out = {
	recorder: 'gameplay/GAME-006/fixtures/browser_region.mjs',
	source_sha256: {'src/model.js': sha(modelText), 'src/game.js': sha(gameText)},
	source_lines: {placed_hostiles: lineOf(gameText, hostileLine), region_wildlife: lineOf(gameText, regionLine), tracked_quest: lineOf(gameText, 'function trackedQuest(){')},
	hostile_types: m.hostileTypes,
	world: m.WORLD,
	names: m.names,
	item_ids: Object.keys(m.freshState().inventory),
	npcs: m.npcData,
	region,
	objectives,
	hand_ins: handIns,
	whale,
	rainbow: {eligible_days_1_to_400: eligibleDays, claims: rainbowCases},
};
const json = JSON.stringify(out, null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
fs.writeFileSync(path.join(here, 'browser_region.json'), json + '\n');
console.log('region', region.length, 'objectives', objectives.length, 'hand_ins', handIns.length, 'whale', whale.map(w => w.policy + ':' + w.result + '@' + w.end_frame).join(' '), 'rainbow days', eligibleDays.length, 'sha', sha(json).slice(0, 12));
