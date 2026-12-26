/** The label for a hint: the key on the keyboard, the name of the button on the controller in use, or of the control for fingers. */
import { PAD_ACTIONS } from './gamepad.js';
import { t } from './i18n.js';

const KEYS = { walk: 'W A S D', run: 'Shift', aim: 'Right mouse or Q', fire: 'Left mouse or Space', reload: 'R', use: 'E', pockets: 'I', plan: 'M', notebook: 'N', pet: 'C',
  pause: 'Esc', ok: 'Enter', back: 'Esc', previous: '\u232b', skip: 'Esc', tab: 'Q', page: 'Q', choose: '\u2190 \u2192', turn: '\u2191 \u2193' };
/** In the menus some buttons mean something else. */
const BUTTONS = { ...PAD_ACTIONS, ok: 'a', back: 'b', previous: 'b', skip: 'menu', tab: 'lb', page: 'rb', notebook: 'lb', pet: 'rb' };
const WAYS = { walk: 'Left stick', choose: 'Left, right', turn: 'Up, down' };
const NAMES = { a: 'A', b: 'B', x: 'X', y: 'Y', lb: 'LB', rb: 'RB', lt: 'Left trigger', rt: 'Right trigger', view: 'View', menu: 'Menu',
  ls: 'Left stick press', rs: 'Right stick press', up: 'D-pad up', right: 'D-pad right', down: 'D-pad down', left: 'D-pad left' };

/** Instead of a controller: he plays with his fingers. In the menus they tap what they mean, so nothing needs a name there;
 *  only the help (ui/help.js) has to say which sign it means. */
export const FINGERS = 'fingers';
const TOUCHES = { walk: 'Left thumb', run: 'Left thumb', aim: 'Crosshair', fire: 'Crosshair', reload: 'Crosshair', use: 'Hand', ok: 'the sign below', pockets: 'Pockets', plan: 'Floor plan', notebook: 'Notebook', pause: 'Pause' };

/** Name of the place a control was read from. printed: the layout with the names on the controller, or null if nobody knows them. */
export function sourceName(source, printed) {
  const same = (other) => ['button', 'axis', 'hat', 'dir'].every((key) => other[key] === source[key]) && other.to === source.to;
  const name = Object.keys(printed ?? {}).find((control) => same(printed[control]));
  if (name) return NAMES[name] ?? `${name.startsWith('stick') ? 'Left' : 'Right'} stick`;
  if (source.button !== undefined) return t('Button {number}', { number: source.button + 1 });
  return source.hat !== undefined ? 'D-pad' : t('Trigger {number}', { number: source.axis + 1 });
}

/** hint('use') is "E"; hint('use', pads.current) is "A", "Button 4" on a controller nobody knows, or '' if it has none for this; hint('use', FINGERS) is "Hand". */
export function hint(action, controller = null) {
  if (controller === FINGERS) return TOUCHES[action] ?? '';
  if (!controller) return KEYS[action];
  if (WAYS[action]) return WAYS[action];
  const source = controller.layout[BUTTONS[action]];
  return source ? sourceName(source, controller.printed) : '';
}
