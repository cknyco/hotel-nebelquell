/**
 * Two films, one player. How it began: six pictures with a few sentences each, before the first room of a new night. They run by themselves like
 * the opening of a film: each stays as long as one needs to read it twice, then it melts into the next; after the last one comes the first room.
 * The Night of the Masks (SECOND): four pictures, a silence, one sound from the pipes, the name on black; it comes once, on the
 * first ride up, and melts into the corridor. A goes on at once, B goes back a page, which then waits for a button, and the menu button skips
 * everything. The keys are named only after one has been touched.
 */
import { t } from '../i18n.js';
import { h } from './dom.js';
import { box, disc, shape } from './introkit.js';
import { bell, brochure, walk } from './intronow.js';
import { evening, midnight, morning } from './introthen.js';
import { poster } from './title.js';
import { dancers, tray } from './film2a.js';
import { lift, stairs } from './film2b.js';

/**
 * music: one waltz for all pages, of which each has its own mix: warm, hollow, bare, then the motif of the two, then cold; see
 * PAGES in src/music_intro.py. On the last page it dies away, so that nothing at all is heard before the bell.
 */
export const PAGES = [
  { picture: evening, music: 'mus_intro_1',
    text: 'At 1,640 metres, high above the valley, stands the Kurhaus Nebelquell. For fifty years people came up to its warm spring to be made well.' },
  { picture: midnight, music: 'mus_intro_2',
    text: 'On New Year\'s Eve 1962 there were forty-one guests. At midnight they went down to the great pool, as every year. In the morning nobody rang for breakfast.' },
  { picture: morning, music: 'mus_intro_3', snow: true,
    text: 'The cable car came down empty. The doors were shut. "Closed since 1963", the brochure says. It does not say why.' },
  { picture: brochure, music: 'mus_intro_4',
    text: 'Jhon found the brochure in December 2026. A hotel in the snow to celebrate Christmas, just the two of us, he said. Romantic. Christoph read the small print, packed the good socks and came along.' },
  { picture: walk, music: 'mus_intro_5', wind: true, snow: true,
    text: 'They took the last car up. By nightfall the snow had reached the windowsills, and the cable had gone quiet.' },
  { picture: bell, toll: true, shade: true, cue: 'intro_toll', gain: 1, tail: 10.4,
    text: 'At one in the morning, somewhere beneath the house, a bell began to toll.' },
];
/** The Night of the Masks. Pictures 1 to 4 under one piece of music that goes further away with every picture; then silence (wait), one sound
 *  from the pipes (cue), and the name on black, which ends the film. */
const SILENCE2 = 3.2, NAME2 = 6;
export const SECOND = { leaves: false, pages: [
  { picture: dancers, music: 'mus_ball', level: 1, text: 'That night, before the pool, there was dancing. Everybody wore a mask, and nobody was to say who was behind it.' },
  { picture: tray, music: 'mus_ball', level: 0.8, text: 'At eleven they played a game. Somebody does a deed. The others find out who, with what, and where.' },
  { picture: stairs, music: 'mus_ball', level: 0.6, text: 'At a quarter to twelve somebody did a real one.' },
  { picture: lift, music: 'mus_ball', level: 0.4, text: 'The guests wrote down what they had seen. Nobody ever read it. For sixty years the house has been waiting for somebody to ask.' },
  { picture: dark, music: null, wait: SILENCE2, cue: 'pipes_who', text: '' },
  { picture: dark, music: null, wait: NAME2, text: 'Chapter Two', title: 'The Night of the Masks' },
] };
export const FIRST = { leaves: true, pages: PAGES };
/** The Night of the Masks comes on the first ride up only: until one of the two arrival talks of the corridor has been held (its trigger sets its done flag). */
export const firstRide = (flags) => !flags['done:corridor_arrive'] && !flags['done:corridor_arrive_together'];
const READING = 32;             // letters per second at which the sentences appear
/** Seconds that a page stays: 14 for a short text, 17 for a long one. */
const stay = (text) => Math.min(17, Math.max(14, 10.9 + text.length * 0.028));
const MELT = { slow: 3.4, soon: 1.4 };      // seconds in which one picture turns into the next: by itself, and after a press
const LAST_LOOK = 1;            // seconds before that in which the words go
const TAIL = 10.4;              // seconds from the breath before the bell to the end of its last echo
const AWAY = { slow: 2.8, soon: 0.9 };      // seconds in which the last picture melts into the first room
const NAMED = 5;                // seconds that the keys are named after one has been touched
const SILENCE = 3.6;            // seconds on the last page before the bell: music and wind are gone after 2.5, see STORY in audio.js

