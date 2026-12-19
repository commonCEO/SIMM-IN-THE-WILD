// GAME-004E Nups recorder.
//
// Runs the browser 0.6 code itself, frame by frame, on the scenarios in
// nups_scenarios.json and writes what happened to browser_nups.json next to
// this file. The Godot tests replay every scenario with nups_rules.gd and
// compare each frame.
//
// Read-only on src/. No packages, no network. Run with Node 22:
//   node gameplay/GAME-004E/fixtures/browser_nups.mjs
//
// What is real and what is a stand-in:
// - Real, imported from src/model.js: freshState, gainXP, addItem, maxHealth,
//   bowStats, advanceTime, tickEffects, predatorIntent, creatureLoot,
//   creatureHealth, resetHostilesAfterDefeat, hostileTypes, names, tools,
//   rotateVector, dungeonSpawn, WORLD, prefabBlocked, solidBuildingAt,
//   sceneBuildings.
// - Real, copied at run time out of src/game.js as exact text (FUNCTIONS below):
//   the frame update, the key handlers, the pad reader, blocked(), addOrDrop,
//   the Nups command, scene move, follow and nest work, slowing, defeat and
//   morning, save and start, and the whole of target choice: getTarget(),
//   chooseTarget() with its lock, interact() and extraInteract(). Each must be
//   found exactly once.
// - Real, imported from src/model.js for target choice: npcData (the six NPCs
//   at their real places), dungeonCrystal, forageDefs, prefabHouse, findHouses.
// - Copied statements (STATEMENTS below), found exactly once each and run as
//   text: the HUD's per-frame target refresh (game.js:481), the cave entry and
//   exit, the house entry and exit, the per-frame call in frame(), the load
//   merge and the Nups record made on load.
// - Stand-ins: the terrain (an open meadow with one pond and one strip of sea,
//   an open cave room with one pillar), heightAt (flat), canStep (always true),
//   biomeAt ('sea' on the sea strip, 'forest' elsewhere), the resources (none,
//   unless a scenario lists some; collect() only logs), the dungeon chests
//   (none), targets inside a house (none: interiorTarget() returns null, rooms
//   are G4-18), the rainbow (never claimed), resting at camp (only logged), the
//   house exit point, boarding and landing a boat (Simm is placed on the water
//   or the shore), picking a recipe in the build menu (buildType is set), the
//   DOM, sound, notify, burst, refresh, localStorage (an in-memory string), no
//   cave bats and no wildlife, and the reload, which repeats the load steps of
//   game.js:31-43, :103 and :122 and start() at :125.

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
const hash = t => crypto.createHash('sha256').update(t).digest('hex');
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
function once(needle) {
	const at = gameText.indexOf(needle);
	if (at < 0 || gameText.indexOf(needle, at + 1) >= 0) throw new Error('not found exactly once: ' + needle.slice(0, 80));
	return at;
}
function extractFunction(name) {
	const start = once('function ' + name + '(');
	const end = matchBrace(gameText, gameText.indexOf('{', start));
	return {name, text: gameText.slice(start, end + 1), line: lineOf(gameText, start)};
}
function extractHandler(prefix) {
	const start = once(prefix);
	const open = start + prefix.length - 1;
	return {name: prefix, text: gameText.slice(open, matchBrace(gameText, open) + 1), line: lineOf(gameText, start)};
}
function statement(needle) {
	return {text: needle, line: lineOf(gameText, once(needle))};
}
// The body between the braces of a block that starts with `prefix` (which ends in '{').
function blockBody(prefix) {
	const start = once(prefix);
	const open = start + prefix.length - 1;
	return {text: gameText.slice(open + 1, matchBrace(gameText, open)), line: lineOf(gameText, start)};
}

