/** "What now?": the present goal, the puzzle that is open, or the Midnight Clock, with three steps of help. Each comes only when he asks for it. */
import { t } from '../i18n.js';
import { find } from '../sim/building.js';
import { cluesOf, slipsWanted } from '../sim/evidence.js';
import { caseHelp, opened, RING, tasks, wayTo } from '../sim/help.js';
import { columnsOf } from './casefile.js';
import { h, sign, svg } from './dom.js';
import { currentGoal } from './facts.js';
import { answer, HEADS, helpValues, MEANING, OPTIONAL, PRESS, SPOTS, TASKS } from './helpwords.js';
import { slip } from './pages.js';
import { EXIT, PLACES, signOver } from './signs.js';

const plate = (name) => h('span', { class: `door-sign${name === EXIT ? ' lit' : ''}` }, name);
const padlock = () => svg('0 0 24 24', '<path d="M4 11h16v11H4z"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>', 'padlock');

export function createHelp({ world, act, close, read, sound, hint }) {
  const clock = h('span', { class: 'clock' });
  const goal = h('p');
  const list = h('div', { class: 'help-steps' });
  const back = sign('Back', () => close(), { key: 'back', className: 'small' });
  const other = h('footer');
  const el = h('section', { class: 'screen help', 'aria-label': 'What now?' }, h('div', { class: 'plate help-plate' },
    h('header', {}, h('h2', {}, 'What now?'), back), h('div', { class: 'help-goal' }, clock, goal), list, other));
  let state = null;
  let chosen = 0;                       // which of choices() he reads about

  /** Sentences in one paragraph. Names in braces become the keys or buttons in use, the sign of a door, or what `values` says. */
  function say(texts, values = {}) {
    const put = (name) => (name === 'sign' ? plate(values.sign) : name in values ? String(values[name]) : h('kbd', {}, hint(name)));
    return h('p', {}, texts.filter(Boolean).flatMap((text) => {
      const keep = Object.fromEntries([...text.matchAll(/\{(\w+)\}/g)].map(([hole, name]) => [name, hole]));
      return [...t(text, keep).split(/\{(\w+)\}/).map((part, i) => (i % 2 ? put(part) : part)), ' '];
    }));
  }

  /** What he can get on with now: the goal, and what he may do besides, Christoph's ring and the case. `line` stands above the steps. */
  function choices() {
    const { text } = currentGoal(world, state), found = caseHelp(world, state);
    const list = tasks(world, state).map((step) => (step.id === RING.id ? { step, label: 'If you like: Christoph\'s ring', line: text }
      : step.night ? { step, label: 'If you like: The Night of the Masks', line: t(step.id === 'lift' ? 'The lift is running again.' : 'Who opened the old spring, with what, and where?') }
        : { step, label: 'Back to the goal', line: text }));
    if (!found || state.mode === 'accuse') return list;
    const entry = { step: { id: 'case', case: found }, label: t('The case so far'), line: t('Who opened the old spring, with what, and where?') };
    return state.mode === 'notebook' ? [entry, ...list] : [...list, entry];          // in the sketchbook first, elsewhere after the goal
  }

  /** The room, and the doors on the way as they look: the sign or the place of each, and the name that the game gives the room behind. */
  function where(room) {
    const way = wayTo(world, state, room), { name } = world.rooms[room], shut = way.some((door) => !state.doors[door.id]);
    if (!way.length) return say(['You are in the right place: {room}.'], { room: name });
    return [say(['Go to this room: {room}. The way, door by door:'], { room: name }),
      h('div', { class: 'way' }, way.map((door, i) => {
        const over = signOver(world.rooms[i ? way[i - 1].to : state.room], door), behind = world.rooms[door.to].name;
        return h('div', { class: 'way-door' }, h('span', {}, !state.doors[door.id] && padlock(), over ? plate(over) : h('i', {}, PLACES[door.id] ?? 'the only door')),
          h('small', {}, over === EXIT ? t('{room}, by the green light', { room: behind }) : behind));
      })),
      say(['Stand close to a door, and the game says where it leads.',
        shut && 'You can open the door with the padlock now: press {use}, and again to go through.'])];
  }

  /** The papers for the open puzzle that he has read. */
  const known = () => (state.mode === 'puzzle' ? world.puzzles[state.puzzle].clues.filter((note) => state.notes.includes(note)) : []);

  /** The papers that a puzzle needs, as the prompt names them, where each lies, and which he has read. */
  const papers = (puzzle) => h('ul', { class: 'help-papers' }, world.puzzles[puzzle].clues.map((note) => {
    const { id, label } = Object.values(world.rooms).flatMap(({ interact }) => interact).find(({ data }) => data.note === note);
    const done = state.notes.includes(note);
    return h('li', { class: done ? 'read' : '' }, h('b', {}, label), `: ${world.rooms[find(world, id).room].name}, ${t(SPOTS[note])}`, done && h('i', {}, 'read'));
  }));

  const table = (rows) => h('dl', { class: 'help-answer' }, rows.map(([name, value]) => h('div', {}, h('dt', {}, name), h('dd', {}, value))));

  /** The room of one black slip that still tells something new: one at a time, never all of them. */
  const oneRoomLeft = () => {
    const [slip] = slipsWanted(world, state);
    return slip && say(['A black slip still lies in {room}.'], { room: world.rooms[slip.room].name });
  };

  /** What the slips say, then what that rules out, then who and what is left. Only the last one names the guilty. */
  const slips = () => (state.case.found.length ? h('ul', { class: 'help-papers' }, cluesOf(world, state).map(({ title, means }) => h('li', {}, h('b', {}, title), `: ${means}`)))
    : say(['You have not found a black slip yet.']));
  const ruledOut = () => columnsOf(world, state).map(({ title, options }) => h('p', {}, h('b', {}, `${title}. `),
    options.filter(({ struck }) => struck).map(({ name, why }) => (why ? `${name}: ${why}` : name)).join('; ') || t('Nothing is ruled out yet.')));
  function whoIsLeft() {
    const columns = columnsOf(world, state);
    return [table(columns.map(({ title, open }) => [title, open.map(({ name }) => name).join(' / ')])),
      oneRoomLeft()];
  }

  const told = (texts) => (typeof texts === 'function' ? texts(state) : texts);

  /** The three steps of a task: what is open of it, a sign for the next one, and the rest after it. */
  function steps() {
    if (state.mode === 'accuse') return { id: 'puzzle:accuse', heads: HEADS.clock, contents: [slips, ruledOut, whoIsLeft] };
    const puzzle = state.mode === 'puzzle' && state.puzzle, step = puzzle ? { id: puzzle, thing: {} } : choices()[chosen].step, { id, thing, room } = step;
    if (step.case) return caseSteps(step.case);
    const { what, how } = TASKS[thing.step ? 'slip' : id], values = helpValues(world, thing), papersOf = puzzle || thing.data?.puzzle, atClock = id === 'accuse';
    const exactly = () => [say(papersOf && !puzzle ? [PRESS, ...told(how)] : told(how), values), papersOf && table(answer(world.puzzles[papersOf])),
      atClock && whoIsLeft()];
    if (puzzle) {
      const again = hint('tab') && known().length > 0;
      return { id: `puzzle:${id}`, heads: HEADS.puzzle,
        contents: [() => [papers(id), again && say(['What you have read is here too: press {tab}.'])], () => say(MEANING[id], values), exactly] };
    }
    return { id, heads: HEADS.goal,
      contents: [() => where(room), () => [say(told(what), values), papersOf && papers(papersOf), step.night && say([OPTIONAL])], exactly] };
  }

  /** The steps for the case: the slip concerned, what it concludes, and whom it rules out. Only the count of his marks that disagree, never the names. */
  function caseSteps({ clue, names, disagree }) {
    const columns = world.case.columns, nameOf = (column, option) => columns.find(({ id }) => id === column).options.find(({ id }) => id === option).name;
    const count = disagree === 0 ? t('None of your marks disagrees with the slips.') : disagree === 1 ? t('One of your marks does not agree with the slips.')
      : t('{count} of your marks do not agree with the slips.', { count: disagree });
    return { id: 'case', heads: HEADS.case, contents: [() => slip(clue), () => h('p', { class: 'help-means' }, clue.means),
      () => [table(Object.entries(names).map(([column, options]) => [columns.find(({ id }) => id === column).title, options.map((option) => nameOf(column, option)).join(' / ')])),
        h('p', { class: 'help-marks' }, count)] ] };
  }

  /** Title of the puzzle or the clock that lies open under the help, or an empty text. */
  const under = () => (state.mode === 'puzzle' ? world.puzzles[state.puzzle].title : state.mode === 'accuse' ? find(world, world.case.clock.at).thing.label : '');

  /** Draws everything again, with the focus on the next step. */
  function draw() {
    const { id, heads, contents } = steps(), open = opened(state, id);
    const ask = () => { act({ type: 'help', id }); draw(); list.scrollTop = list.scrollHeight; };
    const signs = heads.map((head, i) => sign(`${i + 1}. ${t(head)}`, ask, { key: head, disabled: i > open, className: 'small' }));
    list.replaceChildren(...heads.map((head, i) => (i < open ? h('div', { class: 'help-step' }, h('h3', {}, `${i + 1}. ${t(head)}`), contents[i]()) : signs[i])));
    const all = under() ? [] : choices();
    goal.textContent = under() || all[chosen].line;
    other.replaceChildren(...all.flatMap(({ label }, i) => (i === chosen ? [] : [sign(label, () => { chosen = i; draw(); }, { className: 'small' })])));
    (signs[open] ?? back).focus();
  }

  /** Large letters may need more room than there is. False at the end, and then up and down move the focus as elsewhere. */
  function scroll(by) {
    const before = list.scrollTop;
    list.scrollTop += by;
    return list.scrollTop !== before;
  }

  return {
    el,
    back: close,
    /** In a puzzle the same button as there opens the papers. */
    on(action) {
      if (action === 'up' || action === 'down') return scroll(action === 'up' ? -120 : 120);
      if (action !== 'tab' || state.mode !== 'puzzle') return false;
      if (known().length) read(known()); else sound('ui_error');
      return true;
    },
    open(now) {
      state = now;
      chosen = 0;
      list.scrollTop = 0;
      act({ type: 'help' });
      clock.textContent = under() ? '' : currentGoal(world, now).clock;
      draw();
    },
  };
}
