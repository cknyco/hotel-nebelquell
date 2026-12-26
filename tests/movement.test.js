/** Walking, turning, sliding along furniture, cameras and finding the way. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { cameraFor } from '../web/js/sim/camera.js';
import { distance } from '../web/js/sim/geometry.js';
import { nextPoint, pathLength, randomSpot } from '../web/js/sim/nav.js';
import { travel } from '../web/js/sim/walk.js';
import { arranged, check, hold, types, world } from './driver.js';

/** Jhon alone in a room, at a place and looking a way. */
const alone = (room, pos, yaw) => arranged(state => {
  Object.assign(state, { room, camera: cameraFor(world.rooms[room], pos, ''), enemies: [] });
  Object.assign(state.player, { pos, yaw });
  for (const { id } of world.rooms[room].interact) state.flags[`done:${id}`] = true;
});

test('tank steering: forward, run, back and turn at the speeds of the world data', () => {
  for (const [input, speed] of [[{ move: 1 }, 1.6], [{ move: 1, run: true }, 3.4], [{ move: -1 }, -1]]) {
    const state = alone('lobby', [6.5, 1], Math.PI / 2);
    hold(state, 0.5, input);
    assert.ok(Math.abs(state.player.pos[1] - 1 - speed / 2) < 0.03, `${state.player.pos}`);
    assert.ok(Math.abs(state.player.pos[0] - 6.5) < 1e-9);
  }
  const state = alone('lobby', [6.5, 1.6], 0);
  hold(state, 1, { turn: 1 });
  assert.ok(Math.abs(state.player.yaw - 2.6) < 0.05);
});

test('back and run is a half turn, once per press', () => {
  const state = alone('lobby', [6.5, 1.6], 0);
  hold(state, 0.6, { move: -1, run: true });
  assert.ok(Math.abs(Math.abs(state.player.yaw) - Math.PI) < 0.01);
});

test('badly hurt he limps, slower than Herr Glocke unless he hurries', () => {
  const state = alone('gallery', [2, 2.1], 0);
  state.player.hp = 20;
  hold(state, 1, { move: 1 });
  assert.equal(state.player.anim, 'limp');
  assert.ok(Math.abs(state.player.pos[0] - 3.1) < 0.05);
  hold(state, 1, { move: 1, run: true });
  assert.ok(state.player.pos[0] - 3.1 > world.stalker.walk);
});

test('he slides along walls and furniture instead of stopping', () => {
  const state = alone('lobby', [0.6, 4.5], Math.PI * 0.6);
  hold(state, 2, { move: 1 });
  check(state);
  assert.ok(Math.abs(state.player.pos[0] - 0.3) < 1e-6 && state.player.pos[1] > 6.5, `${state.player.pos}`);
});

test('the camera stays while he is in its zone, and close shots are never chosen', () => {
  const { cameras } = world.rooms.lobby, both = [4.6, 4.8];
  assert.equal(cameraFor(world.rooms.lobby, both, 'c1'), 'c1');
  assert.equal(cameraFor(world.rooms.lobby, both, 'c3'), 'c3');
  assert.equal(cameraFor(world.rooms.lobby, [1, 1], 'c1'), 'c3');
  assert.equal(cameras.length, 3);
  assert.equal(cameraFor(world.rooms.spring, [6, 3], 'c3'), 'c1');
});

test('nobody ever sticks on the way from anywhere to anywhere', () => {
  const dice = { rngState: 5 }, spot = (room, radius) => randomSpot(dice, room, radius) ?? spot(room, radius);
  for (const [name, room] of Object.entries(world.rooms)) for (const radius of [0.3, 0.45]) for (let i = 0; i < 40; i++) {
    const from = spot(room, radius), to = spot(room, radius);
    const g = { world, state: { room: name }, dt: types.STEP, events: [] };
    const walker = { pos: from, yaw: 0, stride: 0, think: 0, way: null };
    const seconds = pathLength(room, radius, from, to) + 3 * Math.PI + 1;       // at 1 m/s, with time to turn
    let steps = 0;
    while (!travel(g, walker, radius, to, { speed: 1, turn: 2 }, { name: 'step_tile', gain: 1, stride: 1 })) {
      assert.ok(++steps < seconds * 60, `${name} ${from} to ${to}, stuck at ${walker.pos}`);
    }
  }
});

test('every door, item and interaction can be walked to from every door', () => {
  for (const [name, room] of Object.entries(world.rooms)) for (const radius of [0.3, 0.45]) for (const a of room.doors) {
    const start = [a.pos[0] + 0.9 * Math.cos(a.yaw), a.pos[1] + 0.9 * Math.sin(a.yaw)];
    for (const b of [...room.doors, ...room.items, ...room.interact]) {
      assert.ok(pathLength(room, radius, start, b.pos) < 60, `${name} ${a.id} ${b.id} ${radius}`);
    }
  }
});

test('the next point is never the place he already stands on', () => {
  const room = world.rooms.treatment, from = [4.5, 6.2];
  assert.ok(distance(nextPoint(room, 0.3, from, [4.5, 8.08]), from) >= 0.08);
});
