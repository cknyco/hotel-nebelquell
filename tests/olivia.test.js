/**
 * Olivia, the grand lady of the house: where she is and how often, that she fits everywhere, that nobody and nothing takes notice of her and she of
 * nobody, that a night with her is the same as without her, stroking her, and her seat in the car.
 */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { cameraFor } from '../web/js/sim/camera.js';
import { step } from '../web/js/sim/game.js';
import { ahead, bearing, distance, settle } from '../web/js/sim/geometry.js';
import { pathLength } from '../web/js/sim/nav.js';
import { strokeOlivia } from '../web/js/sim/olivia.js';
import { Bot } from './bot.js';
import { arranged, check, checkSaved, createGame, hold, IDLE, names, playToTheEnd, press, sounds, types, world } from './driver.js';

const { olivia: { rooms, met, home, scenes } } = world, copy = value => JSON.parse(JSON.stringify(value));
const seatOf = ({ solids }, [x, y]) => solids.find(({ box: [x0, y0, x1, y1] }) => x > x0 && x < x1 && y > y0 && y < y1);
const isHers = e => (e.type === 'sound' && /olivia/.test(e.name)) || (e.type === 'message' && e.text === met);

/** He in a room with nobody else, and she at one of her places, with something to do first and then nothing. */
function together(room, place, him, plan = [], seed = 1) {
  return arranged(s => {
    Object.assign(s, { room, camera: cameraFor(world.rooms[room], him, world.rooms[room].cameras[0].id), enemies: [] });
    s.player.pos = [...him];
    for (const { id, kind } of world.rooms[room].interact) if (kind === 'trigger') s.flags[`done:${id}`] = true;
    Object.assign(s.olivia, { was: room, room, met: true, pos: [...place.pos], yaw: place.yaw, anim: place.does[0], animTime: 1, plan: copy(plan) });
  }, seed);
}

test('she fits at all of her places, with her nose in the open, and gets there from every door', () => {
  for (const [id, places] of Object.entries(rooms)) for (const { pos, yaw, does, from } of places) {
    const room = world.rooms[id], foot = from ?? pos, what = `${id} ${pos}`;
    assert.ok(distance(settle(room, foot, 0.33) ?? [99, 99], foot) < 1e-6, what);
    for (const door of room.doors.filter(({ to }) => to)) assert.ok(pathLength(room, 0.3, ahead(door.pos, door.yaw, 0.35), foot) < 40, `${what} from ${door.id}`);
    assert.ok(does.length && does.every(clip => ['idle', 'sit', 'lie', 'sleep'].includes(clip)), what);
    const [cos, sin] = [Math.cos(yaw), Math.sin(yaw)], body = [pos[0] - 0.4 * cos - 0.4 * sin, pos[1] - 0.4 * sin + 0.4 * cos], lies = does.some(clip => ['lie', 'sleep'].includes(clip));
    if (from) {
      const seat = seatOf(room, pos);
      assert.ok(seat && seatOf(room, body) === seat && pos[2] > 0.3 && pos[2] <= seat.h && distance(from, pos) > 0.7 && distance(from, pos) < 1.05, what);
    } else {
      const nose = ahead(pos, yaw, 0.55), [w, d] = room.size;
      if (lies) assert.ok(distance(settle(room, body, 0.27) ?? [99, 99], body) < 1e-6, `${what}: no room for her body`);
      assert.ok(!seatOf(room, nose) && nose[0] > 0 && nose[1] > 0 && nose[0] < w && nose[1] < d, what);
    }
  }
  assert.ok(['spring', 'station'].every(room => !(room in rooms)), 'not where Christoph is freed, and not where they leave from');
  assert.ok(home in rooms && Object.keys(rooms).filter(room => types.ROOMS.includes(room)).length >= 8, 'in the old part as well as in the new');
});

