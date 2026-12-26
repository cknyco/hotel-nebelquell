/** What the test player wants next. It only looks at the state, so it can take over any game at any point. */
import { herbCount, TEAS } from '../web/js/sim/brewing.js';
import { doorsAway, find, route, thingsIn } from '../web/js/sim/building.js';
import { foundCount } from '../web/js/sim/difficulty.js';
import { slipsIn, slipsWanted } from '../web/js/sim/evidence.js';
import { distance } from '../web/js/sim/geometry.js';
import { fits } from '../web/js/sim/inventory.js';
import { passable } from '../web/js/sim/doors.js';
import { holds } from '../web/js/sim/story.js';
import { thingIn, types, world } from './driver.js';

/** The best tea he can brew now, or undefined. Until he has both guns from the gallery he keeps his pockets for them. */
export function nextTea(state) {
  if (!state.taken.gallery_flare_gun || !state.inventory.includes(null)) return undefined;
  return ['holy_tea', 'mender_tea', 'breath_tea', 'steady_tea'].find(tea => TEAS[tea].needs.every(herb => herbCount(state, herb)));
}

const noted = note => state => state.notes.includes(note);
const flag = name => state => state.flags[name];

/** [room, thing, is it done?, only for this ending]. The first one that is not done is next. UPSTAIRS stands for all that he does there. */
const UPSTAIRS = 'upstairs';
const TASKS = [
  ['office', 'office_call_1', state => state.flags.call_1 || state.flags.gallery_key_taken],
  ['office', 'office_pistol', state => state.taken.office_pistol],
  ['kitchen', 'kitchen_freezer_key', state => state.taken.kitchen_freezer_key],
  ['kitchen', 'kitchen_locker', flag('gallery_key_taken')],
  ['gallery', 'gallery_page', noted('diary_page')],
  ['library', 'library_diary', noted('diary')],
  ['library', 'library_glasses', flag('cabinet_open')],
  ['treatment', 'treatment_call', state => state.flags.call_2 || state.flags.fuse_taken],
  ['treatment', 'treatment_order', noted('standing_order')],
  ['boiler', 'boiler_fuse', flag('fuse_taken')],
  ['boiler', 'boiler_kitchen', flag('escaped')],
  ['office', 'office_call_3', state => state.flags.call_3 || state.flags.pump_on],
  ['treatment', 'treatment_pump', flag('pump_on')],
  [UPSTAIRS, ({ early }) => early],
  ['treatment', 'treatment_valves', flag('flask_filled')],
  ['treatment', 'treatment_rule', noted('bell_rule')],
  ['baths', 'baths_bells', flag('pool_drained')],
  ['boiler', 'boiler_ring', flag('ring_found'), ['ring', 'midnight']],
  ['spring', 'spring_christoph', flag('rescued')],
  ['office', 'office_radio', (state, saved) => saved.rescued],
  [UPSTAIRS, () => true],
  ['lobby', 'lobby_sign', () => false, ['guests']],
  ['station', 'station_desk', flag('car_started')],
];

/** The Night of the Masks: [thing, is it done?, what comes before it, only on a tour of the whole house]. The nearest one first. */
const CASE = [
  ['corridor_call', state => state.flags.call_4 || state.flags.rescued],
  ['room22_radio', state => state.visited.includes('room22'), [], true],
  ['corridor_invitation', noted('invitation'), [], true],
  ['cardroom_book', noted('house_book'), [], true],
  ['room14_card', noted('dance_card')],
  ['surgery_card', noted('patient_card')],
  ['direction_plan', noted('spring_plan'), [], true],
  ['direction_safe', flag('mask_taken'), ['dance_card', 'patient_card']],
  ['laundry_book', noted('washing_book'), [], true],
  ['laundry_tower_key', flag('tower_key_taken')],
  ['winecellar_kitchen', state => state.doors.winecellar_kitchen, [], true],
  ['ballroom_cardroom', state => state.doors.ballroom_cardroom, [], true],
  ['tower_list', noted('shoe_list'), [], true],
  ['room22_rest', state => state.flags['done:room22_rest'] || !state.flags.rescued, [], true],
];

