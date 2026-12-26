/** The guest book in the lobby. It asks twice, in plain words; two times yes, and the two of them stay for good. */
import { emit, setMode, sound } from './bus.js';
import { end } from './finale.js';

/** What is kept is the moment before: whoever goes on from there after the ending stands in front of the book, and it is shut. */
export function openBook(g) {
  emit(g, 'keep', { state: JSON.parse(JSON.stringify(g.state)) });
  setMode(g, 'sign');
  ask(g, 0);
}

function ask(g, index) {
  g.state.question = index;
  emit(g, 'question', { index });
}

function shut(g) {
  delete g.state.question;
  setMode(g, 'play');
}

function yes(g) {
  const { world, state } = g;
  if (state.question + 1 < world.guestBook.questions.length) return ask(g, state.question + 1);
  delete state.question;
  sound(g, 'pen_write');
  end(g, 'guests');
}

const COMMANDS = { yes, no: shut, close: shut };
export const bookCommand = (g, ui) => COMMANDS[ui.cmd]?.(g, ui);
