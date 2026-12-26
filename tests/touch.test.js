/** Fingers: the stick that appears where the thumb lands, use, the one gesture for aiming and firing, the small buttons, and the way through input.js into the rules. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createFingers, FULL, NOTHING, RUN } from '../web/js/touch.js';
import { arranged, hold, names, press, world } from './driver.js';

/** A screen of 844 x 340: the stick on the left, the buttons as in ui/touchplace.js on the right, more or less. */
const PLACES = { use: [749, 273], fire: [753, 191], reload: [765, 121], pet: [690, 121], pause: [765, 34], pockets: [79, 34], notebook: [79, 88], plan: [79, 142] };
const zoneAt = (x, y) => Object.keys(PLACES).find((name) => Math.hypot(PLACES[name][0] - x, PLACES[name][1] - y) < 34) ?? (x < 422 ? 'walk' : null);
const STANDS = { aim: null, raised: 0, busy: 0, heldBy: null }, READY = { aim: 0, raised: 0.3, busy: 0, heldBy: null };

function hands() {
  const commands = [], fingers = createFingers({ zoneAt, onCommand: (name) => commands.push(name) });
  return { fingers, commands,
    touch(id, name, [dx, dy] = [0, 0]) { fingers.down(id, PLACES[name][0] + dx, PLACES[name][1] + dy); },
    slide(id, name, dx, dy) { fingers.move(id, PLACES[name][0] + dx, PLACES[name][1] + dy); } };
}

test('nobody touches anything: nothing is wished', () => {
  assert.deepEqual(hands().fingers.read(STANDS), NOTHING);
});

test('the stick is where the thumb lands, a small push is nothing, a full one is 1, and further out he runs', () => {
  const { fingers } = hands();
  fingers.down(1, 200, 250);
  assert.deepEqual([fingers.thumb.x0, fingers.thumb.y0], [200, 250]);
  assert.deepEqual(fingers.read(STANDS), { ...NOTHING, on: true });
  fingers.move(1, 204, 250);
  assert.ok(fingers.read(STANDS).x < 0.28, 'input.js takes this for nothing');
  fingers.move(1, 200, 250 - FULL);
  let { x, y, run } = fingers.read(STANDS);
  assert.deepEqual([x, y, run], [0, -1, false]);
  fingers.move(1, 200, 250 - RUN - 1);
  ({ x, y, run } = fingers.read(STANDS));
  assert.deepEqual([x, y, run], [0, -1, true]);
  fingers.move(1, 200, 250 - RUN + 4);
  assert.equal(fingers.read(STANDS).run, true, 'a thumb that trembles at the edge does not make him stumble');
  fingers.move(1, 200, 250 - FULL);
  assert.equal(fingers.read(STANDS).run, false);
  fingers.up(1);
  assert.deepEqual(fingers.read(STANDS), NOTHING);
});

test('the stick follows a thumb that goes far, so that the way back is short', () => {
  const { fingers } = hands();
  fingers.down(1, 100, 250);
  fingers.move(1, 300, 250);
  assert.ok(Math.abs(fingers.thumb.x - fingers.thumb.x0) <= 76.001);
  fingers.move(1, 300 - 76 - FULL, 250);
  assert.equal(fingers.read(STANDS).x, -1);
});

test('use counts once for every touch, at once, and holding it does nothing more', () => {
  const { fingers, touch } = hands();
  touch(1, 'use');
  assert.equal(fingers.read(STANDS).use, true);
  assert.equal(fingers.read(STANDS).use, false);
  fingers.up(1);
  assert.equal(fingers.read(STANDS).use, false);
  touch(2, 'use');
  assert.equal(fingers.read(STANDS).use, true);
});