/** What he does upstairs: all that he needs for the clock, or on a tour everything there is, and then the clock if he wants to say it. */
function upstairs(state, { solve, tour }) {
  if (state.flags.case_solved || !(solve || tour)) return null;
  if (!state.visited.includes('corridor')) return thingIn('lobby', 'lobby_corridor');
  const hops = doorsAway(world, state.room, passable(state)), slips = tour ? Object.keys(world.rooms).flatMap(room => slipsIn(world, state, room)) : slipsWanted(world, state);
  const open = CASE.filter(([, done, after = [], extra]) => !done(state) && after.every(note => state.notes.includes(note)) && (tour || !extra)).map(([id]) => id);
  const next = [...open, ...slips.map(({ id }) => id)].map(id => find(world, id)).filter(({ room }) => room in hops)
    .reduce((best, one) => (best && hops[best.room] <= hops[one.room] ? best : one), null);
  return next?.thing ?? (solve ? thingIn('ballroom', 'ballroom_clock') : null);
}

/** The way to a thing: the thing itself in this room, otherwise the next door. */
function towards(state, room, thing, name) {
  if (room === state.room) return { thing, name };
  const way = route(world, state.room, room, passable(state));
  if (!way) throw new Error(`no way from ${state.room} to ${room} for ${name}`);
  return { thing: way.door, name: `${name} by ${way.door.id}` };
}

/** Something that shines in the room he is in and that fits into his pockets. The fuse can wait until he comes for it. */
export const lootIn = state => thingsIn(world, state, state.room).find(i => i.id !== 'boiler_fuse'
  && fits(world, state, i.type, foundCount({ world, state }, i.type, i.count)));

/** `goal` is what he has set his mind on, see Bot; `saved` holds the flags of the last save. */
export function nextTask(state, goal, saved) {
  const { ending } = goal, isSaved = () => Object.keys(state.flags).every(name => saved[name]);
  if (state.finale) return holdOut(state, ending);
  const loot = lootIn(state);
  if (loot) return { thing: loot, name: `taking ${loot.id}` };
  if (state.room === 'office' && nextTea(state)) return { thing: thingIn('office', 'office_stove'), name: 'brewing tea' };
  if (state.room === 'office' && !isSaved()) return { thing: thingIn('office', 'office_radio'), name: 'saving' };
  if (state.room === 'room22' && !isSaved()) return { thing: thingIn('room22', 'room22_radio'), name: 'saving upstairs' };
  if (state.room === 'office' && state.taken.gallery_shotgun && state.inventory.some(s => s?.type === 'knife')) {
    return { thing: thingIn('office', 'office_trunk'), name: 'storing the knife' };
  }
  for (const [room, id, done, only] of TASKS) {
    if (room === UPSTAIRS) {
      const thing = id(goal) && upstairs(state, goal);
      if (thing) return towards(state, find(world, thing.id).room, thing, thing.id);
      continue;
    }
    if (done(state, saved) || (only && !only.includes(ending))) continue;
    const thing = thingIn(room, id);
    if (thing.when && !holds(state, thing.when)) {
      if (id === 'boiler_ring' && state.flags.rescued) {
        return towards(state, room, thingIn(room, 'boiler_ring_together'), id);
      }
      if (id !== 'boiler_ring') continue;
    }
    return towards(state, room, thing, id);
  }
  throw new Error('nothing left to do');
}

/** On the platform: stay in the corner that is furthest from trouble, then get in, or miss the car on purpose. */
export function holdOut(state, ending) {
  if (state.finale.phase === 'board' && ending !== 'late') {
    return { thing: thingIn('station', 'station_board'), name: 'boarding' };
  }
  const { stalker, player } = state, corners = [[3.5, 7.2], [10, 5], [8.5, 1.5], [3.4, 2.8]];
  const threats = state.enemies.filter(e => e.room === 'station' && !['dormant', 'dead', 'down'].includes(e.state) && !e.caught);
  if (!state.flags.case_solved && stalker.room === 'station') threats.push(stalker);
  const safety = p => Math.min(9, ...threats.map(t => distance(t.pos, p))) - 0.3 * distance(player.pos, p);
  return { at: corners.reduce((a, b) => (safety(a) >= safety(b) ? a : b)), name: 'holding out' };
}
