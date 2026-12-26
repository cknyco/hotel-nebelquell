/** Cloakroom hooks: one numbered enamel disc per pocket, with the item hanging below it on a paper tag. */
import { t } from '../i18n.js';
import { h } from './dom.js';
import { itemIcon } from './icons.js';

function amount(world, slot) {
  const def = world.items[slot.type];
  if (def.weapon?.ammo) return `${slot.loaded}/${def.weapon.mag}`;
  return def.stack > 1 ? `\u00d7${slot.count}` : '';
}

export function tag(world, slot, { key, number = '', held = false, className = '', onclick, onfocus }) {
  const name = slot ? world.items[slot.type].name : 'Empty';
  const count = slot ? amount(world, slot) : '';
  return h('button', { class: `hook ${slot ? '' : 'empty'} ${held ? 'held' : ''} ${className}`, type: 'button', 'data-key': key, onclick, onfocus,
    'aria-label': `${number ? `${t('Pocket {number}', { number })}: ` : ''}${t(name)} ${count}${held ? `, ${t('in hand')}` : ''}` },
  h('span', { class: 'disc' }, number),
  slot && h('span', { class: 'tag' }, itemIcon(slot.type), h('span', { class: 'tag-name' }, name),
    h('span', { class: 'tag-count' }, count)));
}
