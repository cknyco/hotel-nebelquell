/**
 * The very last picture: out of the evening light in which the train has arrived, the terrace, whole, very slowly and without a word. Their song
 * from SoundCloud begins as it appears and runs to its end (see song.js); then it grows dark, and the title comes by itself. A or the menu
 * button leads there sooner, and B once more into the train.
 */
import { h } from './dom.js';

const DUSK = 3.2, SOON = 0.9;         // seconds until the title: after the song, and after a press

export function createTerrace({ song, back, toTitle }) {
  const picture = h('img', { class: 'terrace-picture', loading: 'lazy', src: 'assets/ours/terrace.webp', alt: '' });
  const el = h('section', { class: 'screen terrace', 'aria-label': '' }, h('div', { class: 'terrace-warmth' }), picture, h('div', { class: 'terrace-light' }), h('div', { class: 'terrace-dusk' }));
  let left = null;                    // seconds until the title, once it is over
  function leave(seconds) {
    if (left !== null && left <= seconds) return;
    left = seconds;
    el.style.setProperty('--dusk', `${seconds}s`);
    el.classList.add('over');
  }
  el.addEventListener('click', () => leave(SOON));
  return {
    el,
    /** Fetches the picture; before that nobody needs it. */
    prepare() { picture.loading = 'eager'; },
    open() {
      left = null;
      el.classList.remove('over');
      song.end(() => leave(DUSK));
    },
    poll(dt) {
      if (left === null || (left -= dt) > 0) return;
      left = null;
      toTitle();
    },
    back,
    skip: () => leave(SOON),
    on(action) {
      if (action === 'back') return false;
      if (!['up', 'down', 'left', 'right'].includes(action)) leave(SOON);
      return true;
    },
  };
}
