// GAME-004C rule recorder.
//
// Runs the browser 0.6 skill, XP and effect code itself on the cases below and
// writes what it answered to browser_rules.json next to this file. The Godot
// tests replay every case against skill_rules.gd and compare each answer.
//
// Read-only on src/. No packages, no network. Run here with Node 22; from anywhere:
//   node gameplay/GAME-004C/fixtures/browser_rules.mjs
//
// What is real and what is a stand-in:
// - Real, imported from src/model.js: skills, recipes, freshState, gainXP,
//   canUpgrade, upgrade, maxHealth, bowStats, cook, creatureHealth.
// - Real, copied at run time out of src/game.js and src/model.js as exact text:
//   costFor, slowed, and the effect expressions listed in SNIPPETS below. Each
//   snippet must be found the stated number of times or the recorder stops.
// - Stand-ins: the state object each case builds (skills, gear, Nups, nest
//   distance). Loops that the game runs frame by frame (hits until a resource
//   falls, arrows until a creature falls, Nups nest work at 60 frames a second)
//   are run here with the copied expressions.

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const srcPath = f => path.join(root, 'src', f);
const loadModule = async f => import('data:text/javascript;base64,' + Buffer.from(fs.readFileSync(srcPath(f), 'utf8')).toString('base64'));
const model = await loadModule('model.js');
const gameText = fs.readFileSync(srcPath('game.js'), 'utf8');
const modelText = fs.readFileSync(srcPath('model.js'), 'utf8');
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(srcPath(f))).digest('hex');
const lineOf = (text, at) => text.slice(0, at).split('\n').length;

