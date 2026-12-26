/** "What now?": every goal and every step of the case has its three steps in every language, they follow what he has done, they are true, and old
 *  saves go on. Then Jhon's sketchbook, and the floor plan. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import './dom.js';
import { STANDARD } from '../web/js/gamepad.js';
import { LANGUAGES, loadTexts, speak, t } from '../web/js/i18n.js';
import { hint } from '../web/js/prompts.js';
import { saves } from '../web/js/save.js';
import { clue, ruledOut } from '../web/js/sim/case.js';
import { namesLeft, struckOut } from '../web/js/sim/evidence.js';
import { askHelp, find, NIGHT, opened, PARTS, RING, STEPS, tasks, wayTo } from '../web/js/sim/help.js';
import { createHelp } from '../web/js/ui/help.js';
import { HEADS, MEANING, OPTIONAL, PRESS, SPOTS, TASKS } from '../web/js/ui/helpwords.js';
import { createNav } from '../web/js/ui/nav.js';
import { createMap } from '../web/js/ui/map.js';
import { createNotebook } from '../web/js/ui/notebook.js';
import { SHEETS } from '../web/js/ui/plan.js';
import { PLACES, SIGNS, signOver } from '../web/js/ui/signs.js';
import { makeCamera, project } from '../web/js/view/camera.js';
import { Asker } from './asker.js';
import { Bot } from './bot.js';
import { arranged, checkSaved, createGame, hold, playToTheEnd, press, thingIn, types, world } from './driver.js';

globalThis.CSS ??= { escape: String };
const file = (path) => readFileSync(new URL(`../${path}`, import.meta.url), 'utf8');
const TRANSLATIONS = LANGUAGES.map(([id]) => id).filter((id) => id !== 'en').map((id) => [id, JSON.parse(file(`web/data/ui.${id}.json`))]);
await loadTexts(world, async (path) => JSON.parse(file(`web/${path}`)));

const flags = (...names) => Object.fromEntries(names.map((name) => [name, true]));
/** All flags that belong to the goals before this one. */
const upTo = (until) => flags(...world.goals.slice(0, world.goals.findIndex((goal) => goal.until === until)).map((goal) => goal.until));
/** What he can get on with; a black slip goes by the name of its task. */
const nameOf = ({ id, thing }) => (thing.step ? 'slip' : id);
const now = (state) => tasks(world, state).map(nameOf).join();
const inEach = (play) => { for (const [language] of LANGUAGES) { speak(language); try { play(language); } finally { speak('en'); } } };

/** The help on the screen. ask(): presses the sign of the next step. texts(): what stands under each open step. heard: the papers and sounds it asked for. */
function shown(state, controller = null) {
  const heard = [], tell = (what) => { heard.push(what); };
  const help = createHelp({ world, act: ({ id }) => askHelp(state, id), close() {}, read: tell, sound: tell, hint: (action) => hint(action, controller) });
  help.open(state);
  const part = (name) => help.el.all((el) => el.className.split(' ').includes(name));
  /** Turns to one of the other things that he can do, by the signs at the foot. */
  const turnTo = (id) => { const at = tasks(world, state).findIndex((task) => nameOf(task) === id); if (at > 0) part('sign').slice(1 - tasks(world, state).length)[at - 1].click(); };
  return { help, heard, part, turnTo, ask: () => document.activeElement.click(), texts: () => part('help-step').map((step) => step.children.slice(1).map((el) => el.textContent).join(' ')),
    rows: () => part('help-answer')[0].children.map((row) => row.children.map((el) => el.textContent)) };
}
/** One state for each thing there is to do, taken from a whole game in which he does all of it. */
const moments = {};
const whole = playToTheEnd(new Asker(4, { ending: 'midnight', skill: 'steady', early: true }), 4, { watch(state) {
  if (state.mode === 'play') for (const task of tasks(world, state)) moments[nameOf(task)] ??= structuredClone(state);
} });

