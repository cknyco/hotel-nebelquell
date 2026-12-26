/** Herbs, the stove, the four teas and what they do. The last tests go through step(), once the stove is connected. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import * as tea from '../web/js/sim/brewing.js';
import { cameraFor } from '../web/js/sim/camera.js';
import { arranged, checkEvents, checkSaved, createGame, hold, names, press, sounds, types, world } from './driver.js';

const { HERBS, TEAS } = tea;
const FULL = { arnica: 5, sage: 5, pine_honey: 4 };
const connected = types.MODES.includes('stove') ? {} : { skip: 'the stove is not connected to the game yet' };

/** The context of one step, with a tin of herbs. */
function kitchen(herbs = FULL, change = () => {}) {
  const state = createGame(world, 1);
  for (const [herb, count] of Object.entries(herbs)) tea.addHerbs(state, herb, count);
  change(state);
  return { world, state, input: {}, dt: types.STEP, events: [], noise: 0 };
}
const brew = (g, ...herbs) => tea.stoveCommand(g, { cmd: 'brew', herbs });
const wait = (g, seconds) => { for (let i = 0; i < Math.round(seconds / g.dt); i++) tea.runEffects(g); };
const factors = state => [tea.spreadFactor, tea.criticalFactor, tea.runFactor, tea.gripFactor].map(f => f(state));
const NONE = [1, 1, 1, 1], STEADY = [0.5, 2, 1, 1], BREATH = [1, 1, 1.15, 0.5], BOTH = [0.5, 2, 1.15, 0.5];

/** Jhon with cups in his pockets, the knife still in the first. */
const holding = (cups, change) => kitchen({}, state => {
  cups.forEach((type, i) => { state.inventory[i + 1] = { type, count: 1 }; });
  change?.(state);
});

test('every recipe, in any order, gives its tea and uses one of each herb', () => {
  for (const [name, { needs }] of Object.entries(TEAS)) {
    for (const herbs of [needs, [...needs].reverse()]) {
      const g = kitchen();
      brew(g, ...herbs);
      assert.deepEqual(g.state.inventory.slice(0, 3), [{ type: 'knife', count: 1 }, { type: name, count: 1 }, null]);
      assert.deepEqual(names(g.events, 'brew'), [{ type: 'brew', tea: name, slot: 1 }]);
      assert.deepEqual(sounds(g.events), ['tea_pour']);
      for (const herb of HERBS) assert.equal(tea.herbCount(g.state, herb), FULL[herb] - needs.includes(herb), herb);
    }
  }
});

test('wrong mixtures make nothing and use nothing', () => {
  for (const herbs of [[], ['arnica'], ['sage', 'sage'], ['arnica', 'nettle'], [...HERBS, 'sage'], ['arnica', 'arnica', 'sage']]) {
    const g = kitchen(), before = JSON.stringify(g.state);
    brew(g, ...herbs);
    assert.deepEqual(names(g.events, 'brew_failed'), [{ type: 'brew_failed', reason: 'mixture' }], herbs.join());
    assert.deepEqual(sounds(g.events), ['ui_error']);
    assert.equal(JSON.stringify(g.state), before);
  }
  const g = kitchen();
  tea.stoveCommand(g, { cmd: 'brew' });
  tea.stoveCommand(g, { cmd: 'strike' });
  assert.deepEqual(g.events.map(e => e.type), ['sound', 'brew_failed']);
});

test('without the herbs there is no tea, and the others stay in the tin', () => {
  const g = kitchen({ sage: 1 });
  brew(g, 'sage', 'arnica');
  assert.equal(names(g.events, 'brew_failed')[0].reason, 'herbs');
  assert.equal(tea.herbCount(g.state, 'sage'), 1);
  tea.addHerbs(g.state, 'arnica', 1);
  brew(g, 'sage', 'arnica');
  brew(g, 'sage', 'arnica');
  assert.deepEqual(g.events.filter(e => e.type !== 'sound').map(e => e.type), ['brew_failed', 'brew', 'brew_failed']);
  assert.deepEqual(HERBS.map(herb => tea.herbCount(g.state, herb)), [0, 0, 0]);
});

