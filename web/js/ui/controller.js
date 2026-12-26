/**
 * The controller screen. "Trying": the drawing follows the hands. "Teaching": one question after another (gamepad-learn.js).
 *
 * It listens to the controller itself, because the usual menu buttons may still sit in the wrong places: as long as the paper card
 * has the focus, every press is tried or learned. Holding the stick down leads to the signs below; there any button presses the sign.
 */
import { IDLE } from '../gamepad.js';
import { createEar, createLessons, LESSONS } from '../gamepad-learn.js';
import { t } from '../i18n.js';
import { sourceName } from '../prompts.js';
import { h, redraw, sign } from './dom.js';
import { createPadPicture } from './padpicture.js';

const HOLD = 0.45;             // seconds the stick is held down to get to the signs

const NAMES = { walk: 'Walk', aim: 'Aim', fire: 'Fire', use: 'Look or take', run: 'Run', reload: 'Reload', pockets: 'Pockets',
  plan: 'Floor plan', pause: 'Pause', dpad: 'D-pad' };
const ASK = {
  stick_up: 'Push the left stick forward, then let go.', stick_right: 'Now push it to the right, then let go.',
  stick_down: 'Now press down.', stick_left: 'Now press left.',
  lt: 'Pull the trigger you want to aim with, usually the left one.', rt: 'Pull the trigger you want to fire with, usually the right one.',
  a: 'Press the button for looking, taking and opening doors, for example A.', b: 'Press the button to run with, for example B.',
  x: 'Press the button that reloads, for example X.', y: 'Press the button that opens your pockets, for example Y.',
  view: 'Press the button for the floor plan: the small one left of the middle.', menu: 'Press the button for a break: the small one right of the middle.',
  up: 'Press up on the d-pad. No d-pad? Skip this one.', right: 'Now right on the d-pad.', down: 'Now down on the d-pad.', left: 'Now left on the d-pad.',
};
const REMARKS = {
  button: 'That was a button. Walking needs the stick.', trigger: 'That was a trigger. Walking needs the stick.',
  dpad: 'That was the d-pad. Please pick a button or a trigger.', again: 'That was not clear. Once more, please, straight up.',
};
const KINDS = {
  standard: 'The browser knows this controller.', learned: 'It works the way you taught it.', unknown: 'We have not met this controller before.',
  luna: 'The layout for it is a good guess. If the drawing does something else than you, teach it.',
};
const WAY_OUT = 'Hold the stick down to get to the signs below, then press any button.';
const NO_WAY_YET = 'Once the stick is learned, it also leads to the signs below.';

