/**
 * The rules of NEBELQUELL. `createGame` makes a new game, `step` advances it by one fixed step and returns the events.
 * The state is plain JSON and also the save file. The world never changes.
 *
 * The state holds a few fields beyond the typedefs in types.js. They are private to the rules:
 *   state     question: which one of the guest book is being asked, only in mode sign
 *   player    action, safe, struggle, spin, spun, target, byHand, raised, stride, fetching
 *   enemies   rest, unseen, poise, stride, think, way, waking, risen, shoved, caught
 *   stalker   door, wait, calm, toll, goal, unseen, rest, stride, think, way
 *   companion moving, stride, think, way
 */
import { runEffects, stoveCommand } from './brewing.js';
import { emit, setMode } from './bus.js';
import { doorOf } from './building.js';
import { cameraFor, updateCamera } from './camera.js';
import { afterDialogue, clockCommand, runPipes } from './clock.js';
import { updateCompanion } from './companion.js';
import { difficultyOf } from './difficulty.js';
import { callLift, runTransition } from './doors.js';
import { hasNotebook, newCase } from './evidence.js';
import { cue, startFinale, updateFinale } from './finale.js';
import { bookCommand } from './guestbook.js';
import { dial } from './dial.js';
import { updateHints } from './hints.js';
import { runTriggers, updatePrompt } from './interact.js';
import { inventoryCommand, storageCommand } from './inventory.js';
import { notebookCommand, openNotebook, remember, teach, updateNotebook } from './notebook.js';
import { updateOlivia } from './olivia.js';
import { updatePlayer } from './player.js';
import { puzzleCommand } from './puzzles.js';
import { turnRadio } from './radio.js';
import { updateStalker } from './rounds.js';
import { comeIn } from './stalker.js';
import { isGuilty, spawnSteeped, updateSteeped } from './steeped.js';
import { nextLine, runSubtitles } from './story.js';
import { updateSupplies } from './supplies.js';
import { INVENTORY_SLOTS, STATE_VERSION, STILL_MODES } from './types.js';
import { keepApart } from './walk.js';

export { currentGoal } from './story.js';

/** difficulty: a key of DIFFICULTIES in difficulty.js; without one the night is a relaxed one. */
export function createGame(world, seed, difficulty = difficultyOf({})) {
  const { start, companion, puzzles } = world, room = world.rooms[start.room];
  const doors = Object.values(world.rooms).flatMap(r => r.doors);
  const pockets = Array.from({ length: INVENTORY_SLOTS }, (_, i) => (start.inventory[i] ? { ...start.inventory[i] } : null));
  const state = {
    version: STATE_VERSION, difficulty, rngState: seed >>> 0, time: 0, mode: 'play', room: start.room,
    camera: cameraFor(room, start.pos, room.cameras[0].id), music: room.music,
    player: {
      pos: [...start.pos], yaw: start.yaw, hp: world.player.hp, anim: 'idle', animTime: 0,
      weapon: start.inventory[0].type, aim: null, busy: 0, heldBy: null,
      action: null, safe: 0, struggle: 0, spin: 0, spun: false, target: null, byHand: false, raised: 0, stride: 0,
    },
    companion: {
      room: companion.room, pos: [...companion.pos], yaw: companion.yaw, anim: 'wait', animTime: 0, state: 'captive',
      moving: false, stride: 0, think: 0, way: null,
    },
    enemies: [],
    stalker: {
      phase: 'absent', room: null, pos: [0, 0], yaw: 0, stagger: 0, state: 'idle',
      anim: 'idle', animTime: 0, timer: 0, door: null, wait: 0, calm: 0, toll: 0, goal: null, unseen: 0, rest: 0, stride: 0, think: 0,
      way: null,
    },
    inventory: pockets, storage: [], keyItems: [], notes: [], visited: [start.room], flags: {}, taken: {},
    doors: Object.fromEntries(doors.map(d => [d.id, d.lock === null])),
    puzzles: Object.fromEntries(Object.keys(puzzles).map(id => [id, { values: [...puzzles[id].start], solved: false }])),
    prompt: null, transition: null, dialogue: null, subtitles: null, note: null, puzzle: null, finale: null, ending: null,
    case: newCase(world, seed), journal: [], notebook: { fresh: [], struck: [] },
  };
  spawnSteeped(world, state, null);
  return state;
}

