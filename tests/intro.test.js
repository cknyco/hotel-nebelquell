/** The introduction: it runs by itself; going on, back and past it, every language, the bell, and the game that begins after it. */
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { test } from 'node:test';
import './dom.js';
import { STANDARD } from '../web/js/gamepad.js';
import { LANGUAGES, loadTexts, speak } from '../web/js/i18n.js';
import { hint } from '../web/js/prompts.js';
import { seeded } from '../web/js/ui/art.js';
import { createIntro, firstRide, FIRST, PAGES, SECOND } from '../web/js/ui/intro.js';
import { guests } from '../web/js/ui/introthen.js';
import { createNight, NIGHTS } from '../web/js/ui/night.js';
import { createGame, press, world } from './driver.js';

const read = async (path) => JSON.parse(readFileSync(new URL(`../web/${path}`, import.meta.url), 'utf8'));
const TRANSLATED = { es: await read('data/ui.es.json'), de: await read('data/ui.de.json') };
await loadTexts(world, read);       // the one world of all tests: they may share a process

/** The introduction on its first page. log: everything it asked for, `closed` and `after` included. */
function begun(film, names = hint) {
  const log = [], intro = createIntro({ act: (action) => log.push(action), close: () => log.push('closed'), hint: names });
  intro.show(() => log.push('after'), film);
  const part = (name) => intro.el.all((el) => el.className.split(' ').includes(name))[0];
  const page = () => part('intro-dots').children.findIndex((dot) => dot.className === 'on');
  return { intro, log, part, page, words: () => part('intro-words').textContent.trim(), ok: () => intro.on('ok'), keys: () => part('intro-keys').children,
    named: () => intro.el.className.split(' ').includes('named'),
    /** Lets it run by itself, in frames of a tenth of a second. */
    wait(seconds) { for (let i = 0; i < Math.round(seconds * 10); i++) intro.poll(0.1); },
    /** To this page as somebody in a hurry: one press each. */
    turnTo(wanted) { while (page() < wanted) intro.on('ok'); },
    /** Runs the whole film by itself, in tenths of a second: the seconds it takes. */
    run() { let n = 0; while (!log.includes('after') && n < 1200) { intro.poll(0.1); n++; } return n / 10; } };
}
const tolls = (log) => log.filter((entry) => entry.type === 'sound');

test('it runs by itself: six pages in order, each long enough to be read twice, then the bell, its echo, and the first room', () => {
  for (const [tongue] of LANGUAGES) {
    const ui = tongue === 'en' ? {} : TRANSLATED[tongue];
    speak(tongue);
    try {
      const { intro, log, part, page, words, wait, named } = begun();
      assert.equal(PAGES.length, 6);
      PAGES.slice(0, -1).forEach(({ text, picture }, i) => {
        assert.deepEqual([page(), words()], [i, ui[text] ?? text]);
        assert.ok(part('intro-stage').lastChild.className.includes(picture.name));
        assert.ok(part('intro-stage').children.length <= 2, 'only the page before stays below');
        wait(13.9);
        assert.equal(page(), i, 'at least 14 seconds');
        let more = 0;
        for (; page() === i; more += 0.1) intro.poll(0.1);
        assert.ok(more < 3.25, `page ${i + 1} stays ${(13.9 + more).toFixed(1)} s, not longer than 17`);
        assert.match(part('intro-stage').lastChild.attributes.style, /--melt: 3\.4s/, 'and melts slowly into the next one');
      });
      wait(3.4);
      assert.equal(tolls(log).length, 0);
      wait(0.4);
      assert.equal(tolls(log).length, 1);
      wait(10);
      assert.ok(!log.includes('after'), 'the echo dies away first');
      wait(1);
      assert.deepEqual([log.at(-1), log.filter((entry) => entry === 'after').length], ['after', 1]);
      assert.equal(named(), false, 'and all the time no key is named');
      wait(30);
      assert.equal(log.at(-1), 'after', 'once');
    } finally { speak('en'); }
  }
});

test('a press goes on at once; on the last page it shows the whole text first', () => {
  const { log, page, ok } = begun();
  for (let i = 1; i < PAGES.length; i++) { ok(); assert.equal(page(), i); }
  ok();
  assert.ok(!log.includes('after'));
  ok();
  assert.equal(log.at(-1), 'after');
});