test('the paw strokes Olivia for as long as it is held, opens nothing, and lets go when a screen comes up', () => {
  const { fingers, touch } = hands();
  touch(1, 'pet');
  for (let i = 0; i < 200; i++) assert.deepEqual(fingers.read(STANDS), { ...NOTHING, pet: true });
  fingers.up(1);
  assert.deepEqual(fingers.read(STANDS), NOTHING);
  touch(2, 'pet');
  fingers.forget();
  assert.equal(fingers.read(STANDS).pet, false);
});

test('touching the crosshair aims, letting go fires once, as soon as the weapon is up', () => {
  const { fingers, touch } = hands();
  touch(1, 'fire');
  for (let i = 0; i < 100; i++) assert.deepEqual([fingers.read(READY).aim, fingers.read(READY).fire], [true, false], 'nothing is fired while it is held');
  fingers.up(1);
  assert.deepEqual([fingers.read(READY).aim, fingers.read(READY).fire], [true, false], 'the first of the two fired');
});

test('a short tap is a whole shot: it waits until the weapon is up, and until he has recovered from the last one', () => {
  const { fingers, touch } = hands();
  touch(1, 'fire');
  fingers.up(1);
  for (const player of [STANDS, { ...READY, raised: 0.1 }, { ...READY, busy: 0.2 }]) {
    const { aim, fire } = fingers.read(player);
    assert.deepEqual([aim, fire], [true, false]);
  }
  assert.equal(fingers.read(READY).fire, true);
  assert.equal(fingers.read(READY).fire, false);
});

test('a shot that cannot be fired for a second is forgotten, and none waits for him to get free', () => {
  const { fingers, touch } = hands();
  touch(1, 'fire');
  fingers.up(1);
  for (let i = 0; i < 60; i++) fingers.read({ ...READY, busy: 1 });
  assert.equal(fingers.read(READY).fire, false);
  touch(1, 'fire');
  fingers.up(1);
  fingers.read({ ...READY, heldBy: 'foe' });
  assert.equal(fingers.read(READY).fire, false);
});

test('after a shot the weapon stays up for a moment, but not while he is walking', () => {
  const steps = (thumb) => {
    const { fingers, touch } = hands();
    if (thumb) { fingers.down(7, 200, 250); fingers.move(7, 200, 200); }
    touch(1, 'fire');
    fingers.up(1);
    assert.equal(fingers.read(READY).fire, true);
    let n = 0;
    while (fingers.read(READY).aim) n++;
    return n;
  };
  assert.ok(steps(false) > 30);
  assert.equal(steps(true), 0);
});

test('slid up it is the head, down the legs, also for the shot; to the left the weapon goes down and nothing is fired', () => {
  const { fingers, touch, slide } = hands();
  touch(1, 'fire');
  slide(1, 'fire', 5, -10);
  assert.equal(fingers.read(READY).high, 0);
  slide(1, 'fire', 5, -30);
  assert.equal(fingers.read(READY).high, 1);
  slide(1, 'fire', 5, -22);
  assert.equal(fingers.read(READY).high, 1, 'it does not flicker at the edge');
  slide(1, 'fire', 0, 32);
  assert.equal(fingers.read(READY).high, -1);
  fingers.up(1);
  const { fire, high } = fingers.read(READY);
  assert.deepEqual([fire, high], [true, -1]);

  touch(2, 'fire');
  slide(2, 'fire', -60, 10);
  assert.equal(fingers.read(READY).aim, false);
  slide(2, 'fire', -10, 0);
  assert.equal(fingers.read(READY).aim, true, 'he may think again');
  slide(2, 'fire', -60, 0);
  fingers.up(2);
  assert.deepEqual(fingers.read(READY), NOTHING);
});

test('the small buttons act when the finger leaves them, and not when it has slipped away', () => {
  const { fingers, commands, touch, slide } = hands();
  for (const name of ['pause', 'pockets', 'notebook', 'plan']) {
    touch(1, name);
    assert.equal(commands.length, 0);
    fingers.up(1);
    assert.equal(commands.pop(), name);
    touch(1, name);
    slide(1, name, 60, 0);
    fingers.up(1);
  }
  assert.deepEqual(commands, []);
});

