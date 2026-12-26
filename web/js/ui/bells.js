/** Puzzle stage of the four bells. Each strike is also visible: the bell swings, rings spread, a chalk number appears. */
import { t } from '../i18n.js';
import { captionFor } from './captions.js';
import { h, svg } from './dom.js';
import { animalMarkup } from './icons.js';

/** Size of the bell and pace of its rings: small and quick for a high note, large and slow for a low one. */
const VOICE = { bell_lark: [0.62, 0.35], bell_blackbird: [0.74, 0.5], bell_stag: [0.88, 0.75], bell_ox: [1, 1.1] };
export const ORDER = ['1st', '2nd', '3rd', '4th'];
const WRONG_SECONDS = 1.6;

function picture(sound, size) {
  return svg('0 0 200 240', `<g class="rings"><circle cx="100" cy="150" r="60"/><circle cx="100" cy="150" r="60"/><circle cx="100" cy="150" r="60"/></g>
    <path class="cord" d="M100 0V${210 - 196 * size}"/>
    <g transform="translate(${100 - 100 * size} ${206 - 200 * size}) scale(${size})"><g class="bell">
    <path class="bell-body" d="M86 18a14 14 0 0 1 28 0l-2 8c30 6 40 28 42 64c1 34 10 52 26 72v14H20v-14c16-20 25-38 26-72c2-36 12-58 42-64z"/>
    <path class="bell-line" d="M50 74h100M27 154h146M34 142h132"/><circle class="clapper" cx="100" cy="186" r="13"/>
    <g class="animal" transform="translate(59 74) scale(.82)">${animalMarkup(sound)}</g><path class="bell-shine" d="M66 60c-9 16-9 38-11 64"/></g></g>`, 'bell-picture');
}

export function createBells(puzzle, strike) {
  const struck = h('p', { class: 'struck', role: 'status' });
  const bells = puzzle.labels.map((name, i) => {
    const sound = puzzle.sounds[i], [size, pace] = VOICE[sound];
    const number = h('span', { class: 'chalk-number' });
    const knob = h('button', { class: 'knob bell-button', type: 'button', style: `--pace:${pace}s`, 'aria-label': t('Strike the {name}', { name }),
      onclick: () => { knob.focus(); hit(i); } }, picture(sound, size));
    return { sound, number, knob, el: h('div', { class: 'control' }, knob, h('span', { class: 'control-name' }, name), number) };
  });
  let holding = 0;
  let shown = [];                // order as chalked up
  let seen = '';                 // the rules' order when it was last taken over

  function hit(i) {
    if (holding > 0) {                     // the first bell of the next try: the rules count it already
      holding = 0;
      shown = [];
    }
    const { knob, sound } = bells[i];
    bells.forEach((bell) => bell.knob.classList.remove('struck-now'));
    void knob.offsetWidth;                 // restarts the swing when the same bell is struck again
    knob.classList.add('struck-now');
    shown.push(i);
    chalk();
    struck.textContent = `${captionFor(sound).text}.`;
    strike(i);
  }

  const chalk = () => bells.forEach((bell, i) => {
    bell.number.textContent = shown.flatMap((v, at) => (v === i ? [t(ORDER[at])] : [])).join(' ');
  });

  return {
    el: h('div', { class: 'stage bells' }, h('div', { class: 'bell-row' }, bells.map((b) => b.el)), struck),
    knobs: bells.map((b) => b.knob),
    ok: hit,
    /** The rules clear the order at once; the chalk numbers stay a moment so that the try can be read again. */
    wrong() {
      seen = null;
      holding = WRONG_SECONDS;
    },
    sync(values, dt) {
      holding -= dt;
      if (holding > 0 || values.join() === seen) return;
      seen = values.join();
      shown = [...values];
      chalk();
    },
  };
}
