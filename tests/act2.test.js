/**
 * The Night of the Masks: the lift, the black slips and what the notebook makes of them, what the help says about it, the Midnight Clock,
 * the peace of the Steeped, the finale of a solved case, the guest book, and room 22. That whoever stays below plays the night of 24 December,
 * and that whoever does what "What now?" says gets to the best ending.
 */
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { cameraFor } from '../web/js/sim/camera.js';
import { find } from '../web/js/sim/building.js';
import { DIFFICULTIES } from '../web/js/sim/difficulty.js';
import { left } from '../web/js/sim/case.js';
import { cluesOf, hasNotebook, marksOf, namesLeft, slipsIn, slipsWanted, struckOut } from '../web/js/sim/evidence.js';
import { ahead, distance, settle } from '../web/js/sim/geometry.js';
import { caseHelp, tasks, wayTo } from '../web/js/sim/help.js';
import { isTrue } from '../web/js/sim/notebook.js';
import { Asker } from './asker.js';
import { Bot, SKILL } from './bot.js';
import { arranged, check, checkSaved, createGame, hold, names, playToTheEnd, press, sounds, thingIn, types, world } from './driver.js';

const { columns, clock, facts, spots, finale } = world.case, COLUMNS = columns.map(({ id }) => id);
const copy = value => JSON.parse(JSON.stringify(value));
const ui = (state, cmd, more) => press(state, { ui: { cmd, ...more } });
const through = state => { const events = []; while (state.mode === 'dialogue') events.push(...ui(state, 'next')); return events; };
const roomOf = spot => find(world, spot).room;

/** Jhon in front of a thing, with nobody else there, nothing said by triggers, and the flags given. */
function at(id, { flags = [], change = () => {}, seed = 1, difficulty = 'normal' } = {}) {
  const { room, thing } = find(world, id), door = world.rooms[room].doors.includes(thing);
  return arranged(state => {
    const pos = door ? ahead(thing.pos, thing.yaw, 0.6) : [thing.pos[0], thing.pos[1]];
    Object.assign(state, { room, difficulty, camera: cameraFor(world.rooms[room], pos, world.rooms[room].cameras[0].id), enemies: state.enemies.filter(e => e.room !== room) });
    state.player.pos = pos;
    for (const { kind, id: trigger } of world.rooms[room].interact) if (kind === 'trigger') state.flags[`done:${trigger}`] = true;
    for (const flag of flags) state.flags[flag] = true;
    change(state);
  }, seed);
}
/** The place in a room that is furthest from a point. */
function farthest(room, from) {
  const [w, d] = world.rooms[room].size, isFree = p => { const free = settle(world.rooms[room], p, 0.35); return free && distance(free, p) < 1e-6; };
  const places = Array.from({ length: 400 }, (_, i) => [0.4 + (w - 0.8) * (i % 20) / 19, 0.4 + (d - 0.8) * Math.floor(i / 20) / 19]).filter(isFree);
  return places.reduce((best, p) => (distance(p, from) > distance(best, from) ? p : best));
}
/** Takes the slip at a place. He has been upstairs. */
function read(state, spot) {
  const { room, pos } = find(world, spot).thing;
  if (!hasNotebook(state)) state.visited.push('corridor');
  Object.assign(state, { room, camera: cameraFor(world.rooms[room], pos, world.rooms[room].cameras[0].id), enemies: [], mode: 'play' });
  state.player.pos = [pos[0], pos[1]];
  for (const { kind, id } of world.rooms[room].interact) if (kind === 'trigger') state.flags[`done:${id}`] = true;
  press(state);
  assert.deepEqual(state.prompt, { kind: 'slip', id: spot });
  return press(state, { use: true });
}
/** At the clock with the rings turned to these names. */
function said(state, guess) {
  if (state.mode === 'play') press(state, { use: true });
  assert.equal(state.mode, 'accuse');
  for (const [column, option] of Object.entries(guess)) if (!state.case.lit.includes(column)) ui(state, 'turn', { column, option });
  return ui(state, 'accuse');
}
const other = (column, option, i = 1) => { const list = columns.find(({ id }) => id === column).options.map(({ id }) => id); return list[(list.indexOf(option) + i) % 6]; };
const wrongOf = answer => Object.fromEntries(COLUMNS.map(column => [column, other(column, answer[column])]));

// ------------------------------------------------------------------------------------------------------- whoever stays below

/** Nights played in the main version, commit 5dd9c19, by its own test player with seeds from 40 on: ending, difficulty, player, steps, fingerprint of
 *  the events of every step and of every tenth state. A change that is meant for the old part needs
 *  new ones. How much of the help was opened does not count: that is no part of the night. Numbers count to the thousandth: the last digits of a sine differ from one processor to the next. */
const BEFORE = [
  ['ring', 'normal', 'steady', 27853, 'e4e27dc9658060fb'],
  ['rescued', 'relaxed', 'average', 27624, '757777c31fa2b846'],
  ['late', 'hard', 'clumsy', 46519, '4a99c6684565c248'],
  ['ring', 'relaxed', 'steady', 26953, '54a75b1cb4b33c6b'],
  ['rescued', 'hard', 'average', 28399, '2413afaa830484b9'],
  ['late', 'normal', 'clumsy', 37113, '52bad594d897f703'],
];
const toThousandths = (_, value) => (typeof value === 'number' ? Math.round(value * 1000) / 1000 : value);

test('whoever never takes the lift plays the night of 24 December, to the last step', () => {
  /** Lines that have been changed since: he also mentions the lift at the pump, and Christoph calls out. */
  const then = { [world.dialogue.pump_on.lines[0].text]: 'The pipes are awake. Now the valves.', "Jhon! They're moving now.": "Jhon. They're moving now." };
  const isNew = ({ type, name, text, door }) => type === 'prompt' || /olivia|lift_ride/.test(name) || (type === 'unlock' && door === 'lobby_corridor') || text === world.olivia.met;
  BEFORE.forEach(([ending, difficulty, skill, steps, fingerprint], i) => {
    const hash = createHash('sha1');
    let n = 0;
    const { state, visits } = playToTheEnd(new Bot(40 + i, { ending, skill }), 40 + i, { difficulty, watch(now, events) {
      if (n % 10 === 0) {
        const foes = now.enemies.filter(({ room }) => types.ROOMS.includes(room));
        hash.update(JSON.stringify([now.player, now.companion, now.stalker, foes, now.inventory, now.storage, now.supplies, now.hints, now.rngState], toThousandths));
      }
      hash.update(JSON.stringify(events.filter(e => !isNew(e)).map(e => (then[e.text] ? { ...e, text: then[e.text] } : e)), toThousandths));
      n++;
    } });
    assert.deepEqual([ending, difficulty, skill, n, hash.digest('hex').slice(0, 16)], [ending, difficulty, skill, steps, fingerprint]);
    assert.ok(![...visits].some(room => types.ACT2_ROOMS.includes(room)) && !hasNotebook(state));
    assert.deepEqual([state.journal, state.case.found], [[], []], 'nothing of the case');
  });
});

