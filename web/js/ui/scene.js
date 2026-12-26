/** The Kurhaus in the snow, as a travel poster of 1910 would have printed it. One drawing, seven times of day. The introduction
 *  (introthen.js, intronow.js) uses its peaks, trees and house again. */
import { seeded } from './art.js';

const PALETTES = {
  night: {
    sky: ['#070b0d', '#142423', '#2b4a46'], far: '#1b2c2c', farLit: '#4f6a66', mid: '#121d1d', midLit: '#7d958e',
    wall: '#0f1717', wallLit: '#1c2a29', roof: '#26443f', dome: '#4d8c7d', window: '#070b0b', lit: '#f0c474',
    pool: '#8fd8c1', snow: ['#6f8781', '#334946', '#1d2d2b'], fir: '#0a1010', disc: '#ece8dc', discAt: [1440, 190, 56],
    line: '#a9c4bb', car: 0.56,
  },
  ring: {
    sky: ['#31405a', '#c98a8f', '#f6c9a6'], far: '#8a6a80', farLit: '#f3b7a8', mid: '#5d5068', midLit: '#f7d0bb',
    wall: '#3b3a4c', wallLit: '#6a5a68', roof: '#4c6f6c', dome: '#7fb3a4', window: '#23263a', lit: '#ffe0a0',
    pool: '#23263a', snow: ['#fbe3d6', '#e6b6ad', '#a37b89'], fir: '#2c2f40', disc: '#fff3d6', discAt: [800, 420, 78],
    line: '#fff0e2', car: 0.3,
  },
  rescued: {
    sky: ['#13202c', '#3c5a68', '#9fb6b4'], far: '#3a5360', farLit: '#a9c0c0', mid: '#26394a', midLit: '#c9d8d3',
    wall: '#1a2733', wallLit: '#2b3d49', roof: '#33564f', dome: '#5f9788', window: '#0c141b', lit: '#0c141b',
    pool: '#0c141b', snow: ['#dfe8e3', '#8fa8aa', '#4b6470'], fir: '#14202a', disc: '#dfe8e3', discAt: [330, 270, 34],
    line: '#e8f0ec', car: 0.38,
  },
  late: {
    sky: ['#7f949b', '#cfd4c8', '#f3ead0'], far: '#93a3a4', farLit: '#f4eedd', mid: '#6d8083', midLit: '#fbf7ea',
    wall: '#56666a', wallLit: '#7d8b8b', roof: '#5f877e', dome: '#7fb0a2', window: '#334044', lit: '#f7dc9c',
    pool: '#334044', snow: ['#fffdf4', '#d8dccf', '#9dabab'], fir: '#43535a', disc: '#fffbe8', discAt: [820, 330, 92],
    line: '#ffffff', car: 0.93,
  },
  /** Before sunrise, and every window dark. */
  peace: {
    sky: ['#16213a', '#4a5f86', '#c3b4c0'], far: '#46557a', farLit: '#c9bccb', mid: '#2c3a58', midLit: '#a9b4cc',
    wall: '#1c2740', wallLit: '#2c3a5a', roof: '#34566a', dome: '#6f9fa8', window: '#0d1424', lit: '#0d1424',
    pool: '#0d1424', snow: ['#dfe3f0', '#98a5c4', '#56668c'], fir: '#131c30', disc: '#f4f0ff', discAt: [330, 330, 40],
    line: '#eef0ff', car: 0.42,
  },
  /** The spring after it: sun on the last snow. */
  midnight: {
    sky: ['#5fa3c7', '#bfe0dc', '#fdf0c8'], far: '#7f9fb0', farLit: '#fdf3dc', mid: '#5a7f7a', midLit: '#e9efd2',
    wall: '#8a6f55', wallLit: '#c9a87c', roof: '#3f7f74', dome: '#6fc0ae', window: '#4a5a5c', lit: '#fff2b8',
    pool: '#a9ecdc', snow: ['#d9e8a8', '#9cc081', '#5f8f63'], fir: '#2c5a45', disc: '#fffbe0', discAt: [1130, 370, 78],
    line: '#fdfff0', car: 0.62,
  },
  /** Every lamp in the house. */
  guests: {
    sky: ['#120d22', '#33235a', '#7a4a78'], far: '#2a2148', farLit: '#7f6aa6', mid: '#1c1636', midLit: '#a48fc4',
    wall: '#2b1c30', wallLit: '#4a2f3c', roof: '#3a4c66', dome: '#7fa8b8', window: '#ffd98a', lit: '#fff0bd',
    pool: '#9ff0dc', snow: ['#ffd9a0', '#9a78a0', '#3c2d58'], fir: '#120d22', disc: '#fff3d6', discAt: [250, 325, 50],
    line: '#ffe6c0', car: 0.93,
  },
};

