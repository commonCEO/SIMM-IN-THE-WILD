// GAME-005 survival and recovery recorder.
//
// Runs the browser 0.6 code itself, frame by frame, on the scenarios in
// survival_scenarios.json and writes what happened to browser_survival.json
// next to this file. The Godot tests replay every scenario with
// survival_rules.gd and compare each recorded frame.
//
// Read-only on src/. No packages, no network. Run with Node 22:
//   node gameplay/GAME-005/fixtures/browser_survival.mjs
//
// What is real and what is a stand-in:
// - Real, imported from src/model.js: freshState, gainXP, addItem, maxHealth,
//   bowStats, advanceTime, tickEffects, predatorIntent, creatureLoot,
//   creatureHealth, resetHostilesAfterDefeat, hostileTypes, names, tools,
//   rotateVector, dungeonSpawn, WORLD, biomeAt, lavaAt, eruptionPhase,
//   homeState, completeHouse, useInventoryItem.
// - Real, copied at run time out of src/game.js as exact text (FUNCTIONS below):
//   the frame update, the key handlers, the pad reader, eating, the bag's Use,
//   resting until morning, the house order, player damage, the defeat and the
//   morning, melee, the bow, arrows, hits, loot, wolves and other predators,
//   zombies and bats, fire fear, Nups following, wildlife return, tool changes,
//   the menu close and save. Each must be found exactly once.
// - Copied statements (STATEMENTS below), found exactly once each and run as
//   text: the first statements of openModal, the cave entry and exit, the house
//   entry, the blur handler, the per-frame call in frame(), the wildlife rebuild
//   on load, the bats built on load and the load merge.
// - Stand-ins: the terrain (the world edge, one pond near the camp and the
//   desert oasis of model.js:104; an open cave room with one pillar; a 10 by 7
//   tile room), isSheltered (a scenario flag), canStep (always true), interact
//   (only the camp rest spot), the DOM, sound, notify, burst, refresh,
//   regrowResources and tickRainbow (no resources or rainbow here),
//   localStorage (an in-memory string), and the reload, which repeats the load
//   steps of game.js:31-43, :103 and :106-110 and start() at :125.

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const srcPath = f => path.join(root, 'src', f);
const model = await import('data:text/javascript;base64,' + Buffer.from(fs.readFileSync(srcPath('model.js'), 'utf8')).toString('base64'));
const gameText = fs.readFileSync(srcPath('game.js'), 'utf8');
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(srcPath(f))).digest('hex');
const lineOf = (text, at) => text.slice(0, at).split('\n').length;

function matchBrace(text, open) {
	let depth = 0;
	for (let i = open; i < text.length; i++) {
		const ch = text[i];
		if (ch === '{') depth++;
		else if (ch === '}') { depth--; if (depth === 0) return i; }
	}
	throw new Error('unbalanced braces');
}
function extractFunction(name) {
	const needle = 'function ' + name + '(';
	const start = gameText.indexOf(needle);
	if (start < 0 || gameText.indexOf(needle, start + 1) >= 0) throw new Error('function not found once: ' + name);
	const end = matchBrace(gameText, gameText.indexOf('{', start));
	return {name, text: gameText.slice(start, end + 1), line: lineOf(gameText, start)};
}
function extractHandler(prefix) {
	const start = gameText.indexOf(prefix);
	if (start < 0 || gameText.indexOf(prefix, start + 1) >= 0) throw new Error('handler not found once: ' + prefix);
	const open = start + prefix.length - 1;
	const end = matchBrace(gameText, open);
	return {name: prefix, text: gameText.slice(open, end + 1), line: lineOf(gameText, start)};
}
function statement(needle) {
	const at = gameText.indexOf(needle);
	if (at < 0 || gameText.indexOf(needle, at + 1) >= 0) throw new Error('statement not found once: ' + needle);
	return {text: needle, line: lineOf(gameText, at)};
}

