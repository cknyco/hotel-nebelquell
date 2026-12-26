/** The porter's radio log: writing a report saves the game, picking one loads it. */
import { locale, t } from '../i18n.js';
import { h, redraw } from './dom.js';
import { currentGoal, playTime } from './facts.js';

const when = (time) => new Date(time).toLocaleString(locale(), { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' });

/** One radio in the house also plays music: their song, see song.js. */
const hasSong = (room) => room.interact.some(({ data }) => data.song);

export function createSaves({ world, act, saves, close, cmd }) {
  let writing = false;
  let asking = null;         // slot that waits for a second press before it is overwritten
  const head = h('h2');
  const lead = h('p', { class: 'log-lead' });
  const rows = h('div', { class: 'log-rows' });
  const listen = h('button', { class: 'ink-button quiet', type: 'button', onclick: () => { close(); cmd({ cmd: 'radio' }); }, 'data-key': 'listen' });
  const el = h('section', { class: 'screen saves' }, h('div', { class: 'paper log' }, h('header', {}, head, lead), rows,
    h('footer', {}, h('button', { class: 'ink-button', type: 'button', onclick: () => close(), 'data-key': 'close' }, 'Hang up'), listen)));

  function choose(slot, saved) {
    if (writing && saved && asking !== slot) {
      asking = slot;
      return draw();
    }
    let got = true;
    try { act({ type: writing ? 'save' : 'load', slot }); } catch (error) {
      if (!writing) throw error;
      got = false;                         // the browser has no room for it, or forbids it
      console.error('the report could not be saved', error);
    }
    if (writing) {
      asking = null;
      draw();
      lead.textContent = t(got ? 'Report received. The valley wishes you a quiet night.' : 'The valley does not answer. Nothing is saved.');
      el.querySelector('[data-key="close"]').focus();
    }
  }

  function row(saved, slot) {
    const place = saved && world.rooms[saved.state.room].name, isEarlier = typeof slot === 'string';
    const cells = saved
      ? [h('span', { class: 'log-clock' }, currentGoal(world, saved.state).clock), h('span', { class: 'log-place' }, place),
        h('span', { class: 'log-time' }, t('{time} on foot', { time: playTime(saved.state.time) })), h('span', { class: 'log-date' }, when(saved.savedAt))]
      : [h('span', { class: 'log-clock' }, '--:--'), h('span', { class: 'log-place' }, 'No report')];
    return h('button', { class: `log-row${asking === slot ? ' asking' : ''}`, type: 'button', disabled: !writing && !saved,
      'data-key': `slot${slot}`, onclick: () => choose(slot, saved) },
    h('span', { class: 'log-number' }, isEarlier ? '\u2022' : String(slot + 1)), ...cells,
    isEarlier && h('span', { class: 'log-ask' }, 'An earlier night'),
    asking === slot && h('span', { class: 'log-ask' }, 'Press again to write over this report'));
  }

  const draw = () => redraw(rows, saves.list().map(row), !writing && saves.earlier().map((one) => row(one, one.slot)));

  return {
    el,
    back: close,
    open(state, mode) {
      writing = mode === 'save';
      asking = null;
      listen.hidden = !writing || !hasSong(world.rooms[state.room]);
      listen.textContent = t(state?.radio ? 'Turn it off' : 'Listen');
      head.textContent = t(writing ? 'Report to the valley' : 'Earlier reports');
      lead.textContent = t(writing ? 'The radio hums. Which line of the log should it go on?' : 'Take the night up again from one of these.');
      draw();
    },
  };
}
