/** Frame around the four puzzles: title, plate, the stage itself, papers that help, and one way of steering for all. */
import { t } from '../i18n.js';
import { createBells } from './bells.js';
import { createBarometers, createNumbers, createValves } from './dials.js';
import { h, sign } from './dom.js';

const STAGES = { dials: (puzzle, turn) => (puzzle.marks ? createBarometers : createNumbers)(puzzle, turn), valves: createValves, bells: createBells };

export function createPuzzles({ world, cmd, sound, close, read, open, hint }) {
  const title = h('h2');
  const prompt = h('p', { class: 'puzzle-prompt' });
  const remark = h('p', { class: 'puzzle-remark', role: 'status' });
  const holder = h('div', { class: 'puzzle-stage' });
  const foot = h('footer', { class: 'puzzle-foot' });
  const el = h('section', { class: 'screen puzzle' }, h('header', {}, title, prompt), holder, remark, foot);
  let id = null;
  let stage = null;
  let values = [];

  function turn(index, step) {
    const value = values[index] + step;
    stage.knobs[index].focus();
    if (value < 0 || value > stage.max) return sound('ui_error');
    remark.textContent = '';
    cmd({ cmd: 'set', index, value });
  }

  const clues = (state) => world.puzzles[id].clues.filter((note) => state.notes.includes(note));

  function keyHelp() {
    const keys = hint.touch?.() ? [stage.confirm ? ['\u2212 +', 'turn'] : ['Tap', 'strike']] : stage.confirm ? [[hint('choose'), 'choose'], [hint('turn'), 'turn'], [hint('ok'), 'try']]
      : [[hint('choose'), 'choose'], [hint('ok'), 'strike']];
    return h('p', { class: 'key-help' }, keys.map(([key, what]) => h('span', {}, h('kbd', {}, key), ` ${t(what)}`)));
  }

  return {
    el,
    back: close,
    open(state) {
      id = state.puzzle;
      const puzzle = world.puzzles[id];
      stage = STAGES[puzzle.kind](puzzle, puzzle.kind === 'bells' ? (index) => cmd({ cmd: 'strike', index }) : turn);
      title.textContent = puzzle.title;
      prompt.textContent = puzzle.prompt;
      remark.textContent = '';
      holder.replaceChildren(stage.el);
      const papers = clues(state);
      foot.replaceChildren(keyHelp(),
        ...(papers.length ? [sign('Look it up', () => read(papers), { hint: hint('tab'), className: 'small' })] : []),
        ...(stage.confirm ? [sign(stage.confirm, () => cmd({ cmd: 'confirm' }), { className: 'small' })] : []),
        sign('Step back', () => close(), { className: 'small' }));
      values = state.puzzles[id].values;
      stage.sync(values, 0);
      stage.knobs[0].focus();
    },
    sync(state, dt) {
      if (state.puzzle !== id) return;
      values = state.puzzles[id].values;
      stage.sync(values, dt);
    },
    wrong(text) {
      remark.textContent = text;
      stage?.wrong?.();
      holder.animate([{ transform: 'none' }, { transform: 'translateX(-.4rem)' }, { transform: 'translateX(.4rem)' }, { transform: 'none' }], { duration: 260 });
    },
    on(action, state) {
      if (action === 'help') {
        open('help');
        return true;
      }
      const at = stage.knobs.indexOf(document.activeElement);
      if (action === 'tab') {
        const papers = clues(state);
        if (papers.length) read(papers); else sound('ui_error');
        return true;
      }
      if (at < 0) return false;
      if (action === 'left' || action === 'right') {
        const next = stage.knobs[at + (action === 'left' ? -1 : 1)];
        next?.focus();
        return true;
      }
      if (action === 'ok') {
        if (stage.ok) stage.ok(at); else cmd({ cmd: 'confirm' });
        return true;
      }
      if (!stage.confirm || (action !== 'up' && action !== 'down')) return false;
      turn(at, action === 'up' ? 1 : -1);
      return true;
    },
  };
}
