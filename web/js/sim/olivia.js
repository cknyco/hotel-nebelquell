/**
 * Olivia, a small dachshund and the grand lady of the house. She strolls through it when it suits her: now and then she is in a room or comes
 * through it, sits before the fire, sleeps on a settee, scratches her ear, and goes on. She cares about nothing and nobody, and nobody
 * cares about her: no other rule looks at her, her dice are her own, and nothing but state.olivia changes here, except when Jhon strokes her. So a
 * night with her is the same night as without her. She is nobody's guide, and nothing in the game explains her. She never appears or vanishes: she comes
 * and goes on her paws, by a door, and is there already only where he has not been for a while. When he could stroke her, she wags her tail.
 *
 * state.olivia is optional and gets made when it is missing: {room: where she is, null if he cannot see her, pos: [x, y] or on a seat [x, y, z], yaw, anim, animTime,
 *   was: the room in which he was one step ago, seen: she was there on this visit of his, met: he has said his line,
 *   came: the door by which she came in, plan: what she is going to do here, one after the other, see DO, stroked: seconds,
 *   then: the clip that she goes on with, left: {room: when he left it}, kept: where he left her behind, and when, or null, rngState, stride, think, way}. Where she likes to be is world.olivia, see OliviaDef in types.js.
 */
import { emit, lift, roomOf, setAnim, sound } from './bus.js';
import { ahead, bearing, clamp, distance, heading, sees, slide, turnTo, wrap } from './geometry.js';
import { occupy } from './health.js';
import { isCalm } from './hints.js';
import { ARRIVED } from './nav.js';
import { between, chance, pick } from './rng.js';
import { STILL_MODES } from './types.js';
import { travel } from './walk.js';

const VISITS = 0.32, AT_HOME = 0.9;         // how likely she is in a room that she visits, and in her own, if she was not there last time
const STAYS = 0.55;                         // and is there already, instead of coming in by a door; into her own room she always comes after him
const AWAY = 60;                            // seconds of play: so long she rests on where he left her, and so long he knows that a room was empty
const RESTS = 0.6;                          // if she comes in: she has something to do here, and does not only walk through
const RADIUS = 0.3;                         // where Jhon fits through, she does
const PACE = { stroll: { speed: 0.65, turn: 2.6, stride: 0.137 }, trot: { speed: 2.1, turn: 5, stride: 0.245 } };    // her clips; one sound is two paws
const TROTS = 0.3;                          // how often she is in a hurry
const TURN = 2.5;                           // rad/s on the spot
const SECONDS = { idle: [3, 7], sit: [6, 14], lie: [10, 25], sleep: [20, 60] }, SCRATCHES = 0.4;
const ONCE = { lie_down: 2.23, get_up: 1.63, scratch: 4, hop_up: 0.95, hop_down: 0.95 };     // clips that she plays to their end: seconds
const FLIGHT = { from: 0.34, seconds: 0.3, up: 0.1, down: 0.05 };       // of a hop, see src/olivia_anims.py: when, how long, and how high the arc
const DOORWAY = 0.35;                       // metres from a door at which she comes and goes
const BESIDE = { near: 0.45, speed: 1 };    // so close she passes whoever stands in her way, and how fast she makes the small bow round him
/** least: seconds, however short he presses. call: metres from which she stops and comes to his hand; lying, seat: from which he reaches her there. His
 *  hand is on her head when they stand `hand` metres apart, and with `speed` she moves the last bit. */
const STROKE = { least: 1.4, ends: 0.3, call: 1.9, reach: 0.95, seat: 1.05, lying: 0.95, hand: 0.72, speed: 0.4 };
const MEETS = 7;                            // metres from which he sees who that is
const WAGS = { idle: 'wag', lie: 'lie_wag', sleep: 'lie_wag' };
const PAWS = { metal: 'stone' };            // surface -> her steps, where they are not called the same

/** Runs in every step, whatever happens, after everybody else; in menus the whole house stands still. */
export function updateOlivia(g) {
  const { world, state } = g, { olivia: def } = world;
  if (!def || STILL_MODES.includes(state.mode)) return;
  const o = state.olivia ??= { room: null, pos: [0, 0], yaw: 0, anim: 'idle', animTime: 0, was: state.room, seen: false, met: false,
    came: null, plan: [], stroked: 0, then: null, left: {}, kept: null, rngState: (state.rngState ^ 0x0d0c5) >>> 0, stride: 0, think: 0, way: null };
  o.animTime += g.dt;
  if (state.ending) return lastScene(state, def.scenes[state.ending], g.dt);
  if (o.was !== state.room) comeAndGo(g);
  o.seen ||= o.room !== null;
  if (o.stroked > 0) return enjoy(g);
  if (o.plan.length && DO[o.plan[0].does](g, o, o.plan[0])) o.plan.shift();
  if (o.room && !o.met && state.mode === 'play' && !state.subtitles && isCalm(g) && distance(o.pos, state.player.pos) < MEETS && sees(roomOf(g), state.player.pos, o.pos)) {
    o.met = true;
    emit(g, 'message', { text: def.met });
  }
}

