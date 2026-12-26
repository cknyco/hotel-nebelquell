/** Settings, the pause screen and the list of controls. */
import { STANDARD } from '../gamepad.js';
import { LANGUAGES, t } from '../i18n.js';
import { canFill } from '../phone.js';
import { isTelephone } from '../quality.js';
import { hint } from '../prompts.js';
import { difficultyOf } from '../sim/difficulty.js';
import { hasNotebook } from '../sim/evidence.js';
import { h, sign } from './dom.js';
import { currentGoal } from './facts.js';
import { NIGHTS } from './night.js';
import { touchIcon } from './touchicons.js';

const TELEPHONE = Boolean(globalThis.matchMedia) && isTelephone();

export const DEFAULT_SETTINGS = {
  language: null,          // en | es | de; null: the language of the browser, see i18n.js
  controls: 'tank',        // tank | modern
  master: 0.8, music: 0.7, effects: 0.9, ambience: 0.7,
  captions: !TELEPHONE,    // written descriptions of sounds; a telephone has little room for them
  hints: true,             // help with the buttons, see sim/hints.js
  stream: false,           // live stream: the radio of room 22 plays only the game's own music, SoundCloud is never contacted
  textSize: 1,             // 0.85 | 1 | 1.15 | 1.3
  reducedEffects: false,   // no shake, flicker, mist or edge effects
  quality: 'auto',         // auto | full | light, see quality.js
  fullScreen: true,        // with fingers: a night takes the whole screen, where the browser allows it
};

const YES_NO = [[true, 'On'], [false, 'Off']];
const ROWS = [
  ['language', 'Language / Idioma / Sprache', LANGUAGES],
  ['controls', 'Steering', [['tank', 'Classic: turn and walk'], ['modern', 'Modern: walk where you push']]],
  ['master', 'Everything'], ['music', 'Music'], ['effects', 'Sounds'], ['ambience', 'Wind and water'],
  ['captions', TELEPHONE ? 'Sounds in writing (at first off on telephones)' : 'Sounds in writing', YES_NO],
  ['hints', 'Hints about the buttons', YES_NO],
  ['textSize', 'Size of the text', [[0.85, 'Small'], [1, 'Normal'], [1.15, 'Large'], [1.3, 'Largest']]],
  ['reducedEffects', 'Calm picture: no shake, flicker or mist', YES_NO],
  ['quality', 'Picture, all of it from the next start on', [['auto', 'By itself'], ['full', 'Full'], ['light', 'Light, for telephones']]],
  ...(canFill && matchMedia('(any-pointer: coarse)').matches ? [['fullScreen', 'Whole screen when a night begins', YES_NO]] : []),
  ['stream', "Live stream: the radio plays only the game's own music", YES_NO],
];

const CONTROLS = [
  ['Walk and turn', 'W A S D or arrows', 'walk'], ['Run', 'Shift', 'run'], ['Half turn', 'Shift and back', 'run', '{control} and back'],
  ['Aim', 'Right mouse or Q', 'aim'], ['Fire', 'Left mouse or Space', 'fire'], ['Reload', 'R', 'reload'],
  ['Look or take', 'E or Enter', 'use'], ['Pockets', 'I or Tab', 'pockets'], ['Floor plan', 'M', 'plan'], ['Notebook', 'N', 'notebook'], ['Stroke Olivia (hold)', 'C', 'pet'], ['Pause', 'Esc', 'pause'],
];

/** The notebook and Olivia have their line once he has it, or has met her. */
const has = (state) => ([, , action]) => ({ notebook: hasNotebook(state), pet: state.olivia?.met })[action] ?? true;
/** controller: pads.current; without one the table names the usual buttons. */
const controlsTable = (controller, state) => h('table', { class: 'controls' },
  h('thead', {}, h('tr', {}, h('th', {}), h('th', {}, 'Keyboard'), h('th', {}, 'Controller'))),
  h('tbody', {}, CONTROLS.filter(has(state)).map(([what, keys, action, words = '{control}']) => h('tr', {}, h('th', {}, what), h('td', {}, keys),
    h('td', {}, t(words, { control: t(hint(action, controller ?? { layout: STANDARD, printed: STANDARD }) || 'not set') }))))));

const FINGERS = [
  ['Walk', 'Left thumb on the picture: push where Jhon shall go', 'walk'], ['Run', 'Push further', 'run'], ['Aim', 'Hold', 'aim'], ['Head or legs', 'Slide up or down while you hold', 'aim'],
  ['Fire', 'Let go', 'fire'], ['Lower the weapon', 'Slide to the left, then let go', 'aim'], ['Reload', 'Tap the crosshair when the weapon is empty, before that the small sign beside it', 'reload'], ['Look or take', 'Tap, or tap the line below', 'use'], ['Break free', 'Tap quickly', 'use'],
  ['Stroke Olivia', 'Hold the paw while she is near', 'pet'], ['Notebook', 'Tap', 'notebook'], ['Pockets', 'Tap', 'pockets'], ['Floor plan', 'Tap', 'plan'], ['Pause', 'Tap', 'pause'],
];
/** asks(): what a long press on the word for the pause does, see whenHeld(). */
const fingersTable = (state, asks) => h('table', { class: 'controls' }, h('tbody', {}, FINGERS.filter(has(state)).map(([what, how, action]) => {
  const row = h('tr', {}, h('th', {}, what), h('td', { class: 'finger-cell' }, touchIcon(action), h('span', {}, how)));
  return action === 'pause' ? whenHeld(row, asks) : row;
})));

