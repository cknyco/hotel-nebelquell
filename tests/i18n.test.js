/**
 * Spanish and German: nothing missing, nothing left over, nothing in English by accident, every puzzle solvable from its papers, and the
 * same game in every language. A failure names the text, so that a changed line is not forgotten.
 */
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { test } from 'node:test';
import { inline, language, LANGUAGES, lay, loadTexts, locale, pickLanguage, speak, t } from '../web/js/i18n.js';
import { SIGNS } from '../web/js/ui/signs.js';
import { Bot } from './bot.js';
import { playToTheEnd, world } from './driver.js';

const web = (path) => new URL(`../web/${path}`, import.meta.url);
const source = (path) => readFileSync(web(path), 'utf8');
const read = async (path) => JSON.parse(source(path));
const copy = (value) => JSON.parse(JSON.stringify(value));

globalThis.document ??= { documentElement: {} };
const english = copy(world);
await loadTexts(world, read);

/** Texts are what stands under these names, and anything else with a space in it. All other strings are ids. */
const READABLE = ['name', 'role', 'label', 'means', 'title', 'text', 'openText', 'prompt', 'wrong', 'doorText', 'pages', 'labels', 'marks'];
/** {path: text}. Things in lists go by their id where they have one. */
function textsOf(node, path = [], under = '', found = {}) {
  if (typeof node === 'string') {
    if (node && (READABLE.includes(under) || node.includes(' '))) found[path.join('/')] = node;
  } else if (node && typeof node === 'object') {
    for (const [key, value] of Object.entries(node)) {
      const list = Array.isArray(node);
      textsOf(value, [...path, list ? value?.id ?? key : key], list ? under : key, found);
    }
  }
  return found;
}
const from = textsOf(english);
const DEDICATION = 'To the world you may be one person; but to one person you may be the world.';
const people = english.case.columns[0].options.map(({ name }) => name);

