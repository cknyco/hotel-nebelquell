/** Pictures 4 to 6 of the introduction: Jhon and Christoph and their night. In the same manner as introthen.js. */
import { seeded } from './art.js';
import { box, cabin, disc, glow, halo, husbands, lettering, line, shade, shape } from './introkit.js';
import { fir, kurhaus, peak } from './scene.js';

const place = (x, y, turn, size, content) => `<g transform="translate(${x} ${y}) rotate(${turn}) scale(${size})">${content}</g>`;

/** Christoph's: a black bar above, almost nothing below. */
const glasses = () => `${line('M-58-12L-46 34M58-12L46 34', '#141414', 5)}
  ${[-50, 8].map((x) => `<rect x="${x}" y="-14" width="42" height="28" rx="7" fill="#eaf4f0" fill-opacity=".45" stroke="#6b7472" stroke-width="1.5"/>`).join('')}
  ${line('M-58-13H-10Q0-20 10-13H58', '#141414', 6)}${line('M-40-4l10-6M18-4l10-6', '#fff', 2.5, 'opacity=".8"')}`;

/** A pair of good socks, one on the other. */
function socks(wool, stripe) {
  const sock = 'M-20-46h38v52q34 4 50 16q12 24-10 28h-56q-22-2-22-26z';
  return `${shape('#000', sock, 'opacity=".2" transform="translate(9 11)"')}${shape(stripe, sock, 'transform="translate(5 6)"')}${shape(wool, sock)}
    ${box(-20, -46, 38, 13, stripe)}${line('M-20-22H18M-20-12H18', stripe, 5)}${shape(stripe, 'M52 14q18 6 18 18q0 14-14 18h-8q12-16 4-36z')}`;
}

