/**
 * The Midnight Clock in the ballroom: three brass rings, who, with what and where, and as many tries as he likes. A ring that was
 * right stays lit and locked. Being wrong costs a fright and wakes one dancer, three times at most. When all three are right it has been
 * said aloud: everybody in the house lies down for good, Herr Glocke stops hunting, and only the one in the mask stays up.
 */
import { emit, setMode, sound } from './bus.js';
import { check } from './case.js';
import { namesLeft, settle } from './evidence.js';
import { chance } from './rng.js';
import { layToRest, letLoose } from './steeped.js';
import { applyEffect, setFlag, startDialogue } from './story.js';
import { ACT2_ROOMS } from './types.js';

const HEAD_START = 2.5;         // seconds before the one in the mask comes after him
const PIPES = 45;               // seconds between two whispers in the pipes, on average

export const openClock = g => setMode(g, 'accuse');

const isName = (world, column, option) =>
  Boolean(world.case.columns.find(({ id }) => id === column)?.options.some(({ id }) => id === option));

const COMMANDS = {
  close: g => setMode(g, 'play'),

  turn(g, { column, option }) {
    const { world, state: { case: { rings, lit } } } = g;
    if (!isName(world, column, option) || lit.includes(column)) return sound(g, 'ui_error');
    rings[column] = option;
    sound(g, 'ring_turn');
    emit(g, 'ring', { column, option });
  },

  accuse(g) {
    const { world, state } = g, own = state.case, names = namesLeft(world, state);
    if (Object.values(own.rings).includes(null)) return sound(g, 'ui_error');
    const right = check(own.answer, own.rings), solved = right.length === world.case.columns.length;
    if (right.length > own.lit.length) sound(g, 'ring_lock');
    own.lit = right;
    if (!solved) own.wrong++;
    emit(g, 'accuse', { right: [...right], wrong: own.wrong });
    settle(g, names);
    if (solved) solve(g);
    else startle(g);
  },
};
export const clockCommand = (g, ui) => COMMANDS[ui.cmd]?.(g, ui);

function startle(g) {
  const { world: { case: { clock } }, state } = g, flag = clock.wakes[state.case.wrong - 1];
  setMode(g, 'play');
  if (flag) setFlag(g, flag);
  applyEffect(g, clock.wrong);
  emit(g, 'blackout', { seconds: clock.blackout });
}

const guiltyPerson = ({ world, state }) => world.case.columns[0].options.find(({ id }) => id === state.case.answer.who);

function solve(g) {
  const { world: { case: { clock } }, state } = g;
  emit(g, 'solved', { ...state.case.answer });
  applyEffect(g, clock.right);
  state.stalker.phase = 'absent';
  layToRest(g);
  startDialogue(g, guiltyPerson(g).dialogue);
}

/** After a dialogue: if it was the confession, the house comes to rest, and the one in the mask does not. */
export function afterDialogue(g, id) {
  const { world: { case: { clock } }, state } = g;
  if (id !== guiltyPerson(g).dialogue) return;
  sound(g, 'all_rest');
  applyEffect(g, state.companion.state === 'follow' ? clock.together : clock.alone);
  letLoose(g, HEAD_START);
  emit(g, 'mask', { by: state.room });
}

/** Until somebody has said it, the pipes ask upstairs and in the cellar who it was. Where Herr Glocke does not come, it is quiet. */
export function runPipes(g) {
  const { world, state } = g;
  if (!state.flags.case_solved && ACT2_ROOMS.includes(state.room) && !world.stalker.safeRooms.includes(state.room) && chance(state, g.dt / PIPES)) sound(g, 'pipes_who', null, 0.4);
}
