/** What the use button does: the nearest door, item or thing to use, and what happens without being asked. */
import { openStove } from './brewing.js';
import { thingsIn } from './building.js';
import { emit, roomOf, setMode, sound } from './bus.js';
import { foundCount } from './difficulty.js';
import { openClock } from './clock.js';
import { useDoor } from './doors.js';
import { slipsIn, takeSlip } from './evidence.js';
import { clamp, distance, heading, settle, slide, turnTo } from './geometry.js';
import { occupy } from './health.js';
import { fits, give, openNote } from './inventory.js';
import { openPuzzle } from './puzzles.js';
import { deskEffect, finish } from './finale.js';
import { openBook } from './guestbook.js';
import { applyEffect, holds, setFlag } from './story.js';
import { boxTaken } from './supplies.js';
import { ACT2_ROOMS, DOOR_REACH, ITEM_REACH, PHONE_RING_SECONDS } from './types.js';

export const PICK_UP = 0.45;    // seconds to reach for something
const LOW = 0.6;                // metres: for what lies lower he bends his knees
const CLEAR = { take: 0.36, pickup: 0.48 };   // metres from his axis to the furniture that keep head and chest 10 cm out of it
const REACHED = 0.2;            // seconds into the clip: his hand is there, and stays there as long as he strokes Olivia
const TURN = 11, BACK = 1.5;    // rad/s and m/s with which he turns to the thing and steps back from the furniture

const done = id => `done:${id}`;
const usable = (state, { id, when, data }) =>
  holds(state, when) && !state.flags[done(id)] && !state.puzzles[data.puzzle]?.solved;

/** What is nearest of everything within reach in Jhon's room. A black slip counts before anything on the same table: he reads it once,
 *  and then the other things are there as before. */
function nearest(g) {
  const { state } = g, room = roomOf(g), off = thing => distance(thing.pos, state.player.pos);
  const near = [
    ...room.doors.map(thing => ({ kind: 'door', thing, reach: DOOR_REACH })),
    ...thingsIn(g.world, state, state.room).map(thing => ({ kind: 'item', thing, reach: ITEM_REACH })),
    ...slipsIn(g.world, state, state.room).map(thing => ({ kind: 'slip', thing, reach: ITEM_REACH })),
    ...room.interact.filter(i => i.kind !== 'trigger' && usable(state, i))
      .map(thing => ({ kind: 'interact', thing, reach: thing.radius })),
  ].filter(c => off(c.thing) <= c.reach);
  const best = near.reduce((one, c) => (one && off(one.thing) <= off(c.thing) ? one : c), null);
  return best?.kind === 'door' ? best : near.find(({ kind }) => kind === 'slip') ?? best;
}

export function updatePrompt(g) {
  const { state } = g, { player } = state;
  const free = state.mode === 'play' && !player.heldBy && player.aim === null;
  const found = free ? nearest(g) : null;
  if (state.prompt?.id === found?.thing.id) return;
  state.prompt = found && { kind: found.kind, id: found.thing.id };
  emit(g, 'prompt', { prompt: state.prompt });
}

/** Returns true if there was something to use. */
export function use(g) {
  const found = nearest(g);
  if (!found) return false;
  if (found.kind === 'door') useDoor(g, found.thing);
  else if (found.kind === 'item') pickUp(g, found.thing);
  else if (found.kind === 'slip') takeSlip(g, found.thing);
  else USE[found.thing.kind](g, found.thing);
  return true;
}

function pickUp(g, { id, type, count: written, pos, effect, place }) {
  const { world, state } = g, count = foundCount(g, type, written);
  if (!fits(world, state, type, count)) {
    sound(g, 'ui_error');
    return emit(g, 'inventory_full', { item: type });
  }
  if (place) delete state.supplies.boxes[place];
  else state.taken[id] = true;
  occupy(state.player, pos[2] < LOW ? 'pickup' : 'take', PICK_UP);
  state.player.fetching = [pos[0], pos[1]];
  give(g, type, count, id);
  boxTaken(g, { type, count: written, place: place ?? id });
  if (effect) applyEffect(g, effect);
}

/** Runs while he reaches: he turns to the thing, and takes the small step back that he needs. */
export function reach(g) {
  const { state: { player }, dt } = g, room = roomOf(g), { radius } = g.world.player;
  if (player.busy > PICK_UP) player.animTime = Math.min(player.animTime, REACHED);
  if (distance(player.pos, player.fetching) > radius) {       // it may lie between his feet
    player.yaw = turnTo(player.yaw, heading(player.pos, player.fetching), TURN * dt);
  }
  const free = settle(room, player.pos, CLEAR[player.action]);
  if (!free) return;                                          // no room for that here
  const [x, y] = free.map((v, i) => clamp(v - player.pos[i], -BACK * dt, BACK * dt));
  player.pos = slide(room, player.pos, radius, x, y);
}

function once(g, { id, data }) {
  setFlag(g, done(id));
  applyEffect(g, deskEffect(g, data.effect));
}

const USE = {
  note: (g, { data }) => openNote(g, data.note),
  look: (g, { data: { text, picture } }) => emit(g, 'message', picture ? { text, picture } : { text }),
  puzzle: (g, { data }) => openPuzzle(g, data.puzzle),
  board: g => finish(g),
  stove: (g, { pos }) => openStove(g, pos),
  clock: openClock,
  sign: openBook,

  talk(g, thing) {
    if (thing.data.rings) sound(g, 'phone_pickup', thing.pos);
    once(g, thing);
  },

  use_item(g, thing) {
    if (g.state.keyItems.includes(thing.data.item)) once(g, thing);
    else emit(g, 'message', { text: thing.data.text });
  },

  save(g, { pos }) {
    sound(g, 'radio_save', pos);
    emit(g, 'save');
  },

  storage(g, { pos }) {
    sound(g, 'trunk_open', pos);
    setMode(g, 'storage');
  },
};

/** Triggers go off as soon as Jhon is near; telephones ring until he answers. In the rooms of act2 the two of them let each other finish. */
export function runTriggers(g) {
  const { state, dt } = g, polite = ACT2_ROOMS.includes(state.room);
  if (state.player.heldBy) return;
  for (const thing of roomOf(g).interact) {
    if (!usable(state, thing)) continue;
    if (thing.kind === 'trigger' && !(polite && state.subtitles) && distance(thing.pos, state.player.pos) <= thing.radius) {
      once(g, thing);
      if (state.mode !== 'play') return;
    }
    const rings = Math.floor(state.time / PHONE_RING_SECONDS) !== Math.floor((state.time - dt) / PHONE_RING_SECONDS);
    if (thing.data.rings && rings) sound(g, 'phone_ring', thing.pos);
  }
}
