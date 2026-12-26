/**
 * Hours of random keys, starting from every part of a normal game. Afterwards the test player takes over whatever is
 * left and must still reach an ending, so nothing that a player can do locks the game.
 */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { between, chance, pick } from '../web/js/sim/rng.js';
import { Bot } from './bot.js';
import { check, checkEvents, checkSaved, footprints, playToTheEnd, press, types, world } from './driver.js';

const MINUTES = 20;             // of random keys per starting point
const copy = value => JSON.parse(JSON.stringify(value));

/** The moment of every first visit to a room, and the start of the finale, with the radio save that was valid then. */
function startingPoints(options) {
  const points = [], seen = new Set();
  let save = null;
  playToTheEnd(new Bot(3, options), 3, { watch(state, events) {
    if (events.some(e => e.type === 'save')) save = copy(state);
    const place = state.finale ? 'finale' : state.flags.case_solved && !state.ending ? 'the solved case' : state.room;
    if (state.mode !== 'play' || seen.has(place)) return;
    seen.add(place);
    points.push({ place, state: copy(state), save: save ?? copy(state) });
  } });
  return points;
}

const COMMANDS = ['inventory', 'close', 'next', 'equip', 'use', 'reload', 'move', 'drop', 'read', 'store', 'take', 'set',
  'confirm', 'strike', 'brew', 'notebook', 'radio', 'turn', 'turn', 'accuse', 'yes', 'no'];
const { columns } = world.case;

function randomKeys(dice) {
  return {
    move: pick(dice, [-1, 0, 1, 1, 1, between(dice, -1, 1)]), turn: pick(dice, [-1, 0, 0, 0, 1, between(dice, -1, 1)]),
    run: chance(dice, 0.5), aim: chance(dice, 0.2),
  };
}

function randomPress(dice, state) {
  const any = () => Math.floor(between(dice, -1, 9)), { id: column, options } = pick(dice, columns);
  const ui = state.mode !== 'play' || chance(dice, 0.01) ? {
    cmd: chance(dice, 0.2) ? 'close' : pick(dice, COMMANDS), slot: any(), from: any(), to: any(), index: any(), value: any(),
    note: pick(dice, Object.keys(world.notes)), herbs: types.HERBS.filter(() => chance(dice, 0.7)),
    column: chance(dice, 0.9) ? column : 'nobody', option: pick(dice, options).id,
  } : null;
  return { fire: chance(dice, 0.03), use: chance(dice, 0.06), reload: chance(dice, 0.01), ui: chance(dice, 0.1) ? ui : null, pet: chance(dice, 0.2) };
}

/** Presses keys at random from each of these moments, and then lets the test player finish the night with the ending he wants. */
function rage(points, minutes, wanted) {
  const rooms = new Set(), endings = {};
  let hours = 0, deaths = 0;
  points.forEach(({ place, state: start, save }, i) => {
    const dice = { rngState: 1000 + i };
    let state = copy(start), keys = {};
    for (let n = 0; n < minutes * 3600; n++) {
      if (n % 30 === 0) keys = randomKeys(dice);
      const checkSteps = footprints(state), events = press(state, { ...keys, ...randomPress(dice, state) });
      check(state);
      checkSteps(state, events);
      checkEvents(events);
      rooms.add(state.room);
      if (n % 1800 === 0) checkSaved(state);
      if (state.mode === 'dead') deaths++;
      if (state.mode === 'play') hours += types.STEP / 3600;
      if (['dead', 'ending'].includes(state.mode)) state = copy(start);
    }
    const { state: { ending } } = playToTheEnd(new Bot(i, wanted), i, { from: state, save, minutes: 90 });
    endings[ending] = (endings[ending] ?? 0) + 1;
    assert.ok([...types.ENDINGS, ...types.ACT2_ENDINGS].includes(ending), place);
  });
  console.log(`${hours.toFixed(1)} hours of play with random keys, ${deaths} deaths, then`, endings);
  return { rooms, hours, endings };
}

test('random keys from every room: the state stays sound and the game can still be finished', () => {
  const points = startingPoints({ ending: 'ring' });
  assert.equal(points.length, types.ROOMS.length + 1);
  const { rooms, hours } = rage(points, MINUTES, { ending: 'rescued' });
  assert.ok(types.ROOMS.every(room => rooms.has(room)));
  assert.ok(hours > 2);
});

test('the same from every room of The Night of the Masks, before the rescue and after it: the case can still be solved', () => {
  for (const early of [true, false]) {
    const points = startingPoints({ ending: 'midnight', tour: true, early }).filter(({ place }) => !types.ROOMS.includes(place));
    assert.equal(points.length, types.ACT2_ROOMS.length + 2, `${points.map(({ place }) => place)}`);
    const { rooms, endings } = rage(points, MINUTES / 4, { ending: 'peace' });
    assert.ok(types.ACT2_ROOMS.every(room => rooms.has(room)));
    assert.ok((endings.peace ?? 0) + (endings.midnight ?? 0) >= points.length - 2, 'but for a night that ran out of time on the platform');
  }
});
