/** The words of the hints about the buttons, and their place: above the prompt, or at the top left while Jhon stands there. */
import { t } from '../i18n.js';
import { pressesToFree } from '../sim/steeped.js';
import { h } from './dom.js';

/** Names in braces are controls, see prompts.js; {count} is a number. The rules choose one, see sim/hints.js. */
export const TEXT = {
  walk: 'Walk and turn with {walk}.',
  run: 'Hold {run} while you walk, and Jhon runs.',
  take: 'What glints can be taken. Go up to it and press {use}.',
  aim: 'Hold {aim} to aim.',
  fire: 'Hold {aim} and press {fire} to shoot.',
  free: 'Press {use} {count} times, quickly.',
  reload: 'Few rounds left. Lower the weapon and press {reload}.',
  heal: 'Jhon is hurt. Open the pockets with {pockets} and choose something that heals.',
  pockets: 'What you find goes into the pockets. Open them with {pockets}.',
};
const KEEP = Object.fromEntries(['walk', 'run', 'use', 'aim', 'fire', 'reload', 'pockets', 'count'].map((name) => [name, `{${name}}`]));

/** hint: see prompts.js. behind: see behind.js. places: where it may go, the usual one first; it is the first thing there. */
export function createHints({ settings, hint, behind, places }) {
  const el = h('p', { class: 'hud-hint', role: 'status' });
  let shown = '';

  function write(name, state) {
    const words = t(TEXT[name], KEEP).split(/\{(\w+)\}/);         // every second one is a name
    const label = (key) => (key === 'count' ? String(pressesToFree(state)) : hint(key));
    const parts = words.map((word, i) => (i % 2 ? label(word) : word)), key = parts.join('|');
    if (key === shown) return;
    shown = key;
    el.replaceChildren(...parts.map((part, i) => (i % 2 && words[i] !== 'count' ? h('kbd', {}, part) : t(part))));
  }

  return (state) => {
    const name = settings.hints ? state.hints?.now : null;
    if (!name) return el.remove();
    write(name, state);
    if (!el.parentElement) places[0].prepend(el);
    if (behind(el, state)) places.find((place) => place !== el.parentElement).prepend(el);
    el.classList.toggle('aside', behind(el, state));
  };
}
