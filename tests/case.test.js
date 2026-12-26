/** The case of The Night of the Masks: all 216 can be solved from their nine slips and from nothing else. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { check, clue, deal, left, ruledOut, wanted } from '../web/js/sim/case.js';
import { CASE_PICTURES, FACT_PICTURES } from '../web/js/sim/types.js';

const read = path => JSON.parse(readFileSync(new URL(`../web/data/${path}`, import.meta.url), 'utf8'));
const world = read('world.json'), { columns, facts, spots, old } = world.case;
const copy = value => JSON.parse(JSON.stringify(value));
const [people, tools, places] = columns.map(({ options }) => options.map(({ id }) => id));
const cases = people.flatMap(who => tools.flatMap(tool => places.map(place => ({ who, tool, place }))));
const slips = answer => facts.map(({ id }) => clue(world, { answer }, id));
const NIGHTS = 21600, nights = Array.from({ length: NIGHTS }, (_, seed) => deal(world, seed));

test('six by three: every one of the six differs from every other in its three facts', () => {
  assert.deepEqual(columns.map(({ id, options }) => [id, options.length]), [['who', 6], ['tool', 6], ['place', 6]]);
  assert.deepEqual(columns.flatMap(({ options }) => options.map(({ id }) => id)), CASE_PICTURES);
  for (const { id, options } of columns) {
    assert.equal(facts.filter(({ column }) => column === id).length, 3);
    assert.equal(new Set(options.map(option => option.facts.join())).size, 6, id);
  }
  assert.deepEqual(facts.map(({ id }) => id), FACT_PICTURES);
  assert.equal(cases.length, 216);
});

test('all 216 cases: the nine slips leave exactly the right three names, in whatever order they are read', () => {
  for (const [i, answer] of cases.entries()) {
    const clues = slips(answer);
    assert.equal(clues.length, 9);
    for (const order of [clues, clues.toReversed(), clues.toSorted((a, b) => (a.text + i < b.text + i ? -1 : 1))]) {
      assert.deepEqual(left(world, order), { who: [answer.who], tool: [answer.tool], place: [answer.place] });
      assert.deepEqual(wanted(world, order), []);
    }
    for (let found = 0; found < 9; found++) {
      const some = clues.slice(0, found), open = left(world, some), out = ruledOut(world, some);
      for (const { id, options } of columns) {
        assert.ok(open[id].includes(answer[id]), 'a slip never strikes out the right name');
        assert.equal(open[id].length + Object.keys(out[id]).length, options.length);
        for (const [option, reasons] of Object.entries(out[id])) assert.ok(reasons.length && option !== answer[id]);
      }
      const need = wanted(world, some);
      assert.ok(need.length > 0 || Object.values(open).every(names => names.length === 1));
      assert.ok(need.every(fact => !some.some(slip => slip.fact === fact)));
    }
  }
});

test('all 216 cases: exactly one of the 216 accusations is right, and each right ring is known', () => {
  for (const answer of cases) {
    assert.equal(cases.filter(guess => check(answer, guess).length === 3).length, 1);
    for (const guess of cases) {
      assert.deepEqual(check(answer, guess), ['who', 'tool', 'place'].filter(column => guess[column] === answer[column]));
    }
  }
  assert.deepEqual(check(cases[0], { who: null, tool: null, place: null }), []);
});

/** The case in every language, and the pages of its house book. */
const LANGUAGES = [['English', world], ['Spanish', read('world.es.json')], ['German', read('world.de.json')]];
const list = node => (Array.isArray(node) ? node : Object.entries(node).map(([id, value]) => ({ id, ...value })));

for (const [language, { case: words }] of LANGUAGES) {
  test(`${language}: every slip says yes or no in its own words, and never a name`, () => {
    const names = list(words.columns).flatMap(({ options }) => list(options).map(({ name }) => name.toLowerCase()));
    assert.equal(names.length, 18);
    assert.equal(list(words.facts).length, 9);
    const texts = list(words.facts).flatMap(({ yes, no }) => [yes, no]);
    for (const { text, means, label } of texts) {
      assert.ok(text && means && label);
      for (const name of names) assert.ok(!`${text} ${means}`.toLowerCase().includes(name), `${name}: ${text}`);
    }
    for (const key of ['text', 'means', 'label']) assert.equal(new Set(texts.map(wording => wording[key])).size, 18, `${key}: no two alike`);
  });
}

