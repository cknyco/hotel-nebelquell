/** What stays when a night ends: the autosave of an earlier one, a new difficulty, and a death screen that is seen. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import './dom.js';
import { createGamepads } from '../web/js/gamepad.js';
import { loadSettings, saves } from '../web/js/save.js';
import { createSaves } from '../web/js/ui/saves.js';
import { createGone } from '../web/js/ui/title.js';
import { createGame, world } from './driver.js';

const kept = new Map();
globalThis.localStorage = { getItem: (key) => kept.get(key) ?? null, setItem: (key, value) => kept.set(key, String(value)) };
const night = (time, difficulty = 'normal') => ({ ...createGame(world, 1, difficulty), time });
/** The same night at another moment, or with another seed another night. */
const of = (seed, time) => ({ ...createGame(world, seed, 'normal'), time });
let clock = 1000;
Date.now = () => clock++;                           // no two saves in the same moment
const buttons = ({ el }) => el.all(({ tag }) => tag === 'button');

test('the first door of a new night does not cost the last one its autosave', () => {
  kept.clear();
  saves.auto(night(3590));
  saves.auto(night(3601, 'hard'));
  assert.equal(saves.before(), null, 'the same night going on moves nothing aside');
  saves.auto(night(2));
  assert.deepEqual([saves.latest().time, saves.before().state.time], [2, 3601]);
  saves.auto(night(1));
  assert.equal(saves.before().state.time, 3601, 'nor does a second look at the beginning');

  const asked = [], log = createSaves({ world, saves, act: (action) => asked.push(action), close() {} });
  log.open(null, 'load');
  const row = buttons(log).find((button) => button.textContent.includes('An earlier night'));
  row.click();
  assert.deepEqual(asked, [{ type: 'load', slot: 'before' }]);
  assert.equal(saves.load('before').difficulty, 'hard');
  log.open(night(80), 'save');
  assert.ok(!buttons(log).some((button) => button.textContent.includes('An earlier night')), 'nothing can be written over it');
});

test('whoever dies goes on from the report that he has loaded last, until something newer of that night is kept', () => {
  kept.clear();
  saves.save(0, of(1, 1500));
  saves.save(1, of(1, 1800));
  saves.auto(of(1, 2400));
  assert.equal(saves.latest().time, 2400);
  saves.goOnFrom(0);
  assert.equal(saves.latest().time, 1500, 'he dies before the first door');
  assert.deepEqual([saves.earlier().map(({ state }) => state.time), saves.list().map((one) => one?.state.time)], [[2400], [1500, 1800, undefined]], 'and what lay there is not lost');
  saves.auto(of(1, 1530));
  assert.equal(saves.latest().time, 1530);
  saves.setDifficulty('hard');
  assert.deepEqual([saves.latest().difficulty, saves.load(0).difficulty], ['hard', 'normal'], 'the report itself stays as it was written');
  saves.goOnFrom(1);
  saves.goOnFrom(0);
  assert.deepEqual([saves.latest().time, saves.earlier().length], [1500, 1], 'looking through the reports leaves nothing behind');
  saves.auto(of(2, 90));
  saves.goOnFrom('before');
  assert.deepEqual([saves.latest().time, saves.earlier().map(({ state }) => state.time)], [2400, [90, 2400]]);
});

test('every night that somebody has played stays, however many there are, each with the furthest that he has got', () => {
  kept.clear();
  for (const [seed, end] of [[1, 3000], [2, 1700], [3, 5000], [4, 200], [5, 900]]) for (const time of [80, end]) saves.auto(of(seed, time));
  assert.deepEqual(saves.earlier().map(({ state }) => state.time), [200, 5000, 1700, 3000], 'the last one first');
  assert.equal(saves.before().state.time, 200);
  saves.auto(of(6, 20));
  saves.auto(of(7, 30));
  assert.deepEqual([saves.earlier().length, saves.latest().time], [5, 30], 'but not one in which he has only looked in');
  const asked = [], log = createSaves({ world, saves, act: (action) => asked.push(action), close() {} });
  log.open(null, 'load');
  const rows = buttons(log).filter((button) => button.textContent.includes('An earlier night'));
  assert.equal(rows.length, 5);
  for (const row of rows) row.click();
  assert.deepEqual(asked.map(({ slot }) => saves.load(slot).time), [900, 200, 5000, 1700, 3000]);
  for (const { slot } of saves.earlier()) { saves.goOnFrom(slot); saves.auto({ ...saves.latest(), time: saves.latest().time + 10 }); }
  assert.deepEqual(saves.earlier().map(({ state }) => state.time).sort((a, b) => a - b), [210, 910, 1710, 3000, 5010], 'the same places, further on; the last of them is still being played');
  assert.equal(saves.latest().time, 3010);
});

