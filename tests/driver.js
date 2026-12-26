/** Runs the game for the tests: loads the world, feeds input to step(), and checks what must hold after every step. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createGame, step } from '../web/js/sim/game.js';
import * as types from '../web/js/sim/types.js';

export const world = JSON.parse(readFileSync(new URL('../web/data/world.json', import.meta.url), 'utf8'));
export const IDLE = { move: 0, turn: 0, run: false, aim: false, fire: false, use: false, reload: false, ui: null };
export { createGame, types };
export const { STAND_INS } = types;

const copy = value => JSON.parse(JSON.stringify(value));

/** One step with some keys pressed. Returns its events. */
export const press = (state, input = {}) => step(world, state, { ...IDLE, ...input }, types.STEP);

/** Holds the same keys for a while and collects the events; stops early when `until` holds. */
export function hold(state, seconds, input = {}, until = () => false) {
  const events = [];
  for (let i = 0; i < seconds * 60 && !until(state); i++) events.push(...press(state, input));
  return events;
}

/** The events of one type, and the names of all sounds. */
export const names = (events, type) => events.filter(e => e.type === type);
export const sounds = events => names(events, 'sound').map(e => e.name);

/** A normal game that has got past the opening scene, with some flags, keys or anything else changed for the test. */
export function arranged(change = () => {}, seed = 1) {
  const state = createGame(world, seed, 'normal');
  press(state);
  while (state.mode === 'dialogue') press(state, { ui: { cmd: 'next' } });
  change(state);
  return state;
}

export const thingIn = (room, id) =>
  [...world.rooms[room].interact, ...world.rooms[room].items, ...world.rooms[room].doors].find(t => t.id === id);

/** How deep a body stands in a wall or in furniture. */
function depth(room, [x, y], radius) {
  const { size: [w, d], solids } = world.rooms[room];
  let gap = Math.min(x, y, w - x, d - y);
  for (const { box } of solids) {
    gap = Math.min(gap, Math.hypot(Math.max(box[0] - x, x - box[2], 0), Math.max(box[1] - y, y - box[3], 0)));
  }
  return radius - gap;
}

const BOXES = Object.values(world.rooms).flatMap(r => r.items).filter(i => types.AMMO.includes(i.type));
/** How many boxes of a kind lie in the house or are on their way back. */
export function boxesOf({ taken, supplies: { boxes, due } = { boxes: {}, due: [] } }, type) {
  let n = 0;
  for (const box of BOXES) if (box.type === type && !taken[box.id]) n++;
  for (const place in boxes) if (boxes[place].type === type) n++;
  for (const box of due) if (box.type === type) n++;
  return n;
}
const START = Object.fromEntries(types.AMMO.map(type => [type, boxesOf({ taken: {} }, type)]));

/** Everything that must be true of any state at any time. Dialogues place people by hand, so bodies count during play. */
export function check(state) {
  const { player, companion, stalker, enemies } = state;
  if (state.mode === 'play') {
    const bodies = [[player, world.player.radius]];
    if (companion.room === state.room) bodies.push([companion, world.companion.radius]);
    if (stalker.phase !== 'absent' && stalker.room === state.room) bodies.push([stalker, world.stalker.radius]);
    for (const e of enemies) if (e.room === state.room) bodies.push([e, world.enemyTypes[e.type].radius]);
    if (state.olivia?.room === state.room && state.olivia.pos.length === 2) bodies.push([state.olivia, 0.3]);      // on a seat she is where a body cannot be
    for (const [{ pos }, radius] of bodies) {
      if (!(depth(state.room, pos, radius) < 1e-6)) assert.fail(`inside a wall in ${state.room}: ${pos}`);
    }
  }
  assert.ok(player.hp >= 0 && player.hp <= world.player.hp, `hp ${player.hp}`);
  assert.equal(state.mode === 'dead', player.hp === 0);
  assert.equal(state.inventory.length, types.INVENTORY_SLOTS);
  for (const slot of [...state.inventory, ...state.storage]) {
    if (slot) assert.ok(slot.count > 0 && slot.count <= world.items[slot.type].stack, `${slot.count} ${slot.type}`);
  }
  assert.ok(player.weapon === null || state.inventory.some(s => s?.type === player.weapon), `no ${player.weapon}`);
  assert.ok(world.rooms[state.room].cameras.some(c => c.id === state.camera), state.camera);
  for (const type of types.AMMO) if (boxesOf(state, type) > START[type]) assert.fail(`${boxesOf(state, type)} boxes of ${type}`);
  const holder = enemies.find(e => e.state === 'bite');
  assert.equal(player.heldBy, state.mode === 'dead' ? null : holder?.id ?? null);
  if (['roam', 'chase'].includes(stalker.phase)) assert.ok(!world.stalker.safeRooms.includes(stalker.room), stalker.room);
  if (state.flags.case_solved && !state.ending) {
    assert.ok(enemies.every(e => e.type === 'guilty' || ['dead', 'fall'].includes(e.state)), 'nobody gets up once it has been said');
    assert.ok(['absent', 'finale'].includes(stalker.phase), stalker.phase);
  }
  const { lit, rings, answer, found } = state.case ?? { lit: [], found: [] };
  assert.ok(lit.every(column => rings[column] === answer[column]) && new Set(found).size === found.length);
  const cast = [[player, 'jhon'], [companion, 'christoph'], [stalker, 'glocke'], ...enemies.map(e => [e, e.type])];
  if (state.olivia) cast.push([state.olivia, 'olivia']);
  for (const [who, model] of cast) {
    assert.ok(types.ANIMS[model].includes(who.anim), `${model} has no clip ${who.anim}`);
  }
}