/** Words with which a slip would say more than its fact: masks, trades, rooms and what is seen or felt only in some of them, what a tool is made of. */
const TELLING = {
  English: /\b(raven|swan|owl|cat|peacock|fox|doctor|porter|cook|director|engineer|guest|cellars?|kitchen|chapel|pool|laundry|surgery|boiler|spa|coal|wood|wooden|oak|iron|steel|bronze|brick|bread|steam|fog\w*|breath|greenhouse|glasses|window|garden|flour|ran|run)\b/i,
  Spanish: /(?<!\p{L})(cuervo|cisne|búho|gat[oa]|pavo|zorr[oa]|médic[oa]|doctora?|conserje|cociner[oa]|directora?|ingenier[oa]|huésped|bodega|sótanos?|cocina|capilla|piscina|lavandería|consulta|calderas?|carbón|madera|roble|hierro|acero|bronce|ladrillo|pan|vapor|vaho|niebla|aliento|invernadero|gafas|ventana|jardín|harina|corrió|corriendo)(?!\p{L})/iu,
  German: /(?<!\p{L})(Rabe\p{L}*|Schwan\p{L}*|Eulen?|Katzen?|Pfau\p{L}*|F[uü]chs\p{L}*|Arzt|Ärztin|Doktor\p{L}*|Portiers?|K[oö]ch(in|e|s)?|Direktor\p{L}*|Maschinist\p{L}*|Gast|Gäste\p{L}*|\p{L}*[Kk]eller|Küche|Kapelle|Becken|Wäscherei|Ordination|Kessel\p{L}*|Kohle\p{L}*|Holz|hölzern\p{L}*|Eichen?\p{L}*|Eisen|eisern\p{L}*|Stahl|Bronze\p{L}*|bronzen\p{L}*|Ziegel\p{L}*|Brot|Dampf|Nebel|Atem|Glasdach|Brille|Fenster|Garten|Mehl|lief|liefen|rannte)(?!\p{L})/iu,
};
const DANCING = /danc|polka|waltz|bail|vals|tanz|walzer/i;
const HE_OR_SHE = { English: /\b(he|she|his|hers?|him)\b/i, Spanish: /(?<!\p{L})(él|ella)(?!\p{L})/iu, German: /(?<!\p{L})(er|ihn|ihm|sie|ihr|ihre[mnrs]?|sein|seine[mnrs]?|Herrn?|Frau|Dame|Mann)(?!\p{L})/iu };

for (const [language, { case: words }] of LANGUAGES) test(`${language}: no slip says more than its fact`, () => {
  for (const { id, column } of facts) for (const answer of ['yes', 'no']) {
    const { text } = (Array.isArray(words.facts) ? words.facts.find(fact => fact.id === id) : words.facts[id])[answer], what = `${id}, ${answer}: ${text}`;
    assert.doesNotMatch(text, TELLING[language], what);
    if (column !== 'who') assert.doesNotMatch(text, DANCING, `nothing about the person: ${what}`);
    if (column === 'who' || language !== 'Spanish') assert.doesNotMatch(text, HE_OR_SHE[language], `the mask is neither: ${what}`);     // in Spanish a thing is a he, too
  }
});

