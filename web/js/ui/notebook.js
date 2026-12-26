/**
 * Jhon's sketchbook, Christoph's present to him. Four pages, and one press turns them:
 *   dedication  Christoph's words on the first page: seen once at the very first opening, and always by turning back
 *   how         "How it is solved": three steps in large letters, each with its small picture. It opens by itself once, after the telephone
 *               call up here (sim/notebook.js, teach), and waits for a button; afterwards it can be turned to at any time
 *   evidence    the nine places under who, with what and where: empty, or a picture with what it means. Never where the others lie
 *   case        who, with what and where, six each. A is a name's pencil: it strikes it out, and A again takes it back, as often as he likes.
 *               One name left in a column gets the circle. On Normal and Hard the sketchbook strikes nothing: he does it himself.
 *               A finger first chooses a name, whose description then stands under the page, and the next tap or the sign below strikes it out
 * A slip that has just been found lies on the page first. The same press goes on from there: it is drawn into its place, then it strikes out.
 */
import { language, t } from '../i18n.js';
import { rulesOf } from '../sim/difficulty.js';
import { cluesOf } from '../sim/evidence.js';
import { columnsOf } from './casefile.js';
import { h, redraw, sign, svg } from './dom.js';
import { casePicture, slip } from './pages.js';

const PAGES = ['dedication', 'how', 'evidence', 'case'];
const FIRST = 0.9, PACE = 0.8;      // seconds until the first name is struck out, and between two of them
const ENTER = 0.5;                  // seconds until he draws the new evidence into its place
const NOT_READ = 'I have not read anything about this yet.';
/** Six pencil shapes, a black slip beside them: five are struck through, one per stroke of its own, the sixth is circled twice in red. */
const RULING = `<rect x="2" y="8" width="20" height="28" fill="#1c1b1f"/><rect x="3.5" y="9.5" width="17" height="25" fill="none" stroke="#9aa0a6" stroke-width="1"/>
  <g class="sk-pencil"><circle cx="44" cy="22" r="9"/><rect x="61" y="13" width="18" height="18"/><polygon points="96,12 106,31 86,31"/>
  <polygon points="122,12 132,22 122,32 112,22"/><polygon points="158,22 153,30.7 143,30.7 138,22 143,13.3 153,13.3"/>
  <polygon points="171,12 177,12 177,19 184,19 184,25 177,25 177,32 171,32 171,25 164,25 164,19 171,19"/></g>
  <g class="sk-red"><line x1="33" y1="12" x2="55" y2="32"/><line x1="59" y1="30" x2="81" y2="13"/><line x1="85" y1="30" x2="107" y2="14"/>
  <line x1="111" y1="14" x2="133" y2="30"/><line x1="137" y1="31" x2="159" y2="13"/>
  <ellipse cx="174" cy="22" rx="14" ry="16"/><ellipse cx="174.5" cy="21.5" rx="13" ry="17" transform="rotate(-6 174 22)"/></g>`;

/** One name on the case page: a picture, the name, the reason if he has struck it out and the slips give one, and the description once he
 *  stands on it, after he has read the house book. A pick makes it a button; without one it only shows. */
export function caseRow(column, option, { read, glow = false, pick = null, key = `${column.id}:${option.id}` }) {
  return h(pick ? 'button' : 'div', { class: `sk-option${option.struck ? ' out' : ''}${glow ? ' glow' : ''}`, 'data-key': key,
    ...(pick ? { type: 'button', 'aria-pressed': String(option.struck), onclick: pick } : {}) },
  h('span', { class: 'sk-picture' }, casePicture(option)),
  h('span', { class: 'sk-name' }, h('b', {}, h('span', {}, option.name)), h('small', {}, option.struck ? option.why : ''),
    h('span', { class: 'sk-read' }, read ? option.text : t(NOT_READ))));
}

/** Whether the house book has been read: only then the descriptions of the six are given. */
export const hasRead = (state) => state.notes.includes('house_book');