test('two thumbs do not disturb each other, and a second finger on the left is not a second stick', () => {
  const { fingers, touch } = hands();
  fingers.down(1, 200, 250);
  fingers.move(1, 200, 200);
  fingers.down(2, 300, 250);
  fingers.move(2, 340, 250);
  touch(3, 'use');
  const { x, y, use } = fingers.read(STANDS);
  assert.deepEqual([x, y, use], [0, -1, true]);
});

test('a finger that the system takes away fires nothing, and a screen that comes up drops everything but the thumb', () => {
  const { fingers, touch } = hands();
  touch(1, 'fire');
  fingers.cancel(1);
  assert.deepEqual(fingers.read(READY), NOTHING);

  fingers.down(4, 200, 250);
  fingers.move(4, 200, 250 - FULL);
  touch(1, 'fire');
  fingers.up(1);
  touch(2, 'use');
  fingers.forget();
  assert.deepEqual(fingers.read(READY), { ...NOTHING, on: true, y: -1 });
  fingers.clear();
  assert.deepEqual(fingers.read(READY), NOTHING);
});

/* Through input.js into the rules. */

const listeners = {};
globalThis.addEventListener = (type, listener) => { listeners[type] = listener; };
const { createInput } = await import('../web/js/input.js');
const PADS = { read: () => ({ stick: { x: 0, y: 0 }, on: {} }) };
const CAMERA = { forward: [0, 1, 0] };            // looks north: up in the picture is north in the room

/** Shows a room as the game does. */
const { makeCamera, project, ASPECT } = await import('../web/js/view/camera.js');

/** Jhon alone in the dining hall with a loaded pistol, and one that has seen him. */
function facing(change = () => {}) {
  return arranged((s) => {
    Object.assign(s, { room: 'dining', enemies: [] });
    Object.assign(s.player, { pos: [6, 1.2], yaw: 0, weapon: 'pistol' });
    s.inventory[1] = { type: 'pistol', count: 1, loaded: 8 };
    change(s);
  });
}
function wired(controls = 'tank') {
  const hand = hands(), input = createInput(PADS, {}, hand.fingers);
  return { ...hand, input, run(state, seconds) {
    const events = [];
    for (let i = 0; i < seconds * 60; i++) events.push(...press(state, input.read({ controls, camera: CAMERA, player: state.player, yaw: state.player.yaw }, state.mode !== 'play')));
    return events;
  } };
}

test('he walks where the thumb points in the picture, whatever steering is set, and stops when it is lifted', () => {
  for (const controls of ['tank', 'modern']) for (const [dx, dy, yaw] of [[FULL, 0, 0], [0, -FULL, Math.PI / 2], [-FULL, 0, Math.PI], [FULL * 0.7, -FULL * 0.7, Math.PI / 4]]) {
    const state = facing((s) => { s.player.pos = [4, 3]; }), { fingers, run } = wired(controls);
    fingers.down(1, 200, 250);
    fingers.move(1, 200 + dx, 250 + dy);
    run(state, 1.2);
    assert.ok(Math.abs(Math.atan2(Math.sin(state.player.yaw - yaw), Math.cos(state.player.yaw - yaw))) < 0.1, `${controls} ${dx} ${dy}: ${state.player.yaw}`);
    assert.equal(state.player.anim, 'walk');
    fingers.move(1, 200 + dx * 1.6, 250 + dy * 1.6);
    run(state, 0.1);
    assert.equal(state.player.anim, 'run');
    fingers.up(1);
    run(state, 0.1);
    assert.equal(state.player.anim, 'idle');
  }
});