test('before he has been upstairs there is no notebook to open and no slip to be seen, and stepping out of the lift he has it', () => {
  for (const together of [false, true]) {
    const state = at('lobby_corridor', { flags: ['pump_on', ...(together ? ['rescued'] : [])], change: s => { if (together) Object.assign(s.companion, { state: 'follow', room: 'lobby', pos: [2, 6] }); } });
    assert.deepEqual(Object.keys(world.rooms).flatMap(room => slipsIn(world, state, room)), []);
    ui(state, 'notebook');
    assert.equal(state.mode, 'play');
    press(state, { use: true });
    press(state, { use: true });
    const events = hold(state, 3, {}, s => s.mode === 'play' && s.room === 'corridor');
    assert.deepEqual(names(events, 'journal').map(({ id }) => id), ['visited:corridor']);
    events.push(...hold(state, 1));
    const said = together ? names([...events, ...through(state)], 'dialogue').map(({ id }) => id)[0] : state.subtitles.id;
    assert.equal(said, together ? 'upstairs_together' : 'upstairs');
    assert.equal(Object.keys(world.rooms).flatMap(room => slipsIn(world, state, room)).length, 9);
    if (state.mode === 'dialogue') through(state);
    const opens = together ? hold(state, 1, {}, one => one.mode === 'notebook') : ui(state, 'notebook');      // with Christoph beside him it opens by itself
    assert.ok(together || sounds(opens).includes('notebook_open'));
    assert.equal(state.mode, 'notebook');
  }
});

// --------------------------------------------------------------------------------------------------------------- the lift

test('the lift stands still until the pump runs, then it opens from both sides, and a save from before it was built knows it too', () => {
  for (const older of [false, true]) {
    const state = at('lobby_corridor', { change: s => { if (older) for (const id of ['lobby_corridor', 'corridor_lobby']) delete s.doors[id]; } });
    press(state);
    assert.deepEqual(state.prompt, { kind: 'door', id: 'lobby_corridor' });
    assert.match(names(press(state, { use: true }), 'locked')[0].text, /water pressure/);
    state.flags.pump_on = true;
    const events = press(state);
    assert.equal(names(events, 'unlock').length, 1, 'it comes by itself');
    assert.ok(sounds(events).includes('lift_ride') && state.doors.lobby_corridor && state.doors.corridor_lobby);
    assert.ok(!hold(state, 2).some(({ type }) => type === 'unlock'), 'once');
    assert.ok(sounds(press(state, { use: true })).includes('lift_ride'), 'the sound of its door');
    hold(state, 3, {}, s => s.mode === 'play');
    assert.equal(state.room, 'corridor');
  }
});

test('the doorman lets in whoever holds the hare, and the hare stays in the pocket', () => {
  const state = at('corridor_ballroom');
  press(state);
  assert.match(names(press(state, { use: true }), 'locked')[0].text, /masks only/);
  state.keyItems.push('hare_mask');
  assert.ok(sounds(press(state, { use: true })).includes('doorman_bow'));
  assert.deepEqual(state.keyItems, ['hare_mask']);
});

test('the safe: numbers that stay as he has set them, also in a save that does not know it yet', () => {
  const state = at('direction_safe', { change: s => { delete s.puzzles.safe; } }), { solution } = world.puzzles.safe;
  press(state);
  press(state, { use: true });
  assert.deepEqual([state.mode, state.puzzles.safe.values], ['puzzle', [0, 0, 0]]);
  assert.ok(sounds(ui(state, 'set', { index: 0, value: 4 })).includes('safe_dial'));
  ui(state, 'set', { index: 1, value: 99 });
  assert.equal(names(ui(state, 'confirm'), 'puzzle_wrong').length, 1);
  ui(state, 'close');
  press(state, { use: true });
  assert.deepEqual(state.puzzles.safe.values, [4, 9, 0], 'nothing is lost by a wrong try or by stepping back');
  solution.forEach((value, index) => ui(state, 'set', { index, value }));
  assert.ok(sounds(ui(state, 'confirm')).includes('safe_open'));
  assert.ok(state.flags.mask_taken && state.keyItems.includes('hare_mask'));
});

// ------------------------------------------------------------------------------------------------- the slips and the notebook

test('a black slip on Relaxed: read once, written down, its names struck out, and the notebook lies open until he closes it', () => {
  const state = arranged(s => { s.visited.push('corridor'); s.difficulty = 'relaxed'; }), spot = ['office', 'dining', 'gallery'].flatMap(room => slipsIn(world, state, room))[0].id;
  const events = read(state, spot), [slip] = names(events, 'slip'), written = `slip:${slip.fact}`;
  assert.deepEqual(events.map(({ type }) => type).filter(type => ['slip', 'journal', 'strike', 'mode'].includes(type)).filter((type, i, all) => type !== all[i - 1]), ['slip', 'journal', 'strike', 'mode']);
  assert.ok(sounds(events).includes('slip_open'));
  assert.deepEqual([slip.spot, state.case.found, state.mode, state.prompt], [spot, [slip.fact], 'notebook', null]);
  const { yes, no, title } = facts.find(({ id }) => id === slip.fact);
  assert.ok(slip.title === title && [yes, no].some(({ text, means }) => text === slip.text && means === slip.means));
  assert.deepEqual([state.journal.at(-1), state.notebook.fresh.at(-1)], [written, written], 'a slip is the newest line, so its text comes first');
  const struck = names(events, 'strike').map(({ column, option, fact }) => ({ column, option, fact }));
  assert.ok(struck.length >= 2 && struck.every(({ fact }) => fact === slip.fact));
  assert.deepEqual(state.notebook.struck, struck);
  const { time } = state;
  assert.deepEqual(hold(state, 1, { move: 1, use: true }).filter(({ type }) => type !== 'sound'), []);
  assert.deepEqual([state.time, state.mode], [time, 'notebook'], 'it stays until he presses its button');
  ui(state, 'close');
  assert.deepEqual([state.mode, state.notebook.fresh, state.notebook.struck], ['play', [], []]);
  assert.ok(state.prompt?.kind !== 'slip', 'and the slip is gone');
});