const HOW = [
  ['Three things are to be found out: who it was, with what, and where. There are six of each.',
    () => h('span', { class: 'sk-how-pics' }, ['tobler', 'ice_axe', 'winecellar'].map((id) => casePicture({ id })))],
  ['Look for the 9 black slips all over the house. Each one tells you something about the person, the thing or the place. Strike out what does not fit.',
    () => svg('0 0 196 44', RULING, 'sk-rule-svg')],
  ['When only one of each is left, go to the Midnight Clock in the ballroom and say it aloud. If it is wrong, you can try again.',
    () => svg('0 0 100 100', '<circle class="face" cx="50" cy="50" r="44"/><path d="M50 50V16M50 50l24 12"/><path d="M50 8v7M92 50h-7M50 92v-7M8 50h7"/>', 'sk-clock')],
];
/** On Relaxed the sketchbook does the striking: then the second step says so. */
const RELAXED_STEP = 'Look for the 9 black slips all over the house. Each one tells you something about the person, the thing or the place. The sketchbook strikes out what does not fit.';

export function createNotebook({ world, close, open, sound, hint, cmd }) {
  const page = h('div', { class: 'nb-page' }), leaf = h('div', { class: 'nb-page nb-leaf', 'aria-hidden': 'true', hidden: true });
  const foot = h('footer', { class: 'nb-foot' });
  const el = h('div', { class: 'notebook', role: 'group', 'aria-label': 'Notebook' }, h('div', { class: 'nb-book' }, h('div', { class: 'nb-under' }), page, leaf, h('div', { class: 'nb-wire' })), foot);
  let state = null, view = 'dedication', drawn = '';
  let clue = null;                  // the slip that lies on the page
  let fresh = null;                 // the slip that has just been found, until the case page has shown what it rules out
  let coming = [];                  // the pages that the next presses bring, after a slip
  let steps = [], wait = 0;         // what is still to be written, one after the other, and the seconds until then
  let main = null;                  // the sign that has the focus on a new page
  let rows = new Map();             // "<column>:<option>" -> its row on the case page
  let waiting = [];                 // the names of a fresh slip that are drawn as not yet struck, until the page writes them

  let markSign = null;              // the foot's button for the name under the cursor, see refreshMark()
  let chosen = null, held = null;   // the key of the name that had the cursor last on the case page, and the one that had it when a finger came down
  let behind = 'evidence';          // the page from which he has opened a slip to read it again
  const reading = h('p', { class: 'nb-reading', 'aria-live': 'polite' });      // with fingers: the description of that name
  page.addEventListener('pointerdown', () => { held = chosen; }, { capture: true });
  page.addEventListener('focusin', () => refreshMark());
  const signature = () => JSON.stringify([language(), state.case, state.difficulty, hasRead(state)]);
  /** The names that a slip of Relaxed strikes out by itself: drawn as they were, then struck out by the page. */
  const pendingKeys = () => (fresh ? state.notebook.struck.filter(({ fact }) => fact === fresh.fact).map(({ column, option }) => `${column}:${option}`) : []);
  const columns = () => columnsOf(world, state, cluesOf(world, state), waiting);

  const DRAW = {
    dedication: () => h('div', { class: 'sk-dedication', lang: 'en' }, h('p', {}, world.notebook.dedication), h('p', { class: 'sk-sign' }, 'C.')),
    how: () => h('div', { class: 'sk-how' }, h('h3', {}, t('How it is solved')), HOW.map(([text, picture], i) => h('section', { class: 'sk-step' },
      h('span', { class: 'sk-num' }, `${i + 1}`), picture(), h('p', {}, t(i === 1 && rulesOf(state).notebookStrikes ? RELAXED_STEP : text))))),
    evidence() {
      const found = cluesOf(world, state), last = state.journal?.findLast((id) => world.notebook.journal.some((line) => line.id === id));
      return [sections((column) => column.facts.map(place(found))), h('p', { class: 'sk-foot' }, h('span', {}, world.notebook.journal.find(({ id }) => id === last)?.text ?? ''),
        h('b', {}, t('{count} of {all} black slips', { count: found.length, all: world.case.facts.length })))];
    },
    case() {
      rows = new Map();
      return sections((column) => [...column.facts.filter(({ clue: c }) => c).map((fact) => clueRow(fact)), ...column.options.map((one) => {
        const key = `${column.id}:${one.id}`, row = caseRow(column, one, { read: hasRead(state), glow: column.clear === one && !waiting.includes(key), key,
          pick: () => (hint.touch?.() && held !== key ? row.focus({ preventScroll: true }) : mark(key)) });
        rows.set(key, row);
        return row;
      })]);
    },
    slip: () => [slip(clue), rulesOf(state).conclusions && h('div', { class: 'sk-means' }, h('span', { class: 'sk-picture' }, casePicture({ id: clue.fact })), h('p', {}, clue.means))],
  };
  const sections = (lines) => h('div', { class: 'sk-columns' }, columns().map((column) => h('section', { 'data-column': column.id }, h('h3', {}, column.title), lines(column))));

  const mark = (key) => { const [column, option] = key.split(':'); cmd({ cmd: 'mark', column, option }); };
  /** The sign below: it means the name that has the cursor, or had it before the mouse or a finger went to the sign. */
  function strike() {
    if (!rows.has(chosen)) return;
    rows.get(chosen).focus({ preventScroll: true });
    mark(chosen);
  }

  /** A found slip of the column, in small: its picture and, on Relaxed and Normal, its conclusion; on Hard the slip's own text. Whole on the cursor,
   *  and a finger opens the slip itself. */
  function clueRow({ id, clue: c }) {
    const whole = rulesOf(state).conclusions, text = whole ? c.means : c.text.replace(/\s*\n+\s*/g, ' '), inside = [casePicture({ id }), h('span', { class: 'sk-clue-text' }, text)];
    if (whole && hint.touch?.()) return h('div', { class: 'sk-clue' }, inside);          // a finger has nothing more to look for here
    return h('button', { class: `sk-clue${whole ? '' : ' long'}`, type: 'button', 'data-key': `clue:${id}`, onclick: () => { if (hint.touch?.()) reread(c); } }, inside);
  }

  /** The foot's button for the name under the cursor: strike it out, or take the line back. It is off while the cursor is not on a name. */
  function refreshMark() {
    if (!markSign) return;
    const at = document.activeElement, name = page.contains(at) && at.classList.contains('sk-option');
    chosen = name ? at.dataset.key : null;
    reading.textContent = name && hint.touch?.() ? at.querySelector('.sk-read').textContent : '';
    markSign.querySelector('.sign-label').textContent = t(name && at.classList.contains('out') ? 'Take the line back' : 'Strike out');
    markSign.disabled = !name;
  }

  /** One of the nine. The new one is empty until he has drawn it in. */
  const place = (found) => ({ id }) => {
    const { yes, no } = world.case.facts.find((fact) => fact.id === id);
    const got = found.find(({ fact }) => fact === id);
    if (!got) return h('div', { class: 'sk-place empty' }, h('span', { class: 'sk-picture', role: 'img', 'aria-label': 'Not found yet.' }, '?'));
    return h('button', { class: `sk-place${fresh?.fact === id ? ' waiting' : ''}`, type: 'button', 'data-key': `fact-${id}`, onclick: () => reread(got) },
      h('span', { class: 'sk-picture' }, casePicture({ id })), h('p', {}, rulesOf(state).conclusions ? (got.holds ? yes : no).label : ''));
  };

  /** What the new slip changes on the case page: the names that it strikes out (Relaxed only), and the circle that comes with the last one. */
  function news() {
    if (!fresh) return [];
    const before = columns(), now = columnsOf(world, state, cluesOf(world, state));
    return now.flatMap((column, i) => [
      ...column.options.filter((one) => one.struck && !before[i].options.find(({ id }) => id === one.id).struck).map((one) => ({ key: `${column.id}:${one.id}`, why: one.why })),
      ...(column.clear && !before[i].clear ? [{ key: `${column.id}:${column.clear.id}` }] : []),
    ]);
  }
  function write({ key, why, place: button }) {
    if (button) {
      button.classList.toggle('waiting', false);
      button.classList.add('now');
      return sound('notebook_write');
    }
    const row = rows.get(key);
    if (!row) return;
    row.classList.add('now');
    row.classList.add(why === undefined ? 'glow' : 'out');
    if (why !== undefined) row.querySelector('small').textContent = why;
    sound(why === undefined ? 'notebook_glow' : 'notebook_strike');
  }
  /** One press shows the whole page, the next one goes on, as in the introduction. */
  function finish() {
    if (!steps.length) return false;
    steps.splice(0).forEach(write);
    return true;
  }

  /** The signs under the book. main: the one that goes on, or at the end the one that closes. */
  function signs() {
    const at = PAGES.indexOf(view), shut = sign('Close', () => { if (!finish()) close(); }, { key: 'close', hint: hint.touch?.() ? '' : hint('notebook') });
    markSign = view === 'case' ? sign('Strike out', () => strike(), { key: 'mark', hint: hint.touch?.() ? '' : hint('ok') }) : null;
    if (view === 'slip' && !fresh) return [main = sign('Back', () => show(behind), { key: 'go' })];
    const on = coming.length ? sign('Go on', () => go(), { key: 'go', hint: hint('page') })
      : at < PAGES.length - 1 && sign('Next page', () => turn(1), { key: 'go', hint: hint('page') });
    main = on && (coming.length || !fresh) ? on : shut;        // a slip that has ruled out nothing new is done with its place
    return [view === 'case' && reading, markSign, !coming.length && at > 0 && sign('Page back', () => turn(-1), { key: 'before' }), on, shut];
  }

  function show(next, by = 0) {
    if (by) flip(by);
    view = next;
    waiting = view === 'case' ? pendingKeys() : [];
    draw();
    wait = view === 'evidence' ? ENTER : FIRST;
    steps = view === 'case' ? news() : view === 'evidence' && fresh ? [{ place: page.querySelector('.waiting') }] : [];
    waiting = [];
    if (view === 'case') fresh = null;
    if (view === 'case' && !coming.length) (page.querySelector('.sk-option') ?? main).focus();
    else main.focus();
  }
  function draw() {
    drawn = signature();
    page.className = `nb-page nb-${view}`;
    redraw(page, DRAW[view]());
    redraw(foot, signs());
    refreshMark();
  }
  /** The leaf that was up goes over the wire, forward, or comes back from there. */
  function flip(by) {
    leaf.className = `${page.className} nb-leaf ${by > 0 ? 'over' : 'back'}`;
    leaf.replaceChildren(...page.childNodes);
    leaf.hidden = false;
    sound('note_open');
  }
  leaf.addEventListener('animationend', ({ target }) => { if (target === leaf) { leaf.hidden = true; leaf.replaceChildren(); } });

  /** After a slip: the next page of what it has brought. */
  function go() {
    if (!finish()) show(coming.shift(), 1);
  }
  function turn(by) {
    if (finish()) return;
    const next = PAGES[PAGES.indexOf(view) + by];
    if (!next) return sound('ui_error');
    if (next !== 'case') fresh = null;
    show(next, by);
  }
  function reread(one) {
    clue = one;
    behind = view;
    sound('slip_open');
    show('slip');
  }

  return {
    el,
    open(now) {
      state = now;
      leaf.hidden = true;
      const { fresh: lines, teach } = now.notebook, last = lines.at(-1), first = lines.includes('visited:corridor');       // he has never had it open
      fresh = last?.startsWith('slip:') ? cluesOf(world, now).find(({ fact }) => fact === last.slice(5)) : null;
      clue = fresh;
      waiting = pendingKeys();
      coming = fresh ? ['slip', 'evidence', ...(news().length ? ['case'] : [])] : [];
      waiting = [];
      if (!first && fresh) coming.shift();
      if (teach && !fresh) coming = first ? ['how'] : [];               // Christoph's line first, as he gave him the book
      show(first ? 'dedication' : teach ? 'how' : fresh ? 'slip' : 'evidence');
    },
    /** Writes what is new, one after the other, and draws the page again after any other change, also of the language. */
    sync(now, dt) {
      state = now;
      if (steps.length && (wait -= dt) <= 0) {
        write(steps.shift());
        wait = PACE;
      }
      if (!steps.length && signature() !== drawn) draw();
    },
    on(action) {
      const onPage = page.contains(document.activeElement);
      if (action === 'help') open('help');
      else if (action === 'tab' || (!onPage && (action === 'left' || action === 'right'))) {
        if (coming.length) { if (action !== 'left') go(); }
        else if (view === 'slip') show(behind);
        else turn(action === 'left' ? -1 : 1);
      } else return false;
      return true;
    },
    /** From a slip that he reads again to the evidence. Whatever is still being written is finished first. */
    back() {
      if (view === 'slip' && !coming.length) { show(behind); return true; }
      return finish();
    },
  };
}
