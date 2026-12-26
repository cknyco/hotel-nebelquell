/** Controllers: the browser's standard order, both Luna layouts, resting triggers, hats, learning, several pads and reconnecting. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createEar, createLessons } from '../web/js/gamepad-learn.js';
import { createGamepads, hatDirection, identify, STANDARD } from '../web/js/gamepad.js';
import { hint } from '../web/js/prompts.js';

const USB = 'Luna Controller (Vendor: 1949 Product: 0419)', BLUETOOTH = 'Luna Controller (Vendor: 0171 Product: 0419)';
const HAT = { up: -1, right: -3 / 7, down: 1 / 7, left: 5 / 7, none: 9 / 7 };

/** A simulated controller. rest: axis -> value it goes back to; before its first change an axis reads 0, as in Chromium. */
function simulated(id, { buttons = 12, axes = 10, mapping = '', index = 0, rest = {} } = {}) {
  const pad = { id, index, mapping, connected: true, axes: Array(axes).fill(0),
    buttons: Array.from({ length: buttons }, () => ({ value: 0, pressed: false })) };
  return { pad, rest,
    down(i, value = 1) { pad.buttons[i] = { value, pressed: value > 0.5 }; },
    up(i) { pad.buttons[i] = { value: 0, pressed: false }; },
    move(i, value) { pad.axes[i] = value; },
    letGo(i) { pad.axes[i] = rest[i] ?? 0; } };
}
function memory() {
  const kept = {};
  return { getItem: (key) => kept[key] ?? null, setItem: (key, value) => { kept[key] = value; } };
}
function plugged(sims, more = {}) {
  const slots = sims.map((sim) => sim.pad);
  return Object.assign(createGamepads({ list: () => slots, storage: memory(), ...more }), { slots });
}
const held = (pads) => Object.keys(pads.read().on).sort().join(' ');

/** Presses every listed button and says what the game sees. */
function check(sim, pads, order) {
  for (const [name, i] of Object.entries(order)) {
    sim.down(i);
    assert.equal(held(pads), name, `button ${i}`);
    sim.up(i);
  }
}
function checkHat(sim, pads, axis) {
  for (const way of ['up', 'right', 'down', 'left']) {
    sim.move(axis, HAT[way]);
    assert.equal(held(pads), way);
  }
  sim.move(axis, -5 / 7);
  assert.equal(held(pads), 'right up', 'a diagonal is both');
  sim.move(axis, HAT.none);
  assert.equal(held(pads), '');
}
function checkTrigger(sim, pads, axis, name) {
  sim.move(axis, -0.9);
  assert.ok(pads.read()[name] < 0.1);
  sim.move(axis, 1);
  assert.equal(pads.read()[name], 1);
  assert.equal(held(pads), name);
  sim.move(axis, -1);
  assert.equal(pads.read()[name], 0);
}

test('the id tells vendor and product in Chrome, Firefox and Safari', () => {
  for (const id of [USB, '1949-0419-Luna Controller', '1949-419-Luna Controller']) {
    assert.deepEqual(identify(id), { name: 'Luna Controller', model: '1949:0419' });
  }
  assert.equal(identify('Wireless Controller (STANDARD GAMEPAD Vendor: 054c Product: 09cc)').name, 'Wireless Controller');
  assert.deepEqual(identify(''), { name: 'Controller', model: null });
});

test('the standard order is used when the browser reports it, also for the Luna', () => {
  const sim = simulated(USB, { mapping: 'standard', buttons: 17, axes: 4 }), pads = plugged([sim]);
  check(sim, pads, { a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, lt: 6, rt: 7, view: 8, menu: 9, up: 12, down: 13, left: 14, right: 15 });
  sim.down(7, 0.5);
  assert.equal(pads.read().rt, 0.5);
  assert.equal(pads.current.kind, 'standard');
  assert.equal(pads.asks, false);
});

test('Luna by cable', () => {
  const sim = simulated(USB), pads = plugged([sim]);
  check(sim, pads, { a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, view: 6, menu: 7, ls: 10, rs: 11 });
  checkTrigger(sim, pads, 3, 'lt');
  checkTrigger(sim, pads, 4, 'rt');
  checkHat(sim, pads, 9);
  sim.move(1, -1);
  assert.deepEqual(pads.read().stick, { x: 0, y: -1 });
  sim.move(5, 1);
  assert.deepEqual(pads.read().look, { x: 0, y: 1 });
  assert.equal(pads.current.kind, 'luna');
});

test('Luna by Bluetooth, counted as in the SDL database', () => {
  const sim = simulated(BLUETOOTH, { axes: 7 }), pads = plugged([sim]);
  check(sim, pads, { a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, menu: 6, ls: 7, rs: 8, view: 11 });
  checkTrigger(sim, pads, 5, 'lt');
  checkTrigger(sim, pads, 4, 'rt');
  checkHat(sim, pads, 6);
  sim.move(3, 1);
  assert.deepEqual(pads.read().look, { x: 0, y: 1 });
});

