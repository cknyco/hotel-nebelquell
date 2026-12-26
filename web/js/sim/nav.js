/**
 * Shortest ways round the furniture for a body of a given radius. A shortest way only ever turns at a corner of a box
 * grown by that radius, so the corners are the whole map: exact, smooth, and nobody can stick on a grid edge.
 */
import { ahead, crossing, distance } from './geometry.js';
import { random } from './rng.js';
import { DOOR_ARRIVE } from './types.js';

export const ARRIVED = 0.08;    // a point this near counts as reached
const MARGIN = 0.03;            // ways keep this much more distance than the body needs
const plans = new WeakMap();    // room -> {radius: plan}; follows from the world data alone, so it is not saved

function planOf(room, radius) {
  if (!plans.has(room)) plans.set(room, {});
  return plans.get(room)[radius] ??= makePlan(room, radius);
}

const within = ([x, y], [x0, y0, x1, y1], slack) =>
  x > x0 + slack && x < x1 - slack && y > y0 + slack && y < y1 - slack;
const isFree = (plan, p) => within(p, plan.bounds, -1e-6) && !plan.boxes.some(box => within(p, box, 1e-6));
const isOpen = (plan, a, b) => plan.boxes.every(box => crossing(a, b, box) === Infinity);

function makePlan(room, radius) {
  const grow = radius + MARGIN, [w, d] = room.size;
  const plan = {
    bounds: [grow, grow, w - grow, d - grow],
    boxes: room.solids.map(({ box: [x0, y0, x1, y1] }) => [x0 - grow, y0 - grow, x1 + grow, y1 + grow]),
  };
  const corners = plan.boxes.flatMap(([x0, y0, x1, y1]) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]);
  const doorsteps = room.doors.map(({ pos, yaw }) => ahead(pos, yaw, DOOR_ARRIVE));     // known to be free
  plan.nodes = [...doorsteps, ...corners].filter(p => isFree(plan, p));

  // Lengths and first steps between all nodes (Floyd-Warshall).
  const { nodes } = plan, n = nodes.length;
  plan.far = nodes.map((a, i) => nodes.map((b, j) => (i === j ? 0 : isOpen(plan, a, b) ? distance(a, b) : Infinity)));
  plan.first = nodes.map((_, i) => nodes.map((_, j) => (plan.far[i][j] < Infinity ? j : -1)));
  for (let k = 0; k < n; k++) for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const through = plan.far[i][k] + plan.far[k][j];
    if (through < plan.far[i][j]) {
      plan.far[i][j] = through;
      plan.first[i][j] = plan.first[i][k];
    }
  }
  return plan;
}

/** The point itself, or the nearest one with full clearance if a body stands closer to something than ways do. */
function clearPoint(plan, p) {
  if (isFree(plan, p)) return p;
  const [bx0, by0, bx1, by1] = plan.bounds;
  const inBounds = [Math.min(bx1, Math.max(bx0, p[0])), Math.min(by1, Math.max(by0, p[1]))];
  const sides = plan.boxes.flatMap(([x0, y0, x1, y1]) =>
    [[x0, inBounds[1]], [x1, inBounds[1]], [inBounds[0], y0], [inBounds[0], y1]]);
  return [inBounds, ...sides, ...plan.nodes].filter(q => isFree(plan, q))
    .reduce((best, q) => (distance(p, q) < distance(p, best) ? q : best), plan.nodes[0]);
}

/** Corner points from `from` to `to`, without the start. If there is no way it is just the end point. */
function findPath(plan, from, to) {
  const a = clearPoint(plan, from), b = clearPoint(plan, to), start = a === from ? [] : [a];
  if (isOpen(plan, a, b)) return { points: [...start, b], length: distance(from, a) + distance(a, b) };
  const { nodes, far, first } = plan;
  const all = [...nodes.keys()];
  const outOf = all.filter(i => isOpen(plan, a, nodes[i])), into = all.filter(i => isOpen(plan, nodes[i], b));
  let length = Infinity, i = -1, end = -1;
  for (const s of outOf) for (const e of into) {
    const total = distance(a, nodes[s]) + far[s][e] + distance(nodes[e], b);
    if (total < length) [length, i, end] = [total, s, e];
  }
  if (length === Infinity) return { points: [b], length };
  const points = [...start, nodes[i]];
  while (i !== end) points.push(nodes[i = first[i][end]]);
  return { points: [...points, b], length: length + distance(from, a) };
}

export const pathLength = (room, radius, from, to) => findPath(planOf(room, radius), from, to).length;

/** The next point to walk to on the way from `from` to `to`. */
export function nextPoint(room, radius, from, to) {
  const { points } = findPath(planOf(room, radius), from, to);
  return points.find(p => distance(p, from) >= ARRIVED) ?? points.at(-1);
}

/** Can the body walk straight from a to b? */
export function straight(room, radius, a, b) {
  const plan = planOf(room, radius);
  return isOpen(plan, clearPoint(plan, a), clearPoint(plan, b));
}

/** A random spot that the body can walk to, inside the box if one is given. Null if a few tries find none. */
export function randomSpot(state, room, radius, [x0, y0, x1, y1] = [0, 0, ...room.size]) {
  const plan = planOf(room, radius);
  for (let i = 0; i < 12; i++) {
    const p = [x0 + (x1 - x0) * random(state), y0 + (y1 - y0) * random(state)];
    if (isFree(plan, p) && findPath(plan, plan.nodes[0], p).length < Infinity) return p;
  }
  return null;
}
