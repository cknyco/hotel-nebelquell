/** Boxes of flares, bullets and shells come back: where, when, how many, on each difficulty, in old saves, and what he is told. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import './dom.js';
import { loadTexts, speak } from '../web/js/i18n.js';
import { saves } from '../web/js/save.js';
import { thingsIn } from '../web/js/sim/building.js';
import { cameraFor } from '../web/js/sim/camera.js';
import { DIFFICULTIES } from '../web/js/sim/difficulty.js';
import { boxTaken, ENOUGH, WAIT } from '../web/js/sim/supplies.js';
import { promptLabel } from '../web/js/ui/hud.js';
import { Bot, SKILL } from './bot.js';
import { arranged, boxesOf, checkSaved, createGame, hold, names, playToTheEnd, press, thingIn, types, world } from './driver.js';

const file = (path) => JSON.parse(readFileSync(new URL(`../${path}`, import.meta.url), 'utf8'));
await loadTexts(world, async (path) => file(`web/${path}`));

const roomOf = Object.fromEntries(Object.entries(world.rooms).flatMap(([room, { items }]) => items.map(({ id }) => [id, room])));
const ammo = Object.values(world.rooms).flatMap(({ items }) => items).filter(({ type }) => types.AMMO.includes(type));
const everything = Object.fromEntries(Object.keys(roomOf).map((id) => [id, true]));
const none = () => ({ due: [], boxes: {}, told: false });
const placesOf = (state) => Object.keys(state.supplies?.boxes ?? {});
const put = (s, room, pos) => {
  Object.assign(s, { room, camera: cameraFor(world.rooms[room], pos, ''), enemies: [] });
  Object.assign(s.player, { pos: [...pos], yaw: 0 });
};
/** Beside one thing, everything else in the house already taken and none of it on its way back, all doors open, nobody about. */
const beside = (id, change = () => {}) => arranged((s) => {
  const { pos } = thingIn(roomOf[id], id);
  put(s, roomOf[id], pos);
  s.taken = { ...everything };
  delete s.taken[id];
  s.supplies = none();
  for (const door of Object.keys(s.doors)) s.doors[door] = door !== 'lobby_front';
  for (const { interact } of Object.values(world.rooms)) for (const one of interact) s.flags[`done:${one.id}`] = true;
  change(s);
});
const take = (state) => names(press(state, { use: true }), 'pickup')[0];
const empty = (state) => { state.inventory = state.inventory.map((slot, i) => (i ? null : slot)); };

/** The rooms he can walk to now, found without the rules. */
function within({ room, doors, keyItems, flags }) {
  const known = [room];
  for (const at of known) for (const { id, to, lock } of world.rooms[at].doors) {
    const opens = doors[id] || lock.kind === 'bolt' || (lock.kind === 'key' && keyItems.includes(lock.item)) || (lock.kind === 'flag' && flags[lock.flag]);
    if (opens && to && !known.includes(to)) known.push(to);
  }
  return known;
}

test('a box of each kind comes back in another place and room, is taken like the others, and comes back again', () => {
  for (const id of ['treatment_flare', 'dining_ammo', 'kitchen_shells']) {
    const { type, count } = thingIn(roomOf[id], id), state = beside(id);
    assert.deepEqual([take(state).id, state.taken[id]], [id, true]);
    empty(state);
    hold(state, WAIT - 1);
    assert.deepEqual(placesOf(state), [], 'not at once');
    hold(state, 2);
    const [place] = placesOf(state), room = roomOf[place], found = thingsIn(world, state, room);
    assert.notEqual(place, id);
    assert.notEqual(room, state.room);
    assert.deepEqual(found, [{ id: `${place}:again`, type, count, pos: thingIn(room, place).pos, place }], 'at exactly the old place');

    put(state, room, found[0].pos);
    press(state);
    assert.deepEqual(state.prompt, { kind: 'item', id: found[0].id });
    assert.deepEqual(take(state), { type: 'pickup', id: found[0].id, item: type, count });
    assert.deepEqual(thingsIn(world, state, room), []);
    empty(state);
    hold(state, WAIT + 1);
    assert.equal(placesOf(state).length, 1, 'and once more');
    assert.notEqual(placesOf(state)[0], place);
  }
});

test('healing, weapons, herbs and food do not come back', () => {
  const state = beside('treatment_bandages');
  take(state);
  hold(state, 2 * WAIT);
  assert.deepEqual(state.supplies, none());
  const g = { world, state, events: [] };
  for (const type of ['bandage', 'pistol', 'arnica', 'gingerbread']) boxTaken(g, { type, count: 1, place: 'x' });
  assert.deepEqual(state.supplies, none());
});

