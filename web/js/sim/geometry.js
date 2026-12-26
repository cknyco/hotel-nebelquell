/** Plane geometry: angles, sight lines, and round bodies against the walls and furniture of a room. */

const SIGHT_HEIGHT = 1.3;       // furniture above this blocks sight and shots
const EDGE = 1e-6;              // touching a box is not crossing it
const TOUCH = 1e-9;

export const clamp = (v, low, high) => Math.min(high, Math.max(low, v));
export const distance = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
export const heading = (from, to) => Math.atan2(to[1] - from[1], to[0] - from[0]);
export const ahead = (pos, yaw, d) => [pos[0] + Math.cos(yaw) * d, pos[1] + Math.sin(yaw) * d];

/** The same angle between -PI and PI. */
export const wrap = angle => Math.atan2(Math.sin(angle), Math.cos(angle));

/** How far `actor` has to turn to face `target`: positive is left. */
export const bearing = (actor, target) => wrap(heading(actor.pos, target) - actor.yaw);

export function turnTo(yaw, wanted, most) {
  return wrap(yaw + clamp(wrap(wanted - yaw), -most, most));
}

/** Fraction of the way from a to b at which the line enters the box, or Infinity if it misses the inside. */
export function crossing(a, b, [x0, y0, x1, y1]) {
  let enter = 0, leave = 1;
  for (const [from, delta, low, high] of [[a[0], b[0] - a[0], x0, x1], [a[1], b[1] - a[1], y0, y1]]) {
    if (Math.abs(delta) < 1e-12) {
      if (from <= low + EDGE || from >= high - EDGE) return Infinity;
      continue;
    }
    const t0 = (low + EDGE - from) / delta, t1 = (high - EDGE - from) / delta;
    enter = Math.max(enter, Math.min(t0, t1));
    leave = Math.min(leave, Math.max(t0, t1));
  }
  return enter < leave ? enter : Infinity;
}

/** Can one see, or shoot, from a to b? */
export function sees(room, a, b) {
  return room.solids.every(s => s.h <= SIGHT_HEIGHT || crossing(a, b, s.box) === Infinity);
}

/** Where a shot along `yaw` ends: at the first tall piece of furniture, at the wall, or at its range. */
export function shotEnd(room, from, yaw, range) {
  const to = ahead(from, yaw, range), [w, d] = room.size;
  let t = 1;
  for (const s of room.solids) if (s.h > SIGHT_HEIGHT) t = Math.min(t, crossing(from, to, s.box));
  for (const [start, end, wall] of [[from[0], to[0], w], [from[1], to[1], d]]) {
    if (end > wall) t = Math.min(t, (wall - start) / (end - start));
    if (end < 0) t = Math.min(t, start / (start - end));
  }
  return ahead(from, yaw, range * t);
}

/** The nearest place where a disc touches no wall or furniture; null if it is wedged between two pieces. */
export function settle(room, [x, y], radius) {
  const [w, d] = room.size;
  for (let pass = 0; pass < 12; pass++) {
    let free = x >= radius && y >= radius && x <= w - radius && y <= d - radius;
    x = clamp(x, radius, w - radius);
    y = clamp(y, radius, d - radius);
    for (const { box: [x0, y0, x1, y1] } of room.solids) {
      const dx = x - clamp(x, x0, x1), dy = y - clamp(y, y0, y1), gap = Math.hypot(dx, dy);
      if (gap >= radius - TOUCH) continue;
      free = false;
      if (gap > 0) {
        x += dx * (radius / gap - 1);
        y += dy * (radius / gap - 1);
      } else {                                              // the centre is inside: leave through the nearest side
        const out = Math.min(x - x0, x1 - x, y - y0, y1 - y);
        if (out === x - x0) x = x0 - radius;
        else if (out === x1 - x) x = x1 + radius;
        else if (out === y - y0) y = y0 - radius;
        else y = y1 + radius;
      }
    }
    if (free) return [x, y];
  }
  return null;
}

/** Moves a disc and lets it slide along whatever it meets. */
export function slide(room, pos, radius, dx, dy) {
  return settle(room, [pos[0] + dx, pos[1] + dy], radius) ?? pos;
}

/** Is the point inside the polygon? An empty polygon holds nothing. */
export function inside([x, y], polygon) {
  let result = false;
  polygon.forEach(([x1, y1], i) => {
    const [x0, y0] = polygon.at(i - 1);
    if ((y0 > y) !== (y1 > y) && x < (x1 - x0) * (y - y0) / (y1 - y0) + x0) result = !result;
  });
  return result;
}
