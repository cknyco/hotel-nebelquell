/** What stands on the pages of Jhon's sketchbook: the pictures of persons, tools, places and evidence, and a black slip. */
import { h } from './dom.js';

/** Pencil drawing of a person behind the mask, a thing, a room or a piece of evidence, by its id. It has no paper of its own. */
const fileOf = (id) => `assets/case/${id}.webp`;
export const casePicture = ({ id }) => h('img', { class: 'case-picture', loading: 'lazy', src: fileOf(id), alt: '' });

/** Fetches all 27 once, before he opens the sketchbook for the first time, so that none is missing on the page. */
let fetched = null;
export function fetchPictures({ case: { columns, facts } }) {
  fetched ??= [...columns.flatMap(({ options }) => options), ...facts].map(({ id }) => Object.assign(new Image(), { src: fileOf(id) }));
}

/** A black slip with a silver edge, word for word; the last line is signed. */
export function slip(clue) {
  const lines = clue.text.split('\n').filter(Boolean), signed = lines.pop();
  return h('article', { class: 'black-slip' }, h('h2', {}, clue.title), lines.map((line) => h('p', {}, line)), h('p', { class: 'signed' }, signed));
}
