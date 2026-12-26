/** The sign that asks to turn a telephone that is held upright: the picture is wide, and upright it would be as small as a stamp. */
import { h, svg } from './dom.js';

const TABLET = 600;           // pixels of the shorter side
const PICTURE = `<g class="ts-phone"><rect x="66" y="22" width="68" height="116" rx="11"/><path d="M93 30h14"/>
  <g class="ts-house"><path class="ts-hill" d="M72 94l17-26 12 15 9-11 18 24v16H72z"/><path class="ts-lit" d="M94 98h5v7h-5zM103 98h5v7h-5z"/></g></g>
  <path class="ts-way" d="M150 40a74 74 0 0 1 22 48"/><path class="ts-tip" d="M172 101l-9-14h17z"/>`;

export function createTurnSign() {
  const upright = matchMedia('(orientation: portrait)'), tablet = Math.min(screen.width, screen.height) >= TABLET;
  const el = h('section', { class: 'turn-sign', role: 'alertdialog', 'aria-label': 'Please turn the screen', hidden: true }, h('div', { class: 'ts-plate' }, svg('30 10 160 140', PICTURE, 'ts-picture'),
    h('h2', {}, tablet ? 'Please turn the tablet.' : 'Please turn the telephone.'), h('p', {}, 'The house is wide, and there is much to see in it.'),
    h('p', { class: 'ts-lock' }, 'If the picture does not turn, the rotation lock is on.')));
  return {
    el,
    /** Shows the sign if it is needed, and says whether it is up. */
    sync(touching) {
      const up = touching && upright.matches;
      if (el.hidden === up) el.hidden = !up;
      return up;
    },
  };
}
