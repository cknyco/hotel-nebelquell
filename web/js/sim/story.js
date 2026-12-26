/** Flags, effects, goals and everything that is said. */
import { emit, setAnim, setMode, sound } from './bus.js';
import { give } from './inventory.js';
import { SUBTITLE_SECONDS } from './types.js';

/** Do all flags of a condition hold? "!name" asks for a flag that is not set. */
export const holds = (state, when) =>
  when.every(flag => (flag[0] === '!' ? !state.flags[flag.slice(1)] : Boolean(state.flags[flag])));

export function currentGoal(world, state) {
  const met = world.goals.findLastIndex(goal => state.flags[goal.until]);
  return world.goals[Math.min(met + 1, world.goals.length - 1)];
}

export function setFlag(g, flag) {
  const { world, state } = g;
  if (state.flags[flag]) return;
  const before = currentGoal(world, state);
  state.flags[flag] = true;
  emit(g, 'flag', { flag });
  const goal = currentGoal(world, state);
  if (goal !== before) emit(g, 'goal', { text: goal.text });
}

export function applyEffect(g, { takes = [], gives = [], sets = [], sound: name, dialogue }) {
  const { state } = g;
  state.keyItems = state.keyItems.filter(item => !takes.includes(item));
  for (const { type, count } of gives) give(g, type, count, null);
  for (const flag of sets) setFlag(g, flag);
  if (name) sound(g, name);
  if (dialogue) startDialogue(g, dialogue);
}

/** Everyone a dialogue can place or animate, by the name used in the world data. Christoph only if he is in the room. */
const actors = ({ room, player, companion, stalker, enemies }) => ({
  jhon: player, christoph: companion.room === room ? companion : {}, glocke: stalker, guilty: enemies.find(e => e.type === 'guilty') ?? {},
});

export function startDialogue(g, id) {
  const { world, state } = g, { pause, stage = {}, camera } = world.dialogue[id];
  if (!pause) {
    state.subtitles = { id, line: 0, t: 0 };
    return subtitle(g);
  }
  state.subtitles = null;
  state.dialogue = { id, line: 0 };
  for (const [who, [x, y, yaw]] of Object.entries(stage)) Object.assign(actors(state)[who], { pos: [x, y], yaw });
  setAnim(state.player, 'idle');
  if (state.companion.state !== 'captive') setAnim(state.companion, 'idle');
  if (camera && camera !== state.camera) {
    state.camera = camera;
    emit(g, 'camera', { camera });
  }
  setMode(g, 'dialogue');
  speak(g);
}

function speak(g) {
  const { world, state } = g, { id, line } = state.dialogue;
  for (const [who, clip] of Object.entries(world.dialogue[id].lines[line].anims ?? {})) {
    setAnim(actors(state)[who], clip);
  }
  emit(g, 'dialogue', { id, line });
}

/** Mode dialogue: the command `next` turns to the next line. */
export function nextLine(g) {
  const { world, state } = g, { id } = state.dialogue;
  if (++state.dialogue.line < world.dialogue[id].lines.length) return speak(g);
  state.dialogue = null;
  emit(g, 'dialogue_end', { id });
  if (!state.ending) return setMode(g, 'play');
  setMode(g, 'ending');
  emit(g, 'ending', { ending: state.ending });
}

function subtitle(g) {
  const { id, line } = g.state.subtitles, { who, portrait, text } = g.world.dialogue[id].lines[line];
  emit(g, 'subtitle', { who, portrait, text, seconds: SUBTITLE_SECONDS });
}

export function runSubtitles(g) {
  const { subtitles } = g.state;
  if (!subtitles) return;
  subtitles.t += g.dt;
  if (subtitles.t < SUBTITLE_SECONDS) return;
  subtitles.t = 0;
  if (++subtitles.line < g.world.dialogue[subtitles.id].lines.length) subtitle(g);
  else g.state.subtitles = null;
}
