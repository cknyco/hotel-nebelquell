/** The Steeped: they lie, wander, notice, shamble closer, lunge, hold on, fall, and sometimes get up again. */
import { gripFactor } from './brewing.js';
import { emit, lift, roomOf, setAnim, sound } from './bus.js';
import { rulesOf } from './difficulty.js';
import { ahead, bearing, distance, heading, sees, slide, turnTo } from './geometry.js';
import { hold, hurt, release } from './health.js';
import { randomSpot, straight } from './nav.js';
import { between, chance } from './rng.js';
import { holds } from './story.js';
import { WAKE_DISTANCE } from './types.js';
import { travel, walkTo } from './walk.js';

const STROLL = { far: 2.5, pace: 0.6, rest: [2, 6] };
const NOTICE = { near: 1.5, view: 1.5, forget: 7 };     // metres from behind, half angle of sight, seconds unseen
const MOAN = 14;                // seconds between two calls, on average
const TURN = 2.4;
const HUNGRY = { distance: 4, pace: 1.5 };            // they shamble faster once he is close
const PACK = 6;                 // one that notices him wakes the others this near
const LUNGE = { windUp: 0.35, dash: 0.6, aim: 0.45, contact: 0.13, recover: 1.1 };
const GRIP = { seconds: 2.7, bites: [1.0, 2.2], distance: 0.62, shove: 0.9, around: 1.7, recover: 2.2 };
const GLOAT = 3;                // instead of GRIP.recover: so long the one in the mask only looks at him, and he can run
const REEL = 3.6;               // m/s at which a shoved one stumbles back
const STAGGER = { poise: 60, seconds: 0.6 };            // damage that makes one stop
const KNOCK = { damage: 65, legs: 50, seconds: [2, 3.5] };   // one heavy hit, or this much into the legs
const FALL = 1.1, RISE = 1.9;
const RETURN = { chance: 0.35, hp: 0.4, seconds: [5, 10] };   // some get up once more
const CROWD = 1.3;              // distance they keep while another one has him, or he is spared
const DOORSTEP = 2.6;           // nobody waits closer than this to where Jhon comes in
const STEP = { name: 'step_steeped', gain: 0.35, stride: 0.5 };
const DANCING_SHOE = { name: 'step_mask', gain: 0.35, stride: 0.75 };
/** The one in the mask is no Steeped, and sounds like none of them. */
const MASK = { steeped_alert: 'mask_alert', steeped_lunge: 'mask_lunge', steeped_hurt: 'mask_hurt', steeped_fall: 'mask_fall', steeped_rise: 'mask_alert', steeped_moan: null };

/** How often he has to press to get free, with the difficulty and the tea. */
export const pressesToFree = state => Math.ceil(rulesOf(state).presses * gripFactor(state));

export const isGuilty = ({ type }) => type === 'guilty';

/** One of them as he is before anything has happened to him. */
export const newcomer = (world, room, { id, type, pos, yaw, pose }) => ({
  id, type, room, pos: [...pos], yaw, hp: world.enemyTypes[type].hp, state: pose === 'down' ? 'dormant' : 'idle',
  anim: pose === 'down' ? 'down' : 'idle', animTime: 0, timer: 0,
  rest: 0, unseen: 0, poise: 0, stride: 0, think: 0, way: null, waking: false, risen: false, shoved: 0,
});

/** Adds everyone whose time has come, except in `skip`, the room Jhon is in. Once the case is solved nobody gets up any more. */
export function spawnSteeped(world, state, skip) {
  for (const [room, { enemies }] of Object.entries(world.rooms)) {
    if (room === skip) continue;
    for (const one of enemies) {
      if (!holds(state, one.when) || (state.flags.case_solved && !isGuilty(one)) || state.enemies.some(e => e.id === one.id)) continue;
      state.enemies.push(newcomer(world, room, one));
    }
  }
}

/** It has been said aloud: all of them lie down for good, those in this room before his eyes, and the guilty one lets go of the wall. */
export function layToRest(g) {
  const { world, state } = g, tired = state.enemies.filter(e => e.state !== 'dead' && !isGuilty(e));
  const here = tired.filter(e => e.room === state.room);
  for (const e of tired) {
    const upright = here.includes(e) && !['dormant', 'down', 'fall'].includes(e.state);
    e.hp = 0;
    become(e, upright ? 'fall' : 'dead', upright ? FALL : 0, upright ? 'fall' : 'down');
  }
  emit(g, 'rest', { ids: [...here, ...tired.filter(e => !here.includes(e))].map(({ id }) => id) });
  spawnSteeped(world, state, null);
}

/** The one in the mask is up and has seen Jhon, but gives him a few seconds. */
export function letLoose(g, seconds) {
  const e = g.state.enemies.find(isGuilty);
  Object.assign(e, { unseen: 0, rest: seconds });
  become(e, 'chase', 0, 'idle');
  call(g, e, 'steeped_alert');
}