const FUNCTIONS = ['rand', 'isOutside', 'save', 'selectTool', 'cycleTool', 'closeModal', 'respawnWildlife', 'showPickup', 'addOrDrop',
	'chooseTarget', 'getTarget', 'interact', 'extraInteract',
	'beginAction', 'endAction', 'attack', 'dropLoot', 'hitEntity', 'damagePlayer', 'beginDeath', 'updateDeath', 'spawnZombies',
	'slowed', 'moveEnemy', 'scaredByFire', 'moveAlienScene', 'alienCommand', 'updateAlien', 'updateArrows', 'update', 'readPad',
	'updatePredator', 'start', 'blocked'].map(extractFunction);
const KEYDOWN = extractHandler("window.addEventListener('keydown',e=>{");
const KEYUP = extractHandler("window.addEventListener('keyup',e=>{");
const STATEMENTS = {
	open_modal: statement('if(death)return;if(menuKind)menuSelections[menuKind]={key:menuCache[menuIndex]?.dataset.key,scroll:($(\'recipeList\')||$(\'modalContent\')).scrollTop};const previousKey=menuSelections[kind]?.key;\n  charge=null;fishing=null;paused=true;keys={};'),
	hud_target: statement('currentTarget=getTarget();'),
	enter_cave: statement("state.caveDiscovered=true;state.inCave=true;state.caveKind=t.kind==='volcano'?'volcano':'forest';state.player.x=dungeonSpawn.x;state.player.y=dungeonSpawn.y-48;charge=null;arrows.length=0;ensureDungeonChests();moveAlienScene();notify(tr('Uuri koopasaale. Väljapääs on valguskaare juures.'));save();"),
	exit_cave: statement("state.inCave=false;const exit=state.caveKind==='volcano'?WORLD.volcano:cave;state.caveKind=null;state.player.x=exit.x;state.player.y=exit.y+48;charge=null;arrows.length=0;moveAlienScene();save();"),
	enter_house: statement("state.interior={id:h.id,level:0,outside:houseExitPoint(h)};state.player.x=6*32;state.player.y=7.5*32;state.boatId=null;charge=null;arrows.length=0;canvas._pointer=null;state.shelterFound=true;"),
	leave_house: statement("const out=state.interior.outside;state.interior=null;state.player.x=out.x;state.player.y=out.y;canvas._pointer=null;save();"),
	frame_update: statement('if(!paused&&started&&assetsReady){update(dt,pad);'),
	load_merge: statement("saveVersion=saved.version||1;Object.assign(state,saved.state);\n    state.inventory={...freshState().inventory,...saved.state.inventory};\n    state.skills={...freshState().skills,...saved.state.skills};\n    state.drops=state.drops||[];state.stumpsRemoved=state.stumpsRemoved||[];\n    state.alienFollowing=state.alienFollowing??true;state.camera=((state.camera||0)%4+4)%4;state.jump=0;"),
	wildlife_load: statement("if(Array.isArray(state.wildlife)){animals.length=0;for(const a of state.wildlife){if(Number.isFinite(a.x)&&Number.isFinite(a.y)&&['rabbit','deer','fox','snowHare','arcticFox','ibex',...hostileTypes].includes(a.type)&&!water(a.x,a.y))animals.push({...a});}}"),
	alien_load: statement('if(state.alienFriend&&!state.alien)state.alien={x:state.player.x+35,y:state.player.y+25,inCave:state.inCave};'),
};

