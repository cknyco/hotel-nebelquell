/** The two great moments: the Midnight Clock with its guests, and the way home, which keeps the times of its sound. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import './dom.js';
import { world } from './driver.js';
import { dial, far, GUESTS, near } from '../web/js/ui/ballroom.js';
import { BRAKE, END, height, light, mile, pace, STOP, sun, way, X } from '../web/js/ui/journey.js';
import { mask } from '../web/js/ui/masks.js';
import { createCredits } from '../web/js/ui/title.js';
import { bodies, christoph, jhon, olivia } from '../web/js/ui/trainfolk.js';

const persons = world.case.columns[0].options;

function whole(name, markup) {
  const open = [];
  assert.doesNotMatch(markup, /NaN|undefined|null/, name);
  for (const [, end, tag, closed] of markup.matchAll(/<(\/?)([a-zA-Z]+)[^>]*?(\/?)>/g)) {
    if (end) assert.equal(open.pop(), tag, name);
    else if (!closed) open.push(tag);
  }
  assert.deepEqual(open, [], name);
}

test('forty-one guests and one more stand in the ballroom, and each of the six among them once', () => {
  const room = far() + near(persons, false);
  assert.equal(GUESTS, 42);
  assert.equal([...room.matchAll(/class="guest"/g)].length, 42);
  assert.deepEqual([...room.matchAll(/data-who="(\w+)"/g)].map(([, id]) => id).sort(), persons.map(({ id }) => id).sort());
  assert.equal(new Set([...room.matchAll(/data-i="(\d+)"/g)].map(([, i]) => i)).size, 42, 'each has a number of its own, so that none is forgotten when they lie down');
});

test('the drawings of the clock and of the way home are whole', () => {
  for (const together of [false, true]) whole('the near guests', near(persons, together));
  whole('the room', far());
  whole('the dial', dial());
  for (const { mask: kind, color } of persons) whole(kind, mask(kind, color));
  whole('the mask of the fright', mask('grim'));
  for (const [name, markup] of Object.entries({ bodies: bodies(), awake: christoph(), blink: christoph(true), jhon: jhon(), body: olivia.body(), head: olivia.head(), tail: olivia.tail() })) whole(name, markup);
});

test('the train brakes and stands exactly when one hears it, at the sign', () => {
  const [, ride, brakes, stands] = /^RIDE, BRAKES, STANDS = ([\d.]+), ([\d.]+), ([\d.]+)/m.exec(readFileSync(new URL('../src/way_home.py', import.meta.url), 'utf8')).map(Number);
  assert.deepEqual([BRAKE, STOP], [brakes, stands]);
  assert.ok(END >= ride && END < ride + 2);
  assert.ok(Math.abs(way(STOP) - X.end) < 1 && way(END) === way(STOP));
  assert.deepEqual([pace(0), pace(BRAKE), pace(STOP)], [1, 1, 0]);
  for (let t = 0.1; t < END; t += 0.1) {
    assert.ok(way(t) >= way(t - 0.1), 'never backwards');
    const m = mile(t), { sky, on, room, glass } = light(m), all = [...sky.flat(), ...on, ...room, glass, height(m), ...Object.values(sun(m))];
    assert.ok(all.every(Number.isFinite), `at ${t.toFixed(1)} s`);
  }
});

test('after the ending midnight the credits lead on to the train by themselves; from the title they stay on their last line', () => {
  const { getComputedStyle } = globalThis;
  globalThis.getComputedStyle = () => ({ width: '520px' });
  for (const homeward of [true, false]) {
    let closed = 0;
    const credits = createCredits({ settings: { reducedEffects: false }, homeward: () => homeward, close: () => { closed += 1; } });
    Object.assign(credits.el.firstChild, { scrollHeight: 900, clientHeight: 400, scrollTop: 0 });
    credits.open();
    assert.equal(credits.el.all(({ tag }) => tag === 'button').length, 1, 'one sign');
    let seconds = 0;
    for (; seconds < 200 && !closed; seconds += 0.1) credits.poll(0.1);
    assert.equal(closed, homeward ? 1 : 0);
    if (homeward) assert.ok(seconds > 4 + 500 / 11 + 10, `the last line can be read: ${seconds}`);
  }
  globalThis.getComputedStyle = getComputedStyle;
});
