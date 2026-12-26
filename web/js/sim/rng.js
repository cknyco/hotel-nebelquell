/** The only source of randomness (mulberry32). Its state is part of the game state, so a saved game replays exactly. */

export function random(state) {
  state.rngState = (state.rngState + 0x6d2b79f5) >>> 0;
  let t = state.rngState;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 2 ** 32;
}

export const between = (state, low, high) => low + (high - low) * random(state);

export const chance = (state, p) => random(state) < p;

export const pick = (state, list) => list[Math.floor(random(state) * list.length)];
