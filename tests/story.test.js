/** Doors, items, screens, notes, puzzles, dialogues, telephones, goals. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { cameraFor } from '../web/js/sim/camera.js';
import { currentGoal } from '../web/js/sim/game.js';
import { arranged, check, checkSaved, createGame, hold, names, press, sounds, thingIn, types, world } from './driver.js';

/** Jhon in front of something, with nobody else around. */
function before(room, id, change = () => {}, offset = [0, 0]) {
  return arranged(state => {
    const { pos } = thingIn(room, id);
    Object.assign(state, { room, camera: cameraFor(world.rooms[room], pos, world.rooms[room].cameras[0].id), enemies: [] });
    Object.assign(state.player, { pos: [pos[0] + offset[0], pos[1] + offset[1]] });
    for (const thing of world.rooms[room].interact) if (thing.kind === 'trigger') state.flags[`done:${thing.id}`] = true;
    change(state);
  });
}
const ui = (state, cmd, more) => press(state, { ui: { cmd, ...more } });

test('the game opens with the first scene, and the scene ends in play', () => {
  const state = createGame(world, 1), events = press(state);
  assert.deepEqual(names(events, 'dialogue'), [{ type: 'dialogue', id: 'opening', line: 0 }]);
  assert.deepEqual([state.mode, state.flags.awake], ['dialogue', true]);
  const { time } = state;
  hold(state, 1, { move: 1 });
  assert.equal(state.time, time, 'the world stands still');
  for (const _ of world.dialogue.opening.lines) ui(state, 'next');
  assert.equal(state.mode, 'play');
  assert.equal(names(hold(state, 5), 'dialogue').length, 0, 'triggers go off once');
});

test('a door changes the room at half time and leaves him in front of its pair', () => {
  const state = before('lobby', 'lobby_office', undefined, [0.5, 0]);
  press(state);
  assert.deepEqual(state.prompt, { kind: 'door', id: 'lobby_office' });
  assert.ok(sounds(press(state, { use: true })).includes('door_wood'));
  assert.equal(state.mode, 'door');
  hold(state, types.DOOR_SECONDS / 2 - 0.05);
  assert.equal(state.room, 'lobby');
  const events = hold(state, 0.1);
  assert.deepEqual(names(events, 'room'), [{ type: 'room', room: 'office', door: 'office_lobby' }]);
  hold(state, types.DOOR_SECONDS);
  assert.deepEqual([state.room, state.mode, state.transition, state.music], ['office', 'play', null, 'mus_safe']);
  assert.deepEqual(state.visited, ['lobby', 'office']);
  assert.ok(Math.abs(state.player.pos[0] - 4.6) < 1e-6 && Math.abs(state.player.pos[1] - 2.5) < 1e-6);
});

test('locks: refused without the key, opened with it on both sides, and the key is used up', () => {
  const state = before('lobby', 'lobby_gallery', undefined, [0, -0.6]);
  press(state);
  assert.match(names(press(state, { use: true }), 'locked')[0].text, /winter gallery/);
  assert.equal(state.mode, 'play');
  state.keyItems.push('gallery_key');
  const [unlock] = names(press(state, { use: true }), 'unlock');
  assert.equal(unlock.item, 'gallery_key');
  assert.ok(state.doors.lobby_gallery && state.doors.gallery_lobby);
  assert.deepEqual([state.keyItems, state.mode], [[], 'play']);
  press(state, { use: true });
  assert.equal(state.mode, 'door');
});

test('a bolt opens from its own side only, and the front door never', () => {
  const inside = before('boiler', 'boiler_kitchen', undefined, [-0.6, 0]);
  assert.ok(sounds([...press(inside), ...press(inside, { use: true })]).includes('door_bolt'));
  const outside = before('kitchen', 'kitchen_boiler', undefined, [0, -0.6]);
  press(outside);
  assert.equal(names(press(outside, { use: true }), 'locked').length, 1);
  const front = before('lobby', 'lobby_front', undefined, [0, 0.6]);
  press(front);
  assert.match(names(press(front, { use: true }), 'locked')[0].text, /snow/);
});

test('items: ammunition stacks, a weapon comes loaded, and what does not fit stays where it is', () => {
  const state = before('office', 'office_pistol', undefined, [0.2, -0.6]);
  press(state);
  const events = press(state, { use: true });
  assert.deepEqual(names(events, 'pickup'), [{ type: 'pickup', id: 'office_pistol', item: 'pistol', count: 1 }]);
  assert.deepEqual(state.inventory[1], { type: 'pistol', count: 1, loaded: 8 });
  assert.deepEqual([state.player.weapon, state.taken.office_pistol], ['pistol', true]);

  const full = before('office', 'office_pistol', s => {
    s.inventory = s.inventory.map(() => ({ type: 'tonic', count: 2 }));
    s.player.weapon = null;
  }, [0.2, -0.6]);
  press(full);
  assert.equal(names(press(full, { use: true }), 'inventory_full')[0].item, 'pistol');
  assert.equal(full.taken.office_pistol, undefined);
});

