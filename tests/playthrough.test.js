/**
 * A player goes from the first step to each of the six endings through step() alone, on every difficulty: 10 games for each ending of 24
 * December without one step into the new rooms, and 6 for each of The Night of the Masks, before the rescue or after it, straight to the clock or
 * through all 22 rooms, right at once or after wrong accusations. The driver checks after every step that nobody is inside a wall
 * and that the state is sound.
 */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Bot, SKILL } from './bot.js';
import { DIFFICULTIES } from '../web/js/sim/difficulty.js';
import { checkSaved, createGame, playToTheEnd, press, types, world } from './driver.js';

const GAMES = 10, NIGHTS = 6;
const NEW_PAPERS = new Set(types.ACT2_ROOMS.flatMap(room => world.rooms[room].interact).map(({ data }) => data.note).filter(Boolean));
/** How often he may die before the night counts as unfair. On Hard only the clumsy player may die often, but he gets there too. */
const fair = (difficulty, skill) => (difficulty !== 'hard' ? 8 : skill === 'clumsy' ? 25 : 3);

for (const difficulty of Object.keys(DIFFICULTIES)) for (const ending of types.ENDINGS) {
  test(`${GAMES} ${difficulty} games reach the ending "${ending}"`, () => {
    const skills = Object.keys(SKILL);
    for (let seed = 1; seed <= GAMES; seed++) {
      const skill = skills[seed % skills.length];
      const { state, visits, shots, deaths } = playToTheEnd(new Bot(seed, { ending, skill }), seed, { difficulty });
      const game = `game ${seed}, ${skill}`;
      assert.deepEqual([state.ending, state.difficulty], [ending, difficulty], game);
      assert.deepEqual([...visits].sort(), [...types.ROOMS].sort(), `${game}: all rooms of the first part, and no other`);
      assert.deepEqual(Object.keys(state.puzzles).filter(id => !state.puzzles[id].solved), ['safe'], `${game}: only the one upstairs is left`);
      assert.ok(shots.pistol > 20 && shots.shotgun > 0, game);
      assert.ok(deaths.length <= fair(difficulty, skill), `${game} died ${deaths.length} times`);
      assert.equal(state.keyItems.includes('ring'), ending === 'ring', game);
      checkSaved(state);
    }
  });
}

for (const difficulty of Object.keys(DIFFICULTIES)) for (const ending of types.ACT2_ENDINGS) {
  test(`${NIGHTS} ${difficulty} nights of the masks reach the ending "${ending}"`, () => {
    const skills = Object.keys(SKILL);
    for (let seed = 1; seed <= NIGHTS; seed++) {
      const skill = skills[seed % skills.length], tour = seed % 2 === 0, early = seed % 4 < 2, solve = ending !== 'guests' || seed % 3 === 0, wrong = solve ? [0, 1, 4][seed % 3] : 0;
      const { state, visits, deaths } = playToTheEnd(new Bot(seed, { ending, skill, tour, early, solve, wrong }), seed, { difficulty });
      const game = `night ${seed}, ${skill}${tour ? ', tour' : ''}${early ? ', early' : ''}, ${wrong} wrong`;
      assert.deepEqual([state.ending, state.difficulty, Boolean(state.flags.case_solved), state.case.wrong], [ending, difficulty, solve, wrong], game);
      if (tour) assert.deepEqual([visits.size, state.case.found.length], [ending === 'guests' ? 21 : 22, 9], `${game}: all rooms, all slips`);     // guests never see the station
      if (tour) assert.deepEqual(Object.keys(world.notes).filter(id => !state.notes.includes(id) && NEW_PAPERS.has(id)), [], `${game}: all papers of the new part`);
      if (ending !== 'guests') assert.equal(state.keyItems.includes('ring'), ending === 'midnight', game);
      assert.ok(deaths.length <= 1.6 * fair(difficulty, skill), `${game} died ${deaths.length} times`);       // these nights are half as long again
      checkSaved(state);
    }
  });
}

test('with the case solved one can still be too late, and one can be at the clock and go home without the truth', () => {
  for (const [options, solved] of [[{ ending: 'late', solve: true }, true], [{ ending: 'ring', solve: false, tour: true }, undefined]]) {
    const { state } = playToTheEnd(new Bot(2, options), 2);
    assert.deepEqual([state.ending, state.flags.case_solved], [options.ending, solved]);
  }
});

test('the same seed and the same input give the same game, in both parts of the house', () => {
  for (const options of [{ ending: 'rescued' }, { ending: 'midnight', tour: true, wrong: 1 }]) {
    const [a, b] = [1, 1].map(seed => playToTheEnd(new Bot(seed, options), seed).state);
    assert.deepEqual(a, b);
  }
});

test('saved and loaded at any moment, the night goes on the same, and no night changes the world', () => {
  const before = JSON.stringify(world), copy = value => JSON.parse(JSON.stringify(value));
  let loaded = 0;
  for (const [seed, options] of [[1, { ending: 'midnight', tour: true, wrong: 1 }], [2, { ending: 'guests', solve: true, early: true }]]) {
    const state = createGame(world, seed, 'relaxed'), bot = new Bot(seed, options);
    for (let i = 0, twin = null; state.mode !== 'ending'; i++) {
      if (i % 2000 === 0) twin = (loaded++, checkSaved(state));
      const input = bot.think(state), events = press(state, input);
      if (twin) assert.deepEqual(press(twin, copy(input)), events, `${seed}: step ${i}`);
      if (twin && i % 2000 === 600) twin = void assert.deepEqual(copy(twin), copy(state), `${seed}: step ${i}`);
    }
  }
  assert.ok(loaded > 30, `${loaded}`);
  assert.equal(JSON.stringify(world), before);
});
