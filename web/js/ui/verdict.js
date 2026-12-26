/**
 * What the Midnight Clock answers.
 * Wrong: one stroke, darkness, a mask in front of his face for the blink of an eye; then the rings come out of the dark one after the other, and those
 * that were right light up and stay lit. He sees at a glance how near he is, and one press takes him back to the clock's side.
 * Right: twelve strokes. With the first three the rings lock. Then the guests lie down, a few with every stroke, and it grows quieter and darker,
 * until with the twelfth only one is left standing, in a mask. That one begins to speak: the confession of the rules follows.
 */
import { t } from '../i18n.js';
import { GUESTS } from './ballroom.js';
import { PLACES } from './clockcamera.js';
import { h, svg } from './dom.js';
import { mask } from './masks.js';

const STROKE = 1.02;                           // seconds from one stroke to the next in the sound clock_right
const CHECK = 0.95;                            // seconds from one ring to the next after a wrong answer
const COUNT = ['Nothing is right yet.', 'One is right. It stays lit.', 'Two are right. They stay lit.'];

export function createVerdict({ world, el, stage, crowd, camera, rings, names, calm, sound, act, point, spell, label, done }) {
  const dark = h('div', { class: 'clock-dark' }), flash = h('div', { class: 'clock-flash' }), fright = h('div', { class: 'clock-fright' });
  const words = h('div', { class: 'clock-verdict' }), foot = h('div', { class: 'clock-keys' });
  el.append(fright, dark, flash, words, foot);
  let steps = [], time = null, over = false;   // what is still to come: [second, what happens]; over: one press leads on

  const fade = (part, from, to, ms, easing = 'ease-out') => part.animate([{ opacity: from }, { opacity: to }], { duration: ms, easing, fill: 'forwards' });
  /** Only where nothing has to stand still. */
  const jolt = (strong) => { if (!calm()) stage.animate([0, 1, -0.8, 0.55, -0.34, 0.18, 0].map((k) => ({ transform: `translate(${0.3 * k * strong}rem, ${0.9 * k * strong}rem) scale(${1 + Math.abs(k) * 0.02 * strong})` })), { duration: 620, easing: 'ease-out' }); };

  function lock(i, option, right) {
    rings[i].el.classList.toggle('lit', right);
    rings[i].el.classList.toggle('missed', !right);
    spell(names.children[i], option, right);
    names.children[i].classList.toggle('missed', !right);
    names.children[i].classList.add('said');
  }
  function end(text) {
    over = true;
    words.replaceChildren(h('p', {}, text));
    const go = h('button', { class: 'clock-key main', type: 'button', onclick: () => press() }, h('kbd', { 'data-control': 'ok' }), h('span', {}, 'Go on'));
    foot.replaceChildren(go);
    label();
    go.focus({ preventScroll: true });
  }

  /** The one whom he has accused was not the one? Then it is that mask that he sees. */
  function wrong({ right, before, chosen }) {
    const [who] = chosen, face = right.includes('who') ? mask('grim') : mask(who.mask, who.color);
    fright.replaceChildren(svg('-45 -62 90 100', `<path fill="#07080a" d="M-60 90C-52 40-40 24-34 0C-34-52 34-52 34 0C40 24 52 40 60 90z"/>${face}`));
    names.className = 'clock-names';
    const from = 2.5;
    steps = [
      [0, () => { if (calm()) return fade(dark, 0, 1, 500); fade(flash, 0.95, 0, 420); jolt(1.4); dark.animate([{ opacity: 0 }, { opacity: 0, offset: 0.7 }, { opacity: 1 }], { duration: 210, fill: 'forwards' }); }],
      ...(calm() ? [] : [[0.95, () => { sound('mask_alert'); fright.animate([{ opacity: 0, transform: 'scale(.72) rotate(-3deg)' }, { opacity: 1, transform: 'scale(1) rotate(1deg)', offset: 0.16 }, { opacity: 1, transform: 'scale(1.16) rotate(0deg)', offset: 0.72 }, { opacity: 0, transform: 'scale(1.5) rotate(2deg)' }], { duration: 700, easing: 'cubic-bezier(.2, .8, .4, 1)' }); }]]),
      [1.6, () => { el.dataset.scene = 'whole-verdict'; point(0, true); camera.go(PLACES.whole, 0); chosen.forEach((option, i) => { lock(i, option, before.includes(world.case.columns[i].id)); names.children[i].classList.remove('missed'); rings[i].el.classList.remove('missed'); }); }],
      [1.9, () => fade(dark, 1, 0, 900, 'ease-in')],
      ...world.case.columns.map(({ id }, i) => [from + i * CHECK, () => { const good = right.includes(id); if (!good || !before.includes(id)) sound(good ? 'ring_lock' : 'puzzle_wrong'); lock(i, chosen[i], good); }]),
      [from + 3 * CHECK - 0.1, () => end(COUNT[right.length])],
    ];
  }

  function right({ chosen }) {
    const [who] = chosen, all = [...stage.querySelectorAll('.guest')], last = all.find((one) => one.dataset.who === who.id);
    const others = all.filter((one) => one !== last).sort((a, b) => ((a.dataset.i * 17) % GUESTS) - ((b.dataset.i * 17) % GUESTS));
    const [x, y] = last.dataset.at.split(' ').map(Number);
    const strike = (k, what) => [k * STROKE, () => { toll(1 - k / 14); what?.(); }];
    steps = [
      strike(0, () => { fade(flash, 0.55, 0, 700); jolt(0.5); camera.go(PLACES.whole, 1.7); el.dataset.scene = 'stroke'; [...names.children].forEach((p) => p.classList.remove('said')); }),
      [0.9, () => { el.dataset.scene = 'whole-verdict'; }],
      ...chosen.map((option, i) => strike(i + 1, () => { sound('ring_lock'); lock(i, option, true); })),
      strike(4, () => { el.dataset.scene = 'rest'; camera.go(PLACES.room, 2.6); lay(others, 0, 5); }),
      ...[5, 6, 7, 8, 9, 10].map((k) => strike(k, () => { lay(others, (k - 4) * 5, k === 10 ? 11 : 5); stage.style.setProperty('--night', ((k - 4) / 7).toFixed(2)); if (k === 9) camera.go(PLACES.last(x, y), 3.4); })),
      strike(11, () => { stage.style.setProperty('--night', '1'); last.classList.add('left-standing'); el.dataset.scene = 'last'; }),
      [11 * STROKE + 2.9, () => fade(dark, 0, 1, 900, 'ease-in')],
      [11 * STROKE + 3.9, leave],
    ];
  }
  /** They lie down for good. */
  const lay = (others, from, count) => others.slice(from, from + count).forEach((one, i) => { one.style.setProperty('--after', `${(i * 0.09).toFixed(2)}s`); one.classList.add('rests'); });
  /** Every stroke goes through the room as a ring of light, each a little weaker. */
  function toll(strong) {
    if (calm()) return;
    const wave = h('i', { class: 'clock-toll' });
    stage.append(wave);
    wave.animate([{ opacity: 0.75 * strong, transform: 'translate(-50%, -50%) scale(.3)' }, { opacity: 0, transform: 'translate(-50%, -50%) scale(2.6)' }], { duration: 1500, easing: 'cubic-bezier(.1, .6, .4, 1)' }).onfinish = () => wave.remove();
  }

  /** Takes everything away that it has laid over the clock. */
  function clear() {
    steps = [];
    time = null;
    over = false;
    words.replaceChildren();
    foot.replaceChildren();
    for (const part of [dark, flash, fright]) part.getAnimations().forEach((one) => one.cancel());
    rings.forEach((ring) => ring.el.classList.remove('missed'));
    stage.style.removeProperty('--night');
  }
  function leave() {
    done();
    clear();
  }
  function press() {
    if (over) return leave();
    if (time < 1.7) return;                    // nobody jumps over the stroke itself
    const rest = steps;
    steps = [];
    if (rest.length && !rest.some(([, what]) => what === leave)) rest.forEach(([, what]) => what());      // wrong: everything at once
    else { fade(dark, 0, 1, 400); steps = [[time + 0.45, leave]]; }                                        // right: on to the confession
  }

  return {
    press, clear,
    start(answer) {
      over = false;
      time = 0;
      (answer.right.length === 3 ? right : wrong)(answer);
      this.run(0);
    },
    run(dt) {
      if (time === null) return;
      time += dt;
      while (steps.length && time >= steps[0][0]) steps.shift()[1]();
    },
  };
}
