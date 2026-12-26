/**
 * The display while fingers play, in place of hud.js, which is made for a large screen: one line of text (touchline.js), one hint beside the sign
 * that it speaks of, a small glass when he is hurt, and the motor of the cable car. Everything else is told by the signs themselves (touchpad.js).
 * It has the functions of hud.js, and besides() calls both, so that index.js need not know which of them is seen.
 */
import { t } from '../i18n.js';
import { isCalm } from '../sim/hints.js';
import { hasNotebook } from '../sim/evidence.js';
import { permits } from '../sim/olivia.js';
import { captionFor } from './captions.js';
import { nameOf } from './dialogue.js';
import { h } from './dom.js';
import { currentGoal } from './facts.js';
import { createGlass } from './glass.js';
import { promptLabel } from './hud.js';
import { touchIcon } from './touchicons.js';
import { createLine } from './touchline.js';
import { LEADING } from './touchplace.js';

/** By the name of the hint in the rules (sim/hints.js): which sign it stands at, and six words at the most. */
export const SAYS = {
  walk: ['rest', 'Push to walk'], run: ['rest', 'Further: run'], take: ['use', 'Tap to take'], free: ['use', 'Tap quickly'],
  aim: ['fire', 'Tap to shoot'], fire: ['fire', 'Let go to shoot'], reload: ['fire', 'Tap to reload'],
  pockets: ['pockets', 'What you carry'], heal: ['pockets', 'Heal yourself here'],
};
const IN_A_FIGHT = ['aim', 'fire', 'free'];
const HURT = 0.5, CHANGED = 5;               // share of his health from which the glass stays; seconds it shows after a change
const AIR = 6;                               // pixels between a sign and its hint

/** What the rules want to say, as it is said to a finger: {sign, text} or null. aims: his finger is on the weapon; empty: the magazine is; held: somebody holds him. */
export function sayFor(name, { calm, aims, empty, held }) {
  if (!name || (!calm && !IN_A_FIGHT.includes(name)) || (name === 'reload' && !empty) || (held && name !== 'free')) return null;
  const [sign, text] = SAYS[name === 'fire' && !aims ? 'aim' : name === 'aim' && aims ? 'fire' : name];
  return { sign, text };
}

export const besides = (display, mine) => ({ ...display, ...Object.fromEntries(Object.keys(mine).filter((name) => typeof display[name] === 'function')
  .map((name) => [name, (...all) => { display[name](...all); mine[name](...all); }])) });