/** When Jhon leaves they lose him; when he comes in, nobody stands right behind the door. */
export function resettle(world, state, doorstep) {
  for (const e of state.enemies) {
    if (e.room !== state.room || !['idle', 'chase', 'lunge', 'bite', 'hit'].includes(e.state)) continue;
    Object.assign(e, { state: 'idle', anim: 'idle', timer: 0, way: null, rest: 0 });
    const { pos } = world.rooms[e.room].enemies.find(s => s.id === e.id);
    if (doorstep && distance(e.pos, doorstep) < DOORSTEP) e.pos = [...pos];
  }
}

function become(e, state, seconds, anim) {
  Object.assign(e, { state, timer: seconds, way: null });
  setAnim(e, anim);
}

function call(g, e, name, gain = 1) {
  const own = isGuilty(e) && name in MASK ? MASK[name] : name;
  if (own) sound(g, own, lift(e.pos, 1.5), gain);
}
const stepOf = e => (isGuilty(e) ? DANCING_SHOE : STEP);

function notices(g, e, def) {
  const { player } = g.state, d = distance(e.pos, player.pos);
  if (d < g.noise) return true;
  if (d > def.sight || !sees(roomOf(g), e.pos, player.pos)) return false;
  return d < NOTICE.near || Math.abs(bearing(e, player.pos)) < NOTICE.view;
}

function alert(g, e) {
  e.unseen = 0;
  become(e, 'chase', 0, 'shamble');
  call(g, e, 'steeped_alert');
  for (const other of g.state.enemies) {
    if (other.room === e.room && other.state === 'idle' && distance(other.pos, e.pos) < PACK) {
      other.unseen = 0;
      become(other, 'chase', 0, 'shamble');
    }
  }
}

function rise(g, e) {
  become(e, 'rise', RISE, 'rise');
  e.poise = 0;
  emit(g, 'enemy_rise', { id: e.id });
  call(g, e, 'steeped_rise');
}

const ACT = {
  dormant(g, e) {
    if (e.waking) return e.timer === 0 && rise(g, e);
    const { wake, delay } = roomOf(g).enemies.find(s => s.id === e.id);
    const { player } = g.state;
    const now = wake.length ? holds(g.state, wake)
      : distance(e.pos, player.pos) < WAKE_DISTANCE && sees(roomOf(g), e.pos, player.pos);
    if (now) [e.waking, e.timer] = [true, delay];
  },

  idle(g, e, def) {
    if (notices(g, e, def)) return alert(g, e);
    if (chance(g.state, g.dt / MOAN)) call(g, e, 'steeped_moan', 0.6);
    if (e.way) {
      if (!walkTo(g, e, def.radius, e.way, { speed: def.walk * STROLL.pace, turn: 1.2 }, stepOf(e))) return;
      e.way = null;
      e.timer = between(g.state, ...STROLL.rest);
      setAnim(e, 'idle');
    } else if (e.timer === 0) {
      const [x, y] = e.pos, far = STROLL.far;
      const spot = randomSpot(g.state, roomOf(g), def.radius, [x - far, y - far, x + far, y + far]);
      if (spot && straight(roomOf(g), def.radius, e.pos, spot)) e.way = spot;
      else e.timer = 1;
      setAnim(e, e.way ? 'shamble' : 'idle');
    }
  },

  chase(g, e, def) {
    const { player } = g.state, d = distance(e.pos, player.pos), room = roomOf(g);
    e.unseen = d < g.noise || sees(room, e.pos, player.pos) ? 0 : e.unseen + g.dt;
    if (e.unseen > NOTICE.forget) return become(e, 'idle', 2, 'idle');
    const kept = player.heldBy || player.safe > 0.3;
    if (e.rest > 0 || (kept && d < CROWD)) {
      e.yaw = turnTo(e.yaw, heading(e.pos, player.pos), TURN * g.dt);
      return setAnim(e, 'idle');
    }
    setAnim(e, 'shamble');
    if (chance(g.state, g.dt / MOAN)) call(g, e, 'steeped_moan');
    const speed = def.walk * (d < HUNGRY.distance ? HUNGRY.pace : 1);
    travel(g, e, def.radius, player.pos, { speed, turn: TURN }, stepOf(e));
    if (d < def.reach && Math.abs(bearing(e, player.pos)) < LUNGE.aim && !kept
      && straight(room, def.radius, e.pos, player.pos)) {
      become(e, 'lunge', LUNGE.windUp + LUNGE.dash, 'lunge');
      call(g, e, 'steeped_lunge');
    }
  },

  lunge(g, e, def) {
    const { player } = g.state;
    if (e.timer > LUNGE.dash) {
      e.yaw = turnTo(e.yaw, heading(e.pos, player.pos), TURN * g.dt);
      return;
    }
    const way = def.lunge * g.dt;
    e.pos = slide(roomOf(g), e.pos, def.radius, Math.cos(e.yaw) * way, Math.sin(e.yaw) * way);
    const contact = def.radius + g.world.player.radius + LUNGE.contact;
    if (distance(e.pos, player.pos) < contact && Math.abs(bearing(e, player.pos)) < 1
      && !player.heldBy && player.safe === 0) return grab(g, e, def);
    if (e.timer === 0) {
      e.rest = LUNGE.recover;
      become(e, 'chase', 0, 'idle');
    }
  },

  bite(g, e, def) {
    const { player } = g.state, before = GRIP.seconds - e.timer - g.dt, now = GRIP.seconds - e.timer;
    if (player.struggle >= pressesToFree(g.state) || e.timer === 0) return letGo(g, e);
    if (GRIP.bites.some(t => before < t && now >= t)) {
      call(g, e, 'steeped_bite');
      hurt(g, def.bite, e.id);
    }
  },

  hit(g, e, def) {
    if (e.shoved > 0) {
      const way = Math.min(e.shoved, REEL * g.dt), away = heading(g.state.player.pos, e.pos);
      e.pos = slide(roomOf(g), e.pos, def.radius, Math.cos(away) * way, Math.sin(away) * way);
      e.shoved -= way;
    }
    if (e.timer === 0) become(e, 'chase', 0, 'shamble');
  },

  fall(g, e) {
    if (e.timer > 0) return;
    if (e.hp === 0) return become(e, 'dead', 0, 'down');
    become(e, 'down', between(g.state, ...(e.risen ? RETURN.seconds : KNOCK.seconds)), 'down');
  },

  down(g, e) {
    if (e.timer === 0) rise(g, e);
  },

  rise(g, e) {
    if (e.timer > 0) return;
    e.unseen = 0;
    become(e, 'chase', 0, 'shamble');
  },

  dead() {},
};

