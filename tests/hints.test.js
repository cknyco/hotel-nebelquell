/** The hints about the buttons: each at its moment, one at a time, gone when done or after some seconds, and never twice. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { STANDARD } from '../web/js/gamepad.js';
import { hint } from '../web/js/prompts.js';
import { cameraFor } from '../web/js/sim/camera.js';
import { HINTS } from '../web/js/sim/hints.js';
import { TEXT } from '../web/js/ui/hints.js';
import { Bot } from './bot.js';
import { arranged, checkSaved, createGame, hold, playToTheEnd, press, world } from './driver.js';

const ALL = Object.keys(HINTS);

/** Jhon alone in the library, where nothing lies near him. Only the hints in `wanted` are still to come. */
function quiet(wanted, change = () => {}) {
  return arranged(s => {
    Object.assign(s, { room: 'library', camera: cameraFor(world.rooms.library, [6.4, 1.2], ''), enemies: [] });
    Object.assign(s.player, { pos: [6.4, 1.2], yaw: 0 });
    for (const { id } of world.rooms.library.interact) s.flags[`done:${id}`] = true;
    s.taken = Object.fromEntries(world.rooms.library.items.map(i => [i.id, true]));
    s.hints = { now: null, left: 0, pause: 0, over: ALL.filter(name => !wanted.includes(name)) };
    change(s);
  });
}
const withPistol = (loaded = 8, spare = 5) => s => {
  s.inventory[1] = { type: 'pistol', count: 1, loaded };
  s.inventory[2] = { type: 'pistol_ammo', count: spare };
  s.player.weapon = 'pistol';
};
const foe = (s, pos, more = {}) => s.enemies.push({ id: 'foe', type: 'steeped_a', room: 'library', pos, yaw: Math.PI, hp: 90, state: 'chase', anim: 'shamble', animTime: 0,
  timer: 0, rest: 0, unseen: 0, poise: 0, stride: 0, think: 0, way: null, waking: false, risen: false, shoved: 0, ...more });

test('the first hint of a game is how to walk, after the opening conversation', () => {
  const state = createGame(world, 1);
  press(state);
  assert.equal(state.mode, 'dialogue');
  assert.equal(state.hints.now, null);
  while (state.mode === 'dialogue') press(state, { ui: { cmd: 'next' } });
  press(state);
  assert.equal(state.hints.now, 'walk');
});

test('every hint comes at its moment and goes soon after the thing has been done', () => {
  const moments = {
    walk: [() => {}, {}, s => press(s, { move: 1 })],
    run: [() => {}, { move: 0.5 }, s => press(s, { move: 1, run: true })],
    take: [s => { delete s.taken.library_honey; s.player.pos = [3.8, 2.2]; }, {}, s => press(s, { use: true })],
    aim: [withPistol(), {}, s => press(s, { aim: true })],
    fire: [withPistol(), { aim: true }, s => hold(s, 0.5, { aim: true, fire: true })],
    reload: [withPistol(2), {}, s => press(s, { reload: true })],
    heal: [s => { s.player.hp = 55; s.inventory[3] = { type: 'bandage', count: 1 }; }, {},
      s => { press(s, { ui: { cmd: 'inventory' } }); press(s, { ui: { cmd: 'use', slot: 3 } }); press(s, { ui: { cmd: 'close' } }); }],
    free: [s => foe(s, [7.6, 1.2]), {}, s => { for (let i = 0; i < 12 && s.player.heldBy; i++) press(s, { use: i % 2 === 0 }); }],
    pockets: [() => {}, {}, s => { press(s, { ui: { cmd: 'inventory' } }); press(s, { ui: { cmd: 'close' } }); }],
  };
  assert.deepEqual(Object.keys(moments).sort(), [...ALL].sort());
  for (const [name, [change, input, act]] of Object.entries(moments)) {
    const state = quiet([name], change);
    hold(state, 12, input, s => s.hints.now);
    assert.equal(state.hints.now, name);
    act(state);
    assert.ok(state.hints.over.includes(name), `${name} is done`);
    assert.equal(state.hints.now, name, `${name} can still be read`);
    hold(state, 1.6, {}, s => s.mode !== 'play');
    assert.equal(state.hints.now, null, `${name} has gone`);
  }
});

test('a hint that is not followed goes after some seconds and does not come back', () => {
  const state = quiet(['walk']);
  press(state);
  hold(state, 8.5);
  assert.equal(state.hints.now, 'walk');
  hold(state, 1);
  assert.equal(state.hints.now, null);
  assert.ok(hold(state, 30, {}, s => s.hints.now) && state.hints.now === null);
});