test('nine slips on Relaxed, in any order: every name is struck out once, with a reason, and one glows in each column', () => {
  for (let seed = 1; seed <= 40; seed++) {
    const state = arranged(s => { s.difficulty = 'relaxed'; }, seed), order = Object.values(state.case.spots).sort((a, b) => (a + seed) % 7 - (b + seed) % 7 || (seed % 2 ? 1 : -1) * a.localeCompare(b)), struck = [], glowing = [];
    for (const [i, spot] of order.entries()) {
      const events = read(state, spot);
      struck.push(...names(events, 'strike').map(({ column, option }) => `${column} ${option}`));
      glowing.push(...names(events, 'column').map(({ column, option }) => [column, option]));
      assert.equal(state.case.found.length, i + 1);
      check(state);
      ui(state, i % 2 ? 'close' : 'notebook');
    }
    assert.equal(new Set(struck).size, struck.length, 'once');
    assert.equal(struck.length, 15);
    assert.deepEqual(Object.fromEntries(glowing), state.case.answer);
    assert.equal(glowing.length, 3);
    assert.deepEqual(namesLeft(world, state), Object.fromEntries(Object.entries(state.case.answer).map(([column, option]) => [column, [option]])));
    assert.equal(Object.values(struckOut(world, state)).flatMap(Object.values).filter(reasons => reasons.length > 0).length, 15);
    assert.deepEqual([slipsWanted(world, state), Object.keys(world.rooms).flatMap(room => slipsIn(world, state, room))], [[], []]);
  }
});

test('on a table with other things the slip comes first, and then the others are there', () => {
  const state = arranged(s => { s.visited.push('corridor'); }), { thing } = find(world, 'spot_tower'), list = thingIn('tower', 'tower_list');
  Object.assign(state, { room: 'tower', camera: 'c1', enemies: [] });
  state.player.pos = [1, list.pos[1]];
  press(state);
  assert.ok(distance(state.player.pos, list.pos) < distance(state.player.pos, thing.pos));
  assert.equal(state.prompt.id, 'spot_tower');
  press(state, { use: true });
  ui(state, 'close');
  assert.equal(state.prompt.id, 'tower_list');
});

test('the notebook opens and closes with one button, not while he is held', () => {
  const state = arranged(s => { s.enemies = []; s.visited.push('corridor'); });
  assert.ok(sounds(ui(state, 'notebook')).includes('notebook_open'));
  assert.equal(state.mode, 'notebook');
  ui(state, 'notebook');
  assert.equal(state.mode, 'play');
  const foe = { ...createGame(world, 1).enemies[0], room: 'lobby', pos: [6.5, 2.4], state: 'bite', anim: 'bite', timer: 2 };
  Object.assign(state, { enemies: [foe] });
  state.player.heldBy = foe.id;
  ui(state, 'notebook');
  assert.equal(state.mode, 'play');
});

test('Jhon writes one line about each thing that he learns of the case, once, and in the order in which it happens', () => {
  const lines = [], seen = new Set();
  const { state } = playToTheEnd(new Bot(6, { ending: 'midnight', tour: true, wrong: 1 }), 6, { watch(now, events) {
    for (const { id, text } of names(events, 'journal')) {
      assert.ok(!seen.has(id), `${id} is written once`);
      seen.add(id);
      lines.push(id);
      assert.equal(text, world.notebook.journal.find(line => line.id === id)?.text ?? names(events, 'slip')[0].means);
    }
  } });
  assert.deepEqual(state.journal, lines);
  const missing = world.notebook.journal.map(({ id }) => id).filter(id => !seen.has(id));
  assert.deepEqual(missing, ['call_4'], 'who comes up with Christoph is not rung up');
  assert.equal(lines.filter(id => id.startsWith('slip:')).length, 9);
});

// ---------------------------------------------------------------------------------------------------- what the help says about it

test('"What now?" offers the case from the running pump until it is solved, after everything else, but first upstairs', () => {
  const ids = (room, flags, change = () => {}) => tasks(world, arranged(s => {
    s.room = room;
    for (const flag of flags) s.flags[flag] = true;
    for (const door of Object.keys(s.doors)) if (/lobby|corridor|gallery_treatment/.test(door)) s.doors[door] = true;
    change(s);
  })).map(({ id, night }) => (night ? `night: ${id}` : id));
  const way = ['call_1', 'gallery_key_taken', 'cabinet_open', 'fuse_taken', 'escaped'], up = s => { s.visited.push('corridor'); };
  assert.deepEqual(ids('lobby', []), ['phone']);
  assert.deepEqual(ids('treatment', way), ['pump']);
  way.push('pump_on');
  assert.deepEqual(ids('lobby', way), ['valves', 'night: lift']);
  assert.deepEqual(ids('corridor', way, up), ['night: call_4', 'valves']);
  assert.deepEqual(ids('corridor', [...way, 'call_4'], up), ['night: house_book', 'valves']);
  way.push('flask_filled', 'pool_drained', 'rescued', 'call_4');
  assert.deepEqual(ids('lobby', way, up), ['desk', 'ring', 'night: house_book']);
  const all = s => { up(s); s.notes.push('house_book', 'dance_card', 'patient_card'); s.case.found = facts.map(({ id }) => id); };
  assert.deepEqual(ids('corridor', way, all), ['night: safe', 'desk', 'ring'], 'enough slips: only the ballroom is shut');
  assert.deepEqual(ids('corridor', [...way, 'mask_taken', 'ring_found'], s => { all(s); s.keyItems.push('hare_mask'); }), ['night: accuse', 'desk']);
  assert.deepEqual(ids('corridor', [...way, 'mask_taken', 'case_solved'], all), ['desk', 'ring']);
  assert.deepEqual(ids('station', [...way, 'car_started'], up), ['hold']);
  const [near] = tasks(world, arranged(s => { up(s); s.room = 'surgery'; s.notes.push('house_book'); for (const flag of [...way, 'mask_taken']) s.flags[flag] = true; for (const door of Object.keys(s.doors)) s.doors[door] = true; }));
  assert.ok(near.night && spots.some(({ id }) => id === near.id) && near.thing.step, 'slips are offered, too, with the words for the place');
});

test('there is a way to everything that the help offers, at every moment of a night, and room 22 is never mentioned', () => {
  for (const [seed, options] of [[1, { ending: 'midnight', tour: true }], [2, { ending: 'peace', early: true, wrong: 2 }]]) {
    let last = '', offered = 0;
    playToTheEnd(new Bot(seed, options), seed, { watch(now) {
      if (now.ending || now.mode !== 'play' || now.finale) return;
      const all = tasks(world, now), key = `${now.room} ${all.map(({ id }) => id)}`;
      if (key === last) return;
      last = key;
      for (const { id, room, thing, night } of all) {
        assert.ok(thing && room !== 'room22', id);
        if (night) wayTo(world, now, room).reduce((from, door) => { assert.equal(find(world, door.id).room, from); return door.to; }, now.room);
        if (night) offered++;
      }
    } });
    assert.ok(offered > 20, `${offered}`);
  }
});

