/** The two sheets of the floor plan, chalk on slate, drawn room by room as Jhon gets to know the house. North is up. */
import { t } from '../i18n.js';
import { ACT2_ROOMS } from '../sim/types.js';
import { handLine, seeded } from './art.js';
import { isLocked } from './facts.js';

/**
 * The house as he has known it from the start, and the upper floor with the cellars under it once he has been up there.
 * at: rooms that would lie over others, or belong to the right half, where they are drawn. line: between the two halves; heads: over them, [x, text].
 */
export const SHEETS = [
  { id: 'house', name: 'Ground floor', holds: (id) => !ACT2_ROOMS.includes(id), at: { boiler: [51, 3.5], spring: [51.5, 17] }, box: [-12.5, -33.6, 78.5, 35],
    top: -30.5, line: 'M48.9-32V.5', heads: [[57, 'Below the house'], [33, 'The house']], north: [-10.5, -26] },
  { id: 'upper', name: 'Upper floor and cellars', holds: (id) => ACT2_ROOMS.includes(id), at: { tower: [-9.2, 10], laundry: [30.4, 4.6], winecellar: [42.2, 3.4] }, box: [-11.5, -25.2, 67.4, 28],
    top: -22.4, line: 'M28.2-24V1.8', heads: [[42, 'Below the house'], [16.5, 'Upper floor']], north: [0, -18.2] },
];
export const sheetOf = (room) => SHEETS.find(({ holds }) => holds(room));
/** The doors between two floors carry the same letter at both ends: [letter, room, room, metres from the first door into its room]. */
const STAIRS = [['A', 'treatment', 'boiler'], ['B', 'kitchen', 'boiler'], ['C', 'baths', 'spring'], ['D', 'lobby', 'corridor'], ['E', 'corridor', 'laundry'], ['F', 'kitchen', 'winecellar', -2.1]];

const origin = (world, id) => sheetOf(id).at[id] ?? world.rooms[id].plan.at;
const esc = (text) => text.replace(/[&<]/g, (c) => ({ '&': '&amp;', '<': '&lt;' }[c]));

/** Room outline with gaps where the doors are, in plan units with y already flipped. */
function outline([ox, oy], room, rnd) {
  const strokes = [];
  for (const [x0, y0, x1, y1] of room.walls) {
    const length = Math.hypot(x1 - x0, y1 - y0);
    const [ux, uy] = [(x1 - x0) / length, (y1 - y0) / length];
    const gaps = room.doors.map((door) => {
      const [px, py] = [door.pos[0] - x0, door.pos[1] - y0];
      const along = px * ux + py * uy;
      return Math.abs(px * uy - py * ux) < 0.01 ? [along - door.width / 2, along + door.width / 2] : null;
    }).filter(Boolean).sort((a, b) => a[0] - b[0]);
    let from = 0;
    for (const [a, b] of [...gaps, [length, length]]) {
      if (a > from) {
        const p = [ox + x0 + ux * from, -(oy + y0 + uy * from), ox + x0 + ux * a, -(oy + y0 + uy * a)];
        strokes.push(handLine(...p, rnd), handLine(...p, rnd, 0.18));
      }
      from = b;
    }
  }
  return strokes.join('');
}

function hatching([ox, oy], [w, d], rnd) {
  let path = '';
  for (let t = 1.1; t < w + d; t += 0.95) {
    path += handLine(ox + Math.max(0, t - d), -(oy + Math.min(t, d)), ox + Math.min(t, w), -(oy + Math.max(0, t - w)), rnd, 0.1);
  }
  return path;
}

/** Metres by which a name stands lower, clear of the padlock beside it. */
const LOWER = { cardroom: 1.7 };
function label(world, id) {
  const room = world.rooms[id];
  const [ox, oy] = origin(world, id);
  const [w, d] = room.size;
  const words = room.name.split(/(?<! del?) (?=(?:del? )?\S+$)/);
  const lines = room.name.length * 0.72 > w && words.length > 1 ? words : [room.name];
  return lines.map((line, i) => `<text x="${ox + w / 2}" y="${-(oy + d * 0.66) + 0.5 + (LOWER[id] ?? 0) + (i - (lines.length - 1) / 2) * 1.5}">${esc(line)}</text>`).join('');
}