/** fact -> the words that say yes and those that say no in the house book. A no is looked for first: "does not ring", "no fuma". Nothing about limping is a no. */
const SAID = {
  English: { smokes: [/smokes/i, /never smoked|no smoke|not smoke/i], left: [/left[- ]hand/i, /right-hand/i], limps: [/limps/i, /^(?!.*limps)/is], rings: [/it rings/i, /not ring/i], heavy: [/heavy/i, /light/i],
    soot: [/soot/i, /clean/i], below: [/below ground/i, /above ground/i], tiled: [/tiled/i, /no tiles|not a tile/i], warm: [/warm/i, /cold/i] },
  Spanish: { smokes: [/fuma/i, /no fuma/i], left: [/mano izquierda/i, /mano derecha/i], limps: [/cojea/i, /no cojea/i], rings: [/suena a metal/i, /no suena a metal/i], heavy: [/pesa mucho/i, /pesa poco/i],
    soot: [/deja hollín/i, /no deja hollín/i], below: [/está bajo tierra/i, /no está bajo tierra/i], tiled: [/tiene azulejos/i, /no tiene azulejos/i], warm: [/hace calor/i, /hace frío/i] },
};
for (const [language, words] of [['English', null], ['Spanish', read('world.es.json').case]]) test(`${language}: whoever only reads the house book learns the same three facts about each of the eighteen as the notebook knows`, () => {
  for (const { id: column, options } of columns) for (const option of options) {
    const text = words ? words.columns[column].options[option.id].text : option.text;
    const told = facts.filter(fact => fact.column === column).map(({ id }) => { const [yes, no] = SAID[language][id]; return no.test(text) ? 0 : yes.test(text) ? 1 : null; });
    assert.deepEqual(told, option.facts, `${option.id}: ${text}`);
  }
});

test('who does not limp takes even steps; that the stairs are even would tell nothing', () => {
  assert.match(facts.find(({ id }) => id === 'limps').no.text, /every step like the one before/);
  assert.match(read('world.es.json').case.facts.limps.no.text, /cada paso igual que el anterior/);
});

for (const [language, { case: words, notes }] of LANGUAGES) test(`${language}: the house book tells everything about everybody that the notebook knows`, () => {
  const pages = notes.house_book.pages.join('\n');
  for (const { options } of list(words.columns)) for (const { name, text } of list(options)) assert.ok(pages.includes(name) && pages.includes(text), name);
});

/** How a reader of the German papers tells yes from no: the words of the evidence stand in the house book too. */
const GERMAN = {
  smokes: [/^Raucht nicht/, /^Raucht(?! nicht)/], left: [/rechtshändig/i, /linkshändig/i], limps: [/Hinkt nicht/, /Hinkt(?! nicht)/],
  rings: [/klingt nicht nach Metall/i, /klingt (also )?nach Metall/i], heavy: [/\bLeicht\b/, /\bSchwer\b/], soot: [/\bSauber\b/, /(?<!keinen )Ruß/],
  below: [/Über der Erde/, /Unter der Erde/], tiled: [/keine( einzige)? Fliesen?|nicht gefliest/i, /(?<!nicht )gefliest/i], warm: [/\bkalt\b/i, /\bwarm\b/i],
};
test('German: from the house book and the evidence alone, everybody has all three facts, in the same words', () => {
  const { case: words } = read('world.de.json');
  for (const { id, column } of facts) {
    const [no, yes] = GERMAN[id];
    /** The three words of a statement: without whom or what it is about, and with a capital, as the house book writes them. */
    const told = answer => words.facts[id][answer].means.replace(/^(Die schuldige Person|Das Tatwerkzeug|Der Raum|Es geschah) (ist )?/, '').replace(/^./, letter => letter.toUpperCase());
    assert.deepEqual([no.test(told('no')), yes.test(told('no'))], [true, false], told('no'));
    assert.deepEqual([no.test(told('yes')), yes.test(told('yes'))], [false, true], told('yes'));
    for (const { id: option, facts: truth } of columns.find(({ id: name }) => name === column).options) {
      const { text } = words.columns[column].options[option], holds = truth[facts.filter(fact => fact.column === column).findIndex(fact => fact.id === id)];
      assert.deepEqual([no.test(text), yes.test(text)], [!holds, Boolean(holds)], `${id}: ${text}`);
    }
  }
});

