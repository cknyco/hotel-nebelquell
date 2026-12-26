/** Starts the game: loads the world, connects rules, picture, sound and interface, and runs the clock. */
import { createAudio } from './audio.js';
import { createCloseup } from './closeup.js';
import { createGamepads, IDLE } from './gamepad.js';
import { createGuard } from './guard.js';
import { loadTexts, pickLanguage, speak, t } from './i18n.js';
import { createInput, REST } from './input.js';
import { createPhone } from './phone.js';
import { createPace, levelFor } from './quality.js';
import { loadSettings, saves, storeSettings } from './save.js';
import { createGame, step } from './sim/game.js';
import { askHelp } from './sim/help.js';
import { STEP } from './sim/types.js';
import { createDarkness } from './ui/darkness.js';
import { createFingers } from './touch.js';
import { createUI } from './ui/index.js';
import { DEFAULT_SETTINGS } from './ui/settings.js';
import { listenToFingers } from './ui/touchpad.js';
import { createRenderer, snapshot } from './view/renderer.js';

const LONGEST_FRAME = 0.1;   // after a hitch the game slows down instead of jumping
const UNDER_WORDS = 0.55;    // how loud the music is while the introduction is read

const canvas = document.getElementById('game'), root = document.getElementById('ui'), guard = createGuard();
const world = await (await fetch('data/world.json')).json();
const settings = loadSettings(DEFAULT_SETTINGS);
settings.language = pickLanguage(settings.language);
await loadTexts(world);
speak(settings.language);
const pads = createGamepads({ onLost: () => { if (state?.mode === 'door') alone = true; else ui.pause(state); } });
const fingers = createFingers({ zoneAt: (x, y) => ui.zoneAt(x, y), onCommand: (name) => ui.press(name) });
const input = createInput(pads, { ...settings.keys }, fingers);

const level = levelFor(settings.quality), pace = createPace((lines) => fit({ lines }));

let state = null, before = null, now = null;   // the game, and what it looked like in the last two steps
let alone = false;                             // the controller went away while a door opened: he stops behind it
let song = 'off';                              // what the radio in room 22 plays, by the states of audio.song()
let audio = null, renderer = null, pending = 0, last = performance.now(), loading = true;

const ACTIONS = {
  new: ({ difficulty }) => begin(createGame(world, crypto.getRandomValues(new Uint32Array(1))[0], difficulty)),
  continue: () => begin(saves.latest()),
  load({ slot }) {
    const taken = saves.load(slot);
    guard('save', () => saves.goOnFrom(slot));
    begin(taken);
  },
  save: ({ slot }) => saves.save(slot, state),
  setting({ key }) {
    if (key === 'language') speak(settings.language);
    if (key === 'fullScreen') phone.fill(settings.fullScreen);
    if (key === 'quality') fit(levelFor(settings.quality));
    audio.setVolumes();
    guard('save', () => storeSettings(settings));
  },
  difficulty({ value }) {
    state.difficulty = value;
    if (state.visited.length > 1) guard('save', () => saves.setDifficulty(value));   // before its first door nothing of this night is saved
  },
  help: ({ id }) => askHelp(state, id),
  ui: ({ ui: command }) => input.send(command),
  sound: ({ name, gain }) => (LOOPS[name.slice(0, 4)] ?? ((one) => audio.play(one, { gain })))(name),
  /** Their songs, see ui/song.js. 'game': with "Live stream" on, the music of the game takes their place at once, as it does when a song cannot be heard. */
  song({ state: how, track, dance }) {
    renderer.dance(dance);
    const instead = how === 'game' || how === 'fallback';
    song = instead && track !== RADIO.track ? 'off' : instead ? 'fallback' : how;
    tune();
    if (instead && track !== RADIO.track) audio.music(track);       // on the terrace no radio stands
  },
  prepare: () => { phone.begin(); renderer.preload(world.start.room); },
  score: ({ music, ambience, level = UNDER_WORDS }) => { audio.music(music, level); audio.ambience(ambience); },
  title: showTitle,
};
const darkness = createDarkness(root, canvas, rebuild);
const closeup = createCloseup(root, pads, settings);
/** While a picture is shown from near by, the buttons are not meant for the interface. */
const uiPads = Object.create(pads, { read: { value: () => (closeup.open ? IDLE : pads.read()) } });
const ui = createUI(root, { world, settings, saves, pads: uiPads, fingers, onAction: (action) => ACTIONS[action.type](action) });
const phone = createPhone({ touching: ui.touching, settings });
const begin = (next) => { phone.begin(); start(next); };

/** Sounds of the interface that go on: the terrace and the train. */
const LOOPS = { mus_: (name) => audio.music(name), amb_: (name) => audio.ambience(name) };
/** Once more after a change of the camera: the radio is heard from where it stands. */
const RADIO = { track: 'mus_ours', pos: Object.values(world.rooms).flatMap(({ interact }) => interact).find(({ data }) => data.song).pos };
const tune = () => audio.song(song, state && { pos: RADIO.pos, camera: renderer.cameraOf(state), player: state.player });

/** The browser had taken the picture away and has given it back empty: everything for it once more, and the room in which he is. */
async function rebuild() {
  renderer = createRenderer(canvas, world, settings, level);
  fit();
  if (!state) return;
  await loadRoom(state.room, true);
  renderer.enter(state);
  before = now = snapshot(state);
}
/** Until its pictures are there, also if the picture has been made anew meanwhile. begun: see preload() in renderer.js. */
async function loadRoom(room, begun) {
  for (let one = null; one !== renderer;) await (one = renderer).preload(room, begun);
}

