/** Pictures 1 to 3 of the introduction: the Kurhaus as it was. 1600 x 1000, in the manner of the title poster; the words lie over
 *  the lower third. What moves has a class that begins with `ip-`, see css/intro.css. */
import { seeded } from './art.js';
import { box, cabin, disc, figure, glow, halo, lettering, line, shade, shape } from './introkit.js';
import { fir, kurhaus, peak } from './scene.js';

const peaks = (list, dark, lit, rnd) => list.map((m) => peak(m, 860, dark, lit, rnd)).join('');

/** 1. A mild evening in a good year: every window lit, guests on the terrace, a cabin on its way up. */
export function evening() {
  const rnd = seeded(5), dark = '#17322f';
  const p = { wall: '#37534d', wallLit: '#4c6c62', roof: '#1e4a43', dome: '#67a793', window: '#ffd98a', lit: '#ffd98a', pool: '#fff0c4' };
  const lamps = Array.from({ length: 13 }, (_, i) => [560 + i * 66, i % 2 ? 632 : 622]);          // on posts, above the heads of the guests
  const guests = [[604, 700, 1.05], [640, 704, 1], [742, 698, 1], [776, 700, 1.08], [1010, 700, 1], [1052, 704, 1.06], [1190, 698, 1], [1330, 702, 1.05], [1362, 703, 0.98]];
  return `<defs>${shade('ip1-sky', [[0, '#163a40'], [0.34, '#5d938a'], [0.62, '#f3d29a'], [1, '#f3d29a']])}
      ${shade('ip1-hill', [[0, '#9db88c'], [0.3, '#4d7862'], [1, '#17322f']])}${glow('ip1-lamp', '#ffd98a', 0.75)}</defs>
    ${box(0, 0, 1600, 1000, 'url(#ip1-sky)')}${halo(1210, 214, 54, '#fff1cf')}
    ${peaks([[60, 330, 330, 330], [420, 250, 360, 360], [780, 330, 300, 320], [1090, 205, 420, 420], [1560, 180, 330, 260]], '#4a7a75', '#f3deaf', rnd)}
    ${peaks([[-60, 470, 300, 340], [270, 440, 330, 330], [620, 480, 320, 300], [1480, 400, 380, 330]], '#305a55', '#a9c3a0', rnd)}
    ${line('M-20 566L1620 116', '#fff1cf', 2.4, 'stroke-opacity=".75"')}${line('M1164 241L1263 214', '#5d938a', 2.4)}
    ${shape(dark, 'M1476 132l50-22 58 20v44h-108zM1498 172h36l-52 340h-24z')}
    <g class="ip-ride"><g transform="translate(150 520) scale(.72)">${cabin({ body: '#1f4a43', trim: '#ece8dc', inside: '#ffd98a', wire: dark },
      [-62, -44, 2, 58].map((x) => shape(dark, `M${x - 9} 134v-16q9-9 18 0v16z`) + disc(x, 106, 6.5, dark)).join(''))}</g></g>
    <g transform="translate(-640 -376) scale(1.4)">${kurhaus(p)}</g>${shape('#fff0c4', 'M882 664v-46a21 21 0 0 1 42 0v46z')}
    <g class="ip-steam" stroke="#fff1cf" stroke-width="5" stroke-opacity=".6">${[1446, 1484, 1522].map((x) =>
      `<path d="M${x} 446c-22-22 22-44 0-70s20-44 4-74"/>`).join('')}</g>
    ${shape('url(#ip1-hill)', 'M-20 1010V742C180 676 340 744 480 696C560 662 640 656 760 656H1420C1500 656 1560 668 1620 684V1010z')}
    ${guests.map(([x, y, s], i) => figure(x, y, 44 * s, { robe: ['#ece8dc', '#1b2f36', '#8a4a3a'][i % 3], hair: ['#2a2018', '#b98a4a', '#4a3226'][i % 3], skin: '#d9ab84' })).join('')}
    ${line(`M${lamps.map((l) => l.join(' ')).join('L')}`, dark, 2)}${lamps.filter((_, i) => i % 4 === 0).map(([x, y]) => line(`M${x} ${y - 6}V704`, dark, 3.5)).join('')}
    <g class="ip-glow">${lamps.map(([x, y]) => disc(x, y + 8, 26, 'url(#ip1-lamp)') + disc(x, y + 8, 5.5, '#fff3d0')).join('')}</g>
    ${[[40, 800, 2.1], [112, 812, 1.6], [404, 748, 1.5], [452, 742, 1.1], [1500, 748, 1.7], [1566, 766, 2.3]].map(([x, y, s]) => fir(x, y, s, dark)).join('')}`;
}

