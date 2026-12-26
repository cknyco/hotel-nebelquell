/** Title poster, credits, the loading card and the "gone" screen. */
import { language, LANGUAGES } from '../i18n.js';
import { difficultyOf } from '../sim/difficulty.js';
import { wordmark } from './art.js';
import { h, sign, svg } from './dom.js';
import { currentGoal } from './facts.js';
import { scene } from './scene.js';

/** A drawing of 1600 x 1000 that fills its place. */
export function poster(markup) {
  const picture = svg('0 0 1600 1000', markup, 'poster');
  picture.setAttribute('preserveAspectRatio', 'xMidYMid slice');
  return picture;
}

const lettering = () => {
  const { viewBox, markup } = wordmark(true);
  return svg(viewBox, markup, 'wordmark');
};

/** Where the newest save left off, as the hint on a "continue" button. */
const whereabouts = (world, state) => `${world.rooms[state.room].name}, ${currentGoal(world, state).clock}`;

const anyReport = (saves) => [...saves.list(), saves.before()].some(Boolean);

export function createTitle({ world, settings, act, saves, open }) {
  const menu = h('nav', { class: 'title-menu' });
  const speak = (id) => { if (id !== settings.language) { settings.language = id; act({ type: 'setting', key: 'language', value: id }); } };
  /** Every language on one plate, each in its own words, and the one in use marked. */
  const tongues = h('div', { class: 'tongues', role: 'group', 'aria-label': 'Language / Idioma / Sprache' }, LANGUAGES.map(([id, name]) => h('button', { type: 'button', lang: id,
    'aria-pressed': String(id === language()), 'data-key': id === language() ? 'language' : `language-${id}`, onclick: () => speak(id) }, name)));
  const el = h('section', { class: 'screen title', 'aria-label': 'Title' }, poster(scene('night')), h('div', { class: 'mist' }),
    h('div', { class: 'poster-frame' }),
    h('header', {}, h('h1', { 'aria-label': 'Hotel Nebelquell' }, lettering()),
      h('p', {}, 'Kurhaus and mineral spring, 1,640 metres. Closed since 1963.')),
    menu, h('p', { class: 'title-foot' }, 'A survival-horror game for two people who would come back for each other.'),
    tongues);
  return {
    el,
    open() {
      const latest = saves.latest();
      menu.replaceChildren(
        ...(latest ? [sign('Continue', () => act({ type: 'continue' }), { hint: whereabouts(world, latest) })] : []),
        sign('New night', () => open('night')),
        sign('Load a report', () => open('load'), { disabled: !anyReport(saves) }),
        sign('Settings', () => open('settings')),
        sign('Credits', () => open('credits')));
    },
  };
}

export function createLoading() {
  return {
    el: h('section', { class: 'screen loading', role: 'status' }, lettering(), h('p', {}, 'Lighting the stove'), h('span', { class: 'drip' })),
  };
}

const CREDITS = [
  ['', 'For Jhon from Christoph ❤️'],
  ['With', 'Jhon as himself, who does not leave without his husband', 'Christoph as himself, who would rather have him late than brave'],
  ['Made by', 'Claude, the AI from Anthropic, who wrote the story, built the house and its guests, composed the music and coded the game',
    'Christoph, who had the idea and saw at once when a face was not the right one'],
  ['Also in the house', 'Herr Glocke, bath attendant', 'The Steeped, guests and staff', 'One cook, who hid the key behind the butter', 'Somebody behind a mask, a different one every night'],
  ['An original game', 'Hotel Nebelquell is an original work. Its story, characters, creatures, rooms, puzzles, pictures, words, music and sounds were made for it.',
    'The Kurhaus, its spring and its staff are invented. Jhon and Christoph are not.'],
  ['Made with', 'Python, NumPy and Blender for the rooms, the figures and the sound', 'Plain JavaScript and WebGL in the browser, with no libraries',
    'The way it was built was inspired by Squirrel View, a film made entirely from code'],
];

const REST = 4, PACE = 1.1;      // seconds before the credits begin to run, and how many lines of the window they run in one

const LAST = 12;                  // seconds on the last line before the way home begins by itself

/** homeward(): the credits of the ending midnight, which lead on to the train instead of the title. */
export function createCredits({ close, settings, homeward }) {
  const page = h('div', { class: 'credits-sheet' }, lettering(),
    CREDITS.map(([head, ...lines]) => h('div', { class: head ? 'credit' : 'credit dedication' },
      head && h('h2', {}, head), lines.map((line) => h('p', {}, line)))));
  const el = h('section', { class: 'screen credits', 'aria-label': 'Credits' }, page,
    h('footer', {}));
  let time = 0, top = 0, rested = 0, byHand = false;
  page.addEventListener('wheel', () => { byHand = true; }, { passive: true });
  return {
    el,
    back: close,
    open() {
      time = top = rested = 0;
      byHand = false;
      page.scrollTop = 0;
      el.lastChild.replaceChildren(sign(homeward() ? 'Go on' : 'Back to the title', () => close(), { key: 'back' }));
    },
    /** They run slowly to their last line and stay there, or go on from there to the train. Whoever turns them by hand keeps them. */
    poll(dt) {
      time += dt;
      if (time < REST || byHand || settings.reducedEffects) return;
      const end = page.scrollHeight - page.clientHeight;
      if (top >= end && homeward() && (rested += dt) > LAST) return close();
      top = Math.min(end, top + PACE * dt * parseFloat(getComputedStyle(page).width) / 52);
      page.scrollTop = top;
    },
    on(action) {
      if (action !== 'up' && action !== 'down') return false;
      byHand = true;
      page.scrollBy({ top: action === 'up' ? -90 : 90 });
      return true;
    },
  };
}

const STILL = 1.8;   // seconds without an answer: whoever was held is still pressing A to get free

export function createGone({ world, act, saves, open, toTitle }) {
  const menu = h('nav', { class: 'gone-menu' });
  const phone = svg('0 0 120 90', `<g class="receiver"><path d="M14 34c0-20 92-20 92 0c0 9-3 12-9 12H85c-6 0-8-3-8-9c0-4-34-4-34 0c0 6-2 9-8 9H23c-6 0-9-3-9-12z"/></g>
    <path class="phone-body" d="M30 48h60l12 36H18z"/><circle class="phone-dial" cx="60" cy="66" r="12"/>
    <path class="phone-wave" d="M4 20q-6 12 0 24M116 20q6 12 0 24"/>`, 'phone');
  const el = h('section', { class: 'screen gone', 'aria-label': 'The night ends here' }, phone,
    h('h1', {}, 'The line has gone quiet.'),
    h('p', {}, 'Christoph lets it ring. He has decided that you are only out of the room.'), menu);
  let wait = 0;
  return {
    el,
    on: () => wait > 0,
    poll(dt) { wait -= dt; },
    open(state) {
      wait = STILL;
      const latest = saves.latest();
      menu.replaceChildren(
        latest ? sign('Pick up', () => act({ type: 'continue', again: true }), { hint: whereabouts(world, latest) })
          : sign('Pick up', () => act({ type: 'new', difficulty: difficultyOf(state) }), { hint: 'from the beginning' }),
        ...(anyReport(saves) ? [sign('Load a report', () => open('load'))] : []),
        sign('Back to the title', toTitle));
    },
  };
}
