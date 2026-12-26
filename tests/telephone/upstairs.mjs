/**
 * Plays the new things of chapter two with fingers only: the painting, the book and the small radio in room 22, loading a weapon that is not empty, the
 * sketchbook, the Midnight Clock with a wrong and a right answer, and the way home from the last ending to the title:
 *   node tests/telephone/upstairs.mjs "iPhone 14 landscape" es [folder for pictures]
 * Where the night stands is set by the script, what happens then is done by touches. Without the internet: see SONG in kit.mjs.
 */
import { openGame } from './kit.mjs';
import { begin } from './scenes.mjs';
import { createThumbs } from './thumbs.mjs';

const [device = 'iPhone 14 landscape', language = 'en', folder] = process.argv.slice(2), { page, hand, errors, close } = await openGame(device, language);
const { width, height } = page.viewportSize(), { look, wait, screen, tap, control, walk } = createThumbs({ page, hand }), from = Date.now();
const say = (text) => console.log(`${String(Math.round((Date.now() - from) / 1000)).padStart(4)} s  ${text}`), until = (test, ms = 20000) => page.waitForFunction(test, null, { timeout: ms });
const picture = async (name) => { if (folder) await page.screenshot({ path: `${folder}/${name}.png` }); };
const must = (right, text) => { if (!right) throw new Error(text); };

const night = (room, change = '') => look(begin, [room, change]);
const spot = (room, id) => look(([where, what]) => window.__game.world.rooms[where].interact.find((one) => one.id === what).pos.slice(0, 2), [room, id]);
const where = () => look(() => window.__game.state.player.pos.join()), ring = (column) => look((id) => window.__game.state.case.rings[id], column);

