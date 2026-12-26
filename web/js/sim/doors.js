/** Doors: locks, and the change from one room to the next. */
import { emit, lift, roomOf, setMode, sound } from './bus.js';
import { cameraFor } from './camera.js';
import { bringAlong } from './companion.js';
import { ahead } from './geometry.js';
import { turnRadio } from './radio.js';
import { jhonMoved } from './rounds.js';
import { resettle, spawnSteeped } from './steeped.js';
import { holds, setFlag } from './story.js';
import { DOOR_ARRIVE, DOOR_SECONDS } from './types.js';

const SOUNDS = { metal: 'door_metal', sluice: 'door_metal', lift: 'lift_ride' };     // by the style of the door; all others are of wood

/** Can he open it from this side now? In a save from before a door was built it is missing, and open if it has no lock. */
export const opens = (state, lock) => !lock || lock.kind === 'bolt'
  || (lock.kind === 'key' && state.keyItems.includes(lock.item))
  || (lock.kind === 'flag' && Boolean(state.flags[lock.flag]))
  || (lock.kind === 'lift' && holds(state, lock.when));

/** Can he go through it now, perhaps after unlocking it? */
export const passable = state => door => Boolean(state.doors[door.id]) || opens(state, door.lock);

/** The use button at a door: the first press unlocks, the next one goes through. */
export function useDoor(g, door) {
  const { world, state } = g, { lock } = door, here = lift(door.pos, 1.1);
  if (state.finale) {
    sound(g, 'door_locked', here);
    return emit(g, 'message', { text: world.finale.doorText });
  }
  if (state.doors[door.id] || !lock) {
    sound(g, SOUNDS[door.style] ?? 'door_wood', here);
    state.transition = { door: door.id, t: 0 };
    return setMode(g, 'door');
  }
  if (!opens(state, lock)) {
    sound(g, 'door_locked', here);
    return emit(g, 'locked', { door: door.id, text: lock.text });
  }
  unlock(g, door);
}

function unlock(g, { id, toDoor, pos, lock }) {
  const { state } = g;
  state.doors[id] = state.doors[toDoor] = true;
  if (lock.takes) state.keyItems = state.keyItems.filter(item => item !== lock.item);
  sound(g, lock.sound ?? 'door_unlock', lift(pos, 1.1));
  emit(g, 'unlock', { door: id, text: lock.openText, item: lock.item ?? null });
}

/** Once there is water for it the lift comes by itself, as soon as he is in its room: nothing else says that there is a way up now. */
export function callLift(g) {
  const door = roomOf(g).doors.find(({ id, lock }) => lock?.kind === 'lift' && !g.state.doors[id] && opens(g.state, lock));
  if (door) unlock(g, door);
}

/** Mode door: the room changes at half time. */
export function runTransition(g) {
  const { state, dt } = g, { transition } = state, half = DOOR_SECONDS / 2, before = transition.t;
  transition.t += dt;
  if (before < half && transition.t >= half) enter(g, roomOf(g).doors.find(d => d.id === transition.door));
  if (transition.t < DOOR_SECONDS) return;
  state.transition = null;
  setMode(g, 'play');
}

function enter(g, door) {
  const { world, state } = g, from = state.room, { player } = state;
  turnRadio(g, false);
  resettle(world, state);
  spawnSteeped(world, state, from);
  if (from === world.stalker.intro.room && state.flags[world.stalker.intro.flag]) setFlag(g, 'escaped');

  state.room = door.to;
  if (!state.visited.includes(door.to)) state.visited.push(door.to);
  const entry = roomOf(g).doors.find(d => d.id === door.toDoor), arrival = ahead(entry.pos, entry.yaw, DOOR_ARRIVE);
  Object.assign(player, { pos: arrival, yaw: entry.yaw, anim: 'idle', animTime: 0 });
  resettle(world, state, arrival);
  bringAlong(g, entry);
  jhonMoved(g, from, door, arrival);
  emit(g, 'room', { room: state.room, door: entry.id });
  state.camera = cameraFor(roomOf(g), arrival, roomOf(g).cameras[0].id);
  emit(g, 'camera', { camera: state.camera });
}
