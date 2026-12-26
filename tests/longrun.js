/**
 * The long run for reliability: `node tests/longrun.js <first seed> <games> [calm|wild]`. Several of them can run side by side with other seeds.
 *
 * Every game goes from the first step to an ending: all six endings on all three difficulties in turn, with a player, a tour and a number of wrong accusations
 * drawn from the seed. wild: in between somebody presses keys at random for a while, a save of this night is loaded, the night is saved and loaded on the spot, the
 * language and the difficulty change. After every step the rules must hold (driver.js), and the interface must find everything that it asks the state for.
 * Prints one line for each fault, with the seed that shows it again, and the sum at the end.
 */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { LANGUAGES, loadTexts, speak } from '../web/js/i18n.js';
import { DIFFICULTIES } from '../web/js/sim/difficulty.js';
import { find, tasks, wayTo } from '../web/js/sim/help.js';
import { between, chance, pick } from '../web/js/sim/rng.js';
import './dom.js';
import { columnsOf } from '../web/js/ui/casefile.js';
import { currentGoal, doorTarget } from '../web/js/ui/facts.js';
import { promptLabel } from '../web/js/ui/hud.js';
import { Bot, SKILL } from './bot.js';
import { check, checkEvents, checkSaved, createGame, footprints, press, types, world } from './driver.js';

const [first = 1, games = 18, kind = 'calm'] = process.argv.slice(2), WILD = kind === 'wild';
const ENDINGS = [...types.ENDINGS, ...types.ACT2_ENDINGS], LEVELS = Object.keys(DIFFICULTIES), HOURS = 4;
const COMMANDS = ['inventory', 'close', 'next', 'equip', 'use', 'reload', 'move', 'drop', 'read', 'store', 'take', 'set', 'confirm', 'strike', 'brew', 'notebook', 'radio', 'turn', 'accuse', 'no'];
const copy = value => JSON.parse(JSON.stringify(value));

/** What a screen, the picture and the sound look up after every step. */
function interfaceFinds(state, events) {
  if (state.prompt) assert.ok(promptLabel(world, state, state.prompt), `prompt ${state.prompt.id}`);
  if (state.mode === 'door') assert.ok(world.rooms[doorTarget(world, state.transition.door)], state.transition.door);
  if (state.mode === 'dialogue') assert.ok(world.dialogue[state.dialogue.id].lines[state.dialogue.line], state.dialogue.id);
  assert.ok(world.rooms[state.room].music in types.MUSIC && state.music in types.MUSIC, state.music);
  for (const { type, id } of events) if (['enemy_hit', 'enemy_fall', 'enemy_rise'].includes(type) && id !== 'glocke' && !state.ending) assert.ok(state.enemies.some(e => e.id === id), `${type} ${id}`);
}
/** The help, the floor plan and the notebook. Not after every step: they take longer. */
function helpFinds(state) {
  if (state.ending || state.mode === 'dead') return;
  assert.ok(currentGoal(world, state).text);
  for (const task of tasks(world, state)) {
    assert.ok(find(world, task.at), task.at);
    assert.ok(Array.isArray(wayTo(world, state, task.room)), task.id);
  }
  if (state.case) for (const { open } of columnsOf(world, state)) assert.ok(open.length > 0);
}

const randomKeys = dice => ({ move: pick(dice, [-1, 0, 1, 1, between(dice, -1, 1)]), turn: pick(dice, [-1, 0, 0, 1, between(dice, -1, 1)]), run: chance(dice, 0.5), aim: chance(dice, 0.2) });
function randomPress(dice, state) {
  const any = () => Math.floor(between(dice, -1, 9)), { id: column, options } = pick(dice, world.case.columns), wants = state.mode !== 'play' || chance(dice, 0.02);
  return { fire: chance(dice, 0.03), use: chance(dice, 0.08), reload: chance(dice, 0.01), ui: wants && chance(dice, 0.15) ? { cmd: chance(dice, 0.25) ? 'close' : pick(dice, COMMANDS), slot: any(), from: any(), to: any(), index: any(),
    value: any(), note: pick(dice, Object.keys(world.notes)), herbs: types.HERBS.filter(() => chance(dice, 0.7)), column, option: pick(dice, options).id } : null };
}

