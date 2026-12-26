/**
 * The way home as a timetable: how far the train has come after t seconds, and by the miles behind it, how high it runs above the ground and
 * what the light is like. One unit is a centimetre outside, and a point of the 1600 x 1000 picture for whatever is as near as the window.
 * No DOM. The times are those of the sound amb_train, see src/way_home.py: BRAKES, STANDS and JOINT there.
 */
export const BRAKE = 12.9, STOP = 17.3, END = 19;    // seconds: the brakes, standing still, the light has taken over
const JOINT = 1.05, FIRST = 0.24;                    // seconds from one joint of the rails to the next, and the part of it before the first
/** What the ground is made of, from here on: the way at which it passes the middle of the window. */
export const X = { thaw: 5600, lake: 8400, vines: 12000, sea: 18600, platform: 24700, end: 27000 };
const SPEED = X.end / (BRAKE + (STOP - BRAKE) / 2);  // centimetres in a second, before the brakes
const MILE = 2000;

export const clamp = (x, from = 0, to = 1) => Math.min(to, Math.max(from, x));
/** 0 before a, 1 after b, and soft in between. */
export const ease = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); };
export const mix = (a, b, u) => a + (b - a) * u;

/** The brakes hold evenly, so the speed falls in a straight line. */
export function way(t) {
  if (t < BRAKE) return SPEED * t;
  const u = clamp((t - BRAKE) / (STOP - BRAKE));
  return SPEED * (BRAKE + (u - u * u / 2) * (STOP - BRAKE));
}
/** 0 to 13.5. Hours, heights and seasons go by the miles, so that they still fit when the train slows down. */
export const mile = (t) => way(t) / MILE;
/** How hard the wheels knock at this moment: twice at every joint. */
export function knock(t) {
  const at = (way(t) / SPEED / JOINT - FIRST + 10) % 1;
  return (Math.exp(-at * 20) + (at > 0.31 ? 0.6 * Math.exp(-(at - 0.31) * 20) : 0)) * Math.min(1, pace(t) * 1.6);
}
/** 1 at full speed, 0 at the platform. */
export const pace = (t) => clamp((STOP - t) / (STOP - BRAKE));
/** How high the eye is above the ground outside: a bridge over the valley, then a slope above the lake. */
export const height = (m) => 300 + 330 * ease(2, 3.4, m) * (1 - ease(4.2, 5.8, m)) + 120 * ease(4.2, 5.4, m) * (1 - ease(6.4, 7.8, m));

/** m: the mile; sky from top to horizon, light on whatever stands in it, light in the compartment, and what the glass shows of those who sit behind it. */
const HOURS = [
  { m: 0, sky: ['#0f1a30', '#2f4a70', '#a87f94', '#f0b08e'], on: [0.54, 0.62, 0.78], room: [0.20, 0.26, 0.42], glass: 0.74 },
  { m: 2, sky: ['#234266', '#5f80a4', '#e0aa9c', '#ffd2a2'], on: [0.84, 0.85, 0.92], room: [0.34, 0.37, 0.52], glass: 0.62 },
  { m: 3.8, sky: ['#2f6a94', '#7fb3c6', '#dfe0cd', '#fbe6bf'], on: [0.96, 0.95, 0.94], room: [0.62, 0.62, 0.62], glass: 0.42 },
  { m: 5.8, sky: ['#3f8db3', '#8fc9d3', '#d5e8dd', '#f3f0d8'], on: [1, 1, 1], room: [0.78, 0.78, 0.74], glass: 0.34 },
  { m: 8, sky: ['#4a94b0', '#a4d0c8', '#efe5b8', '#fbe4a4'], on: [1.04, 0.98, 0.84], room: [0.86, 0.78, 0.62], glass: 0.38 },
  { m: 9.8, sky: ['#507a9c', '#d9b48c', '#fcc878', '#ffd88a'], on: [0.98, 0.76, 0.58], room: [0.98, 0.72, 0.48], glass: 0.54 },
  { m: 11.4, sky: ['#4d5688', '#d7806e', '#fba75e', '#ffc566'], on: [0.66, 0.44, 0.44], room: [1, 0.66, 0.42], glass: 0.68 },
  { m: 13.5, sky: ['#413f74', '#b9627a', '#f28e62', '#ffb862'], on: [0.60, 0.42, 0.47], room: [0.86, 0.56, 0.42], glass: 0.78 },
];
export const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
const between = (a, b, u) => a.map((x, i) => mix(x, b[i], u));
const KEYS = HOURS.map((hour) => ({ ...hour, sky: hour.sky.map(rgb) }));

/** The light at a mile: {sky: four colours, on, room, glass}. */
export function light(m) {
  const i = clamp(KEYS.findLastIndex((hour) => hour.m <= m), 0, KEYS.length - 2), a = KEYS[i], b = KEYS[i + 1], u = ease(a.m, b.m, m);
  return { sky: a.sky.map((color, k) => between(color, b.sky[k], u)), on: between(a.on, b.on, u), room: between(a.room, b.room, u), glass: mix(a.glass, b.glass, u) };
}
/** Where the sun stands: up from behind the mountains, over the roof of the car, and down to the sea. */
export function sun(m) {
  if (m < 6.6) return { x: 420 + 34 * m, y: 520 - 150 * ease(0.6, 2.6, m) - 420 * ease(2, 6, m), r: 40 };
  return { x: 960 - 30 * (m - 6.6), y: -60 + 446 * ease(6.4, 12.4, m), r: 40 + 20 * ease(8, 11, m) };
}
export const css = ([r, g, b], alpha = 1) => `rgb(${r.toFixed(0)} ${g.toFixed(0)} ${b.toFixed(0)} / ${alpha.toFixed(3)})`;
