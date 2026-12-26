/** The telephone in the porter's office: two and two is room 22, and nobody is told. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { arranged, press, types, world } from './driver.js';

const DT = types.STEP;
/** At the free side of the desk, where only the telephone is within reach; the first call has been taken. */
const atThePhone = (change = () => {}) => arranged((s) => {
  Object.assign(s, { room: 'office', camera: world.rooms.office.cameras[0].id, enemies: [] });
  Object.assign(s.flags, { call_1: true, 'done:office_call_1': true });
  s.player.pos = [1.6, 4.2];
  change(s);
});
/** Presses "use" at these seconds and lets the night go on; the names of what is heard, and what is said. */
function plays(state, at, seconds = 24) {
  const heard = [], said = [], left = [...at], from = state.time;
  for (let i = 0; i < seconds / DT; i++) {
    const use = left.length > 0 && state.time - from >= left[0];
    if (use) left.shift();
    for (const { type, name, text } of press(state, { use })) {
      if (type === 'sound' && /phone|olivia|safe_dial/.test(name)) heard.push(name);
      if (type === 'subtitle') said.push(text);
    }
  }
  return { heard, said };
}

test('two, two: it rings upstairs, somebody picks up, paws, a sigh, and Jhon knows who it was', () => {
  const state = atThePhone(), { heard, said } = plays(state, [0.5, 0.8, 2, 2.3]);
  assert.deepEqual(heard.slice(0, 8), ['safe_dial', 'safe_dial', 'safe_dial', 'safe_dial', 'phone_ring', 'phone_ring', 'phone_pickup', 'olivia_sigh']);
  assert.deepEqual([heard.filter((name) => name === 'step_olivia_wood').length, ...heard.slice(-2)], [8, 'olivia_sigh', 'phone_pickup']);
  assert.deepEqual(said, [world.dialogue.office_22.lines[0].text]);
  assert.equal(state.dial, undefined);
  assert.equal(plays(state, [0.5, 0.8, 2, 2.3]).said.length, 1, 'she picks up again');
});

test('any other number is only a few clicks', () => {
  for (const at of [[0.5], [0.5, 0.8], [0.5, 0.8, 1.1, 1.4], [0.5, 2, 3.5, 5], [0.5, 0.8, 5, 5.3]]) {
    const { heard, said } = plays(atThePhone(), at);
    assert.deepEqual([heard, said], [at.map(() => 'safe_dial'), []], String(at));
  }
});

test('whoever walks away hangs up, and beside another thing the button belongs to that thing', () => {
  const state = atThePhone();
  plays(state, [0.5, 0.8, 2, 2.3], 6);
  state.player.pos = [4, 2];
  assert.deepEqual(plays(state, []), { heard: [], said: [] });
  assert.equal(state.dial, undefined);
  const log = atThePhone((s) => { s.player.pos = [2.8, 3.7]; });
  press(log);
  assert.equal(log.prompt?.id, 'office_log');
  press(log, { use: true });
  assert.deepEqual([log.mode, log.dial], ['note', undefined]);
});

test('while Christoph rings, the button answers him', () => {
  const state = atThePhone((s) => { s.flags = {}; });
  press(state);
  assert.equal(state.prompt?.id, 'office_call_1');
  press(state, { use: true });
  assert.equal(state.dial, undefined);
});