test('saves of 24 December, which know no slips, are nights of their own and never written over by another one', () => {
  kept.clear();
  const old = (seed, time) => { const { case: _, ...state } = of(seed, time); return state; };
  kept.set('nebelquell.save.before', JSON.stringify({ savedAt: 1, state: old(1, 3000) }));
  kept.set('nebelquell.save.auto', JSON.stringify({ savedAt: 2, state: old(2, 1700) }));
  saves.auto(of(3, 90));
  assert.deepEqual(saves.earlier().map(({ state }) => state.time), [1700, 3000]);
  saves.goOnFrom('before');
  saves.auto(of(1, 3030));
  assert.deepEqual([saves.latest().time, saves.earlier().map(({ state }) => state.time)], [3030, [90, 1700, 3000]], 'gone on with, it is not kept twice');
});

test('a new difficulty is also written into the save that he goes on from', () => {
  kept.clear();
  kept.set('nebelquell.save.0', JSON.stringify({ savedAt: 5, state: night(50, 'hard') }));
  kept.set('nebelquell.save.auto', JSON.stringify({ savedAt: 9, state: night(90, 'hard') }));
  saves.setDifficulty('relaxed');
  assert.deepEqual([saves.latest().time, saves.latest().difficulty, saves.load(0).difficulty], [90, 'relaxed', 'hard']);
  assert.equal(JSON.parse(kept.get('nebelquell.save.auto')).savedAt, 9, 'and it is not newer for that');
});

test('an ending once reached stays known, once each and apart from the saves', () => {
  kept.clear();
  assert.deepEqual(saves.endings(), []);
  for (const ending of ['ring', 'midnight', 'ring']) saves.finished(ending);
  assert.deepEqual(saves.endings(), ['ring', 'midnight']);
  assert.equal(saves.latest(), null);
});

test('whoever is still pressing A when he dies sees the death screen first', () => {
  kept.clear();
  saves.auto(night(100));
  const gone = createGone({ world, saves, act() {}, open() {}, toTitle() {} });
  gone.open(night(120));
  for (const action of ['ok', 'back', 'left']) assert.equal(gone.on(action), true, 'used up');
  for (let s = 0; s < 1.7; s += 0.1) gone.poll(0.1);
  assert.equal(gone.on('ok'), true);
  for (let s = 0; s < 0.3; s += 0.1) gone.poll(0.1);
  assert.equal(gone.on('ok'), false, 'left to index.js, which presses the sign');
  assert.equal(buttons(gone).length, 2);
  saves.save(0, night(80));
  gone.open(night(120));
  assert.equal(gone.on('ok'), true, 'every time');
  assert.equal(buttons(gone).length, 3);
});

test('a damaged save, or damaged settings, count as none; the others are still there', () => {
  kept.clear();
  kept.set('nebelquell.save.1', JSON.stringify({ savedAt: 5, state: night(70) }));
  kept.set('nebelquell.save.auto', '{"savedAt": 5, "sta');
  kept.set('nebelquell.save.0', '{"savedAt": 5}');
  kept.set('nebelquell.endings', '[');
  kept.set('nebelquell.settings', 'x');
  assert.deepEqual([saves.latest().time, saves.list().map(Boolean), saves.endings()], [70, [false, true, false], []]);
  assert.deepEqual(loadSettings({ music: 0.7 }), { music: 0.7 });
  saves.auto(night(80));
  assert.equal(saves.latest().time, 80, 'and are written over');
});

test('where nothing may be kept the title opens all the same, and the radio does not say that it has saved', (t) => {
  kept.clear();
  t.mock.method(console, 'error', () => {});
  const { getItem, setItem } = localStorage;
  localStorage.setItem = () => { throw new Error('exceeded the quota'); };
  t.after(() => Object.assign(localStorage, { getItem, setItem }));
  const log = createSaves({ world, saves, act: ({ slot }) => saves.save(slot, night(5)), close() {}, cmd() {} }), said = () => log.el.querySelector('.log-lead').textContent;
  log.open(night(5), 'save');
  buttons(log).find((button) => button.dataset.key === 'slot0').click();
  assert.match(said(), /Nothing is saved/);
  Object.assign(localStorage, { setItem });
  buttons(log).find((button) => button.dataset.key === 'slot0').click();
  assert.match(said(), /received/);

  const others = Object.getOwnPropertyDescriptor(globalThis, 'localStorage');
  Object.defineProperty(globalThis, 'localStorage', { configurable: true, get() { throw new Error('Access is denied'); } });
  try {
    assert.deepEqual([saves.latest(), saves.before(), saves.endings(), loadSettings({ music: 1 })], [null, null, [], { music: 1 }]);
    saves.setDifficulty('hard');
    assert.throws(() => saves.auto(night(1)), /denied/);
    assert.equal(createGamepads({ list: () => [] }).current, null);
  } finally { Object.defineProperty(globalThis, 'localStorage', others); }
});
