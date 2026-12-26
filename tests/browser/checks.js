/**
 * What only the real page can show: node tests/browser/checks.js [part of a name]. Needs Playwright, see page.js; PLAYWRIGHT=<folder>/ says where it is installed.
 * WEB=<folder>/ checks another version of the game. The rules, and every part that runs without a page, have their tests in tests/.
 */
import assert from 'node:assert/strict';
import { open, wait } from './page.js';

/** SoundCloud's page as the game sees it: it says that it is ready, then how far it is, and at last that it is over. breaks: the second from which it says nothing more, as when the internet has gone. */
const cloud = (seconds, count = { pages: 0 }, breaks = Infinity) => (context) => context.route('https://w.soundcloud.com/**', (route) => { count.pages += 1; return route.fulfill({ contentType: 'text/html', body: `<body tabindex="0"><script>
  const say = (method, value) => parent.postMessage(JSON.stringify({ method, value }), '*'); let at = 0;
  setTimeout(() => { say('ready'); const run = setInterval(() => { at += 100; if (at > ${breaks * 1000}) return; say('playProgress', { currentPosition: at }); if (at >= ${seconds * 1000}) { clearInterval(run); say('finish'); } }, 100); }, 200);</script>` }); });
const failing = (file, times) => (context) => { let n = 0; return context.route(file, (route) => (n++ < times ? route.abort() : route.continue())); };
const lose = ({ page }) => page.evaluate(() => { window.__lost = __game.renderer.gl.getExtension('WEBGL_lose_context'); window.__lost.loseContext(); });
const giveBack = ({ page }) => page.evaluate(() => window.__lost.restoreContext());

