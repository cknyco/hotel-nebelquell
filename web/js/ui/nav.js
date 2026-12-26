/** Turns keyboard and gamepad into the same few actions, and moves the focus between the controls of a screen.
 *
 *  help is on no sign and has no button of its own: Shift and H, or X and LB together, on every screen that knows it.
 *
 *  Actions: up down left right ok back tab help, leave (Esc or the menu button: like back, but skips the introduction), lb (closes the
 *  notebook that it opened, elsewhere it is tab), and from the running game: pause pockets plan notebook.
 *  `onAction(action)` returns true if it used the action. Used keys never reach the game's own key listeners. */

const MENU_KEYS = {
  ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right',
  KeyD: 'right', Enter: 'ok', NumpadEnter: 'ok', Space: 'ok', KeyE: 'ok', Escape: 'leave', Backspace: 'back', KeyQ: 'tab',
  KeyI: 'pockets', KeyM: 'plan', KeyN: 'notebook', Tab: 'pockets',
};
const PLAY_KEYS = { Escape: 'pause', KeyP: 'pause', KeyI: 'pockets', Tab: 'pockets', KeyM: 'plan', KeyN: 'notebook' };
/** By the names of gamepad.js. The left stick counts as four more buttons. */
const MENU_PAD = { a: 'ok', b: 'back', y: 'pockets', lb: 'lb', rb: 'tab', view: 'plan', menu: 'leave', up: 'up', down: 'down', left: 'left', right: 'right',
  stick_up: 'up', stick_down: 'down', stick_left: 'left', stick_right: 'right' };
const PLAY_PAD = { y: 'pockets', view: 'plan', menu: 'pause', lb: 'notebook' };
const HELP = ['x', 'lb'];
const MOVES = ['up', 'down', 'left', 'right'];
const FOCUSABLE = 'button:not(:disabled), input:not(:disabled), [tabindex="0"]';

/** pads: see gamepad.js. inSetup(): the controller screen is up; it listens to the controller itself. */
export function createNav({ inMenu, inSetup, pads, onAction }) {
  const nav = { device: globalThis.matchMedia?.('(pointer: coarse)').matches ? 'touch' : 'keyboard', poll, move, focusFirst, keep };      // a telephone, until something else is used
  let marked = null, place = [0, 0];      // the control that had the focus last, and the middle of it
  let held = new Map();          // pressed gamepad button -> seconds until it repeats

  addEventListener('pointerdown', ({ pointerType }) => {
    if (pointerType !== 'mouse') nav.device = 'touch'; else if (nav.device === 'touch') nav.device = 'keyboard';
  }, { capture: true });
  addEventListener('keydown', (event) => {
    if (!event.code || /^(Audio)?Volume/.test(event.code)) return;      // the keys at the side of a telephone
    nav.device = 'keyboard';
    const menu = inMenu();
    const action = menu && event.shiftKey && event.code === 'KeyH' ? 'help' : (menu ? MENU_KEYS : PLAY_KEYS)[event.code];
    if (!action || event.metaKey || event.altKey) return;
    if (event.repeat && !MOVES.includes(action)) return stop(event);
    if (onAction(action) || (menu && event.code !== 'Tab')) stop(event);
  }, { capture: true });

  function stop(event) {
    event.preventDefault();
    event.stopImmediatePropagation();
  }

  /** Every pressed button is remembered, used or not: the A that opened a conversation must not also answer it. */
  function poll(dt) {
    const pressed = Object.keys(pads.read().on);
    const before = held;
    held = new Map();
    const asks = !inSetup() && inMenu() && HELP.every((button) => pressed.includes(button)) && !HELP.every((button) => before.has(button));
    if (asks) onAction('help');
    for (const button of pressed) {
      const wait = before.has(button) ? before.get(button) - dt : 0;
      const action = inSetup() || (asks && HELP.includes(button)) ? null : (inMenu() ? MENU_PAD : PLAY_PAD)[button];
      if (!before.has(button)) nav.device = 'gamepad';
      if (action && (!before.has(button) || (wait <= 0 && MOVES.includes(action)))) onAction(action);
      held.set(button, wait > 0 ? wait : before.has(button) ? 0.13 : 0.4);
    }
  }

  function focusFirst(el) {
    el.querySelector(FOCUSABLE)?.focus({ preventScroll: true });
  }

  /** Something is always marked, or a press of A would find nothing. If the control that was marked has gone or been switched off, or somebody has
   *  clicked beside it, the nearest one is marked. Asked once per frame. */
  function keep(el) {
    const now = document.activeElement, middle = (of) => { const { x, y, width, height } = of.getBoundingClientRect(); return [x + width / 2, y + height / 2]; };
    if (el.contains(now)) {
      if (now !== marked) [marked, place] = [now, middle(now)];
      return;
    }
    const far = (of) => { const [x, y] = middle(of); return Math.hypot(x - place[0], y - place[1]); };
    const near = [...el.querySelectorAll(FOCUSABLE)].filter((of) => of.checkVisibility({ visibilityProperty: true })).sort((a, b) => far(a) - far(b))[0];
    near?.focus({ preventScroll: true });
  }

  /** Moves the focus to the nearest control in a direction. Sliders and choices use left and right themselves. */
  function move(el, direction) {
    const from = document.activeElement;
    if (!el.contains(from)) return focusFirst(el);
    if (from.adjust && (direction === 'left' || direction === 'right')) return from.adjust(direction === 'left' ? -1 : 1);
    const a = from.getBoundingClientRect();
    const [ax, ay] = [a.x + a.width / 2, a.y + a.height / 2];
    let best = null;
    let bestScore = Infinity;
    for (const other of el.querySelectorAll(FOCUSABLE)) {
      const b = other.getBoundingClientRect();
      if (other === from || !b.width) continue;
      const vertical = direction === 'up' || direction === 'down';
      const sign = direction === 'up' || direction === 'left' ? -1 : 1;
      const gap = sign * (vertical ? b.y + b.height / 2 - ay : b.x + b.width / 2 - ax);
      const edge = vertical ? b.height / 2 : b.width / 2;
      if (gap < Math.min(edge, vertical ? a.height / 2 : a.width / 2)) continue;
      const aside = vertical ? Math.max(0, Math.max(b.x - ax, ax - b.right)) : Math.max(0, Math.max(b.y - ay, ay - b.bottom));
      const score = gap + aside * 2.5;
      if (score < bestScore) { best = other; bestScore = score; }
    }
    best?.focus();
    best?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  }

  return nav;
}
