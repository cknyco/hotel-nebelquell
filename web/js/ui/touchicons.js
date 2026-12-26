/** What is engraved on the controls for fingers. The hints show the same pictures, see keycap.js. */
import { svg } from './dom.js';

const PICTURES = {
  use: '<path d="M15 26V13a3 3 0 0 1 6 0v9V9a3 3 0 0 1 6 0v13V11.500a3 3 0 0 1 6 0V24v-7a3 3 0 0 1 6 0v13c0 8-5 13-12 13c-6 0-9-2-12-7L8 27c-2-4 3-6.500 5-3.500z"/>',
  fire: '<path class="full" d="M5 14h36v9H25l-2 5h-6l-3 13H5l4-18H5z"/><path d="M23 28c4 0 5-2 5-5M39 14v-3"/>',
  knife: '<path class="full" d="M20 28L41 7c2 9-5 19-15 27z"/><path d="M22 30L10 42M7 39l6 6"/>',
  reload: '<path d="M39 24a15 15 0 1 1-5-11.200"/><path d="M35 5v9h-9"/><path class="full" d="M20 32V22c0-4 2-6 4-8c2 2 4 4 4 8v10z"/>',
  pockets: '<path d="M10 11h28v18c0 6-6 10-14 10s-14-4-14-10z"/><path d="M10 20h28"/><circle class="full" cx="24" cy="25.500" r="1.800"/>',
  notebook: '<path d="M14 7h23v34H14z"/><path d="M10 13h8M10 20h8M10 27h8M10 34h8M23 17h9M23 24h9"/>',
  plan: '<path d="M8 10h32v28H8z"/><path d="M8 24h12M26 24h14M26 10v6M26 30v8"/>',
  pause: '<path d="M18 13v22M30 13v22"/>',
  pet: '<g class="full"><path d="M24 23c6 0 11 6 11 11c0 4-3 5-6 4c-3-1-7-1-10 0c-3 1-6 0-6-4c0-5 5-11 11-11z"/><ellipse cx="11" cy="22" rx="3.600" ry="5"/><ellipse cx="19" cy="14" rx="3.800" ry="5.400"/><ellipse cx="29" cy="14" rx="3.800" ry="5.400"/><ellipse cx="37" cy="22" rx="3.600" ry="5"/></g>',
  walk: '<circle cx="24" cy="24" r="8"/><path d="M24 4l5 6H19zM24 44l5-6H19zM4 24l6-5v10zM44 24l-6-5v10z" class="full"/>',
};
/** What is meant by the names in the hints. To aim and to fire is one control. */
const SAME = { aim: 'fire', run: 'walk' };

export const touchIcon = (name) => svg('0 0 48 48', PICTURES[SAME[name] ?? name], 'finger-icon');
export const hasTouchIcon = (name) => (SAME[name] ?? name) in PICTURES;
