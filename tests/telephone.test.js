/** Telephones and tablets: where the signs stand and how much of the picture they cover, what a finger touches, the hints, and the light level. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import './dom.js';
import { FINGERS, hint } from '../web/js/prompts.js';
import { createPace, levelFor, LEVELS, suits } from '../web/js/quality.js';
import { inside, settle } from '../web/js/sim/geometry.js';
import { HINTS } from '../web/js/sim/hints.js';
import { placeControls, REACH, signsOver, touchedAt } from '../web/js/ui/touchplace.js';
import { whenHeld } from '../web/js/ui/settings.js';
import { SAYS, sayFor } from '../web/js/ui/touchhud.js';
import { makeCamera, project } from '../web/js/view/camera.js';
import { world } from './driver.js';

/** Windows lying on their side: [width, height, notch at both sides, home bar], and where the signs belong there: in the bars at the sides, in those above
 *  and below, or over the picture because there are none. */
const WINDOWS = { 'iPhone 14 in Safari': [844, 340, 47, 21, 'sides'], 'iPhone 14 from the home screen': [844, 390, 47, 21, 'over'], 'iPhone 16 Pro Max': [956, 390, 62, 21, 'sides'], 'iPhone SE': [667, 375, 0, 0, 'over'], 'iPhone SE in Safari': [667, 331, 0, 0, 'over'],
  'Pixel 7': [863, 360, 24, 0, 'sides'], 'Pixel 5 with the address line': [802, 293, 0, 0, 'sides'], 'iPad': [1080, 810, 0, 20, 'rows'], 'iPad with the address line': [1080, 748, 0, 20, 'rows'], 'iPad Pro': [1194, 834, 0, 20, 'rows'], 'Galaxy Tab': [1024, 640, 0, 0, 'rows'] };
const LARGE = ['use', 'fire'], SMALL = ['pause', 'pockets', 'plan', 'notebook'], ALL = [...LARGE, ...SMALL];
const placed = ([width, height, side, bottom], size = 1) => placeControls(width, height, { top: 0, left: side, right: side, bottom }, size);
const apart = (a, b) => Math.hypot(a.x - b.x, a.y - b.y) - a.r - b.r;

test('every sign can be hit in at least 44 pixels, is on the glass, clear of the notch and the home bar, and does not touch another', () => {
  for (const [name, window] of Object.entries(WINDOWS)) {
    const { signs, glass, rest, motor } = placed(window), [width, height, side, bottom] = window;
    for (const key of ALL) {
      const { x, y, r } = signs[key], where = `${key} on ${name}`;
      assert.ok(2 * (r + REACH) >= 44, where);
      assert.ok(x - r >= side && x + r <= width - side && y - r >= 0 && y + r <= height - bottom, where);
      for (const other of ALL) if (other !== key) assert.ok(apart(signs[key], signs[other]) >= 9.9, `${where} and ${other}`);
    }
    /* The small one for loading stands between pause and crosshair, or on a tablet beside the crosshair, and leaves the motor alone. */
    const { reload, pause, fire } = signs, where = `reload on ${name}`;
    assert.ok(2 * (reload.r + REACH) >= 44 && reload.r <= pause.r, where);
    assert.ok(reload.x - reload.r >= side && reload.x + reload.r <= width - side && (window[4] === 'rows' ? reload.x <= fire.x && apart(reload, fire) < 11 : reload.y > pause.y && reload.y < fire.y), where);
    for (const other of [...ALL.map((key) => signs[key]), motor]) assert.ok(apart(reload, other) >= 0, where);
    for (const [what, others] of [[glass[1], ['notebook', 'plan']], [motor, ['pause', 'fire']]]) for (const other of others) assert.ok(apart(what, signs[other]) >= 0, name);
    assert.ok(apart(glass[1], rest) >= 0, `${name}: glass and stick`);
    assert.ok(Math.min(...LARGE.map((key) => signs[key].r)) >= 26, 'the two for the right thumb are large');
  }
});

test('a sign stands in a bar or over the picture, never half in and half out; one size for the small, one for the large, one axis for each bar, equal gaps', () => {
  for (const [name, window] of Object.entries(WINDOWS)) {
    const { signs, picture } = placed(window), belongs = window[4];
    for (const key of ALL) {
      const { x, y, r, over } = signs[key], inside = x - r >= picture.left && x + r <= picture.right && y - r >= picture.top && y + r <= picture.bottom;
      const outside = x + r <= picture.left + 0.01 || x - r >= picture.right - 0.01 || y + r <= picture.top + 0.01 || y - r >= picture.bottom - 0.01;
      assert.ok(over ? inside : outside, `${key} on ${name}`);
      if (belongs === 'sides' || (belongs === 'rows' && SMALL.includes(key))) assert.ok(outside, `${key} on ${name} belongs into a bar`);
    }
    for (const group of [LARGE, SMALL]) assert.equal(new Set(group.map((key) => signs[key].r)).size, 1, name);
    const along = belongs === 'rows' ? 'x' : 'y', across = along === 'x' ? 'y' : 'x', column = ['pockets', 'plan', 'notebook'].map((key) => signs[key]);
    assert.equal(new Set(column.map((sign) => sign[across])).size, 1, name);
    assert.ok(Math.abs(column[1][along] - column[0][along] - (column[2][along] - column[1][along])) < 0.01, name);
    assert.ok(Math.abs(apart(column[0], column[1]) - apart(signs.use, signs.fire)) < 0.01, `${name}: the gaps`);
    if (belongs === 'sides') assert.equal(signs.pause.x, signs.fire.x, name);
  }
});

