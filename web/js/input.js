/** Keyboard, mouse, gamepad and fingers -> the Input of the rules (types.js). Screens of the interface have their own keys. */
import { PAD_ACTIONS } from './gamepad.js';
import { NOTHING } from './touch.js';
import { angleTo, clamp } from './view/math.js';

/** KeyboardEvent.code, or Mouse<button>. Settings may replace any of these lists. Nothing is on Ctrl: with W it closes
 *  the tab on Windows, with an arrow key it switches the desktop on a Mac. */
export const DEFAULT_KEYS = {
  forward: ['KeyW', 'ArrowUp'], back: ['KeyS', 'ArrowDown'], left: ['KeyA', 'ArrowLeft'], right: ['KeyD', 'ArrowRight'],
  run: ['ShiftLeft', 'ShiftRight'], aim: ['KeyQ', 'Mouse2'], fire: ['Space', 'Mouse0'],
  use: ['KeyE', 'Enter'], reload: ['KeyR'], pet: ['KeyC'],
};
const PAD = { ...PAD_ACTIONS, pet: 'rb', forward: 'up', back: 'down', left: 'left', right: 'right' };
const DEAD_ZONE = 0.28;
const STUCK = 0.008, PATIENCE = 15;       // metres in a step, and steps: so slow for so long, and he runs against something
const BEHIND = 2.3;              // radians: from here on the quick half turn is faster
/** After a touch, browsers also send the mouse events that old pages wait for. They are not the mouse. */
const fromFinger = (event) => event.sourceCapabilities?.firesTouchEvents || event.timeStamp - touched < 1000;
let touched = -Infinity;
addEventListener('touchend', (event) => { touched = event.timeStamp; }, { capture: true, passive: true });
export const REST = { move: 0, turn: 0, run: false, aim: false, fire: false, use: false, reload: false, pet: false, ui: null };

/** pads: see gamepad.js. own: lists that replace the default ones, for example {fire: ['KeyF']}. fingers: see touch.js, or none. */
export function createInput(pads, own = {}, fingers = null) {
  const keys = { ...DEFAULT_KEYS, ...own };
  const held = new Set(), pressed = new Set(), commands = [];
  let padBefore = {}, basis = null, eye = null;

  const known = (code) => Object.values(keys).some((list) => list.includes(code));
  function down(code, event) {
    if (!known(code)) return;
    if (!event.target.closest?.('input, button')) event.preventDefault();
    if (!held.has(code)) pressed.add(code);
    held.add(code);
  }
  addEventListener('keydown', (e) => { if (!e.metaKey && !e.altKey) down(e.code, e); });
  addEventListener('keyup', (e) => held.delete(e.code));
  addEventListener('mousedown', (e) => { if (!fromFinger(e)) down(`Mouse${e.button}`, e); });
  addEventListener('mouseup', (e) => held.delete(`Mouse${e.button}`));
  addEventListener('contextmenu', (e) => e.preventDefault());
  addEventListener('blur', () => { held.clear(); pressed.clear(); });

  function gamepad() {
    const { stick, on } = pads.read(), before = padBefore;
    padBefore = on;
    return { held: (a) => Boolean(on[PAD[a]]), pressed: (a) => Boolean(on[PAD[a]]) && !before[PAD[a]], x: stick.x, y: stick.y };
  }

  /** Steering by picture direction. The direction stays the same through a camera cut until the stick is let go. */
  function steer(x, y, { camera, yaw }, aim = false) {
    if (Math.hypot(x, y) < DEAD_ZONE) { basis = null; return { move: 0, turn: 0 }; }
    const push = Math.atan2(y, x);
    if (!basis || Math.abs(angleTo(basis.push, push)) > 0.6) basis = { push, forward: Math.atan2(camera.forward[1], camera.forward[0]) };
    const off = angleTo(yaw, basis.forward + push - Math.PI / 2);
    if (Math.abs(off) > BEHIND && !aim) return { move: -1, turn: 0, run: true };
    return { move: Math.abs(off) < 0.9 ? 1 : 0, turn: clamp(off * 4, -1, 1) };
  }
  /** A thumb points somewhere in the picture, and there he goes at once. Up is away from the camera along the line of sight through him, not where the
   *  camera looks: at the side of a picture that is up to 68 degrees apart. The old directions stay through a cut or a door until the thumb is lifted or
   *  points elsewhere, or until they have led him against a wall. */
  function goTo(x, y, { camera, player }) {
    if (Math.hypot(x, y) < DEAD_ZONE) { eye = null; return { move: 0, turn: 0 }; }
    const push = Math.atan2(y, x);
    if (eye && eye.camera !== camera) {
      eye.still = Math.hypot(player.pos[0] - eye.at[0], player.pos[1] - eye.at[1]) < STUCK ? eye.still + 1 : 0;
      eye.at = [...player.pos];
      if (eye.still > PATIENCE || Math.abs(angleTo(eye.push ??= push, push)) > 0.6) eye = null;
    }
    if (!eye || eye.camera === camera) eye = { camera, at: [...player.pos], still: 0, ...floor(camera, player.pos) };
    const { up, right } = eye;
    return { move: 1, turn: 0, face: Math.atan2(y * up[1] + x * right[1], y * up[0] + x * right[0]) };
  }
  /** Where up and right in the picture lead on the floor. Right below the camera the line of sight says nothing, and the camera's own direction counts. */
  function floor({ pos, forward }, at) {
    const unit = ([a, b]) => [a / Math.hypot(a, b), b / Math.hypot(a, b)], ahead = unit(forward), away = pos ? [at[0] - pos[0], at[1] - pos[1]] : ahead, far = Math.hypot(...away);
    const share = pos ? clamp((far - 0.5) / 1.5, 0, 1) : 0, ray = far > 0 ? unit(away) : ahead;
    return { up: unit([0, 1].map((i) => ray[i] * share + ahead[i] * (1 - share))), right: [ahead[1], -ahead[0]] };
  }
  /** While he aims, the thumb only turns him to where it points. */
  const byThumb = ({ x, y, aim, high }, view) => (aim ? { ...steer(x, -y, view, true), move: high } : goTo(x, -y, view));

  return {
    keys,
    /** Queues a command of the interface for the rules; one goes out per step. */
    send: (command) => commands.push(command),
    /** Drops presses that were meant for a screen over the game. */
    forget() { pressed.clear(); gamepad(); fingers?.forget(); },

    /** Input for one step. view: {controls: 'tank'|'modern', camera, yaw, player}; blocked: a screen is open. */
    read(view, blocked) {
      const pad = gamepad(), ui = commands.shift() ?? null;
      const on = (a) => keys[a].some((c) => held.has(c)) || pad.held(a);
      const hit = (a) => keys[a].some((c) => pressed.has(c)) || pad.pressed(a);
      if (blocked) { pressed.clear(); fingers?.forget(); return { ...REST, ui }; }
      const hand = fingers?.read(view.player) ?? NOTHING;
      const x = clamp(on('right') - on('left') + pad.x, -1, 1), y = clamp(on('forward') - on('back') - pad.y, -1, 1);
      const aim = on('aim'), way = hand.on || hand.aim ? byThumb(hand, view) : view.controls === 'modern' && !aim ? steer(x, y, view) : { move: y, turn: -x };
      const input = { run: on('run') || hand.run, ...way, aim: aim || hand.aim, fire: hit('fire') || hand.fire, use: hit('use') || hand.use, reload: hit('reload') || hand.reload, pet: on('pet') || hand.pet, ui };
      pressed.clear();
      return input;
    },
  };
}
