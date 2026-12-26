/** The guest book in the lobby: two questions in plain words, one after the other. The answer that goes home is chosen from the start. */
import { h, sign } from './dom.js';

export function createGuestBook({ world, cmd, close }) {
  const { title, questions } = world.guestBook;
  const text = h('p'), answers = h('div', { class: 'guest-answers' });
  const el = h('section', { class: 'screen guestbook', 'aria-label': title }, h('div', { class: 'guest-book' }, h('div', {}, h('h2', {}, title), text),
    h('div', {}, h('h2', {}, world.endings.guests.title), h('div', { class: 'guest-lines', 'aria-hidden': 'true' }, h('i'), h('i')), answers)));

  function ask(index) {
    const { text: words, yes, no } = questions[index];
    text.textContent = words;
    answers.replaceChildren(sign(yes.label, () => cmd({ cmd: 'yes' }), { key: 'yes' }), sign(no.label, () => cmd({ cmd: 'no' }), { key: 'no' }));
    answers.lastChild.focus();
  }
  return { el, ask, open() { ask(0); }, back: close };
}
