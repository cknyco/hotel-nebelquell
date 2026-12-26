/** Music and room beds: one of each at a time, whatever comes late, not at all, or in another order. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { createAudio } from '../web/js/audio.js';

const ASSETS = new URL('../web/assets/audio/', import.meta.url), BASE = 'assets/audio/';
const turns = async (n = 40) => { for (let i = 0; i < n; i++) await null; };

/** A sound card that keeps a list of what runs. failing: how often a file cannot be had; slow: files that wait until go(file). */
async function rig(t, failing = {}, slow = []) {
  const running = new Set(), waiting = {}, asked = {}, others = {};
  class Node { constructor(context, options = {}) { Object.assign(this, { context, options }); for (const name of ['gain', 'pan', 'frequency']) this[name] = { value: options[name] ?? 1, setTargetAtTime(value) { this.value = value; }, cancelScheduledValues() {} }; } connect(to) { return to; } }
  const fakes = { GainNode: Node, DynamicsCompressorNode: Node, StereoPannerNode: Node, BiquadFilterNode: Node,
    AudioBufferSourceNode: class extends Node { start() { running.add(this); } stop() { running.delete(this); } },
    AudioContext: class { constructor() { Object.assign(this, { currentTime: 0, state: 'running' }); } async decodeAudioData(file) { return file; } resume() {} suspend() {} },
    fetch: async (url) => {
      const file = String(url).slice(BASE.length), bytes = async () => file;
      if (file.endsWith('.json')) return { ok: true, json: async () => JSON.parse(readFileSync(new URL(file, ASSETS), 'utf8')) };
      asked[file] = (asked[file] ?? 0) + 1;
      if (asked[file] <= (failing[file] ?? 0)) throw new TypeError('Failed to fetch');
      if (slow.includes(file)) await new Promise((done) => { waiting[file] = done; });
      return { ok: true, headers: new Headers(), arrayBuffer: bytes, blob: async () => ({ arrayBuffer: bytes }) };
    },
    Blob: class { constructor([part]) { this.arrayBuffer = async () => part; } } };
  for (const [name, fake] of Object.entries(fakes)) { others[name] = globalThis[name]; globalThis[name] = fake; }
  t.after(async () => {                          // whoever still asks gets an answer: the order on the line (line.js) is shared with the tests that come after
    globalThis.fetch = async (url) => ({ ok: true, headers: new Headers(), arrayBuffer: async () => url });
    for (const done of Object.values(waiting)) done();
    for (let i = 0; i < 6; i++) { t.mock.timers.tick(5000); await turns(100); }
    Object.assign(globalThis, others, { fetch: globalThis.fetch });
  });
  t.mock.timers.enable({ apis: ['setTimeout'] });
  const audio = await createAudio({ master: 1, music: 1, effects: 1, ambience: 1 });
  await turns(400);
  return { audio, asked, loops: () => [...running].map(({ options }) => options.buffer).filter((file) => /^(mus|amb)_/.test(file)).sort(), go: async (file) => { waiting[file](); await turns(); }, later: async () => { for (let i = 0; i < 6; i++) { t.mock.timers.tick(1000); await turns(); } } };
}

test('a music that cannot be had once is asked for again, and nothing plays twice', async (t) => {
  const { audio, loops, later } = await rig(t, { 'mus_safe.m4a': 2 });
  audio.music('mus_hall');
  await turns();
  audio.music('mus_safe');
  await turns();
  assert.deepEqual(loops(), ['mus_hall.m4a'], 'the old one goes on until the new one is there');
  await later();
  assert.deepEqual(loops(), ['mus_safe.m4a']);
  for (const track of ['mus_hall', 'mus_safe', 'mus_hall']) { audio.music(track); await turns(); }
  assert.deepEqual(loops(), ['mus_hall.m4a']);
});

test('back through the door before the music has come: the old one does not go on beside the new one', async (t) => {
  const { audio, loops, later } = await rig(t, { 'mus_safe.m4a': 4 });
  for (const track of ['mus_hall', 'mus_safe', 'mus_hall', 'mus_safe', 'mus_dread']) { audio.music(track); await turns(); }
  assert.deepEqual(loops(), ['mus_dread.m4a'], 'at once, not only when the one in between has come or failed');
  await later();
  assert.deepEqual(loops(), ['mus_dread.m4a']);
});

test('silence is asked for while a music is still on its way: the one before it ends', async (t) => {
  const { audio, loops, go } = await rig(t, {}, ['mus_safe.m4a']);
  for (const track of ['mus_hall', 'mus_safe', null]) { audio.music(track); await turns(); }
  assert.deepEqual(loops(), []);
  await go('mus_safe.m4a');
  assert.deepEqual(loops(), []);
});

test('a slow music that is no longer wanted when it comes stays silent', async (t) => {
  const { audio, loops, go } = await rig(t, {}, ['mus_dread.m4a']);
  audio.music('mus_hall');
  await turns();
  audio.music('mus_dread');
  audio.music('mus_safe');
  await turns();
  await go('mus_dread.m4a');
  assert.deepEqual(loops(), ['mus_safe.m4a']);
});

test('a sound that did not come is there the next time', async (t) => {
  const { audio, asked, later } = await rig(t, { 'item_pickup.m4a': 1 });
  const heard = audio.play('item_pickup');
  await later();
  await heard;
  assert.equal(asked['item_pickup.m4a'], 2);
});
