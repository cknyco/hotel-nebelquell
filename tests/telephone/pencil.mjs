/**
 * Plays with fingers only what chapter two asks of a hand since the pencil is Jhon's: the film before it, "How it is solved", striking names out and taking
 * the line back, stroking Olivia, the telephone to room 22, the sign that turns the radio off, and the help that no screen names:
 *   node tests/telephone/pencil.mjs "iPhone 14 landscape" es [folder for pictures]
 */
import { openGame } from './kit.mjs';
import { begin } from './scenes.mjs';
import { createThumbs } from './thumbs.mjs';

const [device = 'iPhone 14 landscape', language = 'en', folder] = process.argv.slice(2), { page, hand, errors, close } = await openGame(device, language);
const { width, height } = page.viewportSize(), { look, wait, screen, tap, control, walk, clear } = createThumbs({ page, hand }), from = Date.now();
const say = (text) => console.log(`${String(Math.round((Date.now() - from) / 1000)).padStart(4)} s  ${text}`), until = (test, ms = 20000) => page.waitForFunction(test, null, { timeout: ms });
const picture = async (name) => { if (folder) await page.screenshot({ path: `${folder}/${name}.png` }); }, must = (right, text) => { if (!right) throw new Error(text); };
const night = (room, change = '', difficulty = 'normal') => look(begin, [room, change, difficulty]), state = (path) => look((way) => way.split('.').reduce((one, key) => one?.[key], window.__game.state), path);
const middle = async (what) => { const { x, y, width: w, height: h } = await page.locator(what).first().boundingBox({ timeout: 5000 }); return [x + w / 2, y + h / 2]; };
const seen = (name) => look((one) => !document.querySelector(`.finger-key[data-name=${one}]`).hidden, name);
const holdOn = async (what, ms) => { await hand.down(4, ...await middle(what)); await wait(ms); await hand.up(4); await wait(250); };