export function createSettings({ settings, act, open, close, sound }) {
  const change = (key, value) => {
    settings[key] = value;
    act({ type: 'setting', key, value });
    sound('ui_move');
  };

  /** now, set: where the choice is kept, if not in the settings. */
  function choice(key, label, options, now = () => settings[key], set = (value) => change(key, value)) {
    const value = h('span', { class: 'choice-value' });
    const show = () => { value.textContent = t(options.find(([v]) => v === now())?.[1] ?? 'Only during a night'); };
    const button = h('button', { class: 'setting', type: 'button', 'data-key': key, onclick: () => button.adjust(1) },
      h('span', { class: 'setting-name' }, label), h('span', { class: 'choice' }, h('i', {}, '\u2039'), value, h('i', {}, '\u203a')));
    button.adjust = (step) => {
      const at = options.findIndex(([v]) => v === now());
      set(options[(at + step + options.length) % options.length][0]);
      show();
    };
    show();
    return Object.assign(button, { show });
  }

  function slider(key, label) {
    const number = h('output', {}, '');
    const input = h('input', { type: 'range', min: 0, max: 1, step: 0.05, value: settings[key], 'data-key': key,
      oninput: () => { change(key, Number(input.value)); show(); } });
    const show = () => {
      number.textContent = Math.round(settings[key] * 100);
      input.style.setProperty('--fill', `${settings[key] * 100}%`);
    };
    input.adjust = (step) => {
      input.value = Number(input.value) + step * 0.05;
      input.dispatchEvent(new Event('input'));
    };
    show();
    return h('label', { class: 'setting' }, h('span', { class: 'setting-name' }, label), h('span', { class: 'slider' }, input, number));
  }

  /** The difficulty belongs to the night that is running, and is kept with it. */
  let night = null;
  const difficulty = choice('difficulty', 'Difficulty', NIGHTS, () => night && difficultyOf(night), (value) => {
    act({ type: 'difficulty', value });
    sound('ui_move');
  });

  const [language, ...others] = ROWS.map(([key, label, options]) => (options ? choice(key, label, options) : slider(key, label)));
  const el = h('section', { class: 'screen settings', 'aria-label': 'Settings' }, h('div', { class: 'plate settings-plate' },
    h('h2', {}, 'House settings'), h('div', { class: 'settings-rows' }, language, difficulty, others),
    h('footer', {}, sign('Controller', () => open('controller')), sign('Done', () => close(), { key: 'done' }))));
  return {
    el,
    back: close,
    open(state) {
      night = state;
      difficulty.disabled = !night;
      difficulty.show();
    },
  };
}

const LONG = 0.8, STILL = 12;      // seconds that a finger rests, and pixels that it may stir meanwhile

/** Calls does() when a finger rests on this element. Neither the mouse nor a tap does anything here, and nothing on the screen speaks of it. */
export function whenHeld(el, does) {
  let timer = null, from = null;
  const stop = () => { clearTimeout(timer); timer = null; };
  el.addEventListener('pointerdown', ({ pointerType, clientX, clientY }) => {
    stop();
    if (pointerType === 'mouse') return;
    from = [clientX, clientY];
    timer = setTimeout(does, LONG * 1000);
  });
  el.addEventListener('pointermove', ({ clientX, clientY }) => { if (timer !== null && Math.hypot(clientX - from[0], clientY - from[1]) > STILL) stop(); });
  for (const type of ['pointerup', 'pointercancel', 'pointerleave']) el.addEventListener(type, stop);
  return el;
}

export function createPause({ world, pads, open, close, toTitle, hint }) {
  const goal = h('p', { class: 'pause-goal' });
  const clock = h('span', { class: 'clock' });
  const controls = h('div');
  let leaving = false;
  const leave = sign('Leave the house', () => {
    if (leaving) return toTitle();
    leaving = true;
    leave.querySelector('.sign-label').textContent = t('Leave without a report?');
  }, { key: 'leave' });
  const el = h('section', { class: 'screen pause', 'aria-label': 'Paused' },
    h('nav', { class: 'pause-menu' }, whenHeld(h('h2', {}, 'A moment, please'), () => open('help')), sign('Back to the night', () => close()),
      sign('Settings', () => open('settings')), sign('Load a report', () => open('load')), leave),
    h('div', { class: 'plate pause-plate' }, h('header', {}, clock, goal), controls));
  return {
    el,
    back: close,
    on(action) {
      if (action === 'help') open('help');
      return action === 'help';
    },
    open(state) {
      clock.textContent = currentGoal(world, state).clock;
      goal.textContent = currentGoal(world, state).text;
      controls.replaceChildren(hint.touch?.() ? fingersTable(state, () => open('help')) : controlsTable(pads.current, state));
      leaving = false;
      leave.querySelector('.sign-label').textContent = t('Leave the house');
    },
  };
}
