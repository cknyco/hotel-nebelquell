/** Everything the browser will ask for has been built and fits together. */
import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { test } from 'node:test';
import { LATER } from '../web/js/view/loader.js';
import { createGame, types, world } from './driver.js';

const at = path => new URL(`../web/assets/${path}`, import.meta.url);
const json = path => JSON.parse(readFileSync(at(path), 'utf8'));
const views = Object.entries(world.rooms).flatMap(([room, { cameras }]) => cameras.map(c => `${room}_${c.id}`)).sort();
const inFolder = (folder, ending) => (existsSync(at(folder)) ? readdirSync(at(folder)) : []).filter(f => f.endsWith(ending)).map(f => f.slice(0, -ending.length)).sort();

/** What must be there: everything, except for things of The Night of the Masks (`later`) that nobody has made yet. Says which. */
function due(t, what, all, later, there) {
  const missing = later.filter(one => !there.includes(one));
  if (missing.length) t.diagnostic(`${what} of The Night of the Masks, not made yet: ${missing.join(', ')}`);
  return all.filter(one => !missing.includes(one)).sort();
}
const { ACT2_ITEMS, ACT2_ROOMS, ACT2_SOUNDS, ACT2_STAND_INS, CASE_PICTURES, FACT_PICTURES, ITEMS, THINGS } = types;

test('every camera has its picture and its depth, and nothing else is there', t => {
  const upstairs = views.filter(view => ACT2_ROOMS.includes(view.split('_')[0]));
  const wanted = due(t, 'pictures', views, upstairs, inFolder('bg', '.webp'));
  assert.deepEqual(inFolder('bg', '.webp'), wanted);
  assert.deepEqual(inFolder('depth', '.png'), wanted);
  for (const view of wanted) {
    const png = readFileSync(at(`depth/${view}.png`));
    assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20), png[24], png[25]], [1280, 720, 8, 2], `${view}: 8-bit RGB`);
  }
});

test('the views that change later have both pictures, and show the second one only when it has happened', () => {
  assert.deepEqual(inFolder('bg/later', '.webp'), Object.keys(LATER).sort());
  assert.deepEqual(inFolder('depth/later', '.png'), Object.keys(LATER).sort());
  const state = createGame(world, 1);
  for (const [view, happened] of Object.entries(LATER)) assert.ok(views.includes(view) && !happened(state), view);
  state.doors.treatment_baths = state.flags.cabinet_open = state.flags.rescued = true;
  for (const [view, happened] of Object.entries(LATER)) assert.ok(happened(state), view);
});

test('every character has its clips, its bones and complete data', t => {
  const names = Object.keys(types.ANIMS), files = inFolder('chars', '.json'), clipsLater = new Set();
  for (const name of due(t, 'figures', names, Object.keys(ACT2_STAND_INS.models), files)) {
    const clips = types.ANIMS[name];
    const model = json(`chars/${name}.json`), size = readFileSync(at(`chars/${name}.bin`)).length;
    assert.ok(existsSync(at(`chars/${name}.webp`)), name);
    for (const clip of clips) {
      if (!model.clips[clip] && ACT2_STAND_INS.clips[clip]) clipsLater.add(`${name} ${clip}`);
      const { offset, frames } = model.clips[clip] ?? model.clips[types.STAND_INS[clip] ?? ACT2_STAND_INS.clips[clip]];
      assert.ok(frames > 0 && offset + frames * model.bones.length * 28 <= size, `${name} ${clip}`);
    }
    const bones = model.bones.map(b => b.name), needed = ['hips', 'chest', 'head', 'foot_l', 'foot_r'];
    for (const bone of name === 'jhon' ? [...needed, 'grip_r'] : needed) assert.ok(bones.includes(bone), `${name} ${bone}`);
  }
  if (clipsLater.size) t.diagnostic(`clips of The Night of the Masks, not made yet: ${[...clipsLater].join(', ')}`);
});

test('every item has a model and a picture, and every speaker a portrait', t => {
  const { items, vertexCount, attributes, indices } = json('chars/items.json');
  const things = Object.keys(THINGS), icons = inFolder('items', '.webp'), faces = inFolder('case', '.webp');
  assert.deepEqual(Object.keys(items).sort(), due(t, 'models', [...ITEMS, ...ACT2_ITEMS, ...things], [...ACT2_ITEMS, ...things], Object.keys(items)));
  assert.equal(attributes.weights.offset - attributes.joints.offset, vertexCount * 4, 'four joints per vertex, or most items are not drawn');
  assert.equal(indices.offset - attributes.weights.offset, vertexCount * 4, 'four weights per vertex');
  assert.deepEqual(icons, due(t, 'pictures of items', [...ITEMS, ...ACT2_ITEMS], ACT2_ITEMS, icons));
  const inBook = [...CASE_PICTURES, ...FACT_PICTURES];
  assert.deepEqual(faces, due(t, 'pictures of the notebook', inBook, inBook, faces));
  assert.deepEqual(inFolder('portraits', '.webp'), [...types.PORTRAITS].sort());
});

test('the pictures that he looks at from near by are there, not too large, and carry no hidden data', () => {
  for (const { data: { picture } } of Object.values(world.rooms).flatMap(({ interact }) => interact)) {
    if (!picture) continue;
    const file = readFileSync(at(`ours/${picture}.webp`));
    assert.deepEqual([file.toString('latin1', 0, 4), file.toString('latin1', 8, 16)], ['RIFF', 'WEBPVP8 '], `${picture}: one picture and nothing else`);
    assert.ok(file.readUInt16LE(28) <= 1600 && file.length < 500_000, picture);
  }
});

test('every sound is there in every version', t => {
  const own = json('audio/index.json'), hers = existsSync(at('audio/olivia/index.json')) ? json('audio/olivia/index.json') : {};
  const index = { ...own, ...hers }, names = [types.MUSIC, types.AMBIENCE, types.SOUNDS].flatMap(Object.keys);
  assert.deepEqual(ACT2_SOUNDS.filter(name => !names.includes(name)), []);
  assert.deepEqual(Object.keys(index).filter(name => !hers[name] || names.includes(name)).sort(), due(t, 'sounds', names, ACT2_SOUNDS, Object.keys(index)));
  assert.deepEqual(inFolder('audio', '.m4a'), Object.values(own).flatMap(s => s.files.map(f => f.slice(0, -4))).sort());
  for (const file of Object.values(hers).flatMap(s => s.files)) assert.ok(existsSync(at(`audio/${file}`)), file);
});