// ---------- copy code out of the browser source ----------
function extractFunction(text, name) {
	const start = text.indexOf('function ' + name + '(');
	if (start < 0) throw new Error('function not found: ' + name);
	let i = text.indexOf('{', start), depth = 0;
	for (; i < text.length; i++) {
		const ch = text[i];
		if (ch === '{') depth++;
		else if (ch === '}') { depth--; if (depth === 0) break; }
	}
	return {text: text.slice(start, i + 1), line: lineOf(text, start)};
}
function snippet(text, needle, count = 1) {
	const file = text === modelText ? 'src/model.js' : 'src/game.js';
	const at = [];
	for (let i = text.indexOf(needle); i >= 0; i = text.indexOf(needle, i + 1)) at.push(lineOf(text, i));
	if (at.length !== count) throw new Error(`snippet found ${at.length} times, expected ${count}: ${needle}`);
	return {file, text: needle, lines: at};
}
const SNIPPETS = {
	stump_wood: snippet(gameText, "state.skills.logger?3:2"),
	resource_hit: snippet(gameText, "['berries','herbs','cactus'].includes(r.type)?3:1+(state.skills.gather||0)+(r.type==='wood'&&state.gear?.axe?1:0)+(['stone','ironOre','copperOre'].includes(r.type)&&state.gear?.pickaxe?1:0)"),
	resource_yield: snippet(gameText, "(r.type==='wood'?5:r.type==='stone'?4:3)+(state.skills.gather||0)+(r.type==='wood'&&state.skills.logger?2:0)"),
	melee_damage: snippet(gameText, "1+(state.skills.combat||0)+(tools[tool].id==='axe'&&state.gear?.axe?1:0)"),
	invulnerable: snippet(gameText, "invulnerable=state.skills.guardian?3:2"),
	enemy_speed: snippet(gameText, "speed*(e.slowed?Math.max(.25,.6-.08*(state.skills.star||0)):1)"),
	animal_speed: snippet(gameText, "(intent==='chase'?(a.type==='wolf'?73:55):22)*(a.slowed?.45:1)"),
	nest_place: snippet(gameText, "!a.inCave&&state.buildings.some(b=>b.type==='nest'&&Math.hypot((b.x+.5)*TILE-a.x,(b.y+.5)*TILE-a.y)<120)"),
	nest_interval: snippet(gameText, "35/(1+(state.skills.star||0)*.5)"),
	nest_berries: snippet(gameText, "state.skills.helper?4:2"),
	fish: snippet(gameText, "addOrDrop('fish',state.skills.angler?2:1)"),
	fuel_seconds: snippet(gameText, "120*(state.skills.smelter?2:1)", 2),
	fuel_minutes_text: snippet(gameText, "1 puit = ${state.skills.smelter?4:2} minutit"),
	felled_toast: snippet(gameText, "${state.level>level?tr(' · Uus oskuspunkt!'):''}"),
	jump_allowance: snippet(modelText, "(jumping?(s.jumpOrigin??heightAt(s.player.x,s.player.y))+1+(s.skills.leap||0):heightAt(s.player.x,s.player.y))"),
	slab_double: snippet(modelText, "(recipe.id==='slab'&&s.skills.mason?2:1)", 2),
	zombie_speed: snippet(gameText, "moveEnemy(z,dt,23,sheltered)"),
	bat_speed: snippet(gameText, "moveEnemy(b,dt,17)"),
	skeleton_troll_speed: snippet(gameText, "moveEnemy(a,dt,29,isSheltered())"),
};
const costForFn = extractFunction(gameText, 'costFor');
const slowedFn = extractFunction(gameText, 'slowed');
const TILE = 32;
const evalExpr = (expr, names) => new Function(...names, 'return (' + expr + ');');
const fCost = state => new Function('state', costForFn.text + '\nreturn costFor;')(state);
const fSlowed = state => new Function('state', slowedFn.text + '\nreturn slowed;')(state);
const fStump = evalExpr(SNIPPETS.stump_wood.text, ['state']);
const fHit = evalExpr(SNIPPETS.resource_hit.text, ['state', 'r']);
const fYield = evalExpr(SNIPPETS.resource_yield.text, ['state', 'r']);
const fMelee = evalExpr(SNIPPETS.melee_damage.text, ['state', 'tools', 'tool']);
const fInvuln = new Function('state', 'let invulnerable;' + SNIPPETS.invulnerable.text + ';return invulnerable;');
const fEnemy = evalExpr(SNIPPETS.enemy_speed.text, ['state', 'e', 'speed']);
const fAnimal = evalExpr(SNIPPETS.animal_speed.text, ['intent', 'a']);
const fNestPlace = evalExpr(SNIPPETS.nest_place.text, ['state', 'a', 'TILE']);
const fNestInterval = evalExpr(SNIPPETS.nest_interval.text, ['state']);
const fNestBerries = evalExpr(SNIPPETS.nest_berries.text, ['state']);
const fFish = evalExpr("state.skills.angler?2:1", ['state']);
const fFuel = evalExpr(SNIPPETS.fuel_seconds.text, ['state']);
const fFuelMinutes = evalExpr("state.skills.smelter?4:2", ['state']);
const fJump = evalExpr(SNIPPETS.jump_allowance.text, ['s', 'jumping', 'heightAt']);

// ---------- helpers ----------
const ALL = model.skills.map(s => s.id);
function stateWith(skills = {}, extra = {}) {
	const s = model.freshState();
	s.skills = {...s.skills, ...skills};
	s.health = model.maxHealth(s);
	return Object.assign(s, extra);
}
const prog = s => ({level: s.level, xp: s.xp, points: s.points, health: s.health, skills: {...s.skills}});
let seed = 20261218;
function rnd() { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; }
const pick = a => a[Math.floor(rnd() * a.length)];

const out = {
	generator: 'gameplay/GAME-004C/fixtures/browser_rules.mjs',
	node: process.version,
	source_sha256: {'src/model.js': sha('model.js'), 'src/game.js': sha('game.js')},
	copied: Object.fromEntries([...Object.entries(SNIPPETS),
		['costFor', {file: 'src/game.js', lines: [costForFn.line], text: costForFn.text}],
		['slowed', {file: 'src/game.js', lines: [slowedFn.line], text: slowedFn.text}]]),
};

// ---------- skill table ----------
out.skills = model.skills.map(s => ({id: s.id, branch: s.branch, requires: s.requires || '', max: s.max, name: s.name, description: s.description}));
out.fresh = prog(model.freshState());

