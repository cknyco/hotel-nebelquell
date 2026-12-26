/**
 * The ballroom round the Midnight Clock, drawn: far() is the wall with its mirrors, the clock without its dial and rings, and the guests beside it;
 * near() are the guests between us and the clock, and the two men from behind; dial() is the face of the clock. 1600 x 1000 units, but both
 * pictures go on beyond their sides for wider windows. Forty-one guests, and the one who did it.
 */
import { seeded } from './art.js';
import { box, disc, glow, line, shade, shape } from './introkit.js';
import { backs, guest } from './masks.js';

/** Where things are in the room, for the camera in accuse.js. */
export const PLACE = { middle: 800, dial: 215, radius: 125, rings: [438, 574, 710], men: [800, 990] };

/** x, y, size of every guest; the six of the case stand where one sees them. */
const FAR = [[136, 790, 0.72], [220, 786, 0.72], [304, 790, 0.72], [388, 786, 0.72], [470, 790, 0.72], [96, 816, 0.8], [178, 820, 0.8], [262, 816, 0.8], [346, 820, 0.8], [430, 816, 0.8], [514, 820, 0.8], [592, 824, 0.84]]
  .flatMap(([x, y, size]) => [[x, y, size], [1600 - x, y, size]]);
const MID = [[10, 900, 1], [128, 908, 1.04], [250, 900, 1], [374, 910, 1.06], [486, 902, 1]].flatMap(([x, y, size]) => [[x, y, size], [1600 - x, y, size]]);
const FRONT = [[-70, 1150, 1.44], [62, 1166, 1.5], [190, 1154, 1.46], [312, 1170, 1.52]].flatMap(([x, y, size]) => [[x, y, size], [1600 - x, y, size]]);
const SUSPECTS = [2, 3, 4, 5, 6, 7];                       // of the middle row
const crowd = (list, seed, from) => { const rnd = seeded(seed); return list.map(([x, y, size], i) => ({ x, y, size, turn: Math.floor(rnd() * 40), lean: (rnd() - 0.5) * 9, i: from + i })); };
export const GUESTS = FAR.length + MID.length + FRONT.length;        // the forty-one and one more

const mirror = (x) => `${shape('#6b4d22', `M${x - 112} 720V300a112 112 0 0 1 224 0V720z`)}${shape('#a87c34', `M${x - 104} 712V300a104 104 0 0 1 208 0V712z`)}${shape('url(#br-glass)', `M${x - 92} 702V300a92 92 0 0 1 184 0V702z`)}
  ${shape('#fff', `M${x - 60} 702L${x + 20} 240L${x + 50} 262L${x - 24} 702z`, 'opacity=".05"')}${[-40, 34].map((dx, i) => `${disc(x + dx, 400 + i * 40, 26, 'url(#br-lamp)')}${disc(x + dx, 400 + i * 40, 3, '#fff0c4')}`).join('')}`;
const pillar = (x) => `${box(x - 26, -60, 52, 820, '#1c2a2b')}${box(x - 26, -60, 14, 820, '#2b3d3c')}${box(x - 34, 744, 68, 22, '#a87c34')}${box(x - 34, 60, 68, 16, '#a87c34')}`;
const garland = (x0, y0, x1, y1, sag, colors) => Array.from({ length: 15 }, (_, i) => { const u = i / 14, x = x0 + (x1 - x0) * u, y = y0 + (y1 - y0) * u + Math.sin(u * Math.PI) * sag; return shape(colors[i % colors.length], `M${x.toFixed(0)} ${y.toFixed(0)}l${(x1 - x0) / 15} ${i % 2 ? 9 : -9}l0 13l${-(x1 - x0) / 15} ${i % 2 ? -9 : 9}z`); }).join('');