test('back goes one page back, which then waits for a button; from the first page to the choice before it, with the music of the title', () => {
  const { intro, log, page, turnTo, wait, ok, named } = begun();
  turnTo(3);
  assert.equal(intro.on('back'), false, 'left to index.js, which calls back()');
  intro.back();
  assert.equal(page(), 2);
  wait(120);
  assert.deepEqual([page(), named()], [2, true], 'nothing hurries him, and the keys stay named');
  ok();
  wait(18);
  assert.equal(page(), 4, 'after the next press it runs again');
  for (let i = 0; i < 4; i++) intro.back();
  assert.equal(page(), 0);
  intro.back();
  assert.deepEqual(log.slice(-2), ['closed', { type: 'title' }]);
  assert.ok(!log.includes('after'));
});

test('skipping leaves every page at once', () => {
  for (let i = 0; i < PAGES.length; i++) {
    const { log, turnTo, intro } = begun();
    turnTo(i);
    intro.skip();
    assert.equal(log.at(-1), 'after');
  }
});

test('the keys are named only after one has been touched, and go again', () => {
  const { intro, named, wait } = begun();
  wait(3);
  assert.equal(named(), false);
  intro.on('left');
  assert.equal(named(), true);
  wait(4.8);
  assert.equal(named(), true);
  wait(0.4);
  assert.equal(named(), false);
});

test('the mouse: the picture goes on, the signs do what they say, and then "Go on" has the focus again', () => {
  const { intro, log, part, page, keys } = begun(), [back, goOn, skip] = keys();
  part('intro-stage').click();
  assert.equal(page(), 1);
  goOn.click();
  assert.equal(page(), 2, 'a sign counts once, not for the picture as well');
  back.click();
  assert.deepEqual([page(), document.activeElement], [1, goOn]);
  for (const way of ['up', 'down', 'left', 'right']) assert.equal(intro.on(way), true, 'the stick cannot reach "Skip" by accident');
  assert.equal(document.activeElement, goOn);
  skip.focus();
  intro.on('ok');
  assert.equal(log.at(-1), 'after', 'but the Tab key can');
});

test('a finger: the first tap brings the signs, with them in sight the picture goes on, and later they go again', () => {
  const { part, page, named, wait } = begun(undefined, Object.assign(() => '', { touch: () => true }));
  part('intro-stage').click();
  assert.deepEqual([page(), named()], [0, true], 'nobody goes on by accident who only wants to see what he can do');
  part('intro-stage').click();
  assert.deepEqual([page(), named()], [1, true]);
  wait(5.2);
  assert.equal(named(), false);
});

test('one piece of music in five mixes, wind at its page, then silence, then one blow of the bell and no second one', () => {
  const { intro, log, turnTo } = begun();
  turnTo(5);
  const score = log.filter(({ type }) => type === 'score').map(({ music, ambience }) => [music, ambience]);
  assert.deepEqual(score, [['mus_intro_1', null], ['mus_intro_2', null], ['mus_intro_3', null], ['mus_intro_4', null], ['mus_intro_5', 'amb_wind'], [null, null]]);
  for (let s = 0; s < 3.4; s += 0.1) intro.poll(0.1);
  assert.equal(tolls(log).length, 0, 'music and wind need 2.5 s to die away, and then nothing is heard for a while');
  for (let s = 0; s < 9; s += 0.1) intro.poll(0.1);
  assert.deepEqual(tolls(log).map(({ name }) => name), ['intro_toll']);

  const hasty = begun();
  hasty.turnTo(5);
  hasty.intro.poll(1);
  hasty.intro.back();
  for (let s = 0; s < 10; s += 0.1) hasty.intro.poll(0.1);
  assert.equal(tolls(hasty.log).length, 0, 'whoever turns back hears none');
});