/** Metres on a floor and above it -> picture, for somebody up on a gallery who looks down along +y. */
function lens([ex, ey, ez], pitch, zoom, middle) {
  const c = Math.cos(pitch), s = Math.sin(pitch);
  const at = (x, y, z = 0) => {
    const dy = y - ey, dz = z - ez, k = zoom / (dy * c - dz * s);
    return [800 + (x - ex) * k, middle - (dy * s + dz * c) * k, k];
  };
  const area = (...points) => `M${points.map((p) => at(...p).slice(0, 2).map((n) => n.toFixed(1)).join(' ')).join('L')}Z`;
  return { at, area };
}

const STEPS = 8, FOOT = 7.5, TREAD = 0.5;                                // of the stairs to the pool; metres
const stair = (i) => [FOOT + i * TREAD, i * 0.24];                     // front edge of a step: y, z
/** The forty-one guests: two on every step, four behind them, some on the rim, and some already in the water (below 0). */
export function guests(rnd) {
  const pair = (_, i) => [-1.4, 1.4].map((x) => [x + (i % 2 ? 0.75 : -0.75) + (rnd() - 0.5) * 0.4, stair(i)[0] + 0.25, stair(i)[1] + 0.24]);
  const [y, z] = stair(STEPS);
  return [...Array.from({ length: STEPS }, pair).flat(), [-1.1, y + 0.4, z], [0.3, y + 0.5, z], [1.3, y + 0.8, z], [-0.4, y + 1.1, z],
    [-4.4, 8, 0], [-5.5, 7.2, 0], [4.3, 8.1, 0], [5.4, 7.5, 0], [5.9, 5.4, 0], [-5.5, 3.4, 0], [5.5, 2.2, 0], [-5.4, 1.4, 0],
    [-3.4, 6, -0.95], [-1.6, 6.3, -0.7], [0.2, 6.1, -0.75], [2, 6.4, -0.7], [3.7, 5.7, -0.95], [-2.5, 4.7, -1], [-0.6, 4.8, -1],
    [1.4, 4.5, -1], [3.1, 4, -1.05], [-3.7, 3.4, -1.05], [0.2, 3.3, -1.05], [-1.8, 2.5, -1.1], [2.2, 2.6, -1.1]];
}

