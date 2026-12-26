/** Conversations: the speaker's portrait on a guest card, the line next to it. */
import { t } from '../i18n.js';
import { h } from './dom.js';
import { portrait } from './portrait.js';

const NAMES = { jhon: 'Jhon', christoph: 'Christoph' };
/** Of whoever speaks: one of the two, or a person of the case behind a mask. Nothing for the narrator. */
export const nameOf = (world, who) => NAMES[who] ?? world.case.columns[0].options.find(({ id }) => id === who)?.name ?? '';

export function createDialogue({ world, next, hint }) {
  const picture = h('div', { class: 'guest-photo' });
  const name = h('span', { class: 'guest-name' });
  const card = h('figure', { class: 'guest-card' }, picture, name);
  const text = h('p', { class: 'line-text' });
  const more = h('span', { class: 'line-more' });
  const box = h('div', { class: 'talk-box', 'aria-live': 'polite' }, card, h('div', { class: 'line' }, text, more));
  const el = h('section', { class: 'screen talk', 'aria-label': 'Conversation', onclick: () => next() }, box);
  let shown = '';

  return {
    el,
    open() { shown = ''; },
    /** With fingers only two lines are seen at once: shows the next two of a longer text, and says whether there were any. */
    more() {
      const before = text.scrollTop;
      text.scrollTop += text.clientHeight;
      return text.scrollTop - before > 4;
    },
    sync(state) {
      const { id, line } = state.dialogue ?? {};
      if (!id || shown === `${id}/${line}`) return;
      shown = `${id}/${line}`;
      const { lines } = world.dialogue[id];
      const { who, portrait: face, text: words } = lines[line];
      box.className = `talk-box ${who ? (who in NAMES ? who : 'masked') : 'told'}`;
      picture.replaceChildren(...(face ? [portrait(face)] : []));
      name.textContent = nameOf(world, who);
      text.textContent = words;
      text.scrollTop = 0;
      more.replaceChildren(...(hint.touch?.() ? ['\u25b8'] : [h('kbd', {}, hint('use')), ` ${t('{at} of {count}', { at: line + 1, count: lines.length })}`]));
      text.getAnimations().forEach((a) => a.cancel());
      text.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 220 });
    },
    on(action) {
      if (action === 'ok' || action === 'back') next();
      return true;
    },
  };
}