try {
  await page.touchscreen.tap(width / 2, 8);

  // ---- room 22
  await night('room22');
  for (const id of ['painting', 'book']) {
    await walk(await spot('room22', `room22_${id}`), `room22_${id}`);
    await control('use');
    await until("!document.querySelector('.closeup').hidden");
    await wait(900);
    await picture(`near_${id}`);
    const stood = await where();
    await hand.tap(width * 0.3, height * 0.6);
    await wait(400);
    must(await look(() => document.querySelector('.closeup').hidden && window.__game.state.mode === 'play'), `${id}: a tap does not put it away`);
    must(await where() === stood, `${id}: the tap that closes it moves Jhon`);
  }
  say('looked at the painting and at the book from near by');

  await walk(await spot('room22', 'room22_radio'), 'room22_radio');
  await control('use');
  await until("document.getElementById('ui').dataset.screen === 'save'");
  await picture('listen');
  await tap('.log [data-key=listen]');
  await until("document.querySelector('.song.asks')");
  await wait(300);
  await picture('song_asks');
  await tap('.song');
  await until("!document.querySelector('.song').classList.contains('asks')");
  await wait(500);
  await picture('song');
  await wait(8000);
  const strip = await look(() => document.querySelector('.song').getBoundingClientRect().width);
  await picture('song_later');
  say(`their song: asked for a finger, heard after the touch, its strip is ${Math.round(strip)} pixels wide now`);

  // ---- a weapon that is not empty
  const sign = () => look(() => !document.querySelector('.finger-key[data-name=reload]').hidden), loaded = () => look(() => window.__game.state.inventory[1].loaded);
  must(await sign(), 'no sign for loading, with 3 of 8 rounds in the pistol');
  await picture('reload');
  await control('reload');
  await until('__game.state.inventory[1].loaded === 8');
  await wait(200);
  must(!await sign(), 'the sign stays although nothing can be loaded');
  await night('dining', `s.inventory[1].loaded = 3; s.enemies.push({ id: 'foe', type: 'steeped_a', room: 'dining', pos: [s.player.pos[0] + 2.5, s.player.pos[1]], yaw: 3, hp: 90, state: 'chase', anim: 'shamble', animTime: 0, timer: 0, rest: 0, unseen: 0, poise: 0, stride: 0, think: 0, way: null, waking: false, risen: false, shoved: 0 });`);
  await wait(250);
  must(!await sign(), 'the sign for loading is there although somebody comes for him');
  await picture('reload_foe');
  say(`loaded a pistol that was not empty: ${await loaded()} rounds at first, 8 afterwards; no sign with a foe near him`);

  // ---- the sketchbook
  await night('corridor', 'found(7);');
  await control('notebook');
  await until("document.getElementById('ui').dataset.screen === 'inventory'");
  await wait(500);
  await tap('.nb-page .sk-place:not(.empty)');
  await wait(3200);
  must(await look(() => Boolean(document.querySelector('.nb-page.nb-slip'))), 'a tap on a piece of evidence does not show its slip');
  await picture('slip_again');
  await tap('.nb-foot [data-key=go]');
  await tap('.nb-foot [data-key=go]');
  await wait(500);
  must(await look(() => Boolean(document.querySelector('.nb-page.nb-case'))), 'no page with the case');
  await tap('.nb-foot [data-key=close]');
  await until("__game.state.mode === 'play'");
  say('read the sketchbook, a slip once more, and closed it');

  // ---- the Midnight Clock. First with six slips: who and with what are settled, the place is not
  const scene = () => look(() => document.querySelector('.accuse').dataset.scene), rings = () => look(() => ({ ...window.__game.state.case.rings })), ok = '.clock-key[data-key=ok]';
  const toTheClock = async (slips) => {
    await night('ballroom', `found(${slips});`);
    await walk(await spot('ballroom', 'ballroom_clock'), 'ballroom_clock');
    await control('use');
    await until("['enter', 'ring'].includes(document.querySelector('.accuse')?.dataset.scene)");       // the second time he is there at once
  };
  /** Pulls the ring that is up by so many pixels. */
  const pull = async (far, name) => {
    const [x, y] = [width / 2 - far / 2, height * 0.42];
    await hand.down(3, x, y);
    for (let i = 1; i <= 8; i++) { await hand.move(3, x + (far * i) / 8, y); await wait(25); }
    if (name) await picture(name);
    await hand.up(3);
    await wait(900);
  };
  const press = async (test, most = 8) => { for (let i = 0; i < most && !await test(); i++) { await tap(ok); await wait(1300); } };

  await toTheClock(6);
  await wait(700);
  await picture('clock');
  await hand.tap(width / 2, height / 2);
  await wait(3000);
  const columns = await look(() => window.__game.world.case.columns.map(({ id, options }) => [id, options.map((one) => one.id)])), [[who, names], , [place, places]] = columns, answer = await look(() => window.__game.state.case.answer);
  const plate = Math.min(width / 64, height / 40) * 13;                 // the way for one name, see PLATE in accuse.js
  must(await ring(who) === null, 'the first ring shows a name too early');
  await pull(-plate, 'ring_pulled');
  must(await ring(who) === names[0], `pulled to the left it shows ${await ring(who)} instead of ${names[0]}`);
  await pull(-plate);
  must(await ring(who) === names[1], `pulled once more it shows ${await ring(who)} instead of ${names[1]}`);
  await pull(plate);
  must(await ring(who) === names[0], `back again it shows ${await ring(who)}`);
  await picture('ring');
  await tap('.ring-turn.after');
  await wait(700);
  must(await ring(who) === names[1], 'the arrow does not turn it');
  await tap('.clock-key[data-key=notebook]');
  await wait(700);
  await picture('clock_book');
  await tap('.clock-key[data-key=notebook]');
  await press(() => look(() => document.querySelector('.clock-lamps i:nth-child(3)').classList.contains('here')));
  const wrong = places.find((id, i) => id !== answer[place] && i > 0), by = places.indexOf(wrong);
  for (let i = 0; i <= by; i++) await tap('.ring-turn.after');
  await wait(900);
  must(await ring(place) === wrong, `the last ring shows ${await ring(place)} instead of ${wrong}`);
  await press(async () => await scene() === 'whole');
  await picture('clock_whole');
  await tap(ok);
  await wait(3400);
  await picture('clock_said');
  await until("document.querySelector('.clock-verdict').textContent", 30000);
  await wait(400);
  await picture('clock_wrong');
  await tap('.clock-verdict + .clock-keys .main');
  await wait(1500);
  must(await screen() === 'game' && (await look(() => window.__game.state.case.lit)).length === 2, 'after a wrong answer he does not stand beside the clock with two rings settled');
  say('at the clock: turned the rings by pulling and with the arrows, one name was wrong, two stayed lit');

  await toTheClock(9);
  await hand.tap(width / 2, height / 2);
  await wait(3000);
  await press(async () => await scene() === 'whole');
  must(JSON.stringify(await rings()) === JSON.stringify(answer), 'the names out of the notebook are not on the rings');
  await tap(ok);
  await until("document.querySelector('.accuse').dataset.scene === 'rest'", 30000);
  await wait(2500);
  await picture('clock_right');
  await until("document.getElementById('ui').dataset.screen === 'dialogue'", 30000);
  await wait(1200);
  await picture('confession');
  say('the right answer: twelve strokes, and the one in the mask begins to speak');

  // ---- the way home
  await night('station');
  await look(() => { window.__game.state.ending = 'midnight'; window.__game.state.mode = 'ending'; });
  await until("document.getElementById('ui').dataset.screen === 'ending'");
  await wait(2600);
  await picture('ending');
  for (let i = 0; i < 12 && await screen() === 'ending'; i++) await tap('.ending [data-key=more]');
  await until("document.getElementById('ui').dataset.screen === 'credits'");
  await wait(5200);
  await picture('credits');
  await tap('.credits [data-key=back]');
  await until("document.getElementById('ui').dataset.screen === 'train'");
  await wait(6000);
  await picture('train');
  await hand.tap(width / 2, height / 2);
  await until("document.getElementById('ui').dataset.screen === 'terrace'");
  await wait(8500);
  await picture('terrace');
  await tap('.song');
  await wait(1200);
  await picture('terrace_song');
  await hand.tap(width / 2, height / 2);
  await until("document.getElementById('ui').dataset.screen === 'title'");
  say('from the last page over the credits, the train and the terrace to the title');
} catch (error) {
  say(`stopped on the screen "${await screen()}": ${error.message}`);
  if (folder) await page.screenshot({ path: `${folder}/stopped.png` });
  process.exitCode = 1;
}
console.log(`${device}, ${language}: ${errors.length} errors ${errors}`);
if (errors.length) process.exitCode = 1;
await close();