test('in whole games: never in his room or behind a shut door, one thing in each place, and never more than at the start', () => {
  let came = 0;
  const seen = new Set();
  for (const difficulty of Object.keys(DIFFICULTIES)) for (const [i, skill] of Object.keys(SKILL).entries()) {
    let before = [], told = 0;
    const start = Object.fromEntries(types.AMMO.map((type) => [type, boxesOf(createGame(world, 1), type)]));
    const { deaths } = playToTheEnd(new Bot(i + 1, { skill }), i + 1, { difficulty, watch(state, events) {
      const now = placesOf(state), fresh = now.filter((place) => !before.includes(place));
      if (state.time > 0 && fresh.length) {
        const rooms = within(state);
        for (const place of fresh) {
          assert.ok(roomOf[place] !== state.room && rooms.includes(roomOf[place]) && state.visited.includes(roomOf[place]), `${place} from ${state.room}`);
          assert.ok(state.taken[place], `${place} was empty`);
          assert.ok(!state.finale && state.mode === 'play');
          seen.add(state.supplies.boxes[place].type);
          came++;
        }
      }
      for (const type of types.AMMO) if (difficulty !== 'hard' || type === 'flares') assert.equal(boxesOf(state, type), start[type], `${type}, ${difficulty}`);
      told += names(events, 'supplies').length;
      before = now;
    } });
    if (!deaths.length) assert.ok(told <= 1, `told ${told} times`);
  }
  assert.ok(came > 10, `${came} came back`);
  assert.deepEqual([...seen].sort(), [...types.AMMO].sort());
});

test('without a fitting place it waits: not in his room, not behind a locked door, not where it lay, not on another box', () => {
  const only = (...ids) => (s) => { s.taken = Object.fromEntries(ids.map((id) => [id, true])); };
  const inHere = beside('dining_ammo', only('dining_honey', 'gallery_sage'));
  inHere.doors.lobby_gallery = inHere.doors.gallery_lobby = false;
  for (const door of ['kitchen_boiler', 'boiler_kitchen']) inHere.doors[door] = false;
  take(inHere);
  empty(inHere);
  hold(inHere, 2 * WAIT);
  assert.deepEqual(placesOf(inHere), [], 'only his own room and one behind a locked door');
  const copy = checkSaved(inHere);
  copy.keyItems.push('gallery_key');
  hold(copy, 2);
  assert.deepEqual(placesOf(copy), ['gallery_sage'], 'now he has the key');
  put(inHere, 'lobby', [6.5, 1.6]);
  hold(inHere, 2);
  assert.deepEqual(placesOf(inHere), ['dining_honey'], 'he has left the room, and it is not where it lay before');

  inHere.supplies.due.push({ type: 'flares', count: 1, from: 'office_ammo', wait: 0 }, { type: 'shells', count: 3, from: 'office_ammo', wait: 0 });
  hold(inHere, 3);
  assert.deepEqual(placesOf(inHere).sort(), ['dining_ammo', 'dining_honey'], 'one in each place');
  assert.equal(inHere.supplies.due.length, 1, 'the third still waits');
});

test('only places where things lie in the open: no hook, no case, no wall box', () => {
  const state = beside('dining_ammo'), found = new Set();
  for (let i = 0; i < 3000; i++) {
    state.supplies = { due: [{ type: 'flares', count: 1, from: 'x', wait: 0 }], boxes: {}, told: true };
    press(state);
    found.add(placesOf(state)[0]);
  }
  const open = Object.values(world.rooms).flatMap(({ items }) => items)
    .filter(({ type, hangs }) => hangs === undefined && ['ammo', 'heal', 'herb'].includes(world.items[type].kind) && type !== 'fuse').map(({ id }) => id);
  assert.deepEqual([...found].sort(), open.filter((id) => roomOf[id] !== 'dining').sort());
  for (const id of ['kitchen_freezer_key', 'gallery_shotgun', 'gallery_flare_gun', 'office_pistol', 'boiler_fuse']) assert.ok(!found.has(id), id);
});

