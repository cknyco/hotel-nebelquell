/** Saved games in localStorage: three slots of the radio log, one autosave, and those of earlier nights. A save is the whole state as JSON. */
import { STATE_VERSION } from './sim/types.js';

export const SLOTS = 3;
const AUTO = 'auto', BEFORE = 'before', key = (slot) => `nebelquell.save.${slot}`, SETTINGS = 'nebelquell.settings', ENDINGS = 'nebelquell.endings';

/** Where everything is kept. A browser that forbids it has nothing in it, and whoever puts something there gets an error: the game can be played all the same. */
export function shelf() {
  try { return localStorage; } catch (error) { return { getItem: () => null, setItem() { throw error; } }; }
}
/** What lies there under a name; null if there is nothing, or if it is damaged: one bad save must not keep the title from opening. */
function lying(name) {
  try { return JSON.parse(shelf().getItem(name)); } catch { return null; }
}

function read(slot) {
  const saved = lying(key(slot));
  return saved?.state?.version === STATE_VERSION ? saved : null;
}
const keep = (slot, saved) => shelf().setItem(key(slot), JSON.stringify(saved));
const write = (slot, state) => keep(slot, { savedAt: Date.now(), state });
/** Is it the same night? The black slips lie elsewhere in every one. undefined: nobody can say, because a save is older than the slips. */
const isSameNight = (a, b) => (a.case && b.case ? JSON.stringify(a.case.spots) === JSON.stringify(b.case.spots) : undefined);
const LOOKED_IN = 60;        // seconds of play: whoever leaves a night before that has only looked in

/** The autosaves of earlier nights, in the order of their places: before, before.1, before.2 and so on. */
function earlier() {
  const found = [];
  for (let slot = BEFORE; read(slot); slot = `${BEFORE}.${found.length}`) found.push({ slot, ...read(slot) });
  return found;
}
/** Before the autosave is written over by a night that is at `state`: if it belongs to another one, or is further on, it moves to the earlier nights. Each
 *  night has one place there, for the furthest that he has got in it. Nothing moves that a report or an earlier night holds already.
 *  inDoubt: whether two that nobody can tell apart are the same night. */
function putAside(state, inDoubt) {
  const last = read(AUTO), goesOn = last && (isSameNight(last.state, state) ?? inDoubt) && last.state.time <= state.time;
  if (!last || goesOn || last.state.time < LOOKED_IN) return;
  const nights = earlier(), holds = (one) => one && (isSameNight(one.state, last.state) ? one.state.time >= last.state.time : one.state.time === last.state.time && one.state.rngState === last.state.rngState);
  if ([...saves.list(), ...nights].some(holds)) return;
  keep(nights.find((one) => isSameNight(one.state, last.state))?.slot ?? (nights.length ? `${BEFORE}.${nights.length}` : BEFORE), last);
}

/** The newest save that goes on with the last night: {slot, savedAt, state}, or undefined. */
const newest = () => [0, 1, 2, AUTO].map((slot) => ({ slot, ...read(slot) })).filter(({ state }) => state).sort((a, b) => b.savedAt - a.savedAt)[0];

export const saves = {
  /** The three slots: {savedAt, state} or null each. */
  list: () => Array.from({ length: SLOTS }, (_, slot) => read(slot)),
  save: write,
  load: (slot) => read(slot).state,
  auto(state) {
    putAside(state, true);
    write(AUTO, state);
  },
  /** He takes up a report, or an earlier night: from now on it is the newest, so that he comes back to it if he dies before the next door. */
  goOnFrom(slot) {
    const saved = read(slot);
    putAside(saved.state, false);
    write(AUTO, saved.state);
  },
  /** The earlier nights, the last one first: {slot, savedAt, state} each. */
  earlier: () => earlier().sort((a, b) => b.savedAt - a.savedAt),
  /** The last of them, or null. */
  before: () => saves.earlier()[0] ?? null,
  latest: () => newest()?.state ?? null,
  /** The names of all endings reached on this machine, whatever became of the saves. */
  endings: () => lying(ENDINGS) ?? [],
  finished(ending) { shelf().setItem(ENDINGS, JSON.stringify([...new Set([...saves.endings(), ending])])); },
  /** Whoever dies or leaves goes on from the newest save, and with the difficulty that he chose last. */
  setDifficulty(difficulty) {
    const last = newest();
    if (last) keep(last.slot, { savedAt: last.savedAt, state: { ...last.state, difficulty } });
  },
};

export const loadSettings = (defaults) => ({ ...defaults, ...lying(SETTINGS) });
export const storeSettings = (settings) => shelf().setItem(SETTINGS, JSON.stringify(settings));
