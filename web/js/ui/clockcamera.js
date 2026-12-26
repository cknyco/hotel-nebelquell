/**
 * Where we stand before the Midnight Clock, and how we get from one place to the next. A place says for everything on the stage where it is, how
 * large and how much of it is seen; between two places all of these numbers glide. Units are those of ballroom.js, 25 to a rem, the middle at 800, 500.
 */
import { PLACE } from './ballroom.js';

const NATURAL = 1.32;                            // the zoom at which the room is painted sharply
const RING = 3.4, DIAL = 2.1;                    // the zooms at which a ring and the dial are drawn in their full size
const MIDDLE = [800, 500], REM = 0.04;
const RINGS = [0, 1, 2];

/** zoom; to: the point of the room that we look at; at: where in the picture it is; hush: how dark it is round the light; only: the one ring that is
 *  up, the others are out of the picture above and below it; lamp: where in the picture the light falls. */
const place = ({ zoom, to, at = MIDDLE, near = 1, hush = 0.3, dial = 1, rings = 1, only = null, men = 1, lamp = [(PLACE.middle - to[0]) * zoom + at[0], 420] }) => ({ lamp, zoom: Math.log(zoom), to, at, near: [near, men], hush, dial,
  rings: RINGS.map((i) => (only === null ? [0, rings] : [(i - only) * 460, i === only ? 1 : 0])) });
export const PLACES = {
  door: place({ zoom: 0.94, to: [800, 520], hush: 0.12 }),
  room: place({ zoom: 1.06, to: [800, 490], hush: 0.42 }),
  ring: (i) => place({ zoom: RING, to: [800, PLACE.rings[i]], at: [800, 410], near: 1.05 + i * 0.05, hush: 0.9, dial: 0, only: i, men: 0 }),
  whole: place({ zoom: 1.22, to: [800, 452], at: [440, 470], near: 1.1, hush: 0.72, men: 0 }),
  dial: place({ zoom: 1.9, to: [800, PLACE.dial], at: [800, 272], near: 1.2, hush: 0.9, rings: 0, men: 0 }),
  alone: place({ zoom: DIAL * 1.12, to: [800, PLACE.dial], at: [800, 420], near: 1.2, hush: 1, rings: 0, men: 0 }),
  /** x, y: whoever is left standing. */
  last(x, y) {
    const zoom = 1.42, close = zoom ** 1.25, to = [x * 0.62 + 800 * 0.38, y - 250], at = [800, 470];
    return place({ zoom, to, at, hush: 0.97, dial: 0.55, rings: 0.45, lamp: [(x - to[0]) * close + at[0], (y - 215 - to[1] - 60) * close + 60 * zoom + at[1]] });
  },
};
const glide = (a, b, u) => (Array.isArray(a) ? a.map((x, i) => glide(x, b[i], u)) : typeof a === 'number' ? a + (b - a) * u : Object.fromEntries(Object.keys(a).map((key) => [key, glide(a[key], b[key], u)])));
const soft = (u) => (u < 0.5 ? 4 * u ** 3 : 1 - (2 - 2 * u) ** 3 / 2);

/** parts: the elements {far, near, men, hush, dial, rings: [3]}. calm(): cuts instead of ways, each one a short dissolve of `stage`. */
export function createCamera({ stage, far, near, hush, dial, rings }, calm) {
  let from = PLACES.door, to = from, time = 0, seconds = 0;
  const move = (el, x, y, size) => { el.style.transform = `translate(${((x - MIDDLE[0]) * REM).toFixed(3)}rem, ${((y - MIDDLE[1]) * REM).toFixed(3)}rem) scale(${size.toFixed(4)})`; };
  const show = (el, alpha) => { el.style.opacity = alpha.toFixed(3); el.style.visibility = alpha > 0.01 ? 'visible' : 'hidden'; };
  const now = () => (seconds > time ? glide(from, to, soft(time / seconds)) : to);
  function draw() {
    const p = now(), zoom = Math.exp(p.zoom), close = zoom ** 1.25 * p.near[0], see = (y) => [(PLACE.middle - p.to[0]) * zoom + p.at[0], (y - p.to[1]) * zoom + p.at[1]];
    move(far, p.at[0] - p.to[0] * zoom, p.at[1] - p.to[1] * zoom, zoom / NATURAL);
    move(near, p.at[0] - p.to[0] * close, p.at[1] - (p.to[1] + 60) * close + 60 * zoom, close / NATURAL);
    show(near.querySelector('.men'), p.near[1]);
    hush.style.setProperty('--hush', p.hush.toFixed(3));
    hush.style.setProperty('--x', `${((p.lamp[0] - MIDDLE[0]) * REM).toFixed(2)}rem`);
    hush.style.setProperty('--y', `${((p.lamp[1] - MIDDLE[1]) * REM).toFixed(2)}rem`);
    move(dial, ...see(PLACE.dial), zoom / DIAL);
    show(dial, p.dial);
    rings.forEach((el, i) => { const [aside, alpha] = p.rings[i], [x, y] = see(PLACE.rings[i]); move(el, x, y + aside, zoom / RING); show(el, alpha); });
  }
  return {
    /** Goes there in so many seconds; 0: is there. */
    go(where, long = 1) {
      from = now();
      to = where;
      time = 0;
      seconds = calm() ? 0 : long;
      if (calm() && long) stage.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 450, easing: 'ease-out' });
      draw();
    },
    /** Whoever cannot wait is there at once, almost. */
    hurry() { if (seconds - time > 0.35) { from = now(); time = 0; seconds = 0.35; } },
    get arrived() { return time >= seconds; },
    run(dt) {
      if (time >= seconds) return;
      time += dt;
      draw();
    },
  };
}