// ---------- XP sources, read from the source text ----------
out.xp_sources = [];
for (const [file, text] of [['src/game.js', gameText], ['src/model.js', modelText]]) {
	const re = /gainXP\((state|s),(\d+)\)/g;
	let m;
	while ((m = re.exec(text))) {
		const line = lineOf(text, m.index);
		const lineText = text.split('\n')[line - 1];
		out.xp_sources.push({file, line, amount: Number(m[2]), names_point: lineText.includes('Uus oskuspunkt')});
	}
}

// ---------- XP thresholds and overflow ----------
out.xp_levels = [];
for (let level = 1; level <= 30; level++) {
	const s = stateWith(); s.level = level; s.xp = 0;
	const need = level * 35;
	const a = {...s}; model.gainXP(a, need - 1);
	const b = {...s}; model.gainXP(b, need);
	out.xp_levels.push({level, need, below: [a.level, a.xp, a.points], at: [b.level, b.xp, b.points]});
}
out.total_to_reach = [];
{
	const s = stateWith(); let total = 0;
	for (let target = 2; target <= 30; target++) {
		while (s.level < target) { model.gainXP(s, 1); total++; }
		out.total_to_reach.push({level: target, xp: total});
	}
}
const fixedSeqs = [[35], [34], [34, 1], [104], [105], [349], [350], [400], [1000], [8854], [8855], [10, 10, 10, 10], [35, 35, 35], [0], [20, 20, 20, 20, 20, 20], [55, 35, 20], [1000000]];
const amounts = out.xp_sources.map(x => x.amount);
const randomSeqs = Array.from({length: 40}, () => Array.from({length: 1 + Math.floor(rnd() * 12)}, () => pick(amounts)));
out.xp_sequences = [...fixedSeqs, ...randomSeqs].map(seq => {
	const s = stateWith(); const after = [];
	for (const n of seq) { model.gainXP(s, n); after.push([s.level, s.xp, s.points]); }
	return {start: [1, 0, 0], amounts: seq, after};
});
out.xp_from = [[3, 100, 0, 10], [3, 104, 2, 1], [5, 0, 1, 2000], [2, 69, 0, 1]].map(([level, xp, points, n]) => {
	const s = stateWith(); s.level = level; s.xp = xp; s.points = points; model.gainXP(s, n);
	return {start: [level, xp, points], amount: n, after: [s.level, s.xp, s.points]};
});

// ---------- purchases ----------
out.upgrade_matrix = [];
for (const node of model.skills) {
	for (const rootRank of node.requires ? [0, 1] : [null]) {
		for (let own = 0; own <= node.max; own++) {
			for (const points of [0, 1, 2]) {
				for (const charm of [false, true]) {
					const skills = {[node.id]: own};
					if (node.requires) skills[node.requires] = rootRank;
					const s = stateWith(skills, {points});
					if (charm) { s.gear = {charm: true}; s.health = model.maxHealth(s); }
					const can = model.canUpgrade(s, node.id);
					const before = prog(s);
					const ok = model.upgrade(s, node.id);
					out.upgrade_matrix.push({id: node.id, charm, before, can, ok, after: prog(s)});
				}
			}
		}
	}
}
for (const id of ['magic', '', 'COMBAT', 'toString']) {
	const s = stateWith({}, {points: 3});
	const before = prog(s);
	out.upgrade_matrix.push({id, charm: false, before, can: model.canUpgrade(s, id), ok: model.upgrade(s, id), after: prog(s)});
}
// Hurt player: the browser adds the max-health change to current health.
out.upgrade_hurt = [['combat', 2], ['guardian', 1], ['gather', 3]].map(([id, health]) => {
	const s = stateWith({combat: 1}, {points: 1}); s.health = health;
	const before = prog(s); const ok = model.upgrade(s, id);
	return {id, before, ok, after: prog(s)};
});
out.purchase_sequences = Array.from({length: 40}, (_, n) => {
	const s = stateWith(); const charm = n % 5 === 4;
	if (charm) { s.gear = {charm: true}; s.health = model.maxHealth(s); }
	const ops = [];
	for (let i = 0; i < 60; i++) {
		if (rnd() < 0.4) { const a = pick(amounts); model.gainXP(s, a); ops.push({op: 'xp', amount: a, after: prog(s)}); }
		else { const id = rnd() < 0.05 ? 'magic' : pick(ALL); const ok = model.upgrade(s, id); ops.push({op: 'learn', id, ok, after: prog(s)}); }
	}
	return {charm, ops};
});

