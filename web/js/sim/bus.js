/**
 * How the rules talk to the outside: events, sounds, modes and clips.
 * `g` is the context of one step: {world, state, input, dt, events, noise}. It is never saved.
 */

export function emit(g, type, payload = {}) {
  g.events.push({ type, ...payload });
}

export function sound(g, name, pos = null, gain = 1) {
  emit(g, 'sound', { name, pos, gain });
}

export function setMode(g, mode) {
  const from = g.state.mode;
  g.state.mode = mode;
  emit(g, 'mode', { mode, from });
}

/** Starts a clip, or lets it run on if it is already playing. */
export function setAnim(actor, anim) {
  if (actor.anim !== anim) Object.assign(actor, { anim, animTime: 0 });
}

export const roomOf = g => g.world.rooms[g.state.room];

/** A floor position lifted to a height, for sounds and shots. */
export const lift = ([x, y], z) => [x, y, z];
