/**
 * Opens every screen on a telephone and measures it: node tests/telephone/screens.mjs "iPhone 14 landscape" es [folder for pictures, or -] [names, with commas between]
 * Reports what is smaller than 44 pixels, off the glass, covered, cut off, hard to read, or cannot be left with a finger.
 */
import { openGame } from './kit.mjs';

/** Somebody who has been nearly everywhere and carries a bit of everything. */
const RICH = `s.visited = Object.keys(world.rooms).filter((id) => !['tower', 'ballroom'].includes(id)); s.notes = Object.keys(world.notes); s.flags.pump_on = true;
  s.inventory = [{ type: 'knife', count: 1 }, { type: 'pistol', count: 1, loaded: 3 }, { type: 'pistol_ammo', count: 12 }, { type: 'bandage', count: 1 }, { type: 'gingerbread', count: 2 }, { type: 'shotgun', count: 1, loaded: 1 }, { type: 'mender_tea', count: 1 }, null];
  s.storage = [{ type: 'shells', count: 6 }, { type: 'flares', count: 2 }, { type: 'stollen', count: 1 }]; s.tea = { herbs: { arnica: 2, sage: 1, pine_honey: 1 }, brewed: ['mender_tea'], effects: {} };
  s.keyItems = Object.keys(world.items).filter((id) => world.items[id].kind === 'key').slice(0, 7); s.player.weapon = 'pistol'; s.player.hp = 45;`;
/** What Jhon has found out: so many black slips, what they rule out struck out, and what is on the rings. fresh: the last one has just been found. */
const found = (count, more = '') => `s.case.found = world.case.facts.slice(0, ${count}).map(({ id }) => id); s.journal = ['visited:corridor', ...s.case.found.map((id) => 'slip:' + id)]; s.notebook = { fresh: [], struck: [] }; delete s.case.marks; ${more}`;
const fresh = `s.notebook.fresh = ['slip:' + s.case.found.at(-1)];`, set = `for (const { id, options } of world.case.columns) s.case.rings[id] = options[2].id;`, go = '[data-key=ok]', GO = Array(5).fill(go);      // two names are left in the notebook: take over, go on, twice; and go on from the third ring
const at = (mode, more = '') => ({ change: `s.mode = '${mode}'; ${more}` }), puzzle = (id) => at('puzzle', `s.puzzle = '${id}';`), page = (name, ...taps) => ({ command: name, taps });
/** At the Midnight Clock: he comes in, and a tap takes him to the first ring. pause: until the camera stands. */
const clock = (more, ...taps) => ({ ...at('accuse', found(6, more)), taps: ['.clock-stage', ...taps], pause: 3200 });
/** change: of the state before it is shown; show: a screen of the interface; command: of the rules; taps: what is tapped then, one after the other;
 *  pause: milliseconds until the picture stands still. */