test('with enough of a kind on him the seconds do not count', () => {
  for (const [id, gun] of [['treatment_flare', 'flare_gun'], ['dining_ammo', 'pistol'], ['kitchen_shells', 'shotgun']]) {
    const { type } = thingIn(roomOf[id], id), state = beside(id);
    take(state);
    state.inventory = [{ type: 'knife', count: 1 }, { type: gun, count: 1, loaded: 1 }, { type, count: ENOUGH[type] - 1 }, null, null, null, null, null];
    hold(state, 3 * WAIT);
    assert.deepEqual(placesOf(state), [], `${type}: what is in the weapon counts too`);
    state.inventory[2].count--;
    hold(state, WAIT + 1);
    assert.equal(placesOf(state).length, 1, type);
  }
});

test('what lies in the trunk counts as well, so that nobody can fill it without end', () => {
  const after = (count) => {
    const state = arranged((s) => {
      Object.assign(s, { room: 'office', camera: 'c1', enemies: [], storage: [{ type: 'pistol_ammo', count }] });
      s.player.pos = [2.5, 2.5];
      s.taken.lobby_ammo = s.taken.dining_ammo = true;
      s.doors.lobby_dining = s.doors.dining_lobby = true;
    });
    hold(state, 70);
    return Object.keys(state.supplies.boxes).length;
  };
  assert.deepEqual([0, 35, 36].map(after), [1, 1, 0]);
});

test('boxes of one kind come one after the other, those of another kind do not wait for them', () => {
  const state = beside('dining_ammo');
  empty(state);
  for (const [type, from] of [['pistol_ammo', 'lobby_ammo'], ['pistol_ammo', 'office_ammo'], ['flares', 'baths_flare']]) boxTaken({ world, state }, { type, count: 1, place: from });
  const lying = () => Object.values(state.supplies.boxes).map(({ type }) => type).sort();
  hold(state, WAIT + 1);
  assert.deepEqual(lying(), ['flares', 'pistol_ammo']);
  hold(state, WAIT + 1);
  assert.deepEqual(lying(), ['flares', 'pistol_ammo', 'pistol_ammo']);
});

test('on Hard every flare comes back, but only about every second box of bullets and shells', () => {
  for (const [difficulty, low, high] of [['relaxed', 1, 1], ['normal', 1, 1], ['hard', 0.4, 0.6]]) for (const type of types.AMMO) {
    const state = { ...createGame(world, 5, difficulty), supplies: none() };
    for (let i = 0; i < 500; i++) boxTaken({ state }, { type, count: 1, place: 'x' });
    const share = state.supplies.due.length / 500;
    assert.ok(type === 'flares' ? share === 1 : share >= low && share <= high, `${difficulty} ${type}: ${share}`);
  }
});

test('the same seed gives the same places, also across a save, and another seed gives others', () => {
  const run = (seed) => {
    const state = beside('dining_ammo', (s) => { s.rngState = seed; });
    take(state);
    empty(state);
    return state;
  };
  const [a, b] = [run(7), run(7)];
  hold(a, WAIT / 2);
  hold(b, WAIT / 2);
  const c = checkSaved(b);
  for (const state of [a, b, c]) hold(state, WAIT);
  assert.equal(placesOf(a).length, 1);
  assert.deepEqual(b, a);
  assert.deepEqual(c, a);
  const others = new Set(Array.from({ length: 12 }, (_, i) => { const state = run(100 + i); hold(state, WAIT + 1); return placesOf(state)[0]; }));
  assert.ok(others.size > 5, [...others].join());
});

test('the station is a place like the others until the car starts; from then on nothing comes, there or anywhere', () => {
  const ready = () => beside('dining_ammo', (s) => { s.taken = { station_gingerbread: true, dining_ammo: true }; s.supplies = { due: [{ type: 'flares', count: 1, from: 'x', wait: 5 }], boxes: {}, told: true }; });
  const before = ready();
  hold(before, 6);
  assert.deepEqual(placesOf(before), ['station_gingerbread']);

  const started = ready();
  put(started, 'station', [7, 5]);
  started.taken = { ...everything };
  started.finale = { phase: 'power', t: 49.9, kit: [] };
  empty(started);
  const thrown = names(hold(started, 1), 'pickup');
  assert.deepEqual(thrown.map(({ id, item }) => [id, item]), [[null, 'flares'], [null, 'shells']], 'what Christoph throws');
  empty(started);
  hold(started, 30, {}, (s) => s.mode !== 'play');
  assert.deepEqual([placesOf(started), started.supplies.due.length], [[], 1]);
});

