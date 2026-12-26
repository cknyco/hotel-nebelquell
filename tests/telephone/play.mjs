/**
 * Plays with fingers only from the title through the introduction into the office, takes the pistol, saves, and wins the first fight:
 *   node tests/telephone/play.mjs "Pixel 7 landscape" en [folder for pictures]
 * Every wish goes in as a touch of the browser. The script looks into the game only as a player looks at the picture: where Jhon is, and what stands at the prompt.
 */
import { openGame } from './kit.mjs';
import { createThumbs } from './thumbs.mjs';

const EVERY = process.env.CHROME ? 2 : 24;      // this many pictures are left out for one that is drawn: a machine without a graphics card is too slow for all
const [device = 'iPhone 14 landscape', language = 'en', folder] = process.argv.slice(2), { page, hand, errors, close } = await openGame(device, language);
const { width, height } = page.viewportSize(), from = Date.now(), { look, wait, screen, tap, control, clear, use, walk } = createThumbs({ page, hand });
const say = (text) => console.log(`${String(Math.round((Date.now() - from) / 1000)).padStart(4)} s  ${text}`);
const until = (test, ms = 40000) => page.waitForFunction(test, null, { timeout: ms }), arrived = (room) => until(`__game.state?.room === '${room}' && __game.state.mode === 'play'`);

await look((every) => {
  const { renderer } = window.__game, { draw } = renderer;
  let n = 0;
  renderer.draw = (...all) => { if (window.__every || n++ % every === 0) draw(...all); };
  window.__others = 0;
  addEventListener('keydown', () => { window.__others++; }, true);
  addEventListener('pointerdown', ({ pointerType }) => { if (pointerType === 'mouse') window.__others++; }, true);
}, EVERY);

async function picture(name) {
  if (!folder) return;
  await look(() => { window.__every = true; window.__game.renderer.resize(1280, 720); });      // as on a telephone that keeps up, see quality.js
  await wait(900);
  await page.screenshot({ path: `${folder}/${name}.png` });
  await look(() => { window.__every = false; });
}
async function fight() {
  let shots = 0, low = 0, grips = 0;
  for (let i = 0; i < 90; i++) {
    const now = await look(() => {
      const { player, enemies, inventory, room, mode } = window.__game.state, here = enemies.filter((e) => e.room === room && !['dormant', 'dead'].includes(e.state));
      return { held: Boolean(player.heldBy), over: mode !== 'play' || !here.length, lies: here.length > 0 && here.every(({ state }) => ['down', 'fall'].includes(state)), loaded: inventory.find((slot) => slot?.type === 'pistol').loaded };
    });
    if (now.over) break;
    if (now.held) {
      if (!grips++) await picture('held');
      while (await look(() => Boolean(window.__game.state.player.heldBy))) { await hand.tap(...await hand.at('use'), 30); await wait(40); }
    } else if (!now.loaded) {
      await control('fire');            // empty: the crosshair loads
      await wait(1800);
    } else {
      const [x, y] = await hand.at('fire');
      await hand.down(2, x, y);
      await wait(120);
      if (now.lies) await hand.move(2, x, y + 34); else if (shots % 3 === 1) await hand.move(2, x, y - 34);
      await wait(280);
      if (shots === 1) await picture('aim');
      await hand.up(2);
      shots++;
      low += now.lies;
      await wait(450);
    }
  }
  const { dead, hp } = await look(() => ({ dead: window.__game.state.enemies.filter((e) => e.room === 'dining' && e.state === 'dead').length, hp: window.__game.state.player.hp }));
  if (!dead) throw new Error('nobody lies still');
  say(`the first fight is won: ${shots} shots, ${low} of them at the legs, ${grips} grips shaken off, health ${hp}`);
}

try {
  await picture('title');
  await tap('.title-menu .sign');
  await tap('.night-choices .sign', 1);
  await wait(1500);
  await picture('intro');
  for (let i = 0; i < 5; i++) { await hand.tap(width / 2, height * 0.3); await wait(150); await tap('.intro-key', 1); }
  await wait(3200);
  await hand.tap(width / 2, height * 0.3);
  await wait(200);
  if (await screen() === 'intro') await tap('.intro-key', 1);
  await until("document.getElementById('ui').dataset.screen === 'dialogue'");       // the interface follows the rules one picture later
  await picture('talk');
  await clear();
  await arrived('lobby');
  say('through the introduction, in the lobby');
  await wait(700);
  await picture('lobby');
  await walk([0.6, 5.5], 'lobby_office', true);
  await use();
  await arrived('office');
  say('in the office');
  await walk([3.6, 3.7], 'office_pistol');
  await picture('office');
  while (!await look(() => window.__game.state.taken.office_pistol)) await use();
  await walk([4.4, 1.2], 'office_ammo');
  await use();
  await wait(600);
  await control('pockets');
  await tap('.rail .hook', await look(() => window.__game.state.inventory.findIndex((slot) => slot?.type === 'pistol')));
  await picture('pockets');
  if (await look(() => window.__game.state.player.weapon) !== 'pistol') await tap('.card-actions .ink-button');
  await tap('[data-key=shut]');
  say(`in his hand: ${await look(() => window.__game.state.player.weapon)}`);
  await walk([0.9, 2.8], 'office_radio');
  await use();
  await tap('.saves .log-row');
  await tap('.log [data-key=close]');
  say(`saved at the radio: ${await look(() => Boolean(localStorage.getItem('nebelquell.save.0')))}`);
  await walk([5, 2.5], 'office_lobby');
  await use();
  await arrived('lobby');
  await walk([12.4, 4.5], 'lobby_dining', true);
  await use();
  await arrived('dining');
  say('in the dining hall');
  await walk([4.2, 4.6]);
  await fight();
  await picture('after');
  await control('pause');
  await picture('pause');
  await tap('.pause-menu .sign');
  const others = await look(() => window.__others), shown = () => look(() => !document.querySelector('.fingers').hidden), seen = [await shown()];
  await page.keyboard.press('KeyW');
  await wait(200);
  seen.push(await shown());
  await hand.tap(width * 0.3, height * 0.6);
  await wait(200);
  seen.push(await shown());
  say(`controls on the glass ${seen[0]}, after a key ${seen[1]}, after a finger ${seen[2]}; keys and clicks of a mouse until then: ${others}`);
  if (String(seen) !== 'true,false,true' || others) process.exitCode = 1;
} catch (error) {
  say(`stopped on the screen "${await screen()}": ${error.message}`);
  if (folder) await page.screenshot({ path: `${folder}/stopped.png` });
  process.exitCode = 1;
}
console.log(`${device}, ${language}: ${errors.length} errors ${errors}`);
await close();
