/**
 * How hard the night is. Chosen for each new game and kept in state.difficulty; the settings may change it at any time.
 *
 * damage: share of a blow or a bite that Jhon feels. presses: this many get him out of a grip. ammo: rounds he finds, as a
 * share of what the world data names; one flare stays one flare. stun: share of the time Herr Glocke stays on his knee.
 * refill: how likely a box of bullets or shells that he has taken comes back in another room; flares always do.
 * notebookStrikes: the sketchbook strikes out, by itself, what a black slip rules out (Relaxed). Otherwise Jhon strikes it out himself.
 * conclusions: the sketchbook says what a slip concludes ("The guilty one smokes."). On Hard only the text
 * of a slip is given, and the conclusion is his.
 */
export const DIFFICULTIES = {
  relaxed: { damage: 0.5, presses: 3, ammo: 4 / 3, stun: 1, refill: 1, notebookStrikes: true, conclusions: true },
  normal: { damage: 1, presses: 6, ammo: 1, stun: 1, refill: 1, notebookStrikes: false, conclusions: true },
  hard: { damage: 1.5, presses: 8, ammo: 0.85, stun: 0.6, refill: 0.5, notebookStrikes: false, conclusions: false },
};

/** Games that were saved before there was a choice are relaxed ones. */
export const difficultyOf = state => state.difficulty ?? 'relaxed';
export const rulesOf = state => DIFFICULTIES[difficultyOf(state)];

/** How many of a thing he really finds. */
export const foundCount = ({ world, state }, type, count) =>
  (world.items[type].kind === 'ammo' ? Math.round(count * rulesOf(state).ammo) : count);