test('its sounds are there: every page mixes the same layers, in one loop, and something always sounds', async () => {
  const index = await read('assets/audio/intro/index.json'), pages = PAGES.flatMap(({ music }) => music ?? []);
  assert.deepEqual(Object.keys(index).sort(), [...pages, 'intro_toll'].sort());
  const [first, ...others] = pages.map((name) => index[name]);
  assert.ok(first.loopEnd - first.loopStart >= 90, 'long before it comes round again');
  for (const page of [first, ...others]) {
    assert.deepEqual([page.files, page.loopStart, page.loopEnd], [first.files, first.loopStart, first.loopEnd]);
    assert.equal(page.gains.length, page.files.length);
    assert.ok(page.gains.some((gain) => gain > 0));
  }
  for (const file of [...first.files, ...index.intro_toll.files]) assert.ok(existsSync(new URL(`../web/assets/audio/${file}`, import.meta.url)), file);
});

for (const [id, story, keysIn, count] of [['es', 'Cómo empezó todo', ['Volver', 'Seguir', 'Saltar'], (page) => `${page} de 6`],
  ['de', 'Wie alles anfing', ['Zurück', 'Weiter', 'Überspringen'], (page) => `${page} von 6`]]) test(`every text and label is in the language in use: ${id}`, async () => {
  const ui = TRANSLATED[id];
  speak(id);
  try {
    const { intro, part, words, keys, turnTo } = begun();
    assert.equal(document.documentElement.lang, id);
    assert.equal(intro.el.attributes['aria-label'], story);
    assert.deepEqual(keys().map((key) => key.lastChild.textContent), keysIn);
    PAGES.forEach(({ text }, i) => {
      turnTo(i);
      assert.equal(words(), ui[text]);
      assert.equal(part('intro-dots').attributes['aria-label'], count(i + 1));
    });
  } finally { speak('en'); }
});

test('its keys have names, on the keyboard and on the controller', () => {
  assert.deepEqual(['previous', 'ok', 'skip'].map((key) => hint(key)), ['\u232b', 'Enter', 'Esc']);
  assert.deepEqual(['previous', 'ok', 'skip'].map((key) => hint(key, { layout: STANDARD, printed: STANDARD })), ['B', 'A', 'Menu']);
});

test('a new night loads the first room, tells the story, and begins with the chosen difficulty', () => {
  for (const [difficulty, label] of NIGHTS) {
    const log = [];
    let after = null;
    const night = createNight({ act: (action) => log.push(action), close() {}, tell: (then) => { log.push('story'); after = then; } });
    night.el.all((el) => el.tag === 'button').find((button) => button.textContent.startsWith(label)).click();
    assert.deepEqual(log, [{ type: 'prepare' }, 'story']);
    after();
    assert.deepEqual(log.at(-1), { type: 'new', difficulty });
    const state = createGame(world, 1, log.at(-1).difficulty);
    assert.equal(state.room, world.start.room, 'the room that was loaded meanwhile');
    press(state);
    assert.deepEqual([state.difficulty, state.mode, state.dialogue.id], [difficulty, 'dialogue', 'opening']);
  }
});

