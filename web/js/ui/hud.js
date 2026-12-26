/** Everything shown while the night runs: prompts, messages, subtitles, captions, health, ammunition, the motor gauge. */
import { captionFor } from './captions.js';
import { nameOf } from './dialogue.js';
import { t } from '../i18n.js';
import { thingsIn } from '../sim/building.js';
import { permits } from '../sim/olivia.js';
import { DOOR_SECONDS } from '../sim/types.js';
import { createBehind } from './behind.js';
import { h } from './dom.js';
import { carried, currentGoal, doorTarget, equipped } from './facts.js';
import { gauge } from './gauge.js';
import { createGlass } from './glass.js';
import { createHints } from './hints.js';
import { itemIcon } from './icons.js';
import { portrait } from './portrait.js';

const MESSAGE_SECONDS = 4.5;
const GLASS_SECONDS = 5;

/** A line that shows for some seconds. show() replaces the content, tick() counts down. */
function passing(className, props = {}) {
  const el = h('div', { class: `${className} passing`, ...props });
  let left = 0;
  return {
    el,
    show(seconds, ...content) { left = seconds; el.replaceChildren(...content.filter(Boolean)); },
    tick(dt) { left -= dt; el.classList.toggle('on', left > 0); },
    clear() { left = 0; },
  };
}