test('every goal has its parts, every part its place in the world and its words', () => {
  assert.deepEqual(Object.keys(PARTS), world.goals.map(({ until }) => until));
  const all = [...Object.values(PARTS).flat(), RING, ...NIGHT];
  for (const { id, at } of all) assert.ok(find(world, at), `${id}: ${at}`);
  assert.deepEqual(Object.keys(TASKS).sort(), [...all.map(({ id }) => id), 'slip'].sort());
  assert.deepEqual(Object.keys(MEANING).sort(), Object.keys(world.puzzles).sort());
  assert.deepEqual(Object.keys(SPOTS).sort(), Object.values(world.puzzles).flatMap(({ clues }) => clues).sort());
  assert.equal(whole.state.ending, 'midnight');
  assert.deepEqual(Object.keys(moments).sort(), Object.keys(TASKS).sort(), 'a whole game comes past every part');
});

test('every step says something in every language, with no name left open, on the keyboard and on the controller', () => {
  const gun = { type: 'flare_gun' }, all = { office_pistol: true, gallery_flare_gun: true }, cases = [{ taken: {}, inventory: [] }, { taken: all, inventory: [gun] }];
  const texts = [PRESS, OPTIONAL, ...Object.values(HEADS).flat(), ...Object.values(SPOTS), ...Object.values(PLACES), ...Object.values(MEANING).flat(),
    ...Object.values(TASKS).flatMap(({ what, how }) => [what, how]).flatMap((words) => (typeof words === 'function' ? cases.flatMap(words) : words))].filter((text) => text && !/^\{\w+\}$/.test(text));
  for (const [id, ui] of TRANSLATIONS) for (const text of texts) assert.ok(ui[text] && ui[text] !== text, `${id}: ${text}`);
  const pages = Object.fromEntries(LANGUAGES.map(([id]) => [id, []]));
  inEach((language) => {
    for (const [id, moment] of Object.entries(moments)) for (const controller of [null, { layout: STANDARD, printed: STANDARD }]) {
      const page = shown(structuredClone(moment), controller);
      page.turnTo(id);
      for (let step = 0; step < STEPS; step++) {
        assert.equal(page.texts().length, step, `${id}: one press for one step`);
        page.ask();
      }
      assert.equal(page.texts().length, STEPS);
      for (const text of page.texts()) {
        assert.ok(text.trim().length > 8, `${id}: ${text}`);
        assert.doesNotMatch(text, /[{}]|undefined|null|NaN/, id);
      }
      pages[language].push(page.texts());
    }
  });
  for (const [id] of TRANSLATIONS) pages.en.forEach((page, i) => page.forEach((text, step) => assert.notEqual(text, pages[id][i][step])));
});

test('the help follows what he has done', () => {
  const at = (until, change = () => {}) => arranged((s) => { s.flags = { ...s.flags, ...upTo(until) }; change(s); });
  assert.equal(now(arranged()), 'phone');
  assert.equal(now(at('gallery_key_taken')), 'locker_key');
  assert.equal(now(at('gallery_key_taken', (s) => { s.taken.kitchen_freezer_key = true; s.keyItems = ['freezer_key']; })), 'locker');
  assert.equal(now(arranged((s) => { s.flags.gallery_key_taken = true; })), 'barometers', 'also if he never answered the telephone');
  assert.equal(now(at('fuse_taken')), 'fuse');
  assert.equal(now(at('escaped')), 'escape');
  assert.equal(now(at('pump_on')), 'pump');
  assert.equal(now(at('flask_filled')), 'valves,lift', 'with the pump the lift runs');
  assert.equal(now(at('pool_drained')), 'crust,lift');
  assert.equal(now(at('pool_drained', (s) => { s.doors.treatment_baths = true; })), 'bells,lift');
  assert.equal(now(at('rescued')), 'christoph,ring,lift');
  assert.equal(now(at('rescued', (s) => { s.flags.ring_found = true; })), 'christoph,lift');
  assert.equal(now(at('rescued', (s) => { s.flags.case_solved = true; })), 'christoph,ring', 'and nothing of the case once it is solved');
  assert.equal(now(at('car_started')), 'desk,ring,lift', 'the ring can still be found together');
  assert.equal(now(at('car_ready')), 'hold', 'but not once the door is shut');
  assert.equal(now(at('boarded')), 'board');
  const read = shown(at('flask_filled', (s) => { s.room = 'treatment'; s.notes = ['standing_order']; }));
  read.ask(); read.ask();
  assert.match(read.texts()[1], /read$/);
});

