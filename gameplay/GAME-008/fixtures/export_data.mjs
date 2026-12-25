// GAME-008: the numbers and names of browser 0.6 as one data file for the prototype.
// Run with Node 22 from the repository root:
//   node gameplay/GAME-008/fixtures/export_data.mjs
// Output: gameplay/GAME-008/data/game.json (ASCII). Nothing is written elsewhere.
import fs from 'node:fs';
import crypto from 'node:crypto';
globalThis.localStorage ??= {getItem: () => null, setItem: () => {}};
const M = await import('../../../src/model.js');
const I = await import('../../../src/i18n.js');

const at = p => new URL('../../../' + p, import.meta.url);
const sha = p => crypto.createHash('sha256').update(fs.readFileSync(at(p))).digest('hex');
const both = value => { const out = {}; for (const l of ['et', 'en']) { I.setLanguage(l); out[l] = structuredClone(JSON.parse(JSON.stringify(value()))); } return out; };   // localizedData gives live views, so copy while the language is on
const text = v => both(() => I.tr(v));
const data = v => both(() => I.localizedData(v));

const names = data(M.names), recipes = data(M.recipes), skills = data(M.skills), npcs = data(M.npcData), tools = data(M.tools);
const s = M.freshState();
const out = {
	about: 'Exported from src/model.js and src/i18n.js by fixtures/export_data.mjs. Do not edit by hand.',
	sources: {'src/model.js': sha('src/model.js'), 'src/i18n.js': sha('src/i18n.js')},
	stack: M.STACK_SIZE,
	start: {tools: s.tools, health: s.health, hunger: s.hunger, slots: s.bagSlots, level: s.level, xp: s.xp, points: s.points, day: s.day, time: s.time},
	day_length: 360, night_from: 300, hunger_per_second: 0.045, level_step: 35,
	tools: M.tools.map((t, i) => ({id: t.id, name: {et: tools.et[i].name, en: tools.en[i].name}})),
	items: Object.fromEntries(Object.keys(M.names).map(k => [k, {et: names.et[k], en: names.en[k]}])),
	recipes: M.recipes.map((r, i) => { const {name, icon, ...rest} = r; return {...rest, name: {et: recipes.et[i].name, en: recipes.en[i].name}}; }),
	foods: M.foodValues,
	people: M.npcData.filter(n => ['ranger', 'miner'].includes(n.id)).map(n => { const i = M.npcData.indexOf(n); return {id: n.id, name: n.name, request: n.request, reward: n.reward, line: {et: npcs.et[i].line, en: npcs.en[i].line}, task: {et: npcs.et[i].task, en: npcs.en[i].task}}; }),
	skills: M.skills.map((k, i) => ({id: k.id, branch: k.branch, max: k.max, requires: k.requires ?? null, name: {et: skills.et[i].name, en: skills.en[i].name}, description: {et: skills.et[i].description, en: skills.en[i].description}})),
	quests: both(() => M.questSteps(M.freshState()).map(q => I.tr(q.title))),
	loose: Object.fromEntries(Object.entries(M.forageDefs).map(([k, v]) => [k, {item: v.item, n: v.quantity}])),
};
// the tree, boulder and berry numbers live in game.js (collect); copied by hand and checked by the test against the text of the file
out.gather = {tree: {item: 'wood', n: 5, hits: 3, tool: 'axe'}, boulder: {item: 'stone', n: 4, hits: 3, tool: 'pickaxe'}, bush: {item: 'berries', n: 3, hits: 1}, herb: {item: 'herbs', n: 3, hits: 1}};
out.crops = Object.fromEntries(Object.entries(M.crops).map(([k, v]) => [k, {seconds: v.duration, n: v.yield}]));
const ascii = JSON.stringify(out, null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
fs.writeFileSync(new URL('../data/game.json', import.meta.url), ascii + '\n');
console.log('recipes', out.recipes.length, 'items', Object.keys(out.items).length, 'skills', out.skills.length, 'people', out.people.length);