test('Luna by Bluetooth, counted by HID usage as Chromium does on macOS', () => {
  const sim = simulated(BLUETOOTH, { buttons: 15 }), pads = plugged([sim]);
  check(sim, pads, { a: 0, b: 1, x: 3, y: 4, lb: 6, rb: 7, menu: 11, ls: 13, rs: 14, view: 5 });
  checkTrigger(sim, pads, 3, 'lt');
  checkTrigger(sim, pads, 4, 'rt');
  checkHat(sim, pads, 9);
});

test('Luna without trigger axes, as in Safari, has to be learned', () => {
  const pads = plugged([simulated(BLUETOOTH, { axes: 4 })]);
  pads.read();
  assert.equal(pads.current.kind, 'unknown');
  assert.equal(pads.asks, true);
});

test('triggers do not fire at rest, whether they rest at 0 or at -1', () => {
  const sim = simulated(USB), pads = plugged([sim]);
  assert.equal(held(pads), '', 'never touched: reads 0 but may rest at -1');
  sim.move(3, 0.5);
  assert.equal(pads.read().lt, 0.5, 'rests at 0');
  sim.move(3, -1);
  assert.equal(pads.read().lt, 0, 'now known to rest at -1');
  sim.move(3, 0);
  assert.equal(pads.read().lt, 0.5);
});

test('hat positions, and values that are none', () => {
  assert.deepEqual([-1, -5 / 7, -3 / 7, -1 / 7, 1 / 7, 3 / 7, 5 / 7, 1].map(hatDirection), [0, 1, 2, 3, 4, 5, 6, 7]);
  for (const value of [0, 9 / 7, -9 / 7, 23 / 7]) assert.equal(hatDirection(value), null);
});

test('dead zone: drift is nothing, a nearly straight push is straight, full tilt is 1', () => {
  const sim = simulated('Pad', { mapping: 'standard', buttons: 17, axes: 4 }), pads = plugged([sim]);
  const push = (x, y) => { sim.move(0, x); sim.move(1, y); return pads.read().stick; };
  assert.deepEqual(push(0.12, -0.12), { x: 0, y: 0 });
  assert.equal(push(0.12, -0.9).x, 0);
  const { x, y } = push(0.8, 0.8);
  assert.ok(Math.abs(Math.hypot(x, y) - 1) < 1e-9 && x > 0.7);
});

test('of several controllers the one used last wins', () => {
  const one = simulated(USB), two = simulated('Other', { index: 1, mapping: 'standard', buttons: 17, axes: 4 });
  const pads = plugged([one, two]);
  pads.read();
  assert.equal(pads.current.id, USB);
  two.down(0);
  assert.equal(held(pads), 'a');
  assert.equal(pads.current.id, 'Other');
  two.up(0);
  one.move(1, -1);
  assert.equal(held(pads), 'stick_up');
});

test('disconnecting is reported once, reconnecting brings the layout back', () => {
  let lost = 0;
  const sim = simulated('Pad', { mapping: 'standard', buttons: 17, axes: 4 }), pads = plugged([sim], { onLost: () => { lost += 1; } });
  sim.down(7);
  assert.equal(held(pads), 'rt');
  pads.slots[0] = null;
  assert.equal(held(pads), '', 'nothing stays pressed');
  pads.read();
  assert.equal(lost, 1);
  assert.equal(pads.current, null);
  sim.up(7);
  sim.pad.index = 2;
  pads.slots[2] = sim.pad;
  assert.equal(held(pads), '');
  assert.equal(pads.current.kind, 'standard');
  assert.equal(lost, 1);
});

/** Teaches a simulated controller. Each act is a list of [what, index, value] that is held for a while and then let go. */
function teach(sim, acts, printed = null) {
  const ear = createEar(), lessons = createLessons(printed), results = [];
  const frames = (count) => {
    for (let i = 0; i < count; i++) {
      const heard = ear(sim.pad, 1 / 60);
      if (heard) results.push(lessons.answer(heard, sim.pad.axes.length > 1));
    }
  };
  frames(15);
  for (const act of acts) {
    if (act === 'skip') { lessons.skip(); continue; }
    if (act === 'back') { lessons.back(); continue; }
    for (const [what, i, value] of act) {
      if (what === 'button') { sim.down(i); frames(6); continue; }
      const from = sim.pad.axes[i] || (sim.rest[i] ?? 0);
      if (Math.abs(from) > 1) { sim.move(i, value); frames(6); continue; }     // a hat jumps
      for (let step = 1; step <= 5; step++) { sim.move(i, from + ((value - from) * step) / 5); frames(1); }
      frames(40);                                                             // held still, that is not letting go
    }
    for (const [what, i] of act) if (what === 'button') sim.up(i); else sim.letGo(i);
    frames(20);
  }
  return { lessons, results };
}
const button = (i) => [['button', i]], axis = (i, value) => [['axis', i, value]];
/** Unlike anything known: left stick on 2/3 upside down, triggers resting at -1 and at 0, hat on 6, buttons shuffled. */
const ODD = { buttons: 14, axes: 8, rest: { 4: -1, 6: 9 / 7 } };
const ODD_ACTS = [axis(3, 1), axis(2, 1), axis(4, 1), axis(5, 1), button(8), button(3), button(9), button(1), button(12), button(13), axis(6, -1)];