test('with every pocket taken nothing is brewed; two cups never share a pocket', () => {
  const g = kitchen(FULL, state => { state.inventory = state.inventory.map(() => ({ type: 'shells', count: 1 })); });
  brew(g, 'arnica', 'sage');
  assert.equal(names(g.events, 'brew_failed')[0].reason, 'pockets');
  assert.equal(tea.herbCount(g.state, 'arnica'), FULL.arnica);
  g.state.inventory[3] = g.state.inventory[6] = null;
  brew(g, 'arnica', 'sage');
  brew(g, 'arnica', 'sage');
  assert.deepEqual(names(g.events, 'brew').map(e => e.slot), [3, 6]);
  assert.deepEqual([g.state.inventory[3].count, g.state.inventory[6].count], [1, 1]);
});

test('a tea has a name once it was brewed or read about', () => {
  const g = kitchen(), known = () => Object.keys(TEAS).filter(name => tea.isKnown(g.state, name));
  assert.deepEqual(known(), []);
  brew(g, 'sage', 'pine_honey');
  brew(g, 'sage', 'pine_honey');
  assert.deepEqual([known(), g.state.tea.brewed], [['steady_tea'], ['steady_tea']]);
  g.state.notes.push(tea.RECIPE_NOTE);
  assert.equal(known().length, 4);
});

test("mender's tea gives back 60, never too much, and stays in its pocket when he is well", () => {
  for (const [hp, after] of [[20, 80], [70, 100]]) {
    const g = holding(['mender_tea'], state => { state.player.hp = hp; });
    tea.drink(g, 1);
    assert.deepEqual([g.state.player.hp, g.state.inventory[1]], [after, null]);
    assert.deepEqual(names(g.events, 'heal'), [{ type: 'heal', item: 'mender_tea', hp: after }]);
    assert.deepEqual([sounds(g.events), factors(g.state)], [['tea_drink'], NONE]);
  }
  const well = holding(['mender_tea']);
  tea.drink(well, 1);
  assert.deepEqual([sounds(well.events), well.state.inventory[1]], [['ui_error'], { type: 'mender_tea', count: 1 }]);
});

test('the other teas work for their time and then end', () => {
  for (const [name, seconds, during, ends] of [['steady_tea', 90, STEADY, ['steady']], ['breath_tea', 90, BREATH, ['breath']],
    ['holy_tea', 60, BOTH, ['steady', 'breath']]]) {
    const g = holding([name]);
    assert.deepEqual(factors(g.state), NONE);
    tea.drink(g, 1);
    assert.deepEqual(names(g.events, 'drink'), [{ type: 'drink', tea: name }]);
    assert.deepEqual(ends.map(effect => tea.secondsLeft(g.state, effect)), ends.map(() => seconds));
    wait(g, seconds - 0.1);
    assert.deepEqual([factors(g.state), names(g.events, 'effect_end').length], [during, 0], name);
    wait(g, 0.2);
    assert.deepEqual(factors(g.state), NONE, name);
    assert.deepEqual(names(g.events, 'effect_end'), [{ type: 'effect_end', effects: ends }]);
    assert.deepEqual(g.state.tea.effects, {});
  }
});

test('Holy Night tea heals fully, and is worth drinking when well', () => {
  const g = holding(['holy_tea', 'holy_tea'], state => { state.player.hp = 1; });
  tea.drink(g, 1);
  assert.equal(g.state.player.hp, world.player.hp);
  wait(g, 10);
  tea.drink(g, 2);
  assert.equal(g.state.inventory[2], null);
  assert.equal(tea.secondsLeft(g.state, 'steady'), 60);
});

test('a second cup starts the time anew and never shortens it; one that changes nothing stays full', () => {
  const g = holding(['steady_tea', 'steady_tea', 'holy_tea', 'steady_tea']);
  tea.drink(g, 1);
  tea.drink(g, 2);
  assert.ok(g.state.inventory[2], 'the first cup has only just begun');
  wait(g, 5);
  tea.drink(g, 3);
  assert.ok(Math.abs(tea.secondsLeft(g.state, 'steady') - 85) < 0.02, 'still the longer time');
  assert.equal(tea.secondsLeft(g.state, 'breath'), 60);
  wait(g, 40);
  tea.drink(g, 2);
  assert.equal(tea.secondsLeft(g.state, 'steady'), 90);
  assert.equal(names(g.events, 'effect_end').length, 0);
});