// ---------- stand-in terrain, shared with fixtures/arena.gd ----------
const ARENA = {
	pond: {x0: 1504, y0: 1088, x1: 1696, y1: 1280},
	sea: {x0: 2560, y0: 640, x1: 2880, y1: 1600},
	cave_room: {x0: 64, y0: 64, x1: 2240, y1: 1600},
	pillar: {x0: 1152, y0: 768, x1: 1216, y1: 832},
	house_exit: {x: 1032, y: 1018},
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
let cliffHintUntil=0,buildCursor=null,buildDirection=null,buildRepeatAt=0,inputMode='mouse',targetLock=null;
const pickups=[];
let aim={x:1,y:0},charge=null,invulnerable=0,damageFlash=0,death=null,fishing=null,currentTarget=null,meteorFall=null;
const particles=[],resources=[],animals=[],zombies=[],bats=[],arrows=[];
const menuSelections={};let chestOpen=null,gardenOpen=null,npcOpen=null,whaleGame=null,whaleHeld=false,worldTick=0;
const canvas={_pointer:null,focus(){}};
let sheltered=false, nowMs=0, padState=null, stored=null, padReadAt=0;
const log=[];
const document={hidden:false,activeElement:null};
const performance={now:()=>nowMs};
const navigator={getGamepads:()=>padState?[padState]:[]};
const localStorage={setItem(k,v){stored=v;log.push(['save']);},getItem(){return stored;}};
const inRect=(r,x,y)=>x>=r.x0&&x<r.x1&&y>=r.y0&&y<r.y1;
function water(x,y){return inRect(ARENA.pond,x,y)||inRect(ARENA.sea,x,y);}
function biomeAt(x,y){return inRect(ARENA.sea,x,y)?'sea':'forest';}
function heightAt(){return 0;}
function dungeonBlocked(x,y){const r=ARENA.cave_room,p=ARENA.pillar;return x<r.x0||y<r.y0||x>r.x1||y>r.y1||(x>=p.x0&&x<p.x1&&y>=p.y0&&y<p.y1);}
function worldItems(){return sceneBuildings(state);}
function isSheltered(){return sheltered;}
function canStep(){return true;}
const DOM=new Proxy(function(){},{get:(t,k)=>k==='textContent'?'':k===Symbol.toPrimitive?()=>'':DOM,set:()=>true,apply:()=>DOM});
const $=()=>DOM;
function tr(s,...v){return Array.isArray(s)?s.reduce((a,p,i)=>a+p+(i<v.length?v[i]:''),''):s;}
function notify(m){log.push(['notify',m]);}
function sound(id){log.push(['sound',id]);}
function burst(){}
function refresh(){}
function updateHUD(){${STATEMENTS.hud_target.text}}
function updateQuestTracker(){}
function regrowResources(){}
function tickRainbow(){return false;}
function finishHouseOrder(){}
function eruptionPhase(){return 'calm';}
function lavaAt(){return false;}
function lakeWaterNear(){return false;}
function ensureDungeonChests(){return [];}
function houseExitPoint(){return {x:ARENA.house_exit.x,y:ARENA.house_exit.y};}
function recoverShorePosition(){}
function openModal(kind){${STATEMENTS.open_modal.text}menuKind=kind;log.push(['menu',kind]);}
function openMain(){openModal('bag');}
function eat(){log.push(['eat']);}
function jump(){log.push(['jump']);}
function buildPoint(){return {x:state.player.x,y:state.player.y};}
function place(){log.push(['place',buildType]);}
function interiorTarget(){return null;}
function claimRainbow(){return false;}
function sleepUntilMorning(){log.push(['rest']);}
function gardenDescription(){return '';}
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
function collect(r){log.push(['collect',r.type]);}
function changeLanguage(){}
let cameraZoom=1;
const workbenchKinds=[];
const names=localNames, tools=localTools;
${FUNCTIONS.map(f => f.text).join('\n')}
const keydown=e=>${KEYDOWN.text};
const keyup=e=>${KEYUP.text};
function frameStandIn(dt){const pad=readPad();${STATEMENTS.frame_update.text}}}
function enterCave(t){${STATEMENTS.enter_cave.text}}
function exitCave(){${STATEMENTS.exit_cave.text}}
function enterHouse(h){${STATEMENTS.enter_house.text}notify(tr('Sinu kodu. Puhka voodis või sisusta tuba.'));finishHouseOrder();save();}
function leaveHouse(){${STATEMENTS.leave_house.text}}
function reload(){
 const saved=JSON.parse(stored);const fresh=freshState();for(const k of Object.keys(state))delete state[k];Object.assign(state,fresh);
 state.player={x:base.x,y:base.y+64,face:1,walk:0};
 ${STATEMENTS.load_merge.text}
 saveFound=true;started=false;paused=false;elapsed=0;keys={};tool=0;buildType=null;actionCooldown=0;autosave=0;padPrevious={};menuKind=null;
 aim={x:1,y:0};charge=null;invulnerable=0;damageFlash=0;death=null;fishing=null;currentTarget=null;meteorFall=null;canvas._pointer=null;worldTick=0;targetLock=null;
 zombies.length=0;arrows.length=0;pickups.length=0;
 ${STATEMENTS.wildlife_load.text}
 ${STATEMENTS.alien_load.text}
 start();
}
return {
 get state(){return state;},
 animals, zombies, bats, log, resources,
 get currentTarget(){return currentTarget;}, get actionCooldown(){return actionCooldown;}, set tool(v){tool=v;},
 get aim(){return aim;}, set aim(v){aim=v;},
 get death(){return death;}, get paused(){return paused;}, get menuKind(){return menuKind;},
 get buildType(){return buildType;}, set buildType(v){buildType=v;},
 get meteorFall(){return meteorFall;}, get started(){return started;}, set started(v){started=v;},
 set nowMs(v){nowMs=v;}, set padState(v){padState=v;},
 keydown, keyup, frameStandIn, enterCave, exitCave, enterHouse, leaveHouse, reload, closeModal, openModal, save, slowed,
};`;

const localNames = model.names, localTools = model.tools;
const makeHarness = () => new Function('freshState', 'gainXP', 'addItem', 'maxHealth', 'bowStats', 'advanceTime', 'tickEffects', 'predatorIntent',
	'creatureLoot', 'creatureHealth', 'resetHostilesAfterDefeat', 'hostileTypes', 'localNames', 'localTools', 'rotateVector', 'dungeonSpawn', 'WORLD',
	'ARENA', 'STACK_SIZE', 'usePotion', 'prefabBlocked', 'solidBuildingAt', 'sceneBuildings',
	'npcData', 'dungeonCrystal', 'forageDefs', 'prefabHouse', 'findHouses', harnessText)(
	model.freshState, model.gainXP, model.addItem, model.maxHealth, model.bowStats, model.advanceTime, model.tickEffects, model.predatorIntent,
	model.creatureLoot, model.creatureHealth, model.resetHostilesAfterDefeat, model.hostileTypes, localNames, localTools, model.rotateVector,
	model.dungeonSpawn, model.WORLD, ARENA, model.STACK_SIZE, model.usePotion, model.prefabBlocked, model.solidBuildingAt, model.sceneBuildings,
	model.npcData, model.dungeonCrystal, model.forageDefs, model.prefabHouse, model.findHouses);

// ---------- scenario runner ----------
const R = v => Math.round(v * 1e9) / 1e9;
// A double as its 64 IEEE bits: 16 hex digits, low word first, then high word.
// No JSON number parsing can round it.
const bits = v => { const b = Buffer.alloc(8); b.writeDoubleLE(v); return b.readUInt32LE(0).toString(16).padStart(8, '0') + b.readUInt32LE(4).toString(16).padStart(8, '0'); };

function setup(h, s) {
	const st = h.state;
	st.player = {x: s.player[0], y: s.player[1], face: 1, walk: 0};
	st.meteorArrived = s.meteorArrived ?? true;
	st.shelterFound = true; st.caveDiscovered = true;
	st.tools = ['hand', 'axe', 'pickaxe', 'torch'];
	Object.assign(st.skills, s.skills || {});
	if (s.time !== undefined) st.time = s.time;
	if (s.day !== undefined) st.day = s.day;
	if (s.bagSlots !== undefined) st.bagSlots = s.bagSlots;
	if (s.effects) st.effects = Object.assign({}, s.effects);
	for (const [k, v] of Object.entries(s.inventory || {})) st.inventory[k] = v;
	if (s.scene === 'cave') { st.inCave = true; st.caveKind = 'forest'; }
	if (s.alien && s.friend !== false) {
		st.alienFriend = true; st.alienFollowing = s.alien.following;
		st.alien = {x: s.alien.x, y: s.alien.y, inCave: s.alien.scene ? s.alien.scene === 'cave' : s.scene === 'cave'};
	}
	for (const [tx, ty] of s.nests || []) st.buildings.push({type: 'nest', x: tx, y: ty});
	h.resources.length = 0;
	for (const [type, x, y] of s.resources || []) h.resources.push({type, x, y, alive: true, inCave: false});
	for (const d of s.drops || []) st.drops.push({...d});
	if (s.tool !== undefined) h.tool = s.tool;
	h.animals.length = 0; h.zombies.length = 0; h.bats.length = 0;
	h.aim = {x: s.aim[0], y: s.aim[1]};
	h.started = true;
}
function snapshot(h, f, events) {
	const st = h.state, a = st.alien;
	return {
		f, alien: a ? [R(a.x), R(a.y), !!a.inCave] : null, friend: !!st.alienFriend, following: st.alienFollowing ?? null,
		work: R(st.alienWork ?? 0), meteor: !!st.meteorArrived, fall: h.meteorFall ? R(h.meteorFall.time) : null,
		star: st.inventory.star, berries: st.inventory.berries,
		drops: st.drops.map(d => [d.id, d.amount, R(d.x), R(d.y), !!d.inCave, d.caveKind, d.room, R(d.expires)]),
		xp: st.xp, level: st.level, points: st.points, paused: h.paused, menu: h.menuKind, build: h.buildType,
		dead: h.death ? R(h.death.time) : null, day: st.day, time: R(st.time), inCave: !!st.inCave, caveKind: st.caveKind,
		room: st.interior ? st.interior.id : null, boat: st.boatId, health: st.health,
		target: h.currentTarget ? [h.currentTarget.kind, R(h.currentTarget.x), R(h.currentTarget.y)] : null, cool: R(h.actionCooldown), ev: events,
	};
}
function runScenario(s) {
	const h = makeHarness();
	setup(h, s.setup);
	const dt = 1 / s.fps;
	const frames = [], track = [];
	let pad = null, last = {p: null, aim: null, a: null};
	const byFrame = new Map();
	for (const e of s.events) { if (!byFrame.has(e.f)) byFrame.set(e.f, []); byFrame.get(e.f).push(e); }
	for (let f = 0; f < s.frames; f++) {
		h.log.length = 0;
		h.nowMs = f * dt * 1000;
		const st = h.state;
		for (const e of byFrame.get(f) || []) {
			h.log.push(['input', e.do + (e.code ? ':' + e.code : '')]);
			if (e.do === 'keydown') h.keydown({code: e.code, repeat: !!e.repeat, ctrlKey: false, metaKey: false, altKey: false, preventDefault() {}});
			else if (e.do === 'keyup') h.keyup({code: e.code});
			else if (e.do === 'pad') pad = {buttons: e.buttons, axes: e.axes};
			else if (e.do === 'menu') h.openModal(e.kind);
			else if (e.do === 'close') h.closeModal();
			else if (e.do === 'enter_cave') h.enterCave({kind: e.kind === 'volcano' ? 'volcano' : 'cave'});
			else if (e.do === 'exit_cave') h.exitCave();
			else if (e.do === 'enter_house') h.enterHouse({id: 'test-room'});
			else if (e.do === 'leave_house') h.leaveHouse();
			else if (e.do === 'save') h.save();
			else if (e.do === 'reload') h.reload();
			else if (e.do === 'hurt') st.health = 0;
			else if (e.do === 'build') h.buildType = 'fire';
			else if (e.do === 'board') { h.state.boatId = 'boat-1'; h.state.player.x = e.x; h.state.player.y = e.y; }
			else if (e.do === 'land') { h.state.boatId = null; h.state.player.x = e.x; h.state.player.y = e.y; }
			else if (e.do === 'forget_following') delete h.state.alienFollowing;
			else if (e.do === 'forget_alien') h.state.alien = null;
			else if (e.do === 'take') for (const [k, v] of Object.entries(e.items)) st.inventory[k] = v;
			else throw new Error('unknown event ' + e.do);
		}
		h.padState = pad ? {connected: true, buttons: Array.from({length: 17}, (_, i) => ({pressed: pad.buttons.includes(i), value: pad.buttons.includes(i) ? 1 : 0})), axes: pad.axes} : null;
		h.frameStandIn(dt);
		// The exact end-of-frame values the Godot replay needs, only when they change.
		const p = h.state.player, a = h.state.alien;
		const now = {p: bits(p.x) + bits(p.y), aim: bits(h.aim.x) + bits(h.aim.y), a: a ? bits(a.x) + bits(a.y) : ''};
		const entry = [f];
		for (const k of ['p', 'aim', 'a']) entry.push(now[k] !== last[k] ? now[k] : 0);
		if (f === 0 || entry.slice(1).some(v => v !== 0)) track.push(entry);
		last = now;
		const events = h.log.map(x => x.join(':'));
		if (f % s.every === 0 || f === s.frames - 1 || events.some(e => !e.startsWith('input'))) frames.push(snapshot(h, f, events));
	}
	return {id: s.id, track, frames};
}

// slowed() (game.js:474) on a table of cases, straight from the browser function.
function slowedProbes() {
	const out = [];
	for (const frost of [0, 1]) for (const friend of [true, false]) for (const following of [true, false])
		for (const [simmCave, alienCave] of [[false, false], [true, true], [false, true], [true, false]])
			for (const d of [0, 99.99, 100, 159.99, 160]) {
				const h = makeHarness(), st = h.state;
				st.skills.star = 1; st.skills.frost = frost; st.inCave = simmCave;
				st.alienFriend = friend; st.alienFollowing = following;
				st.alien = {x: 1000, y: 1000, inCave: alienCave};
				const e = {x: 1000 + d * 0.6, y: 1000 + d * 0.8};
				out.push({frost, friend, following, simmCave, alienCave, e: [bits(e.x), bits(e.y)], slowed: h.slowed(e)});
			}
	return out;
}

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

const scenarioFile = path.join(here, 'nups_scenarios.json');
const scenarios = JSON.parse(fs.readFileSync(scenarioFile, 'utf8'));
const out = {
	about: 'Browser 0.6 Nups, recorded by running the real src/ code frame by frame. Written by fixtures/browser_nups.mjs.',
	node: process.version,
	sources: {'src/game.js': sha('game.js'), 'src/model.js': sha('model.js')},
	scenarios_sha256: hash(fs.readFileSync(scenarioFile)),
	functions: FUNCTIONS.map(f => ({name: f.name, line: f.line, sha256: hash(f.text)}))
		.concat([KEYDOWN, KEYUP].map(f => ({name: f.name.includes('keydown') ? 'keydown handler' : 'keyup handler', line: f.line, sha256: hash(f.text)}))),
	statements: Object.fromEntries(Object.entries(STATEMENTS).map(([k, v]) => [k, {line: v.line, sha256: hash(v.text)}])),
	arena: ARENA,
	dt_note: 'Each scenario runs at a fixed frame time 1/fps. Inputs listed for a frame arrive before that frame. track rows are [frame, Simm x and y, aim x and y, Nups x and y] as IEEE bits, 0 when unchanged since the row before.',
	item_ids: Object.keys(model.freshState().inventory),
	names: model.names,
	hypot_samples: hypotSamples(),
	slowed_probes: slowedProbes(),
	results: scenarios.scenarios.map(runScenario),
};
// Escape every non-ASCII character so the file stays plain ASCII.
const json = JSON.stringify(out).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
fs.writeFileSync(path.join(here, 'browser_nups.json'), json + '\n');
console.log('scenarios', out.results.length, 'snapshots', out.results.reduce((n, r) => n + r.frames.length, 0),
	'track rows', out.results.reduce((n, r) => n + r.track.length, 0), 'bytes', json.length + 1, 'sha256', hash(json + '\n'));