const SCREENS = {
  title: { show: 'title' }, night: { show: 'night' }, credits: { show: 'credits' }, load: { show: 'load' }, intro: { show: 'title', intro: true, pause: 4200 },
  pause: { show: 'pause' }, settings: { show: 'settings' }, controller: { show: 'controller' }, save: { show: 'save' }, help: { show: 'help' }, solution: { show: 'help', taps: Array(3).fill('.help-steps .sign:not(:disabled)') },
  pockets: page('inventory'), papers: page('inventory', '[data-key=tab-papers]'), paper: page('inventory', '[data-key=tab-papers]', '[data-key=note-diary]'), plan: page('inventory', '[data-key=tab-plan]'), upstairs: page('inventory', '[data-key=tab-plan]', '[data-key=sheet-upper]'), plan_near: page('inventory', '[data-key=tab-plan]', '.slate'),
  dedication: { change: `s.notebook.fresh = ['visited:corridor'];`, command: 'notebook' }, evidence: { change: found(5), command: 'notebook', pause: 1500 }, case: { change: found(7), command: 'notebook', taps: ['[data-key=go]'], pause: 1500 },
  how: { change: found(2), command: 'notebook', taps: ['[data-key=before]'], pause: 1500 }, case_marked: { change: found(9, `s.case.marks = Object.fromEntries(world.case.columns.map(({ id, options }) => [id, options.slice(1, 5).map((one) => one.id)]));`), command: 'notebook', taps: ['[data-key=go]'], pause: 1500 },
  case_hard: { change: found(9, `s.difficulty = 'hard'; s.case.marks = { who: [], tool: [], place: [] };`), command: 'notebook', taps: ['[data-key=go]'], pause: 1500 },
  ...Object.fromEntries([0, 1, 2, 3, 4, 5].map((at) => [`film_${at + 1}`, { change: `s.room = 'corridor'; s.visited = ['lobby', 'corridor']; s.camera = world.rooms.corridor.cameras[0].id;`, taps: Array(at ? at + 1 : 0).fill('.intro-stage'), pause: at === 4 ? 900 : 2600 }])),
  slip: { change: found(4, fresh), command: 'notebook', pause: 3200 }, slip_case: { change: found(6, fresh), command: 'notebook', taps: Array(4).fill('[data-key=go]'), pause: 4200 },
  storage: at('storage'), stove: { ...at('stove'), taps: ['.herb:nth-child(1)', '.herb:nth-child(3)'] }, barometers: puzzle('barometers'), valves: puzzle('valves'), bells: puzzle('bells'), safe: puzzle('safe'),
  clock: { ...clock(''), taps: [], pause: 1500 }, ring: clock(''), ring_name: clock(set), clock_book: clock(set, '[data-key=notebook]'), clock_whole: clock(set, ...GO), clock_said: { ...clock(set, ...GO, go), pause: 4600 },
  clock_wrong: { ...clock(set, ...GO, go), pause: 14500 }, guestbook: at('sign'), guestbook_2: { ...at('sign'), taps: ['[data-key=yes]'] }, listen: { change: `s.room = 'room22';`, show: 'save' },
  dialogue: at('dialogue', `s.dialogue = { id: Object.keys(world.dialogue).find((id) => world.dialogue[id].lines[0].who === 'christoph'), line: 0 };`), gone: at('dead', 's.player.hp = 0;'), ending: at('ending', `s.ending = 'ring';`),
  guests: at('ending', `s.ending = 'guests';`), midnight: at('ending', `s.ending = 'midnight';`), train: { ...at('ending', `s.ending = 'midnight';`), taps: [...Array(6).fill('[data-key=more]'), '[data-key=back]'], pause: 6500 },
  terrace: { ...at('ending', `s.ending = 'midnight';`), taps: [...Array(6).fill('[data-key=more]'), '[data-key=back]', '.train-picture'], pause: 9000 },
};

/** Runs in the page. */
async function show({ change = '', show: screen, command, intro, taps = [], pause = 0, rich }) {
  const game = window.__game, wait = (ms) => new Promise((done) => setTimeout(done, ms)), { createGame, step } = await import('/js/sim/game.js');
  const idle = { move: 0, turn: 0, run: false, aim: false, fire: false, use: false, reload: false, ui: null }, state = createGame(game.world, 1, 'normal');
  step(game.world, state, idle, 1 / 60);
  while (state.mode === 'dialogue') step(game.world, state, { ...idle, ui: { cmd: 'next' } }, 1 / 60);
  new Function('s', 'world', rich + change)(state, game.world);
  if (game.state) game.state.mode = 'play';
  await wait(60);
  await game.start(state);
  await wait(120);
  if (screen) game.ui.show(screen);
  if (command) game.input.send({ cmd: command });
  if (intro) { await wait(200); document.querySelector('.title-menu [data-key="New night"]').click(); await wait(200); document.querySelector('.night-choices .sign').click(); }
  for (const what of taps) { await wait(300); document.querySelector(`.screen:not([hidden]) ${what}`)?.click(); }
  await wait(Math.max(pause, screen || command ? 500 : 700));
}

