/**
 * Opens the game in an emulated telephone, with a thumb for each hand. Needs Playwright on the machine (not in the project):
 *   npm install -g playwright && export NODE_PATH=$(npm root -g)
 * CHROME=1 takes the Google Chrome of this machine with its graphics card instead of Playwright's own Chromium: much faster, one window at a time.
 * It is Chromium that pretends to be a telephone: sizes, touch events and notch are real, speed, Safari and the feel of it are not.
 */
import { createReadStream, existsSync } from 'node:fs';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { extname, join, normalize } from 'node:path';

const { chromium, devices } = createRequire(import.meta.url)('playwright');
const WEB = join(import.meta.dirname, '../../web');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.m4a': 'audio/mp4' };
/** Playwright knows the window of an iPhone without its notch; the game asks for the whole width and keeps clear of the notch itself. */
const NOTCH = { 'iPhone 14 landscape': { viewport: { width: 844, height: 340 }, insets: { left: 47, right: 47, bottom: 21 } },
  'iPhone 14 home screen': { like: 'iPhone 14 landscape', viewport: { width: 844, height: 390 }, insets: { left: 47, right: 47, bottom: 21 } } };

/** Stands in for SoundCloud's player, so that nothing here needs the internet; SONG=real takes the real one. It is silent until a finger has touched
 *  it, as on many telephones, unless SONG=heard. */
const PLAYER = `<!doctype html><meta charset="utf-8"><body style="margin:0;font:12px/20px sans-serif;white-space:nowrap;overflow:hidden"><b style="display:inline-block;width:20px;height:20px;border-radius:50%;background:#1f4a43;color:#fff;text-align:center">\u25b8</b> christophkny \u2013 Their song, a stand-in
<script>let on = false; const say = (method, value) => parent.postMessage(JSON.stringify({ method, value }), '*'), start = () => { if (!on) setInterval(() => say('playProgress', { currentPosition: 900 }), 200); on = true; };
addEventListener('message', ({ data }) => { if (JSON.parse(data).method === 'play' && ${process.env.SONG === 'heard'}) start(); }); addEventListener('pointerdown', start); say('ready');</script>`;

/** All frames in one process: in an emulated telephone the player's frame is otherwise painted and touched at a third of its size. */
const ONE = ['--disable-site-isolation-trials', '--disable-features=IsolateOrigins,site-per-process'];

async function serve() {
  const server = createServer((request, response) => {
    const path = join(WEB, normalize(decodeURIComponent(new URL(request.url, 'http://x').pathname)).replace(/\/$/, '/index.html'));
    if (!existsSync(path)) return response.writeHead(404).end();
    response.writeHead(200, { 'content-type': TYPES[extname(path)] ?? 'application/octet-stream' });
    createReadStream(path).pipe(response);
  });
  await new Promise((ready) => server.listen(0, '127.0.0.1', ready));
  return server;
}

/** settings: of the game, for example {textSize: 1.3}. */
export async function openGame(device, language = 'en', settings = null) {
  const server = await serve(), browser = await chromium.launch(process.env.CHROME ? { channel: 'chrome', args: ['--use-angle=metal', '--mute-audio', ...ONE] } : { args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', ...ONE] });
  const context = await browser.newContext({ ...devices[NOTCH[device]?.like ?? device], ...(NOTCH[device] && { viewport: NOTCH[device].viewport }), locale: language });
  if (process.env.SONG !== 'real') await context.route('https://w.soundcloud.com/**', (route) => route.fulfill({ contentType: 'text/html', body: PLAYER }));
  const page = await context.newPage(), touch = await context.newCDPSession(page), errors = [], down = new Map();
  page.on('pageerror', ({ message }) => errors.push(message));
  if (NOTCH[device]) await touch.send('Emulation.setSafeAreaInsetsOverride', { insets: { top: 0, ...NOTCH[device].insets } });
  if (settings) await page.addInitScript((text) => localStorage.setItem('nebelquell.settings', text), JSON.stringify(settings));
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
  await page.waitForFunction(() => window.__game && document.querySelector('.title:not([hidden])'), null, { timeout: 20000 })
    .catch(async (error) => { await browser.close(); server.close(); throw new Error(`the title does not come: ${errors.join('; ') || error.message}`); });

  const send = (type) => touch.send('Input.dispatchTouchEvent', { type, touchPoints: [...down].map(([id, [x, y]]) => ({ id, x, y })) });
  const hand = {
    async down(id, x, y) { down.set(id, [x, y]); await send('touchStart'); },
    async move(id, x, y) { down.set(id, [x, y]); await send('touchMove'); },
    async up(id) { down.delete(id); await send('touchEnd'); },
    async tap(x, y, ms = 40) { await hand.down(9, x, y); await page.waitForTimeout(ms); await hand.up(9); },
    /** Where one of the controls over the game is. */
    at: (name) => page.evaluate((one) => { const { x, y, width } = document.querySelector(`.finger-key[data-name="${one}"]`).getBoundingClientRect(); return [x + width / 2, y + width / 2]; }, name),
  };
  return { page, hand, errors, async close() { await browser.close(); server.close(); } };
}