/** A peak: dark silhouette, and a ragged lit face on its right side. */
export function peak([x, y, left, right], base, dark, lit, rnd) {
  const edge = [];
  for (let i = 1; i <= 7; i++) {
    const t = i / 7;
    edge.unshift(`${(x + (i % 2 ? 1 : -0.6) * (10 + rnd() * 26) * t + left * -0.12 * t).toFixed(0)} ${(y + (base - y) * t * 0.82).toFixed(0)}`);
  }
  return `<path fill="${dark}" d="M${x - left} ${base}L${x} ${y}L${x + right} ${base}Z"/>`
    + `<path fill="${lit}" d="M${x} ${y}L${x + right * 0.5} ${y + (base - y) * 0.47}L${x + right * 0.86} ${base}L${edge.join('L')}Z"/>`;
}

export function windows(x, y, cols, rows, dx, dy, fill, w = 9, height = 17) {
  let d = '';
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    d += `M${x + c * dx} ${y + r * dy + height}v${-height + 4}a${w / 2} 4 0 0 1 ${w} 0v${height - 4}z`;
  }
  return `<path fill="${fill}" d="${d}"/>`;
}

export const fir = (x, y, s, fill) => `<path fill="${fill}" d="M${x} ${y - 90 * s}l${12 * s} ${30 * s}h${-5 * s}l${13 * s} ${28 * s}`
  + `h${-6 * s}l${15 * s} ${32 * s}h${-58 * s}l${15 * s} ${-32 * s}h${-6 * s}l${13 * s} ${-28 * s}h${-5 * s}z"/>`;

/** The house: a tower with a copper dome, two wings, and the glazed gallery leading to the domed bathhouse. */
export function kurhaus(p) {
  const wing = (x) => `<path fill="${p.wall}" d="M${x} 742v-96h190v96z"/><path fill="${p.roof}" d="M${x - 8} 648l22-44h162l22 44z"/>`
    + windows(x + 14, 662, 8, 2, 22, 34, p.window);
  return `<g>${wing(842)}${wing(1172)}
    <path fill="${p.wallLit}" d="M1026 742V590h152v152z"/><path fill="${p.roof}" d="M1016 592l26-52h120l26 52z"/>
    ${windows(1042, 612, 6, 2, 22, 38, p.window)}${windows(1042, 688, 2, 1, 22, 0, p.window)}${windows(1130, 688, 2, 1, 22, 0, p.window)}
    <path fill="${p.wall}" d="M1076 545v-74h52v74z"/><path fill="${p.dome}" d="M1068 474c0-34 20-34 28-58c2-7 4-14 6-30c2 16 4 23 6 30c8 24 28 24 28 58z"/>
    ${windows(1084, 492, 2, 1, 27, 0, p.window, 10, 26)}
    <path fill="${p.wallLit}" d="M1362 742v-58h104v58z"/>${windows(1368, 694, 5, 1, 20, 0, p.pool, 11, 36)}
    <path fill="${p.wall}" d="M1466 742v-86h112v86z"/><path fill="${p.dome}" d="M1460 658c0-46 40-62 62-62s62 16 62 62z"/>
    ${windows(1478, 678, 4, 1, 24, 0, p.pool, 14, 46)}
    <path fill="${p.lit}" d="M878 713v-13a4.5 4 0 0 1 9 0v13z"/>
    <path fill="${p.window}" d="M1086 742v-34a16 16 0 0 1 32 0v34z"/></g>`;
}

