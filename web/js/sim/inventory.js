/** Pockets, trunk and key items: what fits where, and the commands of the inventory and storage screens. */
import { INVENTORY_SLOTS } from './types.js';
import { addHerbs, drink } from './brewing.js';
import { emit, setMode, sound } from './bus.js';
import { heal } from './health.js';

export const slotOf = (state, type) => state.inventory.find(slot => slot?.type === type);

export const countOf = (state, type) =>
  state.inventory.reduce((sum, slot) => sum + (slot?.type === type ? slot.count : 0), 0);

/** Puts as many as fit into a list of slots, at most `limit` slots long. Returns how many are left over. */
function stow(world, slots, limit, { type, count, loaded }) {
  const { stack } = world.items[type];
  for (const slot of slots) {
    if (slot?.type !== type || slot.count >= stack) continue;
    const moved = Math.min(count, stack - slot.count);
    slot.count += moved;
    count -= moved;
  }
  while (count > 0) {
    const free = slots.includes(null) ? slots.indexOf(null) : slots.length;
    if (free >= limit) return count;
    const moved = Math.min(count, stack);
    slots[free] = { type, count: moved, ...(loaded === undefined ? {} : { loaded }) };
    count -= moved;
  }
  return 0;
}

const room = (world, state, type) => state.inventory.reduce((sum, slot) =>
  sum + (slot === null ? world.items[type].stack : slot.type === type ? world.items[type].stack - slot.count : 0), 0);

export const fits = (world, state, type, count) =>
  ['key', 'herb'].includes(world.items[type].kind) || room(world, state, type) >= count;

/** Hands something to Jhon; what does not fit goes to the trunk. `id` is the placement in the room, or null. */
export function give(g, type, count, id) {
  const { world, state } = g, { kind, weapon } = world.items[type];
  if (kind === 'key') {
    state.keyItems.push(type);
  } else if (kind === 'herb') {
    addHerbs(state, type, count);
  } else {
    const loaded = kind === 'weapon' && weapon.ammo ? weapon.mag : undefined;
    const left = stow(world, state.inventory, INVENTORY_SLOTS, { type, count, loaded });
    if (left > 0) stow(world, state.storage, Infinity, { type, count: left, loaded });
  }
  const name = { key: 'key_pickup', herb: 'herb_pickup' }[kind] ?? 'item_pickup';
  if (!g.events.some(e => e.type === 'sound' && e.name === name)) sound(g, name);      // several things at once are one sound
  emit(g, 'pickup', { id, item: type, count });
  if (kind === 'weapon' && [null, 'knife'].includes(state.player.weapon) && slotOf(state, type)) equip(g, type);
}

function equip(g, type) {
  g.state.player.weapon = type;
  emit(g, 'equip', { weapon: type });
}

/** Moves rounds from the pockets into a weapon. */
export function loadWeapon(g, slot) {
  const { world, state } = g, { ammo, mag } = world.items[slot.type].weapon;
  for (let i = state.inventory.length - 1; i >= 0; i--) {
    const pack = state.inventory[i];
    if (pack?.type !== ammo) continue;
    const moved = Math.min(pack.count, mag - slot.loaded);
    slot.loaded += moved;
    pack.count -= moved;
    if (pack.count === 0) state.inventory[i] = null;
  }
}

export function canReload(g, slot) {
  const weapon = slot && g.world.items[slot.type].weapon;
  return Boolean(weapon?.ammo) && slot.loaded < weapon.mag && countOf(g.state, weapon.ammo) > 0;
}

const refuse = g => sound(g, 'ui_error');

const INVENTORY = {
  close: g => setMode(g, 'play'),

  equip(g, { slot }) {
    const type = g.state.inventory[slot]?.type;
    if (g.world.items[type]?.kind === 'weapon') equip(g, type);
    else refuse(g);
  },

  use(g, { slot }) {
    const { world, state } = g, item = state.inventory[slot], kind = world.items[item?.type]?.kind;
    if (kind === 'tea') return drink(g, slot);
    if (kind !== 'heal' || state.player.hp >= world.player.hp) return refuse(g);
    heal(g, item.type);
    if (--item.count === 0) state.inventory[slot] = null;
  },

  reload(g, { slot }) {
    const item = g.state.inventory[slot];
    if (!canReload(g, item)) return refuse(g);
    loadWeapon(g, item);
    sound(g, g.world.items[item.type].weapon.reloadSound);
    emit(g, 'reload', { weapon: item.type });
  },

  move(g, { from, to }) {
    const { inventory } = g.state, a = inventory[from], b = inventory[to];
    if (!a || from === to || !(to in inventory)) return refuse(g);
    const moved = a.type === b?.type ? Math.min(a.count, g.world.items[a.type].stack - b.count) : 0;
    if (moved > 0) {
      b.count += moved;
      a.count -= moved;
      if (a.count === 0) inventory[from] = null;
    } else {
      inventory[from] = b;
      inventory[to] = a;
    }
  },

  drop(g, { slot }) {
    const { inventory } = g.state;
    if (!['ammo', 'heal', 'tea'].includes(g.world.items[inventory[slot]?.type]?.kind)) return refuse(g);
    inventory[slot] = null;
  },

  read(g, { note }) {
    if (g.state.notes.includes(note)) openNote(g, note);
  },
};

const STORAGE = {
  close: g => setMode(g, 'play'),

  store(g, { slot }) {
    const { world, state } = g, item = state.inventory[slot];
    if (!item) return refuse(g);
    state.inventory[slot] = null;
    stow(world, state.storage, Infinity, item);
    if (item.type === state.player.weapon) equip(g, slotOf(state, 'knife') ? 'knife' : null);
  },

  take(g, { index }) {
    const { world, state } = g, item = state.storage[index];
    if (!item) return refuse(g);
    const left = stow(world, state.inventory, INVENTORY_SLOTS, item);
    if (left === item.count) {
      refuse(g);
      return emit(g, 'inventory_full', { item: item.type });
    }
    if (left > 0) item.count = left;
    else state.storage.splice(index, 1);
  },
};

export function openNote(g, id) {
  if (!g.state.notes.includes(id)) g.state.notes.push(id);
  g.state.note = id;
  sound(g, 'note_open');
  emit(g, 'note', { id });
  setMode(g, 'note');
}

export const inventoryCommand = (g, ui) => INVENTORY[ui.cmd]?.(g, ui);
export const storageCommand = (g, ui) => STORAGE[ui.cmd]?.(g, ui);