/** Runs in the page: a list of what is wrong. */
function measure() {
  const found = [], screen = [...document.querySelectorAll('.ui .screen:not([hidden])')].at(-1), taken = getComputedStyle(document.querySelector('.fingers'));
  if (!screen) return ['did not open'];
  const left = parseFloat(taken.paddingLeft) - 1, right = innerWidth - parseFloat(taken.paddingRight) + 1, off = (b) => b.left < left || b.right > right || b.top < -1 || b.bottom > innerHeight + 1;
  const parents = (el) => { const all = []; for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) all.push(p); return all; };
  const scrolls = (el) => parents(el).some((p) => /auto|scroll/.test(getComputedStyle(p).overflowY) && p.scrollHeight > p.clientHeight + 1), seen = (el) => el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
  const targets = [...(screen.querySelector('.slate.near') ?? screen).querySelectorAll('button, input, [tabindex="0"]')].filter((el) => seen(el) && !(el.matches('.knob') && screen.querySelector('.turn')));
  for (const el of targets) {
    const name = (el.getAttribute('aria-label') || el.textContent).trim().slice(0, 30), box = el.getBoundingClientRect(), whole = (el.closest('label.setting') ?? el).getBoundingClientRect();
    if (whole.width < 43.5 || whole.height < 43.5) found.push(`small: ${name} ${whole.width.toFixed()} x ${whole.height.toFixed()}`);
    if (scrolls(el)) continue;
    if (off(box)) found.push(`off the glass: ${name}`);
    const top = document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2);
    if (!el.disabled && top && !el.contains(top) && !top.contains(el)) found.push(`covered: ${name}`);
  }
  const text = document.createTreeWalker(screen, NodeFilter.SHOW_TEXT);
  for (let node; (node = text.nextNode());) {
    const el = node.parentElement, words = node.textContent.trim().slice(0, 30);
    if (!words || el.closest('svg, [hidden], .clock-ring, .nb-leaf, .sk-clue.long') || !seen(el)) continue;
    const range = document.createRange();
    range.selectNodeContents(node);
    if (parseFloat(getComputedStyle(el).fontSize) < 11.45) found.push(`hard to read: ${words}`);
    if (!scrolls(el) && off(range.getBoundingClientRect())) found.push(`cut off: ${words}`);
  }
  const paper = screen.querySelector('.nb-page:not(.nb-leaf)'), edge = paper?.getBoundingClientRect();
  for (const el of paper?.querySelectorAll('.sk-option, .sk-clue, .sk-step, .sk-place') ?? []) if (!scrolls(el) && el.getBoundingClientRect().bottom > edge.bottom + 1) found.push(`over the edge of the page: ${el.textContent.slice(0, 30)}`);
  for (const el of paper?.querySelectorAll('.sk-name, .sk-clue-text, .sk-step p') ?? []) if (seen(el) && !el.closest('.long') && el.scrollWidth > el.clientWidth + 2) found.push(`wider than its place: ${el.textContent.slice(0, 30)}`);
  const plate = screen.querySelector('.plate')?.getBoundingClientRect();
  if (plate && (plate.top < -1 || plate.bottom > innerHeight + 1)) found.push(`the plate is higher than the glass: ${Math.round(plate.height)}`);
  const leaves = /close|back|done|leave|shut|go on|more|^go$|^no$|notebook/i, itself = '.screen:has(.slate.near), .title, .intro, .talk, .train, .terrace, .accuse:not([data-scene="ring"], [data-scene="whole"])';      // these go on by themselves or with a tap anywhere
  if (!screen.matches(itself) && !targets.some((el) => !el.disabled && leaves.test(el.dataset.key ?? ''))) found.push('no way out');
  return found;
}

const [device = 'iPhone 14 landscape', language = 'en', folder = '-', only] = process.argv.slice(2), { page: tab, errors, close } = await openGame(device, language);
await tab.touchscreen.tap(300, 20);
await tab.evaluate(() => { Object.assign(window.__game.renderer, { draw() {}, enter() {}, async preload() {}, ready: () => true }); });      // only the interface is wanted, and quickly
let wrong = 0;
const wanted = Object.entries(SCREENS).filter(([name]) => !only || only.split(',').includes(name));
for (const [name, one] of wanted) {
  await tab.evaluate(show, { ...one, rich: RICH });
  if (name === 'gone' || name === 'accuse') await tab.waitForTimeout(2800);
  const found = await tab.evaluate(measure);
  wrong += found.length;
  if (found.length) console.log(`${name}\n  ${found.join('\n  ')}`);
  if (folder !== '-') await tab.screenshot({ path: `${folder}/${name}.png` });
}
console.log(`${device}, ${language}: ${wanted.length} screens, ${wrong} findings, ${errors.length} errors ${errors}`);
await close();
process.exitCode = wrong || errors.length ? 1 : 0;
