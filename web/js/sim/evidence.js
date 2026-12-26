/**
 * The black slips of "The Night of the Masks" and what they have told so far, and what Jhon has struck out of the notebook himself.
 * Dealing and thinking is in case.js, which remembers nothing; here is what this night has found: state.case, see CaseState in types.js.
 * Jhon has no eye for the slips before he has the notebook to put them in, that is before he has been upstairs: until then the night is the one of 24 December.
 *
 * The marks are the player's: state.case.marks, one list of struck names per column. On Relaxed a slip strikes out what it rules out, as
 * the notebook always did; on Normal and Hard the notebook never strikes anything, and the player does it himself. A save with slips but
 * without marks begins with what the slips rule out, so that nothing is lost.
 *
 * The interface asks hasNotebook(), cluesOf(), namesLeft(), marksOf(), struckOut() and slipsIn(), and never looks at the answer or at which fact lies where.
 */
import { emit, setMode, sound } from './bus.js';
import { clue, deal, ruledOut, wanted } from './case.js';
import { rulesOf } from './difficulty.js';

const columnIds = world => world.case.columns.map(({ id }) => id);

/** He has it since he stepped out of the lift for the first time. */
export const hasNotebook = ({ visited }) => visited.includes('corridor');

/** The case of a night that has not begun yet. */
export const newCase = (world, seed) => ({
  ...deal(world, seed), found: [], rings: Object.fromEntries(columnIds(world).map(id => [id, null])), lit: [], wrong: 0,
  marks: Object.fromEntries(columnIds(world).map(id => [id, []])),
});

/** A save from before there was a case gets one with its next step; until then it is dealt anew each time, and always the same. */
export const caseOf = (world, state) => state.case ?? newCase(world, state.rngState);

/** What the slips say that he has found, oldest first. */
export function cluesOf(world, state) {
  const own = caseOf(world, state);
  return own.found.map(fact => clue(world, own, fact));
}

/** What the slips have struck out, with the facts against each: {who: {wimmer: ['smokes'], ...}, tool: {...}, place: {...}}. */
export const struckOut = (world, state) => ruledOut(world, cluesOf(world, state));

/** The names he has struck out himself, per column: {who: ['wimmer'], ...}. Without marks in the save: what the slips rule out. */
export function marksOf(world, state) {
  const own = caseOf(world, state);
  return own.marks ?? Object.fromEntries(Object.entries(struckOut(world, state)).map(([column, options]) => [column, Object.keys(options)]));
}

/** Who, what and where is still possible by his marks: {who: ['tobler', ...], ...}. A lit ring settles its column, and so does nothing else. */
export function namesLeft(world, state) {
  const { lit, rings } = caseOf(world, state), marks = marksOf(world, state);
  return Object.fromEntries(columnIds(world).map(column => [column, lit.includes(column) ? [rings[column]]
    : world.case.columns.find(({ id }) => id === column).options.map(({ id }) => id).filter(id => !marks[column].includes(id))]));
}

/** Places in a room where he can take a slip now: Spots of world.case. */
export function slipsIn(world, state, room) {
  if (!hasNotebook(state)) return [];
  const { spots, found } = caseOf(world, state);
  return world.case.spots.filter(({ id, room: where }) => where === room && Object.keys(spots).some(fact => spots[fact] === id && !found.includes(fact)));
}

/** Places of the slips that still tell something new, in the order of world.case.spots. */
export function slipsWanted(world, state) {
  const { spots, lit } = caseOf(world, state), column = fact => world.case.facts.find(({ id }) => id === fact).column;
  const facts = wanted(world, cluesOf(world, state)).filter(fact => !lit.includes(column(fact)));
  return world.case.spots.filter(({ id }) => facts.some(fact => spots[fact] === id));
}

/** He picks up a slip: he reads it, it goes into the notebook. On Relaxed the names that it rules out are struck out by the notebook. */
export function takeSlip(g, { id: spot }) {
  const { world, state } = g, { case: own, notebook, journal } = state, before = struckOut(world, state), names = namesLeft(world, state);
  const fact = Object.keys(own.spots).find(one => own.spots[one] === spot), { title, text, means } = clue(world, own, fact);
  const line = `slip:${fact}`, marks = marksOf(world, state);
  own.found.push(fact);
  own.marks = marks;
  journal.push(line);
  notebook.fresh.push(line);
  sound(g, 'slip_open');
  emit(g, 'slip', { fact, title, text, means, spot });
  emit(g, 'journal', { id: line, text: means });
  if (rulesOf(state).notebookStrikes) {
    for (const [column, options] of Object.entries(struckOut(world, state))) {
      if (own.lit.includes(column)) continue;                 // settled before, there is nothing left to strike out
      for (const option of Object.keys(options)) {
        if (before[column][option] || marks[column].includes(option)) continue;
        marks[column].push(option);
        notebook.struck.push({ column, option, fact });
        emit(g, 'strike', { column, option, fact });
      }
    }
  }
  settle(g, names);
  setMode(g, 'notebook');
}

/** Tells of every column in which one name is left now, and were more before. */
export function settle(g, before) {
  for (const [column, names] of Object.entries(namesLeft(g.world, g.state))) {
    if (names.length === 1 && before[column].length > 1) emit(g, 'column', { column, option: names[0] });
  }
}