/** He has come into a room: is she there, does she come, and what for? Never twice in a row, and never where they leave from. */
function comeAndGo(g) {
  const { world: { olivia: { home, rooms } }, state } = g, { olivia: o } = state, places = rooms[state.room] ?? [];
  if (o.room) o.kept = { room: o.room, pos: o.pos, yaw: o.yaw, anim: o.anim, plan: o.plan, came: o.came, at: state.time };
  (o.left ??= {})[o.was] = state.time;
  const isNew = !(state.time - o.left[state.room] < AWAY), rests = o.kept?.room === state.room && state.time - o.kept.at < AWAY && o.kept.plan[0]?.does === 'stay';
  if (rests) {
    const { at, ...hers } = o.kept, [stay] = hers.plan;
    stay.left = Math.max(1, stay.left - (state.time - at));
    return Object.assign(o, hers, { was: state.room, seen: false, kept: null, stroked: 0, way: null, stride: 0 });
  }
  const comes = places.length > 0 && !o.seen && chance(o, state.room === home ? AT_HOME : VISITS);
  Object.assign(o, { was: state.room, seen: false, room: null, came: null, plan: [], stroked: 0, way: null, stride: 0 });
  if (!comes) return;
  const place = pick(o, places), doing = [...rest(o, place), ...leave(place)];
  if (isNew && state.room !== home && chance(o, STAYS)) {
    if (doing[0].clip === 'lie_down') doing.shift();
    Object.assign(o, { room: state.room, pos: [...place.pos], yaw: place.yaw, anim: doing[0].clip, animTime: between(o, 0, 4), plan: doing });
  } else o.plan = [{ does: 'enter', door: doorFor(g, null), left: state.room === home ? between(o, 1, 2.5) : between(o, 1, 8) }, ...(state.room === home || chance(o, RESTS) ? [...reach(place), ...doing] : [])];
  o.plan.push({ does: 'exit' });
}

const isSeat = ({ pos }) => pos.length > 2;
const reach = place => (isSeat(place) ? [{ does: 'walk', to: place.from }, { does: 'hop', from: place.from, to: place.pos }] : [{ does: 'walk', to: place.pos }]);
const leave = place => (isSeat(place) ? [{ does: 'hop', from: place.pos, to: place.from }] : []);
const rest = (o, { yaw, does }) => {
  const clip = pick(o, does), stay = { does: 'stay', clip, yaw, left: between(o, ...SECONDS[clip]) };
  if (isLying(clip)) return [{ does: 'once', clip: 'lie_down', yaw }, stay, { does: 'once', clip: 'get_up', yaw }];
  return clip === 'sit' && chance(o, SCRATCHES) ? [stay, { does: 'once', clip: 'scratch', yaw }, { ...stay, left: between(o, 1, 4) }] : [stay];
};
const isLying = clip => ['lie', 'sleep', 'lie_wag', 'lie_stroke'].includes(clip);

/** An open door of the room, another one than `not` if there is one. */
function doorFor({ state, world }, not) {
  const open = world.rooms[state.room].doors.filter(({ id, to, lock }) => to && (state.doors[id] || !lock)).map(({ id }) => id);
  return pick(state.olivia, open.filter(id => id !== not).concat(open.length > 1 ? [] : open));
}
const doorstep = (g, id) => { const { pos, yaw } = roomOf(g).doors.find(door => door.id === id); return { at: ahead(pos, yaw, DOORWAY), yaw }; };

/** Everything she does. True once it is done. */
const DO = {
  enter(g, o, errand) {
    if ((errand.left -= g.dt) > 0) return false;
    const { at, yaw } = doorstep(g, errand.door);
    Object.assign(o, { room: g.state.room, pos: at, yaw, came: errand.door });
    sound(g, 'olivia_tag', lift(at, 0.3), 0.5);
    return true;
  },

  exit(g, o, errand) {
    errand.door ??= doorFor(g, o.came);
    if (!DO.walk(g, o, Object.assign(errand, { to: doorstep(g, errand.door).at }))) return false;
    o.room = null;
    return true;
  },

  walk(g, o, errand) {
    errand.clip ??= chance(o, TROTS) ? 'trot' : 'stroll';
    setAnim(o, errand.clip);
    if (distance(o.pos, errand.to) < ARRIVED) return true;
    const { surface } = roomOf(g), pace = PACE[errand.clip];
    travel(g, o, RADIUS, errand.to, pace, { name: `step_olivia_${PAWS[surface] ?? surface}`, gain: 0.25, stride: pace.stride });
    passBy(g, o);
    return false;
  },

  stay(g, o, errand) {
    setAnim(o, (permits(g) && WAGS[errand.clip]) || errand.clip);
    if (!isLying(errand.clip)) o.yaw = turnTo(o.yaw, errand.yaw, TURN * g.dt);
    return (errand.left -= g.dt) <= 0;
  },

  /** A clip to its end. She turns to where she wants to look before it begins. */
  once(g, o, { clip, yaw }) {
    if (o.anim !== clip) {
      if (Math.abs(wrap(yaw - o.yaw)) > 0.03) {
        setAnim(o, clip === 'scratch' ? 'sit' : 'idle');
        o.yaw = turnTo(o.yaw, yaw, TURN * g.dt);
        return false;
      }
      setAnim(o, clip);
      if (clip === 'lie_down') sound(g, 'olivia_sigh', lift(o.pos, 0.2), 0.4);
    }
    return o.animTime >= ONCE[clip];
  },

  /** On to a seat or down from it. The clip crouches and springs, and here she is carried over in an arc. */
  hop(g, o, { from, to }) {
    const up = to.length > 2, clip = up ? 'hop_up' : 'hop_down', done = DO.once(g, o, { clip, yaw: heading(from, to) });
    if (o.anim !== clip) return false;
    const k = clamp((o.animTime - FLIGHT.from) / FLIGHT.seconds, 0, 1), height = (up ? to : from)[2];
    o.pos = [0, 1].map(i => from[i] + (to[i] - from[i]) * k);
    if (up || k < 1) o.pos.push(height * (up ? 1 - (1 - k) ** 2 : 1 - k * k) + FLIGHT[up ? 'up' : 'down'] * Math.sin(Math.PI * k));
    return done;
  },
};