test('a slip is offered only while its column has more than one name, and the key to the tower only for the slip up there', () => {
  let asked = 0, spared = 0;
  for (let seed = 1; seed <= 60; seed++) {
    const state = arranged(() => {}, seed), order = Object.entries(state.case.spots).sort(([a], [b]) => (a.length * seed) % 5 - (b.length * seed) % 5);
    for (const [fact] of order) {
      const wanted = slipsWanted(world, state).map(({ id }) => id), { column } = facts.find(({ id }) => id === fact);
      assert.equal(wanted.includes(state.case.spots[fact]), left(world, cluesOf(world, state))[column].length > 1, fact);
      if (wanted.includes(state.case.spots[fact])) asked++;
      else spared++;
      state.case.found.push(fact);
    }
  }
  assert.ok(asked > 400 && spared > 40, `${asked} and ${spared}`);
  const tower = state => Object.keys(state.case.spots).find(fact => state.case.spots[fact] === 'spot_tower');
  const state = arranged(s => {
    Object.assign(s, { room: 'laundry', visited: ['corridor'], notes: ['house_book', 'dance_card', 'patient_card'] });
    Object.assign(s.flags, { pump_on: true, rescued: true, ring_found: true, mask_taken: true });
    s.case.found = facts.map(({ id }) => id).filter(fact => fact !== tower(s));
  });
  const open = left(world, cluesOf(world, state))[facts.find(({ id }) => id === tower(state)).column].length > 1;
  assert.equal(tasks(world, state)[0].id === 'tower_key', open);
});

// -------------------------------------------------------------------------------------------------------- Herr Glocke upstairs

test('Herr Glocke comes in through every door of the new rooms and finds his way in them, and stays away from room 22 and the tower', () => {
  const { safeRooms } = world.stalker;
  assert.ok(['room22', 'tower'].every(room => safeRooms.includes(room)));
  for (const room of types.ACT2_ROOMS.filter(id => !safeRooms.includes(id))) for (const door of world.rooms[room].doors.filter(({ to }) => !safeRooms.includes(to))) {
    const { room: outside } = find(world, door.toDoor), pos = farthest(room, door.pos);
    const state = arranged(s => {
      Object.assign(s, { room, camera: cameraFor(world.rooms[room], pos, world.rooms[room].cameras[0].id), enemies: [] });
      s.player.pos = pos;
      for (const { kind, id } of world.rooms[room].interact) if (kind === 'trigger') s.flags[`done:${id}`] = true;
      for (const one of world.rooms[room].doors) s.doors[one.id] = s.doors[one.toDoor] = true;
      Object.assign(s.stalker, { phase: 'roam', room: outside, door: door.toDoor, wait: 0.1, pos: [0, 0], calm: 0 });
    });
    const entered = [];
    for (let i = 0; i < 60 * 40 && !(entered.length && distance(state.stalker.pos, state.player.pos) < 1.7); i++) {
      state.player.safe = 9;
      if (entered.length) Object.assign(state.stalker, { phase: 'chase', unseen: 0, goal: [...state.player.pos] });      // he does not lose him
      entered.push(...names(press(state), 'stalker_enter').map(event => event.door));
      check(state);
    }
    assert.deepEqual(entered, [door.id]);
    assert.ok(distance(state.stalker.pos, state.player.pos) < 1.7, `${door.id}: he gets to him, from one end of the room to the other`);
  }
});

// ----------------------------------------------------------------------------------------------------------- the Midnight Clock

test('as many tries as he likes: every ring that is right stays lit and locked, and only three dancers ever wake', () => {
  const state = at('ballroom_clock'), { answer } = state.case, floor = copy(createGame(world, 1).enemies.filter(e => e.room === 'ballroom'));
  state.enemies = [];
  press(state);
  press(state, { use: true });
  assert.ok(sounds(ui(state, 'accuse')).includes('ui_error'), 'a ring without a name');
  assert.deepEqual([state.mode, state.case.wrong], ['accuse', 0]);
  ui(state, 'close');
  assert.equal(state.mode, 'play');

  const first = said(state, wrongOf(answer));
  assert.deepEqual(names(first, 'accuse').map(({ right, wrong }) => [right, wrong]), [[[], 1]]);
  assert.deepEqual([names(first, 'blackout')[0].seconds, state.mode, state.flags.wrong_1], [clock.blackout, 'play', true]);
  assert.ok(sounds(first).includes('clock_wrong') && !sounds(first).includes('ring_lock'));
  assert.match(names(first, 'subtitle')[0].text, /stays lit/);

  const second = said(state, { ...wrongOf(answer), tool: answer.tool });
  assert.deepEqual(state.case.lit, ['tool']);
  assert.ok(sounds(second).includes('ring_lock'));
  assert.deepEqual(names(second, 'column').map(({ column, option }) => [column, option]), [['tool', answer.tool]], 'the notebook knows it, too');
  assert.deepEqual(namesLeft(world, state).tool, [answer.tool]);
  assert.ok(!slipsWanted(world, state).some(({ id }) => facts.find(fact => state.case.spots[fact.id] === id).column === 'tool'), 'and no slip about it is wanted any more');

  press(state, { use: true });
  assert.ok(sounds(ui(state, 'turn', { column: 'tool', option: other('tool', answer.tool) })).includes('ui_error'), 'locked');
  assert.ok(sounds(ui(state, 'turn', { column: 'who', option: 'poker' })).includes('ui_error'), 'no such name');
  assert.equal(state.case.rings.tool, answer.tool);
  for (let i = 0; i < 30; i++) said(state, { who: other('who', answer.who, 1 + i % 5), place: other('place', answer.place, 1 + i % 5) });
  assert.deepEqual([state.case.wrong, state.case.lit, state.player.hp, state.mode], [32, ['tool'], 100, 'play']);
  assert.deepEqual(Object.keys(state.flags).filter(flag => /^wrong/.test(flag)), clock.wakes);
  assert.deepEqual(state.case.rings.place, other('place', answer.place, 1 + 29 % 5), 'the rings stay where he left them');

  Object.assign(state, { enemies: floor });
  state.player.pos = [12, 9];
  const risen = names(hold(state, 4), 'enemy_rise').map(({ id }) => id).sort();
  assert.deepEqual(risen, ['ballroom_2', 'ballroom_3', 'ballroom_4']);
  Object.assign(state, { enemies: [], mode: 'play' });
  state.player.pos = [7, 9.6];
  press(state);
  assert.equal(names(said(state, answer), 'solved').length, 1, 'and in the end he is right');
});