test('now and then she is there: about one visit in five, never twice in a row, never in the finale, and the driver sees her in no wall', t => {
  let visits = 0, seen = 0, line = 0;
  const where = new Set();
  for (const [seed, options] of [[1, { ending: 'ring' }], [2, { ending: 'rescued' }], [4, { ending: 'midnight', tour: true }], [5, { ending: 'peace', tour: true, early: true }]]) {
    let room = null, here = false, before = false, said = 0;
    playToTheEnd(new Bot(seed, options), seed, { watch(state, events) {
      if (state.ending) return;
      if (state.room !== room) {
        if (room) visits++;
        if (here) seen++;
        [before, here, room] = [here, false, state.room];
      }
      here ||= state.olivia.room === room;
      if (here) where.add(room);
      assert.ok(!(here && before), 'not twice in a row');
      assert.ok(!state.finale || state.olivia.room !== room, 'not in the finale');
      said += events.filter(({ type, text }) => type === 'message' && text === met).length;
    } });
    assert.ok(said <= 1, 'he says it once at most');
    line += said;
  }
  t.diagnostic(`seen in ${seen} of ${visits} visits, in ${where.size} rooms`);
  assert.ok(seen / visits > 0.12 && seen / visits < 0.3, `${seen} of ${visits}`);
  assert.ok(line >= 3);
});

test('he says who that is once he sees her: not while the door is still dark, nor in the middle of a conversation', () => {
  for (const mode of ['door', 'dialogue']) {
    const state = together('dining', { pos: [7, 3.7], yaw: 0, does: ['idle'] }, [6, 3.7], [{ does: 'stay', clip: 'idle', yaw: 0, left: 60 }]), said = { play: 0, [mode]: 0 };
    state.olivia.met = false;
    Object.assign(state, { mode, ...(mode === 'door' ? { transition: { door: 'lobby_dining', t: types.DOOR_SECONDS / 2 } } : { dialogue: { id: 'opening', line: 0 } }) });
    for (let i = 0; i < 60 * 5; i++) {
      const events = press(state, i > 60 && state.mode === 'dialogue' ? { ui: { cmd: 'next' } } : {});
      said[state.mode] += names(events, 'message').filter(({ text }) => text === met).length;
    }
    assert.deepEqual(said, { play: 1, [mode]: 0 });
  }
});

test('into room 22 she usually comes after him, by the door and on her paws, and goes to sleep on the bed', () => {
  let there = 0;
  for (let seed = 1; seed <= 60; seed++) {
    const state = arranged(s => { Object.assign(s, { room: home, camera: 'c1' }); s.player.pos = [3.2, 4.7]; }, seed);
    press(state);
    assert.equal(state.olivia.room, null, 'the bed is empty when he comes in');
    hold(state, 3, {}, () => state.olivia.room);
    if (!state.olivia.room) continue;
    there++;
    assert.ok(distance(state.olivia.pos, world.rooms[home].doors[0].pos) < 0.5, 'by the door');
    if (seed > 12) continue;
    let last = [...state.olivia.pos];
    hold(state, 40, {}, () => { const { pos } = state.olivia, far = distance(pos, last); last = [...pos]; assert.ok(far < 0.09, `${far} m in one step`); return state.olivia.anim === 'sleep'; });
    assert.deepEqual([state.olivia.pos, state.olivia.anim], [rooms[home][0].pos, 'sleep']);
  }
  assert.ok(there >= 48 && there < 60, `${there} of 60`);
});

test('she never appears from one moment to the next: where he left her asleep she still is, and a room that was empty a moment ago she enters by a door', () => {
  const go = (state, room) => { Object.assign(state, { room, camera: world.rooms[room].cameras[0].id }); press(state); };
  let still = 0, entered = 0;
  for (let seed = 1; seed <= 80; seed++) {
    const state = arranged(s => { s.enemies = []; }, seed), place = rooms.lobby.find(({ does }) => does.includes('sleep'));
    Object.assign(state.olivia, { room: 'lobby', pos: [...place.pos], yaw: place.yaw, anim: 'sleep', seen: true, plan: [{ does: 'stay', clip: 'sleep', yaw: place.yaw, left: 50 }, { does: 'exit' }] });
    go(state, 'office');
    assert.equal(state.olivia.room, null);
    hold(state, 5);
    go(state, 'lobby');
    assert.deepEqual([state.olivia.room, state.olivia.pos, state.olivia.anim], ['lobby', place.pos, 'sleep']);
    still++;
    const empty = arranged(s => { s.enemies = []; }, seed);
    Object.assign(empty.olivia, { room: null, seen: false });
    go(empty, 'office');
    empty.olivia.room = null; empty.olivia.seen = false; empty.olivia.plan = []; empty.olivia.kept = null;
    hold(empty, 5);
    go(empty, 'lobby');
    assert.equal(empty.olivia.room, null, 'he has just seen that nobody is here');
    if (empty.olivia.plan[0]?.does === 'enter') entered++;
  }
  assert.ok(still === 80 && entered > 10, `${entered}`);
});