test('he remarks on it once, and not during a fight, a remark or the finale', () => {
  const back = (change = () => {}) => beside('dining_ammo', (s) => { s.supplies = { due: [], boxes: { office_sage: { type: 'flares', count: 1 } }, told: false }; change(s); });
  const told = (state, seconds = 1) => names(hold(state, seconds), 'supplies').length;
  const quiet = back();
  assert.deepEqual([told(quiet, 5), told(quiet, 60), quiet.supplies.told], [1, 0, true]);
  assert.equal(told(checkSaved(quiet), 5), 0, 'nor after loading');
  assert.equal(told(back((s) => { s.supplies.boxes = {}; }), 5), 0, 'not before one has come');

  const foe = { id: 'foe', type: 'steeped_a', room: 'dining', pos: [2, 4.6], yaw: 0, hp: 90, state: 'chase', anim: 'shamble', animTime: 0, timer: 0, rest: 0,
    unseen: 0, poise: 0, stride: 0, think: 0, way: null, waking: false, risen: false, shoved: 0 };
  for (const [change, over] of [
    [(s) => { s.enemies = [foe]; }, (s) => { s.enemies = []; }],
    [(s) => { Object.assign(s.stalker, { phase: 'chase', room: 'dining', pos: [2, 4.6], goal: [2, 4.6] }); }, (s) => { s.stalker.phase = 'absent'; }],
    [(s) => { s.subtitles = { id: Object.keys(world.dialogue).find((id) => !world.dialogue[id].pause), line: 0, t: 0 }; }, (s) => { s.subtitles = null; }],
    [(s) => { s.finale = { phase: 'power', t: 1, kit: [] }; }, (s) => { s.finale = null; }],
  ]) {
    const state = back(change);
    assert.equal(told(state, 0.5), 0);
    over(state);
    assert.equal(told(state), 1, 'afterwards');
  }
});

test('the prompt names a returned box, not what lay there before, in every language', () => {
  const state = beside('dining_ammo', (s) => {
    s.supplies = { due: [], boxes: { dining_honey: { type: 'flares', count: 1 } }, told: true };
    put(s, 'dining', thingIn('dining', 'dining_honey').pos);
  });
  press(state);
  for (const [language, label] of [['en', 'Take: Signal flares'], ['es', 'Recoger: Bengalas'], ['de', 'Nehmen: Leucht\u00adkugeln']]) {
    speak(language);
    try { assert.equal(promptLabel(world, state, state.prompt), label); } finally { speak('en'); }
  }
});

test('saves from before go on with all they had, and what he had taken by then comes back there too', (context) => {
  const { saves: old } = file('tests/oldsaves.json'), kept = new Map(), { localStorage: others } = globalThis;
  context.after(() => { globalThis.localStorage = others; });
  globalThis.localStorage = { getItem: (key) => kept.get(key) ?? null, setItem: (key, value) => kept.set(key, String(value)) };
  assert.equal(types.STATE_VERSION, 2);
  old.forEach(({ name, savedAt, state: before }, i) => {
    assert.ok(!('supplies' in before), 'written by an older version');
    kept.clear();
    kept.set('nebelquell.save.auto', JSON.stringify({ savedAt, state: before }));
    const state = saves.latest(), taken = ammo.filter(({ id }) => before.taken[id]);
    assert.deepEqual(state, before, name);
    press(state);
    for (const field of ['flags', 'taken', 'keyItems', 'notes', 'visited', 'doors', 'puzzles', 'inventory', 'storage', 'room', 'difficulty']) {
      assert.deepEqual(state[field], before[field], `${name}: ${field}`);
    }
    assert.ok(taken.length > 1, name);
    assert.deepEqual(state.supplies.due.map(({ from, type, count }) => [from, type, count]), taken.map(({ id, type, count }) => [id, type, count]), name);

    put(state, 'office', [3, 2.5]);              // where nobody disturbs him
    empty(state);
    const told = names(hold(state, taken.length * (WAIT + 1), {}, ({ supplies }) => !supplies.due.length), 'supplies');
    const lies = (list) => list.map(({ type, count }) => `${count} ${type}`).sort();
    assert.deepEqual(lies(Object.values(state.supplies.boxes)), lies(taken), `${name}: all of them, one after the other`);
    assert.equal(told.length, 1, name);
    const { state: end } = playToTheEnd(new Bot(i + 1), i + 1, { from: saves.latest() });
    assert.equal(end.ending, 'ring', name);
  });
});

test('a box taken in the very first step after loading such a save counts once, like those before it', () => {
  const state = beside('dining_ammo', (s) => { delete s.supplies; });
  assert.equal(take(state).id, 'dining_ammo');
  assert.deepEqual(state.supplies.due.map(({ from }) => from).sort(), ammo.map(({ id }) => id).sort());
});
