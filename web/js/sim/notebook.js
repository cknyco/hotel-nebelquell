/**
 * Jhon's sketchbook, in which he keeps the case and nothing else. He has it from the moment he first steps out of the lift. Every black slip
 * enters itself, with what it rules out (evidence.js), and so does one line about each thing he learns: world.notebook.journal, whose ids say
 * when. state.journal holds what has been written, state.notebook what is new since it was last open, so that the page can show it being written.
 *
 * It remembers everything and thinks nothing. What he strikes out in it is his mark (state.case.marks): he strikes and takes back as often as he
 * likes. Only on Relaxed does a slip strike out by itself (evidence.js). Once, after the telephone call up here, the page "How it is solved" opens
 * by itself and waits for a button: state.notebook.explain is 'due' until then, and 'read' from then on, also for any save that has the book.
 */
import { emit, setMode, sound } from './bus.js';
import { caseOf, hasNotebook, marksOf, namesLeft, settle } from './evidence.js';

const NEWS = ['flag', 'note', 'room'];      // events after which there may be a line
const PENCIL = 0.25;                        // how loud he writes while the notebook is shut

/** Does the test of a line hold? "flag", "read:<note>" or "visited:<room>" */
export function isTrue(state, test) {
  const [kind, id] = test.split(':');
  return id ? { read: state.notes, visited: state.visited }[kind].includes(id) : Boolean(state.flags[test]);
}

/** What a save from before there was a case lacks: the marks start with what the slips rule out, and the page of how it is solved is read
 *  already where there is a notebook and he has been told of the case. */
export function remember(world, state) {
  state.case ??= caseOf(world, state);
  state.case.marks ??= marksOf(world, state);
  state.journal ??= [];
  state.notebook ??= { fresh: [], struck: [] };
  state.notebook.explain ??= hasNotebook(state) && isTold(state) ? 'read' : 'due';
}

/** Has Christoph told him of the game of 1962? By telephone, or beside him if he was free before Jhon came up here. */
const isTold = ({ flags, room }) => Boolean(flags.call_4 || (flags.rescued && room === 'corridor' && (flags['done:corridor_arrive_together'] || flags['done:corridor_arrive'])));

export function updateNotebook(g) {
  const { world, state, events } = g;
  if (state.ending || !hasNotebook(state) || !events.some(({ type }) => NEWS.includes(type))) return;
  for (const line of world.notebook.journal) if (!state.journal.includes(line.id) && isTrue(state, line.id)) write(g, line);
}

/** Once, when Christoph has told him of it: the sketchbook opens on "How it is solved" by itself, and waits for a button. Never in a dialogue. */
export function teach(g) {
  const { state } = g;
  if (state.notebook.explain !== 'due' || !hasNotebook(state) || !isTold(state) || state.mode !== 'play' || state.dialogue || state.subtitles) return;
  state.notebook.explain = 'read';
  state.notebook.teach = true;
  openNotebook(g);
}

function write(g, { id, text }) {
  const { journal, notebook } = g.state;
  journal.push(id);
  notebook.fresh.push(id);
  if (!g.events.some(e => e.type === 'sound' && e.name === 'notebook_write')) sound(g, 'notebook_write', null, PENCIL);
  emit(g, 'journal', { id, text });
}

export function openNotebook(g) {
  sound(g, 'notebook_open');
  setMode(g, 'notebook');
}

function close(g) {
  Object.assign(g.state.notebook, { fresh: [], struck: [], teach: false });
  sound(g, 'notebook_open');
  setMode(g, 'play');
}

/** He strikes a name out, or takes it back. Nothing is said about whether it is right: that is for the clock. A lit column is settled. */
function mark(g, { column, option }) {
  const { world, state } = g, own = state.case;
  if (!world.case.columns.some(c => c.id === column && c.options.some(o => o.id === option)) || own.lit.includes(column)) return;
  const before = namesLeft(world, state), list = own.marks[column], at = list.indexOf(option);
  if (at >= 0) list.splice(at, 1); else list.push(option);
  sound(g, at >= 0 ? 'ui_move' : 'notebook_strike');
  emit(g, 'mark', { column, option, struck: at < 0 });
  settle(g, before);
}

const COMMANDS = { close, notebook: close, mark };
export const notebookCommand = (g, ui) => COMMANDS[ui.cmd]?.(g, ui);