export function createTouchHud({ world, settings, active }) {
  const words = h('span'), who = h('b'), text = h('div', { class: 'finger-line', role: 'status' }, touchIcon('use'), touchIcon('pet'), who, words), shade = h('div', { class: 'finger-shade' });
  const hint = h('div', { class: 'finger-hint', role: 'status' }), drink = createGlass(), glass = h('div', { class: 'finger-glass' }, drink.el), motor = h('div', { class: 'finger-motor' }, h('b'));
  const pen = document.createElement('canvas').getContext('2d');
  let places = null, showing = 0, now = null, shown = '', said = '', strokes = false;      // strokes: the line speaks of Olivia, see hud.js

  /** Two kinds of letters are used in the line; the wider of the two counts. */
  function fits(part, name = '') {
    if (!places) return true;
    const style = getComputedStyle(text), wide = ['--sign', '--print'].map((font) => { pen.font = `${places.line.letters}px ${style.getPropertyValue(font)}`; return pen.measureText(name ? `${name}  ${part}` : part).width; });
    return Math.max(...wide) + places.line.letters * 1.6 <= places.line.width;                     // the little hand has room too
  }
  const line = createLine({ fits });

  function place(all) {
    places = all;
    const { x, bottom, letters, high, over } = all.line, { picture } = all;
    Object.assign(text.style, { left: `${x}px`, bottom: `${innerHeight - bottom}px`, fontSize: `${letters}px`, lineHeight: LEADING });
    Object.assign(shade.style, { left: `${picture.left}px`, width: `${picture.width}px`, bottom: `${innerHeight - picture.bottom}px`, height: `${picture.bottom - bottom + 2.6 * high}px`, display: over ? '' : 'none' });
    hint.style.fontSize = `${Math.round(letters * 0.87)}px`;
    hint.classList.toggle('beside', all.beside);
    put(motor, all.motor);
  }
  const put = ({ style }, { x, y, r }) => Object.assign(style, { left: `${x - r}px`, top: `${y - r}px`, width: `${2 * r}px`, height: `${2 * r}px` });

  const means = () => (now?.kind === 'prompt' && strokes ? 'pet' : 'use');
  function drawLine(next) {
    now = next;
    const key = next ? `${next.kind}|${next.who}|${next.text}` : '';
    if (key === shown) return;
    shown = key;
    text.classList.toggle('on', Boolean(next));
    shade.classList.toggle('on', Boolean(next));
    if (!next) return;
    text.dataset.kind = next.kind;
    text.dataset.means = means();
    who.textContent = next.who;
    words.textContent = next.text;
  }

  /** In a bar the words stand one under the other above or below their sign, otherwise in one line beside it. */
  function drawHint(say, taken) {
    const key = say ? `${say.sign}|${say.text}|${taken}` : '';
    if (key === said) return;
    said = key;
    hint.classList.toggle('on', Boolean(say));
    if (!say) return;
    hint.textContent = t(say.text);
    const { signs, rest, glass: slots, beside, wide } = places, at = say.sign === 'rest' ? rest : signs[say.sign], left = at.x < innerWidth / 2;
    Object.assign(hint.style, { width: beside ? '' : `${wide}px` });
    const { offsetWidth: w, offsetHeight: high } = hint, row = left ? Math.max(at.x + at.r, ...(signs.plan.y === at.y ? [slots[0].x + slots[0].r] : [])) : Math.min(at.x - at.r, ...(say.sign === 'pause' ? [] : [signs.fire, signs.reload].filter(({ y }) => y === signs.fire.y).map(({ x, r }) => x - r)));
    const spot = beside ? [left ? row + AIR + 2 : row - AIR - 2 - w, at.y - high / 2] : [at.x - w / 2, { use: signs.use.y + signs.use.r + 3, pause: at.y + at.r + AIR, fire: at.y - at.r - AIR - high }[say.sign] ?? rest.y - rest.r - AIR - high];
    const room = beside || !left || spot[1] >= taken;
    hint.classList.toggle('on', room);
    Object.assign(hint.style, { left: `${spot[0]}px`, top: `${spot[1]}px` });
  }

  function drawMotor({ finale }) {
    motor.hidden = !finale;
    if (!finale) return;
    const { powerSeconds, boardSeconds } = world.finale, ready = finale.phase === 'board';
    motor.style.setProperty('--power', ready ? 1 : Math.min(1, finale.t / powerSeconds));
    motor.classList.toggle('ready', ready);
    motor.firstChild.textContent = ready ? String(Math.max(0, Math.ceil(boardSeconds - finale.t))) : '';
  }

  return {
    els: [shade, text, hint, glass, motor], place,
    message: (words_) => line.message(words_),
    subtitle: (event) => line.subtitle(event, nameOf(world, event.who)),
    find: (type, count) => line.find(`${world.items[type].name}${count > 1 ? ` \u00d7${count}` : ''}`),
    goal: (state) => line.goal(currentGoal(world, state).text),
    caption(name, gain) { const found = settings.captions && captionFor(name, gain); if (found) line.sound(found.text); },
    showHealth() { showing = CHANGED; },
    clear() { line.clear(); showing = 0; },
    /** What a finger may tap instead of the hand, or of the paw: the line, while it names what is within reach. */
    promptBox: () => (now?.kind === 'prompt' ? text.getBoundingClientRect() : null), means,
    /** Returns the sign that the hint speaks of. aims, empty: see sayFor(); teaching: the three words round the crosshair are up. */
    draw(state, dt, { aims, empty, teaching }) {
      if (!active() || !places) return null;
      const { player, prompt } = state, calm = isCalm({ world, state }), playing = state.mode === 'play', level = player.hp / world.player.hp;
      strokes = !prompt && !player.heldBy && permits({ state });
      const next = line.tick(playing ? dt : 0, { held: player.heldBy ? t('Pull free, tap again and again') : '', prompt: !playing ? '' : prompt ? t(promptLabel(world, state, prompt)) : strokes ? t('Stroke her (hold)') : '', fight: !calm });
      drawLine(playing && (!teaching || player.heldBy) ? next : null);
      showing -= dt;
      const seen = showing > 0 || level <= HURT, slot = places.glass[Number(hasNotebook(state))];
      put(glass, slot);
      glass.classList.toggle('on', seen);
      drink.set(player.hp, world.player.hp);
      const say = playing && settings.hints ? sayFor(state.hints?.now, { calm, aims, empty, held: player.heldBy }) : null, alone = !places.beside || (!now && !teaching);
      drawHint(alone ? say : null, (seen ? slot : hasNotebook(state) ? places.signs.notebook : places.signs.plan).y + slot.r);
      drawMotor(state);
      return alone && say ? say.sign : null;
    },
  };
}
