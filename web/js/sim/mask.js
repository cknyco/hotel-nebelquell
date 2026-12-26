/**
 * The last ninety seconds once the case is solved. Nobody gets up on the platform; only the one in the mask comes after them. Then
 * the bell sounds, and Herr Glocke is not looking at Jhon: he lifts the guilty one on his shoulder and carries them out by
 * the door through which he came. From the moment he comes in neither of the two can hurt anybody.
 */
import { emit, lift, setAnim, sound } from './bus.js';
import { doorOf } from './building.js';
import { ahead, distance, heading } from './geometry.js';
import { release } from './health.js';
import { isGuilty, letLoose, newcomer } from './steeped.js';
import { applyEffect } from './story.js';
import { travel } from './walk.js';

const DOORWAY = 1.2;            // seconds before the mask sets off
const ARM = 1;                  // metres at which Herr Glocke can take hold
const LIFT = 1.4;               // seconds until the other lies on his shoulder
const LEAVES = 0.5;             // metres before the door at which he is gone
const TURN = 2.2;
const STEP = { name: 'glocke_step', gain: 0.8, stride: 0.85 };

const guiltyOne = state => state.enemies.find(isGuilty);

/** Through the station door, whatever happened in the ballroom. */
export function maskComes(g, door) {
  const { world, state } = g, fresh = newcomer(world, state.room, { id: 'guilty', type: 'guilty', ...world.case.finale.guilty });
  const e = guiltyOne(state);
  if (e) Object.assign(e, fresh, { id: e.id });
  else state.enemies.push(fresh);
  sound(g, 'door_metal', lift(door.pos, 1.1));
  letLoose(g, DOORWAY);
  emit(g, 'mask', { by: state.room });
}

/** Herr Glocke stands in the door: the mask lets go of Jhon and does not move any more. */
export function maskCaught(g) {
  const { player, stalker } = g.state, e = guiltyOne(g.state);
  if (player.heldBy) release(g);
  const lies = ['dead', 'down', 'fall'].includes(e.state);
  Object.assign(e, { caught: true, state: lies ? 'dead' : 'idle' });
  setAnim(e, lies ? 'down' : 'idle');
  if (lies) return;
  e.yaw = heading(e.pos, stalker.pos);
  sound(g, 'mask_alert', lift(e.pos, 1.5));
}

/** One step of Herr Glocke, who hunts nobody now: to the mask, and with it back to the door. */
export function carryOut(g) {
  const { world, state } = g, { stalker } = state, e = guiltyOne(state), door = doorOf(world, world.finale.stalkerDoor);
  stalker.rest = Math.max(0, stalker.rest - g.dt);
  const carries = e.anim === 'carried', there = carries ? walk(g, ahead(door.pos, door.yaw, LEAVES)) : reaches(g, e);
  if (carries) Object.assign(e, { pos: [...stalker.pos], yaw: stalker.yaw });
  if (!there) return;
  if (!carries) return take(g, e);
  stalker.phase = 'absent';
  state.enemies = state.enemies.filter(one => one !== e);
  sound(g, 'glocke_door', lift(door.pos, 1.2), 0.7);
  applyEffect(g, world.case.finale.taken);                  // only now they can say what they have just seen
}

function walk(g, to) {
  const { world: { stalker: def }, state: { stalker } } = g;
  stalker.state = stalker.rest > 0 ? 'idle' : 'walk';
  setAnim(stalker, stalker.state);
  return stalker.rest === 0 && travel(g, stalker, def.radius, to, { speed: def.walk, turn: TURN }, STEP);
}

const reaches = (g, e) => walk(g, e.pos) || (g.state.stalker.rest === 0 && distance(g.state.stalker.pos, e.pos) < ARM);

function take(g, e) {
  const { stalker } = g.state;
  Object.assign(stalker, { rest: LIFT, way: null });
  sound(g, 'glocke_takes', lift(stalker.pos, 1.5));
  Object.assign(e, { pos: [...stalker.pos], yaw: stalker.yaw });
  setAnim(e, 'carried');
  emit(g, 'taken');
}
