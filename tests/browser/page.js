/**
 * The real page for the checks in checks.js: a small server for web/, a browser from Playwright, a controller that a check can hold in its hands, and an ear for what plays.
 * Not part of `node --test tests/`: the game has no dependencies, and Playwright is one. Where it is installed: node tests/browser/checks.js
 * CHROME=1 takes the Google Chrome of the machine.
 */
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { extname } from 'node:path';

const WEB = new URL(process.env.WEB ?? '../../web/', import.meta.url);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.webp': 'image/webp', '.png': 'image/png', '.m4a': 'audio/mp4', '.woff2': 'font/woff2' };
const { chromium } = createRequire(process.env.PLAYWRIGHT ?? import.meta.url)('playwright');
export const wait = (ms) => new Promise((done) => { setTimeout(done, ms); });

async function serve() {
  const server = createServer(async (asked, answer) => {
    const path = new URL(asked.url, 'http://x').pathname, file = path === '/' ? 'index.html' : path.slice(1);
    try {
      const body = await readFile(new URL(file, WEB));
      answer.writeHead(200, { 'content-type': TYPES[extname(file)] ?? 'text/plain' }).end(body);
    } catch { answer.writeHead(404).end(); }
  });
  await new Promise((done) => { server.listen(0, '127.0.0.1', done); });
  return { url: `http://localhost:${server.address().port}/`, close: () => server.close() };
}

/** Runs in the page before the game. __loops(): the names of the music and room beds that play and are not fading out. __loud(): how loud the game is.
 *  __pads: the controllers; __pad(): a new one. __hide(true): the tab goes into the background. */
function probes() {
  const { arrayBuffer, blob } = Response.prototype, unpack = Blob.prototype.arrayBuffer, { decodeAudioData } = BaseAudioContext.prototype, { connect } = AudioNode.prototype, Source = AudioBufferSourceNode, names = new WeakMap(), live = new Set();
  Response.prototype.arrayBuffer = async function named() { return Object.assign(await arrayBuffer.call(this), { from: this.url.split('/audio/').at(-1) }); };
  Response.prototype.blob = async function named() { return Object.assign(await blob.call(this), { from: this.url.split('/audio/').at(-1) }); };
  window.Blob = class extends Blob { constructor(parts, options) { super(parts, options); this.from = parts?.[0]?.from; } };
  Blob.prototype.arrayBuffer = async function named() { return Object.assign(await unpack.call(this), { from: this.from }); };
  BaseAudioContext.prototype.decodeAudioData = async function named(bytes) { const { from } = bytes, samples = await decodeAudioData.call(this, bytes); names.set(samples, from); return samples; };
  window.AudioBufferSourceNode = class extends Source {
    constructor(context, options) { super(context, options); this.from = names.get(options.buffer); }
    start(...at) { live.add(this); this.addEventListener('ended', () => live.delete(this)); super.start(...at); }
    stop(...at) { live.delete(this); super.stop(...at); }
  };
  window.__loops = () => [...live].map(({ from }) => from).filter((from) => /(mus|amb)_/.test(from)).sort();
  AudioNode.prototype.connect = function heard(to, ...more) {
    if (to instanceof AudioDestinationNode) connect.call(this, window.__ear = new AnalyserNode(this.context, { fftSize: 32768 }));
    return connect.call(this, to, ...more);
  };
  window.__loud = () => { const wave = new Float32Array(window.__ear.fftSize); window.__ear.getFloatTimeDomainData(wave); return Math.sqrt(wave.reduce((sum, v) => sum + v * v, 0) / wave.length); };
  window.__pads = [];
  navigator.getGamepads = () => window.__pads;
  window.__pad = () => ({ id: 'Controller (STANDARD GAMEPAD Vendor: 1949 Product: 0419)', index: 0, connected: true, mapping: 'standard', axes: [0, 0, 0, 0], buttons: Array.from({ length: 17 }, () => ({ value: 0 })) });
  window.__hide = (on) => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => on }); document.dispatchEvent(new Event('visibilitychange')); };
}

/** The game on its title. before: more to run in the page first; routes(context): answers of the network that are not those of the server. */
export async function open({ before = null, routes = null } = {}) {
  const site = await serve(), browser = await chromium.launch({ ...(process.env.CHROME && { channel: 'chrome' }), args: [...(process.env.CHROME ? ['--use-angle=metal', '--mute-audio'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']), '--autoplay-policy=no-user-gesture-required'] });
  const context = await browser.newContext({ viewport: { width: 480, height: 270 }, locale: 'en-GB' }), faults = [];
  await context.addInitScript(probes);
  if (before) await context.addInitScript(before);
  if (routes) await routes(context);
  const page = await context.newPage();
  page.on('pageerror', ({ message }) => faults.push(message));
  await page.goto(site.url);
  const until = (test, arg, ms = 20000) => page.waitForFunction(test, arg, { timeout: ms, polling: 50 }).then(() => true, () => false);
  await until(() => window.__game, null, 60000);

  return {
    page, context, faults, until,
    press: (...codes) => codes.reduce((done, code) => done.then(() => page.keyboard.press(code)).then(() => wait(250)), Promise.resolve()),
    look: () => page.evaluate(() => ({ mode: __game.state?.mode, room: __game.state?.room, screen: document.getElementById('ui').dataset.screen })),
    /** A quiet night in a room, with nobody in it and nothing said by itself. change(state, world) may do more; it runs in the page. */
    async night(room, flags = [], change = () => {}) {
      await page.evaluate(async ([room, flags, change]) => {
        const { createGame, step } = await import('./js/sim/game.js'), { world, start } = __game, state = createGame(world, 1, 'normal'), { interact, cameras, doors, music } = world.rooms[room], idle = { move: 0, turn: 0 };
        step(world, state, idle, 1 / 60);
        while (state.mode === 'dialogue') step(world, state, { ...idle, ui: { cmd: 'next' } }, 1 / 60);
        const [{ pos: [x, y], yaw }] = doors.filter(({ to }) => to);
        Object.assign(state, { room, music, camera: cameras[0].id, enemies: state.enemies.filter((e) => e.room !== room) });
        state.player.pos = [x + 0.9 * Math.cos(yaw), y + 0.9 * Math.sin(yaw)];
        for (const flag of [...flags, ...interact.filter(({ kind }) => kind === 'trigger').map(({ id }) => `done:${id}`)]) state.flags[flag] = true;
        (0, eval)(`(${change})`)(state, world);
        await start(state);
      }, [room, flags, String(change)]);
      await wait(1200);
    },
    /** Jhon in front of a thing, an item or a door of his room. */
    async before(id) {
      await page.evaluate((id) => {
        const { state, world } = __game, { interact, items, doors } = world.rooms[state.room], { pos: [x, y], yaw, to } = [...interact, ...items, ...doors].find((one) => one.id === id);
        state.player.pos = to ? [x + 0.7 * Math.cos(yaw), y + 0.7 * Math.sin(yaw)] : [x, y];
      }, id);
      await until((id) => __game.state.prompt?.id === id, id, 5000);
    },
    /** Through a door, and a moment on the other side. */
    async go(door, room) {
      await this.before(door);
      await page.keyboard.press('KeyE');
      const there = await until((room) => __game.state.mode === 'play' && __game.state.room === room, room, 12000);
      await wait(300);
      return there;
    },
    async close() { await browser.close(); site.close(); },
  };
}