const FUNCTIONS = ['rand', 'isOutside', 'save', 'selectTool', 'cycleTool', 'closeModal', 'respawnWildlife', 'showPickup', 'addOrDrop',
	'beginAction', 'endAction', 'attack', 'dropLoot', 'hitEntity', 'damagePlayer', 'beginDeath', 'updateDeath', 'spawnZombies',
	'slowed', 'moveEnemy', 'scaredByFire', 'moveAlienScene', 'updateAlien', 'updateArrows', 'update', 'readPad', 'updatePredator',
	'start', 'eat', 'useBagItem', 'sleepUntilMorning', 'finishHouseOrder', 'clearHomeSpace', 'lakeWaterNear'].map(extractFunction);
const KEYDOWN = extractHandler("window.addEventListener('keydown',e=>{");
const KEYUP = extractHandler("window.addEventListener('keyup',e=>{");
const STATEMENTS = {
	open_modal: statement('if(death)return;if(menuKind)menuSelections[menuKind]={key:menuCache[menuIndex]?.dataset.key,scroll:($(\'recipeList\')||$(\'modalContent\')).scrollTop};const previousKey=menuSelections[kind]?.key;\n  charge=null;fishing=null;paused=true;keys={};'),
	enter_cave: statement("state.caveDiscovered=true;state.inCave=true;state.caveKind=t.kind==='volcano'?'volcano':'forest';state.player.x=dungeonSpawn.x;state.player.y=dungeonSpawn.y-48;charge=null;arrows.length=0;ensureDungeonChests();moveAlienScene();notify(tr('Uuri koopasaale. Väljapääs on valguskaare juures.'));save();"),
	exit_cave: statement("state.inCave=false;const exit=state.caveKind==='volcano'?WORLD.volcano:cave;state.caveKind=null;state.player.x=exit.x;state.player.y=exit.y+48;charge=null;arrows.length=0;moveAlienScene();save();"),
	enter_house: statement("state.interior={id:h.id,level:0,outside:houseExitPoint(h)};state.player.x=6*32;state.player.y=7.5*32;state.boatId=null;charge=null;arrows.length=0;canvas._pointer=null;state.shelterFound=true;"),
	leave_house: statement("const out=state.interior.outside;state.interior=null;state.player.x=out.x;state.player.y=out.y;canvas._pointer=null;save();"),
	blur: statement("window.addEventListener('blur',()=>{keys={};charge=null;save();});"),
	frame_update: statement('if(!paused&&started&&assetsReady){update(dt,pad);'),
	wildlife_load: statement("if(Array.isArray(state.wildlife)){animals.length=0;for(const a of state.wildlife){if(Number.isFinite(a.x)&&Number.isFinite(a.y)&&['rabbit','deer','fox','snowHare','arcticFox','ibex',...hostileTypes].includes(a.type)&&!water(a.x,a.y))animals.push({...a});}}"),
	bats_near: statement('for(let i=0;i<3;i++)bats.push({x:(29+i*2)*TILE,y:(21+i%3)*TILE,hp:1,phase:rand()*6.28,hit:0});'),
	bats_deep: statement('for(const [tx,ty]of[[14,29],[19,46],[46,46],[58,28],[54,12],[62,12]])bats.push({x:tx*32,y:ty*32,hp:2,phase:rand()*6.28,hit:0});'),
	bats_volcano: statement("for(const b of [...bats])bats.push({...b,caveKind:'volcano'});"),
	load_merge: statement("saveVersion=saved.version||1;Object.assign(state,saved.state);\n    state.inventory={...freshState().inventory,...saved.state.inventory};\n    state.skills={...freshState().skills,...saved.state.skills};\n    state.drops=state.drops||[];state.stumpsRemoved=state.stumpsRemoved||[];\n    state.alienFollowing=state.alienFollowing??true;state.camera=((state.camera||0)%4+4)%4;state.jump=0;"),
};

// ---------- stand-in terrain, shared with fixtures/arena.gd ----------
const ARENA = {
	pond: {x0: 1504, y0: 1088, x1: 1696, y1: 1280},
	oasis: {x: 110 * 32, y: 65 * 32, r: 56},
	cave_room: {x0: 64, y0: 64, x1: 2240, y1: 1600},
	pillar: {x0: 1152, y0: 768, x1: 1216, y1: 832},
	room: {x0: 64, y0: 64, x1: 320, y1: 256},
};