export function createHud(ctx) {
  const { world, settings, hint } = ctx;
  const glass = createGlass();
  const health = h('div', { class: 'hud-health passing' }, glass.el);
  const ammo = h('div', { class: 'hud-ammo', role: 'status' });
  const message = passing('hud-message', { role: 'status' });
  const subtitle = passing('hud-subtitle', { role: 'status' });
  const goal = passing('hud-goal', { role: 'status' });
  const behind = createBehind(world);
  const finds = h('div', { class: 'hud-finds', role: 'status' });
  const captions = h('div', { class: 'hud-captions' });
  const prompt = h('div', { class: 'hud-prompt' });
  const power = gauge({ marks: [{ deg: -120, text: '0' }, { deg: 0, text: '50' }, { deg: 120, text: '100' }], from: -120, to: 120, ticks: 20, caption: 'MOTOR' });
  const powerText = h('span');
  const motor = h('div', { class: 'hud-motor', role: 'timer' }, power.el, powerText);
  const lime = h('div', { class: 'lime-edge' });
  const plateName = h('span');
  const veil = h('div', { class: 'door-veil' }, h('div', { class: 'door-plate' }, plateName));
  const left = h('div', { class: 'hud-left' }, goal.el, captions);
  const foot = h('div', { class: 'hud-foot' }, message.el, subtitle.el, prompt);
  const el = h('div', { class: 'hud' }, lime, left, h('div', { class: 'hud-right' }, motor, finds), health, ammo, foot, veil);
  const drawHint = createHints({ settings, hint, behind, places: [foot, left] });
  const timed = new Map();       // caption or find -> seconds left
  let promptKey = '';
  let ammoKey = '';
  let showing = 0;               // seconds the health glass stays up

  function keep(node, seconds, holder) {
    holder.append(node);
    timed.set(node, seconds);
  }

  function caption(name, gain) {
    const found = settings.captions && captionFor(name, gain);
    if (!found) return;
    [...captions.children].filter((c) => c.dataset.name === found.group).forEach((c) => { timed.delete(c); c.remove(); });
    keep(h('div', { class: `caption near${found.near}`, 'data-name': found.group },
      h('span', { class: 'waves' }, h('i'), h('i'), h('i')), found.text), 3.2, captions);
    if (captions.children.length > 4) captions.firstChild.remove();
  }

  function find(type, count) {
    const def = world.items[type];
    keep(h('div', { class: 'find' }, h('span', { class: 'find-picture' }, itemIcon(type)),
      h('span', {}, h('b', {}, `${def.name}${count > 1 ? ` \u00d7${count}` : ''}`), def.kind === 'ammo' ? null : h('small', {}, def.text))),
    def.kind === 'ammo' ? 3.5 : 6, finds);
  }

  function drawPrompt(state) {
    const now = state.prompt;
    const { heldBy } = state.player;
    const strokes = !heldBy && !now && state.mode === 'play' && permits({ state });
    const label = heldBy ? 'Pull free, press again and again' : strokes ? 'Stroke her (hold)' : now && promptLabel(world, state, now);
    const key = `${label}/${hint('use')}`;
    if (key === promptKey) return;
    promptKey = key;
    prompt.classList.toggle('held', Boolean(heldBy));
    prompt.replaceChildren(...(label ? [h('kbd', {}, hint(strokes ? 'pet' : 'use')), h('span', {}, label)] : []));
  }

  function drawAmmo(state) {
    const slot = state.player.aim === null ? null : equipped(state);
    const def = slot && world.items[slot.type];
    const key = slot ? `${slot.type}/${slot.loaded}/${def.weapon.ammo && carried(state, def.weapon.ammo)}` : '';
    ammo.classList.toggle('on', Boolean(slot));
    if (!slot || key === ammoKey) return;
    ammoKey = key;
    if (!def.weapon.ammo) return ammo.replaceChildren(h('span', { class: 'ammo-name' }, def.name));
    const more = carried(state, def.weapon.ammo);
    ammo.classList.toggle('none', slot.loaded === 0);
    ammo.replaceChildren(h('span', { class: 'ammo-name' }, def.name),
      h('span', { class: 'ammo-rounds', 'aria-hidden': 'true' }, Array.from({ length: def.weapon.mag }, (_, i) => h('i', { class: i < slot.loaded ? 'full' : '' }))),
      h('span', { class: 'ammo-count' }, h('b', {}, String(slot.loaded)), h('small', {}, more ? t('{count} more', { count: more }) : 'no more')));
  }

  /** The goal fades and waits while Jhon is behind it. */
  function drawGoal(state, dt) {
    const { classList } = goal.el;
    goal.tick(classList.contains('aside') ? 0 : dt);
    if (classList.contains('on')) classList.toggle('aside', behind(goal.el, state));
  }

  function drawMotor(state) {
    motor.hidden = !state.finale;
    if (!state.finale) return;
    const { phase, t: time } = state.finale;
    const { powerSeconds, boardSeconds } = world.finale;
    power.turn(-120 + 240 * (phase === 'power' ? Math.min(1, time / powerSeconds) : 1));
    motor.classList.toggle('ready', phase === 'board');
    powerText.textContent = phase === 'power' ? t('Hold out') : t('Leaves in {seconds}', { seconds: Math.max(0, Math.ceil(boardSeconds - time)) });
  }

  function drawDoor(state) {
    const t = state.mode === 'door' && state.transition ? state.transition.t : null;
    veil.classList.toggle('on', t !== null);
    if (t === null) return;
    plateName.textContent = world.rooms[doorTarget(world, state.transition.door)].name;
    veil.style.opacity = Math.min(1, 1.5 * (1 - Math.abs((2 * t) / DOOR_SECONDS - 1)));
  }

  return {
    el,
    message(text) { if (text) message.show(MESSAGE_SECONDS, text); },
    subtitle({ who, portrait: face, text, seconds }) {
      subtitle.show(seconds, face && portrait(face), h('p', {}, who && h('b', {}, nameOf(world, who)), text));
    },
    caption,
    find,
    showHealth() { showing = GLASS_SECONDS; },
    goal(state) {
      const { clock, text } = currentGoal(world, state);
      goal.show(7, h('span', { class: 'clock' }, clock), h('p', {}, text));
      goal.el.classList.add('aside');     // until drawGoal() has looked where he is
    },
    clear() {
      [message, subtitle, goal].forEach((line) => line.clear());
      timed.forEach((_, node) => node.remove());
      timed.clear();
    },
    sync(state, dt) {
      [message, subtitle].forEach((line) => line.tick(dt));
      for (const [node, left] of timed) {
        timed.set(node, left - dt);
        if (left - dt < 0.4) node.classList.add('gone-soon');
        if (left - dt <= 0) { node.remove(); timed.delete(node); }
      }
      const { hp, aim } = state.player;
      const level = hp / world.player.hp;
      showing = Math.max(aim !== null || level < 0.3 ? 1 : 0, showing - dt);
      health.classList.toggle('on', showing > 0);
      glass.set(hp, world.player.hp);
      lime.style.opacity = Math.max(0, (0.55 - level) * 1.5);
      drawGoal(state, dt);
      drawPrompt(state);
      drawHint(state);
      drawAmmo(state);
      drawMotor(state);
      drawDoor(state);
    },
  };
}

/** What the prompt says at a door, a thing or something to use. */
export function promptLabel(world, state, { kind, id }) {
  const room = world.rooms[state.room];
  if (kind === 'slip') return world.case.slip.label;
  if (kind === 'interact') return room.interact.find((i) => i.id === id).label;
  if (kind === 'item') return t('Take: {item}', { item: world.items[thingsIn(world, state, state.room).find((i) => i.id === id).type].name });
  const door = room.doors.find((d) => d.id === id);
  return door.to ? world.rooms[door.to].name : 'Front doors';
}
