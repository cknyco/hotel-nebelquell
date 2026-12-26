/** Read-only questions about the game state that several screens ask. No DOM. */

/** Entry after the last goal whose flag is set. */
export function currentGoal(world, state) {
  const last = world.goals.findLastIndex((goal) => state.flags[goal.until]);
  return world.goals[Math.min(last + 1, world.goals.length - 1)];
}

export function healthWord(hp, max) {
  const level = hp / max;
  if (level > 0.75) return 'Well';
  if (level > 0.5) return 'Shaken';
  return level >= 0.3 ? 'Hurt' : 'Barely standing';
}

/** Rounds of one ammunition type in the pockets. */
export const carried = (state, ammo) => state.inventory
  .reduce((sum, slot) => sum + (slot?.type === ammo ? slot.count : 0), 0);

export const equipped = (state) => state.inventory.find((slot) => slot && slot.type === state.player.weapon) ?? null;

/** Doors without a lock are open; the others are open once state.doors says so. */
export const isLocked = (state, door) => Boolean(door.lock) && !state.doors[door.id];

/** Where a door leads, or null for one that never opens. */
export function doorTarget(world, doorId) {
  for (const room of Object.values(world.rooms)) {
    const door = room.doors.find((d) => d.id === doorId);
    if (door) return door.to;
  }
  return null;
}

export function playTime(seconds) {
  const minutes = Math.floor(seconds / 60);
  return minutes < 60 ? `${minutes} min` : `${Math.floor(minutes / 60)} h ${String(minutes % 60).padStart(2, '0')} min`;
}