/** What is asked of each translation. same: texts that are rightly the same as in English. place: a word of the dials as the papers write it. */
const TRANSLATIONS = {
  es: {
    same: ['Radio', 'Piano', 'Stick'],
    pairs: ['¿?', '¡!', '“”'],
    wrong: /["'`]|(?<!\p{L})(vosotr[oa]s|vuestr[oa]s?|os)(?!\p{L})/iu,
    place: (word) => word.toLowerCase(), bell: '(El|La)', inline: 'miel de pino',
    office: 'Conserjería', pages: '3 páginas', forJhon: 'Para Jhon, de Christoph ❤️',
  },
  de: {
    same: ['Radio', 'Hand', 'warm', 'Controller', 'Pause', 'Shift', 'Stick', 'Trigger {number}'],
    pairs: ['„“'],
    // no other quotation marks; nothing written without its umlaut or ß; no spelling from before 1996
    wrong: /["'`”«»]|(?<!\p{L})(fuer|ueber|muessen|koennen|waehrend|(gross|heiss|aussen|draussen|schliess|strasse|fuess)\p{L}*|daß|muß\p{L}*|naß|laß)(?!\p{L})/iu,
    place: (word) => word, bell: '(Der|Die|Das)', inline: 'Tannen\u00adhonig',
    office: 'Portier', pages: '3 Seiten', forJhon: 'Für Jhon von Christoph ❤️',
  },
};
for (const [id, one] of Object.entries(TRANSLATIONS)) {
  one.world = await read(`data/world.${id}.json`);
  one.ui = await read(`data/ui.${id}.json`);
  one.to = textsOf(one.world);
  /** [English, translation, where] of everything that can be read. */
  one.all = [...Object.keys(from).filter((path) => path in one.to).map((path) => [from[path], one.to[path], path]),
    ...Object.entries(one.ui).map(([en, text]) => [en, text, en])];
}

/** Runs `play` in a language and puts the world back into English for the other tests. */
function speaking(id, play) {
  speak(id);
  try { return play(); } finally { speak('en'); }
}

/** One log line for each event without its texts, and all texts that were shown. */
function played(bot, seed, watch = () => {}) {
  const log = [], texts = new Set();
  const { state } = playToTheEnd(bot, seed, { watch(now, events) {
    for (const { text, title, means, ...rest } of events) {
      log.push(JSON.stringify(rest));
      for (const shown of [text, title, means]) if (shown) texts.add(shown);
    }
    watch(log.length);
  } });
  return { state, log, texts };
}

test('each language of the setting has its texts and its tests', () => {
  assert.deepEqual(LANGUAGES.map(([id]) => id), ['en', ...Object.keys(TRANSLATIONS)]);
});

for (const [id, { world: translated, ui, to, all, ...is }] of Object.entries(TRANSLATIONS)) {
  test(`${id}: every text of the world has a translation, and every translation has its place`, () => {
    assert.deepEqual(Object.keys(from).filter((path) => !(path in to)), []);
    assert.deepEqual(Object.keys(to).filter((path) => !(path in from)), []);
  });

  test(`${id}: nothing is in English by accident`, () => {
    const same = [...is.same, 'Christoph', 'Christoph.', 'Christoph?', 'Jhon.', 'No. No, no, no.', 'Enter', 'Normal', 'Olivia', DEDICATION, ...people];
    for (const [en, text, where] of all) {
      if (en === text) { assert.ok(same.includes(en), where); continue; }
      assert.doesNotMatch(text, /(?<!\p{L})(the|and|of|with|you|your|is|are|not|it|from|for|this|that)(?!\p{L})/iu, where);
    }
  });

  test(`${id}: marks, spaces and letters are those of the language`, () => {
    for (const [, text, where] of all) {
      for (const [open, close] of is.pairs) assert.equal(text.split(open).length, text.split(close).length, where);
      assert.doesNotMatch(text, is.wrong, where);
      assert.doesNotMatch(text, /\s[,.;:?!]| {2}/, where);
      assert.equal(text, text.normalize('NFC').trim(), where);
    }
  });

  test(`${id}: placeholders, paragraphs and numbers are kept`, () => {
    const holes = (text) => (text.match(/\{\w+\}/g) ?? []).sort();
    const numbers = (text) => (text.replace(/(\d),(?=\d{3})/g, '$1').match(/\d+/g) ?? []);
    for (const [en, text, where] of all) {
      assert.deepEqual([...new Set(holes(text))], [...new Set(holes(en))], where);
      assert.equal(text.split('\n').length, en.split('\n').length, where);
      for (const number of numbers(en)) assert.ok(numbers(text).includes(number), `${number} in ${where}`);
    }
  });

  test(`${id}: the dedication stays as Christoph wrote it`, () => {
    assert.equal(translated.notebook.dedication, DEDICATION);
    assert.equal(ui[DEDICATION] ?? DEDICATION, DEDICATION);
  });

  test(`${id}: the papers use the words of the puzzles`, () => {
    const { puzzles: { barometers, valves, bells }, notes, rooms } = translated, { solution } = english.puzzles.bells;
    const paper = (name) => notes[name].pages.join('\n');
    const fair = barometers.marks[english.puzzles.barometers.solution[0]];
    assert.ok(paper('diary').includes(fair), fair);
    for (const place of barometers.labels) {
      for (const name of ['diary', 'diary_page']) assert.ok(paper(name).includes(is.place(place)), `${place} in ${name}`);
    }
    assert.ok(paper('diary').includes(rooms.treatment.name), 'the diary names the door that the key of the cabinet opens');
    valves.labels.forEach((label, i) => {
      const [name, heat] = label.split(', ');
      assert.equal(Number(heat), english.puzzles.valves.temps[i]);
      assert.ok(paper('standing_order').includes(is.place(name)) && paper('standing_order').includes(heat), label);
    });
    const lines = paper('bell_rule').split('\n'), at = (name) => lines.findIndex((line) => line.split(' ')[1] === name);
    const [first, , third, last] = solution.map((i) => bells.labels[i]);
    assert.ok(at(first) > 0 && at(first) < at(third) && at(third) < at(last), 'the rule names the first, the third and the last bell');
    assert.ok(lines[at(third)].includes(first));
    const done = rooms.baths.interact.baths_bells_done.data.text;
    assert.ok(done.startsWith(solution.map((i) => bells.labels[i]).join(', ')), done);
    english.puzzles.bells.labels.forEach((name, i) => {
      const caption = Object.keys(ui).find((en) => en.startsWith(`The ${name}: `));
      assert.match(ui[caption], new RegExp(`^${is.bell} ${bells.labels[i]}: `));
    });
  });

  test(`${id}: the three numbers of the safe stand on the two cards, in this order`, () => {
    const { dance_card: dances, patient_card: patient } = translated.notes, [dance, ...others] = english.puzzles.safe.solution;
    const [line, ...more] = dances.pages[0].split('\n').filter((row) => row.includes('Quell'));
    assert.ok(line.startsWith(`${dance}.`) && !more.length, line);
    assert.deepEqual([...patient.pages[0].matchAll(/: (\d+)$/gm)].map(([, number]) => Number(number)), others);
  });

  test(`${id}: every text of the interface has a translation, and every translation is still in use`, () => {
    const files = ['js/main.js', 'js/prompts.js', 'js/view/gl.js', ...readdirSync(web('js/ui')).filter((f) => f.endsWith('.js') && f !== 'nav.js').map((f) => `js/ui/${f}`)];
    const code = files.map((f) => source(f).replace(/\/\*[^]*?\*\/|\/\/ .*$/gm, '')).join('\n').replace(/\\'/g, '’');
    const literals = [...code.matchAll(/'([^'\n]*)'/g)].map(([, text]) => text.replace(/’/g, "'").trim());
    const names = ['Jhon', 'Christoph', 'Hotel Nebelquell', 'Esc', 'Left', 'Right', 'Language / Idioma / Sprache', 'W A S D', 'Barcelona Sants'];      // the last one is the sign of a station
    assert.deepEqual(literals.filter((text) => /^[A-Z][a-z ]/.test(text) && !(text in ui) && !names.includes(text)), []);
    assert.deepEqual([...code.matchAll(/\bt\('([^'\n]*)'/g)].map(([, text]) => text.replace(/’/g, "'")).filter((text) => !(text in ui)), []);

    const shown = [code, source('index.html'), source('controller-test.html')].join('\n').replace(/’/g, "'").replace(/\s+/g, ' ');
    assert.deepEqual(Object.keys(ui).filter((text) => !text.split(/\{\w+\}|[.,:]/).every((part) => shown.includes(part.trim()))), []);
  });

  test(`${id}: no text of the world is taken for an English word of the interface`, () => {
    const words = Object.values(to).filter((text) => Object.hasOwn(ui, text) && ui[text] !== text);
    assert.deepEqual(words, []);
  });

  test(`${id}: texts come in the language in use, with their values`, () => {
    speaking(id, () => {
      assert.equal(t('{count} pages', { count: 3 }), is.pages);
      assert.equal(t('For Jhon from Christoph ❤️'), is.forJhon);
      assert.equal(t('a text without a translation'), 'a text without a translation');
      assert.deepEqual([language(), locale(), document.documentElement.lang], [id, id, id]);
      assert.equal(world.rooms.office.name, is.office);
      assert.equal(inline(world.items.pine_honey.name), is.inline);
    });
    assert.deepEqual(world, english, 'switched back without a trace');
  });

  test(`${id}: only texts are changed`, () => {
    const now = copy(english);
    lay(now, translated);
    const strip = (node) => JSON.parse(JSON.stringify(node, (key, value) => (READABLE.includes(key) || (typeof value === 'string' && value.includes(' ')) ? undefined : value)));
    assert.deepEqual(strip(now), strip(english));
  });

  test(`${id}: a whole night to the best ending, through all rooms, is the same as in English and shows no English line`, () => {
    const night = () => played(new Bot(4, { ending: 'midnight', tour: true, wrong: 1 }), 4);
    const plain = night(), other = speaking(id, night);
    assert.equal(plain.state.ending, 'midnight');
    assert.deepEqual(other.state, plain.state);
    assert.deepEqual(other.log, plain.log);
    const known = new Set(Object.values(to));
    assert.deepEqual([...other.texts].filter((text) => !known.has(text)), []);
    assert.equal(other.texts.size, plain.texts.size);
  });
}

test('the rooms have the names of their painted signs in German', () => {
  for (const [id, { name }] of Object.entries(TRANSLATIONS.de.world.rooms)) assert.equal(name.toUpperCase(), SIGNS[id], id);
});

test('English is as it is written in the code', () => {
  assert.equal(t('{count} pages', { count: 3 }), '3 pages');
  assert.deepEqual([language(), locale()], ['en', 'en-GB']);
});

test('from any language to any other, and none leaves a trace', () => {
  const ids = LANGUAGES.map(([id]) => id), laid = Object.fromEntries(ids.map((id) => [id, speaking(id, () => copy(world))]));
  try {
    for (const before of ids) for (const after of ids) {
      speak(before);
      speak(after);
      assert.deepEqual(world, laid[after], `${before} to ${after}`);
    }
  } finally { speak('en'); }
  assert.deepEqual(world, english);
});

test('the saved language counts first, then the one of the browser', () => {
  for (const [saved, browser, wanted] of [['en', 'es-ES', 'en'], ['es', 'de-DE', 'es'], ['de', 'en-US', 'de'], ['en', 'de-AT', 'en'],
    [null, 'es', 'es'], [undefined, 'es-419', 'es'], [null, 'de', 'de'], [null, 'de-DE', 'de'], [undefined, 'de-AT', 'de'], [null, 'de-CH', 'de'],
    [null, 'fr-FR', 'en'], [null, 'et', 'en'], [null, 'den', 'en'], [null, undefined, 'en']]) assert.equal(pickLanguage(saved, browser), wanted, `${saved} ${browser}`);
});

test('a text without a place does no harm', () => {
  const small = { rooms: { hut: { doors: [{ id: 'a', lock: null }] } } };
  assert.deepEqual(lay(small, { rooms: { hut: { name: 'Cabaña', doors: { b: { name: 'x' } } }, hall: { name: 'y' } } }), { rooms: { hut: { doors: {} } } });
  assert.deepEqual(small, { rooms: { hut: { doors: [{ id: 'a', lock: null }] } } });
});

test('a whole game is the same in English and with the language switched all the time', () => {
  const play = (watch) => played(new Bot(7, { ending: 'ring' }), 7, watch), ids = LANGUAGES.map(([id]) => id);
  const plain = play(() => {}), mixed = speaking('de', () => play((n) => speak(ids[n % ids.length])));
  assert.equal(plain.state.ending, 'ring');
  assert.deepEqual(mixed.state, plain.state);
  assert.deepEqual(mixed.log, plain.log);
  const known = [from, ...Object.values(TRANSLATIONS).map(({ to }) => to)].map((texts) => new Set(Object.values(texts)));
  assert.ok([...mixed.texts].every((text) => known.some((texts) => texts.has(text))));
  for (const texts of known) assert.ok([...mixed.texts].some((text) => texts.has(text)), 'some of them in each language');
  assert.deepEqual(Object.values(from).filter((text) => text.includes(' ') && JSON.stringify(plain.state).includes(text)), [], 'a saved game holds no text');
});
