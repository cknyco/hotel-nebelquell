/**
 * Fingers on the running game -> the same wishes as from keys and controller. No DOM: ui/touchpad.js says where a finger is.
 *
 *   left thumb    lands anywhere on the left and pushes: Jhon walks where it points in the picture, pushed further he runs
 *   use           acts as soon as it is touched, so that it can be tapped quickly to get free
 *   fire          one gesture: touching it raises the weapon, letting go fires, as soon as he faces whoever he aims at. Slid up it aims at the head, down at the legs,
 *                 to the left it lowers the weapon, and then letting go does nothing
 *   paw           strokes Olivia for as long as it is held
 *   the others    act when the finger leaves them where it came down
 *
 * Distances are CSS pixels, which are about equally large on every telephone and tablet.
 */
import { RAISE } from './sim/combat.js';

export const FULL = 26, RUN = 36;         // pushed so far he walks, and from here on, just outside the ring, he runs: at the edge of the glass there is no room for more
const STILL_RUNS = 28, LEASH = 52;        // he runs until it is closer again; further out the stick follows the thumb
const SLIDE = 28, SLID = 18, AWAY = 46;   // up or down from here on, until it is back here; to the left from here on
const STRAY = 26;                         // a finger that left a small button by more than this has thought better of it
const LINGER = 48;                        // steps the weapon stays up after a shot: the next tap fires at once
const PATIENCE = 60;                      // steps a shot waits for the weapon to be up; then it is forgotten
const FACES = 0.02, AT_LAST = 6;          // radians: he turns less than this in a step, so he faces his target; for the last steps of the patience he fires anyway
const TURNED = 0.5;                       // radians: a thumb that was walking has to point elsewhere before it turns the aim

export const NOTHING = { on: false, x: 0, y: 0, run: false, aim: false, high: 0, fire: false, use: false, reload: false, pet: false };
const angle = ({ x, y, x0, y0 }) => Math.atan2(y - y0, x - x0);
const apart = (a, b) => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b)));

/** zoneAt(x, y): name of what can be touched there, 'walk' for the free place on the left, or null.
 *  onCommand(name): pockets, notebook, plan or pause was tapped. */
export function createFingers({ zoneAt, onCommand = () => {} }) {
  const fingers = new Map();         // pointer id -> {zone, x0, y0: where it came down, x, y, run, slide}
  let taps = new Set();              // use and reload, until the next step
  let shot = 0, linger = 0;          // steps that a shot still waits, and that the weapon still stays up
  let high = null;                   // the slide that the last shot was fired with
  let walked = null;                 // where the thumb pointed when the weapon came up
  let faced = null;                  // his direction one step ago

  const at = (zone) => [...fingers.values()].find((finger) => finger.zone === zone) ?? null;

  function down(id, x, y) {
    const zone = zoneAt(x, y);
    if (!zone || at(zone)) return;
    const finger = { zone, x0: x, y0: y, x, y, run: false, slide: null }, thumb = at('walk');
    fingers.set(id, finger);
    if (zone === 'use' || zone === 'reload') taps.add(zone);
    if (zone === 'fire') { linger = 0; walked = thumb && angle(thumb); }
  }

  function move(id, x, y) {
    const finger = fingers.get(id);
    if (!finger) return;
    Object.assign(finger, { x, y });
    const dx = x - finger.x0, dy = y - finger.y0, far = Math.hypot(dx, dy);
    if (finger.zone === 'walk') {
      finger.run = far > (finger.run ? STILL_RUNS : RUN);
      if (far > LEASH) Object.assign(finger, { x0: x - (dx * LEASH) / far, y0: y - (dy * LEASH) / far });
    }
    if (finger.zone === 'fire') {
      const past = (way) => (finger.slide === way ? SLID : SLIDE);
      finger.slide = dx < -AWAY && -dx > Math.abs(dy) ? 'away' : dy < -past('high') ? 'high' : dy > past('low') ? 'low' : null;
    }
  }

  function up(id) {
    const finger = fingers.get(id);
    if (!finger) return;
    fingers.delete(id);
    if (finger.zone === 'fire') {
      if (finger.slide === 'away') return void (linger = 0);
      shot = PATIENCE;
      linger = LINGER;
      high = finger.slide;
    } else if (!['walk', 'use', 'reload', 'pet'].includes(finger.zone) && Math.hypot(finger.x - finger.x0, finger.y - finger.y0) < STRAY) onCommand(finger.zone);
  }

  /** Taken away by the system, as by a notification: nothing happens. */
  const cancel = (id) => void fingers.delete(id);

  /** How far the thumb pushes, 0..1 each way, y down as on a controller. */
  function push(thumb) {
    const dx = thumb.x - thumb.x0, dy = thumb.y - thumb.y0, far = Math.max(FULL, Math.hypot(dx, dy));
    return { x: dx / far, y: dy / far };
  }

  /** Once per step of the rules. player: Jhon as he is now. */
  function read(player) {
    const thumb = at('walk'), trigger = at('fire'), tapped = taps;
    taps = new Set();
    const faces = (player.target ?? null) === null || (faced !== null && apart(player.yaw, faced) < FACES) || shot <= AT_LAST;
    const holds = trigger && trigger.slide !== 'away', ready = player.aim !== null && player.raised >= RAISE && !(player.busy > 0) && faces;
    faced = player.yaw ?? null;
    const fire = shot > 0 && ready;
    const aim = Boolean(holds) || shot > 0 || linger > 0;
    const level = (holds ? trigger.slide : high) ?? null;
    if (fire || player.heldBy) shot = 0;
    else if (shot) shot--;
    if (!shot && linger) linger = thumb ? 0 : linger - 1;       // whoever is walking wants to walk on
    if (!aim) high = walked = null;
    let { x, y } = thumb ? push(thumb) : { x: 0, y: 0 };
    if (aim && walked !== null) {
      if (thumb && Math.hypot(x, y) > 0.3 && apart(angle(thumb), walked) < TURNED) x = y = 0;
      else walked = null;
    }
    return { on: Boolean(thumb), x, y, run: Boolean(thumb?.run), aim, high: level === 'high' ? 1 : level === 'low' ? -1 : 0, fire, use: tapped.has('use'), reload: tapped.has('reload'), pet: Boolean(at('pet')) };
  }

  return {
    down, move, up, cancel, read,
    /** A screen has come up: what was meant for the game is dropped. The thumb may stay where it is, and he walks on afterwards. */
    forget() {
      taps.clear();
      shot = linger = 0;
      high = walked = null;
      for (const [id, { zone }] of fingers) if (zone !== 'walk') fingers.delete(id);
    },
    /** The glass is free: a finger whose end the browser did not report is taken away. */
    left: () => fingers.clear(),
    /** The window has lost the attention: everything is dropped. */
    clear() { fingers.clear(); this.forget(); },
    /** For the picture of the controls: {x0, y0, x, y, run}, and how the weapon is being aimed: {slide}; or null. */
    get thumb() { return at('walk'); },
    get trigger() { return at('fire'); },
    /** Names of the controls under a finger. */
    get pressed() { return [...fingers.values()].map(({ zone }) => zone); },
  };
}
