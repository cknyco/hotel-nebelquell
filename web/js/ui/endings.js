/** The six endings: the house in the light of that morning, and the closing lines one after the other. */
import { t } from '../i18n.js';
import { h, sign } from './dom.js';
import { scene } from './scene.js';
import { poster } from './title.js';

/** With large letters only a strip out of the middle of the drawing is seen. Where that is too high, by how much it lies lower. */
const LOW = { midnight: 45 };

export function createEnding({ world, onOpen, onDone }) {
  const picture = h('div', { class: 'ending-picture' });
  const title = h('h1');
  const lines = h('div', { class: 'ending-lines', 'aria-live': 'polite' });
  const more = sign('Go on', () => next(), { key: 'more' });
  const el = h('section', { class: 'screen ending' }, picture, h('div', { class: 'ending-words' }, title, lines, more));
  let text = [];
  let at = 0;

  function next() {
    if (at === text.length) return onDone();
    lines.append(h('p', {}, text[at]));
    at += 1;
    if (at === text.length) more.querySelector('.sign-label').textContent = t('Credits');
  }

  return {
    el,
    back: () => next(),
    open(state) {
      const ending = world.endings[state.ending];
      onOpen(state.ending);
      el.dataset.ending = state.ending;
      const drawing = poster(scene(state.ending));
      if (LOW[state.ending]) drawing.setAttribute('viewBox', `0 ${LOW[state.ending]} 1600 1000`);
      picture.replaceChildren(drawing);
      title.textContent = ending.title;
      lines.replaceChildren();
      more.querySelector('.sign-label').textContent = t('Go on');
      text = ending.text;
      at = 0;
      next();
    },
  };
}
