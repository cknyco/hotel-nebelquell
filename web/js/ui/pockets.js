/** The pockets: eight hooks, a card for the chosen item with everything that can be done with it, health and keys. */
import { helps } from '../sim/brewing.js';
import { t } from '../i18n.js';
import { h, redraw } from './dom.js';
import { carried } from './facts.js';
import { createGlass } from './glass.js';
import { itemIcon } from './icons.js';
import { teaFacts, tinText } from './stove.js';
import { tag } from './tags.js';

export function createPockets({ world, cmd, sound }) {
  let state = null;
  let chosen = { slot: 0 };        // {slot} or {key: item type}
  let task = null;                 // 'combine' | 'move' while a second pocket is being picked
  let dropping = false;
  let remark = '';
  const glass = createGlass();
  const rail = h('div', { class: 'rail', role: 'group', 'aria-label': 'Pockets' });
  const card = h('div', { class: 'paper card' });
  const ring = h('div', { class: 'key-ring', role: 'group', 'aria-label': 'Keys and finds' });
  const el = h('div', { class: 'pockets' }, rail, h('div', { class: 'pockets-low' }, h('div', { class: 'health' }, glass.el), card, ring));

  const slotNow = () => (chosen.key ? { type: chosen.key, count: 1 } : state.inventory[chosen.slot]);

  function choose(next) {
    if (task) return;
    chosen = next;
    dropping = false;
    remark = '';
    drawCard();
  }

  function press(slot) {
    if (task) return finish(slot);
    choose({ slot });
    (card.querySelector('button:not(:disabled)') ?? rail.children[slot]).focus();
  }

  /** Second half of "combine" and "move". */
  function finish(to) {
    const from = chosen.slot;
    const [a, b] = [state.inventory[from], state.inventory[to]];
    const job = task;
    task = null;
    remark = '';
    if (job === 'move') cmd({ cmd: 'move', from, to });
    else if (from !== to && b) {
      const loads = (gun, ammo) => world.items[gun.type].weapon?.ammo === ammo.type;
      if (loads(a, b)) cmd({ cmd: 'reload', slot: from });
      else if (loads(b, a)) cmd({ cmd: 'reload', slot: to });
      else if (a.type === b.type && world.items[a.type].stack > 1) cmd({ cmd: 'move', from, to });
      else refuse('Those two have nothing to do with each other.');
    } else refuse('');
    if (!remark) chosen = { slot: to };
    draw();
    rail.children[chosen.slot].focus();
  }

  function refuse(text) {
    remark = text;
    sound(text ? 'ui_error' : 'ui_back');
  }

  function begin(job) {
    task = job;
    remark = job === 'move' ? 'Which hook should it go on?' : 'Together with what?';
    draw();
    rail.children[chosen.slot].focus();
  }

  function facts(slot, def) {
    if (def.weapon?.ammo) return t('{loaded} of {size} loaded, {more} more in the pockets', { loaded: slot.loaded, size: def.weapon.mag, more: carried(state, def.weapon.ammo) });
    if (def.kind === 'tea') return teaFacts(world, slot.type);
    if (def.stack > 1) return t('{count} here, {fit} fit in one pocket', { count: slot.count, fit: def.stack });
    return def.kind === 'key' ? 'Kept safe. It takes no pocket and cannot be lost.' : '';
  }

  const action = (label, onclick, disabled = false) => h('button', { class: 'ink-button', type: 'button', onclick, disabled,
    'data-key': `do-${label}` }, label);

  function actions(slot, def) {
    if (chosen.key) return [];
    const at = chosen.slot;
    const { weapon } = def;
    return [
      weapon && action(state.player.weapon === slot.type ? 'In hand' : 'Take in hand', () => cmd({ cmd: 'equip', slot: at }), state.player.weapon === slot.type),
      weapon?.ammo && action('Load', () => cmd({ cmd: 'reload', slot: at }), slot.loaded === weapon.mag || !carried(state, weapon.ammo)),
      def.kind === 'heal' && action('Use', () => cmd({ cmd: 'use', slot: at }), state.player.hp >= world.player.hp),
      def.kind === 'tea' && action('Drink', () => cmd({ cmd: 'use', slot: at }), !helps(world, state, slot.type)),
      (def.stack > 1 || weapon?.ammo) && action('Combine', () => begin('combine')),
      action('Move', () => begin('move')),
      !weapon && action(dropping ? 'Yes, throw it away' : 'Throw away', () => {
        if (dropping) cmd({ cmd: 'drop', slot: at });
        dropping = !dropping;
        drawCard();
        card.querySelector('[data-key^="do-Yes"]')?.focus();
      }),
    ];
  }

  function drawCard() {
    const slot = slotNow();
    [...rail.children].forEach((hook, i) => hook.classList.toggle('chosen', !task && chosen.slot === i));
    if (!slot) {
      return redraw(card, h('p', { class: 'card-empty' }, 'Nothing on this hook.'), h('p', { class: 'card-remark', role: 'status' }, remark));
    }
    const def = world.items[slot.type];
    redraw(card, h('div', { class: 'card-picture' }, itemIcon(slot.type)),
      h('div', { class: 'card-text' }, h('h3', {}, def.name), h('p', {}, def.text), h('p', { class: 'card-facts' }, facts(slot, def)),
        h('p', { class: 'card-remark', role: 'status' }, remark)),
      h('div', { class: 'card-actions' }, task ? [] : actions(slot, def)));
  }

  function draw() {
    redraw(rail, state.inventory.map((slot, i) => tag(world, slot, {
      key: `slot${i}`, number: i + 1, held: Boolean(slot) && slot.type === state.player.weapon,
      className: task && chosen.slot === i ? 'source' : '',
      onclick: () => press(i), onfocus: () => choose({ slot: i }) })));
    redraw(ring, h('h3', {}, 'Keys and finds'), state.keyItems.length
      ? h('div', { class: 'key-list' }, state.keyItems.map((type) => h('button', { class: 'key-item', type: 'button', 'data-key': `key-${type}`,
        onclick: () => choose({ key: type }), onfocus: () => choose({ key: type }) }, itemIcon(type), h('span', {}, world.items[type].name))))
      : h('p', { class: 'key-none' }, 'None yet.'), h('p', { class: 'key-none' }, tinText(world, state)));
    glass.set(state.player.hp, world.player.hp);
    drawCard();
  }

  return {
    el,
    /** After a command: the pressed button may be gone, then the focus goes back to its hook. */
    draw(now) {
      state = now;
      draw();
      if (!el.contains(document.activeElement)) rail.children[chosen.slot ?? 0].focus();
    },
    say(text) { remark = text; drawCard(); },
    open(now) {
      state = now;
      task = null;
      dropping = false;
      remark = '';
      chosen = { slot: Math.max(0, now.inventory.findIndex(Boolean)) };
      draw();
      rail.children[chosen.slot].focus();
    },
    /** Backs out one step: from picking a second pocket, or from the card to its hook. */
    back() {
      if (task) {
        task = null;
        remark = '';
        draw();
        return true;
      }
      if (!card.contains(document.activeElement)) return false;
      dropping = false;
      drawCard();
      rail.children[chosen.slot].focus();
      return true;
    },
  };
}