test('all signs and a full line of text cover at most 6 % of the picture, with the largest letters 10 %', () => {
  for (const [name, window] of Object.entries(WINDOWS)) for (const [size, most] of [[0.85, 0.06], [1, 0.06], [1.15, 0.08], [1.3, 0.1]]) {
    const all = placed(window, size), { line, picture } = all, share = (signsOver(all) + (line.over ? line.width * line.high : 0)) / (picture.width * picture.height);
    assert.ok(share <= most + 1e-9, `${name}, letters ${size}: ${(share * 100).toFixed(1)} %`);
    assert.ok(line.width / line.letters > 17, `${name}, letters ${size}: a line holds the longest name of a thing`);
    for (const { x, y, r } of [all.signs.use, all.signs.fire]) assert.ok(x - r > line.x + line.width / 2 || y - r > line.bottom || y + r < line.bottom - line.high, `${name}: the line stays clear of the thumb`);
    assert.ok(line.bottom <= window[1] - window[3], `${name}: and of the home bar`);
  }
});

test('Jhon is hardly ever behind a sign, whatever the camera; where he is, it fades', () => {
  const seen = Object.values(world.rooms).flatMap((room) => room.cameras.flatMap((one) => {
    const camera = makeCamera(one), [w, d] = room.size, places = [];
    for (let x = 0.15; x < w; x += 0.3) for (let y = 0.15; y < d; y += 0.3) {
      const at = settle(room, [x, y], 0.3);
      if (!at || Math.hypot(at[0] - x, at[1] - y) > 0.01 || !inside(at, one.zone)) continue;
      const [feet, head, side] = [[x, y, 0], [x, y, 1.9], [x + camera.right[0] * 0.4, y + camera.right[1] * 0.4, 0]].map((p) => project(camera, p));
      if (feet.depth > 0 && head.depth > 0) places.push({ left: Math.min(feet.x, head.x) - side.x + feet.x, right: Math.max(feet.x, head.x) + side.x - feet.x, top: head.y, bottom: feet.y });
    }
    return places;
  }));
  assert.ok(seen.length > 10000);
  for (const [name, window] of Object.entries(WINDOWS)) {
    const { signs, picture: { left, top, width: wide, height: high } } = placed(window);
    for (const key of ALL) {
      const { x, y, r } = signs[key];
      const hidden = seen.filter((b) => x + r > left + b.left * wide && x - r < left + b.right * wide && y + r > top + b.top * high && y - r < top + b.bottom * high).length / seen.length;
      assert.ok(hidden < (LARGE.includes(key) ? 0.025 : 0.02), `${key} on ${name}: ${(hidden * 100).toFixed(1)} %`);
    }
  }
});

test('a finger touches what is under it, also a little beside it; the line is a use while it names a thing, the free left side the stick, the free right side nothing', () => {
  const window = WINDOWS['iPhone 14 in Safari'], { signs } = placed(window), at = (x, y, shown = ALL, prompt = null) => touchedAt(x, y, signs, shown, window[0], prompt);
  for (const key of ALL) {
    const { x, y, r } = signs[key];
    assert.deepEqual([at(x, y), at(x, y + r + 4)], [key, key]);
  }
  const { x, y } = signs.notebook, prompt = { left: 340, right: 500, top: 297, bottom: 317, height: 20 };
  assert.equal(at(x, y, ALL.filter((key) => key !== 'notebook')), 'walk', 'before he has it, its place belongs to the stick');
  assert.deepEqual([at(200, 200), at(600, 100)], ['walk', null]);
  assert.deepEqual([at(420, 307, ALL, prompt), at(420, 287, ALL, prompt), at(420, 270, ALL, prompt)], ['use', 'use', 'walk'], '44 pixels high for a finger');
});

test('the paw stands in the place of the sign for loading, and the line that speaks of Olivia is the paw as well', () => {
  const { signs } = placed(WINDOWS['iPhone 14 in Safari']), prompt = { left: 340, right: 500, top: 297, bottom: 317, height: 20 }, { x, y } = signs.reload;
  assert.equal(touchedAt(x, y, signs, [...ALL, 'pet'], 844), 'pet');
  assert.deepEqual([touchedAt(420, 307, signs, ALL, 844, prompt, 'pet'), touchedAt(420, 307, signs, ALL, 844, prompt)], ['pet', 'use']);
  assert.equal(signsOver(placed(WINDOWS['iPhone SE'])), signsOver({ ...placed(WINDOWS['iPhone SE']), signs: { ...placed(WINDOWS['iPhone SE']).signs, pet: null } }), 'only one of the two is seen at a time');
});

