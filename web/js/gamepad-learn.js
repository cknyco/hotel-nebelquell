/** Learns the layout of a controller: one question after another, each answered by pressing something and letting go. No DOM. */
import { hatDirection } from './gamepad.js';

const around = (name) => ['up', 'right', 'down', 'left'].map((way) => name + way);
/** In the order they are asked. A stick or d-pad is asked way by way until all four are known; mostly one or two are enough. */
export const LESSONS = [
  { id: 'walk', controls: around('stick_') }, { id: 'aim', controls: ['lt'] }, { id: 'fire', controls: ['rt'] },
  { id: 'use', controls: ['a'] }, { id: 'run', controls: ['b'] }, { id: 'reload', controls: ['x'] }, { id: 'pockets', controls: ['y'] },
  { id: 'plan', controls: ['view'] }, { id: 'pause', controls: ['menu'] }, { id: 'dpad', controls: around('') },
];

const STILL = 0.15;     // seconds without a change
const JITTER = 0.08, HOME = 0.2, MOVED = 0.5;

/**
 * Hears one press. Call it every frame; when something was pressed and let go again it returns {button, axis}: the index of the
 * button or null, and the source of the axis (see gamepad.js) or null. Triggers of some controllers move both.
 * Only after the release is it known where an axis rests: a trigger may read 0 until its first pull and rest at -1 from then on.
 */
export function createEar() {
  let rest = null, low, high, spot, pressed, still = 0, anchor = [];

  function settled(axes, dt) {
    const calm = axes.length === anchor.length && axes.every((value, i) => Math.abs(value - anchor[i]) < JITTER);
    still = calm ? still + dt : 0;
    if (!calm) anchor = axes;
    return still >= STILL;
  }

  /** Went out and is back where it rests? Gives how far it was, else 0. */
  function trip(value, i) {
    if (Math.abs(value) > 1.05) return spot[i] === undefined ? 0 : 3;                    // a hat rests outside -1..1
    const wokeUp = rest[i] === 0 && value < -0.7 && high[i] > HOME;                      // a trigger after its first pull
    const far = Math.max(high[i] - value, value - low[i]);
    return far > MOVED && (wokeUp || Math.abs(value - rest[i]) < HOME) ? far : 0;
  }

  function source(value, i) {
    if (Math.abs(value) > 1.05) return { hat: i, dir: spot[i] };
    return { axis: i, from: Math.round(value), to: high[i] - value > value - low[i] ? 1 : -1 };
  }

  return function listen(pad, dt) {
    const axes = [...pad.axes], down = pad.buttons.findIndex(({ value }) => value > MOVED), quiet = settled(axes, dt) && down < 0;
    if (!rest) {
      if (quiet) [rest, low, high, spot, pressed] = [axes, [...axes], [...axes], [], null];
      return null;
    }
    axes.forEach((value, i) => {
      low[i] = Math.min(low[i], value);
      high[i] = Math.max(high[i], value);
      const dir = hatDirection(value);
      if (dir !== null && dir % 2 === 0) spot[i] ??= dir;
    });
    if (down >= 0) pressed ??= down;
    if (!quiet) return null;
    const trips = axes.map(trip), best = trips.indexOf(Math.max(...trips));
    const axis = trips[best] > 0 ? source(axes[best], best) : null;
    if (pressed === null && !axis) return null;
    const heard = { button: pressed, axis };
    rest = null;
    return heard;
  };
}

const same = (a, b) => a.button === b.button && a.axis === b.axis && a.to === b.to && a.hat === b.hat && a.dir === b.dir;
const holds = (layout, source) => Object.keys(layout).find((name) => same(layout[name], source));

/** The questions and the answers so far. printed: the layout that is assumed without learning, or null. */
export function createLessons(printed) {
  let at = 0, given = {};

  const open = ({ controls }) => controls.find((name) => !given[name]);
  const clear = ({ controls }) => controls.forEach((name) => delete given[name]);

  function next() {
    at += 1;
    const walk = given.stick_up;
    if (LESSONS[at]?.id === 'dpad' && walk && walk.axis === undefined) at += 1;   // he walks with the d-pad already
  }

  /** One answer often tells the other ways too: the far end of an axis, or all of a hat. */
  function fill(controls, name, source) {
    const i = controls.indexOf(name);
    given[name] = source;
    if (source.axis !== undefined) given[controls[(i + 2) % 4]] ??= { ...source, to: -source.to };
    if (source.hat !== undefined) controls.forEach((other, j) => { given[other] = { hat: source.hat, dir: (source.dir + 2 * (j - i) + 8) % 8 }; });
  }

  return {
    /** {id, control} of the current question; null when all are done. */
    get now() { return LESSONS[at] ? { id: LESSONS[at].id, control: open(LESSONS[at]) } : null; },
    /** Only what was answered. */
    get given() { return given; },
    /** The answers, and for skipped questions what was assumed before, unless that button now does something else. */
    get layout() {
      const kept = Object.entries(printed ?? {}).filter(([name, source]) => !given[name] && !holds(given, source));
      return { ...Object.fromEntries(kept), ...given };
    },
    /** Takes what the ear heard. Returns 'learned', 'button' (a stick was asked), 'trigger', 'dpad', 'again', null (not meant as an
     *  answer) or {taken: id of the question it belongs to}. */
    answer({ button, axis }, hasSticks = true) {
      const lesson = LESSONS[at], ways = lesson.controls.length > 1;
      const pressed = button === null ? null : { button };
      const source = ways ? axis ?? pressed : pressed ?? axis;
      if (ways && source === pressed && lesson.id === 'walk' && hasSticks) return 'button';
      if (ways && source.axis !== undefined && source.from !== 0) return 'trigger';
      if (!ways && source.hat !== undefined) return 'dpad';
      if (source.hat !== undefined && source.dir === undefined) return 'again';
      const owner = LESSONS.find(({ controls }) => controls.includes(holds(given, source)));
      if (owner?.id === 'walk' && !ways) return null;                             // he steers to the signs
      if (owner) return { taken: owner.id };
      if (ways) fill(lesson.controls, open(lesson), source); else given[lesson.controls[0]] = source;
      if (!open(lesson)) next();
      return 'learned';
    },
    skip() { if (open(LESSONS[at])) clear(LESSONS[at]); next(); },
    back() {
      if (LESSONS[at]) clear(LESSONS[at]);
      at = Math.max(0, at - 1);
      clear(LESSONS[at]);
    },
    reset() { at = 0; given = {}; },
  };
}