test('somebody who has not found one slip gets there by trying: never more than six times', () => {
  for (let seed = 1; seed <= 30; seed++) {
    const state = at('ballroom_clock', { seed });
    press(state);
    for (let i = 0; i < 6 && state.mode === 'play'; i++) {
      state.enemies = [];
      said(state, Object.fromEntries(columns.map(({ id, options }) => [id, options[i].id])));
    }
    assert.ok(state.flags.case_solved && state.case.wrong < 6);
  }
});

for (const together of [false, true]) test(`said aloud, ${together ? 'with Christoph at his side' : 'alone, before the rescue'}: the confession, the peace, and one who stays up`, () => {
  for (const [seed, person] of columns[0].options.entries()) {
    const state = at('ballroom_clock', { seed: 1, flags: together ? ['rescued', 'pump_on'] : ['pump_on'], change: s => {
      s.case.answer.who = person.id;
      if (together) Object.assign(s.companion, { state: 'follow', room: 'ballroom', pos: [6, 9] });
      Object.assign(s.stalker, { phase: 'roam', room: 'corridor', wait: 9 });
      s.enemies.push({ ...createGame(world, 1).enemies[0], id: 'ballroom_1', type: 'steeped_d', room: 'ballroom', pos: [5, 5.4], state: 'chase', anim: 'shamble' });
    } });
    const far = copy(state.companion);
    press(state);
    const events = said(state, state.case.answer);
    assert.deepEqual(names(events, 'solved')[0], { type: 'solved', ...state.case.answer });
    assert.equal(names(events, 'dialogue')[0].id, person.dialogue);
    assert.ok(sounds(events).includes('clock_right') && state.flags.case_solved && !sounds(events).includes('clock_wrong'));
    const [{ ids }] = names(events, 'rest');
    assert.equal(ids[0], 'ballroom_1', 'those in the room first');
    assert.ok(ids.length > 20);
    assert.equal(state.stalker.phase, 'absent');
    assert.ok(state.music !== 'mus_guilty');
    if (!together) assert.deepEqual([state.companion.pos, state.companion.room], [far.pos, 'spring'], 'Christoph stays where he is');
    const guilty = state.enemies.find(e => e.type === 'guilty');
    assert.deepEqual([guilty.room, guilty.pos], ['ballroom', world.dialogue[person.dialogue].stage.guilty.slice(0, 2)]);

    const after = through(state);
    assert.ok(sounds(after).includes('all_rest') && sounds(after).includes('mask_alert'));
    assert.deepEqual([names(after, 'mask')[0].by, state.music], ['ballroom', 'mus_guilty']);
    assert.equal(names(after, 'subtitle')[0].text, world.dialogue[together ? 'truth_told_together' : 'truth_told'].lines[0].text);
    hold(state, 1.5);
    assert.ok(state.enemies.every(e => e === guilty || (e.state === 'dead' && e.anim === 'down')), 'all of them lie');
    assert.ok(distance(guilty.pos, world.dialogue[person.dialogue].stage.guilty) < 0.1, 'a few seconds for him to run');
    hold(state, 8, {}, s => s.player.heldBy);
    assert.equal(state.player.heldBy, guilty.id, 'and that one does not lie down');
    check(state);
    if (seed === 0) assert.ok(!state.prompt || state.prompt.id !== 'ballroom_clock', 'the clock is done');
  }
});

test('once it has been said nobody gets up any more, in no room, and Herr Glocke does not come', () => {
  let rooms = new Set();
  const { state } = playToTheEnd(new Bot(5, { ending: 'midnight', early: true, tour: true }), 5, { watch(now, events) {
    if (!now.flags.case_solved || now.ending) return;
    rooms.add(now.room);
    assert.ok(now.enemies.every(({ type, state: doing }) => type === 'guilty' || doing === 'dead' || doing === 'fall'));
    if (!now.finale) assert.equal(now.stalker.phase, 'absent');
    assert.ok(!sounds(events).includes('pipes_who'));
  } });
  assert.ok(rooms.size >= 8, `${[...rooms]}`);
  assert.equal(state.ending, 'midnight');
});

// ------------------------------------------------------------------------------------------------- the finale of a solved case

/** On the platform with Christoph at the desk, so many seconds after the car was started. */
const platform = (t, change = () => {}) => arranged(s => {
  Object.assign(s, { room: 'station', camera: 'c1' });
  Object.assign(s.flags, { rescued: true, case_solved: true, car_started: true, 'done:station_enter': true, 'done:station_desk': true });
  s.enemies = s.enemies.map(e => ({ ...e, state: 'dead', anim: 'down', hp: 0 }));
  s.player.pos = [3.5, 7.2];
  Object.assign(s.companion, { state: 'panel', room: 'station', pos: [1.3, 4.5] });
  s.finale = { phase: 'power', t, kit: [] };
  change(s);
});

test('the desk has other words when the case is solved, and nobody on the platform wakes', () => {
  for (const solved of [false, true]) {
    const state = at('station_desk', { flags: ['rescued', ...(solved ? ['case_solved'] : [])], change: s => { Object.assign(s.companion, { state: 'follow', room: 'station', pos: [2, 3] }); } });
    press(state);
    assert.equal(names(press(state, { use: true }), 'dialogue')[0].id, solved ? 'start_car_quiet' : 'start_car');
  }
});

test('Herr Glocke comes for the one in the mask and not for Jhon, wherever the two of them are, and whatever Jhon shoots at him', () => {
  for (const [name, where, change] of [['in the open', [7, 5], () => {}], ['in a corner', [3.4, 2.8], () => {}], ['lying', [10, 5], e => Object.assign(e, { state: 'dead', anim: 'down', hp: 0 })], ['at his throat', [3.6, 6.6], null]]) {
    const state = platform(finale.guiltyAt - 0.1), entered = hold(state, 0.3), guilty = state.enemies.find(e => e.type === 'guilty');
    assert.deepEqual([names(entered, 'mask')[0].by, guilty.room, guilty.hp], ['station', 'station', world.enemyTypes.guilty.hp]);
    guilty.pos = [...where];
    if (change) change(guilty);
    else {
      Object.assign(guilty, { state: 'bite', anim: 'bite', timer: 2.5 });
      state.player.heldBy = guilty.id;
    }
    state.finale.t = world.finale.stalkerAt - 0.05;
    Object.assign(state.inventory, { 1: { type: 'flare_gun', count: 1, loaded: 1 }, 2: { type: 'shotgun', count: 1, loaded: 2 } });
    state.player.weapon = 'flare_gun';
    hold(state, 0.1);
    assert.deepEqual([state.stalker.phase, state.player.heldBy], ['finale', null], name);
    const { hp } = state.player, events = [];
    hold(state, 1.5, { aim: true });
    events.push(...press(state, { aim: true, fire: true }));
    assert.equal(names(events, 'shot')[0].hit, null, `${name}: nobody to aim at`);
    for (let i = 0; i < 60 * 24 && state.stalker.phase !== 'absent'; i++) {
      if (i % 40 === 0) state.player.pos = [...ahead(state.stalker.pos, state.stalker.yaw, 1)];      // in his way all the time
      events.push(...press(state, { move: 1 }));
      check(state);
      if (guilty.anim === 'carried') assert.ok(distance(guilty.pos, state.stalker.pos) < 0.2, name);
    }
    assert.equal(state.player.hp, hp, `${name}: neither of them hurts him`);
    assert.equal(names(events, 'taken').length, 1, name);
    assert.ok(sounds(events).includes('glocke_takes') && !sounds(events).includes('glocke_swing'));
    assert.ok(state.stalker.phase === 'absent' && !state.enemies.includes(guilty), `${name}: gone, both of them`);
    assert.equal(names(events, 'subtitle').at(-1).text, world.dialogue.finale_taken.lines[0].text);
    assert.ok(state.finale.t < 75, `${name}: ${state.finale.t.toFixed(0)} s`);
    const { time } = state, after = names(hold(state, 60, {}, s => s.flags.car_ready), 'subtitle');
    assert.ok(state.flags.car_ready && state.time - time < 20, `${name}: nobody waits long for the car once there is nothing more to hold out against`);
    assert.equal(after[0].text, world.dialogue.finale_taken.lines[1].text, 'and what they say about it is not cut short');
  }
});

