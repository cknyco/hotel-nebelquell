/**
 * The Midnight Clock, the pictures from near by and the sketchbook, with fingers only: node tests/telephone/clock.mjs "iPhone 14 landscape" de [folder for pictures]
 * Turns a ring, takes the names over from the notebook, stands before the whole clock; opens the painting and the book in room 22 and closes them with a tap.
 */
import assert from 'node:assert/strict';
import { openGame } from './kit.mjs';

const [device = 'iPhone 14 landscape', language = 'en', folder] = process.argv.slice(2), { page, errors, close } = await openGame(device, language);
const shot = async (name) => { await page.waitForTimeout(1200); if (folder) await page.screenshot({ path: `${folder}/${name}.png` }); };
const tap = async (where) => { const { x, y, width, height } = await page.locator(where).first().boundingBox(); assert.ok(width >= 43.5 && height >= 43.5, where); await page.touchscreen.tap(x + width / 2, y + height / 2); };
await page.touchscreen.tap(300, 20);
await page.evaluate(async () => {
  const game = window.__game, { world } = game, [{ createGame }, { newCase }] = await Promise.all([import('/js/sim/game.js'), import('/js/sim/evidence.js')]), state = createGame(world, 5, 'normal');
  Object.assign(game.renderer, { draw() {}, enter() {}, async preload() {}, ready: () => true });       // only the interface is wanted, and quickly
  Object.assign(state, { room: 'ballroom', camera: 'c1', visited: ['lobby', 'corridor', 'ballroom'], notes: Object.keys(world.notes), case: newCase(world, 5) });
  state.player.pos = [6, 5];
  state.case.found = Object.keys(state.case.spots);
  await game.start(state);
  Object.assign(game.state, { dialogue: null, mode: 'accuse' });
});
await page.waitForTimeout(600);
await page.touchscreen.tap(330, 170);                    // he has come in: no waiting
await page.waitForTimeout(1500);
await tap('.ring-turn.after');
await shot('ring');
const ring = () => page.evaluate(() => window.__game.state.case.rings.who);
assert.ok(await ring(), 'a tap beside the ring turns it');
await tap('.clock-key[data-key=notebook]');
await shot('book');
await tap('.clock-key[data-key=notebook]');
for (let i = 0; i < 8 && await page.evaluate(() => document.querySelector('.accuse').dataset.scene) !== 'whole'; i++) {
  await page.waitForTimeout(600);
  await tap('.clock-key.main');
  await page.waitForTimeout(900);
}
await shot('whole');
assert.equal(await page.evaluate(() => document.querySelector('.accuse').dataset.scene), 'whole', 'all three names taken over');
await tap('.clock-key[data-key=back]');

for (const picture of ['painting', 'book']) {
  await page.evaluate(() => Object.assign(window.__game.state, { mode: 'play', room: 'room22', camera: 'c1' }));
  await page.waitForTimeout(400);
  await page.evaluate(async (id) => {                    // to a free spot from which it is the thing within reach
    const { world } = window.__game, { settle } = await import('/js/sim/geometry.js'), room = world.rooms.room22, { pos } = room.interact.find((one) => one.id === id);
    for (let i = 0; i < 96; i++) {
      const away = 0.45 + (i % 6) * 0.14, free = settle(room, [pos[0] + away * Math.cos(i * 0.39), pos[1] + away * Math.sin(i * 0.39)], 0.35), { state } = window.__game;
      if (!free) continue;
      Object.assign(state.player, { pos: free, yaw: Math.atan2(pos[1] - free[1], pos[0] - free[0]) });
      await new Promise((done) => setTimeout(done, 60));
      if (state.prompt?.id === id) return;
    }
  }, `room22_${picture}`);
  const hand = await page.evaluate(() => { const { x, y, width } = document.querySelector('.finger-key[data-name="use"]').getBoundingClientRect(); return [x + width / 2, y + width / 2]; });
  await page.touchscreen.tap(...hand);
  await page.waitForTimeout(700);
  const open = await page.locator('.closeup:not([hidden])').count();
  console.log(`${picture}: ${open ? 'opens' : 'NOT OPEN'}, ${await page.locator('.closeup p').textContent()}`);
  if (!open) { process.exitCode = 1; continue; }
  await shot(picture);
  await page.touchscreen.tap(400, 150);
  await page.waitForTimeout(500);
  assert.equal(await page.locator('.closeup:not([hidden])').count(), 0, `${picture}: a tap closes it`);
}
console.log(`${device}, ${language}: ${errors.length} errors ${errors}`);
await close();
