/**
 * Herbs and tea. Jhon collects herbs in a tin that takes no pocket, brews them on the stove in the porter's office, one
 * of a kind per cup, and drinks the tea from his pockets.
 *
 * state.tea = {herbs: {arnica: 2, ...}, brewed: [tea, ...], effects: {steady: 41.5, ...}}. Effects are seconds left and
 * go away at zero. The field appears with the first herb; without it, as in older saves, the tin is empty.
 */
import { emit, setMode, sound } from './bus.js';

export const HERBS = ['arnica', 'sage', 'pine_honey'];

/** needs: one of each. heal: hit points given back. effects: how many seconds each lasts. */
export const TEAS = {
  mender_tea: { needs: ['arnica', 'pine_honey'], heal: 60, effects: {} },
  steady_tea: { needs: ['sage', 'pine_honey'], heal: 0, effects: { steady: 90 } },
  breath_tea: { needs: ['arnica', 'sage'], heal: 0, effects: { breath: 90 } },
  holy_tea: { needs: ['arnica', 'sage', 'pine_honey'], heal: 100, effects: { steady: 60, breath: 60 } },
};
export const RECIPE_NOTE = 'cook_note';     // whoever has read it knows every tea by name

const STEADY = { spread: 0.5, critical: 2 };
const BREATH = { run: 1.15, grip: 0.5 };

const changeable = state => (state.tea ??= { herbs: {}, brewed: [], effects: {} });

export const herbCount = (state, herb) => state.tea?.herbs[herb] ?? 0;
export const secondsLeft = (state, effect) => state.tea?.effects[effect] ?? 0;
export const isKnown = (state, tea) => state.notes.includes(RECIPE_NOTE) || Boolean(state.tea?.brewed.includes(tea));

/** What an effect multiplies while it lasts; 1 without it. */
export const spreadFactor = state => (secondsLeft(state, 'steady') ? STEADY.spread : 1);
export const criticalFactor = state => (secondsLeft(state, 'steady') ? STEADY.critical : 1);
export const runFactor = state => (secondsLeft(state, 'breath') ? BREATH.run : 1);
export const gripFactor = state => (secondsLeft(state, 'breath') ? BREATH.grip : 1);

export function addHerbs(state, herb, count) {
  const { herbs } = changeable(state);
  herbs[herb] = (herbs[herb] ?? 0) + count;
}

/** The tea that a mixture makes, in any order, or null. */
export const teaFor = herbs => Object.keys(TEAS).find(tea => TEAS[tea].needs.length === herbs.length
  && TEAS[tea].needs.every(herb => herbs.includes(herb))) ?? null;

export function openStove(g, pos) {
  sound(g, 'stove_door', pos);
  setMode(g, 'stove');
}

/** A cup goes into the first free pocket. If it cannot be made, no herb is used. */
function brew(g, { herbs = [] }) {
  const { state } = g, tea = teaFor(herbs), slot = state.inventory.indexOf(null);
  const reason = !tea ? 'mixture' : herbs.some(herb => !herbCount(state, herb)) ? 'herbs' : slot < 0 ? 'pockets' : null;
  if (reason) {
    sound(g, 'ui_error');
    return emit(g, 'brew_failed', { reason });
  }
  for (const herb of herbs) state.tea.herbs[herb]--;
  if (!state.tea.brewed.includes(tea)) state.tea.brewed.push(tea);
  state.inventory[slot] = { type: tea, count: 1 };
  sound(g, 'tea_pour');
  emit(g, 'brew', { tea, slot });
}

const STOVE = { brew, close: g => setMode(g, 'play') };
export const stoveCommand = (g, ui) => STOVE[ui.cmd]?.(g, ui);

/** Would a cup of it change anything now? */
export function helps(world, state, tea) {
  const { heal, effects } = TEAS[tea];
  return (heal > 0 && state.player.hp < world.player.hp)
    || Object.entries(effects).some(([effect, seconds]) => seconds > secondsLeft(state, effect));
}

/** Empties the cup in a pocket. A second cup starts the time anew and never shortens it. */
export function drink(g, slot) {
  const { world, state } = g, { player, inventory } = state, { type } = inventory[slot];
  if (!helps(world, state, type)) return sound(g, 'ui_error');
  const { heal, effects } = TEAS[type], running = changeable(state).effects;
  inventory[slot] = null;
  sound(g, 'tea_drink');
  if (heal > 0) {
    player.hp = Math.min(world.player.hp, player.hp + heal);
    emit(g, 'heal', { item: type, hp: player.hp });
  }
  for (const [effect, seconds] of Object.entries(effects)) running[effect] = Math.max(seconds, secondsLeft(state, effect));
  emit(g, 'drink', { tea: type });
}

/** Counts the effects down; called once per step of mode play, so they wait while a screen is open. */
export function runEffects(g) {
  const running = g.state.tea?.effects ?? {};
  for (const effect of Object.keys(running)) running[effect] -= g.dt;
  const effects = Object.keys(running).filter(effect => running[effect] <= 0);
  for (const effect of effects) delete running[effect];
  if (effects.length) emit(g, 'effect_end', { effects });
}
