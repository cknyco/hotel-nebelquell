/** Pictures of the items, rendered from the models that lie in the rooms (src/icons.py), and drawings of the four bell
 *  animals in the manner of a printed spa price list. Classes: k solid ink, p paper. */
import { h } from './dom.js';

const ANIMALS = {
  bell_lark: `<path class="k" d="M14 40l12-7c2-9 9-14 17-13l5-7l1 8c8 4 12 12 20 17l24 20l-20-5c-6 8-14 12-23 12c-13 0-23-8-25-20z"/>
    <path class="k" d="M44 64l-3 16h-7v3h18v-3h-7l4-15zM56 63l3 17h-5v3h18v-3h-8l-3-18z"/><circle class="p" cx="34" cy="31" r="2.600"/><path class="p" d="M50 42c9 3 17 9 26 16c-11 0-21-5-26-16z"/>`,
  bell_blackbird: `<path class="t" d="M6 34l18-4v7z"/><path class="k" d="M20 30c3-9 11-14 20-12c9 2 13 8 18 14c8 9 22 14 38 34l-9 3l-22-8c-6 6-13 8-21 7c-14-1-22-11-22-24z"/>
    <path class="k" d="M42 66l-4 14h-8v3h20v-3h-7l4-13zM55 66l4 14h-6v3h20v-3h-9l-4-15z"/><circle class="p" cx="33" cy="28" r="3.400"/><circle class="k" cx="33" cy="28" r="1.500"/><path class="p" d="M46 42c12 2 24 9 34 19c-14 0-28-6-34-19z"/>`,
  bell_stag: `<path class="k" d="M34 40c-4-3-7-6-8-10l-8-3l9-1l-7-14l10 11l1-15l4 16l5 9l7-7l3-16l2 14l9-7l-7 11l6 2l-12 2c-3 5-6 7-9 8l2 8c8 5 22 3 33 6c8 2 11 8 11 15l-3 1l-3-6l-2 26h-6l-3-22c-7 3-14 3-21 1l-3 21h-6l-1-26c-7-6-8-14-8-19c-5 1-9 1-13-1c0-4 5-7 11-10z"/>
    <circle class="p" cx="31" cy="46" r="1.800"/>`,
  bell_ox: `<path class="k" d="M8 42c-4-5-4-11-2-16c2 6 6 8 11 9c5-3 11-3 15 0c5-1 9-3 11-9c2 6 1 11-2 15c6-6 12-7 20-6c10 1 22-1 29 4c4 3 5 9 5 16l2 22l-3 1l-3-18l-3 5l1 21h-8l-2-20c-8 3-18 4-28 2l-1 18h-8l-2-21c-3-2-5-4-7-6c-2 5-6 8-10 8c-7 0-11-6-12-14z"/>
    <circle class="p" cx="18" cy="44" r="2"/><path class="p" d="M19 58c3 2 6 2 9 0l-1 4c-2 1-5 1-7 0z"/>`,
};

export const itemIcon = (type) => h('img', { class: 'icon', src: `assets/items/${type}.webp`, alt: '' });
/** By the sound of the bell. */
export const animalMarkup = (sound) => ANIMALS[sound];