/** The clock as it stands in the room: walnut, green marble, gilt, the night sky behind its rings. */
function clock() {
  const [a, , c] = PLACE.rings, x = PLACE.middle, r = PLACE.radius;
  return `${box(590, 838, 420, 26, '#1f2c2b')}${box(606, 818, 388, 22, '#2c3d3b')}${box(622, 336, 356, 484, '#5b3520')}${box(622, 336, 40, 484, '#6f4328')}${box(938, 336, 40, 484, '#43261a')}
    ${[646, 954].map((px) => `${box(px - 17, 372, 34, 428, '#24413c')}${box(px - 17, 372, 9, 428, '#3a6159')}${box(px - 24, 352, 48, 22, '#c79a4c')}${box(px - 24, 796, 48, 22, '#c79a4c')}${box(px - 20, 344, 40, 8, '#e3c07a')}`).join('')}
    ${box(682, 356, 236, 452, '#c79a4c')}${box(690, 364, 220, 436, '#131b38')}${Array.from({ length: 46 }, (_, i) => disc(700 + (i * 83) % 202, 372 + (i * 137) % 420, 1 + (i % 3) * 0.7, '#e3c07a', 'opacity=".7"')).join('')}
    ${[a, PLACE.rings[1], c].map((y) => disc(x, y, 62, '#0b1022')).join('')}
    ${box(596, 316, 408, 22, '#7a4a2c')}${box(610, 304, 380, 13, '#43261a')}
    ${shape('#5b3520', `M680 306C676 268 664 250 648 232C660 120 720 60 800 60S940 120 952 232C936 250 924 268 920 306z`)}${line('M664 300C622 296 612 252 640 244C660 240 666 262 650 266M936 300C978 296 988 252 960 244C940 240 934 262 950 266', '#c79a4c', 9)}
    ${disc(x, PLACE.dial, r + 20, '#a87c34')}${disc(x, PLACE.dial, r + 14, '#e3c07a')}${disc(x, PLACE.dial, r + 4, '#6b4d22')}
    ${shape('#c79a4c', 'M786 62a24 24 0 1 0 28-34a19 19 0 1 1-28 34z')}${[[752, 58, 9], [848, 58, 9], [800, 14, 7]].map(([px, py, s]) => shape('#e3c07a', `M${px} ${py - s}l${s * 0.3} ${s * 0.7}h${s * 0.8}l${-s * 0.6} ${s * 0.5}l${s * 0.3} ${s * 0.8}l${-s * 0.8} ${-s * 0.5}l${-s * 0.8} ${s * 0.5}l${s * 0.3} ${-s * 0.8}l${-s * 0.6} ${-s * 0.5}h${s * 0.8}z`)).join('')}
    ${shape('#d9dcd0', 'M598 864C592 820 604 800 614 760C618 720 612 700 626 690C640 712 634 748 646 770C662 790 650 822 672 838C690 850 700 858 704 864z')}${shape('#b3b8aa', 'M606 864C606 836 616 818 624 790C634 812 640 838 656 852L662 864z')}`;
}

export function far() {
  const all = crowd(FAR, 7, 0);
  return `<defs>${shade('br-wall', [[0, '#1d2322'], [0.55, '#33302a'], [1, '#211d19']])}${shade('br-glass', [[0, '#2c3f55'], [0.6, '#1d2933'], [1, '#141b20']])}${shade('br-floor', [[0, '#3a2316'], [1, '#1a100a']])}${glow('br-lamp', '#ffcf7a', 0.85)}${glow('br-warm', '#ffc46b', 0.55)}</defs>
    ${box(-400, -300, 2400, 1400, 'url(#br-wall)')}${[-200, 40, 560, 1040, 1560, 1800].map((x) => box(x - 3, -300, 6, 1100, '#2a2723')).join('')}${mirror(300)}${mirror(1300)}${mirror(-180)}${mirror(1780)}${pillar(500)}${pillar(1100)}${pillar(40)}${pillar(1560)}
    ${box(-400, 748, 2400, 14, '#57402a')}${shape('url(#br-floor)', 'M-400 762H2000V1400H-400z')}${line(Array.from({ length: 25 }, (_, i) => `M${800 + (i - 12) * 74} 762L${800 + (i - 12) * 240} 1400`).join(''), '#120b07', 2.4, 'opacity=".6"')}
    ${disc(800, 430, 640, 'url(#br-warm)')}<ellipse cx="800" cy="880" rx="420" ry="90" fill="url(#br-warm)"/>
    ${garland(-60, 40, 520, 96, 90, ['#a5483a', '#c9b98a'])}${garland(1080, 96, 1660, 40, 90, ['#2f766c', '#c9b98a'])}${garland(300, -20, 700, 40, 70, ['#2f766c', '#a5483a'])}${garland(900, 40, 1300, -20, 70, ['#a5483a', '#c9b98a'])}
    ${clock()}${all.map((one) => guest(one, one.i)).join('')}`;
}

