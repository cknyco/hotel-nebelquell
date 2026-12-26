/** A picture of theirs from near by: alone, large and still on a dark ground, its one line beneath. The world waits, and any button closes it. */
import { h } from './ui/dom.js';

/** Stands before the interface in the page, so that the player of their song stays in sight; closeup.css hides the rest. Create it before the
 *  interface: its key listener has to be the first. */
export function createCloseup(ui, pads, settings) {
  const picture = h('img', { class: 'closeup-picture', alt: '' }), line = h('p'), el = h('section', { class: 'closeup', hidden: true }, picture, line);
  let released = false, leaving = false;           // the button that opened it is up again; the one that closes it is still down
  ui.before(el);

  const close = () => { el.hidden = true; };
  function press(event) {
    if (el.hidden || event.metaKey || event.repeat) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    close();
  }
  for (const type of ['keydown', 'mousedown']) addEventListener(type, press, { capture: true });
  addEventListener('pointerdown', (event) => { if (event.pointerType !== 'mouse') press(event); }, { capture: true });      // a finger, before touchpad.js hears of it

  return {
    get open() { return !el.hidden; },
    show(name, text) {
      picture.src = `assets/ours/${name}.webp`;
      line.textContent = text;
      el.style.setProperty('--text', settings.textSize);
      el.hidden = released = leaving = false;
    },
    /** Once per frame. It goes when the button is up again: nothing of the press is left for the game. */
    poll() {
      if (el.hidden) return;
      const down = Object.keys(pads.read().on).some((name) => !/^(stick|look)_/.test(name));
      if (!released) released = !down;
      else if (down) leaving = true;
      else if (leaving) close();
    },
  };
}
