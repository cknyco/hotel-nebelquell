/** Jhon's hit points: hurt, held, healed. */
import { emit, lift, setAnim, setMode, sound } from './bus.js';
import { rulesOf } from './difficulty.js';

const FLINCH = 0.5;             // seconds he cannot act after a blow
const SPARED = { blow: 2.1, grip: 1.9 };    // seconds in which nothing can hurt or hold him afterwards

/** Starts something that keeps him busy, with its clip. */
export function occupy(player, action, seconds) {
  player.action = action;
  player.busy = seconds;
  player.anim = action;
  player.animTime = 0;
}

/** One blow. `by` is an enemy id or "glocke". */
export function hurt(g, damage, by) {
  const { player } = g.state;
  player.hp = Math.max(0, player.hp - damage * rulesOf(g.state).damage);
  emit(g, 'player_hurt', { hp: player.hp, by });
  if (player.hp === 0) return die(g);
  sound(g, 'jhon_hurt', lift(player.pos, 1.6));
  if (player.heldBy) return;
  player.aim = player.target = null;
  player.safe = SPARED.blow;
  occupy(player, 'hurt', FLINCH);
}

function die(g) {
  const { player } = g.state;
  player.heldBy = player.aim = player.action = null;
  player.busy = 0;
  setAnim(player, 'die');
  sound(g, 'jhon_die', lift(player.pos, 1.6));
  emit(g, 'dead');
  setMode(g, 'dead');
}

export function hold(g, by) {
  const { player } = g.state;
  player.heldBy = by;
  player.struggle = player.busy = player.spin = 0;
  player.action = player.aim = player.target = null;
  setAnim(player, 'grabbed');
  sound(g, 'jhon_grabbed', lift(player.pos, 1.6));
  emit(g, 'player_held', { by });
}

export function release(g) {
  const { player } = g.state;
  player.heldBy = null;
  player.safe = SPARED.grip;
  emit(g, 'player_free');
}

export function heal(g, type) {
  const { world, state: { player } } = g;
  player.hp = Math.min(world.player.hp, player.hp + world.items[type].heal);
  sound(g, world.items[type].sound ?? `heal_${type}`);
  emit(g, 'heal', { item: type, hp: player.hp });
}
