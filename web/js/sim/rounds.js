/** Herr Glocke's rounds through the house: following, giving up, coming back, and the bell that always warns of him. */
import { lift, roomOf, setAnim, sound } from './bus.js';
import { doorOf, route } from './building.js';
import { ahead, distance } from './geometry.js';
import { carryOut } from './mask.js';
import { pathLength, randomSpot } from './nav.js';
import { pick } from './rng.js';
import { comeIn, comeRound, haunt, isAwake } from './stalker.js';

const CALM = 35;                // seconds in which he keeps away after losing Jhon
const FOLLOW = 2;               // seconds he needs for the door itself
const TRAIL = 2;                // he loses Jhon's trail when he is more doors ahead
const NEAR_DOOR = 2.8;          // he does not come in while Jhon stands this close to the door
const FAR = 4.5;                // distance at which he stands when Jhon walks in on him
const WARNING = 3;              // the last toll sounds this long before he comes in
const TOLL = [                  // by the number of doors between them: seconds between tolls, gain
  { every: 2.6, gain: 0.8 }, { every: 4, gain: 0.45 }, { every: 7, gain: 0.2 },
];

/** Doors he goes through: anything Jhon has opened, except into rooms he keeps out of. */
const usable = g => door => (g.state.doors[door.id] || !door.lock) && !g.world.stalker.safeRooms.includes(door.to);

export function updateStalker(g) {
  const { state } = g, { stalker } = state;
  if (stalker.phase === 'absent') return;
  if (!isAwake(stalker)) return comeRound(g);
  ring(g);
  if (state.flags.case_solved) return carryOut(g);          // he hunts nobody now
  if (stalker.room !== state.room) return roam(g);
  if (stalker.phase === 'roam' && !stalker.door) {
    stalker.wait -= g.dt;                               // he searches the room this long
    if (stalker.wait <= 0) headOut(g);
  }
  if (haunt(g)) leave(g);
}

function ring(g) {
  const { world, state } = g, { stalker } = state;
  stalker.toll -= g.dt;
  if (stalker.toll > 0) return;
  const way = route(world, state.room, stalker.room, () => true), { every, gain } = TOLL[way.hops] ?? TOLL.at(-1);
  stalker.toll = every;
  if (way.hops >= TOLL.length) return;
  if (way.hops > 0) return sound(g, 'glocke_toll', lift(way.door.pos, 1.5), gain);
  const near = Math.max(0, 1 - distance(stalker.pos, state.player.pos) / 10);
  sound(g, 'glocke_toll', lift(stalker.pos, 2), gain + 0.2 * near);
}

/** Out of sight he only counts seconds and doors. */
function roam(g) {
  const { world, state } = g, { stalker, player } = state;
  setAnim(stalker, 'walk');
  stalker.calm = Math.max(0, stalker.calm - g.dt);
  const before = stalker.wait;
  stalker.wait -= g.dt;
  const door = stalker.door && doorOf(world, stalker.door), coming = door?.to === state.room;
  if (coming && before > WARNING && stalker.wait <= WARNING) stalker.toll = 0;
  if (stalker.wait > 0) return;
  if (coming) {
    const entry = doorOf(world, door.toDoor);
    if (distance(player.pos, entry.pos) > NEAR_DOOR) return comeIn(g, entry, stalker.phase);
    stalker.wait = 0.5;
    return;
  }
  if (door) stalker.room = door.to;
  stalker.wait = world.stalker.roomSeconds;
  stalker.door = nextDoor(g)?.id ?? null;
}

/** Towards Jhon while he follows him or has been away long enough; otherwise anywhere else. */
function nextDoor(g) {
  const { world, state } = g, { stalker } = state;
  if (stalker.phase === 'chase' || stalker.calm === 0) {
    const way = route(world, stalker.room, state.room, usable(g));
    if (way && (stalker.phase === 'roam' || way.hops <= TRAIL)) return way.door;
    giveUp(stalker);
  }
  const others = world.rooms[stalker.room].doors.filter(d => usable(g)(d) && d.to !== state.room);
  return others.length ? pick(state, others) : null;
}

function giveUp(stalker) {
  Object.assign(stalker, { phase: 'roam', calm: CALM });
}

/** He has searched the room: he walks to the nearest door. */
function headOut(g) {
  const { stalker } = g.state, doors = roomOf(g).doors.filter(usable(g));
  stalker.wait = g.world.stalker.roomSeconds;
  if (!doors.length) return;
  const door = doors.reduce((a, b) => (distance(a.pos, stalker.pos) < distance(b.pos, stalker.pos) ? a : b));
  Object.assign(stalker, { door: door.id, goal: ahead(door.pos, door.yaw, 0.5) });
}

function leave(g) {
  const { stalker } = g.state, door = doorOf(g.world, stalker.door);
  giveUp(stalker);
  Object.assign(stalker, { room: door.to, door: null, goal: null, way: null });
  sound(g, 'glocke_door', lift(door.pos, 1.2), 0.7);
}

/** Jhon has gone through a door: does Herr Glocke follow, turn away, or is he waiting on the other side? */
export function jhonMoved(g, from, door, arrival) {
  const { world, state } = g, { stalker } = state, { radius, walk, roomSeconds, safeRooms } = world.stalker;
  if (stalker.phase === 'absent') return;
  if (stalker.room === state.room) {
    Object.assign(stalker, { door: null, goal: null, way: null, rest: 1, unseen: 0, wait: roomSeconds });
    if (isAwake(stalker)) Object.assign(stalker, { state: 'idle', anim: 'idle', timer: 0, pos: farFrom(g, arrival) });
    return;
  }
  if (safeRooms.includes(state.room)) {
    giveUp(stalker);
    Object.assign(stalker, { door: null, wait: roomSeconds });
  } else if (stalker.room === from && stalker.phase === 'chase' && isAwake(stalker)) {
    stalker.door = door.id;
    const seconds = pathLength(world.rooms[from], radius, stalker.pos, door.pos) / walk + FOLLOW;
    stalker.wait = Math.max(WARNING + 0.5, seconds);
  } else if (stalker.phase === 'roam' && stalker.door && doorOf(world, stalker.door).to === state.room) {
    stalker.wait = Math.max(stalker.wait, WARNING + 0.5);       // never through the door without a warning
  }
}

function farFrom(g, arrival) {
  const { state, world } = g, spots = [];
  for (let i = 0; i < 12; i++) spots.push(randomSpot(state, roomOf(g), world.stalker.radius) ?? state.stalker.pos);
  return spots.find(p => distance(p, arrival) > FAR)
    ?? spots.reduce((a, b) => (distance(a, arrival) > distance(b, arrival) ? a : b));
}
