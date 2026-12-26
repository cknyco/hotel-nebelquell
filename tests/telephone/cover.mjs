/**
 * How much of the picture is covered: node tests/telephone/cover.mjs "iPhone 14 landscape" [es | de]
 * In every room, while Jhon walks, fights, is held and picks something up, with everything that could be told at once: all text and signs over the
 * picture together, and how many lines of text. With normal letters at most 6 %, with the largest 10 %.
 */
import { openGame } from './kit.mjs';
import { stage, tell } from './scenes.mjs';

const MOST = { 1: 6, 1.3: 10 }, MOMENTS = ['walk', 'fight', 'held', 'pick'], MOMENT = 0.5, SECONDS = 4;

/** Runs in the page: what is seen over the picture now. */
function measure() {
  const { left, right, top, bottom } = document.getElementById('game').getBoundingClientRect(), whole = (right - left) * (bottom - top), seen = (el) => { for (let one = el; one && one.id !== 'ui'; one = one.parentElement) { const { opacity, visibility, display } = getComputedStyle(one); if (display === 'none' || visibility === 'hidden' || Number(opacity) < 0.05) return false; } return el.getClientRects().length > 0; };
  const over = (box) => Math.max(0, Math.min(box.right, right) - Math.max(box.left, left)) * Math.max(0, Math.min(box.bottom, bottom) - Math.max(box.top, top)), parts = {}, lines = [];
  const add = (name, area) => { if (area > 0.5) parts[name] = (parts[name] ?? 0) + (100 * area) / whole; };
  for (const el of document.querySelectorAll('.finger-key, .finger-motor, .finger-stick i')) if (seen(el)) add(el.dataset.name ?? 'other', over(el.getBoundingClientRect()) * Math.PI / 4);      // round
  for (const el of document.querySelectorAll('.finger-stick')) if (seen(el)) { const box = el.getBoundingClientRect(); add('stick', over(box) / (box.width * box.height) * Math.PI * box.width * 2.5); }      // a ring
  for (const el of document.querySelectorAll('.finger-glass svg')) if (seen(el)) add('glass', over(el.getBoundingClientRect()));
  const texts = document.createTreeWalker(document.getElementById('ui'), NodeFilter.SHOW_TEXT);
  for (let node; (node = texts.nextNode());) {
    if (!node.textContent.trim() || !seen(node.parentElement) || node.parentElement.closest('.finger-key, .finger-motor')) continue;      // numbers on a sign are part of it
    const range = document.createRange();
    range.selectNodeContents(node);
    for (const box of range.getClientRects()) if (over(box) > 4) { add('text', over(box)); lines.push([Math.round(box.top), node.textContent.trim(), Boolean(node.parentElement.closest('.finger-words'))]); }
  }
  const taught = lines.some(([, , teaches]) => teaches), rows = new Set(lines.filter(([, , teaches]) => !teaches).map(([at]) => Math.round(at / 6)));
  return { share: Object.values(parts).reduce((a, b) => a + b, 0), parts, rows: rows.size + Number(taught && rows.size > 0), text: lines.map(([, words]) => words).join(' / ') };
}

const [device = 'iPhone 14 landscape', only] = process.argv.slice(2);
let bad = 0, looked = 0;
for (const language of only ? [only] : ['en', 'es', 'de']) for (const size of [1, 1.3]) {
  const { page, hand, errors, close } = await openGame(device, language, { textSize: size, captions: true }), { width, height } = page.viewportSize(), most = {};
  await page.touchscreen.tap(300, 15);
  await page.evaluate(() => { Object.assign(window.__game.renderer, { draw() {}, enter() {}, async preload() {} }); });
  for (const room of await page.evaluate(() => Object.keys(window.__game.world.rooms))) for (const moment of MOMENTS) {
    const finger = await page.evaluate(stage, { room, moment, still: true });
    if (finger === 'walk') { await hand.down(1, width * 0.2, height * 0.6); await hand.move(1, width * 0.2 + 48, height * 0.6 - 50); }
    if (finger === 'fire') { await hand.down(1, ...await hand.at('fire')); }
    await page.evaluate(tell, { moment });
    for (let t = 0; t < SECONDS; t += MOMENT) {
      await page.evaluate((dt) => { window.__game.ui.update(window.__game.state, dt); for (const one of document.getAnimations()) if (one instanceof CSSTransition) one.finish(); }, MOMENT);
      const { share, parts, rows, text } = await page.evaluate(measure), wrong = [share > MOST[size] && `${share.toFixed(1)} %`, rows > 1 && `${rows} lines`].filter(Boolean);
      looked++;
      if (share > (most[moment]?.share ?? -1)) most[moment] = { share, parts, room, text };
      if (wrong.length && bad++ < 12) console.log(`  ${room}, ${moment}: ${wrong.join(', ')}: ${text}`);
    }
    if (finger) await hand.up(1);
  }
  console.log(`${device}, ${language}, letters ${size}: ${MOMENTS.map((moment) => `${moment} ${most[moment].share.toFixed(1)} %`).join(', ')} at the most${errors.length ? `, errors ${errors}` : ''}`);
  bad += errors.length;
  await close();
}
console.log(`${looked} looks, ${bad} too full`);
process.exitCode = bad ? 1 : 0;