test('German: nothing that is read before the confession tells whether the guilty one is a man or a woman', () => {
  const { case: words, dialogue, notebook, enemyTypes } = read('world.de.json'), ui = read('ui.de.json');
  const slips = Object.values(words.facts).flatMap(({ title, yes, no }) => [title, ...[yes, no].flatMap(Object.values)]);
  const spoken = ['truth_told', 'truth_told_together', 'start_car_quiet', 'finale_mask'].flatMap(id => Object.values(dialogue[id].lines).map(({ text }) => text));
  const first = columns[0].options.map(({ dialogue: id }) => dialogue[id].lines[0].text);
  for (const text of [...slips, ...spoken, ...first, enemyTypes.guilty.name, notebook.journal.case_solved.text, ...Object.values(ui)]) {
    assert.doesNotMatch(text, /(?<!\p{L})((der|die|den|dem|des|eine?|einen|einem) (Schuldigen?(?! Person)|Maskierten?)|\p{L}*(täter|raucher|händer|mörder)(in)?s?)(?!\p{L})/iu, text);
  }
  assert.equal(new Set(first).size, 1, 'all six begin alike');
  for (const text of [...slips, ...spoken]) if (/Maske/.test(text)) assert.doesNotMatch(text, /(?<!\p{L})(er|ihn|ihm|sein\p{L}*|ihr\p{L}*)(?!\p{L})/iu, text);
});

test('the same seed is the same night, and dealing changes nothing', () => {
  const before = copy(world), dealt = copy(nights.slice(0, 500));
  dealt.forEach((night, seed) => assert.deepEqual(deal(world, seed), night));
  assert.deepEqual(world, before);
  assert.notDeepEqual(deal(world, 1), deal(world, 2));
  assert.deepEqual(deal(world, 0xffffffff), deal(world, 0xffffffff));
});

test('every night: nine slips at nine places, three or four of them in the old rooms, one always in the tower', () => {
  for (const night of nights) {
    const at = Object.values(night.spots), rooms = at.map(id => spots.find(spot => spot.id === id).room);
    assert.deepEqual(Object.keys(night.spots), facts.map(({ id }) => id));
    assert.equal(new Set(at).size, 9);
    assert.ok(old.slips.includes(rooms.filter(room => old.rooms.includes(room)).length));
    assert.ok(rooms.includes('tower'));
  }
});

test('all 216 cases come up, none much more often than another', () => {
  const count = new Map(cases.map(answer => [Object.values(answer).join(), 0]));
  for (const { answer } of nights) count.set(Object.values(answer).join(), count.get(Object.values(answer).join()) + 1);
  const often = [...count.values()], expected = NIGHTS / 216;
  assert.ok(Math.min(...often) > expected * 0.6 && Math.max(...often) < expected * 1.4, `${Math.min(...often)} to ${Math.max(...often)}`);
});

test('neither the number nor the order nor the place of the slips tells anything about the answer', () => {
  // The places come from the seed alone: with other people, things and rooms they are the same.
  const other = copy(world);
  for (const column of other.case.columns) column.options.reverse();
  for (let seed = 0; seed < 300; seed++) {
    const [here, there] = [deal(world, seed), deal(other, seed)];
    assert.deepEqual(there.spots, here.spots);
    assert.notDeepEqual(there.answer, here.answer);
  }
  // And over many nights no place says yes more often than no, nor points to one of the six.
  const expected = {}, seen = {};
  for (const night of nights) for (const [fact, spot] of Object.entries(night.spots)) {
    const { column } = facts.find(({ id }) => id === fact), key = `${fact} ${spot} ${night.answer[column]}`;
    seen[key] = (seen[key] ?? 0) + 1;
    expected[`${fact} ${spot}`] = (expected[`${fact} ${spot}`] ?? 0) + 1 / 6;
  }
  let worst = 0;
  for (const [key, count] of Object.entries(seen)) {
    const mean = expected[key.slice(0, key.lastIndexOf(' '))];
    worst = Math.max(worst, Math.abs(count - mean) / Math.sqrt(mean));
  }
  assert.ok(worst < 4.5, `${worst.toFixed(1)} standard deviations`);
  // What the interface may show without a slip being read looks the same in every case.
  const shown = slips(cases[0]).map(({ fact, column, title }) => [fact, column, title]);
  for (const answer of cases) assert.deepEqual(slips(answer).map(({ fact, column, title }) => [fact, column, title]), shown);
});