test('up is up: in every picture of the house he goes where the thumb points, wherever he stands', () => {
  const off = [];
  for (const room of Object.values(world.rooms)) for (const def of room.cameras) {
    const camera = makeCamera(def);
    for (let x = 0.5; x < room.size[0]; x++) for (let y = 0.5; y < room.size[1]; y++) for (const push of [0, 1, 2, 3].map((n) => n * Math.PI / 2)) {
      const at = project(camera, [x, y, 0.9]);
      if (at.x < 0 || at.x > 1 || at.y < 0 || at.y > 1 || Math.hypot(x - camera.pos[0], y - camera.pos[1]) < 2) continue;
      const { fingers, input } = wired();
      fingers.down(1, 200, 250);
      fingers.move(1, 200 + FULL * Math.cos(push), 250 - FULL * Math.sin(push));
      const { move, face } = input.read({ controls: 'tank', camera, yaw: 0, player: { ...READY, aim: null, pos: [x, y], yaw: 0 } }, false), to = project(camera, [x + 0.2 * Math.cos(face), y + 0.2 * Math.sin(face), 0.9]);
      assert.equal(move, 1);
      const seen = Math.atan2(at.y - to.y, (to.x - at.x) * ASPECT) - push;
      off.push(Math.abs(Math.atan2(Math.sin(seen), Math.cos(seen))) * 180 / Math.PI);
    }
  }
  off.sort((a, b) => a - b);
  assert.ok(off.length > 2000 && off[Math.floor(off.length * 0.9)] < 15, `nine of ten within ${off[Math.floor(off.length * 0.9)]} degrees`);
});

test('he turns round while he goes on, and a cut of the camera does not turn him until the thumb points elsewhere', () => {
  const state = facing((s) => { s.player.pos = [6, 3]; s.player.yaw = Math.PI; }), { fingers, input } = wired(), other = { forward: [0, -1, 0] };
  const go = (camera, steps) => { for (let i = 0; i < steps; i++) press(state, input.read({ controls: 'tank', camera, player: state.player, yaw: state.player.yaw }, false)); };
  fingers.down(1, 200, 250);
  fingers.move(1, 200 + FULL, 250);
  go(CAMERA, 24);
  assert.ok(Math.abs(state.player.yaw) < 0.02 && state.player.pos[0] > 5.95, 'a half turn takes less than half a second, without a stop');
  go(other, 30);
  assert.ok(Math.abs(state.player.yaw) < 0.02, 'the picture has changed, his way has not');
  fingers.move(1, 200, 250 - FULL);
  go(other, 30);
  assert.ok(Math.abs(state.player.yaw + Math.PI / 2) < 0.02, 'now up is up in the new picture');
  state.player.pos = [6, 1.2];
  go(CAMERA, 200);
  assert.ok(Math.abs(state.player.yaw - Math.PI / 2) < 0.02, 'nor does he run against a wall for ever, because the picture has changed');
});

test('a tap on the crosshair turns him to the foe and hits, also while he is running', () => {
  for (const running of [false, true]) {
    const state = facing((s) => s.enemies.push({ id: 'foe', type: 'steeped_a', room: 'dining', pos: [6, 5], yaw: -Math.PI / 2, hp: 90, state: 'idle', anim: 'idle', animTime: 0, timer: 0, rest: 0, unseen: 0, poise: 0, stride: 0,
      think: 0, way: null, waking: false, risen: false, shoved: 0 }));
    const { fingers, touch, run } = wired();
    if (running) { fingers.down(9, 200, 250); fingers.move(9, 270, 250); run(state, 0.3); }
    touch(1, 'fire');
    const before = run(state, 0.05);
    fingers.up(1);
    const events = [...before, ...run(state, 1.7)], shots = names(events, 'shot');
    assert.equal(shots.length, 1);
    assert.equal(state.inventory[1].loaded, 7);
    if (!running) assert.equal(shots[0].hit, 'foe');
    if (running) assert.equal(state.player.anim, 'run', 'and runs on');
  }
});