/** She makes a small bow round whoever stands in her way. If there is no room for it, she walks between his legs. */
function passBy(g, o) {
  const { player, companion, stalker, enemies, room } = g.state;
  for (const { pos } of [player, ...[companion, stalker, ...enemies].filter(who => who.room === room)]) {
    if (distance(o.pos, pos) > BESIDE.near) continue;
    const side = o.yaw + (bearing(o, pos) > 0 ? -1 : 1) * Math.PI / 2, step = BESIDE.speed * g.dt;
    o.pos = slide(roomOf(g), o.pos, RADIUS, Math.cos(side) * step, Math.sin(side) * step);
  }
}

/** May he stroke her where he stands? Always, unless she is just hopping, scratching or lying down. */
export function permits(g) {
  const { olivia: o, player, room } = g.state;
  return Boolean(o) && o.room === room && o.stroked <= 0 && isCalm(g) && !(o.anim in ONCE)
    && distance(o.pos, player.pos) <= (isSeat(o) ? STROKE.seat : isLying(o.anim) ? STROKE.lying : STROKE.call);
}

/** A button of its own, as long as it is held: she stops wherever she was going, and Jhon bends down, or reaches out if she is on a seat. True if
 *  she permits it. */
export function strokeOlivia(g) {
  const { olivia: o, player } = g.state;
  if (!permits(g)) return false;
  Object.assign(o, { stroked: STROKE.least, then: o.anim, way: null });
  sound(g, 'olivia_tag', lift(o.pos, 0.3), 0.6);
  occupy(player, isSeat(o) ? 'take' : 'pickup', STROKE.least);
  player.fetching = [o.pos[0], o.pos[1]];
  return true;
}

/** Is he bent down to her, with the button still held? */
export const isStroking = ({ state: { olivia: o, player }, input }) => Boolean(input.pet) && o?.stroked > 0 && ['take', 'pickup'].includes(player.action);

/** She comes to his hand, if she was not beside him, and stays as long as it is on her head; then she goes on with what she was doing. */
function enjoy(g) {
  const { olivia: o, player } = g.state, off = distance(o.pos, player.pos), lies = isLying(o.then), { surface } = roomOf(g);
  player.fetching = [o.pos[0], o.pos[1]];
  o.stroked = Math.max(o.stroked - g.dt, isStroking(g) && isCalm(g) ? STROKE.ends : 0);
  if (o.stroked <= 0) return Object.assign(o, { way: null }) && setAnim(o, o.then);
  if (!lies && !isSeat(o) && off > STROKE.reach) {
    setAnim(o, 'trot');
    travel(g, o, RADIUS, player.pos, PACE.trot, { name: `step_olivia_${PAWS[surface] ?? surface}`, gain: 0.25, stride: PACE.trot.stride });
    return;
  }
  setAnim(o, lies ? 'lie_stroke' : 'stroke');
  if (!isLying(o.anim)) o.yaw = turnTo(o.yaw, heading(o.pos, player.pos), PACE.trot.turn * g.dt);
  if (!lies && !isSeat(o) && off > STROKE.hand) {
    const yaw = heading(o.pos, player.pos), step = Math.min(off - STROKE.hand, STROKE.speed * g.dt);
    o.pos = slide(roomOf(g), o.pos, RADIUS, Math.cos(yaw) * step, Math.sin(yaw) * step);
  }
}

/** Whenever the car leaves she has the best seat, and in the ballroom she dances. */
function lastScene({ olivia: o, room }, scene, dt) {
  if (scene?.tempo) o.animTime += dt * (scene.tempo - 1);
  if (!scene) o.room = null;
  else if (o.anim !== scene.anim || o.room !== room) Object.assign(o, { room, pos: [...scene.pos], yaw: scene.yaw, anim: scene.anim, animTime: 0 });
}