const sum = { games: 0, hours: 0, steps: 0, deaths: 0, endings: {}, faults: 0, loaded: 0, saved: 0, languages: 0, difficulties: 0, rages: 0, most: 0 };

function play(seed) {
  const dice = { rngState: (seed * 48271 + 11) >>> 0 }, ending = ENDINGS[seed % 6], difficulty = LEVELS[Math.floor(seed / 6) % 3];
  const goal = { ending, skill: pick(dice, Object.keys(SKILL)), tour: chance(dice, 0.4), early: chance(dice, 0.5), wrong: pick(dice, [0, 0, 1, 2, 5]) };
  if (['guests', 'late'].includes(ending)) goal.solve = chance(dice, 0.5);
  const bot = new Bot(seed, goal);
  let state = createGame(world, seed, difficulty), saves = [copy(state)], rage = 0, keys = {}, deaths = 0, inVain = 0, farthest = 0, seconds = 0;
  const load = one => { state = copy(one); bot.reborn(state); rage = 0; };
  for (let i = 0; state.mode !== 'ending'; i++) {
    assert.ok(seconds < HOURS * 3600, `no end after ${HOURS} hours of play: ${state.room}, ${state.mode}, ${bot.doing}, ${deaths} deaths`);
    if (WILD && i % 60 === 0) {
      if (!rage && chance(dice, 0.004)) [rage, sum.rages] = [Math.round(between(dice, 60, 1500)), sum.rages + 1];
      if (chance(dice, 0.004)) [state, sum.saved] = [checkSaved(state), sum.saved + 1];
      if (saves.length > 1 && chance(dice, 0.0005) && state.mode !== 'dead') { load(pick(dice, saves)); sum.loaded++; }
      if (chance(dice, 0.01)) { speak(pick(dice, LANGUAGES)[0]); sum.languages++; }
      if (chance(dice, 0.002)) { state.difficulty = pick(dice, LEVELS); sum.difficulties++; }
    }
    if (rage && i % 30 === 0) keys = randomKeys(dice);
    const steps = footprints(state), input = rage ? { ...keys, ...randomPress(dice, state) } : bot.think(state), events = press(state, input);
    if (rage && !--rage) bot.reborn({ flags: bot.saved });
    check(state);
    checkEvents(events);
    steps(state, events);
    interfaceFinds(state, events);
    if (i % 600 === 0) helpFinds(state);
    sum.steps++;
    if (state.mode === 'play') seconds += types.STEP;
    for (const { type, from, state: before } of events) {
      if (type === 'save' || (type === 'mode' && from === 'door')) { saves.push(checkSaved(state)); if (state.time > farthest + 60) inVain = 0; }
      if (type === 'keep') saves.push(copy(before));
    }
    if (state.mode === 'dead') {
      deaths++;
      farthest = Math.max(farthest, state.time);
      if (++inVain % 6 === 0 && saves.length > 1) saves = saves.slice(0, Math.max(1, saves.length - inVain / 6));      // he takes an earlier report, and one that is older each time
      load(saves.at(-1));
    }
  }
  if (!WILD) assert.deepEqual([state.ending, state.difficulty], [ending, difficulty]);
  Object.assign(sum, { games: sum.games + 1, hours: sum.hours + seconds / 3600, deaths: sum.deaths + deaths, most: Math.max(sum.most, deaths) });
  const key = `${state.ending} ${difficulty}`;
  sum.endings[key] = (sum.endings[key] ?? 0) + 1;
}

await loadTexts(world, async path => JSON.parse(readFileSync(new URL(`../web/${path}`, import.meta.url), 'utf8')));
const untouched = JSON.stringify(world);
for (let seed = Number(first); seed < Number(first) + Number(games); seed++) {
  try { play(seed); } catch (error) {
    sum.faults++;
    console.log(`FAULT seed ${seed} ${kind}: ${error.message.split('\n')[0]} | ${(error.stack ?? '').split('\n').find(line => /web\/js|tests\//.test(line))?.trim()}`);
  }
  speak('en');
  if (JSON.stringify(world) !== untouched) { console.log(`FAULT seed ${seed}: the world has changed`); break; }
}
console.log(JSON.stringify({ first: Number(first), kind, ...sum, hours: Number(sum.hours.toFixed(1)) }));