test('there is no corner of the platform in which the mask is safe from him', () => {
  const room = world.rooms.station, [w] = room.size, [, railing] = room.solids.find(({ id }) => id === 'rail_e').box, spots = [];
  for (let x = 0.3; x < w; x += 1) for (let y = 0.3; y < railing; y += 0.8) {
    const spot = settle(room, [x, y], 0.3);
    if (spot && spot[1] < railing) spots.push(spot);
  }
  assert.ok(spots.length > 60, `${spots.length}`);
  for (const [i, spot] of spots.entries()) {
    const state = platform(finale.guiltyAt - 0.05, s => { s.player.pos = [...spots[(i * 7 + 3) % spots.length]]; });
    hold(state, 0.2);
    const guilty = state.enemies.find(e => e.type === 'guilty');
    Object.assign(guilty, { pos: [...spot] }, i % 2 ? { state: 'dead', anim: 'down', hp: 0 } : {});
    state.finale.t = world.finale.stalkerAt - 0.05;
    hold(state, 0.2);
    hold(state, 30, {}, s => s.stalker.phase === 'absent');
    assert.ok(state.stalker.phase === 'absent' && !state.enemies.includes(guilty), `${spot}: he is still at ${state.stalker.pos}`);
  }
});

test('the six endings: with or without the ring, with or without the truth, too late, and the one for guests', () => {
  for (const [ring, solved, ending] of [[true, true, 'midnight'], [false, true, 'peace'], [true, false, 'ring'], [false, false, 'rescued']]) {
    const state = platform(0, s => {
      Object.assign(s.flags, { car_ready: true, case_solved: solved });
      if (!solved) delete s.flags.case_solved;
      if (ring) s.keyItems.push('ring');
      Object.assign(s, { finale: { phase: 'board', t: 1, kit: [] } });
      s.player.pos = [7, 7.2];
      s.companion.state = 'follow';
    });
    press(state);
    assert.equal(state.prompt.id, 'station_board');
    const events = [...press(state, { use: true }), ...through(state)];
    assert.deepEqual([state.ending, state.mode, state.music], [ending, 'ending', `mus_${ending}`]);
    assert.equal(Boolean(state.flags.bell_down), ending === 'midnight');
    assert.equal(sounds(events).filter(name => name === 'car_depart').length, 1);
    assert.deepEqual(['bell_down', 'glocke_hum'].map(name => sounds(events).includes(name)), [ending === 'midnight', ending === 'midnight']);
    if (ending !== 'midnight') continue;
    const heard = line => sounds(events.slice(events.findIndex(e => e.type === 'dialogue' && e.line === line))).find(name => /hum|depart/.test(name));
    const { lines } = world.dialogue.end_midnight;
    assert.ok(/he hums/.test(lines[4].text) && heard(4) === 'glocke_hum' && /brake lets go/.test(lines[6].text) && heard(6) === 'car_depart');
  }
  const late = platform(0, s => { s.finale = { phase: 'board', t: world.finale.boardSeconds - 0.1, kit: [] }; s.flags.car_ready = true; });
  hold(late, 0.3);
  assert.equal(late.ending, 'late', 'too late is too late, also with the case solved');
});

// ------------------------------------------------------------------------------------------------------------ the guest book

const book = () => at('lobby_sign', { flags: ['rescued'], change: s => {
  s.keyItems.push('station_key');
  Object.assign(s.companion, { state: 'follow', room: 'lobby', pos: [3.5, 6] });
  s.player.pos = [2.75, 6.4];
} });

test('the guest book asks twice; every no, and closing it, leads back into the night', () => {
  const state = book();
  press(state);
  assert.equal(state.prompt.id, 'lobby_sign');
  const before = copy(state), opened = press(state, { use: true });
  assert.deepEqual(names(opened, 'question'), [{ type: 'question', index: 0 }]);
  assert.equal(state.mode, 'sign');
  const [{ state: kept }] = names(opened, 'keep');
  assert.deepEqual([kept.mode, kept.room, kept.time, kept.inventory, 'question' in kept], ['play', 'lobby', before.time + types.STEP, before.inventory, false], 'kept as it was before he touched it');
  checkSaved(state);
  for (const leave of [['no'], ['close'], ['yes', 'no'], ['yes', 'close']]) {
    if (state.mode === 'play') press(state, { use: true });
    leave.forEach((cmd, i) => { if (i < leave.length - 1) assert.equal(names(ui(state, cmd), 'question')[0].index, 1); else ui(state, cmd); });
    assert.deepEqual([state.mode, state.ending, 'question' in state], ['play', null, false], leave.join());
  }
  assert.equal(at('lobby_sign').prompt, null);
  const captive = at('lobby_sign', { change: s => { s.player.pos = [2.75, 6.4]; } });
  press(captive);
  assert.notEqual(captive.prompt?.id, 'lobby_sign', 'only once they are two');
});