test('inventory: equip, heal, load, stack, swap, drop, and refusals change nothing', () => {
  const state = before('office', 'office_radio', s => {
    s.player.hp = 50;
    s.inventory.splice(0, 6, { type: 'knife', count: 1 }, { type: 'pistol', count: 1, loaded: 2 },
      { type: 'pistol_ammo', count: 30 }, { type: 'pistol_ammo', count: 15 }, { type: 'bandage', count: 1 },
      { type: 'tonic', count: 1 });
  }, [0.8, 0]);
  ui(state, 'inventory');
  const { time } = state;
  ui(state, 'equip', { slot: 1 });
  assert.equal(state.player.weapon, 'pistol');
  ui(state, 'use', { slot: 4 });
  assert.deepEqual([state.player.hp, state.inventory[4]], [85, null]);
  ui(state, 'use', { slot: 5 });
  assert.equal(state.player.hp, 100);
  ui(state, 'reload', { slot: 1 });
  assert.deepEqual([state.inventory[1].loaded, state.inventory[3].count], [8, 9]);
  ui(state, 'move', { from: 3, to: 2 });
  assert.deepEqual([state.inventory[2].count, state.inventory[3]], [39, null]);
  ui(state, 'move', { from: 0, to: 7 });
  assert.deepEqual([state.inventory[0], state.inventory[7].type], [null, 'knife']);
  ui(state, 'drop', { slot: 2 });
  assert.equal(state.inventory[2], null);
  const same = JSON.stringify(state.inventory);
  const refused = [['drop', { slot: 1 }], ['equip', { slot: 4 }], ['use', { slot: 7 }], ['reload', { slot: 1 }],
    ['move', { from: 4, to: 1 }], ['move', { from: 1, to: 99 }], ['read', { note: 'diary' }]];
  for (const [cmd, more] of refused) {
    assert.ok(names(ui(state, cmd, more), 'mode').length === 0, cmd);
  }
  assert.equal(JSON.stringify(state.inventory), same);
  assert.equal(state.time, time);
  ui(state, 'close');
  assert.equal(state.mode, 'play');
});

test('the trunk keeps everything, also the weapon in his hand', () => {
  const state = before('office', 'office_trunk', s => {
    s.inventory[1] = { type: 'pistol', count: 1, loaded: 5 };
    s.player.weapon = 'pistol';
  }, [0, 0.7]);
  press(state);
  press(state, { use: true });
  assert.equal(state.mode, 'storage');
  ui(state, 'store', { slot: 1 });
  assert.deepEqual([state.storage, state.player.weapon], [[{ type: 'pistol', count: 1, loaded: 5 }], 'knife']);
  ui(state, 'store', { slot: 0 });
  assert.equal(state.player.weapon, null);
  ui(state, 'take', { index: 0 });
  assert.deepEqual([state.inventory[0].loaded, state.storage.length], [5, 1]);
  ui(state, 'close');
  check(state);
  hold(state, 1, { aim: true, fire: true, reload: true });
});

test('notes are kept, and the radio saves a state that goes on the same', () => {
  const state = before('office', 'office_log', undefined, [0, -0.6]);
  press(state);
  assert.equal(names(press(state, { use: true }), 'note')[0].id, 'porter_log');
  ui(state, 'close');
  assert.deepEqual([state.notes, state.note, state.mode], [['porter_log'], null, 'play']);
  state.player.pos = [1.1, 2.8];
  press(state);
  assert.equal(names(press(state, { use: true }), 'save').length, 1);
  const loaded = checkSaved(state), input = { move: 1, turn: 0.4, run: true };
  assert.deepEqual(hold(loaded, 10, input), hold(state, 10, input));
  assert.deepEqual(loaded, state);
});

test('the three puzzles open with their solution and with nothing else', () => {
  for (const [room, id, puzzle, offset] of [['library', 'library_glasses', 'barometers', [0, -0.7]],
    ['treatment', 'treatment_valves', 'valves', [0, 0.7]], ['baths', 'baths_bells', 'bells', [-0.7, 0]]]) {
    const state = before(room, id, s => { if (room === 'treatment') s.flags.pump_on = true; }, offset);
    const { solution, kind, effect } = world.puzzles[puzzle];
    press(state);
    press(state, { use: true });
    assert.equal(state.puzzle, puzzle);
    const enter = values => (kind === 'bells' ? values.flatMap(index => ui(state, 'strike', { index }))
      : [...values.flatMap((value, index) => ui(state, 'set', { index, value })), ...ui(state, 'confirm')]);
    assert.equal(names(enter([...solution.slice(1), solution[0]]), 'puzzle_wrong').length, 1, puzzle);
    assert.equal(state.mode, 'puzzle');
    const events = enter(solution);
    assert.equal(names(events, 'puzzle_solved').length, 1);
    assert.ok(state.puzzles[puzzle].solved && state.flags[effect.sets[0]]);
    assert.equal(state.mode, 'play');
    if (effect.gives) assert.ok(state.keyItems.includes(effect.gives[0].type));
    press(state, { use: true });
    assert.notEqual(state.mode, 'puzzle', 'solved for good');
  }
});

test('the telephone rings every few seconds until he answers', () => {
  const state = before('office', 'office_call_1', undefined, [-0.2, -0.8]);
  assert.equal(sounds(hold(state, types.PHONE_RING_SECONDS * 3)).filter(n => n === 'phone_ring').length, 3);
  assert.ok(sounds(press(state, { use: true })).includes('phone_pickup'));
  while (state.mode === 'dialogue') ui(state, 'next');
  assert.ok(!sounds(hold(state, 10)).includes('phone_ring'));
});

test('lines of a dialogue that does not pause follow each other while the game runs on', () => {
  const state = before('kitchen', 'kitchen_locker', s => { s.keyItems.push('freezer_key'); }, [0, -0.7]);
  press(state);
  const events = [...press(state, { use: true }), ...hold(state, 8)];
  assert.deepEqual(names(events, 'subtitle').map(e => e.text), world.dialogue.locker.lines.map(l => l.text));
  assert.equal(state.subtitles, null);
  assert.deepEqual(state.keyItems, ['gallery_key']);
  assert.match(names(events, 'goal')[0].text, /barometers/);
  assert.equal(currentGoal(world, state).until, 'cabinet_open');
});
