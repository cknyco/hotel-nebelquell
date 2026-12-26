/** Puzzle stages worked by turning: the three barometers, the three numbers of a safe, and the three valves with their mixing gauge. */
import { locale, t } from '../i18n.js';
import { h, svg } from './dom.js';
import { gauge } from './gauge.js';

const spread = (count, i, reach) => -reach + (2 * reach * i) / (count - 1);

/** A control that is chosen with left/right and turned with up/down; its two buttons do the same for the mouse. */
function control({ label, max, picture, text, turn }) {
  const value = h('output', { class: 'control-value' });
  const button = (step, sign, name) => h('button', { class: 'turn', type: 'button', tabIndex: -1, 'aria-label': `${label}: ${t(name)}`,
    onclick: () => turn(step) }, sign);
  const knob = h('div', { class: 'knob', tabIndex: 0, role: 'slider', 'aria-label': label, 'aria-valuemin': 0, 'aria-valuemax': max }, picture);
  const el = h('div', { class: 'control' }, h('span', { class: 'control-name' }, label), knob,
    h('div', { class: 'control-row' }, button(-1, '\u2212', 'back'), value, button(1, '+', 'on')));
  return {
    el,
    knob,
    set(n) {
      value.textContent = text(n);
      knob.setAttribute('aria-valuenow', n);
      knob.setAttribute('aria-valuetext', text(n));
    },
  };
}

export function createBarometers(puzzle, turn) {
  const { labels, marks } = puzzle;
  const dials = labels.map((label, i) => {
    const face = gauge({ marks: marks.map((text, m) => ({ deg: spread(marks.length, m, 110), text })), from: -110, to: 110, ticks: 24, reach: 42, className: 'barometer' });
    return { ...control({ label, max: marks.length - 1, picture: face.el, text: (n) => marks[n], turn: (step) => turn(i, step) }), face };
  });
  return {
    el: h('div', { class: 'stage cabinet' }, dials.map((d) => d.el)),
    knobs: dials.map((d) => d.knob),
    max: marks.length - 1,
    confirm: 'Try the cabinet',
    sync(values) { values.forEach((n, i) => { dials[i].set(n); dials[i].face.turn(spread(marks.length, n, 110)); }); },
  };
}

/** A safe dial: the number under the mark at the top counts. */
function safeDial(max) {
  const steps = max + 1, numbers = Array.from({ length: steps }, (_, n) => `<g transform="rotate(${(n * 360) / steps} 100 100)"><path class="s-tick" d="M100 14v12"/><text x="100" y="48">${n}</text></g>`).join('');
  return svg('0 0 200 200', `<circle class="s-rim" cx="100" cy="100" r="96"/><g class="s-plate"><circle class="s-face" cx="100" cy="100" r="88"/>${numbers}<circle class="s-knob" cx="100" cy="100" r="34"/><path class="s-grip" d="M100 72v56"/></g>
    <path class="s-mark" d="M100 22l-9-20h18z"/>`, 'safe-dial');
}

export function createNumbers({ labels, max }, turn) {
  const dials = labels.map((label, i) => {
    const picture = safeDial(max);
    return { ...control({ label, max, picture, text: String, turn: (step) => turn(i, step) }), plate: picture.querySelector('.s-plate') };
  });
  return {
    el: h('div', { class: 'stage cabinet strongbox' }, dials.map((d) => d.el)),
    knobs: dials.map((d) => d.knob),
    max,
    confirm: 'Try the handle',
    sync(values) { values.forEach((n, i) => { dials[i].set(n); dials[i].plate.style.transform = `rotate(${(-n * 360) / (max + 1)}deg)`; }); },
  };
}

function wheel() {
  const spokes = [0, 60, 120].map((deg) => `<path d="M100 26V174" transform="rotate(${deg} 100 100)"/>`).join('');
  return svg('0 0 200 200', `<g class="wheel"><circle cx="100" cy="100" r="78"/><g>${spokes}</g><circle class="wheel-hub" cx="100" cy="100" r="20"/>
    <circle class="wheel-dot" cx="100" cy="22" r="7"/></g>`, 'valve');
}

export const turned = (count) => t(count === 1 ? '{count} turn' : '{count} turns', { count });

export function createValves(puzzle, turn) {
  const { labels, temps, max } = puzzle;
  const degrees = (t) => -120 + (240 * t) / 70;
  const mix = gauge({ marks: [0, 10, 20, 30, 40, 50, 60, 70].map((t) => ({ deg: degrees(t), text: String(t) })), from: -120, to: 120, ticks: 70, caption: '\u00b0C' });
  const reading = h('output', { class: 'mix-reading' });
  const turns = h('p', { class: 'mix-turns' });
  const valves = labels.map((label, i) => {
    const picture = wheel();
    const pips = h('span', { class: 'pips' }, Array.from({ length: max }, () => h('i')));
    const part = control({ label, max, picture, text: (n) => (n === 0 ? t('Shut') : turned(n)), turn: (step) => turn(i, step) });
    part.el.append(pips);
    return { ...part, wheel: picture.querySelector('.wheel'), pips };
  });
  return {
    el: h('div', { class: 'stage valves' }, h('div', { class: 'valve-row' }, valves.map((v) => v.el)),
      h('div', { class: 'mix' }, mix.el, reading, turns)),
    knobs: valves.map((v) => v.knob),
    max,
    confirm: 'Open the spout',
    sync(values) {
      const sum = values.reduce((a, b) => a + b, 0);
      const heat = sum ? values.reduce((a, n, i) => a + n * temps[i], 0) / sum : 0;
      mix.turn(degrees(heat));
      reading.textContent = sum ? `${Number(heat.toFixed(1)).toLocaleString(locale())} \u00b0C` : t('No flow');
      turns.textContent = t('{turns} open in all', { turns: turned(sum) });
      values.forEach((n, i) => {
        valves[i].set(n);
        valves[i].wheel.style.transform = `rotate(${n * 100}deg)`;
        [...valves[i].pips.children].forEach((pip, p) => pip.classList.toggle('full', p < n));
      });
    },
  };
}