test('a saved game goes on the same, in the middle of an effect and with herbs left', () => {
  const g = kitchen();
  brew(g, 'arnica', 'sage');
  tea.drink(g, 1);
  wait(g, 33.3);
  const loaded = { ...g, state: checkSaved(g.state), events: [] };
  g.events = [];
  for (const game of [g, loaded]) {
    wait(game, 30);
    brew(game, 'arnica', 'pine_honey');
    wait(game, 40);
  }
  assert.deepEqual([loaded.state, loaded.events], [g.state, g.events]);
  assert.equal(names(g.events, 'effect_end').length, 1);
});

test('a save from before there was tea has an empty tin and goes on as before', () => {
  const g = kitchen({});
  delete g.state.tea;
  const before = JSON.stringify(g.state);
  assert.deepEqual([factors(g.state), HERBS.map(herb => tea.herbCount(g.state, herb))], [NONE, [0, 0, 0]]);
  assert.ok(Object.keys(TEAS).every(name => !tea.isKnown(g.state, name)));
  wait(g, 1);
  brew(g, 'arnica', 'sage');
  assert.deepEqual([names(g.events, 'brew_failed').length, JSON.stringify(g.state)], [1, before]);
  tea.addHerbs(g.state, 'sage', 2);
  assert.equal(tea.herbCount(checkSaved(g.state), 'sage'), 2);
});

// ---------------------------------------------------------------------------------------------- through step()

const ui = (state, cmd, more) => press(state, { ui: { cmd, ...more } });

/** In front of the stove, with herbs. */
const atStove = change => arranged(state => {
  state.room = 'office';
  state.camera = cameraFor(world.rooms.office, [4.9, 3.6], '');
  state.player.pos = [4.9, 3.6];
  state.flags.call_1 = true;
  for (const herb of HERBS) tea.addHerbs(state, herb, 2);
  change?.(state);
});

test('the lists of the rules and the world data know the same herbs, teas and food', connected, () => {
  assert.deepEqual([types.HERBS, types.TEAS], [HERBS, Object.keys(TEAS)]);
  const kinds = kind => Object.keys(world.items).filter(type => world.items[type].kind === kind);
  assert.deepEqual([kinds('herb'), kinds('tea')], [HERBS, Object.keys(TEAS)]);
  assert.ok(types.FOOD.every(type => world.items[type].kind === 'heal' && world.items[type].sound === 'food_eat'));
  assert.ok(tea.RECIPE_NOTE in world.notes);
});

test('herbs go into the tin even when every pocket is full', connected, () => {
  const [room, herb] = Object.entries(world.rooms).flatMap(([name, r]) => r.items.map(i => [name, i]))
    .find(([, i]) => i.type === 'arnica');
  const state = arranged(s => {
    s.room = room;
    s.inventory = s.inventory.map(() => ({ type: 'tonic', count: 2 }));
    s.player.weapon = null;
    s.enemies = [];
    s.player.pos = [...herb.pos.slice(0, 2)];         // the first step moves him out of the furniture
  });
  hold(state, 0.1, { move: 1 }, s => s.prompt?.id === herb.id);
  const events = press(state, { use: true });
  checkEvents(events);
  assert.deepEqual(names(events, 'pickup'), [{ type: 'pickup', id: herb.id, item: 'arnica', count: herb.count }]);
  assert.ok(sounds(events).includes('herb_pickup'));
  assert.equal(tea.herbCount(state, 'arnica'), herb.count);
  assert.ok(state.inventory.every(slot => slot.type === 'tonic'));
});

test('stove, brew, close, drink from the pockets, put a cup in the trunk or throw it away', connected, () => {
  const state = atStove(s => { s.player.hp = 30; });
  press(state);
  const events = press(state, { use: true });
  assert.deepEqual([state.mode, sounds(events)], ['stove', ['stove_door']]);
  const { time } = state;
  events.push(...ui(state, 'brew', { herbs: ['pine_honey', 'arnica'] }), ...ui(state, 'brew', { herbs: ['sage', 'arnica'] }),
    ...ui(state, 'brew', { herbs: ['arnica'] }), ...ui(state, 'close'), ...ui(state, 'inventory'));
  assert.deepEqual([state.inventory[1].type, state.inventory[2].type], ['mender_tea', 'breath_tea']);
  events.push(...ui(state, 'use', { slot: 1 }));
  assert.deepEqual([state.player.hp, state.inventory[1], state.time], [90, null, time]);
  ui(state, 'move', { from: 2, to: 5 });
  ui(state, 'drop', { slot: 5 });
  assert.equal(state.inventory[5], null);
  events.push(...ui(state, 'close'));
  assert.equal(state.mode, 'play');
  checkEvents(events);
  checkSaved(state);
});