test('the solutions shown are those of world.json: entered as they stand there, they solve the puzzles', () => {
  inEach(() => {
    for (const [id, { kind, labels, marks, solution }] of Object.entries(world.puzzles)) {
      const state = arranged((s) => { Object.assign(s, { mode: 'puzzle', puzzle: id, enemies: [] }); }), page = shown(state);
      for (let step = 0; step < STEPS; step++) page.ask();
      const rows = page.rows();
      if (kind === 'bells') {
        assert.deepEqual(rows.map(([, name]) => labels.indexOf(name)), solution);
        for (const [, name] of rows) press(state, { ui: { cmd: 'strike', index: labels.indexOf(name) } });
      } else {
        const entered = rows.map(([, value]) => (marks ? marks.indexOf(value) : Number.parseInt(value, 10)));
        assert.deepEqual([rows.map(([name]) => name), entered], [labels, solution]);
        entered.forEach((value, index) => press(state, { ui: { cmd: 'set', index, value } }));
        press(state, { ui: { cmd: 'confirm' } });
      }
      assert.equal(state.puzzles[id].solved, true, id);
      const goal = [...Object.values(PARTS).flat(), ...NIGHT].find((part) => part.id === id), before = shown(structuredClone(moments[goal.id]));
      before.turnTo(id);
      for (let step = 0; step < STEPS; step++) before.ask();
      assert.deepEqual(before.rows(), rows, 'the same in the pause screen');
    }
  });
});

test('the order of the bells also holds for whoever has struck some before he asks, or has just got it wrong', () => {
  const { solution } = world.puzzles.bells, strike = (state, index) => press(state, { ui: { cmd: 'strike', index } });
  for (const before of [[1], [1, 0, 2], [1, 1, 1, 1], [0, 3]]) {
    const state = arranged((s) => { Object.assign(s, { mode: 'puzzle', puzzle: 'bells', enemies: [] }); });
    for (const bell of before) strike(state, bell);
    askHelp(state);
    for (const bell of solution) strike(state, bell);
    assert.equal(state.puzzles.bells.solved, true, `after ${before}`);
  }
});

test('the help speaks of the flare gun and the pistol only as he has them or not', () => {
  const text = (id, taken, inventory = []) => {
    const page = shown({ ...structuredClone(moments[id]), taken, inventory });
    for (let step = 0; step < STEPS; step++) page.ask();
    return page.texts().join(' ');
  };
  assert.match(text('desk', {}), /Take the flare gun along/);
  assert.doesNotMatch(text('desk', { gallery_flare_gun: true }), /Take the flare gun along/);
  assert.doesNotMatch(text('hold', {}, [null]), /signal flare/);
  assert.match(text('hold', {}, [null, { type: 'flare_gun', count: 1, loaded: 1 }]), /signal flare/);
  assert.match(text('barometers', {}), /pistol still lies/);
  assert.doesNotMatch(text('barometers', { office_pistol: true }), /pistol still lies/);
});

test('what is said about the clues stands in the papers', () => {
  const { puzzles: { barometers, valves }, notes } = world, page = (id, i) => notes[id].pages[i];
  assert.ok(page('diary', 0).startsWith('28 December') && page('diary', 0).includes(`all three stood at ${barometers.marks[3]}`));
  assert.match(page('diary', 1), /^30 December.*valley glass has dropped one mark, the house glass two, the summit glass three/s);
  assert.deepEqual(barometers.solution, [3 - 1 + 1, 3 - 2, 3 - 3]);
  assert.equal(valves.solution.reduce((sum, turns, i) => sum + turns * valves.temps[i], 0) / valves.total, valves.target);
  assert.ok(valves.solution[1] > valves.solution[0] + valves.solution[2], 'mostly tepid return');
});