test('a night with her is the same as without her, to the last step', () => {
  const { olivia, ...without } = world;
  for (const [seed, options] of [[7, { ending: 'ring', skill: 'clumsy' }], [8, { ending: 'midnight', tour: true, early: true }]]) {
    const a = createGame(world, seed, 'normal'), b = createGame(world, seed, 'normal'), bot = new Bot(seed, options);
    let n = 0;
    while (a.mode !== 'ending' && a.mode !== 'dead' && n < 60 * 60 * 45) {
      const input = bot.think(a), ea = step(world, a, input, types.STEP), eb = step(without, b, copy(input), types.STEP);
      assert.deepEqual(ea.filter(e => !isHers(e)), eb);
      if (n++ % 20 === 0) assert.deepEqual({ ...a, olivia: undefined }, { ...b, olivia: undefined });
    }
    assert.ok(n > 60 * 60 * 3 && !('olivia' in b), `${n} steps`);
  }
});

test('shots, blows and Herr Glocke leave her cold, and she leaves them alone: she walks right through a fight', () => {
  const plan = [{ does: 'walk', to: [1.2, 4.7], clip: 'trot' }, { does: 'exit', door: 'dining_lobby' }], place = { pos: [11, 4.7], yaw: Math.PI, does: ['idle'] };
  const calm = together('dining', place, [6, 3.7], plan), wild = copy(calm), foe = { ...createGame(world, 1).enemies.find(({ type }) => type === 'steeped_a'), room: 'dining', pos: [6, 5.6], yaw: -1.57, state: 'chase', anim: 'shamble' };
  Object.assign(wild, { enemies: [foe] });
  Object.assign(wild.stalker, { phase: 'chase', room: 'dining', pos: [8, 3.8], goal: [6, 3.7] });
  wild.inventory[1] = { type: 'pistol', count: 1, loaded: 8 };
  Object.assign(wild.player, { weapon: 'pistol', yaw: Math.PI / 2, hp: 100 });
  let shots = 0, apart = 0;
  for (let i = 0; i < 60 * 8; i++) {
    press(calm);
    shots += names(press(wild, { aim: true, fire: i % 40 === 20 }), 'shot').length;
    check(wild);
    assert.equal(wild.olivia.anim, calm.olivia.anim, 'she does not even look up');
    apart = Math.max(apart, distance(wild.olivia.pos, calm.olivia.pos));
  }
  assert.ok(shots >= 3 && apart < 1.6, `${shots} shots, ${apart.toFixed(2)} m of bows round their feet`);
  assert.equal(wild.olivia.room, null, 'and out of the door');
});

test('nothing can hit her and she stops nobody: the shot goes past, and he walks on as if she were not there', () => {
  const place = { pos: [6.5, 2.2], yaw: 0, does: ['sit'] }, him = [6.5, 1.2], states = [together('lobby', place, him), together('lobby', place, him)];
  delete states[1].olivia.room;
  Object.assign(states[1].olivia, { room: null });
  const foe = { ...createGame(world, 1).enemies.find(({ type }) => type === 'steeped_a'), room: 'lobby', pos: [6.5, 3], yaw: -1.57, state: 'idle', anim: 'idle', timer: 9, rest: 9 };
  const ends = states.map(state => {
    state.enemies = [copy(foe)];
    state.inventory[1] = { type: 'pistol', count: 1, loaded: 8 };
    Object.assign(state.player, { weapon: 'pistol', yaw: Math.PI / 2 });
    hold(state, 0.5, { aim: true });
    const [{ hit }] = names(press(state, { aim: true, fire: true }), 'shot');
    state.enemies = [];
    hold(state, 1.2, { move: 1 });
    return [hit, state.player.pos];
  });
  assert.equal(ends[0][0], foe.id);
  assert.deepEqual(ends[0], ends[1]);
});