function doorMark(world, state, id, door) {
  const [ox, oy] = origin(world, id);
  const [x, y] = [ox + door.pos[0], -(oy + door.pos[1])];
  const half = door.width / 2;
  const upright = Math.abs(Math.cos(door.yaw)) > 0.5;
  const bar = upright ? `M${x} ${y - half}V${y + half}` : `M${x - half} ${y}H${x + half}`;
  if (!isLocked(state, door)) return `<path class="m-open" d="${bar}"/>`;
  return `<path class="m-shut" d="${bar}"/><g class="m-lock" transform="translate(${x} ${y})"><circle r="1.15"/>
    <path class="m-body" d="M-.62-.1H.62V.72H-.62z"/><path class="m-shackle" d="M-.36-.1v-.3a.36.36 0 0 1 .72 0v.3"/></g>`;
}

function stairMark(world, letter, id, to, away = 1.7) {
  const door = world.rooms[id].doors.find((d) => d.to === to);
  const [ox, oy] = origin(world, id);
  const x = ox + door.pos[0] + Math.cos(door.yaw) * away;
  const y = -(oy + door.pos[1] + Math.sin(door.yaw) * away);
  return `<text class="m-stair" x="${x}" y="${y + 0.45}">${letter}</text>`;
}

/** The room of the present goal has a yellow frame. */
function goalMark(world, id) {
  const [ox, oy] = origin(world, id), [w, d] = world.rooms[id].size;
  return `<rect class="m-goal" x="${ox - 0.5}" y="${-(oy + d) - 0.5}" width="${w + 1}" height="${d + 1}" rx=".5"/>`;
}

/** One sheet: {markup, locks: its locked doors}. known: the rooms he has been in, on any sheet; goal: the room of the goal. */
export function drawSheet(world, state, { id: sheet, holds, box, top, line, heads, north: [nx, ny] }, known, goal) {
  const rooms = known.filter(holds), upstairs = known.some((id) => ACT2_ROOMS.includes(id)), locks = [];
  const next = new Set(known.flatMap((id) => world.rooms[id].doors.map((d) => d.to)).filter((id) => id && holds(id) && !known.includes(id)));
  if (holds(goal) && !known.includes(goal)) next.add(goal);
  let markup = '';
  for (const id of next) {
    markup += `<path class="m-guess" d="${outline(origin(world, id), world.rooms[id], seeded(id.length * 91))}"/>`;
  }
  for (const id of rooms) {
    const room = world.rooms[id];
    const at = origin(world, id);
    const rnd = seeded([...id].reduce((sum, c) => sum * 31 + c.charCodeAt(0), 7));
    const [w, d] = room.size;
    const here = id === state.room;
    markup += `<g class="${here ? 'm-here' : ''}"><rect class="m-fill" x="${at[0]}" y="${-(at[1] + d)}" width="${w}" height="${d}"/>
        <path class="m-hatch" d="${hatching(at, room.size, rnd)}"/><path class="m-wall" d="${outline(at, room, rnd)}"/></g>`;
  }
  if (holds(goal)) markup += goalMark(world, goal) + (known.includes(goal) ? '' : label(world, goal));
  for (const id of rooms) {
    const { doors, interact } = world.rooms[id];
    markup += doors.map((door) => doorMark(world, state, id, door)).join('') + label(world, id);
    locks.push(...doors.filter((door) => isLocked(state, door)).map((door) => [id, door]));
    if (interact.some((i) => i.kind === 'save')) {
      const [ox, oy] = origin(world, id);
      markup += `<path class="m-safe" d="M${ox + 0.7} ${-(oy + 0.6)}h1.5v-.9h-1.5zM${ox + 2} ${-(oy + 1.5)}l.6-1"/>`;
    }
  }
  for (const [letter, one, other, away] of STAIRS) {
    if (!upstairs && ACT2_ROOMS.includes(other)) continue;
    if (rooms.includes(one)) markup += stairMark(world, letter, one, other, away);
    if (rooms.includes(other)) markup += stairMark(world, letter, other, one);
  }
  if (holds(state.room)) {
    const [ox, oy] = origin(world, state.room);
    const { pos, yaw } = state.player;
    markup += `<g class="m-you" transform="translate(${ox + pos[0]} ${-(oy + pos[1])}) rotate(${(-yaw * 180) / Math.PI})">
      <circle r="1.5"/><path d="M1.1 0L-.7.75L-.3 0L-.7-.75z"/></g>`;
  }
  markup += `<path class="m-divide" d="${line}"/>${heads.map(([x, text]) => `<text class="m-head" x="${x}" y="${top}">${t(text)}</text>`).join('')}
    <path class="m-north" d="M${nx} ${ny}v-4.5m-.8 1.1l.8-1.5l.8 1.5"/><text class="m-head" x="${nx}" y="${ny + 2}">N</text>`;
  return { box, sheet, markup, locks };
}