/** 2. New Year's Eve 1962: white robes on the steps to the great pool, and something white rises to meet them. */
export function midnight() {
  const rnd = seeded(41), { at, area } = lens([0, -9.5, 8.4], 0.52, 1040, 580), back = 13, [topY, topZ] = stair(STEPS);
  const flat = (fill, x0, y0, x1, y1, z = 0) => shape(fill, area([x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]));
  const front = (fill, x0, x1, y, z0, z1) => shape(fill, area([x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]));
  const steps = Array.from({ length: STEPS }, (_, n) => {
    const [y, z] = stair(STEPS - 1 - n);
    return flat('#c9d2bd', -3.2, y, 3.2, y + TREAD, z + 0.24) + front('#6f8f80', -3.2, 3.2, y, z, z + 0.24);
  }).join('');
  const joints = [...Array.from({ length: 17 }, (_, i) => area([i * 1.5 - 12, -5], [i * 1.5 - 12, back])), ...Array.from({ length: 12 }, (_, i) => area([-12, i * 1.5 - 5], [12, i * 1.5 - 5]))].join('');
  const pillar = (x, y) => [[0, 9, '#8fa99b', '#5f7c70'], [0, 0.5, '#1f4a43', '#16332f'], [2.1, 2.5, '#1f4a43', '#16332f'], [2.5, 2.62, '#d6ae62', '#93743d'], [2.62, 3, '#1f4a43', '#16332f']]
    .map(([z0, z1, fill, dark]) => front(fill, x - 0.32, x + 0.32, y, z0, z1) + front(dark, x > 0 ? x + 0.1 : x - 0.32, x > 0 ? x + 0.32 : x - 0.1, y, z0, z1)).join('');
  const lanterns = [-5.4, 5.4].flatMap((x) => [6.6, 3.4, 0.2].map((y) => {
    const [px, py, k] = at(x, y, 4.1), [mx, my] = at(x * 0.82, y - 0.6);
    return { lamp: line(`M${px} ${py}V-20`, '#0c1716', 2) + disc(px, py, 1.7 * k, 'url(#ip2-lamp)') + disc(px, py, 0.24 * k, '#fff0c4'),
      mirror: `<ellipse cx="${mx}" cy="${my}" rx="${0.5 * k}" ry="${1.5 * k}" fill="url(#ip2-lamp)"/>` };
  }));
  const people = guests(rnd).map(([x, y, z], i) => {
    const [px, py, k] = at(x, y, z), [wx, wy] = at(x, y), hair = ['#d8d4c6', '#3a2a1e', '#7d5a36', '#1d1a18', '#a9814c'][Math.floor(rnd() * 5)];
    const body = figure(z < 0 ? wx : px, py, 1.6 * k, { robe: '#efeadb', fold: '#b9c2b0', hair, skin: '#dcae88' });
    const ring = (r, more) => `<ellipse cx="${wx}" cy="${wy}" rx="${r * k}" ry="${r * 0.37 * k}" ${more}/>`;
    if (z >= 0) return [y, ring(0.4, `opacity=".35" fill="#0c1716" transform="translate(0 ${py - wy})"`) + body];
    return [y, `<clipPath id="ip2-dry${i}">${box(wx - 99, wy - 200, 198, 200, '#000')}</clipPath><g clip-path="url(#ip2-dry${i})">${body}</g>
      <g fill="none" stroke="#efeadb" stroke-width="2">${ring(0.55, 'stroke-opacity=".8"')}${ring(0.95, 'stroke-opacity=".35"')}</g>`];
  });
  const pillars = [-6.7, 6.7].flatMap((x) => [9, 4.6, 0.2].map((y) => [y, pillar(x, y)]));
  const farFirst = [...people, ...pillars].sort((a, b) => b[0] - a[0]).map(([, markup]) => markup).join('');
  const arch = (fill, x, w, z0, z1) => {
    const [l, b, k] = at(x - w, back, z0), half = w * k, top = at(x, back, z1)[1];
    return shape(fill, `M${l} ${b}V${top + half}a${half} ${half} 0 0 1 ${2 * half} 0V${b}z`);
  };
  const [cx, cy] = at(0, back, 6), [mx, my, mk] = at(0, 1.2);
  return `<defs>${shade('ip2-water', [[0, '#4fa08c'], [0.45, '#2f7a6b'], [1, '#123a36']])}${shade('ip2-wall', [[0, '#0f2020'], [0.4, '#2d4a45']])}
      ${glow('ip2-lamp', '#ffd98a', 0.8)}${glow('ip2-milk', '#eef4e4', 0.95)}</defs>
    ${box(0, 0, 1600, 1000, 'url(#ip2-wall)')}${flat('#23403b', -12, -5, 12, back)}<path fill="none" stroke="#35574f" stroke-width="2" d="${joints}"/>
    ${[-8.2, 8.2].map((x) => arch('#0c1716', x, 1.1, 0.8, 4.6)).join('')}${arch('#6d5a34', 0, 2.3, topZ, 5.3)}${arch('#ffd98a', 0, 1.95, topZ, 5.05)}
    ${flat('#c9d2bd', -3.4, topY, 3.4, back, topZ)}${flat('#e8cf95', -2, topY, 2, back, topZ)}
    ${flat('#a9b7a4', -5.6, -5, 5.6, FOOT)}${flat('url(#ip2-water)', -5, -5, 5, FOOT - 0.5)}${lanterns.map((l) => l.mirror).join('')}
    <g class="ip-glow"><ellipse cx="${mx}" cy="${my}" rx="${4.4 * mk}" ry="${2.5 * mk}" fill="url(#ip2-milk)"/></g>
    ${steps}${farFirst}
    ${disc(cx, cy, 34, '#0c1716')}${disc(cx, cy, 29, '#ece8dc')}${line(`M${cx} ${cy}v-22M${cx} ${cy}v-15`, '#0c1716', 4)}
    <g class="ip-glow">${lanterns.map((l) => l.lamp).join('')}</g>`;
}

