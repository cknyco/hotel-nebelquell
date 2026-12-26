/**
 * The accusation at the Midnight Clock. He comes in, it grows quiet, and the light draws in on the clock; then one brass ring after the other, as
 * large as the picture: who, with what, where. When all three show a name we step back and see the clock whole. He says it aloud, name by name, while
 * the hand goes to midnight; a silence; and the clock answers (verdict.js). The sketchbook comes up over all this with LB or N.
 * One button always does the next thing, and says what: it takes over the name that is left in the notebook, goes on, or says it aloud.
 */
import { t } from '../i18n.js';
import { dial, far, near } from './ballroom.js';
import { columnsOf } from './casefile.js';
import { createCamera, PLACES } from './clockcamera.js';
import { createRing } from './clockrings.js';
import { h, redraw, svg } from './dom.js';
import { casePicture } from './pages.js';
import { caseRow, hasRead } from './notebook.js';
import { createVerdict } from './verdict.js';

const ASKS = { who: 'Who was it?', tool: 'With what?', place: 'Where?' };
const WHOLE = 3;                                    // the place after the three rings
const HAND = { quarter: -90, hour: -7.5 };          // degrees of the hands at a quarter to twelve
/** What happens while he says it: seconds, and which of the names. Then the silence, and the clock. */
const SAID = [1.3, 2.7, 4.1], SILENCE = 5.3, STRIKE = 7.1;
const PLATE = 13, FURTHEST = 2.4, MEANT = 0.15;     // how far a finger pulls for one plate, in rem; so many plates at the most; and less than this is a tap

