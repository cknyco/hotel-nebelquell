/** Herr Glocke in the room Jhon is in: he walks, looks, swings his chain, can be stunned. For his rounds see rounds.js. */
import { emit, lift, roomOf, setAnim, sound } from './bus.js';
import { rulesOf } from './difficulty.js';
import { ahead, bearing, distance, heading, sees, turnTo } from './geometry.js';
import { hurt } from './health.js';
import { randomSpot } from './nav.js';
import { between } from './rng.js';
import { DOOR_ARRIVE } from './types.js';
import { travel } from './walk.js';

const NOTICE = { far: 9, near: 2.5, view: 1.7, forget: 5 };     // metres, half angle, seconds unseen
const TURN = 2.2;
const SWING = { seconds: 1.5, lands: 0.7, tracks: 0.45, start: 0.85, slack: 0.1, arc: 0.9, rest: 0.9, mercy: 1.8 };
const RECOVER = 1.8;
const CALM = 25;                // seconds he keeps away after coming round alone
const PAUSE = [0.8, 2.2];       // he listens between two walks
const DOORWAY = 1.2;            // he stops in the door for a moment
const STEP = { name: 'glocke_step', gain: 0.8, stride: 0.85 };

export const isAwake = stalker => stalker.phase !== 'absent' && !['stunned', 'recover'].includes(stalker.state);

function become(stalker, state, seconds = 0) {
  stalker.state = state;
  stalker.timer = seconds;
  setAnim(stalker, state);
}

/** He comes into Jhon's room through a door. */
export function comeIn(g, door, phase) {
  const { state: { stalker, player, room }, world } = g;
  Object.assign(stalker, {
    phase, room, pos: ahead(door.pos, door.yaw, DOOR_ARRIVE), yaw: door.yaw,
    goal: phase === 'roam' ? null : [...player.pos], rest: DOORWAY, wait: world.stalker.roomSeconds, way: null, door: null, unseen: 0, toll: 0,
  });
  become(stalker, 'idle');
  sound(g, 'glocke_door', lift(door.pos, 1.2));
  emit(g, 'stalker_enter', { door: door.id });
}

function notices(g) {
  const { stalker, player } = g.state, d = distance(stalker.pos, player.pos);
  if (d < NOTICE.near || d < g.noise * 1.5) return true;
  return d < NOTICE.far && Math.abs(bearing(stalker, player.pos)) < NOTICE.view
    && sees(roomOf(g), stalker.pos, player.pos);
}

/** One step in Jhon's room. Returns true when he has reached the door he wants to leave by. */
export function haunt(g) {
  const { world, state: { stalker, player } } = g, def = world.stalker, pace = { speed: def.walk, turn: TURN };
  if (stalker.state === 'swing') return swing(g, def);
  stalker.rest = Math.max(0, stalker.rest - g.dt);
  if (stalker.rest > 0) return become(stalker, 'idle');

  if (stalker.phase === 'finale' || notices(g)) {
    if (stalker.phase === 'roam') Object.assign(stalker, { phase: 'chase', toll: 0, door: null });
    stalker.unseen = 0;
    stalker.goal = [...player.pos];
  } else {
    stalker.unseen += g.dt;
  }
  if (stalker.phase === 'chase' && stalker.unseen > NOTICE.forget) {
    stalker.phase = 'roam';
    stalker.wait = world.stalker.roomSeconds;           // he searches this long, then goes on
  }
  if (stalker.phase !== 'roam' && !player.heldBy && distance(stalker.pos, player.pos) < def.reach * SWING.start
    && sees(roomOf(g), stalker.pos, player.pos)) {
    stalker.yaw = turnTo(stalker.yaw, heading(stalker.pos, player.pos), TURN * g.dt);
    if (Math.abs(bearing(stalker, player.pos)) > SWING.arc / 2) return become(stalker, 'idle');
    become(stalker, 'swing', SWING.seconds);
    return sound(g, 'glocke_swing', lift(stalker.pos, 1.5));
  }
  stalker.goal ??= randomSpot(g.state, roomOf(g), def.radius);
  become(stalker, 'walk');
  if (stalker.goal && !travel(g, stalker, def.radius, stalker.goal, pace, STEP)) return;
  if (stalker.door) return true;
  stalker.goal = null;
  stalker.rest = between(g.state, ...PAUSE);
}

function swing(g, def) {
  const { stalker, player } = g.state, before = SWING.seconds - stalker.timer;
  stalker.timer = Math.max(0, stalker.timer - g.dt);
  if (before < SWING.tracks) stalker.yaw = turnTo(stalker.yaw, heading(stalker.pos, player.pos), TURN * g.dt);
  if (before < SWING.lands && SWING.seconds - stalker.timer >= SWING.lands) {
    const hit = distance(stalker.pos, player.pos) < def.reach + SWING.slack && player.safe === 0
      && Math.abs(bearing(stalker, player.pos)) < SWING.arc && sees(roomOf(g), stalker.pos, player.pos);
    if (hit) {
      hurt(g, def.damage, 'glocke');
      stalker.rest = SWING.mercy;                          // time to get out of the corner
    }
  }
  if (stalker.timer === 0) {
    stalker.rest = Math.max(stalker.rest, SWING.rest);
    become(stalker, 'idle');
  }
}

/** The first flare, the third, the fifth and the seventh each keep him on his knee for stunSeconds more, all through the game. */
const MOST = 4, sharesOf = flares => Math.min(MOST, Math.ceil(flares / 2));

/** Buckshot adds up; a flare works at once. */
export function hurtStalker(g, damage, stuns) {
  const { world, state: { stalker } } = g;
  sound(g, 'glocke_hit', lift(stalker.pos, 2));
  if (stalker.state === 'recover') return;
  stalker.stagger += damage;
  if (!stuns && stalker.stagger < world.stalker.stunDamage) return;
  stalker.stagger = 0;
  const before = stalker.flares ?? 0, shares = stuns ? sharesOf(before + 1) : 1;
  if (stuns) stalker.flares = before + 1;
  const seconds = world.stalker.stunSeconds * rulesOf(g.state).stun * shares;
  become(stalker, 'stunned', seconds);
  sound(g, 'glocke_stunned', lift(stalker.pos, 2));
  emit(g, 'stalker_stunned', { seconds, longer: stuns && before > 0 && shares > sharesOf(before) });
}

/** Runs while he is stunned or getting up, wherever Jhon is. */
export function comeRound(g) {
  const { stalker, room } = g.state, here = stalker.room === room;
  stalker.timer = Math.max(0, stalker.timer - g.dt);
  if (stalker.timer > 0) return;
  if (stalker.state === 'stunned') {
    become(stalker, 'recover', RECOVER);
    if (here) {
      sound(g, 'glocke_recover', lift(stalker.pos, 2));
      emit(g, 'stalker_recover');
    }
    return;
  }
  become(stalker, 'idle');
  Object.assign(stalker, { goal: null, unseen: 0, rest: 0 });
  if (stalker.phase === 'chase' && !here) Object.assign(stalker, { phase: 'roam', door: null, calm: CALM });
}