/** Has a camera so much of the sign over a door in its picture that it can be read? The size is that of plate() in src/props_doors.py. */
function readable({ cameras }, { to, style, pos: [x, y], yaw }) {
  const half = 0.041 * SIGNS[to].length + 0.09, low = { wood: 2.71, double: 2.86 }[style] ?? 2.62, grid = [];
  for (let i = -10; i <= 10; i++) for (const z of [0.01, 0.05, 0.09, 0.13, 0.16]) grid.push([x - Math.sin(yaw) * half * i / 10, y + Math.cos(yaw) * half * i / 10, low + z]);
  return cameras.some((camera) => {
    const view = makeCamera(camera), inside = grid.map((point) => project(view, point)).filter((at) => at.depth > 0 && at.x > 0 && at.x < 1 && at.y > 0 && at.y < 1).map((at) => at.x * 1280);
    return inside.length > grid.length / 3 && Math.max(...inside) - Math.min(...inside) > 24;
  });
}

test('the signs are those of the pictures; a door whose sign no camera shows has its place instead, or is the only door of its room', () => {
  const written = file('src/props_doors.py').match(/SIGNS = \{([^}]*)\}/)[1];
  assert.deepEqual(Object.fromEntries([...written.matchAll(/"(\w+)": "([^"]+)"/g)].map(([, room, sign]) => [room, sign.toUpperCase()])), SIGNS);
  assert.match(file('src/sets.py'), /if h > 3\.1 and not lit:\s+props_doors\.sign\(k, x\)/, 'signs.js hangs them up by the same rule');
  assert.match(file('src/props_doors.py'), /if door\["to"\] and door\["style"\] != "lift":\s+plate/, 'and the lift has a sign of its own');
  for (const [id, room] of Object.entries(world.rooms)) for (const door of room.doors.filter(({ to }) => to)) {
    const sign = signOver(room, door), pipes = ['treatment_boiler', 'treatment_baths'].includes(door.id);       // they hang in front of these two
    if (!sign && !(door.id in PLACES)) assert.equal(room.doors.length, 1, id);
    else if (sign !== 'AUSGANG') assert.equal(Boolean(sign), readable(room, door) && !pipes, door.id);
  }
  assert.deepEqual(Object.keys(PLACES).filter((id) => !find(world, id)), []);
  assert.equal(signOver(world.rooms.boiler, thingIn('boiler', 'boiler_kitchen')), 'AUSGANG');
  assert.equal(signOver(world.rooms.lobby, thingIn('lobby', 'lobby_dining')), 'SPEISESAAL');
});

test('from every room there is a way by doors that he can open, all through the game', () => {
  let last = '', ways = 0;
  playToTheEnd(new Bot(3, { ending: 'ring', skill: 'clumsy' }), 3, { watch(state) {
    const key = `${state.room} ${now(state)} ${Object.values(state.doors).filter(Boolean).length} ${state.keyItems}`;
    if (key === last || state.mode === 'dead') return;
    last = key;
    for (const { room } of tasks(world, state)) for (const from of state.finale ? [state.room] : new Set([...state.visited, state.room])) {
      const doors = wayTo(world, { ...state, room: from }, room);
      doors.forEach((door, i) => assert.equal(door.to, doors[i + 1] ? find(world, doors[i + 1].id).room : room));
      if (doors.length) assert.equal(find(world, doors[0].id).room, from);
      ways++;
    }
  } });
  assert.ok(ways > 100);
});

test('the way keeps out of the room where Herr Glocke is, unless there is no other', () => {
  let fled = null;
  playToTheEnd(new Bot(5), 5, { watch(state) { if (state.flags.escaped) fled ??= structuredClone(state); } });
  const way = (state, to = 'treatment') => wayTo(world, state, to).map(({ to: room }) => room).join();
  assert.deepEqual([fled.room, fled.stalker.room, now(fled)], ['kitchen', 'boiler', 'pump']);
  assert.equal(way(fled), 'dining,lobby,gallery,treatment');
  const page = shown(structuredClone(fled));
  page.ask();
  assert.ok(!page.texts()[0].includes('AUSGANG'));
  assert.equal(way({ ...fled, stalker: { ...fled.stalker, phase: 'absent' } }), 'boiler,treatment', 'without him the shortest way');
  assert.equal(way({ ...fled, doors: { ...fled.doors, lobby_gallery: false } }), 'boiler,treatment', 'the only way');
  assert.equal(way(fled, 'boiler'), 'boiler', 'where the goal is, he has to go');
});

test('in a puzzle LB opens the papers that he has read, as the help says there', () => {
  const pad = { layout: STANDARD, printed: STANDARD };
  const inside = (notes) => { const page = shown(arranged((s) => { Object.assign(s, { mode: 'puzzle', puzzle: 'barometers', notes }); }), pad); page.ask(); return page; };
  const none = inside(['cook_note']), one = inside(['cook_note', 'diary']);
  assert.doesNotMatch(none.texts()[0], /LB/);
  assert.match(one.texts()[0], /press LB/);
  assert.deepEqual([none, one].map((page) => [page.help.on('tab'), page.heard]), [[true, ['ui_error']], [true, [['diary']]]]);
  assert.equal(shown(arranged()).help.on('tab'), false, 'nothing of the kind outside');
});

test('opened steps stay open for their task, are saved, and the next task begins closed', () => {
  const state = arranged();
  shown(state).ask();
  assert.deepEqual([opened(state, 'phone'), opened(state, 'locker_key')], [1, 0]);
  const later = checkSaved(state);
  assert.equal(shown(later).texts().length, 1);
  later.flags.call_1 = true;
  assert.equal(shown(later).texts().length, 0);
  askHelp(later, 'puzzle:bells');
  assert.equal(opened(later, 'bells'), 0, 'a hint of the puzzle opens nothing else');
  askHelp(later, 'puzzle:bells');
  askHelp(later, 'puzzle:bells');
  assert.equal(opened(later, 'bells'), STEPS, 'but whoever knows the solution need not ask for it twice');
});

test('the floor plan frames the room of the goal, also one he has never been in', () => {
  const map = createMap({ world, open() {}, hint }), plan = () => map.el.all((el) => el.tag === 'svg')[0].markup;
  const { at, floor } = world.rooms.kitchen.plan, [w, d] = world.rooms.kitchen.size;
  const state = arranged((s) => { Object.assign(s.flags, upTo('gallery_key_taken')); });
  assert.deepEqual([state.visited, floor], [['lobby'], 0]);
  map.draw(state);
  assert.ok(plan().includes(`<rect class="m-goal" x="${at[0] - 0.5}" y="${-(at[1] + d) - 0.5}" width="${w + 1}" height="${d + 1}"`));
  assert.ok(plan().includes('>Kitchen<'), 'with its name');
  assert.equal(plan().split('m-goal').length, 2, 'one room only');
  const sheets = () => map.el.all((el) => el.tag === 'button' && el.dataset.key?.startsWith('sheet-'));
  for (const [id, moment] of Object.entries(moments)) {
    map.draw(moment);
    const upstairs = moment.visited.some((room) => types.ACT2_ROOMS.includes(room)), here = types.ACT2_ROOMS.includes(moment.room);
    assert.equal(sheets().length, upstairs ? 2 : 0, `${id}: a second sheet only once he has been upstairs`);
    assert.equal(sheets().findIndex((el) => el.attributes['aria-pressed'] ?? el['aria-pressed']), upstairs ? Number(here) : -1, 'it opens where he is');
    if (upstairs) sheets()[0].click();
    assert.equal(plan().split('m-goal').length, 2, id);
    if (!upstairs) continue;
    sheets()[1].click();
    assert.ok(!plan().includes('m-goal'), `${id}: no mark for the case, which he has not asked about`);
  }
});

test('the two sheets of the floor plan: every room on one of them, none over another, and both ends of every stair', () => {
  const map = createMap({ world, open() {}, hint }), state = arranged((s) => { s.visited = Object.keys(world.rooms); }), letters = {};
  map.draw(state);
  for (const [i, sheet] of SHEETS.entries()) {
    map.el.all((el) => el.tag === 'button' && el.dataset.key?.startsWith('sheet-'))[i].click();
    const { markup } = map.el.all((el) => el.tag === 'svg')[0], [left, top, wide, high] = sheet.box;
    const boxes = [...markup.matchAll(/m-fill" x="(\S+)" y="(\S+)" width="(\S+)" height="(\S+)"/g)].map((found) => found.slice(1).map(Number));
    assert.equal(boxes.length, Object.keys(world.rooms).filter(sheet.holds).length);
    boxes.forEach(([x, y, w, h], a) => {
      assert.ok(x > left && y > top && x + w < left + wide && y + h < top + high, `${sheet.id}: ${[x, y, w, h]} lies on the slate`);
      for (const [x2, y2, w2, h2] of boxes.slice(a + 1)) assert.ok(x + w <= x2 + 0.01 || x2 + w2 <= x + 0.01 || y + h <= y2 + 0.01 || y2 + h2 <= y + 0.01, `${sheet.id}: ${[x, y]} over ${[x2, y2]}`);
    });
    for (const [, letter] of markup.matchAll(/m-stair"[^>]*>(\w)</g)) letters[letter] = (letters[letter] ?? 0) + 1;
  }
  assert.deepEqual(letters, { A: 2, B: 2, C: 2, D: 2, E: 2, F: 2 });
});

/** The sketchbook on the screen, with what it has sounded and asked for. */
function leafed(state, controller = null) {
  const heard = [], book = createNotebook({ world, close: () => heard.push('closed'), open: (name) => heard.push(name), sound: (name) => heard.push(name), hint: (action) => hint(action, controller) });
  book.open(state);
  const part = (name) => book.el.all((el) => el.className.split(' ').includes(name) && !el.className.includes('nb-leaf'));
  const page = () => part('nb-page')[0], words = () => page().textContent, press = () => document.activeElement.click();
  /** The names that are struck out, and the one that glows, as they stand on the page. */
  const names = (mark) => part('sk-option').filter((row) => row.classList.contains(mark)).map((row) => row.all((el) => el.tag === 'b')[0].textContent);
  return { book, heard, part, page, words, press, names, later: (seconds) => { for (let i = 0; i < seconds * 10; i++) book.sync(state, 0.1); } };
}
const DEDICATION = 'To the world you may be one person; but to one person you may be the world.';
const upstairs = (found = 0, change = () => {}) => arranged((s) => {
  s.visited.push('corridor');
  s.case.found = Object.keys(s.case.spots).slice(0, found);
  s.journal = ['visited:corridor', ...s.case.found.map((fact) => `slip:${fact}`)];
  s.notebook = { fresh: [], struck: [] };
  change(s);
}, 5);

test('the sketchbook: the dedication at the very first opening, in English in every language, and later by turning back', () => inEach(() => {
  const first = upstairs(0, (s) => { s.notebook.fresh = ['visited:corridor']; });
  assert.equal(world.notebook.dedication, DEDICATION);
  assert.equal(leafed(first).words(), `${DEDICATION}C.`);
  const { book, words } = leafed(upstairs());
  assert.ok(!words().includes(DEDICATION), 'a later opening does not begin there again');
  book.on('left');
  assert.ok(words().startsWith(t('How it is solved')), 'back from the evidence comes to the page that explains it');
  book.on('left');
  assert.equal(words(), `${DEDICATION}C.`);
}));

test('the evidence: nine places, filled or empty, how many, and never where the others lie', () => inEach(() => {
  for (const count of [0, 4, 9]) {
    const { part, words } = leafed(upstairs(count));
    assert.deepEqual([part('sk-place').length, part('empty').length], [9, 9 - count]);
    assert.ok(words().includes(t('{count} of {all} black slips', { count, all: 9 })));
    for (const { step } of world.case.spots) assert.ok(!words().includes(step), step);
  }
  const { words } = leafed(upstairs(0, (s) => { s.journal = []; }));
  for (const { name } of Object.values(world.rooms)) assert.ok(!words().includes(name), `${name} is not named`);
}));

test('the case: what the evidence rules out is struck out, each with its reason, and only the one that is left glows', () => inEach(() => {
  for (const count of [0, 1, 5, 9]) {
    const state = upstairs(count), { book, names, part } = leafed(state), left = namesLeft(world, state);
    book.on('tab');
    assert.equal(part('sk-option').length, 18);
    const all = world.case.columns.flatMap(({ id, options }) => options.map((one) => ({ ...one, open: left[id].includes(one.id), only: left[id].length === 1 })));
    assert.deepEqual(names('out'), all.filter(({ open }) => !open).map(({ name }) => name));
    assert.deepEqual(names('glow'), all.filter(({ open, only }) => open && only).map(({ name }) => name));
    for (const row of part('out')) assert.ok(row.all((el) => el.tag === 'small')[0].textContent, 'with the reason');
  }
}));

test('a slip that he finds: it lies there word for word, one press each enters it, strikes out and closes, and one button closes at any time', () => {
  const state = upstairs(1, (s) => { s.notebook.fresh = [`slip:${s.case.found.at(-1)}`]; }), { heard, part, words, press, names, later } = leafed(state);
  const [fact] = world.case.facts.filter(({ id }) => id === state.case.found[0]), told = [fact.yes, fact.no].find(({ text }) => words().includes(text.split('\n')[0]));
  assert.ok(told && words().includes(told.means));
  press();
  assert.equal(part('waiting').length, 1, 'the place is empty before he draws');
  later(1);
  assert.deepEqual([part('waiting').length, part('now').length, heard.at(-1)], [0, 1, 'notebook_write']);
  press();
  assert.deepEqual(names('out'), [], 'nothing struck out yet');
  later(6);
  const out = Object.values(namesLeft(world, state)).flat().length;
  assert.equal(names('out').length, 18 - out);
  assert.equal(heard.filter((name) => name === 'notebook_strike').length, 18 - out);
  press();
  assert.equal(heard.at(-1), 'closed');
});

test('a slip that rules out nothing new: after its place the notebook only wants to be closed', () => {
  const lit = (s) => { s.case.lit = ['who', 'tool', 'place']; Object.assign(s.case.rings, s.case.answer); s.notebook.fresh = [`slip:${s.case.found.at(-1)}`]; };
  const { press, page, heard } = leafed(upstairs(9, lit));
  press(); press(); press();               // the slip, its place at once, and out
  assert.ok(page().className.includes('nb-evidence'));
  assert.equal(heard.at(-1), 'closed');
});

test('who is in a hurry has everything written at once, and nothing is lost', () => {
  const state = upstairs(9, (s) => {
    const last = s.case.found.at(-1), ruled = ruledOut(world, [clue(world, s.case, last)]);     // what a slip of Relaxed has struck out, as takeSlip() does
    s.notebook = { fresh: [`slip:${last}`], struck: Object.entries(ruled).flatMap(([column, options]) => Object.keys(options).map((option) => ({ column, option, fact: last }))) };
    s.case.marks = Object.fromEntries(Object.entries(struckOut(world, s)).map(([column, options]) => [column, Object.keys(options)]));
    s.difficulty = 'relaxed';
  }), { press, names, book, later } = leafed(state);
  press(); press(); press();               // the slip, its place at once, the case
  assert.ok(names('glow').length < 3 || names('out').length < 15);
  assert.equal(book.back(), true, 'back first finishes what is being written');
  assert.deepEqual([names('glow').length, names('out').length], [3, 15]);
  assert.equal(book.back(), false, 'and then leads out');
  later(3);
  assert.deepEqual([names('glow').length, names('out').length], [3, 15]);
});

test('when the language changes, the open sketchbook is drawn again', () => {
  const state = upstairs(9), { book, words } = leafed(state);
  book.on('tab');
  try {
    for (const [language, title] of [['es', 'Con qu\u00e9'], ['de', 'Womit'], ['en', 'With what']]) {
      speak(language);
      book.sync(state, 0);
      assert.ok(words().includes(title), words());
    }
  } finally { speak('en'); }
});

test('the signs of the sketchbook name the buttons that he has, and a slip can be read again', () => {
  const pad = { layout: STANDARD, printed: STANDARD }, state = upstairs(2), signs = (controller) => leafed(state, controller).part('sign-hint').map((el) => el.textContent);
  assert.deepEqual(signs(null), ['Q', 'N']);
  assert.deepEqual(signs(pad), ['RB', 'LB']);
  const { part, book, heard } = leafed(state);
  part('sk-place').find((el) => !el.classList.contains('empty')).click();
  assert.equal(part('black-slip').length, 1);
  assert.equal(book.back(), true);
  assert.equal(part('sk-place').length, 9);
  book.on('help');
  assert.equal(heard.at(-1), 'help');
});

test('saves of the version before the help load, keep their progress, get help at once and can be finished', (t) => {
  const { commit, saves: old } = JSON.parse(file('tests/oldsaves.json')), kept = new Map(), { localStorage: others } = globalThis;
  t.after(() => { globalThis.localStorage = others; });          // the tests may share a process
  assert.match(commit, /^[0-9a-f]{7}$/);
  assert.equal(types.STATE_VERSION, 2);
  globalThis.localStorage = { getItem: (key) => kept.get(key) ?? null, setItem: (key, value) => kept.set(key, String(value)) };
  const wanted = ['locker_key', 'locker', 'pump', 'christoph,ring,lift'];
  old.forEach(({ name, savedAt, state: before }, i) => {
    assert.ok(!('help' in before), 'written by the old version');
    kept.clear();
    kept.set('nebelquell.save.auto', JSON.stringify({ savedAt, state: before }));
    const state = saves.latest();
    assert.deepEqual(state, before, name);
    assert.equal(now(state), wanted[i], name);
    assert.equal(shown(state).texts().length, 0);
    const first = checkSaved(state), page = shown(checkSaved(state));
    for (let step = 0; step < STEPS; step++) page.ask();
    assert.equal(page.texts().length, STEPS, name);
    press(first);
    for (const field of ['flags', 'taken', 'keyItems', 'notes', 'visited', 'doors', 'puzzles', 'inventory', 'storage', 'room', 'difficulty']) assert.deepEqual(first[field], before[field], `${name}: ${field}`);
    const { state: end } = playToTheEnd(new Bot(i + 1, { ending: 'ring' }), i + 1, { from: saves.latest() });
    assert.equal(end.ending, 'ring', name);
  });
  const older = createGame(world, 1);
  delete older.hints;
  assert.equal(now(older), 'phone', 'and those from before there were hints');
  press(older);
});

test('the help is a secret: no screen names it, and only two buttons together open it', (t) => {
  for (const name of ['puzzles', 'notebook', 'accuse', 'map', 'settings', 'hints', 'touchhud', 'touchpad']) assert.doesNotMatch(file(`web/js/ui/${name}.js`), /What now/, name);
  const { addEventListener: others } = globalThis, heard = [], on = {};
  t.after(() => { globalThis.addEventListener = others; });
  let key = null, inMenu = true;
  globalThis.addEventListener = (type, listener) => { key = listener; };
  const nav = createNav({ inMenu: () => inMenu, inSetup: () => false, pads: { read: () => ({ on }) }, onAction: (action) => { heard.push(action); return true; } });
  const press = (...buttons) => { for (const name of Object.keys(on)) delete on[name]; for (const name of buttons) on[name] = true; nav.poll(0.016); return heard.splice(0); };
  const type = (code, shiftKey = false) => { key({ code, shiftKey, preventDefault() {}, stopImmediatePropagation() {} }); return heard.splice(0); };
  assert.deepEqual([press('x'), press('x', 'lb'), press('x', 'lb'), press('lb'), press()], [[], ['help'], [], [], []], 'X first, then LB');
  assert.deepEqual([press('x', 'lb'), press()], [['help'], []], 'both at once');
  assert.deepEqual([press('lb'), press('x', 'lb'), press()], [['lb'], ['help'], []], 'LB first does what it always does');
  assert.deepEqual([type('KeyH'), type('KeyH', true)], [[], ['help']]);
  inMenu = false;
  assert.deepEqual([press('x', 'lb').includes('help'), type('KeyH', true)], [false, []], 'never while the night runs');
});
