/** Herr Glocke, Christoph, and the last minutes on the platform. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { cameraFor } from '../web/js/sim/camera.js';
import { distance } from '../web/js/sim/geometry.js';
import { hurtStalker } from '../web/js/sim/stalker.js';
import { arranged, check, hold, names, press, sounds, types, world } from './driver.js';

/** Jhon in a room with every door open, and Herr Glocke at a place in some room, or not there at all. */
function hunted(room, pos, glocke, change = () => {}) {
  return arranged(state => {
    Object.assign(state, { room, camera: cameraFor(world.rooms[room], pos, world.rooms[room].cameras[0].id), enemies: [] });
    Object.assign(state.player, { pos });
    for (const id of Object.keys(state.doors)) state.doors[id] = id !== 'lobby_front';
    for (const { interact } of Object.values(world.rooms)) for (const { id } of interact) state.flags[`done:${id}`] = true;
    if (glocke) Object.assign(state.stalker, { phase: 'roam', yaw: 0, wait: 14, ...glocke });
    change(state);
  });
}

test('he comes when the fuse is taken, through the door behind Jhon', () => {
  const state = hunted('boiler', [11, 7.9]);
  press(state);
  const events = [...press(state, { use: true }), ...hold(state, 3)];
  assert.deepEqual(names(events, 'stalker_enter').map(e => e.door), ['boiler_treatment']);
  assert.deepEqual([state.stalker.room, state.stalker.phase, state.music], ['boiler', 'chase', 'mus_chase']);
  assert.equal(state.mode, 'dialogue');
  while (state.mode === 'dialogue') press(state, { ui: { cmd: 'next' } });
  assert.ok(sounds(hold(state, 1)).includes('glocke_toll'));
});

test('he walks up to Jhon and swings; stepping back in time avoids the chain', () => {
  const still = hunted('dining', [8, 4.6], { room: 'dining', pos: [4, 4.6] });
  const events = hold(still, 10, {}, s => s.player.hp < 100);
  assert.ok(sounds(events).includes('glocke_swing'));
  assert.equal(still.player.hp, 100 - world.stalker.damage);

  const quick = hunted('dining', [8, 4.6], { room: 'dining', pos: [4, 4.6] });
  hold(quick, 10, {}, s => s.stalker.state === 'swing');
  hold(quick, 0.25);                                        // time to see it coming
  quick.player.yaw = 0;
  hold(quick, 1.2, { move: 1, run: true });
  assert.equal(quick.player.hp, 100);
});

test('the third, fifth and seventh flare keep him down longer each time, the ones between do not, and bullets never do', () => {
  for (const [difficulty, share] of [['relaxed', 25], ['normal', 25], ['hard', 15]]) {
    const state = arranged((s) => { s.difficulty = difficulty; Object.assign(s.stalker, { phase: 'chase', room: s.room, pos: [6.5, 6], state: 'idle' }); });
    const events = [], g = { world, state, events, dt: types.STEP }, down = () => { events.length = 0; state.stalker.state = 'idle'; hurtStalker(g, 60, true); return names(events, 'stalker_stunned')[0].seconds; };
    const heard = [], seconds = Array.from({ length: 9 }, () => { const s = down(); heard.push(Number(names(events, 'stalker_stunned')[0].longer)); return s; });
    assert.deepEqual(seconds.map((s) => Math.round(s)), [1, 1, 2, 2, 3, 3, 4, 4, 4].map((n) => n * share), difficulty);
    assert.deepEqual(heard, [0, 0, 1, 0, 1, 0, 1, 0, 0], 'he says so each time it gets longer');
    events.length = 0; state.stalker.state = 'idle';
    hurtStalker(g, 300, false);
    assert.equal(Math.round(names(events, 'stalker_stunned')[0].seconds), share, 'bullets as before');
  }
});

test('a flare stuns him for 25 seconds, 300 points of damage do the same, less does not', () => {
  const armed = (weapon, loaded) => hunted('dining', [8, 4.6], { room: 'dining', pos: [4.6, 4.6] }, s => {
    s.inventory[1] = { type: weapon, count: 1, loaded };
    s.player.weapon = weapon;
  });
  const flare = armed('flare_gun', 1);
  hold(flare, 0.6, { aim: true });
  assert.equal(names(press(flare, { aim: true, fire: true }), 'stalker_stunned')[0].seconds, 25);
  const { pos } = flare.stalker;
  const events = hold(flare, 24.9);
  assert.deepEqual([flare.stalker.pos, flare.player.hp], [pos, 100]);
  assert.ok(!sounds(events).includes('glocke_toll'));
  assert.equal(flare.music, 'mus_dread');
  assert.equal(names(hold(flare, 0.3), 'stalker_recover').length, 1);

  const gun = armed('shotgun', 2);
  hold(gun, 0.6, { aim: true });
  press(gun, { aim: true, fire: true });
  hold(gun, 1, { aim: true });
  press(gun, { aim: true, fire: true });
  assert.deepEqual([gun.stalker.stagger, gun.stalker.state === 'stunned'], [200, false]);

  const hard = armed('flare_gun', 1);
  hard.difficulty = 'hard';
  hold(hard, 0.6, { aim: true });
  assert.equal(names(press(hard, { aim: true, fire: true }), 'stalker_stunned')[0].seconds, 15, 'sooner up in a hard game');
  hold(hard, 14.8);
  assert.equal(hard.stalker.state, 'stunned');
  hold(hard, 0.4);
  assert.notEqual(hard.stalker.state, 'stunned');
});