/** What one step does in each mode. */
const RUN = {
  play,
  door(g) {
    runSubtitles(g);
    runTransition(g);
  },
  dialogue(g) {
    if (g.input.ui?.cmd === 'next') nextLine(g);
  },
  note(g) {
    if (g.input.ui?.cmd !== 'close') return;
    g.state.note = null;
    setMode(g, 'play');
  },
  puzzle: g => g.input.ui && puzzleCommand(g, g.input.ui),
  inventory: g => g.input.ui && inventoryCommand(g, g.input.ui),
  storage: g => g.input.ui && storageCommand(g, g.input.ui),
  stove: g => g.input.ui && stoveCommand(g, g.input.ui),
  notebook: g => g.input.ui && notebookCommand(g, g.input.ui),
  accuse: g => g.input.ui && clockCommand(g, g.input.ui),
  sign: g => g.input.ui && bookCommand(g, g.input.ui),
  ending() {},
  dead() {},
};

export function step(world, state, input, dt) {
  const g = { world, state, input, dt, events: [], noise: 0 };
  remember(world, state);
  RUN[state.mode](g);
  for (const event of [...g.events]) ON[event.type]?.(g, event);
  if (state.mode === 'play') updateCamera(g);
  updatePrompt(g);
  updateNotebook(g);
  teach(g);
  updateHints(g);
  updateMusic(g);
  playClips(g);
  updateOlivia(g);
  return g.events;
}

function play(g) {
  const { state, input } = g;
  if (input.ui?.cmd === 'inventory' && !state.player.heldBy) return setMode(g, 'inventory');
  if (input.ui?.cmd === 'notebook' && !state.player.heldBy && hasNotebook(state)) return openNotebook(g);
  if (input.ui?.cmd === 'radio') turnRadio(g, !state.radio);
  state.time += g.dt;
  for (const run of [updatePlayer, updateSteeped, updateStalker, updateCompanion, keepApart, runEffects, runTriggers,
    callLift, dial, runSubtitles, updateFinale, updateSupplies, runPipes]) {
    run(g);
    if (state.mode !== 'play') return;
  }
}

/** Flags that start something bigger, by the names used in the world data. */
const ON_FLAG = {
  fuse_taken: g => comeIn(g, doorOf(g.world, g.world.stalker.intro.door), 'chase'),
  rescued: g => Object.assign(g.state.companion, { state: 'follow', way: null }),
  car_started: startFinale,
};

/** Events of a step after which the rules have something more to do. */
const ON = {
  flag: (g, { flag }) => ON_FLAG[flag]?.(g),
  dialogue: cue,
  dialogue_end: (g, { id }) => afterDialogue(g, id),
};

function wantedMusic({ rooms }, { mode, ending, enemies, finale, flags, stalker, room }) {
  if (mode === 'dead') return 'mus_dead';
  if (ending) return `mus_${ending}`;
  if (flags.case_solved && mode !== 'dialogue' && enemies.some(e => isGuilty(e) && e.room === room && e.state !== 'dead' && !e.caught)) return 'mus_guilty';
  if (finale) return 'mus_finale';
  if (stalker.phase !== 'absent' && stalker.room === room && stalker.state !== 'stunned') return 'mus_chase';
  return rooms[room].music;
}

function updateMusic(g) {
  const track = wantedMusic(g.world, g.state);
  if (track === g.state.music) return;
  g.state.music = track;
  emit(g, 'music', { track });
}

/** Clips run on while the world does; in dialogues only those of the main characters, and at the end also those of whoever dances. */
function playClips({ state, dt }) {
  const { mode, room, player, companion, stalker, enemies, ending } = state;
  if (STILL_MODES.includes(mode)) return;
  for (const actor of [player, companion, stalker]) actor.animTime += dt;
  if (['play', 'door'].includes(mode) || ending) for (const e of enemies) if (e.room === room) e.animTime += dt;
}
