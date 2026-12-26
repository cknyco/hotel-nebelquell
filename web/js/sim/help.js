/**
 * Help for whoever does not know what to do: what the present goal asks for next, the way there, and how much of the help he has
 * opened. The words are in ui/helpwords.js, the screen is ui/help.js. No screen names it: see nav.js for the two buttons.
 *
 * state.help = {open: {task: steps 1..3}}. Optional: games saved before there was help get the field when it is first needed.
 */
import { doorsAway, find, route } from './building.js';
import { passable } from './doors.js';
import { ruledOut } from './case.js';
import { cluesOf, hasNotebook, marksOf, slipsWanted, struckOut } from './evidence.js';
import { ACT2_ROOMS } from './types.js';

export { find };

export const STEPS = 3;

/** world.goals[].until -> its parts in order; the first that is not done is next. at: the thing in world.json it is about. */
export const PARTS = {
  call_1: [{ id: 'phone', at: 'office_call_1' }],
  gallery_key_taken: [{ id: 'locker_key', at: 'kitchen_freezer_key', done: ({ taken }) => taken.kitchen_freezer_key },
    { id: 'locker', at: 'kitchen_locker' }],
  cabinet_open: [{ id: 'barometers', at: 'library_glasses' }],
  fuse_taken: [{ id: 'fuse', at: 'boiler_fuse' }],
  escaped: [{ id: 'escape', at: 'kitchen_boiler' }],
  pump_on: [{ id: 'pump', at: 'treatment_pump' }],
  flask_filled: [{ id: 'valves', at: 'treatment_valves' }],
  pool_drained: [{ id: 'crust', at: 'treatment_baths', done: ({ doors }) => doors.treatment_baths }, { id: 'bells', at: 'baths_bells' }],
  rescued: [{ id: 'christoph', at: 'spring_christoph' }],
  car_started: [{ id: 'desk', at: 'station_desk' }],
  car_ready: [{ id: 'hold', at: 'station_desk' }],
  boarded: [{ id: 'board', at: 'station_board' }],
};
/** Nobody has to, but it can be done from the empty pool until the car starts. */
export const RING = { id: 'ring', at: 'boiler_ring' };
const ringWaits = ({ flags }) => flags.pool_drained && !flags.ring_found && !flags.car_started;

/** Nor has anybody to do this: The Night of the Masks, from the running pump until the case is solved. Those of one round in any
 *  order, the nearest first; the black slips that still tell something belong to round SLIPS. */
const read = (...notes) => state => notes.every(note => state.notes.includes(note));
export const NIGHT = [
  { id: 'lift', at: 'lobby_corridor', round: 1, open: state => !hasNotebook(state) },
  { id: 'call_4', at: 'corridor_call', round: 2, open: ({ flags }) => !flags.call_4 && !flags.rescued },
  { id: 'house_book', at: 'cardroom_book', round: 3, open: state => !read('house_book')(state) },
  { id: 'dance_card', at: 'room14_card', round: 4, open: state => !state.flags.mask_taken && !read('dance_card')(state) },
  { id: 'patient_card', at: 'surgery_card', round: 4, open: state => !state.flags.mask_taken && !read('patient_card')(state) },
  { id: 'safe', at: 'direction_safe', round: 4, open: state => !state.flags.mask_taken && read('dance_card', 'patient_card')(state) },
  { id: 'tower_key', at: 'laundry_tower_key', round: 4, open: ({ flags }, slips) => !flags.tower_key_taken && slips.some(({ room }) => room === 'tower') },
  { id: 'accuse', at: 'ballroom_clock', round: 5, open: ({ flags }) => flags.mask_taken },
];
const SLIPS = 4;
const nightWaits = ({ flags }) => flags.pump_on && !flags.case_solved && !flags.car_started;

/** What he can do about the case now: the lowest round of all that he can walk to, and in it the nearest. */
function ofTheNight(world, state) {
  const slips = slipsWanted(world, state), hops = doorsAway(world, state.room, passable(state));
  const all = [...NIGHT.filter(({ open }) => open(state, slips)), ...slips.map(({ id }) => ({ id, at: id, round: SLIPS }))]
    .map(one => ({ ...one, away: hops[find(world, one.at).room] })).filter(({ away }) => away !== undefined);
  return all.reduce((best, one) => (best && (best.round - one.round || best.away - one.away) <= 0 ? best : one), null);
}

/** What to do now, and after it what he may do besides: [{id, at, room, thing, night}]. In the rooms of act2 the case comes first,
 *  everywhere else the goal. night: it is about the case; at a black slip id and at are the id of its Spot. */
export function tasks(world, state) {
  const met = world.goals.findLastIndex(({ until }) => state.flags[until]);
  const { until } = world.goals[Math.min(met + 1, world.goals.length - 1)];
  const next = PARTS[until].find(({ done }) => !done?.(state)) ?? PARTS[until].at(-1), night = nightWaits(state) && ofTheNight(world, state);
  const all = [next, ...(ringWaits(state) ? [RING] : [])];
  if (night) all.splice(ACT2_ROOMS.includes(state.room) ? 0 : all.length, 0, night);
  return all.map(one => ({ id: one.id, at: one.at, ...find(world, one.at), night: one === night }));
}

/** The doors from Jhon to a room, in order: those that are open, and those that he can open now. The way keeps out of the room
 *  where Herr Glocke is, even if that takes longer, unless there is no other. */
export function wayTo(world, state, to) {
  const { stalker } = state, his = stalker.phase === 'absent' ? null : stalker.room;
  const usable = passable(state), quiet = door => usable(door) && (door.to !== his || his === to);
  const way = [], counts = route(world, state.room, to, quiet) ? quiet : usable;
  for (let from = state.room; from !== to; from = way.at(-1).to) way.push(route(world, from, to, counts).door);
  return way;
}

/** The case, for "What now?": the newest black slip that still rules out a name he has not struck (else the newest one), what it concludes,
 *  and the names it rules out, {who: ['tobler'], ...}. disagree: how many of his marks the slips do not bear out (not named). null before a slip. */
export function caseHelp(world, state) {
  if (!state.case?.found.length) return null;
  const marks = marksOf(world, state), clues = cluesOf(world, state), ruled = clue => ruledOut(world, [clue]);
  const open = clue => Object.entries(ruled(clue)).some(([column, options]) => Object.keys(options).some(option => !marks[column].includes(option)));
  const clue = [...clues].reverse().find(open) ?? clues.at(-1), out = struckOut(world, state);
  const disagree = Object.entries(marks).reduce((n, [column, list]) => n + (state.case.lit.includes(column) ? 0 : list.filter(option => !out[column][option]).length), 0);
  return { clue, names: Object.fromEntries(Object.entries(ruled(clue)).map(([column, options]) => [column, Object.keys(options)])), disagree };
}

const helpOf = state => (state.help ??= { open: {} });

/** The help for a puzzle is 'puzzle:<id>', and ends with the same solution as that of the goal. */
const twin = id => (id.startsWith('puzzle:') ? id.slice(7) : `puzzle:${id}`);

/** How many steps of a task he has opened. */
export function opened(state, id) {
  const open = state.help?.open ?? {};
  return open[twin(id)] === STEPS ? STEPS : open[id] ?? 0;
}

/** The help is on the screen; with an id he asks for one step more. The interface calls this while the rules stand still.
 *  The bells begin afresh, because the order that the help shows only holds from the first bell on. */
export function askHelp(state, id = null) {
  const help = helpOf(state);
  if (state.puzzle === 'bells') state.puzzles.bells.values = [];
  if (id) help.open[id] = Math.min(STEPS, opened(state, id) + 1);
}
