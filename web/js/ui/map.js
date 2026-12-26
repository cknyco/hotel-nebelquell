/** The floor plan: the house as one sheet of slate, and a second one from the moment he has been upstairs. */
import { t } from '../i18n.js';
import { tasks } from '../sim/help.js';
import { h, redraw, svg } from './dom.js';
import { drawSheet, SHEETS, sheetOf } from './plan.js';

export function createMap({ world, hint }) {
  const slate = h('div', { class: 'slate' }), sheets = h('nav', { class: 'sheets' });
  const legend = h('ul', { class: 'legend' });
  for (const [mark, text] of [['here', 'You'], ['goal', 'Your goal'], ['shut', 'Locked'], ['open', 'Way through'], ['safe', 'Radio and trunk'], ['stairs', 'Stairs']]) {
    legend.append(h('li', {}, h('i', { class: `m-key ${mark}` }, mark === 'stairs' ? 'A' : ''), text));
  }
  const el = h('div', { class: 'map' }, sheets, slate, h('div', { class: 'map-foot' }, legend));
  let state = null, goal = '', shown = null;
  /** The rooms are small on a telephone: a tap brings the slate near, the next one puts it back. */
  slate.addEventListener('click', () => { if (hint.touch?.()) slate.classList.toggle('near', !slate.classList.contains('near')); });

  /** Opens on the sheet on which he is. What he may do besides the goal has no mark. */
  function draw(now) {
    state = now;
    goal = tasks(world, state).find(({ night }) => !night).room;
    slate.classList.toggle('near', false);
    show(sheetOf(state.room));
  }

  function show(sheet) {
    shown = sheet.id;
    const known = state.visited, { box, markup, locks } = drawSheet(world, state, sheet, known, goal), used = SHEETS.filter(({ holds }) => known.some(holds));
    slate.replaceChildren(svg(box.join(' '), markup, 'plan'));
    sheets.hidden = used.length < 2;
    redraw(sheets, used.length < 2 ? [] : used.map((one) => h('button', { class: 'sign small tab', type: 'button', 'data-key': `sheet-${one.id}`, 'aria-pressed': one === sheet,
      onclick: () => show(one) }, h('span', { class: 'sign-label' }, one.name),
    one.holds(state.room) && h('i', { class: 'm-key here' }), one.holds(goal) && h('i', { class: 'm-key goal' }))));
    slate.setAttribute('role', 'img');
    const doors = locks.map(([id, d]) => t('{room} to {other}', { room: world.rooms[id].name, other: d.to ? world.rooms[d.to].name : t('outside') })).join('; ') || t('none');
    slate.setAttribute('aria-label', t('Floor plan. You are in {room}. Known rooms: {rooms}. Locked: {doors}', { room: world.rooms[state.room].name,
      rooms: known.map((id) => world.rooms[id].name).join(', '), doors }) + `. ${t('Your goal')}: ${world.rooms[goal].name}`);
  }

  const focus = () => (sheets.querySelector(`[data-key="sheet-${shown}"]`))?.focus();
  return {
    el, draw, focus,
    /** Left and right change the sheet, wherever the focus is. */
    on(action) {
      if (sheets.hidden || (action !== 'left' && action !== 'right')) return false;
      show(SHEETS[action === 'left' ? 0 : 1]);
      focus();
      return true;
    },
  };
}
