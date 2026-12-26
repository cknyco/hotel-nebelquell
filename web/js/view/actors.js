/** Everyone in the current room: reads the state, smooths the motion between two rule steps, poses and draws the bodies. */
import { MAX_LIGHTS } from './glsl.js';
import { angleTo, lerp, placement, transform } from './math.js';
import { createSkeleton } from './skeleton.js';

const GRIP = 'grip_r';              // carries the weapon: muzzle along its x axis, up along z
const MOUTH = [0.11, 0, 0.04];      // from the head bone
/** Bones that darken the ground when they come near it, with their size; the middle of the body first. */
const TOUCHING = { hips: 0.32, foot_l: 0.13, foot_r: 0.13, chest: 0.26, head: 0.12 };

/** Which mask the guilty one wears: that of the person whom Jhon has named at the Midnight Clock. Nobody else has masks. */
const worn = ({ body, masks }, mask) => (masks ? [body, masks[mask] ?? Object.values(masks)[0]] : [undefined]);

/** Copies what the picture needs, because the rules change the state in place. In conversations the weapon is put away. */
export function snapshot(state) {
  const show = (key, model, { pos, yaw, anim, animTime }) => ({ key, model, pos: [...pos], yaw, anim, animTime });
  const { room, player, companion, enemies, stalker, olivia } = state;
  const bodies = [show('jhon', 'jhon', player)];
  if (companion.room === room) bodies.push(show('christoph', 'christoph', companion));
  if (olivia?.room === room) bodies.push(show('olivia', 'olivia', olivia));
  for (const e of enemies) if (e.room === room) bodies.push(show(e.id, e.type, e.anim === 'carried' ? { ...e, animTime: stalker.animTime } : e));   // in step
  if (stalker.phase !== 'absent' && stalker.room === room) bodies.push(show('glocke', 'glocke', stalker));
  const named = state.case?.lit.includes('who') ? state.case.rings.who : null;
  return { room, bodies, named, weapon: state.dialogue || state.ending ? null : player.weapon, hurry: player.anim === 'run' || player.hp < 30 ? 1.8 : 1 };
}

/** The body between two steps. Jumps (new room, staged scene, lifted on to a shoulder) are not smoothed. */
function between(old, now, t) {
  if (!old || (now.anim === 'carried' && old.anim !== 'carried') || Math.hypot(now.pos[0] - old.pos[0], now.pos[1] - old.pos[1]) > 0.5) return now;
  return {
    ...now,
    pos: now.pos.map((v, i) => lerp(old.pos[i] ?? v, v, t)),
    yaw: old.yaw + angleTo(old.yaw, now.yaw) * t,
    animTime: old.anim === now.anim && now.animTime >= old.animTime ? lerp(old.animTime, now.animTime, t) : now.animTime,
  };
}

/** masks: person of the case -> range of the figure file. */
export function createActors(characters, items, lighting, models, masks) {
  const cast = new Map();   // body key -> {model, skeleton, bones}
  const danced = new Map(); // body key -> {at: its clip time in the last picture, ahead: seconds that its dance is ahead of it}
  let shown = [], place = null, speed = 1;

  /** Height of the floor: only scenes put somebody into a solid, the cabin of the cable car. */
  const ground = ([x, y]) => place.solids.find(({ box, floor }) => floor && x > box[0] && x < box[2] && y > box[1] && y < box[3])?.floor ?? 0;

  /** Clip time of whoever dances, faster or slower than the rules count it. */
  function inTime(key, time) {
    const { at = time, ahead = 0 } = danced.get(key) ?? {}, now = { at: time, ahead: ahead + Math.max(0, time - at) * (speed - 1) };
    danced.set(key, now);
    return time + now.ahead;
  }

  function member({ key, model: name }) {
    if (!cast.has(key)) {
      const model = models[name];
      cast.set(key, { model, skeleton: createSkeleton(model), bones: characters.boneTexture(model), index: Object.fromEntries(model.bones.map((b, i) => [b.name, i])) });
    }
    return cast.get(key);
  }

  return {
    /** Call when the room changes. */
    enter(next) {
      place = next;
      for (const { bones } of cast.values()) characters.release(bones);
      cast.clear();
      danced.clear();
    },

    /** How fast they dance, see SONGS in ui/song.js. 1: as fast as their clip. */
    dance(wanted = 1) { speed = wanted; },

    /** Poses everyone for a moment `t` (0..1) between two snapshots. */
    update(before, now, t, dt) {
      const old = new Map(before.room === now.room ? before.bodies.map((b) => [b.key, b]) : []);
      shown = now.bodies.filter(({ model }) => models[model]).map((body) => {        // in the first room somebody may still be on the way
        const { pos, yaw, anim, animTime } = between(old.get(body.key), body, t);
        const { model, skeleton, bones, index } = member(body);
        const { middle = 'hips', radius = model.height * 0.62, touching = TOUCHING, heights } = model.figure;
        const floor = pos[2] ?? ground(pos);       // Olivia on a seat brings her own height
        skeleton.pose(anim, anim === 'dance' ? inTime(body.key, animTime) : animTime, placement(pos[0], pos[1], floor, yaw), dt);
        characters.upload(model, bones, skeleton.skin);
        const seen = new Float32Array(MAX_LIGHTS).fill(1);
        seen.set(lighting.seen(body.key, pos, dt, heights?.map((z) => z + floor)));
        const at = (name) => skeleton.bone(index[name]).subarray(12, 15);
        const actor = { key: body.key, model, bones, ranges: worn(model, masks[now.named]), seen, yaw, radius, center: [...at(middle)],
          contacts: Object.entries(touching).map(([name, r]) => [...at(name), r]), mouth: transform(skeleton.bone(index.head), MOUTH).slice(0, 3) };
        if (body.key === 'jhon' && now.weapon) actor.held = { type: now.weapon, matrix: skeleton.bone(index[GRIP]) };
        actor.drawDepth = (matrix) => {
          for (const range of actor.ranges) characters.drawDepth(model, bones, matrix, range);
          if (actor.held) items.drawDepth(actor.held.type, actor.held.matrix, matrix);
        };
        return actor;
      });
      return shown;
    },

    draw(shadowMap) {
      for (const a of shown) {
        for (const range of a.ranges) characters.draw({ ...a, range }, shadowMap);
        if (a.held) items.draw(a.held.type, a.held.matrix, shadowMap, a.seen, a.tiles);
      }
    },
  };
}
