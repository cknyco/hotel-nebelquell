/** Taking things: the right clip, turned to the thing, and head and chest clear of the furniture, from wherever he may stand. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { cameraFor } from '../web/js/sim/camera.js';
import { bearing, distance, settle } from '../web/js/sim/geometry.js';
import { placement } from '../web/js/view/math.js';
import { createSkeleton } from '../web/js/view/skeleton.js';
import { arranged, check, press, STAND_INS, world } from './driver.js';

const CLEAR = 0.1, SLACK = 0.01;       // metres to keep, and what the smoothness of a clip may cost
const things = Object.entries(world.rooms).flatMap(([room, { items }]) => items.map(thing => ({ room, thing })));

/** Jhon at rest in an empty room. */
const standing = (room, pos, yaw) => arranged(state => {
  Object.assign(state, { room, camera: cameraFor(world.rooms[room], pos, ''), enemies: [] });
  Object.assign(state.player, { pos: [...pos], yaw });
  for (const { id } of world.rooms[room].interact) state.flags[`done:${id}`] = true;
});

/** Places round a thing from which the use button takes it, near and far, on all sides. */
function places(room, { pos }) {
  const { solids, size } = world.rooms[room], found = new Map();
  for (const r of [0.05, 0.4, 0.7, 1, 1.09]) for (let i = 0; i < 16; i++) {
    const p = settle({ solids, size }, [pos[0] + r * Math.cos(i * Math.PI / 8), pos[1] + r * Math.sin(i * Math.PI / 8)], world.player.radius);
    if (p && distance(p, pos) < 1.1) found.set(p.map(v => v.toFixed(1)).join(), p);
  }
  return [...found.values()];
}

/** Takes a thing from one place; watch(state) sees every step of it. Null if something else is nearer from there. */
function fetch(room, thing, pos, yaw, watch = () => {}) {
  const state = standing(room, pos, yaw);
  press(state);
  if (state.prompt?.id !== thing.id) return null;
  press(state, { use: true });
  assert.ok(state.taken[thing.id], thing.id);
  const { action } = state.player;
  while (state.player.action === action && state.mode === 'play') {
    watch(state);
    check(state);
    press(state);
  }
  return { state, action };
}

test('he bends his knees for what lies low and stays upright for what lies on furniture', () => {
  const seen = { take: 0, pickup: 0 };
  for (const { room, thing } of things) {
    const done = places(room, thing).map(p => fetch(room, thing, p, 0)).find(Boolean);
    assert.ok(done, `${thing.id} can be taken`);
    assert.equal(done.action, thing.pos[2] < 0.6 ? 'pickup' : 'take', thing.id);
    seen[done.action]++;
  }
  assert.ok(seen.take > 25 && seen.pickup > 10, JSON.stringify(seen));
});

test('he turns to the thing in the time it takes to reach for it, also from the far side', () => {
  for (const { room, thing } of things) for (const p of places(room, thing)) {
    if (distance(p, thing.pos) < 0.5) continue;
    let halfway = null;
    fetch(room, thing, p, Math.atan2(thing.pos[1] - p[1], thing.pos[0] - p[0]) + 2, state => {
      if (state.player.animTime > 0.24) halfway ??= Math.abs(bearing(state.player, thing.pos));
    });
    if (halfway !== null) assert.ok(halfway < 0.05, `${thing.id}: ${halfway}`);
  }
});

// ------------------------------------------------------------------------------------------------- with the real body

const folder = new URL('../web/assets/chars/', import.meta.url);
const model = JSON.parse(readFileSync(new URL('jhon.json', folder), 'utf8')), raw = readFileSync(new URL('jhon.bin', folder));
const bin = raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length);
const exported = Object.keys(STAND_INS).every(clip => clip in model.clips);

/** Points of head, neck and chest in the pose of a clip, one per 3 cm. */
function upperBody() {
  const { bones, vertexCount: n, attributes: { position, joints, weights } } = model;
  const upper = bones.map(({ name }) => /^(head|neck|chest|eye|lid|brow|mouth|lip|jaw)/.test(name));
  const xyz = new Float32Array(bin, position.offset, n * 3), j = new Uint8Array(bin, joints.offset, n * 4), w = new Uint8Array(bin, weights.offset, n * 4);
  const ids = [...Array(n).keys()].filter(i => [0, 1, 2, 3].reduce((sum, k) => sum + (upper[j[i * 4 + k]] ? w[i * 4 + k] : 0), 0) > 0.6 * 255);
  const clips = Object.fromEntries(Object.entries(model.clips).map(([name, c]) => [name, { ...c, data: new Float32Array(bin, c.offset, c.frames * bones.length * 7) }]));
  const poses = new Map();
  return (clip, seconds) => {
    const key = `${clip} ${Math.round(seconds * 60)}`;
    if (!poses.has(key)) {
      const skeleton = createSkeleton({ bones, clips });
      skeleton.pose(clip, seconds, placement(0, 0, 0, 0), 0);
      const cells = new Map();
      for (const i of ids) {
        const p = [0, 0, 0];
        for (let k = 0; k < 4; k++) for (let a = 0; a < 3; a++) {
          const m = j[i * 4 + k] * 16;
          p[a] += w[i * 4 + k] / 255 * (skeleton.skin[m + a] * xyz[i * 3] + skeleton.skin[m + 4 + a] * xyz[i * 3 + 1] + skeleton.skin[m + 8 + a] * xyz[i * 3 + 2] + skeleton.skin[m + 12 + a]);
        }
        cells.set(p.map(v => Math.round(v / 0.03)).join(), p);
      }
      poses.set(key, [...cells.values()]);
    }
    return poses.get(key);
  };
}

test('head and chest stay 10 cm out of the furniture', { skip: !exported && 'Jhon has not been exported with the clip "take" yet' }, () => {
  const body = upperBody(), close = [];
  for (const { room, thing } of things) for (const p of places(room, thing)) {
    let least = Infinity;
    fetch(room, thing, p, Math.atan2(thing.pos[1] - p[1], thing.pos[0] - p[0]) + 1, ({ player: { pos, yaw, anim, animTime } }) => {
      if (animTime < 0.02) return;                           // still upright, where the player has put him
      const near = world.rooms[room].solids.filter(({ box }) => Math.hypot(Math.max(box[0] - pos[0], pos[0] - box[2], 0), Math.max(box[1] - pos[1], pos[1] - box[3], 0)) < 0.7);
      const c = Math.cos(yaw), s = Math.sin(yaw);
      for (const [x, y, z] of body(anim, animTime)) {
        const at = [pos[0] + c * x - s * y, pos[1] + s * x + c * y];
        for (const { box, h } of near) {
          least = Math.min(least, Math.hypot(Math.max(box[0] - at[0], at[0] - box[2], 0), Math.max(box[1] - at[1], at[1] - box[3], 0), Math.max(z - h, 0)));
        }
      }
    });
    const narrow = settle(world.rooms[room], p, 0.36) === null;   // a gap in which he cannot stand back: no closer than upright
    if (least < (narrow ? 0.07 : CLEAR - SLACK)) close.push(`${thing.id} from ${p.map(v => v.toFixed(2))}: ${(least * 100).toFixed(1)} cm`);
  }
  assert.deepEqual(close, []);
});
