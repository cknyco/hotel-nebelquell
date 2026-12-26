/**
 * The signs for fingers over the running game: enamel in a brass rim, only there while fingers play.
 * touch.js knows what the gestures mean, touchplace.js where everything stands, touchhud.js speaks. This draws the signs, tells them what a finger
 * touches, and lets a sign fade while Jhon is behind it: it still works then, as does a tap on the line that names what is within reach.
 */
import { shelf } from '../save.js';
import { canReload } from '../sim/inventory.js';
import { hasNotebook } from '../sim/evidence.js';
import { distance } from '../sim/geometry.js';
import { permits } from '../sim/olivia.js';
import { createBehind } from './behind.js';
import { h } from './dom.js';
import { equipped } from './facts.js';
import { createTouchHud } from './touchhud.js';
import { touchIcon } from './touchicons.js';
import { placeControls, touchedAt } from './touchplace.js';

const NAMES = { use: 'Look or take', fire: 'Aim and fire', reload: 'Reload', pet: 'Stroke Olivia', pause: 'Pause', pockets: 'Pockets', plan: 'Floor plan', notebook: 'Notebook' };
const LARGE = ['use', 'fire'];
const NEAR = 6, ASLEEP = ['dormant', 'idle', 'dead'];      // metres; nobody loads a weapon that still shoots while somebody comes for him
const KNOB = 0.5;                    // how far the knob of the stick goes with the thumb
const LESSONS = 2, HOLDS = 0.3, KEY = 'nebelquell.fingers';     // so often the three words stand round the weapon when a finger stays on it for so many seconds, on this telephone; afterwards three marks
const SHOT = 'nebelquell.shot';      // he has fired once on this telephone: the weapon need not call him any more

/** Is somebody near who is after him? */
const threatened = ({ player, enemies, room, stalker }) => Boolean(player.heldBy) || player.aim !== null || (stalker.phase !== 'absent' && stalker.room === room)
  || enemies.some((foe) => foe.room === room && !ASLEEP.includes(foe.state) && distance(foe.pos, player.pos) < NEAR);