test('food heals its amount and stacks to three', connected, () => {
  for (const [type, heal] of [['gingerbread', 15], ['stollen', 25], ['gingerbread_heart', 40]]) {
    const state = arranged(s => { s.player.hp = 10; s.inventory[1] = { type, count: 1 }; });
    ui(state, 'inventory');
    const events = ui(state, 'use', { slot: 1 });
    assert.deepEqual([state.player.hp, state.inventory[1], sounds(events)], [10 + heal, null, ['food_eat']]);
  }
  assert.deepEqual([world.items.gingerbread.stack, world.items.stollen.stack], [3, 3]);
});

test('effects run down while he plays, and wait while a screen is open', connected, () => {
  const state = atStove(s => { s.tea.effects = { steady: 5 }; });
  hold(state, 1);
  ui(state, 'inventory');
  hold(state, 3);
  ui(state, 'close');
  assert.ok(Math.abs(tea.secondsLeft(state, 'steady') - 4) < 0.05);
  assert.deepEqual(names(hold(state, 4.1), 'effect_end').map(e => e.effects), [['steady']]);
});

/** Jhon in the middle aisle of the dining hall, with an effect or without. */
const aisle = (effects, foes = [], seed = 1) => arranged(s => {
  Object.assign(s, { room: 'dining', camera: cameraFor(world.rooms.dining, [2, 4.6], '') });
  Object.assign(s.player, { pos: [2, 4.6], yaw: 0, weapon: 'pistol' });
  s.inventory[1] = { type: 'pistol', count: 1, loaded: 8 };
  tea.addHerbs(s, 'sage', 1);
  s.tea.effects = { ...effects };
  s.enemies = foes.map((pos, i) => ({ ...s.enemies[0], id: `foe_${i}`, type: 'steeped_c', room: 'dining', pos, yaw: 0, hp: 150 }));
}, seed);

test('long-breath tea: faster on foot, free of a grip in half the presses', connected, () => {
  const [plain, quick] = [{}, { breath: 90 }].map(effects => {
    const state = aisle(effects);
    hold(state, 2, { move: 1, run: true });
    return state.player.pos[0] - 2;
  });
  assert.ok(Math.abs(quick / plain - 1.15) < 0.01, `${quick / plain}`);
  const presses = [{}, { breath: 90 }].map(effects => {
    const state = aisle(effects, [[3.4, 4.6]]);
    hold(state, 12, {}, s => s.player.heldBy);
    assert.ok(state.player.heldBy);
    let count = 0;
    for (; state.player.heldBy; count++) press(state, { use: true });
    return count;
  });
  assert.deepEqual(presses, [6, 3]);
});

test('steady-hand tea: half the strength lost at a distance, high aim reaches twice as far, twice the critical hits', connected, () => {
  const shoot = (effects, x, seed, input = {}) => {
    const state = aisle(effects, [[x, 4.6]], seed);
    Object.assign(state.enemies[0], { state: 'hit', timer: 9, shoved: 0 });
    hold(state, 0.6, { aim: true, ...input });
    press(state, { aim: true, fire: true, ...input });
    return 150 - state.enemies[0].hp;
  };
  const { damage } = world.items.pistol.weapon;
  const normal = hit => hit <= damage;
  const far = effects => Array.from({ length: 9 }, (_, i) => shoot(effects, 12, i + 1)).find(normal);
  const lost = effects => damage - far(effects);
  assert.ok(lost({}) > 1 && Math.abs(lost({ steady: 90 }) - lost({}) / 2) <= 1, `${lost({})} and ${lost({ steady: 90 })} lost`);
  assert.equal(shoot({}, 8, 1, { move: 1 }), 0, 'aiming high goes over their heads at six metres');
  assert.ok(shoot({ steady: 90 }, 8, 1, { move: 1 }) >= damage);
  const critical = effects => Array.from({ length: 200 }, (_, i) => shoot(effects, 4, i + 1, { move: 1 })).filter(d => d > damage).length;
  const [plain, steady] = [critical({}), critical({ steady: 90 })];
  assert.ok(plain > 45 && plain < 95 && steady > 115 && steady < 165, `${plain} and ${steady} of 200`);
});