test('learning an unknown controller, saving it, and finding it again', () => {
  const sim = simulated('Odd Pad', ODD), storage = memory(), pads = plugged([sim], { storage });
  pads.read();
  assert.equal(pads.asks, true);
  const { lessons, results } = teach(sim, ODD_ACTS);
  assert.deepEqual(results, ODD_ACTS.map(() => 'learned'));
  assert.equal(lessons.now, null);
  pads.learn(lessons.layout);
  assert.equal(pads.asks, false);

  const later = plugged([sim], { storage });
  check(sim, later, { a: 8, b: 3, x: 9, y: 1, view: 12, menu: 13 });
  checkTrigger(sim, later, 4, 'lt');
  sim.move(5, 0.8);
  assert.equal(held(later), 'rt');
  sim.move(5, 0);
  checkHat(sim, later, 6);
  sim.move(3, 1);
  assert.deepEqual(later.read().stick, { x: 0, y: -1 });
  sim.move(3, -1);
  assert.deepEqual(later.read().stick, { x: 0, y: 1 });
  sim.move(3, 0);
  sim.move(2, -1);
  assert.deepEqual(later.read().stick, { x: -1, y: 0 });
  assert.equal(later.current.kind, 'learned');
  later.forget();
  assert.equal(later.current.kind, 'unknown');
  assert.equal(later.asks, true);
});

test('learning over a Luna guess: swapped triggers are put right, skipped questions keep the guess', () => {
  const sim = simulated(BLUETOOTH, { buttons: 15, rest: { 3: -1, 4: -1, 9: 9 / 7 } }), pads = plugged([sim]);
  pads.read();
  const { lessons } = teach(sim, [axis(1, -1), axis(0, 1), axis(4, 1), axis(3, 1), 'skip', 'skip', 'skip', 'skip', 'skip', 'skip', 'skip'], pads.current.printed);
  pads.learn(lessons.layout);
  sim.move(4, 1);
  assert.equal(held(pads), 'lt');
  sim.move(4, -1);
  check(sim, pads, { a: 0, b: 1, x: 3, y: 4, lb: 6, menu: 11 });
  checkHat(sim, pads, 9);
  assert.equal(hint('aim', pads.current), 'Right trigger', 'the name of the place, not of the job');
});

test('wrong answers are refused with a reason, and one back asks again', () => {
  const sim = simulated('Odd Pad', ODD);
  const { lessons, results } = teach(sim, [button(0), axis(4, 1), axis(3, 1), axis(2, 1), axis(6, -1), axis(4, 1), axis(4, 1), 'back', axis(5, 1)]);
  assert.deepEqual(results, ['button', 'trigger', 'learned', 'learned', 'dpad', 'learned', { taken: 'aim' }, 'learned']);
  assert.deepEqual(lessons.now, { id: 'fire', control: 'rt' });
  assert.equal(lessons.given.lt.axis, 5);
});

test('a trigger that moves a button and an axis is learned as the button; a d-pad of four buttons is asked way by way', () => {
  const sim = simulated('Pad', { buttons: 16, axes: 4 });
  const { lessons, results } = teach(sim, [axis(1, -1), axis(0, 1), [['button', 6], ['axis', 3, 1]], ...Array(7).fill('skip'),
    button(12), button(15), button(13), button(14)]);
  assert.ok(results.every((result) => result === 'learned'));
  assert.deepEqual(lessons.given.lt, { button: 6 });
  assert.deepEqual([lessons.given.up, lessons.given.right, lessons.given.down, lessons.given.left].map((s) => s.button), [12, 15, 13, 14]);
  assert.equal(lessons.now, null);
});

test('button presses are heard although resting triggers wake up at the same moment', () => {
  const sim = simulated('Pad', { axes: 6 }), ear = createEar();
  const frames = (count) => Array.from({ length: count }, () => ear(sim.pad, 1 / 60)).find(Boolean) ?? null;
  frames(15);
  sim.down(2);
  sim.move(3, -1);
  sim.move(4, -1);
  frames(6);
  sim.up(2);
  assert.deepEqual(frames(20), { button: 2, axis: null });
});

test('hints name the key or the button', () => {
  assert.equal(hint('use'), 'E');
  assert.equal(hint('use', { layout: STANDARD, printed: STANDARD }), 'A');
  assert.equal(hint('fire', { layout: STANDARD, printed: STANDARD }), 'Right trigger');
  assert.equal(hint('use', { layout: { a: { button: 3 } }, printed: STANDARD }), 'Y');
  assert.equal(hint('use', { layout: { a: { button: 3 } }, printed: null }), 'Button 4');
  assert.equal(hint('tab', { layout: {}, printed: null }), '');
});
