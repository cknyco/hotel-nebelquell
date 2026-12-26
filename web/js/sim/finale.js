/** The last ninety seconds on the platform, boarding, and the last scene. */
import { emit, lift, sound } from './bus.js';
import { doorOf } from './building.js';
import { cameraFor } from './camera.js';
import { foundCount } from './difficulty.js';
import { fits, give } from './inventory.js';
import { maskComes, maskCaught } from './mask.js';
import { comeIn } from './stalker.js';
import { newcomer } from './steeped.js';
import { applyEffect, setFlag, startDialogue } from './story.js';

const TOLLS = [8, 5, 2];        // his bell sounds at the door this many seconds before he comes in
const NOBODY_LEFT = 3;          // so many times faster the motor winds up once he has carried the mask away: there is nothing more to hold out against
/** What is heard with a line of a last scene, by the number of the line. */
const CUES = { end_midnight: { 4: 'glocke_hum', 6: 'car_depart' }, end_guests: { 1: 'lights_on' } };

function startPhase(g, phase, seconds) {
  g.state.finale = { phase, t: 0, kit: g.state.finale?.kit ?? [] };
  emit(g, 'finale', { phase, seconds });
}

/** With the case solved nobody on the platform wakes, and Christoph finds other words at the desk. */
export const deskEffect = ({ world, state }, effect) =>
  (state.flags.case_solved && effect.sets?.includes('car_started') ? { ...effect, ...world.case.finale.start } : effect);

/** Flag car_started: Christoph goes to the desk and the motor winds up. */
export function startFinale(g) {
  g.state.companion.state = 'panel';
  startPhase(g, 'power', g.world.finale.powerSeconds);
}

/** What Christoph throws over waits until a pocket is free: nobody can get to the trunk now. */
function handOver(g) {
  const { world, state: { finale } } = g, left = [];
  for (const thing of finale.kit) {
    if (fits(world, g.state, thing.type, thing.count)) give(g, thing.type, thing.count, null);
    else left.push(thing);
  }
  finale.kit = left;
}

function beat(g, { gives = [], ...effect }) {
  applyEffect(g, effect);
  g.state.finale.kit.push(...gives.map(({ type, count }) => ({ type, count: foundCount(g, type, count) })));
  handOver(g);
  if (g.state.finale.kit.length) emit(g, 'inventory_full', { item: g.state.finale.kit[0].type });
}

export function updateFinale(g) {
  const { world, state } = g, def = world.finale;
  if (!state.finale) return;
  handOver(g);
  const solved = state.flags.case_solved && world.case.finale, before = state.finale.t;
  const over = solved && state.finale.phase === 'power' && before > def.stalkerAt && state.stalker.phase === 'absent';
  const now = state.finale.t += g.dt * (over ? NOBODY_LEFT : 1), passes = at => before < at && now >= at;
  if (state.finale.phase === 'board') {
    if (now >= def.boardSeconds) end(g, 'late');
    return;
  }
  const door = doorOf(world, def.stalkerDoor);
  if (TOLLS.some(early => passes(def.stalkerAt - early))) sound(g, 'glocke_toll', lift(door.pos, 1.5), 0.6);
  if (solved && passes(solved.guiltyAt)) maskComes(g, door);
  if (passes(def.stalkerAt)) comeIn(g, door, 'finale');
  if (solved && passes(def.stalkerAt)) maskCaught(g);
  for (const { at, effect } of (solved || def).beats) if (passes(at)) beat(g, effect);
  if (now < def.powerSeconds) return;
  state.companion.state = 'follow';
  setFlag(g, 'car_ready');
  applyEffect(g, def.readyEffect);
  startPhase(g, 'board', def.boardSeconds);
}

/** Both of them get into the car. */
export function finish(g) {
  const { flags, keyItems } = g.state, [withRing, without] = flags.case_solved ? ['midnight', 'peace'] : ['ring', 'rescued'];
  const ending = keyItems.includes('ring') ? withRing : without;
  setFlag(g, 'boarded');
  if (ending !== 'midnight') sound(g, 'car_depart');        // there the car leaves later, see CUES
  end(g, ending);
}

/** A line of a pausing dialogue has started. */
export function cue(g, { id, line }) {
  if (CUES[id]?.[line]) sound(g, CUES[id][line]);
}

/** The last scene belongs to the two of them: everyone else is gone from the room, unless they dance in it. */
export function end(g, ending) {
  const { world, state } = g, { dialogue, room, dancers = [] } = world.endings[ending];
  state.ending = ending;
  state.finale = null;
  state.stalker.phase = 'absent';
  if (room) takeTo(g, room);
  state.enemies = state.enemies.filter(e => e.room !== state.room);
  dancers.forEach((dancer, i) => state.enemies.push({ ...newcomer(world, state.room, { id: `dancer_${i}`, ...dancer }), anim: 'dance' }));
  state.player.heldBy = state.player.aim = null;
  if (ending === 'midnight') setDown(g);
  startDialogue(g, dialogue);
}

/** The scene plays in another room. Where they stand there is in the dialogue. */
function takeTo(g, room) {
  const { world, state } = g;
  state.room = state.companion.room = room;
  emit(g, 'room', { room, door: null });
  state.camera = cameraFor(world.rooms[room], state.player.pos, world.rooms[room].cameras[0].id);
  emit(g, 'camera', { camera: state.camera });
}

/** Herr Glocke has set his bell down beside the car. */
function setDown(g) {
  setFlag(g, 'bell_down');
  sound(g, 'bell_down', g.world.rooms[g.state.room].things.find(({ when }) => when.includes('bell_down')).pos);
}