// ---------- effects ----------
out.max_health = [];
for (let combat = 0; combat <= 3; combat++) for (const guardian of [0, 1]) for (const charm of [false, true]) {
	const s = stateWith({combat, guardian}); if (charm) s.gear = {charm: true};
	out.max_health.push({combat, guardian, charm, hearts: model.maxHealth(s)});
}
const TOOLS = [{id: 'hand'}, {id: 'axe'}, {id: 'pickaxe'}, {id: 'bow'}, {id: 'torch'}, {id: 'rod'}];
out.melee = [];
for (let combat = 0; combat <= 3; combat++) for (const tool of ['hand', 'axe', 'pickaxe']) for (const gearAxe of [false, true]) {
	const s = stateWith({combat}); if (gearAxe) s.gear = {axe: true};
	out.melee.push({combat, tool, gear_axe: gearAxe, damage: fMelee(s, TOOLS, TOOLS.findIndex(t => t.id === tool))});
}
out.bow = [];
for (const charge of [0, 0.05, 0.1, 0.26, 0.39, 0.5, 0.52, 0.6, 0.78, 0.8, 1, 1.2, 2]) for (const quickdraw of [0, 1]) for (let combat = 0; combat <= 3; combat++) for (const gearBow of [false, true]) {
	const s = stateWith({combat, quickdraw}); if (gearBow) s.gear = {bow: true};
	const b = model.bowStats(s, charge);
	out.bow.push({charge, quickdraw, combat, gear_bow: gearBow, power: b.power, range: b.range, speed: b.speed, damage: b.damage});
}
out.invulnerable = [0, 1].map(guardian => ({guardian, seconds: fInvuln(stateWith({guardian}))}));
out.costs = [];
const serviceRecipe = {id: 'houseService_case', name: 'service case', cost: {wood: 40, stone: 30, slab: 12}, service: true};
for (const r of [...model.recipes, serviceRecipe]) for (let craft = 0; craft <= 3; craft++) {
	out.costs.push({id: r.id, service: !!r.service, craft, base: r.cost, cost: fCost(stateWith({craft}))(r)});
}
out.recipe_summary = [1, 2, 3].map(craft => {
	let cheaper = 0, saved = 0;
	for (const r of model.recipes) {
		const c = fCost(stateWith({craft}))(r);
		const d = Object.entries(r.cost).reduce((n, [k, v]) => n + v - c[k], 0);
		if (d > 0) { cheaper++; saved += d; }
	}
	return {craft, recipes: model.recipes.length, cheaper, units_saved: saved};
});
const RTYPES = ['wood', 'stone', 'berries', 'herbs', 'cactus', 'ironOre', 'copperOre'];
out.resources = [];
for (const type of RTYPES) for (let gather = 0; gather <= 3; gather++) for (const logger of [0, 1]) for (const gear of ['none', 'axe', 'pickaxe']) {
	const s = stateWith({gather, logger}); if (gear !== 'none') s.gear = {[gear]: true};
	const r = {type, hp: 3}; let hits = 0;
	while (r.hp > 0) { r.hp -= fHit(s, r); hits++; }
	out.resources.push({type, gather, logger, gear, hit: fHit(s, {type}), hits_to_fell: hits, yield: fYield(s, {type})});
}
out.stump = [0, 1].map(logger => ({logger, wood: fStump(stateWith({logger}))}));
out.fish = [0, 1].map(angler => ({angler, fish: fFish(stateWith({angler}))}));
out.fuel = [0, 1].map(smelter => ({smelter, seconds: fFuel(stateWith({smelter})), minutes_text: fFuelMinutes(stateWith({smelter}))}));
out.slab = [0, 1].map(mason => {
	const recipe = model.recipes.find(r => r.id === 'slab');
	const s = stateWith({mason}); for (const [k, v] of Object.entries(recipe.cost)) s.inventory[k] = v;
	const before = s.inventory.slab; const ok = model.cook(s, recipe);
	return {mason, ok, cost: recipe.cost, made: s.inventory.slab - before};
});
out.jump = [];
for (let origin = 0; origin <= 3; origin++) for (let leap = 0; leap <= 2; leap++) {
	const s = stateWith({leap}, {jumpOrigin: origin, player: {x: 0, y: 0}});
	out.jump.push({origin, leap, jumping: fJump(s, true, () => 0), walking: fJump(s, false, () => origin)});
}
out.slowed = [];
for (const friend of [false, true]) for (const following of [false, true]) for (const sameCave of [false, true]) for (const frost of [0, 1]) for (const d of [0, 99, 99.9, 100, 101, 159.9, 160, 161]) {
	const s = stateWith({frost}, {alienFriend: friend, alienFollowing: following, inCave: false, alien: {x: 0, y: 0, inCave: !sameCave}});
	out.slowed.push({friend, following, same_cave: sameCave, frost, distance: d, slowed: fSlowed(s)({x: d, y: 0})});
}
out.enemy_speed = [];
for (const [kind, base] of [['zombie', 23], ['bat', 17], ['skeleton_troll', 29]]) for (const slowedFlag of [false, true]) for (let star = 0; star <= 3; star++) {
	out.enemy_speed.push({kind, base, slowed: slowedFlag, star, speed: fEnemy(stateWith({star}), {slowed: slowedFlag}, base)});
}
out.animal_speed = [];
for (const intent of ['chase', 'wander']) for (const type of ['wolf', 'bear', 'jaguar']) for (const slowedFlag of [false, true]) {
	out.animal_speed.push({intent, type, slowed: slowedFlag, speed: fAnimal(intent, {type, slowed: slowedFlag})});
}
out.nest = [];
for (let star = 0; star <= 3; star++) for (const helper of [0, 1]) {
	const s = stateWith({star, helper});
	// 600 s at 60 frames a second, as updateAlien accumulates dt and resets to 0.
	let work = 0, deliveries = 0, berries = 0; const dt = 1 / 60;
	for (let f = 0; f < 36000; f++) { work += dt; if (work >= fNestInterval(s)) { work = 0; deliveries++; berries += fNestBerries(s); } }
	out.nest.push({star, helper, interval: fNestInterval(s), per_delivery: fNestBerries(s), deliveries_600s_60fps: deliveries, berries_600s_60fps: berries});
}
out.nest_place = [];
for (const inCave of [false, true]) for (const d of [0, 119, 119.9, 120, 121]) {
	const s = stateWith({}, {buildings: [{type: 'nest', x: 0, y: 0}]});
	out.nest_place.push({in_cave: inCave, distance: d, works: fNestPlace(s, {x: 16 + d, y: 16, inCave}, TILE)});
}
const CREATURES = ['rabbit', 'snowHare', 'deer', 'ibex', 'fox', 'arcticFox', 'wolf', 'bear', 'polarBear', 'skeleton', 'troll', 'jaguar', 'zombie_case'];
out.creature_hp = CREATURES.map(type => ({type, hp: type === 'zombie_case' ? 2 : model.creatureHealth(type)}));
out.fights = [];
for (const c of out.creature_hp) for (let combat = 0; combat <= 3; combat++) for (const quickdraw of [0, 1]) for (const gearBow of [false, true]) {
	const s = stateWith({combat, quickdraw}); if (gearBow) s.gear = {bow: true};
	const full = model.bowStats(s, 10).damage, tap = model.bowStats(s, 0).damage;
	const melee = fMelee(s, TOOLS, 0);
	let oneShot = null;
	for (let k = 0; k <= 200; k++) { const t = k / 100; if (model.bowStats(s, t).damage >= c.hp) { oneShot = t; break; } }
	out.fights.push({type: c.type, hp: c.hp, combat, quickdraw, gear_bow: gearBow, melee_hits: Math.ceil(c.hp / melee), full_arrows: Math.ceil(c.hp / full), tap_arrows: Math.ceil(c.hp / tap), one_arrow_charge: oneShot});
}

const file = path.join(here, 'browser_rules.json');
fs.writeFileSync(file, JSON.stringify(out, null, 1) + '\n');
const count = Object.values(out).filter(Array.isArray).reduce((n, a) => n + a.length, 0);
console.log(`wrote ${path.relative(root, file)}: ${count} recorded rows`);
