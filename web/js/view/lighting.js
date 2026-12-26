/** Lamps of the room with their flicker, short-lived moving lights, and what the furniture hides from a body. */
import { MAX_LIGHTS } from './glsl.js';
import { clamp, lerp } from './math.js';

/** A white surface facing a light of P watts at 1 m sends back P / (4 PI^2), measured in Cycles (types.js, Light). */
const PER_WATT = 1 / (4 * Math.PI ** 2);
/** Fill light from walls that send back a quarter: PI * 4 * 0.3 / area, relative to the light at 1 m. */
const bounce = ([w, d, h]) => 3.8 / (2 * (w * d + w * h + d * h));

const wave = (t, seed) => 0.5 + 0.25 * Math.sin(t * 7.3 + seed) + 0.15 * Math.sin(t * 17.9 + seed * 2.3) + 0.1 * Math.sin(t * 41 + seed * 5.1);

/** Brightness of a lamp now: a slow waver, and for badly failing lamps also short drop-outs. */
function flickerLevel(flicker, t, seed, calm) {
  if (calm) return 1 - 0.12 * flicker * wave(t * 0.4, seed);
  const dip = Math.sin(t * 0.9 + seed) + Math.sin(t * 2.3 + seed * 3) > 1.75 && Math.sin(t * 60 + seed) > -0.3;
  return 1 - 0.7 * flicker * wave(t, seed) - (flicker > 0.3 && dip ? 0.35 * flicker : 0);
}

/** A lamp on a chain, `time` seconds on: it never quite comes to rest. Nearly still with calmer pictures. */
function sway({ hook, rest }, time, calm) {
  const long = hook[2] - rest[2], size = (calm ? 0.02 : 0.09) * (0.75 + 0.25 * Math.sin(time * 0.31)), a = size * Math.sin(time * 2.9), b = size * 0.45 * Math.sin(time * 2.7 + 1);
  return [hook[0] + long * Math.sin(a), hook[1] + long * Math.sin(b), hook[2] - long * Math.cos(a) * Math.cos(b)];
}

/** What comes in through a window, from the snow and the storm outside: wide and blue. No fuse in the house can put it out. */
const fromOutside = ({ color, radius }) => radius > 0.4 && color[2] > color[0];
const BALL = 5;          // so many times brighter a lamp is once every lamp of the house is on

/** Share of light left while every lamp fails: they go out at once and flicker back in the last third. Calm pictures only dim. */
function failing({ age, seconds }, seed, calm) {
  const t = age / seconds;
  if (calm) return 1 - 0.65 * Math.sin(Math.PI * t);
  const back = clamp((t - 0.66 - 0.08 * Math.sin(seed)) / 0.26, 0, 1);
  return back * (Math.sin(age * 47 + seed) > 0.75 - 1.6 * back ? 1 : 0.25);
}

/** True if the box (floor to height h) lies between a and b, and neither is in it. */
function blocks({ box, h }, a, b) {
  const lo = [box[0], box[1], 0], hi = [box[2], box[3], h];
  if ([a, b].some((p) => p.every((v, k) => v >= lo[k] && v <= hi[k]))) return false;
  let from = 0, to = 1;
  for (let k = 0; k < 3; k++) {
    const d = b[k] - a[k] || 1e-9, p = (lo[k] - a[k]) / d, q = (hi[k] - a[k]) / d;
    from = Math.max(from, Math.min(p, q));
    to = Math.min(to, Math.max(p, q));
  }
  return from < to;
}

export function createLighting() {
  let room, lamps = [], moving = [], dark = null, all = 0;
  const seenBy = new Map();   // body key -> share of each lamp, eased over time

  return {
    enter(next) {
      room = next;
      seenBy.clear();
      moving = [];
      dark = null;
      all = 0;
      lamps = room.lights.map((l) => ({ ...l, color: l.color.map((c) => c * l.power * PER_WATT), level: 1 }));
      for (const { pos: [x, y, z], size } of room.decor.filter((d) => d.prop === 'swinging_lamp')) {
        const lamp = lamps.reduce((a, b) => (Math.hypot(a.pos[0] - x, a.pos[1] - y) < Math.hypot(b.pos[0] - x, b.pos[1] - y) ? a : b));
        lamp.hang = { hook: [x, y, z + size[2]], rest: lamp.pos };
      }
    },

    /** Every lamp of the room goes out and comes back within so many seconds. */
    blackout(seconds) { dark = { age: 0, seconds }; },

    /** Every lamp burns brightly and none flickers any more, until the room changes: for the ball in the ending "guests". */
    allOn() { all = 0.01; },

    /** A light of `power` watts that fades out over `life` seconds; path(age), if given, moves it. */
    add({ pos, path, color, power, life }) {
      moving = [...moving, { pos, path, color: color.map((c) => c * power * PER_WATT), radius: 0.05, level: 1, age: 0, life }].slice(-(MAX_LIGHTS - lamps.length));
    },

    update(dt, time, calm) {
      if (dark && (dark.age += dt) >= dark.seconds) dark = null;
      if (all) all = Math.min(1, all + dt * 2.5);
      lamps.forEach((l, i) => {
        l.level = lerp(l.flicker ? flickerLevel(l.flicker, time, i * 13.7 + 1, calm) : 1, fromOutside(l) ? 1 : BALL, all);
        if (dark && !fromOutside(l)) l.level *= failing(dark, i * 2.1, calm);
        if (l.hang) l.pos = sway(l.hang, time, calm);
      });
      for (const l of moving) {
        l.age += dt;
        l.level = clamp(1 - l.age / l.life, 0, 1) ** 2;
        if (l.path) l.pos = l.path(l.age);
      }
      moving = moving.filter((l) => l.level > 0);
      const share = bounce(room.size), list = [...lamps, ...moving];
      const fill = (lights, level) => room.ambient.map((a, k) => a + share * lights.reduce((s, l) => s + l.color[k] * level(l), 0));
      return { list, swinging: lamps.findIndex((l) => l.hang), lamps: lamps.length, ambient: fill(list, (l) => l.level), steady: fill(lamps, () => 1) };
    },

    /** Share of every light that reaches a body standing at pos, 0..1. */
    seen(key, [x, y], dt, heights = [0.3, 1, 1.6]) {
      const old = seenBy.get(key);
      const now = [...lamps, ...moving].map((l, i) => {
        const open = heights.filter((z) => !room.solids.some((s) => blocks(s, l.pos, [x, y, z]))).length / heights.length;
        return old && i < lamps.length ? old[i] + (open - old[i]) * Math.min(1, dt * 7) : open;
      });
      seenBy.set(key, now);
      return now;
    },
  };
}
