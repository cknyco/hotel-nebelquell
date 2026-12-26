/**
 * Which button the player has to hear about now. A hint comes the first time its moment is there and goes a moment after the
 * thing has been done, or after some seconds. Then it is over for this game. What he does before its hint came needs none.
 *
 * state.hints = {now: 'walk' | null, left: seconds it still stays, pause: seconds until the next, over: ['walk', ...]}.
 * Games saved before there were hints get the field with their first step. The words are in ui/hints.js.
 */
import { thingsIn } from './building.js';
import { roomOf } from './bus.js';
import { distance, sees } from './geometry.js';
import { countOf, slotOf } from './inventory.js';

const SECONDS = 9;              // the longest that one stays
const AFTERWARDS = 1.5;         // once it is done
const PAUSE = 2.5;              // between two of them
const IN_VIEW = 3;              // metres to a thing he could take
const THREAT = 5;               // metres to a Steeped that comes for him
const HURT = 0.6;               // share of his health
const LOW = 0.25;               // share of a full magazine

const gun = ({ world, state: { player } }) => world.items[player.weapon]?.weapon.ammo ?? null;
const happened = (g, type) => g.events.some(e => e.type === type);
const over = ({ state }, hint) => state.hints.over.includes(hint);

/** The most pressing one first. urgent: it does not wait for the pause, for a remark that is being made or for another hint.
 */
export const HINTS = {
  free: {
    urgent: true,
    when: g => g.state.player.heldBy,
    done: g => happened(g, 'player_free'),
  },
  fire: {
    urgent: true,
    when: g => gun(g) && (g.state.player.aim !== null || threatened(g)),
    done: g => gun(g) && happened(g, 'shot'),
  },
  heal: {
    when: ({ world, state }) => state.player.hp <= HURT * world.player.hp
      && state.inventory.some(slot => world.items[slot?.type]?.kind === 'heal'),
    done: g => happened(g, 'heal'),
  },
  reload: {
    when: g => gun(g) && slotOf(g.state, g.state.player.weapon)?.loaded <= LOW * g.world.items[g.state.player.weapon].weapon.mag
      && countOf(g.state, gun(g)) > 0,
    done: g => happened(g, 'reload'),
  },
  aim: {
    when: gun,
    done: g => gun(g) && g.state.player.aim !== null,
  },
  walk: {
    when: () => true,
    done: g => Math.abs(g.input.move) > 0.1,
  },
  take: {
    when: g => over(g, 'walk') && thingsIn(g.world, g.state, g.state.room).some(i => distance(i.pos, g.state.player.pos) < IN_VIEW),
    done: g => g.events.some(e => e.type === 'pickup' && e.id),
  },
  run: {
    when: g => over(g, 'walk') && g.input.move > 0.1 && g.state.player.hp >= g.world.player.limpBelow,
    done: g => g.state.player.anim === 'run',
  },
  pockets: {
    when: g => over(g, 'take'),
    done: g => g.state.mode === 'inventory',
  },
};

/** Nobody is after him. */
const QUIET = ['dormant', 'idle', 'dead'];
export function isCalm({ state: { enemies, finale, player, room, stalker } }) {
  return !finale && !player.heldBy && player.aim === null && !(stalker.phase !== 'absent' && stalker.room === room)
    && enemies.every(e => e.room !== room || QUIET.includes(e.state));
}

function threatened(g) {
  const { state: { enemies, player, room } } = g;
  return enemies.some(e => e.room === room && e.state === 'chase' && distance(e.pos, player.pos) < THREAT
    && sees(roomOf(g), player.pos, e.pos));
}

export function updateHints(g) {
  const { state, input, dt } = g;
  const hints = state.hints ??= { now: null, left: 0, pause: 0, over: [] };
  if (!HINTS[hints.now]) hints.now = null;                 // a save may hold one that there is no more
  for (const [name, { done }] of Object.entries(HINTS)) {
    if (over(g, name) || !done(g)) continue;
    hints.over.push(name);
    if (hints.now === name) hints.left = Math.min(hints.left, AFTERWARDS);
  }
  if (input.hints === false) hints.now = null;
  if (state.mode !== 'play' || input.hints === false) return;

  const talking = Boolean(state.subtitles), waits = ({ urgent }) => talking && !urgent;
  const next = Object.keys(HINTS).find(name => !over(g, name) && !waits(HINTS[name]) && (HINTS[name].urgent || hints.pause === 0)
    && HINTS[name].when(g));
  if (hints.now && !(next && HINTS[next].urgent && next !== hints.now)) {
    hints.left -= dt;
    if (waits(HINTS[hints.now])) hints.now = null;                      // it comes again afterwards
    else if (hints.left <= 0) finish(hints);
    return;
  }
  hints.pause = Math.max(0, hints.pause - dt);
  if (next) Object.assign(hints, { now: next, left: SECONDS });
}

function finish(hints) {
  if (!hints.over.includes(hints.now)) hints.over.push(hints.now);
  Object.assign(hints, { now: null, pause: PAUSE });
}
