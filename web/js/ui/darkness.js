/**
 * The browser can take the picture away while the game runs: when the graphics process fails, on a Mac that has slept, or under far too much load. Then
 * the night stands still behind a plain sentence, and goes on by itself as soon as the picture is back. If it does not come back, the player reads what helps.
 */
import { t } from '../i18n.js';
import { h } from './dom.js';

export const WAITS = 'The picture is gone for a moment. The night waits, and goes on by itself.';
export const GONE = 'The picture does not come back. Load the page again: the night goes on from the last save.';
const LONG = 15000;                // milliseconds after which he is told

/** ui: the element of the interface; the sentence lies over it. rebuild(): makes the picture anew, a promise. Create it before the interface: its key
 *  listener has to be the first, so that no press goes to a screen that nobody sees. */
export function createDarkness(ui, canvas, rebuild) {
  const line = h('p'), el = h('section', { class: 'darkness', role: 'alert', hidden: true }, line);
  let lost = false, turn = 0, timer = null;      // turn: how often the picture has gone or come; whoever is late with it no longer counts
  ui.after(el);

  canvas.addEventListener('webglcontextlost', (event) => {
    event.preventDefault();        // without this the browser never gives it back
    lost = true;
    turn += 1;
    line.textContent = t(WAITS);
    clearTimeout(timer);
    timer = setTimeout(() => { line.textContent = t(GONE); }, LONG);
  });
  canvas.addEventListener('webglcontextrestored', async () => {
    const mine = turn += 1;
    try { await rebuild(); } catch (error) { console.error('the picture could not be made again', error); return; }
    if (mine !== turn) return;
    clearTimeout(timer);
    lost = false;
  });
  for (const type of ['keydown', 'mousedown', 'pointerdown']) addEventListener(type, (event) => {
    if (el.hidden || event.metaKey || event.ctrlKey || event.code === 'F5') return;         // he may load the page again
    event.preventDefault();
    event.stopImmediatePropagation();
  }, { capture: true });

  return {
    /** Once per frame. needed: the picture of the room is to be seen now; title, introduction and credits do without it. True while the night has to wait. */
    covers(needed) {
      el.hidden = !(lost && needed);
      return !el.hidden;
    },
  };
}