test('on to the settee, a sleep, down again and out by a door: every step in one piece, and not one through the furniture', () => {
  const place = rooms.lobby.find(({ from }) => from), start = { pos: [4.5, 1.5], yaw: 0, does: ['idle'] };
  const plan = [{ does: 'walk', to: place.from }, { does: 'hop', from: place.from, to: place.pos }, { does: 'once', clip: 'lie_down', yaw: place.yaw }, { does: 'stay', clip: 'sleep', yaw: place.yaw, left: 3 },
    { does: 'once', clip: 'get_up', yaw: place.yaw }, { does: 'hop', from: place.pos, to: place.from }, { does: 'exit' }];
  const state = together('lobby', start, [9, 7], plan), seen = new Set(), heard = new Set();
  let last = [...state.olivia.pos], highest = 0;
  for (let i = 0; i < 60 * 60 && state.olivia.room; i++) {
    for (const name of sounds(press(state))) heard.add(name);
    check(state);
    const { pos, anim } = state.olivia;
    assert.ok(distance(pos, last) < 0.09 && Math.abs((pos[2] ?? 0) - (last[2] ?? 0)) < 0.09, `${anim}: ${last} to ${pos}`);
    highest = Math.max(highest, pos[2] ?? 0);
    seen.add(anim);
    last = [...pos];
  }
  assert.equal(state.olivia.room, null);
  assert.ok(['hop_up', 'lie_down', 'sleep', 'get_up', 'hop_down'].every(clip => seen.has(clip)) && (seen.has('stroll') || seen.has('trot')), `${[...seen]}`);
  assert.ok(highest > place.pos[2] && highest < place.pos[2] + 0.2, 'in an arc');
  assert.ok(heard.has('step_olivia_stone') && heard.has('olivia_sigh'), `${[...heard]}`);
});

test('her button beside her: she permits it, and goes on with what she was doing', () => {
  const onFloor = { pos: [6.6, 1.9], yaw: 0.6, does: ['sit'] }, onSeat = rooms.lobby.find(({ from }) => from);
  for (const [place, him, clip, hers] of [[onFloor, [5.75, 1.9], 'pickup', 'stroke'], [{ ...onSeat, does: ['sleep'] }, [6.4, 3.04], 'take', 'lie_stroke']]) {
    const state = together('lobby', place, him, [{ does: 'stay', clip: place.does[0], yaw: place.yaw, left: 60 }]), before = state.olivia.pos.slice(2);
    press(state);
    assert.equal(state.prompt, null, 'nothing says so');
    if (clip === 'take') assert.equal(state.olivia.anim, 'lie_wag', 'but her tail');
    assert.deepEqual([names(press(state, { use: true }), 'sound'), state.player.anim], [[], 'idle'], 'the use button is not hers');
    const events = press(state, { pet: true });
    assert.ok(sounds(events).includes('olivia_tag') && events.every(e => ['sound'].includes(e.type)));
    assert.deepEqual([state.player.anim, state.olivia.anim], [clip, hers]);
    hold(state, 5, { pet: true });
    assert.ok(state.player.animTime > 0.19 && state.player.animTime < 0.28, 'his hand is on her head');
    assert.ok(Math.abs(bearing(state.player, state.olivia.pos)) < 0.05);
    if (clip === 'pickup') assert.ok(Math.abs(distance(state.player.pos, state.olivia.pos) - 0.72) < 0.03 && Math.abs(bearing(state.olivia, state.player.pos)) < 0.1);
    hold(state, 1);
    assert.deepEqual([state.olivia.anim, state.olivia.pos.slice(2), state.player.busy], [clip === 'take' ? 'lie_wag' : place.does[0], before, 0]);
    checkSaved(state);
  }
  const far = together('lobby', onFloor, [4.5, 1.9]);
  press(far);
  assert.deepEqual([names(press(far, { pet: true }), 'sound'), far.player.anim], [[], 'idle'], 'not from afar');
});