/** The state must be plain JSON without NaN, and go on exactly the same after saving and loading. */
export function checkSaved(state) {
  (function walk(node, path) {
    if (typeof node === 'number') assert.ok(Number.isFinite(node), path);
    else assert.notEqual(node, undefined, path);
    if (node && typeof node === 'object') for (const [key, value] of Object.entries(node)) walk(value, `${path}.${key}`);
  })(state, 'state');
  const loaded = copy(state);
  assert.deepEqual(loaded, state);
  return loaded;
}

/** Remembers where everyone stands. The returned function checks that nobody has jumped since. Whoever takes hold of Jhon is put at arm's length in that step. */
export function footprints({ mode, room, player, companion, stalker, enemies }) {
  const places = new Map([player, companion, stalker, ...enemies].map(who => [who, [who.room ?? room, ...who.pos]]));
  return (state, events) => {
    const cut = events.some(e => ['dialogue', 'room', 'stalker_enter', 'taken'].includes(e.type));
    if (mode !== 'play' || cut) return;
    for (const [who, [where, x, y]] of places) {
      if ((who.room ?? state.room) !== where || where !== state.room) continue;
      const jump = Math.hypot(who.pos[0] - x, who.pos[1] - y);
      assert.ok(jump < (who.id && who.id === state.player.heldBy && events.some(e => e.type === 'player_held') ? 0.6 : 0.35), `${who.id ?? who.phase ?? who.state ?? 'jhon'} jumped ${jump.toFixed(2)} m in ${where}`);
    }
  };
}

/** Every event must be one of those the interface knows. */
export function checkEvents(events) {
  for (const e of events) {
    assert.ok(e.type in types.EVENTS, e.type);
    if (e.type === 'sound') assert.ok(e.name in types.SOUNDS && e.gain > 0 && e.gain <= 1, `${e.name} ${e.gain}`);
    if (e.type === 'music') assert.ok(e.track in types.MUSIC, e.track);
  }
}

/**
 * Lets a player finish the game, a normal one unless told otherwise. When Jhon dies the last radio save is loaded; with `doors` the one that
 * the browser makes after every door, and after five deaths in vain an earlier one. Returns what happened, for the assertions and
 * the balance report.
 */
export function playToTheEnd(bot, seed, options = {}) {
  const { difficulty = 'normal', from = createGame(world, seed, difficulty), save = from, minutes = 120, doors = false, watch = () => {} } = options;
  let state = from, saves = [copy(save)];
  const story = { state, deaths: [], shots: {}, found: {}, hurt: 0, seconds: 0, visits: new Set([state.room]) };
  for (let i = 0; state.mode !== 'ending'; i++) {
    assert.ok(i < minutes * 3600, `stuck in ${state.room}, mode ${state.mode}: ${bot.doing}`);
    const hp = state.player.hp, events = step(world, state, bot.think(state), types.STEP);
    check(state);
    checkEvents(events);
    watch(state, events, i);
    story.hurt += Math.max(0, hp - state.player.hp);
    for (const e of events) {
      if (e.type === 'shot') story.shots[e.weapon] = (story.shots[e.weapon] ?? 0) + 1;
      if (e.type === 'pickup') story.found[e.item] = (story.found[e.item] ?? 0) + e.count;
      if (e.type === 'save' || (doors && e.type === 'mode' && e.from === 'door')) saves.push(checkSaved(state));
      if (e.type === 'room') story.visits.add(e.room);
      if (e.type === 'dead') {
        const by = events.findLast(x => x.type === 'player_hurt').by;
        story.deaths.push({ room: state.room, by, time: Math.round(state.time) });
      }
    }
    if (state.mode === 'play') story.seconds += types.STEP;
    if (state.mode === 'dead') {
      if (doors && story.deaths.length % 5 === 0) saves = saves.slice(0, Math.max(1, saves.length - story.deaths.length / 5));
      state = copy(saves.at(-1));
      bot.reborn(state);
    }
  }
  return Object.assign(story, { state });
}