test('what he does before its hint came needs none', () => {
  const state = quiet(['walk', 'run']);
  hold(state, 20, { move: 0.5, run: true }, s => s.hints.now);
  assert.equal(state.hints.now, null);
  assert.ok(['walk', 'run'].every(name => state.hints.over.includes(name)));
});

test('one after the other, with a pause, and none while somebody speaks', () => {
  const state = quiet(['aim', 'pockets'], withPistol());
  press(state);
  assert.equal(state.hints.now, 'aim');
  hold(state, 9.2);
  assert.equal(state.hints.now, null);
  hold(state, 2);
  assert.equal(state.hints.now, null, 'a moment of rest');
  hold(state, 1);
  assert.equal(state.hints.now, 'pockets');
  state.subtitles = { id: Object.keys(world.dialogue).find(id => !world.dialogue[id].pause), line: 0, t: 0 };
  press(state);
  assert.equal(state.hints.now, null);
  hold(state, 60, {}, s => !s.subtitles);
  hold(state, 1);
  assert.equal(state.hints.now, 'pockets', 'it waits until they have finished');
});

test('being held comes before everything else, and what it pushed aside comes again', () => {
  const state = quiet(['pockets', 'free']);
  press(state);
  assert.equal(state.hints.now, 'pockets');
  foe(state, [7.6, 1.2]);
  hold(state, 8, {}, s => s.player.heldBy);
  press(state);
  assert.equal(state.hints.now, 'free');
  state.enemies = [];
  state.player.heldBy = null;
  state.hints.over.push('free');
  hold(state, 14, {}, s => s.hints.now === 'pockets');
  assert.equal(state.hints.now, 'pockets');
});

test('with a gun in hand, one that comes for him is reason enough to say how to shoot', () => {
  const state = quiet(['fire'], withPistol());
  hold(state, 2);
  assert.equal(state.hints.now, null);
  foe(state, [10.4, 1.2]);
  press(state);
  assert.equal(state.hints.now, 'fire');
});

test('switched off there are none, and switched on again only those for what he has not done yet', () => {
  const state = quiet(['walk', 'pockets']);
  hold(state, 12, { hints: false });
  assert.deepEqual([state.hints.now, state.hints.over.length], [null, ALL.length - 2], 'nothing has been used up');
  hold(state, 0.2, { hints: false, move: 1 });
  press(state);
  assert.equal(state.hints.now, 'pockets');
  press(state, { hints: false });
  assert.equal(state.hints.now, null);
});

test('a gun in hand that is in no pocket does not stop the game', () => {
  const state = quiet(['reload'], s => { s.player.weapon = 'pistol'; });
  hold(state, 1);
  assert.equal(state.hints.now, null);
});

test('they are kept in the save, and a save from before there were hints goes on', () => {
  const state = checkSaved(quiet(['walk']));
  hold(state, 9.5);
  assert.ok(checkSaved(state).hints.over.includes('walk'));
  const older = arranged();
  delete older.hints;
  press(older);
  assert.equal(older.hints.now, 'walk');
});

test('in a whole game each hint is over once and none returns after that', () => {
  for (const difficulty of ['relaxed', 'normal']) for (const skill of ['steady', 'clumsy']) {
    const shown = new Set();
    let over = [], before = null;
    const { state, deaths } = playToTheEnd(new Bot(4, { skill }), 4, { difficulty, watch({ hints }) {
      if (hints.now && hints.now !== before) {
        assert.ok(!over.includes(hints.now), `${hints.now} came back`);
        shown.add(hints.now);
      }
      before = hints.now;
      over = [...hints.over];
    } });
    assert.equal(deaths.length, 0, 'or a loaded save would be the reason');
    assert.equal(new Set(state.hints.over).size, state.hints.over.length);
    assert.ok(shown.size >= 3, [...shown].join());
  }
});

test('every hint has its words, and every button in them a name on the keyboard and on the controller', () => {
  assert.deepEqual(Object.keys(TEXT).sort(), [...ALL].sort());
  for (const [name, text] of Object.entries(TEXT)) for (const [, control] of text.matchAll(/\{(\w+)\}/g)) {
    if (control === 'count') continue;
    assert.ok(hint(control), `${control} in ${name}`);
    assert.ok(hint(control, { layout: STANDARD, printed: STANDARD }), `${control} in ${name}, controller`);
  }
});