test('the hidden help: a finger that rests, not a tap, not a mouse, not a finger that wanders', (t) => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  const listeners = {}, asked = [], send = (type, more) => listeners[type]({ pointerType: 'touch', clientX: 100, clientY: 40, ...more });
  whenHeld({ addEventListener: (type, listener) => { listeners[type] = listener; } }, () => asked.push('help'));
  const tries = { tap: [['pointerup', {}]], mouse: [], wanders: [['pointermove', { clientX: 130 }]], scrolls: [['pointercancel', {}]] };
  for (const [name, more] of Object.entries(tries)) {
    send('pointerdown', name === 'mouse' ? { pointerType: 'mouse' } : {});
    t.mock.timers.tick(200);
    for (const [type, where] of more) send(type, where);
    t.mock.timers.tick(3000);
    assert.deepEqual(asked, [], name);
  }
  send('pointerdown');
  send('pointermove', { clientX: 104 });
  t.mock.timers.tick(700);
  assert.deepEqual(asked, []);
  t.mock.timers.tick(200);
  assert.deepEqual(asked, ['help']);
});

test('every hint of the rules has six words at the most, in both languages, and stands at its sign', () => {
  const spanish = JSON.parse(readFileSync(new URL('../web/data/ui.es.json', import.meta.url), 'utf8')), { signs, rest } = placed(WINDOWS['iPhone SE']);
  assert.deepEqual(Object.keys(SAYS).sort(), Object.keys(HINTS).sort());
  for (const [name, [sign, text]] of Object.entries(SAYS)) {
    assert.ok({ ...signs, rest }[sign], name);
    for (const words of [text, spanish[text]]) assert.ok(words.split(' ').length <= 6, words);
    assert.doesNotMatch(`${text} ${spanish[text]}`, /press|pulsa/i, name);
  }
  assert.equal(hint('back', FINGERS), '', 'in the menus one taps what one means');
  assert.deepEqual([hint('use'), hint('fire')], ['E', 'Left mouse or Space'], 'the keyboard is as it was');
});

test('in a fight only aiming, shooting and breaking free are explained, and always the next step', () => {
  const calm = { calm: true, aims: false, empty: false, held: false }, fight = { ...calm, calm: false };
  for (const name of Object.keys(SAYS)) assert.equal(sayFor(name, fight) !== null, ['aim', 'fire', 'free'].includes(name), name);
  assert.equal(sayFor('fire', fight).text, 'Tap to shoot');
  assert.equal(sayFor('fire', { ...fight, aims: true }).text, 'Let go to shoot');
  assert.equal(sayFor('reload', calm), null, 'the sign for it is not there yet');
  assert.equal(sayFor('reload', { ...calm, empty: true }).sign, 'fire');
  assert.deepEqual([sayFor('aim', { ...fight, held: true }), sayFor('free', { ...fight, held: true }).sign, sayFor(null, calm)], [null, 'use', null]);
});

test('the light level comes by itself on a telephone and on a tablet that may be short of memory, and never on a computer', () => {
  for (const [device, level] of [[{ coarse: true, side: 390 }, 'light'], [{ coarse: true, side: 412, memory: 8 }, 'light'], [{ coarse: true, side: 810 }, 'light'], [{ coarse: true, side: 800, memory: 4 }, 'light'],
    [{ coarse: true, side: 800, memory: 8 }, 'full'], [{ coarse: false, side: 900 }, 'full'], [{ coarse: false, side: 500, memory: 4 }, 'full']]) {
    assert.equal(suits(device), level, JSON.stringify(device));
    assert.deepEqual(levelFor('auto', device), LEVELS[level]);
    assert.deepEqual([levelFor('full', device), levelFor('light', device)], [LEVELS.full, LEVELS.light], 'the setting wins');
  }
  assert.notEqual(levelFor('light'), LEVELS.light, 'a copy, because it may change while the game runs');
});

test('a telephone that cannot keep up draws fewer lines, step by step and not without end; pauses and hitches do not count', () => {
  const asked = [], level = { lines: 720 }, pace = createPace((lines) => { asked.push(lines); level.lines = lines; });
  for (let i = 0; i < 600; i++) pace(1 / 60, level);
  for (let i = 0; i < 900; i++) pace(i % 30 ? 1 / 60 : 0.1, level);
  for (let i = 0; i < 600; i++) pace(0, level);
  assert.deepEqual(asked, []);
  for (let i = 0; i < 2000; i++) pace(1 / 20, level);
  assert.deepEqual(asked, [576, 461, 432]);

  const crawling = [], weak = createPace((lines) => crawling.push(lines));
  for (let i = 0; i < 90; i++) weak(0.1, { lines: 720 });         // main.js never gives more than this
  assert.deepEqual(crawling, [576], 'the weakest of all needs it most');
});
