/** The case as Jhon's sketchbook knows it: the slips that were found, the names he has struck out himself, and the rings that are lit. Never from
 *  state.case.answer. No DOM. */
import { rulesOf } from '../sim/difficulty.js';
import { ruledOut } from '../sim/case.js';
import { cluesOf, marksOf } from '../sim/evidence.js';

/**
 * The three columns: [{id, title, lit, facts, options, open, clear}].
 *   facts    the three places for the evidence: {id, title, clue: see clue() in sim/case.js, or null}
 *   options  the six, each as in world.case plus: struck (he has struck it out; a lit column strikes all but its ring), and why: the reason the
 *            slips give against it, in two or three words, where the sketchbook strikes out itself (Relaxed) or the column is settled, else '': a
 *            reason that came only with a right mark would tell whoever strikes out everybody who it was
 *   open     those he has not struck out; clear: the only one left, or null
 * clues: fewer than all, to show how it was before. pending: "column:option" keys that are drawn as not struck yet (a slip strikes them now).
 */
export function columnsOf(world, state, clues = cluesOf(world, state), pending = []) {
  const { rings, lit } = state.case, out = ruledOut(world, clues), marks = marksOf(world, state), says = rulesOf(state).notebookStrikes;
  return world.case.columns.map(({ id, title, options }) => {
    const facts = world.case.facts.filter(({ column }) => column === id), isLit = lit.includes(id);
    /** The property that this one has and the guilty one has not, or the other way round. */
    const reason = (fact) => {
      const { yes, no } = facts.find((one) => one.id === fact);
      return (clues.find((one) => one.fact === fact).holds ? no : yes).label;
    };
    const all = options.map((option) => {
      const against = out[id][option.id] ? out[id][option.id][0] : null;
      const struck = isLit ? option.id !== rings[id] : marks[id].includes(option.id) && !pending.includes(`${id}:${option.id}`);
      return { ...option, struck, why: against && (says || isLit) ? reason(against) : '' };
    });
    const open = all.filter((option) => !option.struck);
    return { id, title, lit: isLit, options: all, open, clear: open.length === 1 ? open[0] : null,
      facts: facts.map((fact) => ({ id: fact.id, title: fact.title, clue: clues.find((one) => one.fact === fact.id) ?? null })) };
  });
}