// ---------- the harness: browser module scope rebuilt around the real text ----------
const harnessText = `
const TILE=32, W=WORLD.width, H=WORLD.height;
const base={x:31*TILE,y:29*TILE}, cave=WORLD.cave, meteor={x:45*TILE,y:27*TILE};
let seed=1742;
let state=freshState();
let saveFound=false,saveVersion=6;
let assetsReady=true;
let started=false,paused=false,last=0,elapsed=0,keys={},tool=0,buildType=null,rotation='auto',toastTime=0,actionCooldown=0,autosave=0,padPrevious={},menuIndex=0,menuKind=null,menuCache=[],menuDirection=null,menuRepeatAt=0;
let cliffHintUntil=0,buildCursor=null,buildDirection=null,buildRepeatAt=0,inputMode='mouse';
const pickups=[];
let aim={x:1,y:0},charge=null,invulnerable=0,damageFlash=0,death=null,fishing=null,meteorFall=null;
const particles=[],resources=[],animals=[],zombies=[],bats=[],arrows=[];
const menuSelections={};let whaleGame=null,whaleHeld=false,worldTick=0;
const canvas={_pointer:null,focus(){}};
let sheltered=false, nowMs=0, padState=null, stored=null, padReadAt=0, menuDirectionUnused=null;
const log=[];
const document={hidden:false,activeElement:null};
const performance={now:()=>nowMs};
const navigator={getGamepads:()=>padState?[padState]:[]};
const localStorage={setItem(k,v){stored=v;log.push(['save']);},getItem(){return stored;}};
function water(x,y){if(x>=ARENA.pond.x0&&x<ARENA.pond.x1&&y>=ARENA.pond.y0&&y<ARENA.pond.y1)return true;const cx=(Math.floor(x/32)+.5)*32,cy=(Math.floor(y/32)+.5)*32;return Math.sqrt((cx-ARENA.oasis.x)*(cx-ARENA.oasis.x)+(cy-ARENA.oasis.y)*(cy-ARENA.oasis.y))<ARENA.oasis.r;}
function dungeonBlocked(x,y){const r=ARENA.cave_room,p=ARENA.pillar;return x<r.x0||y<r.y0||x>r.x1||y>r.y1||(x>=p.x0&&x<p.x1&&y>=p.y0&&y<p.y1);}
function blocked(x,y,enemy=false,inCave=state.inCave){
 if(state.interior){const r=ARENA.room;return x<r.x0||x>r.x1||y<r.y0||y>r.y1;}
 if(inCave)return dungeonBlocked(x,y);
 if(x<60||y<70||x>W*TILE-38||y>H*TILE-60)return true;
 return water(x,y);
}
function isSheltered(){return sheltered;}
function canStep(){return true;}
const DOM=new Proxy(function(){},{get:(t,k)=>k==='textContent'?'':k===Symbol.toPrimitive?()=>'':DOM,set:()=>true,apply:()=>DOM});
const $=()=>DOM;
function tr(s,...v){return Array.isArray(s)?s.reduce((a,p,i)=>a+p+(i<v.length?v[i]:''),''):s;}
function notify(m){log.push(['notify',m]);}
function sound(id){log.push(['sound',id]);}
function burst(){}
function refresh(){}
function updateHUD(){}
function updateQuestTracker(){}
function regrowResources(){}
function tickRainbow(){return false;}
function ensureDungeonChests(){return [];}
function houseExitPoint(){return {x:base.x+40,y:base.y+90};}
function recoverShorePosition(){}
function openModal(kind){${STATEMENTS.open_modal.text}menuKind=kind;log.push(['menu',kind]);}
function openMain(){openModal('bag');}
function interact(){const p=state.player;if(isOutside()&&Math.hypot(p.x-(base.x-55),p.y-(base.y+6))<35)sleepUntilMorning();else log.push(['interact']);}
let bagFeedback='';
function focusMenu(){}
function alienCommand(){log.push(['alien']);}
function jump(){log.push(['jump']);}
function rotateCamera(){}
function setZoom(){}
function rotateBuild(){}
function changeTab(){}
function moveMenu(){}
function activateMenu(){}
function changeRecipeFilter(){}
function transferFocusedStack(){}
function moveBuildCursor(){}
function ensureBuildCursor(){}
function beginFishing(){log.push(['fishing']);}
function getTarget(){return null;}
function collect(){}
function changeLanguage(){}
let cameraZoom=1;
const workbenchKinds=[];
const names=localNames, tools=localTools;
${FUNCTIONS.map(f => f.text).join('\n')}
const keydown=e=>${KEYDOWN.text};
const keyup=e=>${KEYUP.text};
const blurHandler=()=>{${STATEMENTS.blur.text.replace("window.addEventListener('blur',()=>{", '').replace('});', '')}};
function frameStandIn(dt){const pad=readPad();${STATEMENTS.frame_update.text}}}
function enterCave(t){${STATEMENTS.enter_cave.text}}
function exitCave(){${STATEMENTS.exit_cave.text}}
function enterHouse(h){${STATEMENTS.enter_house.text}notify(tr('Sinu kodu. Puhka voodis või sisusta tuba.'));finishHouseOrder();save();}
function leaveHouse(){${STATEMENTS.leave_house.text}}
function buildBats(){bats.length=0;${STATEMENTS.bats_near.text}${STATEMENTS.bats_deep.text}${STATEMENTS.bats_volcano.text}}
function reload(){
 const saved=JSON.parse(stored);const fresh=freshState();for(const k of Object.keys(state))delete state[k];Object.assign(state,fresh);
 state.player={x:base.x,y:base.y+64,face:1,walk:0};
 ${STATEMENTS.load_merge.text}
 saveFound=true;started=false;paused=false;elapsed=0;keys={};tool=0;buildType=null;actionCooldown=0;autosave=0;padPrevious={};menuKind=null;
 aim={x:1,y:0};charge=null;invulnerable=0;damageFlash=0;death=null;fishing=null;canvas._pointer=null;worldTick=0;
 zombies.length=0;arrows.length=0;pickups.length=0;
 ${STATEMENTS.wildlife_load.text}
 seed=1742;buildBats();
 start();
}
return {
 get state(){return state;}, set state(v){state=v;},
 animals, zombies, bats, arrows, log,
 get aim(){return aim;}, set aim(v){aim=v;},
 get charge(){return charge;}, get invulnerable(){return invulnerable;}, set invulnerable(v){invulnerable=v;},
 get death(){return death;}, get actionCooldown(){return actionCooldown;}, get paused(){return paused;},
 get tool(){return tool;}, set tool(v){tool=v;}, get keys(){return keys;},
 set started(v){started=v;}, set sheltered(v){sheltered=v;}, set nowMs(v){nowMs=v;}, set padState(v){padState=v;},
 set seed(v){seed=v;}, get seed(){return seed;}, get autosave(){return autosave;}, get worldTick(){return worldTick;},
 keydown, keyup, blurHandler, frameStandIn, enterCave, exitCave, enterHouse, leaveHouse, reload, closeModal, openModal, selectTool, cycleTool, buildBats, start,
 save, sleepUntilMorning, useBagItem, get bagFeedback(){return bagFeedback;}, get menuKind(){return menuKind;}, get toast(){return null;},
};`;