/** Cable from the station above the house down into the valley on the left; the car hangs at p.car (0 low, 1 station). */
function cableCar(p) {
  const at = (t) => [60 + 1480 * t, 660 - 330 * t + 150 * t * (1 - t)];
  const points = Array.from({ length: 21 }, (_, i) => at(i / 20).map((n) => n.toFixed(0)).join(' '));
  const [x, y] = at(p.car);
  return `<path fill="none" stroke="${p.line}" stroke-opacity=".55" stroke-width="1.6" d="M${points.join('L')}"/>
    <path fill="${p.wall}" d="M1500 336l40-14 46 14v34h-86z"/><path fill="${p.wall}" d="M1520 368l-26 190h12l34-190z"/>
    <g transform="translate(${x} ${y})"><path stroke="${p.line}" stroke-width="2" fill="none" d="M0 0V16"/>
    <path fill="${p.fir}" d="M-21 16h42l4 7v22c0 5-3 8-8 8h-34c-5 0-8-3-8-8V23z"/>
    <path fill="${p.car === 0.93 ? p.window : '#f0c474'}" d="M-17 24h9v14h-9zM-4 24h9v14h-9zM9 24h9v14H9z"/></g>`;
}

/** Herr Glocke's bell, the wrong way up on the grass, with snowdrops in it. */
function bellOfFlowers() {
  const drop = ([x, y, lean]) => `<path fill="none" stroke="#3f7f4a" stroke-width="5" d="M${x} 800Q${x + lean * 0.2} ${y + 40} ${x + lean} ${y}q${lean * 0.4} -16 ${lean * 0.7} 6"/>
    <path fill="#fffef6" stroke="#8fb09a" stroke-width="1.6" d="M${x + lean * 1.7} ${y + 4}c-17 10-19 32-11 44l11-9 11 9c8-12 6-34-11-44z"/>`;
  const flowers = [[330, 640, -34], [372, 606, -18], [410, 588, 12], [452, 604, 26], [490, 646, 36], [392, 660, -30], [436, 664, 22]].map(drop).join('');
  return `<g transform="translate(70 158) scale(.62)"><ellipse cx="412" cy="962" rx="190" ry="20" fill="#2c5a45" opacity=".45"/>${flowers}
    <path fill="#8a6630" d="M232 772h360c-4 26-26 34-40 60c-16 32-18 74-50 104c-22 20-52 26-90 26s-68-6-90-26c-32-30-34-72-50-104c-14-26-36-34-40-60z"/>
    <path fill="#b98d45" d="M268 786h110c-18 46-20 110 4 172c-26-2-46-8-60-22c-32-30-34-72-50-104c-6-14-10-30-4-46z"/>
    <path fill="none" stroke="#d6ae62" stroke-width="7" d="M232 774h360M262 812h300M306 912h212"/><path fill="none" stroke="#3a2a12" stroke-width="7" stroke-linejoin="round" d="M470 776l-14 38 18 26-22 34 12 30"/></g>`;
}

