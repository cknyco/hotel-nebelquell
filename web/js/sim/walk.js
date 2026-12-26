/** Walking for everyone the rules move, footsteps, and keeping bodies apart. */
import { lift, roomOf, sound } from './bus.js';
import { bearing, distance, heading, slide, turnTo } from './geometry.js';
import { ARRIVED, nextPoint } from './nav.js';

const LOOK_UP = 0.2;            // seconds between two looks at the map
const FACING = 0.9;             // turns on the spot until the way is ahead within this angle

/** Moves an actor and plays a step after every `stride` metres. Returns the distance covered. */
export function stepBy(g, actor, radius, dx, dy, { name, gain, stride }) {
  const before = actor.pos;
  actor.pos = slide(roomOf(g), before, radius, dx, dy);
  const covered = distance(before, actor.pos);
  actor.stride += covered;
  if (actor.stride >= stride) {
    actor.stride = 0;
    sound(g, name, lift(actor.pos, 0), gain);
  }
  return covered;
}

/** Turns towards a point in plain view and walks to it. True once it is there. */
export function walkTo(g, actor, radius, point, { speed, turn }, step) {
  const left = distance(actor.pos, point);
  if (left < ARRIVED) return true;
  actor.yaw = turnTo(actor.yaw, heading(actor.pos, point), turn * g.dt);
  if (Math.abs(bearing(actor, point)) < FACING) {
    const part = Math.min(1, speed * g.dt / left);
    stepBy(g, actor, radius, (point[0] - actor.pos[0]) * part, (point[1] - actor.pos[1]) * part, step);
  }
  return false;
}

/** Walks the shortest way round the furniture to any point. True once it is there. */
export function travel(g, actor, radius, target, pace, step) {
  if (distance(actor.pos, target) < ARRIVED) return true;
  actor.think -= g.dt;
  if (!actor.way || actor.think <= 0) {
    actor.way = nextPoint(roomOf(g), radius, actor.pos, target);
    actor.think = LOOK_UP;
  }
  if (walkTo(g, actor, radius, actor.way, pace, step)) actor.way = null;
  return false;
}

/** Pushes two bodies apart. `share` is the part of the way that `a` gives; furniture always wins. */
function part(g, a, aRadius, b, bRadius, share) {
  const room = roomOf(g), overlap = Math.min(aRadius + bRadius - distance(a.pos, b.pos), SHOVE * g.dt);
  if (overlap <= 0) return;
  const yaw = distance(a.pos, b.pos) < 1e-6 ? a.yaw : heading(b.pos, a.pos);
  const x = Math.cos(yaw) * overlap, y = Math.sin(yaw) * overlap;
  a.pos = slide(room, a.pos, aRadius, x * share, y * share);
  b.pos = slide(room, b.pos, bRadius, x * (share - 1), y * (share - 1));
}

const SHOVE = 6;                // m/s, so that nobody jumps when two bodies come to stand in each other
const UPRIGHT = ['idle', 'chase', 'lunge', 'hit', 'rise'];

export function keepApart(g) {
  const { state, world } = g, { player, companion, stalker } = state;
  const radiusOf = enemy => world.enemyTypes[enemy.type].radius;
  const upright = state.enemies.filter(e => e.room === state.room && UPRIGHT.includes(e.state));
  const glocke = stalker.phase !== 'absent' && stalker.room === state.room && stalker.state !== 'stunned';
  const solid = player.safe === 0;          // spared after a blow or a grip, he slips past: nobody can pin him down
  upright.forEach((e, i) => {
    for (const other of upright.slice(i + 1)) part(g, e, radiusOf(e), other, radiusOf(other), 0.5);
    if (glocke) part(g, e, radiusOf(e), stalker, world.stalker.radius, 1);
    if (solid) part(g, player, world.player.radius, e, radiusOf(e), 0.5);
  });
  if (glocke && solid) part(g, player, world.player.radius, stalker, world.stalker.radius, 1);
  if (companion.room === state.room) {      // Christoph makes way for Jhon, unless he is stuck in the crust
    part(g, companion, world.companion.radius, player, world.player.radius, companion.state === 'captive' ? 0 : 1);
  }
}
