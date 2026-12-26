/** Basic checks of web/data/world.json: the floor plan, the cameras, the ids, the puzzles, the way to each ending, and that the
 *  night of 24 December needs nothing of The Night of the Masks. The way through the case is played in src/world_act2_check.py. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import * as types from '../web/js/sim/types.js';

const world = JSON.parse(readFileSync(new URL('../web/data/world.json', import.meta.url), 'utf8'));
const rooms = Object.entries(world.rooms);
const doors = Object.fromEntries(rooms.flatMap(([room, r]) => r.doors.map(d => [d.id, { ...d, room }])));
const ROOMS = [...types.ROOMS, ...types.ACT2_ROOMS], { spots } = world.case;
const effects = [];
(function collect(node) {
  if (node === null || typeof node !== 'object') return;
  for (const [key, value] of Object.entries(node)) {
    if (/effect$/i.test(key)) effects.push(value);
    collect(value);
  }
})(world);

/** Points on a 0.25 m grid where the player can stand, reached from the room's first door. */
function walkable(room) {
  const radius = world.player.radius, step = 0.25, [w, d] = room.size;
  const free = (x, y) => x >= radius && y >= radius && x <= w - radius && y <= d - radius && room.solids.every(({ box }) =>
    Math.hypot(Math.max(box[0] - x, x - box[2], 0), Math.max(box[1] - y, y - box[3], 0)) >= radius);
  const door = room.doors[0];
  const start = [door.pos[0] + Math.cos(door.yaw) * types.DOOR_ARRIVE, door.pos[1] + Math.sin(door.yaw) * types.DOOR_ARRIVE];
  const points = [start], seen = new Set([start.map(v => v.toFixed(2)).join()]);
  for (const [x, y] of points) {
    for (const next of [[x + step, y], [x - step, y], [x, y + step], [x, y - step]]) {
      const key = next.map(v => v.toFixed(2)).join();
      if (!seen.has(key) && free(...next)) points.push(next);
      seen.add(key);
    }
  }
  return points;
}

function inZone([x, y], zone) {
  let inside = false;
  zone.forEach(([x1, y1], i) => {
    const [x0, y0] = zone.at(i - 1);
    if ((y0 > y) !== (y1 > y) && x < (x1 - x0) * (y - y0) / (y1 - y0) + x0) inside = !inside;
  });
  return inside;
}

/** Is a point at chest height in the camera's 16:9 picture? */
function inPicture([x, y], camera) {
  const sub = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a.reduce((sum, v, i) => sum + v * b[i], 0);
  const unit = a => a.map(v => v / Math.hypot(...a));
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const forward = unit(sub(camera.target, camera.pos)), right = unit(cross(forward, [0, 0, 1]));
  const offset = sub([x, y, 1.1], camera.pos), depth = dot(offset, forward) * Math.tan(camera.fov * Math.PI / 360);
  return depth > 0 && Math.abs(dot(offset, right)) < depth * 16 / 9 && Math.abs(dot(offset, cross(right, forward))) < depth;
}

test('has the eleven rooms of each part and 2 to 3 cameras in each', () => {
  assert.deepEqual([types.ROOMS.length, types.ACT2_ROOMS.length], [11, 11]);
  assert.deepEqual(Object.keys(world.rooms).sort(), [...ROOMS].sort());
  for (const [name, room] of rooms) assert.ok([2, 3].includes(room.cameras.length), name);
});

test('doors come in matching pairs', () => {
  for (const door of Object.values(doors).filter(d => d.to)) {
    const other = doors[door.toDoor];
    assert.equal(other.room, door.to, door.id);
    assert.equal(other.toDoor, door.id);
    assert.equal(!other.lock, !door.lock, door.id);
  }
});

test('every lock is of a known kind and says what it needs', () => {
  for (const { id, lock, style } of Object.values(doors)) {
    assert.ok(['wood', 'double', 'metal', 'sluice', 'lift', 'oak'].includes(style), id);
    if (!lock) continue;
    assert.ok(['key', 'flag', 'bolt', 'blocked', 'lift'].includes(lock.kind), id);
    if (lock.kind === 'lift') assert.ok(lock.when.length && style === 'lift', id);
    if (lock.kind === 'key') assert.ok(world.items[lock.item], id);
    if (lock.kind !== 'bolt') assert.ok(lock.text, id);
  }
});

test('no two rooms of a floor overlap, and nobody waits right behind a door', () => {
  for (const [a, { size: [w, d], plan }] of rooms) {
    for (const [b, other] of rooms) {
      if (a === b || plan.floor !== other.plan.floor) continue;
      const apart = [w, d].some((length, k) => plan.at[k] + length <= other.plan.at[k] || other.plan.at[k] + other.size[k] <= plan.at[k]);
      assert.ok(apart, `${a} and ${b}`);
    }
    for (const { id, pos } of world.rooms[a].enemies) for (const door of world.rooms[a].doors) {
      const arrival = [door.pos[0] + Math.cos(door.yaw) * types.DOOR_ARRIVE, door.pos[1] + Math.sin(door.yaw) * types.DOOR_ARRIVE];
      assert.ok(Math.hypot(pos[0] - arrival[0], pos[1] - arrival[1]) > 2.2, `${id} at ${door.id}`);
    }
  }
});