test('two times yes: the ballroom, forty-one dancers as far as there is room, and from the kept game the night goes on', () => {
  const state = book();
  Object.assign(state.stalker, { phase: 'chase', room: 'lobby', pos: [11.5, 4.5] });
  press(state);
  const [{ state: kept }] = names(press(state, { use: true }), 'keep');
  ui(state, 'yes');
  const events = ui(state, 'yes'), { dancers, room } = world.endings.guests;
  assert.deepEqual([state.ending, state.room, state.companion.room, state.mode, state.music], ['guests', room, room, 'dialogue', 'mus_guests']);
  assert.deepEqual(names(events, 'room'), [{ type: 'room', room: 'ballroom', door: null }]);
  assert.ok(events.findIndex(e => e.type === 'room') < events.findIndex(e => e.type === 'dialogue') && sounds(events).includes('pen_write'));
  const here = state.enemies.filter(e => e.room === room);
  assert.deepEqual(here.map(({ type, pos, anim }) => [type, pos, anim]), dancers.map(({ type, pos }) => [type, pos, 'dance']));
  assert.equal(state.stalker.phase, 'absent');
  const later = [...hold(state, 1), ...through(state), ...hold(state, 2)];
  assert.ok(sounds(later).includes('lights_on') && here.every(({ animTime, anim }) => animTime > 2.9 && anim === 'dance'), 'they dance on');
  assert.deepEqual([state.mode, state.player.anim, state.companion.anim], ['ending', 'hug', 'hug']);
  check(state);
  assert.equal(playToTheEnd(new Bot(3, { ending: 'rescued' }), 3, { from: copy(kept) }).state.ending, 'rescued');
});

// ------------------------------------------------------------------------------------------------------------------- room 22

test('room 22: the radio, the painting, the book and Olivia can be singled out, each from a good part of the floor', () => {
  const state = at('room22_book', { flags: ['pump_on'], change: s => { s.visited.push('corridor'); } }), { size } = world.rooms.room22, from = {};
  state.olivia = { ...arranged(s => { s.room = 'lobby'; }).olivia, was: 'room22', room: 'room22', pos: [...world.olivia.rooms.room22[0].pos], anim: 'sleep', plan: [] };
  for (let x = 0.35; x < size[0]; x += 0.1) for (let y = 0.35; y < size[1]; y += 0.1) {
    const free = settle(world.rooms.room22, [x, y], world.player.radius);
    if (!free || distance(free, [x, y]) > 1e-6) continue;
    state.player.pos = [x, y];
    state.prompt = null;
    press(state);
    const id = state.prompt?.id ?? (distance([x, y], state.olivia.pos) < 0.95 ? 'olivia' : null);
    if (id) from[id] = (from[id] ?? 0) + 1;
  }
  for (const id of ['room22_radio', 'room22_painting', 'room22_book', 'room22_drawings', 'olivia']) assert.ok(from[id] >= 8, `${id}: ${from[id]} of the points of a 10 cm grid`);
  assert.deepEqual(world.rooms.room22.interact.filter(({ kind }) => kind === 'trigger'), [], 'nobody says anything by himself');
  const texts = JSON.stringify([world.rooms.room22.interact, world.notebook, world.dialogue, world.notes, world.goals]);
  assert.doesNotMatch(texts.replace(/room22|office_22/g, '').replace(world.dialogue.office_22.lines[0].text, ''), /\b22\b|Olivia/, 'but for the secret of the telephone, see dial.js');
});

test('whoever looks at the painting or at the book sees it, with its one line; everywhere else one only reads', () => {
  const pictures = Object.values(world.rooms).flatMap(({ interact }) => interact).filter(({ data }) => data.picture);
  assert.deepEqual(pictures.map(({ id, data }) => [id, data.picture]), [['room22_painting', 'painting'], ['room22_book', 'book']]);
  const state = at('room22_book', { flags: ['pump_on'] });
  press(state);
  assert.deepEqual(names(press(state, { use: true }), 'message'), [{ type: 'message', text: world.rooms.room22.interact.find(({ id }) => id === 'room22_book').data.text, picture: 'book' }]);
  assert.equal(state.mode, 'play', 'main.js holds the world while the picture is up');
});

test('their song: the log of the radio in room 22 turns it on and off, it is off again when he leaves, and nowhere else is there one', () => {
  const state = at('room22_radio'), turn = () => names(ui(state, 'radio'), 'radio').map(({ on }) => on);
  assert.ok(!('radio' in state) && !('radio' in createGame(world, 1)));
  press(state);
  assert.equal(names(press(state, { use: true }), 'save').length, 1, 'the use button opens the log, as at every radio');
  assert.deepEqual([turn(), state.radio, turn(), state.radio, turn(), state.radio, state.mode], [[true], true, [false], false, [true], true, 'play']);
  assert.equal(state.music, world.rooms.room22.music, 'what is heard from it is the affair of the interface');
  checkSaved(state);
  state.player.pos = ahead([3.2, 5.8], -Math.PI / 2, 0.6);
  press(state);
  const events = [...press(state, { use: true }), ...hold(state, 3, {}, s => s.mode === 'play')];
  assert.deepEqual([names(events, 'radio').map(({ on }) => on), state.radio, state.room], [[false], false, 'corridor']);
  for (const id of ['office_radio', 'corridor_call']) {
    const other = at(id);
    assert.deepEqual([names(ui(other, 'radio'), 'radio'), 'radio' in other], [[], false], id);
  }
});

// ------------------------------------------------------------------------------------------------------------------- only asking

test('whoever does what "What now?" says solves the case at once and reaches the best ending', t => {
  for (const [i, difficulty] of Object.keys(DIFFICULTIES).entries()) for (let seed = 1; seed <= 4; seed++) {
    const skill = difficulty === 'relaxed' ? Object.keys(SKILL)[seed % 3] : ['steady', 'average'][seed % 2];       // how well he shoots is not the question here
    const { state, deaths } = playToTheEnd(new Asker(seed + 10 * i, { skill, early: seed % 4 < 2 }), seed + 10 * i, { difficulty, doors: true });
    assert.deepEqual([state.ending, state.case.wrong], ['midnight', 0], `${difficulty}, ${skill}, ${seed}`);
    if (deaths.length) t.diagnostic(`${difficulty}, ${skill}, night ${seed}: died ${deaths.length} times`);
  }
});

// ------------------------------------------------------------------------------------- Normal and Hard: the names are his to strike

/** A player who first strikes out a name that the slips do not rule out, takes that mark back, and then goes on as Bot does. */
class Mistaken extends Bot {
  notebook(state) {
    const column = 'tool', open = left(world, cluesOf(world, state))[column];
    this.mistakes ??= 0;
    if (this.mistakes < 2 && open.length > 1) {
      this.mistakes++;
      return this.ui('mark', { column, option: open[0] });
    }
    super.notebook(state);
  }
}