test('he never enters a safe room, and turns away when Jhon goes into one', () => {
  const state = hunted('lobby', [2, 5.5], { room: 'lobby', pos: [6, 6], phase: 'chase' });
  state.player.yaw = Math.PI;
  hold(state, 1, { move: 1 }, s => s.prompt?.id === 'lobby_office');
  press(state, { use: true });
  hold(state, 2);
  assert.deepEqual([state.room, state.stalker.phase], ['office', 'roam']);
  const visited = new Set();
  for (let i = 0; i < 600; i++) {
    hold(state, 1);
    visited.add(state.stalker.room);
  }
  assert.ok(visited.size >= 5, [...visited].join());
  for (const room of world.stalker.safeRooms) assert.ok(!visited.has(room), room);
});

test('his bell always sounds before he comes in, and he waits while Jhon stands at the door', () => {
  let visits = 0;
  for (let seed = 1; seed <= 12; seed++) {
    const state = hunted('kitchen', [6.6, 5.4], { room: 'gallery', pos: [9, 2] }, s => { s.rngState = seed; });
    const tolls = [];
    for (let i = 0; i < 200 * 60 && state.mode === 'play'; i++) {
      state.player.hp = 100;
      const events = press(state);
      if (sounds(events).includes('glocke_toll')) tolls.push(state.time);
      if (!names(events, 'stalker_enter').length) continue;
      visits++;
      assert.ok(tolls.some(t => t < state.time - 2 && t > state.time - 8), `came without warning at ${state.time}`);
      assert.ok(distance(state.stalker.pos, state.player.pos) > 1.8);
    }
    check(state);
  }
  assert.ok(visits >= 12, `${visits}`);
});

test('he follows through the door, and loses Jhon after a while', () => {
  const state = hunted('kitchen', [1, 3], { room: 'kitchen', pos: [6.6, 5.4], phase: 'chase' });
  press(state);
  press(state, { use: true });
  hold(state, 1.6);
  assert.deepEqual([state.room, state.stalker.room], ['dining', 'kitchen']);
  Object.assign(state.player, { pos: [1, 1] });             // out of the way at the far end
  const events = hold(state, 12, {}, s => s.stalker.room === 'dining');
  assert.equal(names(events, 'stalker_enter')[0].door, 'dining_kitchen');
  assert.equal(state.stalker.phase, 'chase');
});

test('Christoph waits, then follows closely, through doors, and never stands in the way', () => {
  const state = hunted('spring', [8.2, 4.7], null, s => { s.companion.state = 'follow'; });
  for (const [x, y] of [[8.5, 8.6], [2.5, 8.6], [1.5, 2.5], [5.1, 1]]) {
    for (let i = 0; i < 1200 && distance(state.player.pos, [x, y]) > 0.3; i++) {
      state.player.yaw = Math.atan2(y - state.player.pos[1], x - state.player.pos[0]);
      press(state, { move: 1, run: true });
      check(state);
      assert.ok(distance(state.companion.pos, state.player.pos) < 4.5);
    }
    assert.ok(distance(state.player.pos, [x, y]) <= 0.3, `held up at ${state.player.pos}`);
  }
  hold(state, 3);
  const apart = distance(state.companion.pos, state.player.pos);
  assert.ok(apart > 0.59 && apart < 1.8, `${apart}`);

  const nudge = [...state.companion.pos], start = [...state.player.pos];
  state.player.yaw = Math.atan2(nudge[1] - start[1], nudge[0] - start[0]);
  hold(state, 1, { move: 1 });
  assert.ok(distance(state.player.pos, start) > 1.2, 'Christoph stood in the way');

  Object.assign(state.player, { pos: [5.1, 0.7] });
  press(state);
  press(state, { use: true });
  hold(state, 1.7);
  assert.deepEqual([state.room, state.companion.room], ['baths', 'baths']);
  assert.ok(distance(state.companion.pos, state.player.pos) < 1);
});

/** On the platform with the desk within reach. */
const platform = (keys = []) => hunted('station', [1.6, 4.5], null, s => {
  s.flags.rescued = true;
  delete s.flags['done:station_desk'];
  s.keyItems = keys;
  Object.assign(s.companion, { room: 'station', pos: [2.4, 4.5], state: 'follow' });
});

