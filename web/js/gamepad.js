/**
 * Any game controller -> one normalised state.
 *
 *   const pads = createGamepads({ onLost });
 *   pads.read()     state of the controller that was used last: {stick: {x, y}, look: {x, y}, lt, rt, on: {a: true, ...}}
 *   pads.current    {id, name, kind, layout, printed} of that controller, or null
 *   pads.asks       true if the setup screen should open by itself (ui/controller.js)
 *
 * Sticks are -1..1 with y pointing down, triggers 0..1. `on` holds every pressed control by name:
 * a b x y lb rb lt rt view menu ls rs, up down left right (d-pad), stick_up ... stick_right, look_up ... look_right.
 *
 * A layout says where each control sits: {button: 3}, {axis: 1, from: 0, to: -1} or {hat: 9, dir: 0}. It comes from the player
 * (gamepad-learn.js), from the browser's "standard" order, or from LUNA below.
 * There is no vibration on purpose: it can block on macOS with the Luna Controller.
 */

import { shelf } from './save.js';

const KEY = 'nebelquell.controllers';
const DEAD = 0.2, FULL = 0.95;     // a stick counts from here, and is all the way out from there
const STRAIGHT = 0.2;              // a push this close to an axis goes straight along it
const PRESSED = 0.4, PUSHED = 0.6; // from here on a trigger or a stick counts as a pressed button

/** What the buttons do in the running game. The label for a hint comes from prompts.js. */
export const PAD_ACTIONS = { use: 'a', run: 'b', reload: 'x', pockets: 'y', aim: 'lt', fire: 'rt', plan: 'view', pause: 'menu' };

const button = (index) => ({ button: index });
const pull = (axis) => ({ axis, to: 1 });       // a trigger; no `from`: it rests at -1 or at 0, see strength()
const stick = (name, x, y) => ({ [`${name}_up`]: { axis: y, from: 0, to: -1 }, [`${name}_right`]: { axis: x, from: 0, to: 1 },
  [`${name}_down`]: { axis: y, from: 0, to: 1 }, [`${name}_left`]: { axis: x, from: 0, to: -1 } });
const hat = (axis) => ({ up: { hat: axis, dir: 0 }, right: { hat: axis, dir: 2 }, down: { hat: axis, dir: 4 }, left: { hat: axis, dir: 6 } });
const buttons = (order) => Object.fromEntries(Object.entries(order).map(([name, index]) => [name, button(index)]));

/** https://www.w3.org/TR/gamepad/#remapping */
export const STANDARD = {
  ...buttons({ a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, lt: 6, rt: 7, view: 8, menu: 9, ls: 10, rs: 11, up: 12, down: 13, left: 14, right: 15 }),
  ...stick('stick', 0, 1), ...stick('look', 2, 3),
};

/**
 * Amazon Luna Controller without the standard order, by vendor:product. The numbers are from the public SDL database for macOS.
 * Chromium counts axes by their HID usage, so the hat is axis 9 and a full list has 10 axes. By Bluetooth it then also counts
 * the buttons with the gaps of Android controllers, and puts the two triggers on the free axes 3 and 4.
 */
const LUNA = {
  '1949:0419': ({ axes }) => ({
    ...buttons({ a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, view: 6, menu: 7, ls: 10, rs: 11 }),
    ...stick('stick', 0, 1), ...stick('look', 2, 5), lt: pull(3), rt: pull(4), ...hat(axes.length > 9 ? 9 : 6),
  }),
  '0171:0419': (pad) => ({
    ...buttons(pad.buttons.length > 14 ? { a: 0, b: 1, x: 3, y: 4, lb: 6, rb: 7, view: 5, menu: 11, ls: 13, rs: 14 }
      : { a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, view: 11, menu: 6, ls: 7, rs: 8 }),
    ...stick('stick', 0, 1),
    ...(pad.axes.length > 9 ? { ...stick('look', 2, 5), lt: pull(3), rt: pull(4), ...hat(9) }
      : { ...stick('look', 2, 3), lt: pull(5), rt: pull(4), ...hat(6) }),
  }),
};

