/**
 * The house telephone in the porter's office can be dialled, and nothing on the screen says so: two presses of "use", a pause, two presses,
 * while no other thing is within reach. Two, two is room 22. Somebody picks up. world.json: the telephone with data.dials.
 *
 * state.dial = {presses: [seconds of play], at: when it was answered or null, next: which part of ANSWER comes next}. Optional; it is there only while
 * he stands at the telephone.
 */
import { lift, roomOf, sound } from './bus.js';
import { distance } from './geometry.js';
import { startDialogue } from './story.js';

const QUICK = 0.6;                  // seconds: two presses that are one digit
const PAUSE = 3;                    // the longest pause between the digits
/** Seconds after the last press, sound, loudness. The far end of the line is quiet. */
const ANSWER = [
  [0.8, 'phone_ring', 0.22], [4.2, 'phone_ring', 0.22], [7.4, 'phone_pickup', 0.6],
  [8.6, 'olivia_sigh', 0.3],
  ...[10, 10.14, 10.28, 10.42, 10.9, 11.04, 11.18, 11.32].map((at) => [at, 'step_olivia_wood', 0.5]), [11.4, 'olivia_tag', 0.4],
  [12.6, 'olivia_sigh', 0.9], [14.6, 'phone_pickup', 0.6],
];
const LINE = 15.4;                  // then he says what he makes of it

/** Were the last four presses two and two? */
function isTwoTwo(presses) {
  const [a, b, c, d] = presses.slice(-4);
  return d !== undefined && b - a < QUICK && c - b >= QUICK && c - b < PAUSE && d - c < QUICK;
}

export function dial(g) {
  const { state, input } = g, phone = roomOf(g).interact.find(({ data }) => data.dials);
  if (!phone || distance(state.player.pos, phone.pos) > phone.radius) { delete state.dial; return; }
  const { pos, data } = phone, here = lift(pos, pos[2]);
  if (state.dial?.at == null) {
    if (!input.use || state.prompt || state.subtitles) return;
    const own = state.dial ??= { presses: [], at: null, next: 0 };
    own.presses.push(state.time);
    sound(g, 'safe_dial', here, 0.5);
    if (isTwoTwo(own.presses)) own.at = state.time;
    return;
  }
  const { dial: own } = state, since = state.time - own.at;
  for (; ANSWER[own.next]?.[0] <= since; own.next++) sound(g, ANSWER[own.next][1], here, ANSWER[own.next][2]);
  if (since < LINE) return;
  delete state.dial;
  startDialogue(g, data.dials.dialogue);
}
