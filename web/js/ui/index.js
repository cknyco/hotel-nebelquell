/**
 * Everything drawn over the game.
 *
 *   const ui = createUI(root, { world, settings, saves, pads, onAction });
 *   ui.show('title' | 'loading' | 'pause' | 'game', state)   'game' takes every screen away that the rules know nothing about; state: of a game that has just begun
 *   ui.pause(state)                                    the pause, if the game is running and nothing lies over it
 *   ui.handle(event, state)                            for each event that step() returned
 *   ui.update(state, dt)                               once per frame, always; state is null before the first game
 *   ui.isBlocking()                                    true while such a screen is up: do not step the rules then
 *   ui.zoneAt(x, y), ui.press(name)                    for touch.js: what a finger touches, and a tap on pockets, plan, notebook or pause
 *
 * settings: the live settings object (see DEFAULT_SETTINGS); changed here, then reported with {type:'setting'}.
 * pads: see gamepad.js. saves: {list(), before(), latest()} of save.js. list() gives the slots, each null or {savedAt: ms, state}.
 * onAction receives {type:'new', difficulty} {type:'difficulty', value} (of the running game) {type:'continue', again: at once, after he has died} {type:'load', slot} {type:'save', slot} {type:'setting', key, value}
 * {type:'help', id} (the help is open; with an id one step more of that task) {type:'ui', ui: Command} {type:'title'} (the running game or the introduction was left) {type:'sound', name, gain}
 * {type:'prepare'} (a new game will follow soon), {type:'score', music, ambience} (behind a page of the introduction)
 * and {type:'song', state: 'start' | 'playing' | 'fallback' | 'game' | 'off', track, dance} (one of their songs, see song.js: the music of the game fades
 * out at start or playing, and plays its own melody at fallback, after four seconds without sound from the player).
 */
import { FINGERS, hint } from '../prompts.js';
import { TEAS } from '../sim/brewing.js';
import { hasNotebook } from '../sim/evidence.js';
import { t } from '../i18n.js';
import { createAccuse } from './accuse.js';
import { stain } from './art.js';
import { createController } from './controller.js';
import { createDialogue } from './dialogue.js';
import { h } from './dom.js';
import { createEnding } from './endings.js';
import { createGuestBook } from './guestbook.js';
import { createHelp } from './help.js';
import { createHud } from './hud.js';
import { createIntro, firstRide, SECOND } from './intro.js';
import { createInventory } from './inventory.js';
import { createNav } from './nav.js';
import { createNight } from './night.js';
import { fetchPictures } from './pages.js';
import { createReader } from './notes.js';
import { createPuzzles } from './puzzles.js';
import { createSaves } from './saves.js';
import { createPause, createSettings } from './settings.js';
import { layOut } from './sketch.js';
import { createStorage } from './storage.js';
import { createSong, SONGS } from './song.js';
import { createTerrace } from './terrace.js';
import { besides } from './touchhud.js';
import { createTouchpad } from './touchpad.js';
import { createTrain } from './train.js';
import { createStove, effectText } from './stove.js';
import { createCredits, createGone, createLoading, createTitle } from './title.js';
import { createTurnSign } from './turnsign.js';

/** Screens that belong to a mode of the rules. All others are laid over the game by the interface itself. */
const MODE_SCREEN = { dialogue: 'dialogue', note: 'note', puzzle: 'puzzle', inventory: 'inventory', storage: 'storage', stove: 'stove', ending: 'ending', dead: 'gone',
  notebook: 'inventory', accuse: 'accuse', sign: 'guestbook' };
const COMPACT = 12.5;       // pixels of a rem, which grows with the window (base.css): below that it is a telephone, see touchscreens.css
const RESTING = ['title', 'night', 'credits', 'pause', 'settings', 'controller', 'load', 'save'];
const TURNING = 0.3;        // seconds in which the rules may change from one of the four pages to another while the screen stays up