test('the finale: power for 90 seconds, Herr Glocke at 40, a flare at 50, then 40 seconds to board', () => {
  const state = platform();
  press(state);
  press(state, { use: true });
  while (state.mode === 'dialogue') press(state, { ui: { cmd: 'next' } });
  assert.deepEqual([state.finale, state.companion.state, state.music], [{ phase: 'power', t: 0, kit: [] }, 'panel', 'mus_finale']);
  assert.ok(distance(state.companion.pos, state.player.pos) > 0.59, 'they share the desk');
  state.player.pos = [10.5, 3];
  const seen = {};
  for (let i = 0; i < 131 * 60 && state.mode === 'play'; i++) {
    state.player.hp = 100;
    for (const e of press(state)) {
      if (['stalker_enter', 'pickup'].includes(e.type) || e.flag === 'car_ready') seen[e.type] ??= i / 60;
      if (e.type === 'sound' && e.name === 'glocke_toll') seen.toll ??= i / 60;
    }
    if (Math.abs(i / 60 - 20) < 0.01) {
      assert.ok(distance(state.companion.pos, world.finale.panelPos) < 0.2);
      Object.assign(state.player, { pos: [10.5, 0.9] });
      press(state);
      assert.equal(names(press(state, { use: true }), 'message')[0].text, world.finale.doorText);
    }
  }
  assert.ok(seen.toll < seen.stalker_enter - 5 && Math.abs(seen.stalker_enter - 40) < 0.1);
  assert.ok(Math.abs(seen.pickup - 50) < 0.1 && Math.abs(seen.flag - 90) < 0.1);
  assert.deepEqual([state.ending, state.mode], ['late', 'dialogue']);
  while (state.mode === 'dialogue') press(state, { ui: { cmd: 'next' } });
  assert.deepEqual([state.mode, state.music], ['ending', 'mus_late']);
});

test('in the finale full pockets lose nothing: the flare waits until there is room', () => {
  const state = platform();
  press(state);
  press(state, { use: true });
  while (state.mode === 'dialogue') press(state, { ui: { cmd: 'next' } });
  Object.assign(state, { enemies: [], inventory: state.inventory.map(() => ({ type: 'tonic', count: 2 })), storage: [] });
  state.player.weapon = null;
  state.finale.t = 49.9;
  assert.equal(names(hold(state, 0.5), 'inventory_full').length, 1, 'he is told once');
  assert.deepEqual([state.storage, state.finale.kit.map(k => k.type)], [[], ['flares', 'shells']]);
  state.inventory[3] = state.inventory[5] = null;
  const events = press(state);
  assert.deepEqual(names(events, 'pickup').map(e => e.item), ['flares', 'shells']);
  assert.deepEqual(sounds(events).filter(name => name === 'item_pickup'), ['item_pickup'], 'thrown together, heard once');
  assert.deepEqual([state.finale.kit, state.inventory[3].type, state.inventory[5].type], [[], 'flares', 'shells']);
});

test('boarding with the ring and without it lead to different endings, and to a hug', () => {
  for (const [keys, ending] of [[['ring'], 'ring'], [[], 'rescued']]) {
    const state = platform(keys);
    Object.assign(state, { finale: { phase: 'board', t: 5, kit: [] } });
    state.flags.car_ready = true;
    delete state.flags['done:station_board'];
    state.player.pos = [7, 7.5];
    press(state);
    assert.ok(sounds(press(state, { use: true })).includes('car_depart'));
    assert.deepEqual([state.ending, state.camera, state.stalker.phase, state.enemies], [ending, 'c3', 'absent', []]);
    const events = [];
    while (state.mode === 'dialogue') events.push(...press(state, { ui: { cmd: 'next' } }));
    assert.equal(names(events, 'ending')[0].ending, ending);
    if (ending === 'ring') assert.deepEqual([state.player.anim, state.companion.anim], ['hug', 'hug']);
  }
});

test('the rescue: warm water frees Christoph, he hands over the key and comes along', () => {
  const state = arranged(s => {
    Object.assign(s, { room: 'spring', camera: 'c1', enemies: [], keyItems: ['flask'] });
    Object.assign(s.player, { pos: [8.4, 5] });
    s.flags['done:spring_found'] = true;
  });
  press(state);
  assert.equal(state.companion.anim, 'wait');
  press(state, { use: true });
  assert.deepEqual([state.camera, state.companion.state, state.keyItems], ['c3', 'follow', ['station_key']]);
  while (state.mode === 'dialogue') press(state, { ui: { cmd: 'next' } });
  assert.notEqual(state.camera, 'c3');
  assert.notEqual(state.companion.anim, 'wait');
});
