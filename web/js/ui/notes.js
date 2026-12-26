/** Papers: the reader for one note or several in a row, each on the kind of paper it was written on. */
import { t } from '../i18n.js';
import { h, redraw } from './dom.js';
import { casePicture } from './pages.js';

/** hand: handwriting. ledger: ruled book. typed: machine-written. card: printed menu. enamel: a sign on the wall. wide: as broad as the screen allows. */
const PAPER = {
  packing_list: 'hand', porter_log: 'ledger', menu: 'card', cook_note: 'hand', diary: 'ledger', diary_page: 'hand torn',
  standing_order: 'typed', bell_rule: 'enamel', attendant_file: 'typed', car_notice: 'enamel',
  invitation: 'card', house_book: 'ledger wide', dance_card: 'card', patient_card: 'typed', spring_plan: 'typed', washing_book: 'ledger', shoe_list: 'hand',
};

/** In the house book each of the six has a picture, the same as in the notebook. */
export function sheet(world, id, page) {
  const note = world.notes[id], known = id === 'house_book' ? world.case.columns.flatMap(({ options }) => options) : [];
  return h('article', { class: `paper note ${PAPER[id] ?? 'typed'}` }, h('h2', {}, note.title), note.pages[page].split('\n').map((line) => {
    const one = known.find(({ name }) => line.startsWith(name));
    return h('p', { class: one ? 'entry' : line ? '' : 'gap' }, one && casePicture(one), one ? h('span', {}, line) : line);
  }));
}

export function createReader({ world, sound, label = 'Put it back' }) {
  let pages = [];
  let at = 0;
  let onClose = () => {};
  const holder = h('div', { class: 'reader-sheet' });
  const foot = h('footer', { class: 'reader-foot' });
  const el = h('section', { class: 'screen reader', 'aria-label': 'Paper' }, holder, foot);

  function turn(step) {
    if (!pages[at + step]) return false;
    at += step;
    sound('note_open');
    draw();
    return true;
  }

  function draw() {
    const [id, page] = pages[at];
    holder.replaceChildren(sheet(world, id, page));
    holder.scrollTop = 0;
    const last = at === pages.length - 1;
    const several = pages.length > 1;
    redraw(foot,
      several && h('button', { class: 'sign small', type: 'button', disabled: at === 0, onclick: () => turn(-1), 'data-key': 'before' }, 'Page back'),
      several && h('span', { class: 'page-count' }, t('{at} of {count}', { at: at + 1, count: pages.length })),
      several && h('button', { class: 'sign small', type: 'button', disabled: last, onclick: () => turn(1), 'data-key': 'after' }, 'Next page'),
      h('button', { class: 'sign small', type: 'button', onclick: () => onClose(), 'data-key': 'close' }, label));
    if (last && el.isConnected && !foot.contains(document.activeElement)) foot.lastChild.focus();        // the sign that turned to this page is asleep now
  }

  return {
    el,
    back: () => onClose(),
    show(ids, close) {
      pages = ids.flatMap((id) => world.notes[id].pages.map((_, page) => [id, page]));
      at = 0;
      onClose = close;
      draw();
      foot.querySelector(pages.length > 1 ? '[data-key="after"]' : '[data-key="close"]').focus();
    },
    on(action) {
      if (action === 'left' || action === 'right') return turn(action === 'left' ? -1 : 1) || true;
      if (action === 'up' || action === 'down') {
        holder.scrollBy({ top: action === 'up' ? -120 : 120 });
        return true;
      }
      if (action !== 'ok' || document.activeElement.dataset.key === 'close' || document.activeElement.dataset.key === 'before') return false;
      if (!turn(1)) onClose();
      return true;
    },
  };
}
