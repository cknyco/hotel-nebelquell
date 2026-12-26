/** "New night": how hard it is going to be. Then the introduction, while the first room is loaded. */
import { h, sign } from './dom.js';

export const NIGHTS = [
  ['relaxed', 'Relaxed', 'Blows and bites take half as much, three presses shake off a grip, and there is more ammunition.'],
  ['normal', 'Normal', 'Blows and bites take their full toll, a grip holds twice as long, and every round counts.'],
  ['hard', 'Hard', 'Blows and bites take half as much again, there is less ammunition, and Herr Glocke gets up sooner.'],
];

export function createNight({ act, close, tell }) {
  const begin = (difficulty) => { act({ type: 'prepare' }); tell(() => act({ type: 'new', difficulty })); };
  const el = h('section', { class: 'screen night', 'aria-label': 'New night' }, h('div', { class: 'plate night-plate' },
    h('h2', {}, 'How hard shall the night be?'),
    h('div', { class: 'night-choices' }, NIGHTS.map(([difficulty, label, hint]) => sign(label, () => begin(difficulty), { hint }))),
    h('p', { class: 'night-notebook' }, 'On Relaxed the sketchbook strikes out for you; on Normal and Hard you strike out the names yourself, and on Hard you draw the conclusions too.'),
    h('p', {}, 'You can change this in the settings at any time during the night.'),
    h('footer', {}, sign('Back', () => close(), { className: 'small' }))));
  return { el, back: close };
}