/** Chrome: "Name (Vendor: 1949 Product: 0419)". Firefox: "1949-0419-Name". Safari: "1949-419-Name". */
export function identify(id) {
  const [, vendor, product] = /Vendor:\s*([\da-f]+)\s+Product:\s*([\da-f]+)/i.exec(id) ?? /^([\da-f]{1,4})-([\da-f]{1,4})-/i.exec(id) ?? [];
  const name = id.replace(/\s*\([^()]*Vendor:.*$/i, '').replace(/^[\da-f]{1,4}-[\da-f]{1,4}-/i, '').trim();
  return { name: name || 'Controller', model: vendor ? [vendor, product].map((n) => n.padStart(4, '0').toLowerCase()).join(':') : null };
}

/** What we know about a controller without asking. Safari leaves the Luna's Bluetooth triggers out: then only learning helps. */
function recognise(pad) {
  const { name, model } = identify(pad.id);
  if (pad.mapping === 'standard') return { name, kind: 'standard', printed: STANDARD };
  if (LUNA[model] && pad.axes.length > 5) return { name, kind: 'luna', printed: LUNA[model](pad) };
  return { name, kind: 'unknown', printed: null };
}

/** Direction of a hat axis: 0 up, 2 right, 4 down, 6 left, odd between them; null if it is let go or not a hat position. */
export function hatDirection(value) {
  const at = (value + 1) * 3.5, dir = Math.round(at);
  return Math.abs(at - dir) < 0.2 && dir >= 0 && dir <= 7 ? dir : null;
}

/** How far a control is pressed, 0..1. An axis reads exactly 0 until its first change, wherever it rests: it counts as let go. */
function strength(source, pad, seen) {
  if (!source) return 0;
  if (source.button !== undefined) return pad.buttons[source.button]?.value ?? 0;
  if (source.hat !== undefined) {
    const dir = hatDirection(pad.axes[source.hat] ?? 0), off = Math.abs(dir - source.dir);
    return dir !== null && Math.min(off, 8 - off) < 2 ? 1 : 0;
  }
  if (!seen.moved[source.axis]) return 0;
  const from = source.from ?? (seen.negative[source.axis] ? -1 : 0);
  return Math.min(1, Math.max(0, (pad.axes[source.axis] - from) / (source.to - from)));
}

/** Round dead zone, then the rest of the way spread over 0..1. */
function shape(x, y) {
  const far = Math.hypot(x, y);
  if (far < DEAD) return { x: 0, y: 0 };
  const scale = Math.min(1, (far - DEAD) / (FULL - DEAD)) / far;
  return { x: Math.abs(x) < STRAIGHT * far ? 0 : x * scale, y: Math.abs(y) < STRAIGHT * far ? 0 : y * scale };
}

function stateOf(layout, pad, seen) {
  const at = (name) => strength(layout[name], pad, seen);
  const on = {};
  for (const name of Object.keys(layout)) if (at(name) > (name.includes('_') ? PUSHED : PRESSED)) on[name] = true;
  return { stick: shape(at('stick_right') - at('stick_left'), at('stick_down') - at('stick_up')),
    look: shape(at('look_right') - at('look_left'), at('look_down') - at('look_up')), lt: at('lt'), rt: at('rt'), on };
}

export const IDLE = stateOf({}, null, null);

/** list, storage: replaced in tests. onLost: the controller in use was disconnected. */
export function createGamepads({ list = () => navigator.getGamepads?.() ?? [], storage = shelf(), onLost = () => {} } = {}) {
  const book = JSON.parse(storage.getItem(KEY)) ?? {};   // pad.id -> {layout} as taught, or {kept: true}: do not ask again
  const known = new Map();                               // pad.index -> what `current` gives, and what was seen of it so far
  let active = null;                                     // index of the controller used last

  const connected = () => [...list()].filter((pad) => pad && pad.connected !== false);
  const raw = () => connected().find((pad) => pad.index === active) ?? null;

  function describe(pad) {
    const found = recognise(pad), layout = book[pad.id]?.layout;
    return { id: pad.id, ...found, kind: layout ? 'learned' : found.kind, layout: layout ?? found.printed ?? STANDARD };
  }

  function read() {
    const pads = connected();
    let lost = false;
    for (const [index, { id }] of known) {
      if (pads.some((pad) => pad.index === index && pad.id === id)) continue;
      known.delete(index);
      if (index === active) { active = null; lost = true; }
    }
    for (const pad of pads) {
      if (!known.has(pad.index)) known.set(pad.index, { ...describe(pad), seen: { moved: [], negative: [] }, before: new Set() });
      const one = known.get(pad.index);
      pad.axes.forEach((value, i) => {
        if (value !== 0) one.seen.moved[i] = true;
        if (value < -0.3) one.seen.negative[i] = true;
      });
      one.state = stateOf(one.layout, pad, one.seen);
      const now = new Set([...Object.keys(one.state.on), ...pad.buttons.keys()].filter((key) => one.state.on[key] || pad.buttons[key]?.value > PRESSED));
      if (active === null || [...now].some((key) => !one.before.has(key))) active = pad.index;
      one.before = now;
    }
    if (lost) onLost();
    return known.get(active)?.state ?? IDLE;
  }

  /** Writes down what is known about the controller in use from now on; null: nothing. */
  function note(entry) {
    const pad = raw();
    if (entry) book[pad.id] = entry; else delete book[pad.id];
    Object.assign(known.get(active), describe(pad));
    storage.setItem(KEY, JSON.stringify(book));
  }

  return {
    read,
    /** The browser's own Gamepad object, fresh, or null. */
    raw,
    /** The same controller read with another layout, for the setup screen. */
    peek: (layout) => { const pad = raw(); return pad ? stateOf(layout, pad, known.get(active).seen) : IDLE; },
    get current() { return known.get(active) ?? null; },
    get asks() {
      const one = known.get(active);
      return Boolean(one) && ['unknown', 'luna'].includes(one.kind) && !book[one.id];
    },
    learn: (layout) => note({ layout }),
    keep: () => note(book[known.get(active).id] ?? { kept: true }),
    forget: () => note(null),
  };
}