/** Nothing but black: the silence before the pipes, and the name of the chapter. */
function dark() { return box(0, 0, 1600, 1000, '#000'); }

/** Over the last picture, unseen until the blow: the darkness in the rooms of the house, and the snow on its eaves. */
function shaken() {
  const lumps = [[400, 222, 178], [412, 214, 184], [391, 230, 168], [1202, 222, 180], [1190, 215, 186], [1212, 230, 170], [694, 150, 40], [704, 143, 46], [907, 150, 40], [897, 143, 46], [640, 190, 38], [960, 190, 38]];
  return `<g transform="translate(0 30)">${shape('#070c0d', 'M690 152h220v80H690zM400 228h800v158H400zM462 386h242v96H462zM896 386h304v96H896z', 'class="ip-dark"')}
    ${lumps.map(([x, y, far], i) => `<g class="ip-slide" style="--far:${far}px;--after:${(0.06 + (i * 0.37) % 0.5).toFixed(2)}s">${disc(x, y, 7, '#dfe6dd')}${disc(x + 8, y + 3, 5, '#dfe6dd')}${disc(x - 7, y + 4, 4, '#ece8dc')}</g>`).join('')}</g>`;
}

export function createIntro({ act, close, hint }) {
  const stage = h('div', { class: 'intro-stage' });
  const words = h('p', { class: 'intro-words', 'aria-live': 'polite' });
  const dots = h('div', { class: 'intro-dots', role: 'img' }, PAGES.map(() => h('i')));
  const key = (label, action, onclick) => h('button', { class: 'intro-key', type: 'button', onclick }, h('kbd', { 'data-control': action }), h('span', {}, label));
  const goOn = key('Go on', 'ok', () => next());
  const buttons = [key('Back', 'previous', () => previous()), goOn, key('Skip', 'skip', () => skip())];
  const el = h('section', { class: 'screen intro', 'aria-label': 'How it began', onclick: (e) => { if (!e.target.closest('button')) tapped(); } },
    stage, h('div', { class: 'intro-foot' }, words, dots, h('div', { class: 'intro-keys' }, buttons)), h('div', { class: 'poster-frame' }));
  let film = FIRST, at = 0, then = null;
  let left = null;                // seconds until the page turns, or until the bell; null: it waits for a button
  let tail = null;                // seconds until the film ends, once its last sound has begun
  let named = 0;
  const last = () => film.pages.length - 1;

  /** Back to the choice of the night, with the music of the title. */
  const leave = () => { close(); act({ type: 'title' }); };
  function end(pace) {
    left = tail = null;
    el.style?.setProperty('--away', `${AWAY[pace]}s`);
    then();
  }
  const skip = () => end('soon');

  /** On to the next page at once. On the last one the whole text comes first, so that nobody misses the bell in a hurry. */
  function next() {
    const coming = words.getAnimations({ subtree: true });
    if (at < last()) turn(at + 1);
    else if (coming.length) coming.forEach((a) => a.finish());
    else skip();
  }
  /** One page back; there nothing hurries him. A film that cannot be left at its first page (the second) stays where it is. */
  function previous() {
    if (!at) return film.leaves && leave();
    turn(at - 1);
    left = null;
  }

  function turn(to, pace = 'soon') {
    at = to;
    const page = film.pages[at], { picture, music = null, level, wind = false, snow = false } = page, text = t(page.text);
    left = page.wait ?? (at === last() ? SILENCE : stay(text));
    tail = null;
    act({ type: 'score', music, ambience: wind ? 'amb_wind' : null, level });
    while (stage.children.length > 1) stage.firstChild.remove();      // the page before stays below while this one fades in
    stage.append(h('div', { class: `intro-picture ${picture.name}`, style: `--melt: ${MELT[pace]}s` }, poster(picture()), page.shade && poster(shaken()),
      snow && h('div', { class: 'snowfall' }, h('i'), h('i'), h('i'))));
    let read = 0;
    const first = pace === 'slow' && at < last() ? 1.5 : 0.5;           // the picture first, then the words
    words.classList.toggle('going', false);
    if (page.title) words.replaceChildren(h('span', { class: 'intro-small', style: `animation-delay: ${first}s` }, text), ' ', h('span', { class: 'intro-large', style: `animation-delay: ${first + 0.6}s` }, t(page.title)));
    else words.replaceChildren(...text.split(/(?<=\.) /).flatMap((sentence) => {
      const span = h('span', { style: `animation-delay: ${(first + read / READING).toFixed(2)}s` }, sentence);
      read += sentence.length;
      return [span, ' '];
    }));
    dots.setAttribute('aria-label', t('{at} of {count}', { at: at + 1, count: film.pages.length }));
    [...dots.children].forEach((dot, i) => dot.classList.toggle('on', i === at));
    goOn.focus();
  }

  /** A click goes on at once. A finger first brings the signs, which it could not see, as over a film; with them in sight it goes on too. */
  function tapped() {
    if (hint.touch?.()) {
      const seen = el.classList.contains('named');
      touch();
      if (!seen) return;
    }
    next();
  }
  function touch() { named = NAMED; el.classList.toggle('named', true); }

  /** The names of the keys, or of the buttons once a controller is in use. */
  function label() {
    for (const kbd of el.querySelectorAll('kbd')) {
      const name = t(hint(kbd.dataset.control));
      if (kbd.textContent !== name) kbd.textContent = name;
      kbd.hidden = !name;
    }
  }

  return {
    el,
    back() { touch(); previous(); },
    skip,
    /** after: what the film leads to. which: FIRST (the default) or SECOND. */
    show(after, which = FIRST) {
      film = which;
      then = after;
      named = 0;
      el.classList.toggle('named', false);
      stage.replaceChildren();
      label();
      turn(0, 'slow');
    },
    on(action) {
      if (action !== 'back' && action !== 'leave') touch();
      if (action === 'ok') (buttons.includes(document.activeElement) ? document.activeElement : goOn).click();
      return ['ok', 'up', 'down', 'left', 'right'].includes(action);     // the stick must not wander from "Go on" to "Skip"
    },
    poll(dt) {
      label();
      if (named > 0 && (left ?? tail) !== null && (named -= dt) <= 0) el.classList.toggle('named', false);
      if (tail !== null && (tail -= dt) <= 0) return end('slow');
      if (left === null) return;
      left -= dt;
      const page = film.pages[at];
      if (at < last() && !page.cue) {
        if (left <= LAST_LOOK) words.classList.toggle('going', true);
        if (left <= 0) turn(at + 1, 'slow');
        return;
      }
      if (left > 0) return;
      left = null;
      if (page.toll) stage.lastChild.classList.add('tolling');
      if (page.cue) act({ type: 'sound', name: page.cue, gain: page.gain ?? 1 });   // a breath of 0.25 s, then the blow: intro.css waits as long
      if (at < last()) return turn(at + 1, 'slow');                      // the silence before the pipes: on to the name
      if (page.tail) tail = page.tail;
      else end('slow');                                                    // the name melts into the corridor
    },
  };
}
