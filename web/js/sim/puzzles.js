/** The four puzzles: barometer dials, valves, bells, and the numbers of a safe. */
import { emit, setMode, sound } from './bus.js';
import { clamp } from './geometry.js';
import { rouse } from './steeped.js';
import { applyEffect } from './story.js';

export function openPuzzle(g, id) {
  const { kind, start } = g.world.puzzles[id], own = g.state.puzzles[id] ??= { values: [...start], solved: false };
  g.state.puzzle = id;
  if (kind === 'bells') own.values = [];
  emit(g, 'puzzle_open', { id });
  setMode(g, 'puzzle');
}

function close(g) {
  g.state.puzzle = null;
  setMode(g, 'play');
}

const COMMANDS = {
  close,

  set(g, { index, value }) {
    const { id, def, own } = open(g);
    if (def.kind === 'bells' || !(index in own.values)) return;
    own.values[index] = clamp(Math.round(value), 0, def.max ?? def.marks.length - 1);
    sound(g, def.kind === 'valves' ? 'valve_turn' : def.marks ? 'barometer_turn' : 'safe_dial');
    emit(g, 'puzzle_change', { id, values: [...own.values] });
  },

  confirm(g) {
    if (open(g).def.kind !== 'bells') test(g);
  },

  strike(g, { index }) {
    const { id, def, own } = open(g);
    if (def.kind !== 'bells' || !(index in def.sounds)) return;
    own.values.push(index);
    sound(g, def.sounds[index]);
    emit(g, 'puzzle_change', { id, values: [...own.values] });
    if (own.values.length < def.solution.length) return;
    if (test(g)) return;
    own.values = [];
    rouse(g);                                               // "you will only wake the guests"
  },
};

export const puzzleCommand = (g, ui) => COMMANDS[ui.cmd]?.(g, ui);

function open(g) {
  const id = g.state.puzzle;
  return { id, def: g.world.puzzles[id], own: g.state.puzzles[id] };
}

function test(g) {
  const { id, def, own } = open(g);
  own.solved = def.solution.every((value, i) => value === own.values[i]);
  if (own.solved) {
    sound(g, 'puzzle_solved');
    emit(g, 'puzzle_solved', { id });
    close(g);
    applyEffect(g, def.effect);
  } else {
    sound(g, 'puzzle_wrong');
    emit(g, 'puzzle_wrong', { id, text: def.wrong });
  }
  return own.solved;
}