/** Two and two on the terrace in the light of the windows, and a dachshund between them. */
function dancers() {
  const pair = ([x, y, s, turn], i) => `<g transform="translate(${x} ${y}) scale(${s * turn} ${s})"><circle cx="-13" cy="-92" r="9"/><circle cx="14" cy="-${i % 2 ? 88 : 94}" r="9"/>
    <path d="M-22-80q9-7 18 0l3 30 7 26-9 2-7-22-9 24 5 20h-9l-4-22 5-26zM6-80q9-7 18 0l2 28 13 46-9 2-11-38-9 14-9 26-8-4 13-42z"/><path class="arms" d="M-6-74L-2-112 8-74M-21-72l14 16 20-2"/></g>`;
  const pairs = [[760, 806, 0.72, 1], [846, 792, 0.62, -1], [925, 812, 0.8, 1], [1012, 786, 0.62, 1], [1098, 812, 0.84, -1], [1176, 784, 0.62, 1], [1262, 810, 0.8, -1], [1348, 788, 0.64, 1], [672, 814, 0.78, -1]].map(pair).join('');
  return `<g fill="#1a1026" stroke="none">${pairs}<path transform="translate(-240 105) scale(.75)" d="M1086 934c4-8 12-10 22-10h34l8-12 6 6 12 4-2 7-14 4-4 14h-5v-11h-34v11h-5v-12c-6 0-10-6-14-12z"/></g>
    <style>.arms { fill: none; stroke: #1a1026; stroke-width: 6; stroke-linecap: round; stroke-linejoin: round; }</style>`;
}
const EXTRA = { midnight: bellOfFlowers, guests: dancers };

export function scene(name) {
  const p = PALETTES[name];
  const rnd = seeded(11);
  const [dx, dy, dr] = p.discAt;
  const far = [[90, 420, 330, 260], [560, 350, 380, 330], [980, 300, 330, 300], [1560, 210, 330, 260], [1210, 175, 440, 400]];
  const mid = [[-40, 520, 300, 330], [330, 500, 330, 300], [760, 540, 320, 300], [1490, 430, 380, 330]];
  const contour = [0, 1, 2, 3, 4].map((i) => `<path d="M-20 ${812 + i * 26}C260 ${742 + i * 34} 470 ${868 + i * 20} 800 ${806 + i * 26}`
    + `S1330 ${748 + i * 32} 1620 ${800 + i * 30}" stroke-opacity="${0.5 - i * 0.09}"/>`).join('');
  const firs = [[770, 760, 0.9], [806, 772, 1.2], [742, 780, 1.1], [1388, 762, 0.7], [700, 792, 0.8], [1596, 790, 1.4]]
    .map(([x, y, s]) => fir(x, y, s, p.fir)).join('');
  return `<defs><linearGradient id="sky-${name}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${p.sky[0]}"/>
      <stop offset=".62" stop-color="${p.sky[1]}"/><stop offset="1" stop-color="${p.sky[2]}"/></linearGradient>
    <linearGradient id="snow-${name}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${p.snow[0]}"/>
      <stop offset=".35" stop-color="${p.snow[1]}"/><stop offset="1" stop-color="${p.snow[2]}"/></linearGradient></defs>
    <path fill="url(#sky-${name})" d="M0 0h1600v1000H0z"/>
    <circle cx="${dx}" cy="${dy}" r="${dr * 2.1}" fill="${p.disc}" opacity=".07"/><circle cx="${dx}" cy="${dy}" r="${dr * 1.5}" fill="${p.disc}" opacity=".1"/>
    <circle cx="${dx}" cy="${dy}" r="${dr}" fill="${p.disc}"/>
    ${far.map((m) => peak(m, 860, p.far, p.farLit, rnd)).join('')}${mid.map((m) => peak(m, 860, p.mid, p.midLit, rnd)).join('')}
    ${cableCar(p)}${kurhaus(p)}
    <path fill="${p.snow[2]}" d="M-20 1010V800C260 730 470 856 800 794C900 772 960 742 1100 742C1290 742 1430 736 1620 776V1010z"/>
    <path fill="url(#snow-${name})" d="M-20 1010V800C260 730 470 856 800 794C900 772 960 742 1100 742C1290 742 1430 736 1620 776V1010z"/>
    <g fill="none" stroke="${p.line}" stroke-width="2.2">${contour}</g>${firs}${EXTRA[name]?.() ?? ''}`;
}
