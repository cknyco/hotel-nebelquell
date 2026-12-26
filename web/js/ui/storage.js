/** The steamer trunk in the porter's office: pockets above, trunk below; one press moves an item across. */
import { h, redraw, sign } from './dom.js';
import { tag } from './tags.js';

export function createStorage({ world, cmd, sound, close }) {
  const rail = h('div', { class: 'rail', role: 'group', 'aria-label': 'Pockets' });
  const trunk = h('div', { class: 'trunk', role: 'group', 'aria-label': 'Trunk' });
  const remark = h('p', { class: 'storage-remark', role: 'status' });
  const el = h('section', { class: 'screen storage', 'aria-label': 'Storage trunk' },
    h('header', { class: 'bar' }, h('h2', {}, 'Steamer trunk'), remark, sign('Close the lid', () => close(), { key: 'close', className: 'small' })),
    rail, trunk);
  let drawn = '';

  const describe = (slot) => { remark.textContent = slot ? world.items[slot.type].text : ''; };

  function draw(state) {
    redraw(rail, state.inventory.map((slot, i) => tag(world, slot, {
      key: `slot${i}`, number: i + 1, held: Boolean(slot) && slot.type === state.player.weapon, onfocus: () => describe(slot),
      onclick: () => (slot ? cmd({ cmd: 'store', slot: i }) : sound('ui_error')) })));
    redraw(trunk, state.storage.length
      ? state.storage.map((slot, i) => tag(world, slot, { key: `trunk${i}`, onfocus: () => describe(slot), onclick: () => cmd({ cmd: 'take', index: i }) }))
      : h('p', { class: 'trunk-empty' }, 'Empty, apart from mothballs. What you hang in here stays here, in every report.'));
    if (!el.contains(document.activeElement)) rail.children[0].focus();
  }

  function sync(state) {
    const now = JSON.stringify([state.inventory, state.storage, state.player.weapon]);
    if (now !== drawn) draw(state);
    drawn = now;
  }

  return {
    el,
    back: close,
    say(text) { remark.textContent = text; },
    open(state) {
      drawn = '';
      describe(null);
      sync(state);
    },
    sync,
  };
}