try {
  await page.touchscreen.tap(width / 2, 8);

  // ---- the film, once
  await night('corridor', "s.visited = ['lobby', 'corridor']; for (const id of ['done:corridor_arrive', 'done:corridor_arrive_together']) delete s.flags[id];");
  await until("document.getElementById('ui').dataset.screen === 'intro'");
  await wait(1600);
  await picture('film');
  await hand.tap(width / 2, height * 0.4);
  await wait(250);
  must(await look(() => document.querySelectorAll('.intro-dots i')[0].className === 'on'), 'the first tap turns the page before the signs were seen');
  await hand.tap(width / 2, height * 0.4);
  await wait(900);
  must(await look(() => document.querySelectorAll('.intro-dots i')[1].className === 'on'), 'the second tap does not go on');
  await tap('.intro-key >> nth=2');
  await until("document.getElementById('ui').dataset.screen !== 'intro'");
  await wait(900);
  await clear();
  say('the film before chapter two: signs, one page on, skipped into the corridor');

  // ---- Olivia
  await night('room22', "const [x, y] = s.player.pos; s.olivia = { ...s.olivia, room: 'room22', was: 'room22', pos: [x + 1.1, y], yaw: 0, anim: 'sit', animTime: 0, seen: true, met: true, plan: [{ does: 'stay', clip: 'sit', yaw: 0, left: 60 }], stroked: 0, left: {}, kept: null, way: null };");
  await wait(300);
  must(await seen('pet') && !await seen('reload'), 'no paw, or the sign for loading is there as well');
  await picture('olivia');
  await hand.down(4, ...await hand.at('pet'));
  await wait(3000);
  must(await state('olivia.anim') === 'stroke' && await state('player.action') === 'pickup', `held for three seconds: she ${await state('olivia.anim')}, he ${await state('player.action')}`);
  await picture('olivia_stroked');
  await hand.up(4);
  await wait(1500);
  must(!(await state('olivia.stroked') > 0), 'he goes on although the finger is gone');
  say('stroked Olivia for as long as the paw was held');

  // ---- the radio, and the sign that turns it off
  await walk(await look(() => window.__game.world.rooms.room22.interact.find(({ id }) => id === 'room22_radio').pos.slice(0, 2)), 'room22_radio');
  await control('use');
  await tap('.log [data-key=listen]');
  await until("document.querySelector('.song.asks')");
  await wait(300);
  await tap('.song');
  await until("!document.querySelector('.song-off').hidden");
  await wait(400);
  await picture('song_off');
  await tap('.song-off');
  await until("document.querySelector('.song').hidden && !__game.state.radio");
  say('turned their song off with its sign');

  // ---- the sketchbook
  await night('corridor', 'found(4); s.case.marks = { who: [], tool: [], place: [] }; s.flags.call_4 = true;');
  await until("document.querySelector('.nb-page.nb-how')");
  await wait(700);
  await picture('how');
  await tap('.nb-foot [data-key=close]');
  await until("__game.state.mode === 'play'");
  await control('notebook');
  await until("document.querySelector('.nb-page.nb-evidence')");
  await tap('.nb-foot [data-key=go]');
  await until("document.querySelector('.nb-page.nb-case')");
  await wait(600);
  const name = '.nb-case section:nth-child(1) .sk-option >> nth=3', id = await page.locator(name).getAttribute('data-key'), marks = () => state('case.marks.who');
  await tap(name);
  must(!(await marks()).length, 'the first tap on a name strikes it out');
  must((await look(() => document.querySelector('.nb-reading').textContent)).length > 10, 'nothing is said about the chosen name');
  await picture('chosen');
  await tap(name);
  await wait(300);
  must(`who:${await marks()}` === id, `the second tap strikes out ${await marks()} instead of ${id}`);
  await picture('struck');
  await tap('.nb-foot [data-key=mark]');
  await wait(300);
  must(!(await marks()).length, 'the sign below does not take the line back');
  await tap('.nb-foot [data-key=mark]');
  await wait(300);
  must((await marks()).length === 1, 'the sign below does not strike the name out again');
  await tap('.nb-foot [data-key=close]');
  await until("__game.state.mode === 'play'");
  say(`"How it is solved" came by itself; ${id} chosen, struck out, taken back and struck out again`);

  // ---- two, two
  await night('office', "Object.assign(s.flags, { call_1: true, gallery_key_taken: true }); s.player.pos = [1.6, 4.2];");        // the free side of the desk, where only the telephone is within reach
  await wait(300);
  must(!await state('prompt'), `something else is within reach of the telephone: ${JSON.stringify(await state('prompt'))}`);
  const press = async () => { await hand.tap(...await hand.at('use'), 30); await wait(120); };
  await press(); await press(); await wait(1000); await press(); await press();
  await until('__game.state.dial?.at != null', 3000);
  await until('__game.state.subtitles', 25000);
  await wait(500);
  await picture('room22');
  say('dialled two, two: somebody has picked up');

  // ---- the help that nothing names
  await control('pause');
  await until("document.getElementById('ui').dataset.screen === 'pause'");
  const words = await look(() => document.querySelector('.pause').innerText);
  const word = await page.locator('.pause-menu h2').isVisible() ? '.pause-menu h2' : '.controls tr >> nth=-1';      // on a very low window only the list has it
  await page.locator(word).scrollIntoViewIfNeeded();
  await tap(word);
  must(await screen() === 'pause', 'a tap on the word opens the help');
  await holdOn(word, 1000);
  must(await screen() === 'help', 'a long press on the word opens nothing');
  await picture('help');
  must(!/What now|Qué hago ahora|Was jetzt/i.test(words), 'the pause names the help');
  await tap('.help [data-key=Back], .help .sign >> nth=0');
  say('the hidden help: a tap does nothing, a long press on the word opens it');
} catch (error) {
  say(`stopped on the screen "${await screen()}": ${error.message}`);
  if (folder) await page.screenshot({ path: `${folder}/stopped.png` });
  process.exitCode = 1;
}
console.log(`${device}, ${language}: ${errors.length} errors ${errors}`);
if (errors.length) process.exitCode = 1;
await close();
