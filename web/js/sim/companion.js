/** Christoph: waits at the spring, follows Jhon without getting in his way, and works the desk in the finale. */
import { roomOf, setAnim } from './bus.js';
import { ahead, distance, settle, turnTo } from './geometry.js';
import { travel } from './walk.js';

const START = 0.5;              // he sets off when Jhon is this much further away than he likes
const HURRY = 1.1;              // and runs when it is this much
const TURN = 5;
const BESIDE = { back: 0.45, side: 0.65 };  // where he stands after a door, seen from Jhon

/** He comes through the door with Jhon. */
export function bringAlong(g, entry) {
  const { world, state: { companion, room } } = g, { radius } = world.companion;
  if (companion.state !== 'follow') return;
  const behind = ahead(entry.pos, entry.yaw, BESIDE.back);
  const spots = [-1, 1].map(side =>
    settle(roomOf(g), ahead(behind, entry.yaw + side * Math.PI / 2, BESIDE.side), radius));
  Object.assign(companion, { room, pos: spots[0] ?? spots[1], yaw: entry.yaw, way: null, moving: false });
  setAnim(companion, 'idle');
}

export function updateCompanion(g) {
  const { world, state } = g, { companion, player, finale } = state;
  if (companion.state === 'captive') return setAnim(companion, 'wait');
  if (companion.state === 'panel') return goAndFace(g, world.finale.panelPos, world.finale.panelYaw);
  if (finale) {                                             // the car is ready: he waits at its door
    const board = roomOf(g).interact.find(i => i.kind === 'board');
    return goAndFace(g, [board.pos[0] + 0.7, board.pos[1] - 0.5], Math.PI / 2);
  }
  const d = distance(companion.pos, player.pos), { followDistance } = world.companion;
  if (d > followDistance + START) companion.moving = true;
  if (d < followDistance) companion.moving = false;
  if (companion.moving) return walk(g, player.pos, d > followDistance + HURRY || player.anim === 'run');
  setAnim(companion, 'idle');
}

function goAndFace(g, pos, yaw) {
  const { companion, player } = g.state, d = distance(companion.pos, pos), taken = distance(player.pos, pos) < 0.6;
  if (d > (taken ? 0.8 : 0.12)) return walk(g, pos, d > 1.5);
  companion.yaw = turnTo(companion.yaw, yaw, TURN * g.dt);
  setAnim(companion, 'idle');
}

function walk(g, target, hurry) {
  const { world: { companion: def }, state: { companion } } = g;
  setAnim(companion, hurry ? 'run' : 'walk');
  const step = { name: `step_${roomOf(g).surface}`, gain: 0.25, stride: hurry ? 1.15 : 0.72 };
  travel(g, companion, def.radius, target, { speed: hurry ? def.run : def.walk, turn: TURN }, step);
}
