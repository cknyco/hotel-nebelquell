/** What the pictures of the introduction are put together from: plain shapes, light, lettering, small people, the cabin. */
import { wordmark } from './art.js';

export const box = (x, y, w, h, fill, more = '') => `<path fill="${fill}" d="M${x} ${y}h${w}v${h}h${-w}z" ${more}/>`;
export const disc = (x, y, r, fill, more = '') => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" ${more}/>`;
export const line = (d, stroke, width, more = '') => `<path fill="none" stroke="${stroke}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round" d="${d}" ${more}/>`;
export const shape = (fill, d, more = '') => `<path fill="${fill}" d="${d}" ${more}/>`;

/** From top to bottom, or as `more` says. stops: [place, colour, opacity]. */
export const shade = (id, stops, more = 'x2="0" y2="1"') => `<linearGradient id="${id}" ${more}>${stops.map(([at, color, alpha = 1]) =>
  `<stop offset="${at}" stop-color="${color}" stop-opacity="${alpha}"/>`).join('')}</linearGradient>`;
/** Light that fades towards its rim. */
export const glow = (id, color, strength) => `<radialGradient id="${id}"><stop offset="0" stop-color="${color}" stop-opacity="${strength}"/>
  <stop offset=".45" stop-color="${color}" stop-opacity="${strength * 0.38}"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></radialGradient>`;
/** Sun or moon, printed in three rings. */
export const halo = (x, y, r, fill) => disc(x, y, r * 2.1, fill, 'opacity=".09"') + disc(x, y, r * 1.5, fill, 'opacity=".13"') + disc(x, y, r, fill);

/** The name of the house in one ink, without the steam. */
export function lettering(x, y, width, ink) {
  const { viewBox, markup } = wordmark();
  return `<svg x="${x}" y="${y}" width="${width}" height="${width * 0.22}" viewBox="${viewBox}" style="--bone:${ink};--verdigris:${ink}">${markup.replace(/<g class="wm-steam">.*?<\/g>/, '')}</svg>`;
}

/** Somebody in a bathrobe or a long coat, seen from the front. x, y: where the feet are; height in picture units. */
export function figure(x, y, height, { robe, fold = robe, hair, skin }) {
  return `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${(height / 100).toFixed(3)})">
    ${shape(robe, 'M-17 0C-20-30-19-50-16-66C-14-78-8-81 0-81S14-78 16-66C19-50 20-30 17 0z')}
    ${line('M-1-80L4-52V0M-15-48H16M-9-66l-2 18M10-66l2 18', fold, 3)}
    ${disc(0, -90, 9, skin)}${shape(hair, 'M-10-89c-1-15 21-15 20 0c-3-6-17-6-20 0z')}</g>`;
}

/** A cabin of the cable car. Its grip on the cable is at 0, 0. inside: what is seen through the windows. */
export function cabin({ body, trim, inside, wire }, riders = '') {
  return `${line('M-26 0H26', wire, 6)}${line('M0 0C22 18 22 40 0 62', wire, 6)}${box(-88, 80, 176, 54, inside)}${riders}
    ${shape(body, 'M-92 76c0-10 6-14 16-14H76c10 0 16 4 16 14v8H-92zM-92 80h10v56h-10zM-35 80h8v56h-8zM27 80h8v56h-8zM82 80h10v56H82zM-92 130H92v40c0 14-8 20-20 20H-72c-12 0-20-6-20-20z')}
    ${box(-92, 146, 184, 9, trim)}`;
}

/** Jhon and Christoph from the side, hand in hand, on their way to the right. Christoph carries the suitcase. */
export function husbands() {
  const boots = '#2a201b', skinJ = '#c98f63', skinC = '#dba77c';
  const legs = (color, x) => line(`M${x} -46L${x - 9}-22L${x - 13}-2M${x + 2}-46L${x + 10}-24L${x + 9}-2`, color, 10) + line(`M${x - 13}-3h7M${x + 9}-3h7`, boots, 7);
  return `<g>
    <g transform="translate(26 -3)">${line('M2-68L-10-54L-25-46', '#1f6f70', 8)}${legs('#3a3431', 0)}
      ${shape('#25888a', 'M-12-44C-13-60-12-74-3-78C6-80 12-74 12-62V-42z')}${line('M9-74L11-43', '#ece8dc', 2.4)}
      ${line('M3-70L10-56L15-42', '#1f6f70', 8.5)}${shape(skinC, 'M-3-80v-8h9v9z')}
      ${shape(skinC, 'M-7-92c0-12 18-13 19-1l3 5l-3 1c0 6-3 9-8 9c-7 0-11-6-11-14z')}
      ${shape('#d8a94a', 'M-8-91c-1-15 19-17 20-4c-5-4-9-3-12-1c0 5-3 7-6 9z')}${shape('#241d1a', 'M0-88l2 5c4 0 7-1 10-1c0 5-3 8-8 8c-5-1-6-6-4-12z')}
      ${line('M0-92h11v3', '#0d0f10', 1.8)}
      <g transform="translate(16 -42)">${line('M-5 5q5-8 10 0', '#4a2c1a', 3)}${box(-15, 5, 31, 23, '#8a5530')}${line('M-8 5v23M9 5v23', '#4a2c1a', 2.5)}${disc(-1, 1, 3.8, skinC)}</g></g>
    <g transform="translate(-26 0)">${line('M4-68L14-56L25-49', '#b98622', 8.5)}${legs('#2c3d52', 0)}
      ${shape('#e0a92f', 'M-11-42C-13-60-12-74-3-78C6-80 12-74 12-62V-42z')}${shape('#2b2f35', 'M-12-45C-14-60-13-74-4-77C5-79 11-73 11-62V-45z')}
      ${line('M-11-68H10M-12-60H11M-12-52H11', '#454b53', 1.6)}${line('M1-70L-6-56L-2-43', '#e0a92f', 9)}${disc(-1, -41, 4, skinJ)}
      ${shape(skinJ, 'M-3-79v-9h9v9z')}${shape(skinJ, 'M-7-91c0-12 18-13 19-1l3 5l-3 1c0 6-3 9-8 9c-7 0-11-6-11-14z')}
      ${shape('#14100f', 'M-9-86c-4-20 9-25 19-21c5 1 6 6 3 9c-5-1-9 1-12 2c0 5-3 6-4 11c-3 1-4 1-6-1z')}</g>
    ${disc(0, -47, 4, skinC)}</g>`;
}