/** 4. A brochure, a suitcase, and who packed what. Seen from above, under a lamp. */
export function brochure() {
  const rnd = seeded(9), p = { wall: '#24443f', wallLit: '#31574f', roof: '#1f4a43', dome: '#5fa08d', window: '#f3e3b4', lit: '#f3e3b4', pool: '#f3e3b4' };
  const planks = Array.from({ length: 6 }, (_, i) => line(`M-20 ${150 + i * 170}H1620`, '#3a2415', 5) + line(`M${200 + (i * 530) % 1300} ${150 + i * 170}v170`, '#3a2415', 5)
    + line(`M${rnd() * 700} ${210 + i * 170}q240 ${rnd() * 26 - 13} 520 0`, '#6f4729', 3)).join('');
  const leaflet = `${shape('#000', 'M10 14h340v484h-340z', 'opacity=".28"')}${box(0, 0, 340, 484, '#f1ead6')}
    <svg x="16" y="16" width="308" height="262" viewBox="560 150 1040 885" preserveAspectRatio="xMidYMid slice">
      ${box(500, 100, 1200, 1000, 'url(#ip4-sky)')}${halo(1380, 290, 62, '#fff6dc')}
      ${[[700, 330, 380, 330], [1150, 230, 420, 400], [1560, 300, 330, 260]].map((m) => peak(m, 860, '#5b8f86', '#f6ecd2', rnd)).join('')}
      <g transform="translate(-20 90)">${kurhaus(p)}</g>${shape('#f6f2e2', 'M500 1100V850C760 800 900 846 1100 830S1500 810 1700 850V1100z')}
      ${line('M500 880C800 830 1000 890 1700 850M500 930C800 880 1000 940 1700 900', '#a9c4bb', 5)}${fir(700, 880, 1.8, '#1f4a43')}${fir(780, 900, 1.3, '#1f4a43')}</svg>
    ${lettering(38, 294, 264, '#1f4a43')}
    ${line('M60 372H280M44 390H296M44 404H296M44 418H262', '#6d6a5c', 4, 'opacity=".75"')}${line('M44 438H200M44 450H296M44 462H226', '#6d6a5c', 2.4, 'opacity=".8"')}
    ${line('M170 0V484', '#cbbf9f', 2)}`;
  const under = (outline) => shape('#000', outline, 'opacity=".22" transform="translate(13 15)"');
  const padded = 'M-62-176Q0-150 62-176L112-150Q92-96 122-46V160Q0 178-122 160V-46Q-92-96-112-150z', knitted = 'M-116-116Q-60-138-36-136L36-136Q60-138 116-116V126H-116z';
  const vest = `${under(padded)}${shape('#2b2f35', padded)}
    ${line('M-104-98Q0-84 104-98M-116-46Q0-32 116-46M-121 6Q0 20 121 6M-121 58Q0 72 121 58M-121 110Q0 124 121 110', '#474d56', 5)}
    ${line('M0-160V168', '#8e959c', 5)}${shape('#3a4048', 'M-62-176Q0-150 62-176L48-198Q0-182-48-198z')}${box(-5, -128, 10, 20, '#d6ae62')}`;
  const cardigan = `${under(knitted)}${shape('#25888a', knitted)}
    ${shape('#1f6f70', 'M-116-116l34 60V126H-116zM116-116l-34 60V126H116z')}${shape('#f4efe2', 'M-42-137L0-44L42-137z')}${shape('#d8d1bd', 'M-42-137L0-104L42-137L30-146H-30z')}
    ${line('M-40-136L-2-44V126M40-136L4-44', '#175758', 6)}${[-22, 18, 58, 98].map((y) => disc(10, y, 5.5, '#4a2c1a')).join('')}`;
  const cup = `${disc(6, 9, 74, '#000', 'opacity=".22"')}${disc(0, 0, 72, '#ece8dc')}${disc(0, 0, 62, '#d6d0bd')}${line('M36 30l26 22', '#ece8dc', 15)}${disc(0, 0, 45, '#f7f3e6')}${disc(0, 0, 37, '#3a2114')}
    ${line('M-22-18q14-16 34-11', '#8a5530', 4)}`;
  const steam = (x, y) => `<path d="M${x - 12} ${y}c-20-20 20-40 0-62s18-38 4-62M${x + 14} ${y + 6}c-20-20 20-40 0-62s18-38 4-62"/>`;
  const present = `${box(-78, -42, 170, 104, '#000', 'opacity=".22"')}${box(-86, -52, 170, 104, '#b8442f')}${line('M-86-26H84M-86 0H84M-86 26H84', '#cf5f45', 3, 'stroke-dasharray="1 16"')}
    ${box(-10, -52, 16, 104, '#f1ead6')}${box(-86, -8, 170, 16, '#f1ead6')}${shape('#fffaf0', 'M-2 0C-34-34-52-20-46-4C-40 8-20 8-2 0C30-34 48-20 42-4C36 8 16 8-2 0z')}${disc(-2, 0, 7, '#d8d1bd')}`;
  const needles = Array.from({ length: 15 }, (_, i) => `M${i * 11} ${Math.sin(i / 5) * 9}l17-${24 - i}M${i * 11} ${Math.sin(i / 5) * 9}l17 ${24 - i}`).join('');
  const sprig = `${line(needles, '#000', 6, 'opacity=".2" transform="translate(5 8)"')}${line(needles, '#2f7350', 6)}${line('M-14 0Q80 16 168 4', '#5b3a24', 4)}${[[6, 12], [-4, -8], [18, -5]].map(([x, y]) => disc(x, y, 8, '#c8402c') + disc(x - 2, y - 3, 2.2, '#fff')).join('')}`;
  const ticket = (turn) => place(604, 402, turn, 1, `${box(-48, -76, 100, 156, '#000', 'opacity=".2"')}${box(-52, -80, 100, 156, '#d6ae62')}${line('M-52 36H48', '#7a4a1e', 2.5, 'stroke-dasharray="6 7"')}
    ${line('M-38-58H34M-38-44H10', '#7a4a1e', 4)}<g transform="translate(-2 -18) scale(.33)">${cabin({ body: '#7a4a1e', trim: '#d6ae62', inside: '#d6ae62', wire: '#7a4a1e' })}</g>${disc(-2, 58, 7, '#3f2716')}`);
  return `<defs>${shade('ip4-sky', [[0, '#5d938a'], [0.7, '#f3d29a']])}${glow('ip4-lamp', '#ffcf86', 0.55)}</defs>
    ${box(0, 0, 1600, 1000, '#53341f')}${planks}<g class="ip-glow">${disc(720, 260, 900, 'url(#ip4-lamp)')}</g>
    <rect x="668" y="112" width="866" height="520" rx="34" opacity=".3"/>
    <rect x="652" y="96" width="866" height="516" rx="32" fill="#83502c"/>${[[668, 112], [1102, 112]].map(([x, y]) => `<rect x="${x}" y="${y}" width="400" height="484" rx="18" fill="#5e3519"/>
      <rect x="${x + 12}" y="${y + 12}" width="376" height="460" rx="10" fill="#cdbb92"/>`).join('')}
    ${line('M694 220H1056M694 330H1056M694 440H1056M694 550H1056M1128 220H1490M1128 330H1490M1128 440H1490M1128 550H1490', '#bca77a', 3)}
    ${[[652, 96, 1, 1], [1518, 96, -1, 1], [652, 612, 1, -1], [1518, 612, -1, -1]].map(([x, y, a, b]) => `<path transform="translate(${x} ${y}) scale(${a} ${b})" fill="#d6ae62" d="M0 56V32Q0 0 32 0H56Q50 44 0 56z"/>`).join('')}
    ${[200, 494].map((y) => box(1068, y, 34, 22, '#d6ae62')).join('')}
    ${place(872, 352, -3, 1.12, vest)}${place(1240, 532, -3, 0.86, present)}${place(1244, 328, 2, 0.98, cardigan)}${place(1250, 230, -9, 1.05, glasses())}
    ${place(1398, 182, 6, 1, socks('#b8442f', '#f1ead6'))}${place(1396, 298, -5, 1, socks('#d9a02c', '#5a3a1c'))}${place(1400, 414, 4, 1, socks('#f1ead6', '#25888a'))}${place(1394, 530, -4, 1, socks('#3f5f86', '#d6ae62'))}
    ${ticket(14)}${ticket(-5)}${place(196, 118, -7, 1, leaflet)}${place(420, 548, -16, 1.35, glasses())}${place(606, 96, 74, 1.05, sprig)}
    ${place(88, 176, 0, 0.95, cup)}${place(120, 470, 40, 0.95, cup)}<g class="ip-steam" stroke="#fff6dc" stroke-width="5" stroke-opacity=".5">${steam(88, 176)}${steam(120, 470)}</g>`;
}