function grab(g, e, def) {
  const { player } = g.state, room = roomOf(g);
  become(e, 'bite', GRIP.seconds, 'bite');
  player.yaw = heading(player.pos, e.pos);
  const near = ahead(player.pos, player.yaw, GRIP.distance);
  e.pos = slide(room, e.pos, def.radius, near[0] - e.pos[0], near[1] - e.pos[1]);
  hold(g, e.id);
}

/** He shoves them away: the one that held him, and whoever else stands close, so that they cannot take turns. */
function letGo(g, holder) {
  const { state } = g, { player } = state;
  release(g);
  for (const e of state.enemies) {
    const upright = e.room === state.room && ['chase', 'lunge'].includes(e.state);
    if (e !== holder && !(upright && distance(e.pos, player.pos) < GRIP.around)) continue;
    e.shoved = GRIP.shove;
    e.rest = isGuilty(e) ? GLOAT : GRIP.recover;
    become(e, 'hit', STAGGER.seconds, 'hit');
  }
}

export function updateSteeped(g) {
  for (const e of g.state.enemies) {
    if (e.room !== g.state.room || e.caught) continue;
    e.timer = Math.max(0, e.timer - g.dt);
    e.rest = Math.max(0, e.rest - g.dt);
    ACT[e.state](g, e, g.world.enemyTypes[e.type]);
    if (g.state.mode !== 'play') return;
  }
}

/** One hit from Jhon. */
export function hurtSteeped(g, e, damage, { critical, legs, height }) {
  e.hp = Math.max(0, e.hp - damage);
  emit(g, 'enemy_hit', { id: e.id, pos: lift(e.pos, height), damage });
  call(g, e, 'hit_crust');
  if (e.state === 'down') {
    if (e.hp === 0) {
      become(e, 'dead', 0, 'down');
      emit(g, 'enemy_fall', { id: e.id, dead: true });
    }
    return;
  }
  e.poise += damage;
  if (e.hp === 0 || damage >= KNOCK.damage || (legs && e.poise >= KNOCK.legs)) return topple(g, e);
  if (critical || (!legs && e.poise >= STAGGER.poise)) {
    e.poise = 0;
    become(e, 'hit', STAGGER.seconds, 'hit');
    e.animTime = 0;
    call(g, e, 'steeped_hurt');
  } else if (e.state === 'idle') {
    alert(g, e);
  }
}

function topple(g, e) {
  if (e.hp === 0 && !e.risen && chance(g.state, RETURN.chance)) {
    e.risen = true;
    e.hp = Math.round(g.world.enemyTypes[e.type].hp * RETURN.hp);
  }
  e.poise = 0;
  become(e, 'fall', FALL, 'fall');
  emit(g, 'enemy_fall', { id: e.id, dead: e.hp === 0 });
  call(g, e, 'steeped_fall');
}

/** Wakes those who only wait for company: the wrong bells do that. */
export function rouse(g) {
  for (const e of g.state.enemies) {
    if (e.room !== g.state.room) continue;
    if (e.state === 'idle') alert(g, e);
    else if (e.state === 'dormant' && !roomOf(g).enemies.find(s => s.id === e.id).wake.length) e.waking = true;
  }
}
