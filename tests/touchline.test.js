/** The one line of text while fingers play: who may speak, what waits, and how a long text comes in lines. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { createLine, cut } from '../web/js/ui/touchline.js';
import { world } from './driver.js';

const wide = (letters) => (text, who = '') => text.length + who.length <= letters, STEP = 0.1;
/** What is read during so many seconds, each text once. */
function read(line, seconds, wishes = {}) {
  const seen = [];
  for (let t = 0; t < seconds; t += STEP) {
    const now = line.tick(STEP, wishes), text = now && `${now.kind}: ${now.text}`;
    if (text !== seen.at(-1)) seen.push(text);
  }
  return seen;
}

test('a long text is cut at sentences first, then at commas, then between words, and nothing is lost', () => {
  assert.deepEqual(cut('Short.', wide(20)), ['Short.']);
  assert.deepEqual(cut('Two metres of snow on the other side. Nobody is leaving this way.', wide(50)), ['Two metres of snow on the other side.', 'Nobody is leaving this way.']);
  assert.deepEqual(cut('One. Two. Three is longer.', wide(12)), ['One. Two.', 'Three is', 'longer.']);
  assert.deepEqual(cut('There is light in the office, west of the lobby, behind the door.', wide(50)), ['There is light in the office, west of the lobby,', 'behind the door.']);
  assert.deepEqual(cut('A plate: "All that is lost in the great pool comes here."', wide(40)), ['A plate: "All that is lost in the', 'great pool comes here."'], 'no line of two words');
  const spanish = JSON.parse(readFileSync(new URL('../web/data/world.es.json', import.meta.url), 'utf8')), texts = [];
  (function walk(node) { if (typeof node === 'string') { if (node.includes(' ') && !node.includes('\n')) texts.push(node); } else for (const child of Object.values(node ?? {})) walk(child); })([world.goals, world.dialogue, world.rooms, spanish.goals, spanish.dialogue, spanish.rooms]);
  assert.ok(texts.length > 800);
  for (const letters of [36, 48, 75]) for (const text of texts) {
    const lines = cut(text, wide(letters));
    assert.equal(lines.join(' '), text);
    assert.ok(lines.every((line) => line.length <= letters), text);
    assert.ok(lines.length <= Math.ceil(text.length / letters) + 3, `${lines.length} lines: ${text}`);
  }
});

test('the order: breaking free, something within reach, a message, a goal, a sound; one at a time', () => {
  const line = createLine({ fits: wide(60) });
  line.sound('Wet feet, fast');
  line.goal('Look into the office.');
  assert.equal(line.tick(STEP, {}).kind, 'goal');
  line.message('Locked.');
  assert.equal(line.tick(STEP, {}).kind, 'message');
  assert.equal(line.tick(STEP, { prompt: 'Office' }).kind, 'prompt');
  assert.equal(line.tick(STEP, { prompt: 'Office', held: 'Pull free' }).kind, 'held');
});

test('what is new within reach comes first for a moment, then the message goes on where it was', () => {
  const line = createLine({ fits: wide(60) });
  line.message('Somebody has been here before me.');
  read(line, 0.5);
  assert.deepEqual(read(line, 6, { prompt: 'Guest book' }), ['prompt: Guest book', 'message: Somebody has been here before me.', 'prompt: Guest book']);
});

test('the answer to a use is read at once, although the thing is still within reach', () => {
  const line = createLine({ fits: wide(60) });
  read(line, 0.3, { prompt: 'Front doors' });
  line.message('Two metres of snow on the other side. Nobody is leaving this way.');
  assert.deepEqual(read(line, 9, { prompt: 'Front doors' }), ['message: Two metres of snow on the other side.', 'message: Nobody is leaving this way.', 'prompt: Front doors']);
});

test('a goal does not run across a fight: it waits until it is calm again', () => {
  const line = createLine({ fits: wide(60) });
  line.goal('Look into the office.');
  assert.equal(line.tick(STEP, { fight: true }), null);
  line.sound('Wet feet, fast');
  assert.equal(line.tick(STEP, { fight: true }).kind, 'sound');
  read(line, 20, { fight: true });
  assert.equal(line.tick(STEP, {}).kind, 'goal');
});

test('things picked up wait for a message, three at the most', () => {
  const line = createLine({ fits: wide(60) });
  for (const name of ['One', 'Two', 'Three', 'Four']) line.find(name);
  line.message('A key.');
  assert.deepEqual(read(line, 12), ['message: A key.', 'find: Two', 'find: Three', 'find: Four', null]);
});

test('a goal stays seven seconds in all and waits for others; a sound does not wait', () => {
  const line = createLine({ fits: wide(40) });
  line.goal('There is light in the office, west of the lobby. Look there first.');
  line.sound('A bell tolls');
  read(line, 2);
  assert.equal(read(line, 3, { prompt: 'Office' })[0], 'prompt: Office');
  let left = 0;
  while (line.tick(STEP, {})?.kind === 'goal') left += STEP;
  assert.ok(Math.abs(left - 5) < 0.35, String(left));
  assert.equal(line.tick(STEP, {}), null, 'the sound is long over');
});

test('somebody who speaks has the time that the rules give him, also when nobody could read it', () => {
  const line = createLine({ fits: wide(40) }), subtitle = { text: 'Nobody rang for breakfast, and nobody came down any more.', seconds: 3.5 };
  line.subtitle(subtitle, 'Christoph');
  const { who, text } = line.tick(STEP, {});
  assert.equal(who, 'Christoph');
  assert.ok(text.length + who.length <= 40);
  read(line, 3.6, { held: 'Pull free' });
  assert.equal(line.tick(STEP, {}), null);
});

test('a new game starts with an empty line', () => {
  const line = createLine({ fits: wide(40) });
  line.goal('A goal.');
  line.find('A thing');
  line.clear();
  assert.equal(line.tick(STEP, {}), null);
});