/** 5. From the station to the one warm window, hand in hand. */
export function walk() {
  const rnd = seeded(14), p = { wall: '#132231', wallLit: '#1b2e3f', roof: '#2b4a55', dome: '#45707a', window: '#0a141d', lit: '#0a141d', pool: '#0f2430' };
  const track = Array.from({ length: 15 }, (_, i) => {
    const s = i / 14, x = 262 + s * 372, y = 668 - Math.sin(s * 2.6) * 22 + s * 14;
    return [[0, 0], [9, 9]].map(([dx, dy]) => `<ellipse cx="${(x + dx + (i % 2) * 5).toFixed(0)}" cy="${(y + dy + (i % 2) * 5).toFixed(0)}" rx="${(4 + s * 3).toFixed(1)}" ry="${(2 + s * 1.6).toFixed(1)}"/>`).join('');
  }).join('');
  const wall = '#1a2c3b', snow = '#dbe7e8';
  return `<defs>${shade('ip5-sky', [[0, '#0c1826'], [0.36, '#2a4960'], [0.66, '#8fabb0'], [1, '#8fabb0']])}${shade('ip5-snow', [[0, '#c9d9dc'], [0.3, '#6d8b98'], [1, '#132231']])}
      ${glow('ip5-lamp', '#ffcf7a', 0.85)}${shade('ip5-beam', [[0, '#ffcf7a', 0.75], [1, '#ffcf7a', 0]], 'x1=".95" x2=".45" y2=".85"')}</defs>
    ${box(0, 0, 1600, 1000, 'url(#ip5-sky)')}
    ${[[210, 250, 380, 380], [640, 190, 380, 360], [1080, 120, 440, 420], [1540, 170, 330, 260]].map((m) => peak(m, 860, '#29475b', '#86a2ac', rnd)).join('')}
    ${[[-20, 420, 320, 330], [430, 400, 340, 330], [820, 440, 320, 300]].map((m) => peak(m, 860, '#1c3446', '#5f7f8d', rnd)).join('')}
    ${line('M-20 470L122 452', '#0d1822', 4)}
    <g transform="translate(-172 -327) scale(1.25)">${kurhaus(p)}</g>
    ${[[870, 482, 254], [1282, 482, 254]].map(([x, y, w]) => shape(snow, `M${x} ${y}l28-55h${w - 56}l28 55q-30-16-60-10t-70 2t-70 2t-56 6z`)).join('')}${shape(snow, 'M1098 413l32-68h150l32 68q-40-18-80-10t-134 10z')}
    <g class="ip-glow">${disc(940, 548, 120, 'url(#ip5-lamp)')}</g>${shape('#ffdf9a', 'M922 578v-32q0-16 17-16t17 16v32z')}${line('M939 531v46M922 554h34', '#5a3a1c', 3)}
    ${shape('url(#ip5-snow)', 'M-20 1010V648C120 640 300 640 420 648C600 660 740 640 860 588C960 562 1100 572 1240 566S1500 556 1620 572V1010z')}
    ${shape('url(#ip5-beam)', 'M922 577L958 577L880 690L640 700z')}
    ${box(-20, 432, 268, 226, wall)}${box(20, 470, 204, 188, '#0a141d')}${shape('#22394b', 'M-30 436L112 330L276 436z')}${shape(snow, 'M-34 432L112 318L284 432q-14 10-24 2L112 338L-20 436z')}
    <g transform="translate(122 452) scale(.86)">${cabin({ body: '#23544d', trim: '#a9b9a8', inside: '#101e28', wire: '#33505f' })}</g>
    ${shape(snow, 'M-20 640q80-16 140-4t110 12q40 6 70 4q-60 16-150 16t-170 0z')}<g fill="#46667a">${track}</g>
    ${place(684, 690, 0, 1.36, husbands())}${shape('#7b97a3', 'M586 690q12-12 30-10t30-3t30 5t36-5t36 4q24 0 34 9q-24 12-98 12t-98-12z')}
    ${[[452, 652, 1.1], [1506, 640, 1.9], [1562, 664, 2.4]].map(([x, y, s]) => fir(x, y, s, '#132534')).join('')}`;
}