const localNames = model.names, localTools = model.tools;
const makeHarness = () => new Function('freshState', 'gainXP', 'addItem', 'maxHealth', 'bowStats', 'advanceTime', 'tickEffects', 'predatorIntent',
	'creatureLoot', 'creatureHealth', 'resetHostilesAfterDefeat', 'hostileTypes', 'localNames', 'localTools', 'rotateVector', 'dungeonSpawn', 'WORLD',
	'ARENA', 'STACK_SIZE', 'usePotion', 'biomeAt', 'lavaAt', 'eruptionPhase', 'homeState', 'completeHouse', 'useInventoryItem', harnessText)(
	model.freshState, model.gainXP, model.addItem, model.maxHealth, model.bowStats, model.advanceTime, model.tickEffects, model.predatorIntent,
	model.creatureLoot, model.creatureHealth, model.resetHostilesAfterDefeat, model.hostileTypes, localNames, localTools, model.rotateVector,
	model.dungeonSpawn, model.WORLD, ARENA, model.STACK_SIZE, model.usePotion, model.biomeAt, model.lavaAt, model.eruptionPhase, model.homeState,
	model.completeHouse, model.useInventoryItem);

// ---------- scenario runner ----------
const R = v => Math.round(v * 1e9) / 1e9;
function setup(h, s) {
	const st = h.state;
	st.player = {x: s.player[0], y: s.player[1], face: 1, walk: 0};
	st.meteorArrived = true; st.shelterFound = true; st.caveDiscovered = true;
	st.tools = s.tools || ['hand', 'axe'];
	Object.assign(st.skills, s.skills || {});
	st.gear = Object.assign({}, s.gear || {});
	if (s.health !== undefined) st.health = s.health; else st.health = model.maxHealth(st);
	if (s.time !== undefined) st.time = s.time;
	if (s.worldAge !== undefined) st.worldAge = s.worldAge;
	if (s.day !== undefined) st.day = s.day;
	if (s.bagSlots !== undefined) st.bagSlots = s.bagSlots;
	if (s.effects) st.effects = Object.assign({}, s.effects);
	for (const [k, v] of Object.entries(s.inventory || {})) st.inventory[k] = v;
	if (s.xp !== undefined) st.xp = s.xp;
	if (s.alien) { st.alienFriend = true; st.alienFollowing = s.alien.following; st.alien = {x: s.alien.x, y: s.alien.y, inCave: s.scene === 'cave' || s.scene === 'volcano'}; }
	for (const f of s.fires || []) st.buildings.push({type: 'fire', x: f.x, y: f.y, fuel: f.fuel});
	for (const k of ['hunger', 'thirst', 'heat', 'starve', 'heatDamage', 'nightsSurvived']) if (s[k] !== undefined) st[k] = s[k];
	if (s.order) st.home.order = {level: s.order.level, readyDay: s.order.readyDay};
	if (s.scene === 'cave') { st.inCave = true; st.caveKind = 'forest'; }
	if (s.scene === 'volcano') { st.inCave = true; st.caveKind = 'volcano'; }
	if (s.scene === 'house') st.interior = {id: 'test-room', level: 0, outside: {x: 1032, y: 1018}};
	h.animals.length = 0;
	for (const a of s.animals || []) {
		const hp = model.creatureHealth(a.type);
		h.animals.push(model.hostileTypes.includes(a.type)
			? {type: a.type, x: a.x, y: a.y, homeX: a.homeX ?? a.x, homeY: a.homeY ?? a.y, hp: a.hp ?? hp, dir: 0, timer: 1, step: 0}
			: {type: a.type, x: a.x, y: a.y, homeX: a.x, homeY: a.y, dir: a.dir ?? 0, timer: a.timer ?? 1, step: 0, hp: a.hp ?? (a.type === 'deer' ? 3 : 1)});
		if (a.chasing) h.animals[h.animals.length - 1].chasing = true;
	}
	h.zombies.length = 0;
	for (const z of s.zombies || []) h.zombies.push({x: z.x, y: z.y, hp: z.hp ?? 2, hit: 0});
	h.seed = s.batSeed ?? 1742;
	h.buildBats();
	h.seed = s.seed ?? 1742;
	if (s.batHp) for (const [i, hp] of s.batHp) h.bats[i].hp = hp;
	if (s.batPos) for (const [i, x, y] of s.batPos) { h.bats[i].x = x; h.bats[i].y = y; }
	if (s.invulnerable !== undefined) h.invulnerable = s.invulnerable;
	if (s.aim) h.aim = {x: s.aim[0], y: s.aim[1]};
	h.tool = model.tools.findIndex(t => t.id === (s.tool || 'hand'));
	h.sheltered = !!s.sheltered;
	h.started = true;
}
function snapshot(h, f, events) {
	const st = h.state;
	const ent = [];
	const scene = st.interior ? [] : st.inCave ? h.bats.filter(b => (b.caveKind || 'forest') === (st.caveKind || 'forest')) : null;
	if (scene) for (const b of scene) ent.push(['bat', h.bats.indexOf(b), R(b.x), R(b.y), b.hp, !!b.slowed]);
	else {
		for (const z of h.zombies) ent.push(['zombie', 0, R(z.x), R(z.y), z.hp, !!z.slowed]);
		for (const a of h.animals) ent.push([a.type, 0, R(a.x), R(a.y), a.hp, !!a.slowed, !!a.chasing, R(a.calmUntil ?? 0)]);
	}
	return {
		f, p: [R(st.player.x), R(st.player.y)], hp: st.health, inv: R(h.invulnerable), cd: R(h.actionCooldown),
		ch: h.charge ? R(h.charge.time) : null, aim: [R(h.aim.x), R(h.aim.y)], dead: h.death ? R(h.death.time) : null,
		paused: h.paused, tool: model.tools[h.tool].id,
		arrows: h.arrows.map(a => [R(a.x), R(a.y), R(a.remaining), R(a.damage), !!a.inCave]),
		ent, drops: st.drops.map(d => [d.id, d.amount, R(d.x), R(d.y), !!d.inCave]),
		xp: st.xp, level: st.level, points: st.points,
		loot: Object.fromEntries(['fang', 'fur', 'meat', 'cloth', 'bone', 'ironOre', 'trollMoss', 'stone'].map(k => [k, st.inventory[k]])),
		day: st.day, time: R(st.time), age: R(st.worldAge), inCave: !!st.inCave, room: !!st.interior,
		returns: st.wildlifeReturns.map(r => [r.animal.type, R(r.at)]),
		alien: st.alien ? [R(st.alien.x), R(st.alien.y), !!st.alien.inCave] : null,
		hunger: R(st.hunger), thirst: R(st.thirst), heat: R(st.heat), starve: R(st.starve || 0), heatDamage: R(st.heatDamage || 0),
		nights: st.nightsSurvived, home: [st.home.level, st.home.order ? st.home.order.readyDay : null],
		food: Object.fromEntries(['stew', 'cookedFish', 'roast', 'bakedPotato', 'carrot', 'banana', 'berries', 'water'].map(k => [k, st.inventory[k]])),
		caveKind: st.caveKind ?? null, menu: h.menuKind, bag: h.bagFeedback, bats: h.bats.map(b => b.hp),
		ev: events,
	};
}
function runScenario(s) {
	const h = makeHarness();
	setup(h, s.setup);
	const dt = 1 / (s.fps || 60);
	const every = s.every || 6;
	const frames = [];
	let pad = null;
	h.nowMs = 0;
	const byFrame = new Map();
	for (const e of s.events || []) { if (!byFrame.has(e.f)) byFrame.set(e.f, []); byFrame.get(e.f).push(e); }
	for (let f = 0; f < s.frames; f++) {
		h.log.length = 0;
		h.nowMs = f * dt * 1000;
		for (const e of byFrame.get(f) || []) {
			h.log.push(['input', e.do + (e.code ? ':' + e.code : '')]);
			if (e.do === 'keydown') h.keydown({code: e.code, repeat: !!e.repeat, ctrlKey: false, metaKey: false, altKey: false, preventDefault() {}});
			else if (e.do === 'keyup') h.keyup({code: e.code});
			else if (e.do === 'pad') pad = {buttons: e.buttons || [], axes: e.axes || [0, 0, 0, 0]};
			else if (e.do === 'nopad') pad = null;
			else if (e.do === 'blur') h.blurHandler();
			else if (e.do === 'menu') h.openModal(e.kind || 'pause');
			else if (e.do === 'close') h.closeModal();
			else if (e.do === 'enter_cave') h.enterCave({kind: e.kind || 'cave'});
			else if (e.do === 'rest') h.sleepUntilMorning();
			else if (e.do === 'use') h.useBagItem(e.id);
			else if (e.do === 'exit_cave') h.exitCave();
			else if (e.do === 'enter_house') h.enterHouse({id: 'test-room'});
			else if (e.do === 'leave_house') h.leaveHouse();
			else if (e.do === 'reload') h.reload();
			else if (e.do === 'save') h.save();
			else if (e.do === 'tool') h.selectTool(model.tools.findIndex(t => t.id === e.id));
			else if (e.do === 'sheltered') h.sheltered = !!e.value;
			else throw new Error('unknown event ' + e.do);
		}
		h.padState = pad ? {connected: true, buttons: Array.from({length: 17}, (_, i) => ({pressed: pad.buttons.includes(i), value: pad.buttons.includes(i) ? 1 : 0})), axes: pad.axes} : null;
		h.frameStandIn(dt);
		const events = h.log.map(x => x.join(':'));
		if (f % every === 0 || f === s.frames - 1 || events.some(e => !e.startsWith('input'))) frames.push(snapshot(h, f, events));
	}
	return {id: s.id, frames};
}