export function createUI(root, { world, settings, saves, pads, fingers, onAction }) {
  let screens, hud, touchpad, turnSign;                     // see build()
  let state = null;
  let known = null;                     // the game that the messages on screen belong to
  let stack = [];                       // screens laid over the game, the last one on top
  let active = null;                    // name of the screen that is up, or null
  let wantedPart = 'pockets';           // where the inventory opens
  let turning = 0;
  let upright = false;                  // the sign that asks to turn the telephone is up: everything waits
  const covered = new Map();            // screen under another one -> the control that had the focus

  const cmd = (command) => onAction({ type: 'ui', ui: command });
  const sound = (name) => onAction({ type: 'sound', name });
  const act = (action) => {
    if (['new', 'load', 'continue'].includes(action.type)) lay([]);
    onAction(action);
    if (action.key === 'language') relabel();
    if (action.key === 'stream') song.setting();
  };
  const lay = (names) => { stack = names; covered.clear(); };
  const open = (name) => {
    if (active) covered.set(active, document.activeElement);
    stack.push(name);
    refresh();
  };
  const close = () => { sound('ui_back'); stack.pop(); refresh(); };
  const leaveMode = () => { sound('ui_back'); cmd({ cmd: 'close' }); };
  const toTitle = () => { homeward = false; song.stop(); song.forget(); lay(['title']); act({ type: 'title' }); refresh(); };
  const go = (name) => { lay([name]); refresh(); };
  const quiet = () => onAction({ type: 'score', music: null, ambience: null });
  /** After the ending midnight the credits have a song of theirs, and the way home follows: the train, then the terrace. Otherwise the title. */
  const credits = () => { go('credits'); if (homeward) song.credits(afterCredits); };
  const afterCredits = () => { if (homeward) onTheTrain(); else toTitle(); };
  const onTheTrain = () => { song.stop(true); go('train'); };
  /** The notebook has a mode of its own: from there to the pockets, or back, the rules close one and open the other. */
  const changePart = (part) => {
    turning = TURNING;
    cmd({ cmd: 'close' });
    cmd({ cmd: part === 'notebook' ? 'notebook' : 'inventory' });
  };
  const read = (ids) => { open('papers'); screens.papers.show(ids, close); };
  const tell = (after) => { open('intro'); screens.intro.show(after); };
  /** The first ride up: the film of the Night of the Masks, once; the rules tell it by the two arrival talks, which are not yet done. */
  const shown = new WeakSet();          // the games that have had the film: a pause or a return to the same game does not show it again
  const ride = () => { shown.add(state); open('intro'); screens.intro.show(() => { close(); act({ type: 'score', music: state.music, ambience: world.rooms[state.room].ambience }); }, SECOND); };
  const song = createSong({ settings, send: onAction, touching: () => touching(), ask: () => { if (active === null) hud.message(t('Tap the round sign above to hear their song.')); } });
  let roomsBefore = 0;                  // how many rooms he had been in at the frame before the rules step
  let homeward = false;                 // the ending was midnight
  const nav = createNav({ inMenu: () => active !== null, inSetup: () => active === 'controller', pads, onAction: control });
  const touching = () => nav.device === 'touch', playing = () => active === null && ['play', 'door'].includes(state?.mode);
  const ctx = { world, settings, saves, act, cmd, sound, open, close, toTitle, read, tell, changePart, pads,
    /** The key or button to name in a hint, see prompts.js. */
    hint: Object.assign((action) => hint(action, touching() ? FINGERS : nav.device === 'gamepad' ? pads.current : null), { touch: touching }) };

  /** Every screen and the display over the game, in the language in use. */
  function build() {
    const savesScreen = createSaves(ctx);
    screens = {
      title: createTitle(ctx),
      night: createNight(ctx),
      intro: createIntro(ctx),
      loading: createLoading(),
      credits: createCredits({ settings, homeward: () => homeward && stack.length === 1, close: () => (stack.length > 1 ? close() : afterCredits()) }),
      train: createTrain({ sound, quiet, settings, song, next: () => go('terrace'), back: credits, skip: toTitle }),
      terrace: createTerrace({ song, back: onTheTrain, toTitle }),
      settings: createSettings(ctx),
      controller: createController(ctx),
      pause: createPause(ctx),
      help: createHelp(ctx),
      load: savesScreen,
      save: savesScreen,
      papers: createReader(ctx),
      dialogue: createDialogue({ ...ctx, next: () => screens.dialogue.more() || cmd({ cmd: 'next' }) }),
      note: createReader(ctx),
      puzzle: createPuzzles({ ...ctx, close: leaveMode }),
      inventory: createInventory({ ...ctx, close: leaveMode }),
      storage: createStorage({ ...ctx, close: leaveMode }),
      stove: createStove({ ...ctx, close: leaveMode }),
      accuse: createAccuse({ ...ctx, close: leaveMode, done: () => { stack.pop(); refresh(); } }),
      guestbook: createGuestBook({ ...ctx, close: leaveMode }),
      ending: createEnding({ world, onOpen: (id) => { homeward = id === 'midnight'; if (homeward) { song.prepare('credits'); screens.terrace.prepare(); } }, onDone: credits }),
      gone: createGone(ctx),
    };
    screens.verdict = screens.accuse;                 // the rules have already gone on; the clock still has its say
    hud = createHud(ctx);
    touchpad = createTouchpad({ world, settings, fingers, playing, active: touching });
    hud = besides(hud, touchpad.hud);
    turnSign = createTurnSign();
    for (const el of [...root.childNodes]) if (el !== song.el) el.remove();
    if (!root.contains(song.el)) root.append(song.el);             // it stays where it is: put in again, its page would load anew and the song begin again
    song.el.before(hud.el, touchpad.el);
    song.el.after(song.off, ...new Set(Object.values(screens).map((s) => s.el)), turnSign.el);
    for (const { el } of Object.values(screens)) el.hidden = true;
  }

  /** The language has changed: everything once more, and the focus back on the choice. */
  function relabel() {
    build();
    covered.clear();
    known = active = null;
    refresh();
    screens[active].el.querySelector('[data-key="language"]').focus();
  }

  build();
  root.classList.add('ui');
  root.style.setProperty('--stain-chalk', stain(5, '#ece8dc', 0.2));
  root.style.setProperty('--stain-iron', stain(23, '#8a4a22', 0.3));
  layOut(root);
  root.addEventListener('click', (e) => { if (e.target.closest('.sign, .tongues button, .ink-button, .hook, .log-row, .paper-title')) sound('ui_select'); });

  /** One action from keyboard or gamepad. Returns true if it was used. */
  function control(action) {
    if (active === null) {
      if (state?.mode !== 'play') return false;
      if (action === 'pause') open('pause');
      else if (action === 'notebook') cmd({ cmd: 'notebook' });
      else {
        wantedPart = action === 'plan' ? 'plan' : 'pockets';
        cmd({ cmd: 'inventory' });
      }
      return true;
    }
    const screen = screens[active];
    if (action === 'lb') action = active === 'accuse' || (active === 'inventory' && state.mode === 'notebook') ? 'notebook' : 'tab';
    if (action === 'leave') {
      if (screen.skip) { screen.skip(); return true; }
      action = 'back';
    }
    if (screen.on?.(action, state)) return true;
    if (action === 'back') screen.back?.();
    else if (action === 'ok') {
      if (screen.el.contains(document.activeElement)) document.activeElement.click();
      else nav.focusFirst(screen.el);
    } else if (['up', 'down', 'left', 'right'].includes(action)) {
      const before = document.activeElement;
      nav.move(screen.el, action);
      if (document.activeElement !== before) sound('ui_move');
    } else return false;
    return true;
  }

  /** Shows the screen that should be up now, and opens it if it was not. */
  function refresh() {
    const wanted = stack.at(-1) ?? MODE_SCREEN[state?.mode] ?? (turning > 0 ? active : null);
    root.dataset.screen = wanted ?? 'game';
    if (wanted === active) return;
    const before = active;
    active = wanted;
    if (before) screens[before].el.hidden = true;
    if (before === 'guestbook' && !state?.ending) song.forget();      // they want to go home
    if (!wanted) {
      document.activeElement?.blur();
      return;
    }
    const screen = screens[wanted];
    screen.el.hidden = false;
    if (covered.has(wanted)) {            // it was only covered for a while and is still as it was
      covered.get(wanted).focus();
      covered.delete(wanted);
      return;
    }
    if (state?.mode === 'notebook') wantedPart = 'notebook';
    if (wanted === 'note') screen.show([state.note], leaveMode);
    else screen.open?.(state, wanted === 'inventory' ? wantedPart : wanted);
    if (wanted === 'inventory') wantedPart = 'pockets';
    if (!screen.el.contains(document.activeElement)) nav.focusFirst(screen.el);
  }

  /** For fingers, and for the size of the window. */
  function fit() {
    root.classList.toggle('touch', touching());
    document.documentElement.classList.toggle('compact', touching() && Math.min(innerWidth / 64, innerHeight / 40) < COMPACT);
    touchpad.place();
  }

  const HANDLERS = {
    room: ({ room }) => { if (hasNotebook(state)) fetchPictures(world); if (room === 'corridor' && state.visited.length > roomsBefore && firstRide(state.flags) && !shown.has(state)) ride(); },
    message: ({ text }) => hud.message(text),
    locked: ({ text }) => hud.message(text),
    unlock: ({ text }) => hud.message(text),
    supplies: () => hud.message(t('Somebody is filling the shelves again. I should look into the other rooms.')),
    stalker_stunned: ({ longer }) => { if (longer) hud.message(t('That one hurt him. Now he stays down longer.')); },
    subtitle: (event) => hud.subtitle(event),
    goal: () => hud.goal(state),
    pickup: ({ item, count }) => hud.find(item, count),
    inventory_full: () => {
      const text = t(state.finale?.kit.length ? 'The pockets are full. Use or drop something, and Christoph throws over what he has.'
        : 'The pockets are full. Use something up, or put it into the trunk.');
      if (active === 'storage') screens.storage.say(text);
      else hud.message(text);
    },
    /** The display waits behind a screen, and a sound would be old by then; but what is heard as a conversation ends is new. */
    sound: ({ name, gain }) => { if (active === null || (active === 'dialogue' && state.mode === 'play')) hud.caption(name, gain); },
    player_hurt: () => hud.showHealth(),
    heal: () => hud.showHealth(),
    brew: (event) => screens.stove.brewed(event),
    brew_failed: (event) => screens.stove.failed(event),
    drink: ({ tea }) => hud.message(effectText(Object.keys(TEAS[tea].effects), 'starts')),
    effect_end: ({ effects }) => hud.message(effectText(effects, 'ends')),
    save: () => open('save'),
    puzzle_wrong: ({ text }) => screens.puzzle.wrong(text),
    accuse: (event) => { screens.accuse.tell(event); stack.push('verdict'); refresh(); },
    question: ({ index }) => screens.guestbook.ask(index),
    radio: ({ on }) => song.radio(on),
    music: ({ track }) => { if (track === SONGS.guests.track) song.guests(); },
  };

  function meet(now) {
    state = now;
    if (!now || now === known) return;
    known = now;
    if (hasNotebook(now)) fetchPictures(world);
    hud.clear();
    hud.goal(now);
  }

  return {
    handle(event, now) {
      meet(now);
      HANDLERS[event.type]?.(event);
    },
    update(now, dt) {
      meet(now);
      roomsBefore = now ? now.visited.length : 0;      // before this frame's steps: a room that is entered now is not counted yet
      upright = turnSign.sync(touching());
      if (upright) dt = 0;
      nav.poll(dt);
      turning -= dt;
      if (pads.asks && active !== 'controller' && active !== 'loading') open('controller');
      song.sync(dt);
      song.hide(active);
      refresh();
      if (active) nav.keep(screens[active].el);
      screens[active]?.poll?.(dt);
      root.style.setProperty('--text', settings.textSize);
      root.style.setProperty('--size', settings.textSize);
      root.classList.toggle('calm', settings.reducedEffects);
      if (root.classList.contains('touch') !== touching()) fit();
      if (!now) return;
      root.dataset.mode = now.mode;
      if (stack.length) return;
      if (now.mode === 'play' && song.isOver() && now.radio) cmd({ cmd: 'radio' });
      if (active) screens[active].sync?.(now, dt);
      else {
        hud.sync(now, dt);          // while a screen hides them, messages wait
        touchpad.sync(now, dt);
      }
    },
    /** Nobody is at the game, or his controller is gone: it waits, unless something that he has open stops it already. */
    pause(now) { if (now?.mode === 'play' && !stack.length) this.show('pause', now); },
    show(name, now = state) {
      meet(now);
      if (!screens[name] && name !== 'game') name = 'game';     // no screen of that name any more
      lay(name === 'game' ? [] : [name]);
      if (active === name) active = null;
      refresh();
      // A game loaded at the corridor door, before the talk of its arrival: the film comes first, as on the first ride up.
      if (name === 'game' && now && now.room === 'corridor' && now.visited.at(-1) === 'corridor' && firstRide(now.flags) && !shown.has(now)) ride();
    },
    isBlocking: () => stack.length > 0 || upright,
    touching,
    /** Something of the night is on the screen, or the introduction: the screen of the telephone stays awake. */
    isRunning: () => !upright && !RESTING.includes(active),
    playing, press: control,
    zoneAt: (x, y) => touchpad.zoneAt(x, y),
    /** The window has another size. */
    resize: fit,
  };
}
