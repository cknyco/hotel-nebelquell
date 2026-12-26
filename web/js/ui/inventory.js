/** What Jhon carries, in three parts: pockets, papers and the floor plan. Once he has the sketchbook it is the fourth; it has a mode of its own in the rules
 *  and fills the screen. */
import { t } from '../i18n.js';
import { hasNotebook } from '../sim/evidence.js';
import { h, redraw, sign } from './dom.js';
import { currentGoal } from './facts.js';
import { createMap } from './map.js';
import { createNotebook } from './notebook.js';
import { sheet } from './notes.js';
import { createPockets } from './pockets.js';

const TABS = [['pockets', 'Pockets'], ['papers', 'Papers'], ['plan', 'Floor plan'], ['notebook', 'Notebook']];

export function createInventory(ctx) {
  const { world, close, read } = ctx;
  const pockets = createPockets(ctx);
  const map = createMap(ctx);
  const notebook = createNotebook(ctx);
  const list = h('div', { class: 'paper-list', role: 'group', 'aria-label': 'Papers' });
  const preview = h('div', { class: 'paper-preview' });
  const papers = h('div', { class: 'papers' }, list, preview);
  const tabs = h('nav', { class: 'tabs' }, TABS.map(([id, label]) => h('button', { class: 'sign small tab', type: 'button', 'data-key': `tab-${id}`,
    onclick: () => turnTo(id) }, label)));
  const clock = h('span', { class: 'clock' });
  const goal = h('p', { class: 'goal-line' });
  const parts = { pockets: pockets.el, papers, plan: map.el, notebook: notebook.el };
  const el = h('section', { class: 'screen inventory', 'aria-label': 'Pockets, papers and floor plan' },
    h('header', { class: 'bar' }, tabs, goal, clock, sign('Close', () => close(), { key: 'shut', className: 'small only-touch' })), Object.values(parts));
  let part = 'pockets';
  let next = null;                 // the part that opens as soon as the rules have changed their mode
  let state = null;
  let drawn = '';

  function turnTo(id, silent = false) {
    if ((id === 'notebook') !== (state.mode === 'notebook')) {
      next = id;
      return ctx.changePart(id);
    }
    part = id;
    next = null;
    el.classList.toggle('with-book', id === 'notebook');
    for (const [name, node] of Object.entries(parts)) node.hidden = name !== id;
    [...tabs.children].forEach((t, i) => t.setAttribute('aria-pressed', TABS[i][0] === id));
    if (!silent) ctx.sound('ui_move');
    if (id === 'notebook') notebook.open(state);
    else if (id === 'pockets') pockets.open(state);
    else {
      if (id === 'papers') drawPapers();
      else map.draw(state);
      if (id === 'plan') return map.focus();
      const first = list.querySelector('button');
      (first?.offsetParent ? first : tabs.querySelector(`[data-key="tab-${id}"]`)).focus();
    }
  }

  function drawPapers() {
    const ids = [...state.notes].reverse();
    redraw(list, ids.map((id) => h('button', { class: 'paper-title', type: 'button', 'data-key': `note-${id}`,
      onfocus: () => preview.replaceChildren(sheet(world, id, 0)), onclick: () => read([id]) }, world.notes[id].title,
    h('small', {}, world.notes[id].pages.length > 1 ? t('{count} pages', { count: world.notes[id].pages.length }) : ''))));
    preview.replaceChildren(...(ids.length ? [sheet(world, ids[0], 0)] : [h('p', { class: 'card-empty' }, 'Nothing written down yet.')]));
  }

  return {
    el,
    say: pockets.say,
    open(now, wanted) {
      state = now;
      drawn = signature(now);
      tabs.lastChild.hidden = !hasNotebook(now);
      clock.textContent = currentGoal(world, now).clock;
      goal.textContent = currentGoal(world, now).text;
      turnTo(wanted ?? 'pockets', true);
    },
    sync(now, dt) {
      state = now;
      if (next && (next === 'notebook') === (now.mode === 'notebook') && now.mode !== 'play') turnTo(next);
      if (part === 'notebook' && now.mode === 'notebook') notebook.sync(now, dt);
      if (signature(now) === drawn) return;
      drawn = signature(now);
      if (part === 'pockets') pockets.draw(now);
    },
    on(action) {
      if (['notebook', 'pockets', 'plan'].includes(action)) {
        if (part === action) close();
        else if (action !== 'notebook' || hasNotebook(state)) turnTo(action);
        return true;
      }
      if (action === 'help' && part === 'plan') {
        ctx.open('help');
        return true;
      }
      if ((part === 'notebook' && notebook.on(action)) || (part === 'plan' && map.on(action))) return true;
      if (action !== 'tab') return false;
      const mine = TABS.filter((_, i) => !tabs.children[i].hidden);
      turnTo(mine[(mine.findIndex(([id]) => id === part) + 1) % mine.length][0]);
      return true;
    },
    back() { if (!(part === 'pockets' && pockets.back()) && !(part === 'notebook' && notebook.back())) close(); },
  };
}

const signature = (state) => JSON.stringify([state.inventory, state.keyItems, state.player.weapon, state.player.hp]);