export function createController({ pads, close, sound }) {
  const picture = createPadPicture();
  const name = h('h3'), kind = h('p');
  const title = h('h2'), ask = h('p', { class: 'pad-ask' }), remark = h('p', { class: 'pad-remark', role: 'status' });
  const card = h('div', { class: 'paper pad-card', tabIndex: 0, role: 'group', 'aria-label': 'Your controller' }, title, ask, remark);
  const list = h('ul', { class: 'pad-list' });
  const foot = h('footer', { class: 'pad-signs' });
  const wayOut = h('p', { class: 'pad-way-out' });
  const el = h('section', { class: 'screen pad', 'aria-label': 'Controller' },
    h('div', { class: 'plate pad-plate' }, picture.el, name, kind), h('div', { class: 'pad-side' }, card, list), wayOut, foot);

  let shown = null;            // id of the controller on the screen
  let lessons = null;          // while teaching
  let ear = null;
  let pressed = true;          // a button is down; true at first, so that the press that led here does nothing more
  let way = null, held = 0;    // where the stick points, and for how long

  const small = (label, onclick, more) => sign(label, () => { onclick(); card.focus(); }, { ...more, className: 'small' });

  /** Leaves the screen, and does not let it open by itself for this controller again. */
  function leave() {
    if (pads.asks) pads.keep();
    close();
  }

  function teach() {
    lessons = createLessons(pads.current.printed);
    ear = null;
    draw();
  }

  /** After an answer or a skipped question. */
  function goOn(words = '') {
    if (lessons.now) return draw(words);
    if (Object.keys(lessons.given).length) pads.learn(lessons.layout); else pads.keep();
    lessons = null;
    draw('Learned. It will be remembered.');
  }

  function chip(controls, layout) {
    const source = layout[controls[0]];
    if (!source) return h('span', { class: 'pad-none' }, lessons ? '' : 'nothing');
    if (controls.length === 1 || pads.current.printed) return h('kbd', {}, sourceName(source, pads.current.printed).replace(/^D-pad.*/, 'D-pad'));
    return h('kbd', {}, source.hat !== undefined ? 'D-pad' : source.button !== undefined ? 'Buttons' : 'Stick');
  }

  function drawList() {
    const layout = lessons?.given ?? pads.current?.layout ?? {};
    list.replaceChildren(...LESSONS.map(({ id, controls }) => h('li', { class: lessons?.now?.id === id ? 'now' : '' },
      h('span', {}, NAMES[id]), pads.current ? chip(controls, layout) : null)));
  }

  function draw(words = '') {
    const now = pads.current;
    name.textContent = t(now?.name ?? 'No controller');
    kind.textContent = !now ? '' : t(lessons && now.kind !== 'unknown' ? 'What you press now is learned.' : KINDS[now.kind]);
    wayOut.textContent = !now ? '' : t(lessons && !lessons.given.stick_down ? NO_WAY_YET : WAY_OUT);
    remark.textContent = t(words);
    drawList();
    if (!now) {
      title.textContent = t('Nothing is connected');
      ask.textContent = t('Plug the controller in, or connect it in the Bluetooth settings of the computer. Then press any button on it.');
      redraw(foot, sign('Close', close, { className: 'small' }));
    } else if (lessons) {
      const first = lessons.now.id === LESSONS[0].id;
      title.textContent = t(NAMES[lessons.now.id]);
      ask.textContent = t(ASK[lessons.now.control]);
      redraw(foot, small('One back', () => { lessons.back(); draw(); }, { disabled: first && lessons.now.control === LESSONS[0].controls[0] }),
        small('Skip this one', () => { lessons.skip(); goOn(); }), small('Start over', () => { lessons.reset(); draw(); }),
        sign('Leave it as it was', leave, { className: 'small' }));
    } else {
      title.textContent = t('Try everything once');
      ask.textContent = t('Press, pull and push. The drawing should do the same as your hands.');
      redraw(foot, sign('That fits', leave, { className: 'small' }), small('Teach it, button by button', teach),
        now.kind === 'learned' && small('Forget what it learned', () => { pads.forget(); start(); }));
    }
  }

  /** For the controller that is there now: unknown ones are taught at once, the others can be tried. */
  function start() {
    shown = pads.current?.id ?? null;
    lessons = null;
    pressed = true;
    if (pads.current?.kind === 'unknown') teach(); else draw();
    picture.set(IDLE);
    card.focus();
  }

  function answer(heard, hasSticks) {
    const result = lessons.answer(heard, hasSticks);
    if (result === null) return;
    sound(result === 'learned' ? 'ui_select' : 'ui_error');
    if (result === 'learned') goOn();
    else if (result.taken === lessons.now.id) remark.textContent = t('That direction is known already.');
    else remark.textContent = REMARKS[result] ? t(REMARKS[result]) : t('That is {name} already. Try another one, or skip this.', { name: t(NAMES[result.taken]) });
  }

  /** Between the card and the signs. */
  function steer(on, dt) {
    const now = ['up', 'right', 'down', 'left'].find((dir) => on[`stick_${dir}`] || on[dir]) ?? null;
    const fresh = now !== way, before = held;
    held = fresh ? 0 : held + dt;
    way = now;
    const signs = [...foot.querySelectorAll('button:not(:disabled)')], at = signs.indexOf(document.activeElement);
    let to = null;
    if (at < 0) to = way === 'down' && held >= HOLD && before < HOLD ? signs[0] : null;
    else if (fresh) to = { up: card, left: signs[at - 1], right: signs[at + 1] }[way];
    if (!to) return;
    to.focus();
    sound('ui_move');
  }

  return {
    el,
    back: leave,
    open: start,
    /** Once per frame while the screen is up. */
    poll(dt) {
      pads.read();
      if ((pads.current?.id ?? null) !== shown) return start();
      const pad = pads.raw();
      if (!pad) return;
      const state = pads.peek(lessons ? lessons.given : pads.current.layout);
      picture.set(state, lessons?.now.control);
      steer(state.on, dt);
      const down = pad.buttons.some(({ value }) => value > 0.5), fresh = down && !pressed;
      pressed = down;
      if (foot.contains(document.activeElement)) {
        ear = null;
        if (fresh) document.activeElement.click();
      } else if (lessons) {
        ear ??= createEar();
        const heard = ear(pad, dt);
        if (heard) answer(heard, pad.axes.length > 1);
      }
    },
  };
}