test('every spot the player can reach is in the zone and the picture of a camera', () => {
  for (const [name, room] of rooms) {
    const points = walkable(room);
    assert.ok(points.length > 100, `${name} has too little floor`);
    for (const point of points) {
      const cameras = room.cameras.filter(c => inZone(point, c.zone));
      assert.ok(cameras.length, `${name} ${point}: no camera`);
      assert.ok(cameras.some(c => inPicture(point, c)), `${name} ${point}: out of the picture`);
    }
  }
});

test('items, interactions and doors are within reach', () => {
  for (const [name, room] of rooms) {
    const points = walkable(room);
    const near = (pos, reach, id) =>
      assert.ok(points.some(p => Math.hypot(p[0] - pos[0], p[1] - pos[1]) <= reach), `${name}: ${id}`);
    [...room.items, ...spots.filter(spot => spot.room === name)].forEach(i => near(i.pos, types.ITEM_REACH, i.id));
    room.interact.forEach(a => near(a.pos, a.radius, a.id));
    room.doors.forEach(d => near(d.pos, types.DOOR_REACH, d.id));
  }
});

test('every name used in the data exists', () => {
  const keyItems = [...types.KEY_ITEMS, ...types.ACT2_ITEMS];
  assert.deepEqual(Object.keys(world.items).sort(), [...types.ITEMS, ...types.ACT2_ITEMS].sort());
  assert.deepEqual(Object.keys(world.endings).sort(), [...types.ENDINGS, ...types.ACT2_ENDINGS].sort());
  for (const ending of Object.keys(world.endings)) assert.ok(`mus_${ending}` in types.MUSIC, ending);
  for (const [name, room] of rooms) {
    assert.ok(room.music in types.MUSIC && room.ambience in types.AMBIENCE, name);
    assert.ok(`step_${room.surface}` in types.SOUNDS, name);
    room.items.forEach(i => assert.ok(i.type in world.items, i.id));
    room.enemies.forEach(e => assert.ok(e.type in world.enemyTypes && e.type in types.ANIMS, e.id));
    room.interact.forEach(({ id, data }) => {
      if (data.note) assert.ok(data.note in world.notes, id);
      if (data.puzzle) assert.ok(data.puzzle in world.puzzles, id);
      if (data.item) assert.ok(keyItems.includes(data.item), id);
    });
    room.things?.forEach(({ id, model }) => assert.ok(model in types.THINGS, id));
  }
  for (const effect of effects) {
    if (effect.dialogue) assert.ok(effect.dialogue in world.dialogue, effect.dialogue);
    if (effect.sound) assert.ok(effect.sound in types.SOUNDS, effect.sound);
    for (const { type } of effect.gives ?? []) assert.ok(type in world.items, type);
  }
  const people = world.case.columns[0].options.map(({ id }) => id);
  for (const [id, { lines }] of Object.entries(world.dialogue)) {
    for (const line of lines) {
      if (people.includes(line.who)) assert.equal(line.portrait, line.who, id);
      else assert.ok(line.who === '' ? line.portrait === null : [...types.PORTRAITS, ...Object.keys(types.CLOSE_UPS)].includes(line.portrait), id);
      for (const [who, clip] of Object.entries(line.anims ?? {})) assert.ok(types.ANIMS[who].includes(clip), id);
    }
  }
});