/** world: for the six persons; order: which of them stands where, so that nothing can be learned from the place. */
export function near(persons, together) {
  const mid = crowd(MID, 23, FAR.length), front = crowd(FRONT, 31, FAR.length + MID.length);
  SUSPECTS.forEach((at, i) => { mid[at].who = persons[(i * 5 + 2) % 6]; mid[at].lean = 0; });
  return `${mid.map((one) => guest(one, one.i)).join('')}<g class="men" transform="translate(${PLACE.men.join(' ')}) scale(1.02)"><ellipse cx="0" cy="4" rx="${together ? 150 : 80}" ry="13" fill="#000" opacity=".45"/>${backs(together)}</g>${front.map((one) => guest(one, one.i)).join('')}`;
}

/** The face of the clock, 400 x 400: midnight blue, gilt numerals, the moon and the stars. It stopped at a quarter to twelve. */
export function dial() {
  const numerals = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'].map((name, i) => { const a = i * Math.PI / 6; return `<text x="${(200 + 146 * Math.sin(a)).toFixed(1)}" y="${(200 - 146 * Math.cos(a)).toFixed(1)}" dy=".34em" text-anchor="middle">${name}</text>`; }).join('');
  const ticks = Array.from({ length: 60 }, (_, i) => `<path d="M200 ${i % 5 ? 14 : 12}V${i % 5 ? 21 : 27}" stroke-width="${i % 5 ? 1.6 : 4}" transform="rotate(${i * 6} 200 200)"/>`).join('');
  const stars = Array.from({ length: 34 }, (_, i) => { const a = i * 2.4, far = 24 + 88 * Math.sqrt(i / 34); return disc((200 + far * Math.cos(a)).toFixed(1), (200 + far * Math.sin(a)).toFixed(1), 0.9 + (i % 3) * 0.7, '#e3c07a', 'opacity=".75"'); }).join('');
  const hand = (long, wide) => `M${-wide} 26L${-wide * 0.7} ${-long * 0.7}L${-wide * 1.9} ${-long * 0.76}L0 ${-long}L${wide * 1.9} ${-long * 0.76}L${wide * 0.7} ${-long * 0.7}L${wide} 26Q0 34 ${-wide} 26z`;
  return `<defs><radialGradient id="br-night" cx=".5" cy=".42"><stop offset="0" stop-color="#2b3a74"/><stop offset=".6" stop-color="#18224a"/><stop offset="1" stop-color="#0d1430"/></radialGradient></defs>
    <circle cx="200" cy="200" r="200" fill="url(#br-night)"/>${stars}<circle cx="200" cy="200" r="118" fill="none" stroke="#a87c34" stroke-width="1.4"/><g stroke="#e3c07a">${ticks}</g><g class="c-numerals">${numerals}</g>
    ${shape('#e3c07a', 'M200 246a21 21 0 1 0 17 33a17 17 0 1 1-17-33z')}
    <g class="c-hand small"><path transform="translate(200 200)" d="${hand(96, 7)}"/></g><g class="c-hand big"><path transform="translate(200 200)" d="${hand(142, 5)}"/></g><circle cx="200" cy="200" r="10" fill="#f6dc9c"/><circle cx="200" cy="200" r="4" fill="#6b4d22"/>`;
}