/** 3. The morning after: nobody in the cabin, nobody at the door, no step in the snow. */
export function morning() {
  const rnd = seeded(23), wall = '#1b2a2b', edge = '#2b3d3d';
  const p = { wall, wallLit: '#243536', roof: '#34504b', dome: '#4d7468', window: '#0a1213', lit: '#0a1213', pool: '#0a1213' };
  const leaf = (x) => box(x, 512, 58, 158, '#3c2c22') + [[524, 44], [576, 86]].map(([y, h]) => box(x + 10, y, 38, h, '#2c2019') + box(x + 14, y + 4, 30, h - 8, '#46352a')).join('');
  return `<defs>${shade('ip3-sky', [[0, '#2c4046'], [0.36, '#6f8789'], [0.64, '#d5d9cb'], [1, '#d5d9cb']])}
      ${shade('ip3-snow', [[0, '#eef0e6'], [0.3, '#a9b8b2'], [1, '#33474a']])}</defs>
    ${box(0, 0, 1600, 1000, 'url(#ip3-sky)')}
    ${peaks([[70, 350, 330, 330], [450, 260, 360, 360], [860, 200, 330, 340], [1500, 160, 400, 320]], '#7f9595', '#e6e8dc', rnd)}
    ${peaks([[-70, 500, 300, 340], [250, 520, 330, 320], [600, 470, 340, 320]], '#5b7376', '#c6d0c8', rnd)}
    ${line('M-20 214L1620 68', '#1b2a2b', 4)}<g transform="translate(-1194 -942) scale(2.2)">${kurhaus(p)}</g>
    ${shape('#e6e8dc', 'M643 481l46-95h375v30q-50-10-110-3t-130 5q-50 6-96 30t-85 33zM1396 386h224v40q-70 10-120-6t-104-4zM1060 322l38-76h264l40 80q-40-30-110-26t-130 2t-102 20z')}
    <g transform="translate(400 177)"><g class="ip-sway"><g transform="scale(1.62)">${cabin({ body: '#2a5f56', trim: '#d9cfa8', inside: '#c3ccc3', wire: '#1b2a2b' },
      `${box(-88, 80, 176, 54, '#aebbb4')}${box(-80, 118, 160, 5, '#1b3a35')}${line('M-60 80v54M60 80v54', '#1b3a35', 2.5)}`)}
      ${shape('#eef0e6', 'M-90 64q20-14 50-10t60-3t66 8l8 7h-184z')}
      ${lettering(-62, 155, 124, '#d9cfa8')}</g></g></g>
    ${box(1134, 486, 196, 200, edge)}${shape(edge, 'M1112 488l120-62l120 62z')}${shape('#e6e8dc', 'M1108 484l124-66l124 66l-14 2l-110-52l-110 52z')}
    ${box(1168, 504, 128, 172, '#120e0c')}${leaf(1172)}${leaf(1234)}${line('M1222 596v22M1242 596v22', '#b98a3c', 5)}
    ${line('M1222 604q10 26 20 0M1222 612q10 30 20 0', '#a9b4ae', 4)}${shape('#d6ae62', 'M1222 622h20v18h-20z')}${disc(1232, 630, 2.6, '#120e0c')}
    ${[1144, 1306].map((x) => box(x, 488, 14, 190, '#4a5e5c')).join('')}
    ${shape('url(#ip3-snow)', 'M-20 1010V764C200 700 420 764 600 706C700 676 960 684 1090 662C1160 650 1180 640 1232 646S1330 640 1380 662C1460 690 1540 676 1620 690V1010z')}
    ${[[620, 742, 2.1], [700, 760, 2.7], [1470, 724, 1.9], [1546, 744, 2.6]].map(([x, y, s]) => fir(x, y, s, '#22383a')).join('')}`;
}
