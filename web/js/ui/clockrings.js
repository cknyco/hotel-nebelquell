/**
 * One of the three brass rings of the Midnight Clock: a heavy band round the case, with six plates of enamel in it, a picture on each. It is
 * turned by one plate at a time and falls into the next notch. While it shows no name yet, it stands between two plates.
 */
import { h } from './dom.js';
import { casePicture } from './pages.js';

const PLATES = 6, AWAY = 21;                       // plates in a ring, and its radius in rem
const PULL = 210, DRAG = 19, FASTEST = 9;          // how the notch pulls the ring, what holds it back, plates in a second
const BETWEEN = -0.5;                              // where a ring without a name stands

/** calm(): no swing, it stands at once. pick(i): the i-th plate was clicked. notch(): it has run over one more notch on its way. */
export function createRing({ id, options }, { calm, pick, notch }) {
  const spot = (i, el) => { el.style.transform = `rotateY(${i * 360 / PLATES}deg) translateZ(${AWAY}rem)`; return el; };
  const plates = options.map((option, i) => {
    const picture = casePicture(option), plate = h('div', { class: 'ring-plate', onclick: () => pick(i) }, h('div', { class: 'enamel' }, h('b', {}, option.name), picture), h('i'));
    picture.addEventListener('error', () => picture.remove());           // the plate then shows the name alone
    return spot(i, plate);
  });
  const gaps = options.map((_, i) => spot(i + 0.5, h('div', { class: 'ring-gap' }, h('b', { class: i === PLATES - 1 ? 'unnamed' : '' }, '\u2726'), h('i'))));
  const wheel = h('div', { class: 'ring-wheel' }, gaps, plates);
  const el = h('div', { class: 'clock-ring', 'data-column': id }, wheel, h('div', { class: 'ring-lamp' }));
  let at = BETWEEN, goal = BETWEEN, speed = 0, drawn = null, held = false;

  function draw() {
    if (at === drawn) return;
    drawn = at;
    wheel.style.transform = `translateZ(${-AWAY}rem) rotateY(${-at * 360 / PLATES}deg)`;
    const dusk = (part, i) => {
      const front = Math.cos((i - at) * 2 * Math.PI / PLATES);
      part.style.visibility = front > -0.1 ? 'visible' : 'hidden';
      part.lastChild.style.opacity = (0.9 * (1 - Math.max(0, front) ** 2.2)).toFixed(3);
    };
    plates.forEach((plate, i) => { dusk(plate, i); plate.classList.toggle('front', Math.abs(((i - at + 3 + 6000) % PLATES) - 3) < 0.35); });
    gaps.forEach((gap, i) => dusk(gap, i + 0.5));
  }

  return {
    el,
    /** Shows plate i, or -1 for none, the shorter way round. */
    show(i, lit) {
      const wanted = i < 0 ? BETWEEN : i;
      goal = wanted + PLATES * Math.round((goal - wanted) / PLATES);
      el.classList.toggle('lit', lit);
      el.classList.toggle('blank', i < 0);
      if (calm()) { at = goal; speed = 0; }
    },
    /** Without a way there: after the clock has been opened. */
    set() { at = goal; speed = 0; draw(); },
    /** Somebody pulls at it, but it has nowhere to go. */
    rock() { if (!calm()) speed += 2.2; },
    /** A finger holds it and has pulled it round by so many plates; null: the finger is gone, and the notch has it again. */
    pull(by) {
      held = by !== null;
      if (!held) return;
      const before = Math.round(at - 0.5);
      at = goal + by;
      speed = 0;
      if (Math.round(at - 0.5) !== before) notch();
      draw();
    },
    run(dt) {
      if (held) return;
      const before = Math.round(at - 0.5);
      for (let left = Math.min(dt, 0.1); left > 0 && (at !== goal || speed); left -= 1 / 240) {
        speed += (PULL * (goal - at) - DRAG * speed) / 240;
        speed = Math.max(-FASTEST, Math.min(FASTEST, speed));
        at += speed / 240;
        if (Math.abs(goal - at) < 0.0008 && Math.abs(speed) < 0.02) { at = goal; speed = 0; }
      }
      if (Math.round(at - 0.5) !== before && Math.abs(goal - at) > 0.6) notch();
      draw();
    },
  };
}