/** For a night that has not turned it off itself. */
const radioOff = () => ui.handle({ type: 'radio', on: false }, state);

function showTitle() {
  radioOff();
  state = null;
  audio.asleep(false);
  audio.music('mus_title');
  audio.ambience(null);
}

/** Takes up a new or saved game as soon as its room is loaded. Their song is off until he turns it on again. */
async function start(next) {
  radioOff();
  loading = true;
  ui.show('loading');
  await loadRoom(next.room, next.visited.length > 1).catch(dark);
  state = next;
  delete state.radio;
  renderer.enter(state);
  before = now = snapshot(state);
  audio.asleep(Boolean(state.flags.case_solved));
  audio.music(state.music);
  audio.ambience(world.rooms[state.room].ambience);
  loading = false;
  pending = 0;
  input.forget();
  ui.show('game', state);
}

/** Picture, sound, saves and interface each hear of it, whatever becomes of the others. */
function handle(event) {
  guard('picture', () => {
    if (event.type === 'room') {
      renderer.preload(event.room);
      renderer.enter(state);
    }
    renderer.handle(event, state);
  });
  guard('sound', () => {
    if (event.type === 'room') audio.ambience(world.rooms[event.room].ambience);
    if (event.type === 'sound') audio.play(event.name, { ...event, camera: renderer.cameraOf(state), player: state.player });
    if (event.type === 'music') audio.music(event.track);
    if (event.type === 'camera' && song !== 'off') tune();
  });
  guard('save', () => {
    if (event.type === 'mode' && event.from === 'door') saves.auto(state);
    if (event.type === 'keep') saves.auto(event.state);
    if (event.type === 'ending') saves.finished(event.ending);
  });
  guard('interface', () => {
    if (event.picture) closeup.show(event.picture, event.text);
    else ui.handle(event, state);
    if (event.type === 'mode' && event.from === 'door' && alone) { alone = false; if (!pads.current) ui.pause(state); }
  });
}

function advance(given) {
  const events = step(world, state, { ...given, hints: settings.hints }, STEP);
  before = now;
  now = snapshot(state);
  events.forEach(handle);
}

function tick(time) {
  requestAnimationFrame(tick);
  const dt = Math.min((time - last) / 1000, LONGEST_FRAME);
  last = time;
  if (darkness.covers(Boolean(state) && state.mode !== 'ending')) return input.forget();
  guard('closeup', () => closeup.poll());
  const covered = ui.isBlocking() || closeup.open;
  guard('interface', () => ui.update(state, dt));
  phone.sync(ui.isRunning());
  if (audio.context.state === 'suspended' && !document.hidden && navigator.userActivation?.hasBeenActive) audio.wake();   // a controller sends no event
  if (!state || loading || !renderer.ready(state.room)) return;
  const frozen = covered || ui.isBlocking() || closeup.open;   // a frame longer: the button that closed a screen is not meant for the game
  if (frozen) input.forget(); else pending += dt;
  for (; pending >= STEP && renderer.ready(state.room); pending -= STEP) {
    guard('rules', () => advance(input.read({ controls: settings.controls, camera: renderer.cameraOf(state), yaw: state.player.yaw, player: state.player }, state.mode !== 'play')));
  }
  if (!level.neighbours) pace(frozen ? 0 : dt, level);        // before the picture: another size empties the canvas
  if (renderer.ready(state.room)) guard('picture', () => renderer.draw(state, before, now, Math.min(pending / STEP, 1), frozen ? 0 : dt));
}

/** style.css keeps the picture at 16:9 in any window; here it gets as many pixels as the screen has there. change: of the level. */
function fit(change = {}) {
  Object.assign(level, change);
  const { width, height } = canvas.getBoundingClientRect();
  renderer.resize(Math.round(width * devicePixelRatio), Math.round(height * devicePixelRatio));
  ui.resize();
}

function dark(error) {
  root.textContent = t('The house stays dark: {message}', { message: t(error.message) });
  throw error;
}

ui.show('loading');
try {
  audio = await createAudio(settings, level);              // only the list of the sounds; everything large comes after the title
  renderer = createRenderer(canvas, world, settings, level);
} catch (error) { dark(error); }
fit();
addEventListener('resize', () => fit());
for (const gesture of ['pointerdown', 'keydown', 'pointerup', 'touchend']) addEventListener(gesture, audio.wake, { capture: true });    // a finger counts when it is lifted
listenToFingers(fingers, ui.playing);
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) return audio.wake();
  audio.sleep();
  ui.pause(state);
});
showTitle();
ui.show('title');
requestAnimationFrame(tick);
renderer.preload((saves.latest() ?? world.start).room);      // while he reads the title

/** For automated tests: step({move: 1}, 60) walks for a second and draws once, also in a hidden tab. */
window.__game = {
  world, input, start, audio, ui, phone,
  get renderer() { return renderer; },
  get state() { return state; },
  step(given = {}, count = 1) {
    for (let i = 0; i < count; i++) advance({ ...REST, ...given });
    ui.update(state, count * STEP);
    if (renderer.ready(state.room)) renderer.draw(state, before, now, 1, STEP);
    return state;
  },
};
