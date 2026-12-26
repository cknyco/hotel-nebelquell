/**
 * The case of "The Night of the Masks": who opened the old spring, with what and where. Pure functions, nothing is changed and
 * nothing is remembered here; the state is state.case, see CaseState in types.js. The people, things and rooms are world.case.
 *
 *   deal(world, seed)          the case of a night: {answer, spots}. The same seed is the same case
 *   clue(world, dealt, fact)   what one slip says: {fact, column, holds, title, text, means}
 *   ruledOut(world, clues)     what the clues strike out: {who: {wimmer: ['smokes'], ...}, tool: {...}, place: {...}}
 *   left(world, clues)         who, what and where is still possible: {who: ['tobler', ...], tool: [...], place: [...]}
 *   wanted(world, clues)       facts whose slips still help: those of columns with more than one name left
 *   check(answer, guess)       the columns of an accusation that are right: ['who', 'place']
 *
 * Nothing but the clues may tell the answer. So the places are drawn from dice of their own, and there are always nine slips.
 */
import { pick } from './rng.js';

const SLIPS = 9;
const each = (world, of) => Object.fromEntries(world.case.columns.map(column => [column.id, of(column)]));

/** `count` different ones out of a list, in random order. */
function draw(dice, list, count) {
  const rest = [...list], drawn = [];
  while (drawn.length < count) drawn.push(...rest.splice(rest.indexOf(pick(dice, rest)), 1));
  return drawn;
}

export function deal(world, seed) {
  const { facts, spots, old } = world.case;
  const cards = { rngState: (seed ^ 0x5eed0a11) >>> 0 }, walk = { rngState: (seed ^ 0x3a5cf00d) >>> 0 };
  const answer = each(world, ({ options }) => pick(cards, options).id);

  const isOld = ({ room }) => old.rooms.includes(room), always = spots.filter(spot => spot.always);
  const inOld = draw(walk, spots.filter(isOld), pick(walk, old.slips));
  const inNew = draw(walk, spots.filter(spot => !isOld(spot) && !spot.always), SLIPS - always.length - inOld.length);
  const places = draw(walk, [...always, ...inOld, ...inNew], SLIPS);
  return { answer, spots: Object.fromEntries(facts.map(({ id }, i) => [id, places[i].id])) };
}

const columnOf = (world, id) => world.case.columns.find(column => column.id === id);
const factsOf = (world, column) => world.case.facts.filter(fact => fact.column === column);

/** Does a fact hold for one of the six of its column? */
const applies = (world, { id, column }, option) => Boolean(option.facts[factsOf(world, column).findIndex(fact => fact.id === id)]);

export function clue(world, { answer }, fact) {
  const def = world.case.facts.find(({ id }) => id === fact), { column, title } = def;
  const holds = applies(world, def, columnOf(world, column).options.find(({ id }) => id === answer[column]));
  const { text, means } = holds ? def.yes : def.no;
  return { fact, column, holds, title, text, means };
}

export function ruledOut(world, clues) {
  return each(world, ({ id, options }) => {
    const told = clues.filter(({ column }) => column === id);
    const against = option => told.filter(({ fact, holds }) => applies(world, { id: fact, column: id }, option) !== holds).map(({ fact }) => fact);
    return Object.fromEntries(options.map(option => [option.id, against(option)]).filter(([, facts]) => facts.length));
  });
}

export function left(world, clues) {
  const out = ruledOut(world, clues);
  return each(world, ({ id, options }) => options.map(option => option.id).filter(option => !out[id][option]));
}

export function wanted(world, clues) {
  const open = left(world, clues);
  return world.case.facts.filter(({ id, column }) => open[column].length > 1 && !clues.some(({ fact }) => fact === id)).map(({ id }) => id);
}

export const check = (answer, guess) => Object.keys(answer).filter(column => answer[column] === guess[column]);
