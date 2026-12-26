/** The building as a graph of doors: which door leads where, and the shortest way from room to room. And what lies in a room. */

export const doorOf = (world, id) => Object.values(world.rooms).flatMap(r => r.doors).find(d => d.id === id);

const places = new WeakMap();   // world -> {id: {room, thing}}; follows from the world data alone, so it is not saved

/** Room and thing by the id of an interaction, an item, a door or the place of a black slip; null if there is none. */
export function find(world, id) {
  if (!places.has(world)) {
    const things = Object.entries(world.rooms).flatMap(([room, { interact, items, doors }]) =>
      [...interact, ...items, ...doors].map(thing => [thing.id, { room, thing }]));
    places.set(world, new Map([...things, ...world.case.spots.map(thing => [thing.id, { room: thing.room, thing }])]));
  }
  return places.get(world).get(id) ?? null;
}

/** Everything that Jhon can take in a room now: what he has not taken yet, and boxes that have come back (supplies.js). Those
 *  have the `place` of the thing that lay there before. */
export function thingsIn(world, state, room) {
  const boxes = state.supplies?.boxes ?? {};
  return world.rooms[room].items.flatMap(thing => {
    if (!state.taken[thing.id]) return [thing];
    return boxes[thing.id] ? [{ id: `${thing.id}:again`, ...boxes[thing.id], pos: thing.pos, place: thing.id }] : [];
  });
}

/**
 * Rooms from `from` to `to`: how many doors lie between and which door comes first. Null if there is no way.
 * `usable(door)` says which doors count.
 */
export function route(world, from, to, usable) {
  if (from === to) return { hops: 0, door: null };
  const queue = [{ room: from, hops: 0, door: null }], seen = new Set([from]);
  for (const { room, hops, door } of queue) {
    for (const next of world.rooms[room].doors) {
      if (!next.to || seen.has(next.to) || !usable(next)) continue;
      const found = { room: next.to, hops: hops + 1, door: door ?? next };
      if (next.to === to) return found;
      seen.add(next.to);
      queue.push(found);
    }
  }
  return null;
}

/** Every room that can be reached from `from`, with the number of doors that lie between: {lobby: 0, office: 1, ...}. */
export function doorsAway(world, from, usable) {
  const hops = { [from]: 0 }, queue = [from];
  for (const room of queue) {
    for (const door of world.rooms[room].doors) {
      if (!door.to || door.to in hops || !usable(door)) continue;
      hops[door.to] = hops[room] + 1;
      queue.push(door.to);
    }
  }
  return hops;
}