/** 6. One in the morning. The house cut open like a doll's house: lamplight above, and far below something that hangs in the green. */
export function bell() {
  const rnd = seeded(61), dark = '#0d1414', ink = '#2b1a0e', bright = '#edbb66', mild = '#a8702f', dim = '#48331f', green = '#86cbb6';
  const flakes = Array.from({ length: 46 }, () => [rnd() * 1600, rnd() * 240, 1.4 + rnd() * 2.4]);
  const snow = [-240, 0, 240].map((dy) => flakes.map(([x, y, r]) => disc(x.toFixed(0), (y + dy).toFixed(0), r.toFixed(1), '#ece8dc')).join('')).join('');
  const lamp = (x, y, r) => disc(x, y, r, 'url(#ip6-lamp)') + disc(x, y, 4, '#fff3d0');
  const candle = (x, y) => line(`M${x} ${y}v-9`, '#f4efe2', 3) + lamp(x, y - 12, 20);
  const pane = (x, y, w, h) => shape('#1c3040', `M${x} ${y}v${w / 2 - h}a${w / 2} ${w / 2} 0 0 1 ${w} 0V${y}z`) + line(`M${x + w / 2} ${y - h}V${y}M${x} ${y - h * 0.5}h${w}`, ink, 2);
  const dining = box(408, 312, 276, 68, mild) + line('M470 352H626', '#f4efe2', 6) + line('M484 354v26M612 354v26', ink, 5) + [454, 640].map((x) => line(`M${x} 338v42M${x} 358h${x < 500 ? 12 : -12}v22`, ink, 4)).join('')
    + [510, 548, 586].map((x) => candle(x, 349)).join('') + line('M548 312v8', ink, 3);
  const lobby = box(698, 312, 204, 68, bright) + shape(ink, 'M716 380v-10h16v-10h16v-10h16v-10h16v-10h16v-10h16v-8h60v8h-50v60z', 'opacity=".85"') + shape('#7a4a1e', 'M836 352h54v28h-54z') + line('M832 352h62', ink, 4) + line('M800 312v10', ink, 3) + lamp(800, 326, 46);
  const office = box(918, 312, 92, 68, bright) + shape('#2a6f62', 'M930 380v-50q0-8 8-8h16q8 0 8 8v50z') + box(936, 352, 20, 12, '#ff9d4a') + line('M980 356h26M986 356v24M1002 356v24', ink, 4) + lamp(994, 346, 26);
  const gallery = box(1018, 312, 174, 68, dim) + [1030, 1070, 1110, 1150].map((x) => pane(x, 368, 28, 42)).join('') + line('M1056 380v-12h52v12', ink, 4);
  const spare = box(408, 236, 134, 68, dim) + shape('#8b8672', 'M424 304q2-30 20-30q12-10 30 0q22-2 24 30z') + pane(508, 288, 22, 34);
  const books = box(550, 236, 134, 68, mild) + box(560, 246, 60, 58, ink) + [0, 1, 2].map((r) => Array.from({ length: 9 }, (_, i) => box(563 + i * 6, 249 + r * 19 + (i * 7 + r) % 4, 4.6, 14 - (i * 7 + r) % 4, ['#b8442f', '#d6ae62', '#5fa08d', '#ece8dc'][(i * 3 + r) % 4])).join('')).join('')
    + [636, 654, 672].map((x) => disc(x, 262, 7, '#ece8dc') + line(`M${x} 262l3-4`, ink, 1.6)).join('') + shape('#7a2f22', 'M634 304v-14q0-6 6-6h26q6 0 6 6v14z');
  const landing = box(698, 236, 204, 68, mild) + shape(ink, 'M876 304v-9h-14v-9h-14v-9h-14v-9h-14v-9h-14v-9h-14v-9h-14v-6h-14v69z', 'opacity=".55"') + pane(714, 288, 26, 38) + lamp(752, 250, 34);
  const bedroom = box(918, 236, 274, 68, bright) + pane(934, 290, 28, 42) + box(1010, 264, 6, 40, ink) + box(1108, 274, 5, 30, ink) + shape('#ece8dc', 'M1016 276h26v14h-26z') + shape('#8a3a2a', 'M1016 304v-15q30-10 92-4v19z')
    + line('M1044 287q30-5 64-1', '#c96a4c', 3) + shape('#c98f63', 'M1023 278a6.5 6.5 0 0 1 13 0z') + shape('#14100f', 'M1020 276q0-10 10-9q8 0 6 8q-8-3-16 1z') + shape('#dba77c', 'M1040 280a6.5 6.5 0 0 1 13 0z') + shape('#d8a94a', 'M1039 278q1-8 8-8t7 8q-8-3-15 0z')
    + line('M1128 304v-22M1120 282h18', ink, 4) + lamp(1129, 270, 52) + box(1152, 286, 32, 18, '#83502c') + line('M1163 286q5-7 10 0', ink, 2.5) + line('M982 300h8M994 300h8', ink, 6);
  const attic = box(698, 160, 204, 68, dim) + box(716, 206, 40, 22, ink) + box(762, 196, 28, 32, ink) + shape('#8b8672', 'M826 228q0-38 22-38t24 38z');
  const roofs = [[392, 300], [908, 300]].map(([x, w]) => shape('#1f4a43', `M${x} 228l30-44h${w - 60}l30 44z`) + shape('#dfe6dd', `M${x + 22} 194l8-14h${w - 60}l9 14q-40-9-90-4t-90 2z`)).join('')
    + shape('#1f4a43', 'M686 152l30-36h168l30 36z') + shape('#dfe6dd', 'M708 124l10-12h164l10 12q-50-8-90-3t-94 3z') + `<g transform="translate(800 118) scale(.72)">${box(-28, -42, 56, 42, '#16201f')}${shape('#4d8c7d', 'M-36-40c0-30 20-32 29-54c4-9 5-16 7-26c2 10 3 17 7 26c9 22 29 24 29 54z')}${disc(0, -21, 14, '#ece8dc')}${line('M0-21v-10M0-21l5-3', dark, 2.4)}</g>`;
  const cellar = box(470, 396, 226, 78, '#2a2018') + disc(560, 440, 27, '#4b3524') + disc(560, 440, 9, '#e58a5c') + disc(560, 440, 44, 'url(#ip6-fire)') + line('M587 430h40v-30M560 413v-16M640 474v-50h30v-28', '#6b4a30', 6) + box(650, 446, 34, 28, '#1b130d');
  const pool = box(904, 396, 288, 26, '#16302c') + box(904, 422, 288, 52, '#1a3f39') + box(930, 428, 236, 40, 'url(#ip6-pool)') + [952, 1144].map((x) => box(x, 396, 8, 78, '#5f7f74')).join('') + [1012, 1034, 1058, 1086].map((x, i) => shape('#b98a3c', `M${x} 402l${4 + i} 10h-${8 + 2 * i}z`)).join('') + line('M1004 401h92', '#6b4a30', 3);
  const cavern = 'M452 664C446 604 520 556 610 548C660 520 740 510 812 520C900 502 1000 520 1050 552C1130 566 1172 620 1150 676C1130 716 1060 726 990 728H590C520 726 462 712 452 664z';
  const spikes = [[600, 548, 26], [668, 530, 38], [724, 518, 22], [902, 514, 30], [962, 522, 44], [1032, 542, 26]].map(([x, y, l]) => shape(dark, `M${x - 11} ${y - 8}h22l-11 ${l}z`)).join('');
  // Herr Glocke's bell: outline, mouldings and crack as in src/glocke_bell.py, which measures them in metres.
  const outline = 'C4.8 -60.8 21.7 -58 29 -55C36.3 -52 40.7 -48.2 44 -44C47.3 -39.8 48.7 -36 49 -30C49.3 -24 46.2 -14 46 -8C45.8 -2 46.8 1 48 6C49.2 11 51 17.2 53 22C55 26.8 57.2 30.8 60 35C62.8 39.2 66.7 43.5 70 47C73.3 50.5 76.7 53.5 80 56C83.3 58.5 87.7 59.5 90 62C92.3 64.5 94.3 68.7 94 71C93.7 73.3 89 75.2 88 76H-88C-89 75.2 -93.7 73.3 -94 71C-94.3 68.7 -92.3 64.5 -90 62C-87.7 59.5 -83.3 58.5 -80 56C-76.7 53.5 -73.3 50.5 -70 47C-66.7 43.5 -62.8 39.2 -60 35C-57.2 30.8 -55 26.8 -53 22C-51 17.2 -49.2 11 -48 6C-46.8 1 -45.8 -2 -46 -8C-46.2 -14 -49.3 -24 -49 -30C-48.7 -36 -47.3 -39.8 -44 -44C-40.7 -48.2 -36.3 -52 -29 -55C-21.7 -58 -4.8 -60.8 0 -62z';
  const hung = `${line('M0-150V-74', '#2f5a50', 3, 'stroke-dasharray="7 5"')}${line('M-13-58q-6-18 5-18M13-58q6-18-5-18M0-60v-17', '#0a1110', 6)}${shape('#0a1110', `M0-62${outline}`)}
    ${line('M-93 68Q0 76 93 68M-72 49Q0 57 72 49M-66 42Q0 50 66 42M-48 -23Q0 -15 48 -23M-48 -31Q0 -23 48 -31', '#1d3a34', 2.4)}${line('M-88 76C-89 75.2 -93.7 73.3 -94 71C-94.3 68.7 -92.3 64.5 -90 62C-87.7 59.5 -83.3 58.5 -80 56C-76.7 53.5 -73.3 50.5 -70 47C-66.7 43.5 -62.8 39.2 -60 35C-57.2 30.8 -55 26.8 -53 22C-51 17.2 -49.2 11 -48 6C-46.8 1 -45.8 -2 -46 -8C-46.2 -14 -49.3 -24 -49 -30C-48.7 -36 -47.3 -39.8 -44 -44C-40.7 -48.2 -31.5 -53.2 -29 -55', green, 2.5, 'opacity=".5"')}
    ${disc(2, 20, 44, 'url(#ip6-behind)')}${shape('#8ecaac', 'M-9 76L-12 71L-8 63L-3 60L-7 50L-9 44L-2 40L1 30L-4 25L-7 14L-4 10L0 0L-4 -4L-6 -16L-3 -20L0 -30L-1 -38L1 -44L1 -44L1 -38L4 -30L3 -20L0 -16L4 -4L8 0L6 10L2 14L9 25L12 30L9 40L4 44L4 50L10 60L6 63L12 71L16 76z', 'class="ip-glow"')}`;
  return `<defs>${shade('ip6-sky', [[0, '#060a0d'], [1, '#1d3338']])}${glow('ip6-lamp', '#fff0c4', 0.7)}${glow('ip6-fire', '#e58a5c', 0.6)}${shade('ip6-pool', [[0, '#7cc0ac'], [1, '#2f7a6b']])}
      ${glow('ip6-deep', '#a9ecd6', 0.95)}${glow('ip6-behind', green, 0.34)}<clipPath id="ip6-air">${box(0, 0, 1600, 400, '#000')}</clipPath><clipPath id="ip6-cave"><path d="${cavern}"/></clipPath></defs>
    ${box(0, 0, 1600, 1000, 'url(#ip6-sky)')}${halo(1390, 190, 40, '#ece8dc')}
    ${[[120, 210, 330, 330], [480, 150, 330, 330], [1240, 120, 380, 380], [1560, 200, 300, 260]].map((m) => peak(m, 520, '#14262a', '#1c3338', rnd)).join('')}
    <g clip-path="url(#ip6-air)"><g class="ip-fall">${snow}</g></g>
    <g transform="translate(0 30)">${[[70, 366, 1.3], [128, 370, 0.9], [330, 364, 1.1], [1262, 364, 0.9], [1470, 364, 1.4], [1540, 366, 1]].map(([x, y, k]) => fir(x, y, k, '#0a1213')).join('')}
    ${box(0, 380, 1600, 620, '#121e1e')}${shape('#0e1818', 'M0 488C300 470 420 500 700 492S1300 470 1600 500V1010H0z')}${shape('#0a1213', 'M0 742C300 720 500 760 800 748S1300 724 1600 752V1010H0z')}
    ${line('M0 436C160 426 300 444 440 436M1210 436C1360 426 1480 444 1600 434M0 560C160 548 280 570 420 560M1190 566C1340 552 1460 576 1600 562M0 640C140 632 260 652 400 640M1190 650C1340 640 1460 660 1600 646', '#22383a', 3)}
    ${roofs}${box(400, 228, 800, 158, dark)}${box(690, 152, 220, 80, dark)}${attic}${spare}${books}${landing}${bedroom}${dining}${lobby}${office}${gallery}
    ${box(462, 386, 242, 96, dark)}${box(896, 386, 304, 96, dark)}${cellar}${pool}
    ${shape('#dfe6dd', 'M-20 392V362C120 350 300 368 400 344V392zM1200 392V346C1300 366 1460 350 1620 364V392z')}
    ${shape('#0c1a19', 'M1030 474h36l-26 60h-30z')}${line('M1046 474l-22 58', green, 5, 'opacity=".55"')}
    ${shape('#0c1a19', cavern)}<g clip-path="url(#ip6-cave)"><g class="ip-glow"><ellipse cx="800" cy="716" rx="430" ry="170" fill="url(#ip6-deep)"/></g>
      <ellipse cx="800" cy="726" rx="330" ry="30" fill="#c9f3e4" opacity=".85"/><ellipse cx="800" cy="728" rx="230" ry="17" fill="#f3fbf2"/>${spikes}</g>
    <g transform="translate(800 636)"><g class="ip-bell">${hung}</g></g>
    <g fill="none" stroke="${green}" stroke-width="3">${[150, 290, 450].map((r, i) => `<circle class="ip-toll" style="--after:${i * 0.55}s" cx="800" cy="636" r="${r}"/>`).join('')}</g></g>`;
}