test('the thumb that was walking does not change the aim, and pointing at another foe turns him there', () => {
  const state = facing((s) => { s.player.pos = [4, 3]; }), { fingers, touch, run } = wired();
  fingers.down(9, 200, 250);
  fingers.move(9, 200, 200);
  run(state, 1);
  touch(1, 'fire');
  run(state, 0.5);
  assert.deepEqual([state.player.aim, state.player.byHand], [0, false], 'pushing on does not aim over their heads');
  fingers.move(9, 260, 250);
  run(state, 1.2);
  assert.ok(Math.abs(state.player.yaw) < 0.2 && state.player.byHand, String(state.player.yaw));
});

test('a grip is shaken off with taps on use', () => {
  const state = facing(), { fingers, touch, run } = wired();
  state.enemies.push({ id: 'foe', type: 'steeped_a', room: 'dining', pos: [7.2, 1.2], yaw: Math.PI, hp: 90, state: 'chase', anim: 'shamble', animTime: 0, timer: 0, rest: 0, unseen: 0, poise: 0, stride: 0,
    think: 0, way: null, waking: false, risen: false, shoved: 0 });
  hold(state, 8, {}, (s) => s.player.heldBy);
  assert.ok(state.player.heldBy);
  let taps = 0;
  for (; state.player.heldBy && taps < 30; taps++) { touch(1, 'use'); run(state, 0.05); fingers.up(1); run(state, 0.05); }
  assert.ok(!state.player.heldBy && state.player.hp > 0 && taps <= 7, `${taps} taps`);
});

test('somebody grabs him while a finger is on the crosshair: taps on use free him, and no shot goes off', () => {
  const state = facing(), { fingers, touch, run } = wired();
  state.enemies.push({ id: 'foe', type: 'steeped_a', room: 'dining', pos: [7.2, 1.2], yaw: Math.PI, hp: 90, state: 'chase', anim: 'shamble', animTime: 0, timer: 0, rest: 0, unseen: 0, poise: 0, stride: 0,
    think: 0, way: null, waking: false, risen: false, shoved: 0 });
  touch(1, 'fire');
  for (let i = 0; i < 160 && !state.player.heldBy; i++) run(state, 0.05);
  assert.ok(state.player.heldBy);
  for (let i = 0; i < 12 && state.player.heldBy; i++) { touch(2, 'use'); run(state, 0.05); fingers.up(2); run(state, 0.05); }
  assert.ok(!state.player.heldBy);
  assert.equal(state.inventory[1].loaded, 8);
});

test('without a finger, keys and controller give exactly what they gave before', () => {
  const target = { closest: () => null }, event = (code) => ({ code, target, preventDefault() {}, metaKey: false, altKey: false });
  const state = facing(), view = { controls: 'tank', camera: CAMERA, yaw: state.player.yaw };
  const input = createInput(PADS), { input: touchable } = wired();
  assert.deepEqual(input.read(view, false), touchable.read({ ...view, player: state.player }, false));
  listeners.keydown(event('KeyW'));
  assert.deepEqual(touchable.read({ ...view, player: state.player }, false), { run: false, move: 1, turn: -0, aim: false, fire: false, use: false, reload: false, pet: false, ui: null });
  listeners.keyup(event('KeyW'));
});

test('a quick tap waits until he faces the one who comes, and then it hits; it does not wait for ever', () => {
  const { fingers, touch } = hands(), turns = (yaw) => ({ ...READY, target: 'foe', yaw });
  fingers.read(turns(0));
  touch(1, 'fire');
  fingers.up(1);
  for (const yaw of [0.1, 0.2, 0.3]) assert.equal(fingers.read(turns(yaw)).fire, false, 'he still turns');
  assert.equal(fingers.read(turns(0.3)).fire, true);
  touch(1, 'fire');
  fingers.up(1);
  let steps = 1;
  while (!fingers.read(turns(steps * 0.1)).fire) assert.ok(++steps < 70, 'a shot is never swallowed');
});