test('it agrees with the papers in the house', () => {
  const told = PAGES.map(({ text }) => text), paper = (id) => world.notes[id].pages.join('\n');
  assert.match(told[1], /New Year's Eve 1962 .* forty-one guests/);
  assert.match(paper('porter_log'), /1962[^]*Forty-one guests[^]*At midnight they all went down to the great pool, as every year/);
  assert.equal(guests(seeded(1)).length, 41, 'and all of them are in the picture');
  assert.match(told[2], /closed since 1963/i);
  assert.match(paper('packing_list'), /Good socks[^]*romantic[^]*closed since 1963/);
  assert.match(told[5], /^At one in the morning/);
  assert.match(world.dialogue.opening.lines[0].text, /Ten past one in the morning/);
});

test('the pictures are whole: every tag closed, every reference inside, no name used twice', () => {
  const names = new Set();
  for (const { picture } of [...PAGES, ...SECOND.pages]) {
    const markup = picture(), open = [];
    assert.doesNotMatch(markup, /NaN|undefined|null/, picture.name);
    for (const [, end, tag, closed] of markup.matchAll(/<(\/?)([a-zA-Z]+)[^>]*?(\/?)>/g)) {
      if (end) assert.equal(open.pop(), tag, picture.name);
      else if (!closed) open.push(tag);
    }
    assert.deepEqual(open, [], picture.name);
    const own = [...markup.matchAll(/\bid="([^"]+)"/g)].map(([, id]) => id);
    for (const id of own) { assert.ok(!names.has(id), id); names.add(id); }
    for (const [, id] of markup.matchAll(/url\(#([^)]+)\)/g)) assert.ok(own.includes(id), `${id} in ${picture.name}`);
  }
});

test('the Night of the Masks comes once, on the first ride up: not when the two arrival talks are done, and never in an old night', () => {
  assert.equal(firstRide({}), true);
  assert.equal(firstRide({ 'done:corridor_arrive': true }), false, 'the talk upstairs has been held');
  assert.equal(firstRide({ 'done:corridor_arrive_together': true }), false, 'or the one together');
  const old = JSON.parse(readFileSync(new URL('./oldsaves.json', import.meta.url), 'utf8'));
  const saves = Array.isArray(old) ? old : Object.values(old);
  for (const save of saves) {
    const state = save?.state ?? save;
    if (!state?.visited?.includes('corridor') || !state.flags) continue;
    assert.equal(firstRide(state.flags), false, 'a night that has been upstairs never shows it');
  }
});

test('the second film runs by itself: four pictures under one piece of music, silence, one sound from the pipes, the name; then the corridor', () => {
  const { log, run } = begun(SECOND);
  const seconds = run();
  const score = log.filter(({ type }) => type === 'score').map(({ music, level }) => [music, level]);
  assert.deepEqual(score, [['mus_ball', 1], ['mus_ball', 0.8], ['mus_ball', 0.6], ['mus_ball', 0.4], [null, undefined], [null, undefined]]);
  assert.deepEqual(log.filter(({ type }) => type === 'sound').map(({ name }) => name), ['pipes_who'], 'once, and no bell');
  assert.ok(seconds >= 60 && seconds <= 75, `about 70 seconds, not ${seconds}`);
  assert.equal(log.filter((entry) => entry === 'after').length, 1);
  assert.equal(log.at(-1), 'after');
});

test('the second film: a press goes on, skip ends it at once, back on its first page does not leave the game', () => {
  const { intro, log, page, ok, turnTo } = begun(SECOND);
  ok();
  assert.equal(page(), 1);
  intro.back();
  assert.equal(page(), 0);
  intro.back();
  assert.deepEqual([page(), log.filter((entry) => entry === 'closed' || entry?.type === 'title').length], [0, 0], 'nothing leaves');
  for (let i = 0; i < SECOND.pages.length; i++) {
    const again = begun(SECOND);
    again.turnTo(i);
    again.intro.skip();
    assert.equal(again.log.at(-1), 'after');
  }
  const last = begun(SECOND);
  last.turnTo(5);
  last.intro.on('ok');
  assert.notEqual(last.log.at(-1), 'after', 'on the name the whole text comes first, as in the first film');
  last.intro.on('ok');
  assert.equal(last.log.at(-1), 'after', 'and the next press ends it');
});

test('the second film: its pictures and words are in the language in use, the name too: es and de', async () => {
  for (const [id, name] of [['es', 'Capítulo dos La noche de las máscaras'], ['de', 'Kapitel zwei Die Nacht der Masken']]) {
    const ui = TRANSLATED[id];
    speak(id);
    try {
      const { words, turnTo } = begun(SECOND);
      SECOND.pages.forEach(({ text, title }, i) => {
        turnTo(i);
        assert.equal(words(), title ? `${ui[text]} ${ui[title]}` : ui[text] ?? text, text);
      });
      assert.equal(`${ui['Chapter Two']} ${ui['The Night of the Masks']}`, name);
    } finally { speak('en'); }
  }
});

test('the second film gives nothing of the case away: no suspect, tool or place of the notebook is named in it', () => {
  const words = SECOND.pages.map(({ text }) => text).join(' ').toLowerCase();
  const options = world.case.columns.flatMap(({ options }) => options.map(({ name, label, text }) => name ?? label ?? text));
  for (const option of options) assert.ok(!words.includes(String(option).toLowerCase()), option);
  assert.ok(!/\b(tobler|wimmer|kern|moser|quell|lenz)\b/.test(words), 'and no name of a suspect');
});