test('on her way through a room: she stops, comes to his hand, stays as long as he holds the button, and then goes on where she was going', () => {
  const state = together('corridor', { pos: [8, 1.8], yaw: 0, does: ['idle'] }, [9.5, 1.2], [{ does: 'walk', to: [16, 1.8], clip: 'stroll' }, { does: 'stay', clip: 'sit', yaw: 0, left: 9 }]);
  hold(state, 1);
  assert.equal(state.olivia.anim, 'stroll');
  press(state, { pet: true });
  hold(state, 2, { pet: true });
  const { pos } = state.olivia;
  assert.deepEqual([state.olivia.anim, state.player.anim], ['stroke', 'pickup']);
  assert.ok(distance(pos, state.player.pos) < 0.76, 'beside him');
  hold(state, 20, { pet: true });
  assert.deepEqual([state.olivia.anim, state.player.anim, distance(state.olivia.pos, pos) < 0.05], ['stroke', 'pickup', true], 'as long as he likes');
  const [x] = state.olivia.pos;
  hold(state, 1.2);
  assert.deepEqual([state.player.busy, state.olivia.stroked <= 0, state.olivia.anim], [0, true, 'stroll'], 'he gets up, and she goes on');
  hold(state, 4);
  assert.ok(state.olivia.pos[0] > x + 1, 'the way she was going');
  hold(state, 0.5, { move: 1 });
  assert.equal(state.player.anim, 'walk');
});

test('nobody strokes her in the middle of a fight', () => {
  const state = arranged((s) => { Object.assign(s, { room: 'lobby', camera: 'c2' }); s.player.pos = [6.5, 6]; });
  Object.assign(state.olivia, { room: 'lobby', pos: [6.5, 6.6], anim: 'idle', stroked: 0 });
  const foe = { ...createGame(world, 1).enemies.find(({ type }) => type === 'steeped_a'), id: 'x', room: 'lobby', pos: [8.5, 6], state: 'chase', anim: 'shamble' };
  const events = [], g = { world, state, events, dt: types.STEP, input: {} };
  state.enemies = [foe];
  assert.equal(strokeOlivia(g), false);
  state.enemies = [];
  assert.equal(strokeOlivia(g), true);
});

test('in every ending with the cable car she has the best seat, in the ballroom she dances, and nobody says a word about it', () => {
  for (const ending of [...types.ENDINGS, ...types.ACT2_ENDINGS]) {
    const { state } = playToTheEnd(new Bot(3, { ending, skill: 'steady' }), 3, { difficulty: 'relaxed' }), scene = scenes[ending];
    if (ending === 'late') assert.equal(state.olivia.room, null, 'no car, no seat');
    else assert.deepEqual([state.olivia.room, state.olivia.pos, state.olivia.anim], [state.room, scene.pos, scene.anim], ending);
  }
  const { box, floor } = world.rooms.station.solids.find(solid => solid.floor), [x, y, z] = scenes.ring.pos;
  assert.ok(x > box[0] && x < box[2] && y > box[1] && y < box[3] && z > floor + 0.3, 'on the bench of the car');
  const texts = JSON.stringify([world.dialogue, world.notes, world.notebook, world.endings, world.goals, world.items]);
  assert.doesNotMatch(texts.replace(world.dialogue.office_22.lines[0].text, ''), /Olivia|dachshund/i, 'but for the secret of the telephone, see dial.js');
});

test('games from before she was there meet her like all others', () => {
  const { saves } = JSON.parse(readFileSync(new URL('./oldsaves.json', import.meta.url), 'utf8'));
  for (const { name, state: saved } of saves) {
    const state = checkSaved(saved);
    press(state);
    assert.ok(state.olivia.room === null && !state.olivia.met, `${name}: not in the room in which he saved`);
  }
});
