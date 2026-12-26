/** The goal at the top left makes way for Jhon where a camera shows him behind it. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createBehind } from '../web/js/ui/behind.js';
import { world } from './driver.js';

const at = (left, top, width, height) => ({ x: left, y: top, left, top, width, height, right: left + width, bottom: top + height });
const goal = { getBoundingClientRect: () => at(40, 30, 540, 124) };      // three lines in a window of 1280 x 800

/** The picture is 1280 x 720 there, with a black bar above and below. The page goes back to what it was: the tests may share a process. */
function inPage(look) {
  const { document } = globalThis;
  globalThis.document = { getElementById: () => ({ getBoundingClientRect: () => at(0, 40, 1280, 720) }) };
  try { return look(); } finally { globalThis.document = document; }
}
const behind = (room, camera, pos) => inPage(() => createBehind(world)(goal, { room, camera, player: { pos } }));

test('he is behind the goal at the back of a room, and not in front of the camera', () => {
  for (const [room, camera, back, front] of [['office', 'c1', [1.2, 4.2], [4.2, 1.6]], ['library', 'c1', [1, 5], [6, 3]], ['boiler', 'c1', [1.6, 7.6], [2.5, 3]]]) {
    assert.equal(behind(room, camera, back), true, `${room} ${back}`);
    assert.equal(behind(room, camera, front), false, `${room} ${front}`);
  }
});

test('the camera of the state counts, also after a cut', () => {
  const player = { pos: [1.2, 4.2] };
  assert.deepEqual(inPage(() => {
    const look = createBehind(world);
    return ['c1', 'c2', 'c1'].map((camera) => look(goal, { room: 'office', camera, player }));
  }), [true, false, true]);
});