/** ctx: see index.js. fingers: see touch.js. playing(): the game itself is on the screen. active(): fingers are what he plays with. */
export function createTouchpad({ world, settings, fingers, playing, active }) {
  const count = h('b', { class: 'finger-count' }), again = h('i', { class: 'finger-again' }, touchIcon('reload')), marks = ['high', 'away', 'low'].map((way) => h('i', { class: 'finger-mark', 'data-way': way }));
  const words = h('div', { class: 'finger-words', 'aria-hidden': 'true' }, ['high', 'away', 'low'].map((way) => h('span', { 'data-way': way }, { high: 'Head', away: 'Lower', low: 'Legs' }[way])));
  const keys = Object.fromEntries(Object.entries(NAMES).map(([name, label]) => [name, h('div', { class: `finger-key${LARGE.includes(name) ? '' : ' small'}`, 'data-name': name, role: 'button', 'aria-label': label },
    touchIcon(name), name === 'fire' && [touchIcon('knife'), count, again, marks])]));
  const knob = h('i'), stick = h('div', { class: 'finger-stick', 'aria-hidden': 'true' }, knob), hud = createTouchHud({ world, settings, active });
  const el = h('div', { class: 'fingers', hidden: true }, hud.els, stick, Object.values(keys), words);
  const behind = createBehind(world);
  let places = null, shown = [], empty = false, size = 0;
  let lessons = Number(shelf().getItem(KEY) ?? 0), held = 0, slid = null, fired = Boolean(shelf().getItem(SHOT));
  const keep = (key, value) => { try { shelf().setItem(key, value); } catch { /* a browser that keeps nothing: he is told again the next time */ } };

  function place() {
    const taken = getComputedStyle(el), safe = Object.fromEntries(['top', 'right', 'bottom', 'left'].map((side) => [side, parseFloat(taken.getPropertyValue(`padding-${side}`)) || 0]));
    size = settings.textSize;
    places = placeControls(innerWidth, innerHeight, safe, size);
    for (const [name, key] of Object.entries(keys)) {
      put(key, places.signs[name]);
      key.classList.toggle('over', places.signs[name].over);
    }
    put(words, places.signs.fire);
    hud.place(places);
    /* Where the picture is, for the conversations, see touch.css. */
    const { picture } = places, { style } = document.documentElement;
    for (const [name, value] of Object.entries({ left: picture.left, width: picture.width, below: innerHeight - picture.bottom, free: innerHeight - picture.bottom - safe.bottom, home: safe.bottom })) style.setProperty(`--picture-${name}`, `${value}px`);
    document.documentElement.toggleAttribute('data-below', !places.line.over);
  }
  const put = ({ style }, { x, y, r }) => Object.assign(style, { left: `${x - r}px`, top: `${y - r}px`, width: `${2 * r}px`, height: `${2 * r}px` });

  function drawStick(state) {
    const { thumb } = fingers, { rest } = places;
    put(stick, thumb ? { x: thumb.x0, y: thumb.y0, r: rest.r } : rest);
    knob.style.transform = thumb ? `translate(${(thumb.x - thumb.x0) * KNOB}px, ${(thumb.y - thumb.y0) * KNOB}px)` : '';
    stick.classList.toggle('held', Boolean(thumb));
    stick.classList.toggle('run', Boolean(thumb?.run));
    stick.classList.toggle('aside', behind(stick, state));
  }

  /** A tap fires, and that is all he has to know. The first two times that he holds the weapon longer, words say what sliding does. */
  function teaching(trigger, aims, dt) {
    if (held && !aims && slid !== 'away' && !fired) keep(SHOT, Number(fired = true));
    const before = held;
    held = aims ? held + dt : 0;
    slid = trigger?.slide ?? null;
    if (before < HOLDS && held >= HOLDS) keep(KEY, ++lessons);
    return held >= HOLDS && lessons <= LESSONS;
  }

  return {
    el, place, hud,
    /** What a finger touches. The first touch after keys or a controller only brings the signs back. An empty weapon is loaded, not aimed. */
    zoneAt(x, y) {
      const zone = !el.hidden && playing() ? touchedAt(x, y, places.signs, shown, innerWidth, hud.promptBox(), hud.means()) : null;
      return zone === 'fire' && empty ? 'reload' : zone;
    },
    /** Once per frame while the game is on the screen. */
    sync(state, dt) {
      el.hidden = !active();
      if (el.hidden) return;
      if (!places || size !== settings.textSize) place();
      const { player } = state, slot = equipped(state), weapon = slot && world.items[slot.type].weapon, { pressed, trigger } = fingers, aims = Boolean(trigger) && !player.heldBy;
      const loads = Boolean(weapon?.ammo) && canReload({ world, state }, slot);
      empty = loads && slot.loaded === 0;
      const near = permits({ state }) || state.olivia?.stroked > 0;          // the paw comes in the place of the sign for loading, and goes with her
      const there = { use: true, fire: Boolean(slot), reload: loads && !empty && !near && !threatened(state) && !(state.finale && places.signs.reload.over), pet: near, pause: true, pockets: true, plan: true, notebook: hasNotebook(state) };
      shown = Object.keys(keys).filter((name) => there[name]);
      const learns = teaching(trigger, aims, dt), called = hud.draw(state, dt, { aims, empty, teaching: learns });
      for (const [name, key] of Object.entries(keys)) {
        key.hidden = !there[name];
        if (key.hidden) continue;
        key.classList.toggle('pressed', pressed.includes(name));
        key.classList.toggle('called', called === name);
        key.classList.toggle('aside', behind(key, state));
      }
      keys.use.classList.toggle('lit', Boolean(state.prompt || player.heldBy));
      keys.use.classList.toggle('held', Boolean(player.heldBy));
      keys.use.classList.toggle('away', learns);      // the lowest word stands there now
      keys.fire.classList.toggle('empty', empty);
      keys.fire.classList.toggle('aims', aims);
      keys.fire.classList.toggle('blade', !weapon?.ammo);
      keys.fire.classList.toggle('urges', !fired && !aims && !empty && Boolean(weapon?.ammo) && !player.heldBy && threatened(state));
      const rounds = weapon?.ammo && !empty ? String(slot.loaded) : '';
      if (count.textContent !== rounds) count.textContent = rounds;
      words.classList.toggle('on', learns && !keys.fire.classList.contains('aside'));
      if (trigger) keys.fire.dataset.now = words.dataset.now = trigger.slide ?? '';
      drawStick(state);
    },
  };
}

/** Sends the fingers on the window to touch.js. While the game is on the screen nothing else happens to them: no zoom, no scrolling, no click. */
export function listenToFingers(fingers, playing) {
  const from = (act) => (e) => { if (e.pointerType !== 'mouse') act(e); };
  const button = ({ target }) => target.closest?.('button');         // the sign that turns their song off is a button like any other
  addEventListener('pointerdown', from((e) => { if (playing() && !button(e)) fingers.down(e.pointerId, e.clientX, e.clientY); }), { capture: true });
  addEventListener('pointermove', from((e) => fingers.move(e.pointerId, e.clientX, e.clientY)), { capture: true });
  addEventListener('pointerup', from((e) => fingers.up(e.pointerId)), { capture: true });
  addEventListener('pointercancel', from((e) => fingers.cancel(e.pointerId)), { capture: true });
  addEventListener('touchstart', (e) => { if (playing() && e.cancelable && !button(e)) e.preventDefault(); }, { capture: true, passive: false });
  for (const type of ['touchend', 'touchcancel']) addEventListener(type, (e) => { if (!e.touches.length) setTimeout(() => fingers.left()); }, { capture: true });
  addEventListener('blur', () => fingers.clear());
}
