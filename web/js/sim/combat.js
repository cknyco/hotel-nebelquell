/** Aiming with lock-on, shooting, the knife and reloading. */
import { criticalFactor, spreadFactor } from './brewing.js';
import { emit, lift, roomOf, setAnim, sound } from './bus.js';
import { ahead, bearing, distance, sees, shotEnd, turnTo } from './geometry.js';
import { occupy } from './health.js';
import { canReload, loadWeapon, slotOf } from './inventory.js';
import { chance } from './rng.js';
import { hurtSteeped } from './steeped.js';
import { hurtStalker } from './stalker.js';

export const RAISE = 0.25;            // seconds to bring a weapon up
const TRACK = 7;                // rad/s at which the lock-on follows
const HAND_AIM = 1.6;           // rad/s when he aims by hand
const REGAIN = 0.5;             // after aiming by hand, the lock takes whoever is within this angle
const BEHIND = 1.2;             // metres that a half turn is worth when the lock-on picks the nearest
const HEAD = { range: 4, chance: 0.35 };    // aiming up: beyond the range it goes over their heads
const LEGS = { range: 4.5 };                // aiming down: the only way to hit what lies on the floor
const LUCK = 0.06;              // chance of a critical hit without aiming at the head
const CRITICAL = 2;             // damage factor
const MUZZLE = { '-1': 1.0, 0: 1.35, 1: 1.6 };
const POSE = { '-1': 'aim_down', 0: 'aim', 1: 'aim_up' };
const NOISE = { gun: 15, knife: 2 };
const STANDING = ['idle', 'chase', 'lunge', 'bite', 'hit', 'rise'];

/** Everyone a weapon could hit now, as {actor, radius, id}. Herr Glocke is nobody's enemy any more once the case is solved. */
function targets(g, aim) {
  const { state, world } = g;
  const states = aim === -1 ? [...STANDING, 'down'] : STANDING;
  const list = state.enemies.filter(e => e.room === state.room && states.includes(e.state) && !e.caught)
    .map(e => ({ actor: e, radius: world.enemyTypes[e.type].radius, id: e.id }));
  const { stalker } = state;
  if (stalker.phase !== 'absent' && stalker.room === state.room && stalker.state !== 'stunned' && !state.flags.case_solved) {
    list.push({ actor: stalker, radius: world.stalker.radius, id: 'glocke' });
  }
  return list.filter(t => sees(roomOf(g), state.player.pos, t.actor.pos));
}

/** Keeps him turned to the locked target, picks a new one when it is gone, or lets the player aim by hand. */
function lockOn(g) {
  const { player } = g.state, { turn } = g.input, { range, stuns } = g.world.items[player.weapon].weapon;
  if (Math.abs(turn) > 0.2) {
    player.target = null;
    player.byHand = true;
    player.yaw = turnTo(player.yaw, player.yaw + turn, HAND_AIM * g.dt);
    return;
  }
  const inRange = targets(g, player.aim).filter(t => distance(t.actor.pos, player.pos) <= Math.max(range, 2));
  let target = inRange.find(t => t.id === player.target);
  if (!target) {
    const angle = t => Math.abs(bearing(player, t.actor.pos));
    const cost = t => distance(t.actor.pos, player.pos) + angle(t) / Math.PI * BEHIND
      - (stuns && t.id === 'glocke' ? range : 0);           // nobody wastes a flare on the others
    const open = player.byHand ? inRange.filter(t => angle(t) < REGAIN) : inRange;
    target = open.sort((a, b) => cost(a) - cost(b))[0];
    player.target = target?.id ?? null;
  }
  if (target) player.yaw = turnTo(player.yaw, player.yaw + bearing(player, target.actor.pos), TRACK * g.dt);
}

export function lowerWeapon(player) {
  player.aim = player.target = null;
  player.byHand = false;
  player.raised = 0;
}

export function aimAndFire(g) {
  const { world, state: { player }, input } = g, { weapon } = world.items[player.weapon];
  player.aim = input.move > 0.5 ? 1 : input.move < -0.5 ? -1 : 0;
  player.raised += g.dt;
  lockOn(g);
  setAnim(player, POSE[player.aim]);
  if (input.fire && player.raised >= RAISE) fire(g);
}

/** While the weapon recoils he still follows his target. */
export function recoil(g) {
  if (g.input.aim) lockOn(g);
}

export function fire(g) {
  const { world, state } = g, { player } = state, { weapon } = world.items[player.weapon];
  if (weapon.ammo) {
    const slot = slotOf(state, player.weapon);
    if (slot.loaded === 0) {
      sound(g, 'dry_fire', lift(player.pos, 1.3));
      return reload(g);
    }
    slot.loaded--;
  }
  occupy(player, weapon.ammo ? 'shoot' : 'knife', weapon.cooldown);
  if (weapon.ammo && player.aim !== 0) setAnim(player, POSE[player.aim]);     // the recoil is only animated level
  sound(g, weapon.sound, lift(player.pos, 1.3));
  g.noise = Math.max(g.noise, weapon.ammo ? NOISE.gun : NOISE.knife);

  const struck = aimedAt(g, weapon);
  if (weapon.ammo) {
    const from = lift(ahead(player.pos, player.yaw, 0.6), MUZZLE[player.aim]);
    const to = struck[0] ? lift(struck[0].actor.pos, height(player.aim))
      : lift(shotEnd(roomOf(g), player.pos, player.yaw, weapon.range), MUZZLE[player.aim] + player.aim);
    emit(g, 'shot', { weapon: player.weapon, from, to, hit: struck[0]?.id ?? null });
  }
  for (const { actor, id } of struck) land(g, weapon, actor, id);
}

const height = aim => ({ '-1': 0.5, 0: 1.2, 1: 1.65 })[aim];

/** Who the shot hits, nearest first: everyone in the cone for the shotgun, only the nearest for the rest. */
function aimedAt(g, weapon) {
  const { player } = g.state, off = t => distance(t.actor.pos, player.pos);
  const reach = Math.min(weapon.range, [LEGS.range, weapon.range, HEAD.range][player.aim + 1] / spreadFactor(g.state));
  const hit = targets(g, player.aim).filter(t => off(t) <= reach
    && Math.abs(bearing(player, t.actor.pos)) <= weapon.spread + Math.atan2(t.radius, off(t)));
  hit.sort((a, b) => off(a) - off(b));
  return player.weapon === 'shotgun' ? hit : hit.slice(0, 1);
}

function land(g, weapon, actor, id) {
  const { player } = g.state, off = distance(actor.pos, player.pos) / weapon.range;
  let damage = weapon.damage * (1 - Math.max(0, off - 0.5) * spreadFactor(g.state));
  if (id === 'glocke') return hurtStalker(g, damage, weapon.stuns);
  const critical = chance(g.state, (player.aim === 1 ? HEAD.chance : LUCK) * criticalFactor(g.state));
  if (critical) damage *= CRITICAL;
  if (!weapon.ammo) sound(g, 'hit_knife', lift(actor.pos, height(player.aim)));
  hurtSteeped(g, actor, Math.round(damage), { critical, legs: player.aim === -1, height: height(player.aim) });
}

export function reload(g) {
  const { world, state: { player } } = g, slot = slotOf(g.state, player.weapon);
  if (!canReload(g, slot)) return;
  const { weapon } = world.items[player.weapon];
  occupy(player, 'reload', weapon.reload);
  sound(g, weapon.reloadSound, lift(player.pos, 1.2));
  emit(g, 'reload', { weapon: player.weapon });
}

export const finishReload = g => loadWeapon(g, slotOf(g.state, g.state.player.weapon));