const CHECKS = {
  async 'the picture is taken away and comes back: in play, in the pockets, during a door, in a conversation'() {
    const game = await open(), { page, press, look, until } = game;
    const places = {
      play: () => game.night('lobby'),
      inventory: async () => { await game.night('corridor'); await press('KeyI'); },
      door: async () => { await game.night('lobby'); await game.before('lobby_office'); await page.keyboard.press('KeyE'); await until(() => __game.state.mode === 'door'); },
      dialogue: async () => { await game.night('office'); await game.before('office_call_1'); await press('KeyE', 'Enter'); },
    };
    for (const [mode, go] of Object.entries(places)) {
      await go();
      await until((screen) => document.getElementById('ui').dataset.screen === screen, { play: 'game', door: 'game' }[mode] ?? mode);
      const before = await look(), time = () => page.evaluate(() => JSON.stringify([__game.state.time, __game.state.transition, __game.state.dialogue]));
      await lose(game);
      assert.ok(await until(() => !document.querySelector('.darkness').hidden), mode);
      const then = await time();
      await press('KeyE', 'Escape');
      await page.mouse.click(240, 135);
      assert.deepEqual([(await look()).mode, await time()], [mode, then], 'the night stands still, and no key and no click does anything');
      await giveBack(game);
      assert.ok(await until(() => document.querySelector('.darkness').hidden), mode);
      if (mode === 'door') assert.ok(await until(() => __game.state.mode === 'play' && __game.state.room === 'office')); else assert.deepEqual(await look(), before);
      assert.equal(await page.evaluate(() => [__game.renderer.gl.isContextLost(), __game.renderer.ready(__game.state.room)].join()), 'false,true');
    }
    return game;
  },

  async 'the picture is gone during the introduction: nobody notices, and the first room is there'() {
    const game = await open(), { page, press, until } = game;
    await page.evaluate(() => [...document.querySelectorAll('.title-menu .sign')].find(({ textContent }) => textContent === 'New night').click());
    await wait(300);
    await page.evaluate(() => document.querySelector('.night-choices .sign').click());
    await wait(1000);
    await lose(game);
    await wait(500);
    assert.equal(await page.evaluate(() => document.querySelector('.darkness').hidden), true);
    await giveBack(game);
    await press('Escape');
    assert.ok(await until(() => __game.state?.mode === 'dialogue' && __game.renderer.ready('lobby')));
    return game;
  },

  async 'a fault in every frame is told once and stops nothing else'() {
    const told = [], game = await open(), { page, press, look, until } = game;
    page.on('console', (line) => { if (line.type() === 'error') told.push(line.text()); });
    await game.night('corridor');
    await page.evaluate(() => Object.defineProperty(document.querySelector('.lime-edge'), 'style', { get() { throw new Error('no such edge'); } }));      // the display breaks in every frame
    const before = await page.evaluate(() => __game.state.time);
    assert.ok(await until((before) => __game.state.time > before + 0.5, before), 'the night goes on');
    assert.equal(told.length, 1, told.map((line) => line.split('\n')[0]).join(' | '));
    await press('Escape');
    assert.equal((await look()).screen, 'pause');
    return game;
  },

  async 'a picture of the next room fails once: the door opens all the same'() {
    const game = await open({ routes: failing('**/bg/dining_c1.webp', 1) });
    await game.night('lobby');
    assert.ok(await game.go('lobby_dining', 'dining'));
    return game;
  },

  async 'a music fails once: there is never more than one'() {
    const game = await open({ routes: failing('**/audio/mus_safe.m4a', 1) }), { until } = game, only = (...names) => until((names) => __loops().join() === names, names.join());
    await game.night('lobby');
    for (const [door, room] of [['lobby_office', 'office'], ['office_lobby', 'lobby'], ['lobby_office', 'office']]) await game.go(door, room);
    assert.ok(await only('amb_small.m4a', 'mus_safe.m4a'), `${await game.page.evaluate(() => __loops())}`);
    return game;
  },

  async 'their song in room 22 runs to its end: the radio goes off, and the room is heard again'() {
    const game = await open({ routes: cloud(3) }), { page, press, until } = game;
    await game.night('room22', ['pump_on']);
    await game.before('room22_radio');
    await press('KeyE');
    await page.evaluate(() => document.querySelector('[data-key="listen"]').click());
    assert.ok(await until(() => __game.state.radio && document.querySelector('.song-frame.seen')));
    assert.ok(await until(() => !__game.state.radio && !document.querySelector('.song-frame'), null, 20000));
    await wait(4000);
    assert.ok(await page.evaluate(() => __loud()) > 0.002);
    return game;
  },

  async 'the internet goes away in the middle of their song: the radio goes off, and the room is heard again'() {
    const game = await open({ routes: cloud(60, undefined, 2) }), { page, press, until } = game;
    await game.night('room22', ['pump_on']);
    await game.before('room22_radio');
    await press('KeyE');
    await page.evaluate(() => document.querySelector('[data-key="listen"]').click());
    assert.ok(await until(() => __game.state.radio && document.querySelector('.song-frame.seen')));
    assert.ok(await until(() => !__game.state.radio && !document.querySelector('.song-frame'), null, 90000));       // eight seconds of the game's clock, which counts at most a tenth for every picture
    await wait(4000);
    assert.ok(await page.evaluate(() => __loud()) > 0.002);
    return game;
  },

  async 'the language changes while their song plays: it plays on, and a click on its player leaves the keys with the game'() {
    const count = { pages: 0 }, game = await open({ routes: cloud(60, count) }), { page, press, until, look } = game;
    await game.night('room22', ['pump_on']);
    await game.before('room22_radio');
    await press('KeyE');
    await page.evaluate(() => document.querySelector('[data-key="listen"]').click());
    await until(() => document.querySelector('.song-frame.seen'));
    await press('Escape');
    await page.evaluate(() => [...document.querySelectorAll('.pause .sign')].find(({ textContent }) => textContent === 'Settings').click());
    await wait(200);
    await page.evaluate(() => document.querySelector('.settings:not([hidden]) [data-key="language"]').click());
    await wait(800);
    assert.deepEqual([count.pages, await page.evaluate(() => document.documentElement.lang)], [1, 'es']);
    await press('Escape', 'Escape');
    const { x, y } = await page.evaluate(() => document.querySelector('.song-frame').getBoundingClientRect().toJSON());
    await page.mouse.click(x + 20, y + 20);
    await wait(300);
    await press('Escape');
    assert.equal((await look()).screen, 'pause');
    return game;
  },

  async 'he takes up an old report and dies before the next door: "Pick up" goes on from that report'() {
    const game = await open(), { page, press, until, look } = game;
    await game.night('lobby');
    await page.evaluate(async () => { const { saves } = await import('./js/save.js'); saves.save(1, __game.state); });
    await game.go('lobby_office', 'office');                      // the autosave is newer than the report now
    await press('Escape');
    await page.evaluate(() => [...document.querySelectorAll('.pause .sign')].find(({ textContent }) => textContent.startsWith('Load')).click());
    await wait(300);
    await page.evaluate(() => document.querySelector('.saves [data-key="slot1"]').click());
    assert.ok(await until(() => __game.state.room === 'lobby' && __game.state.mode === 'play'));
    await page.evaluate(() => {
      const { state } = __game, { pos: [x, y] } = state.player;
      state.player.hp = 1;
      state.enemies.push({ id: 'lobby_1', type: 'steeped_a', room: 'lobby', pos: [x + 0.8, y], yaw: Math.PI, hp: 100, state: 'chase', anim: 'walk', animTime: 0, timer: 0, rest: 0, unseen: 0, poise: 0, stride: 0, think: 0, way: null, waking: false, risen: false, shoved: 0 });
    });
    assert.ok(await until(() => document.getElementById('ui').dataset.screen === 'gone'), JSON.stringify(await look()));
    await wait(3000);
    await page.evaluate(() => [...document.querySelectorAll('.gone .sign')].find(({ textContent }) => textContent.startsWith('Pick up')).click());
    assert.ok(await until(() => __game.state.mode === 'play'));
    assert.equal((await look()).room, 'lobby');
    return game;
  },

  async 'the controller goes away while a door opens: the game waits behind it'() {
    const game = await open(), { page, until, look } = game;
    await page.evaluate(() => { __pads = [__pad()]; });
    await game.night('lobby');
    await game.before('lobby_office');
    await page.keyboard.press('KeyE');
    await until(() => __game.state.mode === 'door');
    await page.evaluate(() => { __pads = []; });
    await until(() => __game.state.mode === 'play');
    await wait(200);
    assert.equal((await look()).screen, 'pause');
    return game;
  },

  async 'the tab is hidden while the clock answers: the answer is still there'() {
    const game = await open(), { page, press, until, look } = game;
    await game.night('ballroom', ['pump_on', 'mask_taken'], (state) => { state.visited.push('corridor'); });
    await game.before('ballroom_clock');
    await press('KeyE');
    await page.evaluate(() => {
      const { world: { case: { columns } }, state: { case: { answer } }, input } = __game;
      for (const { id, options } of columns) input.send({ cmd: 'turn', column: id, option: options.find((one) => one.id !== answer[id]).id });
      input.send({ cmd: 'accuse' });
    });
    assert.ok(await until(() => document.getElementById('ui').dataset.screen === 'verdict'));
    await page.evaluate(() => __hide(true));
    await wait(200);
    await page.evaluate(() => __hide(false));
    await wait(200);
    assert.equal((await look()).screen, 'verdict');
    return game;
  },

  async 'the tab is hidden in the moment in which a night has been loaded from the title: it waits in the pause'() {
    const game = await open(), { page, look } = game;
    await page.evaluate(async () => {
      const { createGame, step } = await import('./js/sim/game.js'), { world, start } = __game, state = createGame(world, 1, 'normal'), idle = { move: 0, turn: 0 };
      step(world, state, idle, 1 / 60);
      while (state.mode === 'dialogue') step(world, state, { ...idle, ui: { cmd: 'next' } }, 1 / 60);
      await start(state);
      __hide(true);                       // before the next frame
      __hide(false);
    });
    await wait(500);
    assert.equal((await look()).screen, 'pause');
    return game;
  },

  async 'a door is opened before the first picture of the night is drawn: the mist finds it'() {
    const game = await open();
    assert.equal(await game.page.evaluate(async () => {
      const { createGame } = await import('./js/sim/game.js'), { world, start } = __game, state = createGame(world, 1, 'normal');
      await start(state);
      try { __game.renderer.handle({ type: 'mode', mode: 'door', from: 'play' }, { ...state, transition: { door: 'lobby_office', t: 0 } }); } catch ({ message }) { return message; }
      return 'found';
    }), 'found');
    return game;
  },

  async 'the car leaves in the step in which somebody gets up: the last scene has its music'() {
    const game = await open(), { page, until } = game;
    await game.night('station', ['rescued', 'car_started', 'car_ready'], (state, world) => {
      Object.assign(state, { music: 'mus_finale', finale: { phase: 'board', t: world.finale.boardSeconds - 1 / 60 + 1e-6, kit: [] } });
      Object.assign(state.companion, { state: 'follow', room: 'station' });
      state.player.pos = [8, 3];
      state.enemies.push({ id: 'station_1', type: 'steeped_a', room: 'station', pos: [3, 3], yaw: 0, hp: 100, state: 'dormant', anim: 'down', animTime: 0, timer: 0, rest: 0, unseen: 0, poise: 0, stride: 0, think: 0, way: null, waking: true, risen: false, shoved: 0 });
    });
    assert.ok(await until(() => __game.state.ending === 'late' && __loops().join() === 'amb_station.m4a,mus_late.m4a'), `${await page.evaluate(() => __loops())}`);
    return game;
  },

  async 'a damaged save, and a browser that keeps nothing: the title opens'() {
    for (const before of [() => localStorage.setItem('nebelquell.save.auto', '{"savedAt": 5, "sta'), () => Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('Access is denied', 'SecurityError'); } })]) {
      const game = await open({ before });
      assert.equal((await game.look()).screen, 'title');
      assert.deepEqual(game.faults, []);
      await game.close();
    }
  },
};

let failed = 0;
for (const [name, check] of Object.entries(CHECKS)) {
  if (!name.includes(process.argv[2] ?? '')) continue;
  try {
    const game = await check();
    assert.deepEqual(game?.faults ?? [], []);
    await game?.close();
    console.log(`ok      ${name}`);
  } catch (error) {
    failed += 1;
    console.log(`NOT OK  ${name}\n        ${error.message.split('\n').slice(0, 14).join('\n        ')}`);
  }
}
process.exit(failed ? 1 : 0);