export function createAccuse({ world, settings, act, cmd, close, done, open, sound, hint }) {
  const { columns } = world.case;
  const calm = () => settings.reducedEffects || matchMedia('(prefers-reduced-motion: reduce)').matches;
  const face = svg('0 0 400 400', dial(), 'clock-dial'), room = svg('0 0 1600 1000', far(), 'clock-room far'), crowd = svg('0 0 1600 1000', '', 'clock-room near');
  const hush = h('div', { class: 'clock-hush' }), stage = h('div', { class: 'clock-stage' });
  const rings = columns.map((column, i) => createRing(column, { calm, pick: (k) => choose(i, k), notch: () => sound('ring_turn') }));
  const lamps = h('div', { class: 'clock-lamps', 'aria-hidden': 'true' }, columns.map(() => h('i')));
  const asks = h('h2'), hand = h('kbd', { 'data-control': 'choose' }), name = h('p', { class: 'asked-name', 'aria-live': 'polite' }), more = h('span');
  const side = (step, label) => h('button', { class: `ring-turn ${step < 0 ? 'before' : 'after'}`, type: 'button', tabIndex: -1, 'aria-label': label, onclick: () => turn(step) });
  const asked = h('div', { class: 'clock-asked' }, h('header', {}, asks, lamps), side(-1, 'back'), side(1, 'on'), h('div', {}, name, h('p', { class: 'asked-more' }, hand, more)));
  const names = h('div', { class: 'clock-names' }, columns.map(() => h('p')));
  const keys = h('footer', { class: 'clock-keys' }), page = h('div', { class: 'nb-page nb-case' });
  const book = h('div', { class: 'clock-book', 'aria-label': 'Notebook', role: 'group', hidden: true }, h('div', { class: 'nb-book' }, h('div', { class: 'nb-under' }), page, h('div', { class: 'nb-wire' })));
  stage.append(room, face, ...rings.map(({ el }) => el), crowd, hush);
  const el = h('section', { class: 'screen accuse', 'aria-label': 'The Midnight Clock' }, stage, asked, names, keys, book);
  el.addEventListener('click', () => {
    if (el.dataset.scene === 'enter') { arrive(); camera.hurry(); }
    else if (hint.touch?.() && (judged || saying !== null)) hurry();
  });
  const camera = createCamera({ stage, far: room, near: crowd, hush, dial: face, rings: rings.map((ring) => ring.el) }, calm);
  let state = null, now = [], drawn = '', seen = false;
  let place = 0;                                    // 0 to 2: before a ring; WHOLE
  let judged = false;                               // the clock has the word
  let time = null, saying = null;                   // seconds since he came in, until he stands before the first ring; and since he began to say it
  const verdict = createVerdict({ world, el, stage, crowd, camera, rings, names, calm, sound, act, point, spell, label, done: () => { judged = false; el.dataset.scene = ''; done(); } });

  const at = (i) => now[i].options.findIndex(({ id }) => id === state.case.rings[columns[i].id]);
  /** The name that is left in the notebook, unless the ring shows it already. */
  const offered = (i) => (now[i]?.clear && !now[i].lit && now[i].clear.id !== state.case.rings[columns[i].id] ? now[i].clear : null);
  const opened = () => !book.hidden;
  let finger = null;                                // on a ring: {id, ring, x: where it came down, by: plates it has pulled the ring}

  /** The music steps back while he stands here; 0: not a sound. */
  const music = (loud) => {
    const { ambience } = world.rooms[state.room];
    if (loud === 1) for (const one of [state.music, ambience]) act({ type: 'sound', name: one });
    else act({ type: 'score', music: loud ? state.music : null, ambience: loud ? ambience : null });
  };
  function point(minutes, soon = false) {
    face.classList.toggle('soon', soon);
    face.querySelector('.big').style.transform = `rotate(${HAND.quarter + minutes * 6}deg)`;
    face.querySelector('.small').style.transform = `rotate(${HAND.hour + minutes / 2}deg)`;
  }

  // ---- what is asked, and what the buttons do

  function choose(i, k) {
    if (i !== place || el.dataset.scene !== 'ring') return;
    const from = at(i);
    if (k === from) return press();
    set(i, k);
  }
  function set(i, k) {
    if (now[i].lit) { rings[i].rock(); return sound('ui_error'); }
    cmd({ cmd: 'turn', column: columns[i].id, option: now[i].options[k].id });
  }
  function turn(step) {
    const { options } = now[place], from = at(place);
    set(place, from < 0 ? (step > 0 ? 0 : options.length - 1) : (from + step + options.length) % options.length);
  }
  /** A finger takes hold of the ring and pulls it round; where it lets go, the nearest plate falls into its notch. */
  stage.addEventListener('pointerdown', ({ pointerType, pointerId, clientX }) => {
    if (pointerType !== 'mouse' && !finger && el.dataset.scene === 'ring' && !opened() && !now[place].lit) finger = { id: pointerId, ring: place, x: clientX, by: 0 };
  });
  stage.addEventListener('pointermove', ({ pointerId, clientX }) => {
    if (finger?.id !== pointerId) return;
    const by = (finger.x - clientX) / PLATE / parseFloat(getComputedStyle(document.documentElement).fontSize);
    finger.by = Math.max(-FURTHEST, Math.min(FURTHEST, by));
    rings[finger.ring].pull(finger.by);
  });
  for (const type of ['pointerup', 'pointercancel']) stage.addEventListener(type, ({ pointerId }) => {
    if (finger?.id !== pointerId) return;
    const { ring, by } = finger, count = now[ring].options.length, from = at(ring), steps = Math.round(by) || Math.sign(by);
    finger = null;
    rings[ring].pull(null);
    if (type === 'pointerup' && ring === place && el.dataset.scene === 'ring' && Math.abs(by) > MEANT) set(ring, from < 0 ? (steps > 0 ? steps - 1 : count + steps) : (from + steps + count) % count);
  });
  /** The one button. At a ring: the name out of the notebook, the first name if it shows none, or on to the next ring that is not settled, and at last to
   *  the whole clock. */
  function press() {
    if (place === WHOLE) return speak();
    if (offered(place)) return take(place);
    if (at(place) < 0) return turn(1);
    const next = [0, 1, 2].find((k) => k > place && !now[k].lit) ?? [0, 1, 2].find((k) => at(k) < 0);
    stand(next ?? WHOLE);
  }
  const take = (i) => { sound('notebook_glow'); cmd({ cmd: 'turn', column: columns[i].id, option: offered(i).id }); };

  function stand(to, seconds = 1.05) {
    if (to < WHOLE || columns.every((_, i) => at(i) >= 0)) place = to;
    el.dataset.scene = place === WHOLE ? 'whole' : 'ring';
    camera.go(place === WHOLE ? PLACES.whole : PLACES.ring(place), seconds);
    el.style.setProperty('--wait', `${calm() ? 0 : (seconds * 0.7).toFixed(2)}s`);
    sound('ui_move');
    write();
  }

  /** The mark goes back to the one button after every click, so that the next press of A goes on and does not repeat the click. */
  const mark = () => (keys.querySelector('.main') ?? keys.querySelector('[data-key="notebook"]'))?.focus({ preventScroll: true });
  function key(action, text, does, main = false) {
    return h('button', { class: `clock-key${main ? ' main' : ''}`, type: 'button', 'data-key': action, onclick: () => { mark(); does(); } }, h('kbd', { 'data-control': action }), h('span', {}, text));
  }
  /** The names of the keys, or of the buttons once a controller is in use. */
  function label() {
    for (const kbd of el.querySelectorAll('kbd')) {
      const text = kbd.dataset.control === 'choose' ? '◀ ▶' : t(hint(kbd.dataset.control));
      if (kbd.textContent !== text) kbd.textContent = text;
    }
  }
  function spell(p, option, lit) {
    p.replaceChildren(casePicture(option), h('b', {}, option.name));
    p.classList.toggle('lit', lit);
  }

  /** Everything in words, for the place where he stands. */
  function write() {
    const ring = place < WHOLE ? now[place] : null, option = ring && at(place) >= 0 ? ring.options[at(place)] : null, left = opened() ? offered(place) : null;
    if (ring) {
      asks.textContent = t(ASKS[ring.id]);
      name.textContent = option?.name ?? '';
      name.className = `asked-name${option?.struck ? ' out' : ''}${ring.lit ? ' lit' : ''}`;
      more.className = option?.struck ? 'out' : '';
      hand.hidden = Boolean(option);
      more.textContent = ring.lit ? t('That was right. It stays lit.') : option?.why ? t('The notebook says: {why}', { why: option.why }) : option ? option.role ?? '' : t('Turn the ring.');
    } else {
      asks.textContent = t('Is that how it was?');
      [...names.children].forEach((p, i) => spell(p, now[i].options[at(i)], now[i].lit));
    }
    [...lamps.children].forEach((lamp, i) => { lamp.className = `${i === place ? 'here' : ''}${now[i].lit ? ' lit' : at(i) >= 0 ? ' set' : ''}`; });
    const main = opened() ? left && ['Take over: {name}', () => press()]
      : !ring ? ['Say it aloud', () => press()] : offered(place) ? ['Take over: {name}', () => press()] : option ? ['Go on', () => press()] : ['Turn the ring', () => turn(1)];
    const words = main && t(main[0], { name: (left ?? offered(place))?.name });
    redraw(keys, h('div', {}, opened() ? null : key('back', ring ? 'Step back' : 'Turn the rings again', () => back())), main ? key('ok', words, main[1], true) : h('span'),
      h('div', {}, key('notebook', opened() ? 'Close the notebook' : 'Notebook', () => leaf())));
    label();
    if (!keys.contains(document.activeElement)) mark();
    if (opened()) spread();
  }

  /** The page of the sketchbook that he knows: six names under each question. The question of this ring stands out. */
  function spread() {
    page.replaceChildren(h('div', { class: 'sk-columns' }, now.map((column, i) => h('section', { class: place < WHOLE && i !== place ? 'aside' : '' }, h('h3', {}, column.title),
      column.options.map((one) => caseRow(column, one, { read: hasRead(state), glow: column.clear === one }))))))
  ;
  }
  function leaf(show = book.hidden) {
    if (show === opened()) return;
    book.hidden = !show;
    sound(show ? 'notebook_open' : 'ui_back');
    write();
    mark();
  }

  // ---- saying it

  function speak() {
    leaf(false);
    saying = 0;
    el.dataset.scene = 'speak';
    [...names.children].forEach((p, i) => { spell(p, now[i].options[at(i)], false); p.classList.remove('said'); });
    keys.replaceChildren();
    camera.go(PLACES.dial, 1.5);
    music(0);
  }
  function say(dt) {
    const before = saying;
    saying += dt;
    const passes = (second) => before < second && saying >= second;
    SAID.forEach((second, i) => {
      if (!passes(second)) return;
      names.children[i].classList.add('said');
      point(5 * (i + 1));
      sound('barometer_turn');
    });
    if (passes(SILENCE)) { el.dataset.scene = 'silence'; camera.go(PLACES.alone, 1.6); }
    if (passes(STRIKE)) strike();
  }
  /** Whoever cannot wait while he says it, or while the clock answers. */
  function hurry() {
    if (judged) verdict.press();
    else if (saying > 0.4) strike();
  }
  function strike() {
    saying = null;
    point(15, true);
    cmd({ cmd: 'accuse' });
  }

  function back() {
    if (saying !== null) {
      if (saying > SILENCE) return;
      saying = null;
      point(0);
      music(0.55);
      return stand(WHOLE, 0.8);
    }
    if (opened()) return leaf(false);
    if (place === WHOLE) return stand([0, 1, 2].find((i) => !now[i].lit) ?? 0);
    music(1);
    el.dataset.scene = '';
    close();
  }

  function draw() {
    drawn = JSON.stringify(state.case);
    now = columnsOf(world, state);
    rings.forEach((ring, i) => ring.show(at(i), now[i].lit));
    if (['ring', 'whole'].includes(el.dataset.scene)) write();
  }
  /** Before the first ring that is not settled, or before the whole clock if only the saying is missing. */
  const first = () => [0, 1, 2].find((i) => !now[i].lit) ?? 0;
  function arrive() {
    time = null;
    stand(first(), seen ? 1.5 : 2.6);
    seen = true;
  }

  return {
    el,
    open(given, as) {
      if (as === 'verdict') return;
      state = given;
      judged = false;
      verdict.clear();
      book.hidden = true;
      saying = null;
      place = 0;
      crowd.innerHTML = near(columns[0].options, state.companion?.state === 'follow');
      draw();
      rings.forEach((ring) => ring.set());
      point(0, true);
      camera.go(PLACES.door, 0);
      time = seen ? 1.4 : 0;
      el.dataset.scene = 'enter';
      keys.replaceChildren();
      el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: calm() ? 400 : 900 });
      if (seen || calm()) arrive(); else camera.go(PLACES.room, 3.1);
      music(0.55);
    },
    /** The rules have answered: {right: columns}. The screen stays up over the game until the clock has had its say. */
    tell({ right }) {
      judged = true;
      music(1);
      el.dataset.scene = 'verdict';
      keys.replaceChildren();
      verdict.start({ right, before: now.filter(({ lit }) => lit).map(({ id }) => id), chosen: now.map((column, i) => column.options[at(i)]) });
    },
    sync(given) {
      state = given;
      if (!judged && JSON.stringify(state.case) !== drawn) draw();
    },
    poll(dt) {
      label();
      camera.run(dt);
      rings.forEach((ring) => ring.run(dt));
      if (time !== null && (time += dt) > 3.2) arrive();
      if (saying !== null) say(dt);
      verdict.run(dt);
    },
    on(action) {
      const scene = el.dataset.scene;
      if (judged) { if (action === 'ok') hurry(); return true; }
      if (scene === 'enter') { if (action === 'back') return false; arrive(); camera.hurry(); return true; }
      if (saying !== null) { if (action === 'back') back(); else if (action === 'ok') hurry(); return true; }
      if (action === 'notebook' || action === 'tab') leaf();
      else if (action === 'help') { if (!opened()) open('help'); } else if (action === 'ok') { if (document.activeElement?.classList.contains('clock-key') && !document.activeElement.classList.contains('main')) document.activeElement.click(); else press(); }
      else if (opened()) return action !== 'back';
      else if (action === 'left' || action === 'right') { if (place < WHOLE) turn(action === 'left' ? -1 : 1); }
      else if (action === 'down') { if (place < WHOLE && (place < 2 || columns.every((_, i) => at(i) >= 0))) stand(place + 1); }
      else if (action === 'up') { if (place > 0) stand(place - 1); }
      else return false;
      return true;
    },
    back,
  };
}