test('each puzzle has one solution', () => {
  const { barometers, valves, bells } = world.puzzles;
  const mixes = [];
  for (let a = 0; a <= valves.max; a++) for (let b = 0; b <= valves.max; b++) for (let c = 0; c <= valves.max; c++) {
    const heat = a * valves.temps[0] + b * valves.temps[1] + c * valves.temps[2];
    if (a + b + c === valves.total && heat === valves.target * valves.total) mixes.push([a, b, c]);
  }
  assert.deepEqual(mixes, [valves.solution]);

  // The house rule: Lark first, Ox last, Blackbird not straight after the Lark.
  const orders = [0, 1, 2, 3].flatMap(a => [0, 1, 2, 3].flatMap(b => [0, 1, 2, 3].map(c => [a, b, c, 6 - a - b - c])))
    .filter(o => new Set(o).size === 4).map(o => o.map(i => bells.labels[i]))
    .filter(o => o[0] === 'Lark' && o[3] === 'Ox' && o.indexOf('Blackbird') !== 1);
  assert.deepEqual(orders, [bells.solution.map(i => bells.labels[i])]);

  // The diary: all at Fair; then valley -1, house -2, summit -3; then the valley climbs back its one mark.
  const fair = barometers.marks.indexOf('Fair');
  assert.deepEqual(barometers.solution, [fair, fair - 2, fair - 3]);

  // The safe: the number of Adele's dance with the director, then the numbers on his card from top to bottom.
  const { safe } = world.puzzles, [dances, how] = world.notes.dance_card.pages, [card] = world.notes.patient_card.pages;
  const dance = dances.split('\n').find(line => line.includes('Director Quell')), prescribed = [...card.matchAll(/: (\d+)$/gm)];
  assert.deepEqual(safe.solution, [Number(dance[0]), ...prescribed.map(([, number]) => Number(number))]);
  assert.match(how, /first the number of our dance, then the two numbers on his card at the doctor's, from top to bottom/);
  assert.ok(safe.solution.every(number => number >= 0 && number <= safe.max));
});

/** Everything that can be reached and done in some of the rooms, whatever the order. */
function explore(allowed) {
  const flags = new Set(), keys = new Set(), done = new Set(), open = new Set(), read = new Set();
  const visited = new Set([world.start.room]);
  Object.values(doors).filter(d => !d.lock).forEach(d => open.add(d.id));
  const holds = when => when.every(f => (f[0] === '!' ? !flags.has(f.slice(1)) : flags.has(f)));
  const apply = effect => {
    for (const { type } of effect?.gives ?? []) if (world.items[type].kind === 'key') keys.add(type);
    for (const flag of effect?.sets ?? []) flags.add(flag);
  };
  for (let before = -1; before !== flags.size + visited.size + done.size;) {
    before = flags.size + visited.size + done.size;
    for (const name of [...visited]) {
      const room = world.rooms[name];
      for (const item of room.items.filter(i => !done.has(i.id))) {
        done.add(item.id);
        apply({ gives: [item] });
        apply(item.effect);
      }
      for (const { id, when, data } of room.interact) {
        if (done.has(id) || !holds(when) || (data.item && !keys.has(data.item))) continue;
        if (data.puzzle && !world.puzzles[data.puzzle].clues.every(note => read.has(note))) continue;
        done.add(id);
        if (data.note) read.add(data.note);
        apply(data.puzzle ? world.puzzles[data.puzzle].effect : data.effect);
      }
      for (const { id, to, toDoor, lock } of room.doors) {
        if (!to || !allowed.includes(to)) continue;
        if (open.has(id) || lock.kind === 'bolt' || keys.has(lock.item) || flags.has(lock.flag) || (lock.kind === 'lift' && holds(lock.when))) {
          open.add(id).add(toDoor);
          visited.add(to);
        }
      }
    }
  }
  return { flags, visited, read, open, done };
}

test('the ring, the rescue and the finale can be reached from the start without one room of The Night of the Masks', () => {
  const { flags, visited } = explore(types.ROOMS);
  assert.equal(visited.size, types.ROOMS.length);
  for (const flag of ['rescued', 'ring_found', 'car_started']) assert.ok(flags.has(flag), flag);
  const known = new Set([...flags, ...Object.keys(types.SIM_FLAGS)]);
  for (const goal of world.goals) assert.ok(known.has(goal.until), goal.until);
});

test('the lift, the safe and the washing open every room, and every line of the notebook can be written', () => {
  const { flags, visited, read } = explore(ROOMS);
  assert.deepEqual([...visited].sort(), [...ROOMS].sort());
  assert.deepEqual([...read].sort(), Object.keys(world.notes).sort());
  assert.ok(['mask_taken', 'tower_key_taken'].every(flag => flags.has(flag)));
  assert.ok(!explore(ROOMS.filter(room => room !== 'direction')).visited.has('ballroom'), 'only the hare opens the ballroom');
  assert.ok(!explore(ROOMS.filter(room => room !== 'laundry')).visited.has('tower'), 'only the key from the laundry opens the tower');

  const said = new Set([...effects.flatMap(({ sets = [] }) => sets), ...Object.keys(types.SIM_FLAGS), ...world.case.clock.wakes, ...world.case.clock.right.sets]);
  const true_ = test => {
    const [kind, id] = test.split(':');
    return id ? { read, visited }[kind].has(id) : said.has(test);
  };
  const { dedication, journal } = world.notebook, names = Object.values(world.rooms).map(({ name }) => name);
  assert.equal(dedication, 'To the world you may be one person; but to one person you may be the world.');
  for (const { id, room, step } of spots) assert.equal(step.split(': ')[0], world.rooms[room].name, id);
  for (const { id, text } of journal) assert.ok(true_(id) && text.length < 200, id);
  assert.equal(new Set(names).size, names.length, 'no two rooms have the same name');
});
