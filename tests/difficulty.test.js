/** Relaxed, Normal and Hard: blows, grips and rounds, chosen per game, kept in the save, and changeable in the middle of it. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { cameraFor } from '../web/js/sim/camera.js';
import { DIFFICULTIES, difficultyOf } from '../web/js/sim/difficulty.js';
import { pressesToFree } from '../web/js/sim/steeped.js';
import { arranged, checkSaved, createGame, hold, names, press, world } from './driver.js';

const enter = (state, room, pos) => {
  Object.assign(state, { room, camera: cameraFor(world.rooms[room], pos, '') });
  Object.assign(state.player, { pos, yaw: 0 });
};

/** Held by a Steeped in the dining hall. */
function held(difficulty) {
  const state = arranged(s => {
    s.difficulty = difficulty;
    enter(s, 'dining', [2, 4.6]);
    s.enemies = [{ ...s.enemies[0], id: 'foe', type: 'steeped_a', room: 'dining', pos: [4, 4.6], yaw: Math.PI }];
  });
  hold(state, 12, {}, s => s.player.heldBy);
  return state;
}

test('a new game is relaxed unless told otherwise, and so is a save from before there was a choice', () => {
  assert.equal(createGame(world, 1).difficulty, 'relaxed');
  assert.equal(createGame(world, 1, 'normal').difficulty, 'normal');
  const { difficulty, ...older } = createGame(world, 1);
  assert.equal(difficultyOf(older), 'relaxed');
  assert.equal(pressesToFree(older), 3);
  assert.equal(checkSaved(createGame(world, 1, 'normal')).difficulty, 'normal');
});

test('bites and the chain take half as much in a relaxed game and half as much again in a hard one', () => {
  for (const [difficulty, share] of [['relaxed', 0.5], ['normal', 1], ['hard', 1.5]]) {
    const bitten = held(difficulty);
    hold(bitten, 3, {}, s => !s.player.heldBy);
    assert.equal(bitten.player.hp, 100 - 2 * world.enemyTypes.steeped_a.bite * share, difficulty);

    const struck = arranged(s => {
      s.difficulty = difficulty;
      s.enemies = [];
      enter(s, 'boiler', [4, 6.5]);
      Object.assign(s.stalker, { phase: 'chase', room: 'boiler', pos: [5.2, 6.5], yaw: Math.PI, goal: [4, 6.5] });
    });
    const [blow] = names(hold(struck, 6, {}, s => s.player.hp < 100), 'player_hurt');
    assert.equal(blow.hp, 100 - world.stalker.damage * share, difficulty);
  }
});

test('three presses are enough in a relaxed game, six in a normal and eight in a hard one, and the tea halves them', () => {
  for (const [difficulty, wanted, withTea] of [['relaxed', 3, 2], ['normal', 6, 3], ['hard', 8, 4]]) {
    for (const [presses, tea] of [[wanted, null], [withTea, { herbs: {}, brewed: [], effects: { breath: 60 } }]]) {
      const state = held(difficulty);
      if (tea) state.tea = tea;
      assert.equal(pressesToFree(state), presses);
      let count = 0;
      while (state.player.heldBy) {
        press(state, { use: true });
        press(state);
        count++;
      }
      assert.equal(count, presses, `${difficulty} ${tea ? 'with' : 'without'} tea`);
      assert.equal(state.player.hp, 100);
    }
  }
});

test('about a third more rounds lie about in a relaxed game, fewer in a hard one, and Christoph throws more over', () => {
  const found = { relaxed: {}, normal: {}, hard: {} };
  for (const difficulty of Object.keys(DIFFICULTIES)) for (const [room, { items }] of Object.entries(world.rooms)) for (const thing of items) {
    if (world.items[thing.type].kind !== 'ammo') continue;
    const state = arranged(s => {
      s.difficulty = difficulty;
      enter(s, room, [thing.pos[0], thing.pos[1]]);
      s.enemies = [];
      s.taken = Object.fromEntries(items.filter(i => i !== thing).map(i => [i.id, true]));
      for (const { id } of world.rooms[room].interact) s.flags[`done:${id}`] = true;
    });
    state.prompt = null;
    const [event] = names(press(state, { use: true }), 'pickup');
    assert.equal(event.id, thing.id);
    assert.equal(event.count, state.inventory.find(s => s?.type === thing.type).count, 'the interface names the same number');
    found[difficulty][thing.type] = (found[difficulty][thing.type] ?? 0) + event.count;
  }
  for (const type of ['pistol_ammo', 'shells']) {
    const more = found.relaxed[type] / found.normal[type];
    assert.ok(more > 1.25 && more < 1.45, `${type}: ${more}`);
  }
  assert.ok(found.relaxed.flares >= found.normal.flares);
  assert.ok(found.hard.pistol_ammo < found.normal.pistol_ammo);
  assert.ok(found.hard.shells <= found.normal.shells);
  assert.equal(found.hard.flares, found.normal.flares);

  const thrown = difficulty => {
    const state = arranged(s => {
      s.difficulty = difficulty;
      s.enemies = [];
      enter(s, 'station', [7, 5]);
      s.finale = { phase: 'power', t: 49.9, kit: [] };
    });
    return Object.fromEntries(names(hold(state, 0.5), 'pickup').map(e => [e.item, e.count]));
  };
  assert.deepEqual(thrown('normal'), { flares: 1, shells: 2 });
  assert.deepEqual(thrown('relaxed'), { flares: 1, shells: 3 });
});

test('a change in the middle of the night counts from the next step on', () => {
  const state = held('normal');
  press(state, { use: true });
  press(state, { use: true });
  press(state, { use: true });
  assert.ok(state.player.heldBy);
  state.difficulty = 'relaxed';
  press(state);
  assert.equal(state.player.heldBy, null);
});