// Math.hypot answers from this V8, for the Godot port's own hypot(). Each number
// is written as its 64 IEEE bits in two 8-digit hex halves (low, high), so no
// JSON number parsing can round it.
const bits = v => { const b = Buffer.alloc(8); b.writeDoubleLE(v); return [b.readUInt32LE(0).toString(16).padStart(8, '0'), b.readUInt32LE(4).toString(16).padStart(8, '0')]; };
function hypotSamples() {
	let seed = 99;
	const r = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
	const out = [];
	for (let i = 0; i < 400; i++) {
		const a = (r() - 0.5) * Math.pow(10, r() * 6 - 1), b = (r() - 0.5) * Math.pow(10, r() * 6 - 1);
		out.push([a, b, Math.hypot(a, b)]);
	}
	out.push([0, 0, Math.hypot(0, 0)], [3, 4, Math.hypot(3, 4)], [-7.5, 0, Math.hypot(-7.5, 0)]);
	return out.map(t => t.map(bits));
}
// The real biomeAt, lavaAt and eruptionPhase at fixed points: every 16 px across
// the volcano, every 16 px across the desert edge and a coarse grid of the map.
function mapSamples() {
	const out = [];
	for (let y = 2880; y <= 4288; y += 16) for (let x = 3520; x <= 4928; x += 16) out.push([x, y]);
	for (let y = 1040; y <= 3120; y += 32) for (let x = 2560; x <= 4480; x += 32) out.push([x, y]);
	for (let y = 0; y < 144 * 32; y += 96) for (let x = 0; x < 192 * 32; x += 96) out.push([x + 7.25, y + 3.5]);
	return {points: out.length, biome: out.map(([x, y]) => model.biomeAt(x, y)).join(','),
		lava: out.map(([x, y]) => model.lavaAt(x, y) ? 1 : 0).join(''),
		ages: [0, 214.99, 215, 224.99, 225, 239.99, 240, 465, 1000.5].map(a => [a, model.eruptionPhase(a)])};
}
const scenarios = JSON.parse(fs.readFileSync(path.join(here, 'survival_scenarios.json'), 'utf8'));
const out = {
	about: 'Browser 0.6 survival and recovery, recorded by running the real src/ code frame by frame. Written by fixtures/browser_survival.mjs.',
	node: process.version,
	sources: {'src/game.js': sha('game.js'), 'src/model.js': sha('model.js')},
	scenarios_sha256: crypto.createHash('sha256').update(fs.readFileSync(path.join(here, 'survival_scenarios.json'))).digest('hex'),
	functions: FUNCTIONS.map(f => ({name: f.name, line: f.line, sha256: crypto.createHash('sha256').update(f.text).digest('hex')}))
		.concat([KEYDOWN, KEYUP].map(f => ({name: f.name.includes('keydown') ? 'keydown handler' : 'keyup handler', line: f.line, sha256: crypto.createHash('sha256').update(f.text).digest('hex')}))),
	statements: Object.fromEntries(Object.entries(STATEMENTS).map(([k, v]) => [k, {line: v.line}])),
	arena: ARENA,
	dt_note: 'Each scenario runs at a fixed frame time 1/fps. Inputs listed for a frame arrive before that frame.',
	item_ids: Object.keys(model.freshState().inventory),
	names: model.names,
	hypot_samples: hypotSamples(),
	map_samples: mapSamples(),
	results: scenarios.scenarios.map(runScenario),
};
// Escape every non-ASCII character so the file stays plain ASCII.
const json = JSON.stringify(out).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
fs.writeFileSync(path.join(here, 'browser_survival.json'), json + '\n');
console.log('scenarios', out.results.length, 'frames', out.results.reduce((n, r) => n + r.frames.length, 0), 'bytes', json.length,
	'sha256', crypto.createHash('sha256').update(json + '\n').digest('hex'));
