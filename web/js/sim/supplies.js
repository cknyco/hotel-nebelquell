/**
 * Flares, bullets and shells come back: for every such box that Jhon takes from a room, another one of its kind lies somewhere else
 * in the house after a while. Its place is one where something lay in the open that he has already taken, so every place is
 * known to be within reach and in the picture, and he has been in the room before. The boxes of a kind come one after the other,
 * and only while he has little of it on him: so he is never dry for long, and never swims in rounds either.
 *
 * state.supplies = {due: [{type, count, from: place it was taken from, wait: seconds left}], boxes: {place: {type, count}},
 * told: the one message about it has been sent}. Optional: a night without it, a new one or a save from before there was this rule,
 * gets it with its next step, and every box that he has taken until then counts.
 * What lies in a room now is thingsIn() in building.js; the words of the message are in ui/index.js.
 */
import { route } from './building.js';
import { emit } from './bus.js';
import { rulesOf } from './difficulty.js';
import { opens } from './doors.js';
import { isCalm } from './hints.js';
import { chance, pick } from './rng.js';
import { AMMO } from './types.js';

export const WAIT = 60;                             // seconds of play until the next box of a kind lies somewhere
export const ENOUGH = { flares: 4, pistol_ammo: 12, shells: 4 };    // with so many on him they do not count
export const HOARD = 3;                             // nor with so many times that, together with what is in the trunk
const OPENLY = ['ammo', 'heal', 'herb'];            // kinds that lie on furniture or on the floor, not on a hook or in a case

/** He has taken a box from a place in a room. Without the field, updateSupplies() finds it among all that he has taken. */
export function boxTaken({ state }, { type, count, place }) {
  if (!state.supplies || !AMMO.includes(type)) return;
  if (type === 'flares' || chance(state, rulesOf(state).refill)) state.supplies.due.push({ type, count, from: place, wait: WAIT });
}

/** Rounds in the pockets or in the trunk, and in the weapons there. */
const roundsIn = (world, slots, type) => slots.reduce((sum, slot) =>
  sum + (slot?.type === type ? slot.count : world.items[slot?.type]?.weapon?.ammo === type ? slot.loaded : 0), 0);

function hasEnough({ world, state }, type) {
  const carried = roundsIn(world, state.inventory, type);
  return carried >= ENOUGH[type] || carried + roundsIn(world, state.storage, type) >= HOARD * ENOUGH[type];
}

/** The empty places in all rooms that he can walk to now, except the one he is in. */
function emptyPlaces({ world, state }) {
  const { doors, room, supplies: { boxes }, taken } = state, usable = door => doors[door.id] || opens(state, door.lock);
  return Object.entries(world.rooms).filter(([id]) => id !== room && route(world, room, id, usable)).flatMap(([, { items }]) =>
    items.filter(({ id, type }) => taken[id] && !boxes[id] && OPENLY.includes(world.items[type].kind)).map(({ id }) => id));
}

/** The field for a night without it. What he has taken before is on its way back like everything after it. */
function begin(g) {
  const { world, state } = g;
  state.supplies = { due: [], boxes: {}, told: false };
  for (const { items } of Object.values(world.rooms)) for (const { id, type, count } of items) {
    if (state.taken[id]) boxTaken(g, { type, count, place: id });
  }
}

/** Nothing more comes once the cable car has been started, except what Christoph throws. */
export function updateSupplies(g) {
  const { state, dt } = g, { finale, subtitles } = state;
  if (finale) return;
  if (!state.supplies) begin(g);
  const { supplies } = state;
  for (const type of AMMO) {
    const box = supplies.due.find(one => one.type === type);
    if (box && !hasEnough(g, type) && (box.wait -= dt) <= 0) bring(g, box);
  }
  if (supplies.told || !Object.keys(supplies.boxes).length || subtitles || !isCalm(g)) return;
  supplies.told = true;
  emit(g, 'supplies');
}

/** If no place fits now, it tries again a second later. */
function bring(g, box) {
  const { state } = g, { supplies: { boxes, due } } = state, places = emptyPlaces(g).filter(place => place !== box.from);
  if (!places.length) return box.wait = 1;
  boxes[pick(state, places)] = { type: box.type, count: box.count };
  due.splice(due.indexOf(box), 1);
}
