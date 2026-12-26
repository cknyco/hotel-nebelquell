/** What must not end a night: something that breaks in every frame, and a picture that the browser takes away and gives back. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import './dom.js';
import { createGuard } from '../web/js/guard.js';
import { createDarkness, GONE, WAITS } from '../web/js/ui/darkness.js';
import { h } from '../web/js/ui/dom.js';

test('what breaks in every frame is told once, and whatever comes after it goes on', () => {
  const told = [], guard = createGuard((fault) => told.push(fault));
  let frames = 0;
  for (let i = 0; i < 100; i++) {
    guard('picture', () => { throw new Error('no such lamp'); });
    guard('interface', () => { frames += 1; });
  }
  assert.equal(frames, 100);
  assert.deepEqual(told, ['picture: no such lamp']);
  guard('sound', () => { throw new Error('no such lamp'); });
  assert.equal(told.length, 2, 'another place is another fault');
  assert.equal(guard('rules', () => 7), 7);
});

/** The interface under a page, a canvas, and the keys that are pressed. */
function rig(rebuild) {
  const heard = {}, others = globalThis.addEventListener;
  globalThis.addEventListener = (type, listener) => { heard[type] = listener; };
  const canvas = h('canvas'), page = h('body', {}, h('div')), darkness = createDarkness(page.firstChild, canvas, rebuild), el = page.lastChild;
  globalThis.addEventListener = others;
  const press = (code, more) => { let used = false; heard.keydown({ code, ...more, preventDefault() { used = true; }, stopImmediatePropagation() {} }); return used; };
  return { darkness, el, press, lose() { let kept = false; canvas.listeners.webglcontextlost({ preventDefault() { kept = true; } }); return kept; }, back: () => canvas.listeners.webglcontextrestored() };
}

test('the picture is taken away: the night waits behind a sentence, no key reaches what nobody sees, and it goes on once the picture is made anew', async (t) => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  let made = 0;
  const { darkness, el, press, lose, back } = rig(async () => { made += 1; });
  assert.equal(darkness.covers(true), false);
  assert.equal(press('KeyE'), false);
  assert.equal(lose(), true, 'or the browser never gives it back');
  assert.equal(darkness.covers(false), false, 'title, introduction and credits do without the picture');
  assert.equal(darkness.covers(true), true);
  assert.equal(el.textContent, WAITS);
  assert.equal(press('KeyE'), true);
  assert.equal(press('KeyR', { metaKey: true }), false, 'he may load the page again');
  t.mock.timers.tick(15000);
  assert.equal(el.textContent, GONE);
  await back();
  assert.deepEqual([made, darkness.covers(true), press('KeyE')], [1, false, false]);
});

test('a picture that goes again while it is made anew is still gone, and one that cannot be made does not let the night run on in the dark', async (t) => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  t.mock.method(console, 'error', () => {});
  const ends = [], { darkness, lose, back } = rig(() => new Promise((done, fail) => ends.push({ done, fail })));
  lose();
  const first = back();
  lose();
  ends[0].done();
  await first;
  assert.equal(darkness.covers(true), true);
  const second = back();
  ends[1].fail(new Error('no file'));
  await second;
  assert.equal(darkness.covers(true), true);
  const third = back();
  ends[2].done();
  await third;
  assert.equal(darkness.covers(true), false);
});
