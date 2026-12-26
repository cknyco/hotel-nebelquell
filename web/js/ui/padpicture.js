/** Line drawing of a controller that does what the hands do: pressed parts fill, sticks lean, triggers rise. */
import { t } from '../i18n.js';
import { svg } from './dom.js';

const STICKS = { stick: [150, 146], look: [322, 206] };
const REACH = 13;                    // how far a stick leans in the drawing
const TURN = { up: 0, right: 90, down: 180, left: 270 };

const round = (name, x, y, r, text) => `<g data-control="${name}"><circle cx="${x}" cy="${y}" r="${r}"/><text x="${x}" y="${y + 6}">${text}</text></g>`;
const small = (name, x, y, text) => `<g data-control="${name}"><circle cx="${x}" cy="${y}" r="8"/><text class="pp-word" x="${x}" y="${y - 16}">${text}</text></g>`;
const petal = (name) => `<path data-control="${name}" d="M198 200l-11-12v-20a5 5 0 0 1 5-5h12a5 5 0 0 1 5 5v20z" transform="rotate(${TURN[name]} 198 206)"/>`;
const shoulder = (name, x, text) => `<g data-control="${name}"><rect x="${x}" y="58" width="96" height="20" rx="9"/><text class="pp-word" x="${x + 48}" y="73">${text}</text></g>`;
const trigger = (name, x, text) => `<g data-control="${name}"><rect x="${x}" y="8" width="72" height="42" rx="12"/>
  <rect class="pp-level" x="${x}" y="8" width="72" height="42" rx="12"/><text x="${x + 36}" y="35">${text}</text></g>`;
const lever = (name, press) => { const [x, y] = STICKS[name]; return `<g data-control="${press}"><circle class="pp-well" cx="${x}" cy="${y}" r="36"/>
  <g class="pp-lever" data-stick="${name}"><circle cx="${x}" cy="${y}" r="23"/><circle class="pp-thumb" cx="${x}" cy="${y}" r="13"/></g></g>`; };

const markup = () => `${trigger('lt', 96, 'LT')}${trigger('rt', 352, 'RT')}${shoulder('lb', 84, 'LB')}${shoulder('rb', 340, 'RB')}
  <path class="pp-body" d="M146 86h228c46 0 72 22 86 66c17 54 33 118 19 150c-10 23-41 21-62-4c-19-22-34-36-61-36H164c-27 0-42 14-61 36c-21 25-52 27-62 4c-14-32 2-96 19-150c14-44 40-66 86-66z"/>
  ${lever('stick', 'ls')}${lever('look', 'rs')}${['up', 'right', 'down', 'left'].map(petal).join('')}
  ${round('y', 376, 118, 15, 'Y')}${round('x', 346, 148, 15, 'X')}${round('b', 406, 148, 15, 'B')}${round('a', 376, 178, 15, 'A')}
  ${small('view', 230, 140, t('View'))}${small('menu', 290, 140, t('Menu'))}
  <path class="pp-arrow" d="M150 88l13 17h-8v12h-10v-12h-8z"/>`;

export function createPadPicture() {
  const el = svg('30 0 460 324', markup(), 'pad-picture');
  const parts = [...el.querySelectorAll('[data-control]')];
  const levels = Object.fromEntries(['lt', 'rt'].map((name) => [name, el.querySelector(`[data-control="${name}"] .pp-level`)]));
  const levers = Object.fromEntries(Object.keys(STICKS).map((name) => [name, el.querySelector(`[data-stick="${name}"]`)]));
  const arrow = el.querySelector('.pp-arrow');
  return {
    el,
    /** state: see gamepad.js. asked: name of the control the player should press now, or undefined. */
    set(state, asked) {
      for (const part of parts) {
        part.classList.toggle('on', Boolean(state.on[part.dataset.control]));
        part.classList.toggle('asked', part.dataset.control === asked);
      }
      for (const [name, level] of Object.entries(levels)) level.style.transform = `scaleY(${state[name]})`;
      for (const [name, lever] of Object.entries(levers)) lever.style.transform = `translate(${state[name].x * REACH}px, ${state[name].y * REACH}px)`;
      const way = asked?.startsWith('stick_') ? asked.slice(6) : null;
      arrow.classList.toggle('on', Boolean(way));
      if (way) arrow.setAttribute('transform', `rotate(${TURN[way]} ${STICKS.stick.join(' ')})`);
    },
  };
}
