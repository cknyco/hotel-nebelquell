/** The pictures of the rooms: one that does not come at once must not leave a door dark for good. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { get, LATER } from '../web/js/line.js';
import { createRoomLoader } from '../web/js/view/loader.js';
import { world } from './driver.js';

/** A graphics card that only counts textures, and a server on which the first requests for some files fail. */
function rig(t, failing, status = null) {
  const asked = {}, good = { ok: true, status: 200, headers: new Headers(), arrayBuffer: async () => new ArrayBuffer(8), async blob() { kept += 1; return new Blob(); } };
  let textures = 0, kept = 0;
  const gl = new Proxy({}, { get: (_, name) => (name === 'createTexture' ? () => ++textures : name === 'deleteTexture' ? () => { textures -= 1; } : /^[A-Z0-9_]+$/.test(name) ? 1 : () => {}) });
  globalThis.fetch = async (url) => {
    asked[url] = (asked[url] ?? 0) + 1;
    if (asked[url] <= (failing[url] ?? 0)) { if (!status) throw new TypeError('Failed to fetch'); return { ok: false, status }; }
    return good;
  };
  globalThis.createImageBitmap = async () => ({ close() {} });
  globalThis.OffscreenCanvas = class { getContext() { return { fillRect() {} }; } transferToImageBitmap() { return { close() {} }; } };
  t.mock.method(console, 'warn', () => {});
  t.after(() => { globalThis.fetch = async () => good; });       // whoever still asks gets an answer, and the process ends
  return { asked, loader: createRoomLoader(gl, world, { neighbours: true }), textures: () => textures, kept: () => kept };
}
const soon = (ms) => new Promise((done) => { setTimeout(done, ms); });

test('a picture of the next room that fails twice is asked for again, and the room can be entered', async (t) => {
  const { asked, loader } = rig(t, { 'assets/bg/dining_c1.webp': 2, 'assets/depth/corridor_c1.png': 1 });
  await loader.enter('lobby');
  await soon(50);
  assert.deepEqual([loader.has('lobby'), loader.has('dining'), loader.has('corridor')], [true, false, false]);
  await loader.enter('dining');
  assert.deepEqual([loader.has('dining'), asked['assets/bg/dining_c1.webp']], [true, 3]);
  await loader.enter('lobby');
  await soon(700);
  assert.ok(loader.has('corridor'));
  assert.equal(console.warn.mock.callCount(), 0, 'and no grey wall instead of a picture that exists');
});

test('nobody asks any more for the picture of a room that is far away again, and nothing of it stays in memory', async (t) => {
  const { asked, loader, textures } = rig(t, { 'assets/bg/dining_c1.webp': 3 });
  await loader.enter('lobby');
  await loader.enter('library');
  const before = asked['assets/bg/dining_c1.webp'] ?? 0;
  await soon(1000);
  assert.ok((asked['assets/bg/dining_c1.webp'] ?? 0) <= before + 1);
  assert.ok(!loader.has('dining') && textures() === 2 * ['library', 'gallery'].flatMap((id) => world.rooms[id].cameras).length + 2, `${textures()}: both rooms, and the second look of the library`);
});

test('a file that does not exist is given up: a grey wall in the new part, an error in the old one', async (t) => {
  const { loader } = rig(t, { 'assets/bg/corridor_c1.webp': 99, 'assets/bg/spring_c2.webp': 99 }, 404);
  await loader.enter('corridor');
  assert.ok(loader.has('corridor'));
  await assert.rejects(loader.enter('spring'), /404/);
});

test('whoever is no longer waited for does not take the place of others on the line', async (t) => {
  rig(t, {});
  let asked = 0;
  assert.equal(await get('assets/bg/nobody.webp', LATER, () => { asked += 1; return false; }), null);
  assert.equal(asked, 1);
  assert.equal((await get('assets/bg/lobby_c1.webp', LATER)).size, 8);
});

test('no picture goes through response.blob(): the browser would keep it for as long as the page lives, until none comes any more', async (t) => {
  const { loader, kept } = rig(t, {});
  for (const room of ['lobby', 'dining', 'lobby']) await loader.enter(room);
  await soon(50);
  assert.ok(loader.has('lobby') && loader.has('dining'));
  assert.equal(kept(), 0);
});