test('on Normal and Hard the notebook strikes out nothing by itself: a name is struck and taken back as often as he likes', () => {
  for (const difficulty of ['normal', 'hard']) {
    const state = arranged(s => { s.visited.push('corridor'); s.difficulty = difficulty; }, 3);
    const spot = ['office', 'dining', 'gallery'].flatMap(room => slipsIn(world, state, room))[0].id;
    const events = read(state, spot);
    assert.equal(names(events, 'strike').length, 0, difficulty);
    const out = struckOut(world, state), [column, option] = Object.entries(out).flatMap(([c, o]) => Object.keys(o).map(id => [c, id]))[0];
    assert.deepEqual(marksOf(world, state)[column], [], difficulty);
    ui(state, 'mark', { column, option });
    assert.deepEqual([state.mode, marksOf(world, state)[column]], ['notebook', [option]], `${difficulty}: struck`);
    assert.ok(!namesLeft(world, state)[column].includes(option));
    ui(state, 'mark', { column, option });
    assert.deepEqual(marksOf(world, state)[column], [], `${difficulty}: taken back`);
    assert.equal(state.mode, 'notebook', 'marks keep the notebook open');
  }
});

test('a save with slips but no marks begins with what the slips rule out, and one with the sketchbook has read its page already', () => {
  const state = arranged(s => { s.visited.push('corridor'); s.difficulty = 'hard'; s.flags.call_4 = true; s.enemies = []; }, 4);
  const spot = ['office', 'dining', 'gallery'].flatMap(room => slipsIn(world, state, room))[0].id;
  read(state, spot);
  ui(state, 'close');
  const saved = copy(state);
  delete saved.case.marks;
  delete saved.notebook.explain;
  delete saved.notebook.teach;
  press(saved);
  assert.deepEqual(saved.case.marks, Object.fromEntries(COLUMNS.map(column => [column, Object.keys(struckOut(world, saved)[column])])));
  assert.equal(saved.notebook.explain, 'read', 'a save that has the sketchbook does not get its page pushed');
  assert.equal(saved.mode, 'play');
  assert.deepEqual(marksOf(world, saved), saved.case.marks);
});

test('"How it is solved" opens by itself once, after the telephone call up here, and waits for a button', () => {
  const state = arranged(s => { s.visited.push('corridor'); s.difficulty = 'normal'; s.enemies = []; }, 2);
  press(state);
  assert.equal(state.mode, 'play', 'no call yet, no page');
  state.flags.call_4 = true;
  const events = press(state);
  assert.equal(state.mode, 'notebook');
  assert.equal(state.notebook.teach, true);
  assert.ok(sounds(events).includes('notebook_open'));
  for (let i = 0; i < 40; i++) press(state);
  assert.equal(state.mode, 'notebook', 'it never goes on by time');
  ui(state, 'close');
  assert.deepEqual([state.mode, state.notebook.explain, state.notebook.teach], ['play', 'read', false]);
  press(state);
  assert.equal(state.mode, 'play', 'and never again');
});

test('the page also opens for whoever comes up with Christoph, and in a save of today in which he has not been told yet', () => {
  const together = arranged(s => { s.flags.rescued = true; s.visited.push('corridor'); s.enemies = []; s.room = 'corridor'; s.camera = 'c1'; s.player.pos = [12, 1.8]; s.flags['done:corridor_arrive_together'] = true; }, 3);
  for (let i = 0; i < 600 && together.mode !== 'notebook'; i++) press(together);
  assert.deepEqual([together.mode, together.notebook.teach], ['notebook', true]);
  const before = arranged(s => { s.visited.push('corridor'); s.enemies = []; }, 4);
  delete before.notebook.explain;
  press(before);
  assert.equal(before.notebook.explain, 'due');
});

test('the help gives the case: the slip concerned, what it concludes, whom it rules out, and how many of his marks do not agree', () => {
  const state = arranged(s => { s.visited.push('corridor'); s.difficulty = 'normal'; }, 6);
  assert.equal(caseHelp(world, state), null, 'before a slip there is no case to show');
  const spot = ['office', 'dining', 'gallery'].flatMap(room => slipsIn(world, state, room))[0].id;
  read(state, spot);
  ui(state, 'close');
  const help = caseHelp(world, state), [fact] = state.case.found;
  assert.equal(help.clue.fact, fact);
  assert.deepEqual(Object.keys(help.names).sort(), COLUMNS.slice().sort());
  assert.equal(help.disagree, 0);
  const column = 'tool', notRuled = left(world, cluesOf(world, state))[column].find(id => !marksOf(world, state)[column].includes(id));
  ui(state, 'notebook');
  ui(state, 'mark', { column, option: notRuled });
  assert.equal(caseHelp(world, state).disagree, 1, 'one mark that the slips do not bear out, named nowhere');
});

for (const difficulty of ['normal', 'hard']) {
  test(`on ${difficulty} the player strikes the names himself, a mark that is wrong is taken back, and the night still ends at midnight`, () => {
    for (let seed = 1; seed <= 3; seed++) {
      const { state, deaths } = playToTheEnd(new Mistaken(seed, { ending: 'midnight', tour: true }), seed, { difficulty, doors: true });
      assert.deepEqual([state.ending, state.case.wrong], ['midnight', 0], `${difficulty} ${seed}`);
      assert.ok(deaths.length < 20, `${difficulty} ${seed}`);
    }
  });
}

// ------------------------------------------------------------------------------------------------- games saved before all this

test('nights saved on 24 December keep all they had, get a case with their next step, and go on to the best ending', () => {
  const { saves } = JSON.parse(readFileSync(new URL('./oldsaves.json', import.meta.url), 'utf8'));
  for (const [i, { name, state: saved }] of saves.entries()) {
    assert.ok(!['case', 'journal', 'notebook', 'olivia'].some(field => field in saved) && !('lobby_corridor' in saved.doors) && !('safe' in saved.puzzles), name);
    const state = copy(saved), events = press(state);
    assert.deepEqual([Object.keys(state.case.spots).length, state.case.found, state.case.wrong, state.journal], [9, [], 0, []], name);
    assert.equal(names(events, 'journal').length, 0, name);
    for (const field of ['flags', 'taken', 'keyItems', 'notes', 'visited', 'doors', 'puzzles', 'inventory', 'storage', 'room', 'difficulty']) assert.deepEqual(state[field], saved[field], `${name}: ${field}`);
    const twin = copy(saved);
    press(twin);
    assert.deepEqual(twin.case, state.case, `${name}: the same case every time it is loaded`);

    const { state: end, visits } = playToTheEnd(new Bot(i + 1, { ending: 'midnight', tour: true, wrong: i % 2 }), i + 1, { from: checkSaved(state) });
    assert.deepEqual([end.ending, end.case.found.length], ['midnight', 9], name);
    assert.ok(types.ACT2_ROOMS.every(room => visits.has(room)), `${name}: all eleven new rooms`);
    const { state: asked } = playToTheEnd(new Asker(i + 1), i + 1, { from: copy(saved), doors: true });
    assert.deepEqual([asked.ending, asked.case.wrong], ['midnight', 0], name);
  }
});
