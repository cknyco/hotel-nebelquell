/**
 * Pictures 1 and 2 of The Night of the Masks, in the manner of introthen.js and intronow.js: flat shapes, warm light, lettering in brass.
 * 1600 x 1000. 1: the ballroom in full light, seen from the gallery, the dancers in pairs, every face under a mask; the Midnight Clock on
 * the wall. 2: the same ball from near by, at eleven: a white glove holds out a silver tray of black slips, and the masks look at it.
 */
import { seeded } from './art.js';
import { box, disc, glow, line, shade, shape } from './introkit.js';
import { mask } from './masks.js';

const INK = '#0c1014', BRASS = '#c79a4c', GILT = '#e3c07a', SILVER = '#c9ccd2', BONE = '#ece8dc', SKIN = '#c98f63';
const GOWNS = ['#8f2f3a', '#e6dfcc', '#2f5c6e', '#5b2f6e', '#c79a4c', '#1f6f6a', '#a5483a', '#3c6e4f'];
const MASKS = ['raven', 'swan', 'owl', 'cat', 'peacock', 'fox', 'half', 'sun', 'moon', 'white', 'grim'];

/** The Midnight Clock: three brass rings round a face of midnight blue, gilt numerals, the hands at the hour and the minute. id: unique per picture. */
export function clock(id, x, y, r, hour = -30, minute = 0) {
  const numerals = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'].map((name, i) => {
    const a = i * Math.PI / 6;
    return `<text x="${(x + r * 0.6 * Math.sin(a)).toFixed(1)}" y="${(y - r * 0.6 * Math.cos(a)).toFixed(1)}" dy=".34em" text-anchor="middle" font-size="${(r * 0.1).toFixed(1)}" fill="${GILT}">${name}</text>`;
  }).join('');
  const plates = Array.from({ length: 24 }, (_, i) => disc((x + r * 0.955 * Math.sin(i * Math.PI / 12)).toFixed(1), (y - r * 0.955 * Math.cos(i * Math.PI / 12)).toFixed(1), r * 0.024, '#5b3f1c')).join('');
  const hand = (len, wide, angle, fill) => `<path fill="${fill}" transform="translate(${x} ${y}) rotate(${angle})" d="M${-wide} ${r * 0.08}L${-wide * 0.5} ${-len * 0.7}L0 ${-len}L${wide * 0.5} ${-len * 0.7}L${wide} ${r * 0.08}z"/>`;
  return `<defs>${shade(`${id}-face`, [[0, '#2b3a74'], [0.7, '#18224a'], [1, '#0d1430']], 'x2="0" y2="1"')}</defs>
    ${disc(x, y, r + 8, '#2a1d12')}${disc(x, y, r, BRASS)}${disc(x, y, r * 0.93, '#5b3f1c')}${disc(x, y, r * 0.87, GILT)}${disc(x, y, r * 0.8, '#5b3f1c')}
    ${disc(x, y, r * 0.74, BRASS)}${disc(x, y, r * 0.68, '#5b3f1c')}${plates}${disc(x, y, r * 0.62, `url(#${id}-face)`)}
    ${Array.from({ length: 30 }, (_, i) => disc((x + r * 0.56 * Math.sin(i * 2.4 + 1)).toFixed(1), (y - r * 0.56 * Math.cos(i * 2.4 + 1)).toFixed(1), 1.1, GILT, 'opacity=".55"')).join('')}
    <g>${numerals}</g>${hand(r * 0.42, r * 0.05, hour, BONE)}${hand(r * 0.58, r * 0.035, minute, BONE)}${disc(x, y, r * 0.05, GILT)}`;
}

/** A dancer, feet at 0, 0 and 300 units tall at s = 1. A gentleman in tails, or a lady in a gown; the face is a mask. */
function dancer(x, y, s, { gown, color, kind }) {
  const body = gown
    ? shape(color, 'M-18-238H18L12-178C40-122 72-62 76 0H-76C-72-62-40-122-12-178z') + shape('#2b2024', 'M-22-258C-22-276 22-276 22-258C20-246-20-246-22-258z')
    : shape('#15181b', 'M-30-238H30L40-150H-40z') + shape('#15181b', 'M-40-150H40L50-20H8L0-64L-8-20H-50z') + shape(BONE, 'M-8-238H8L4-150H-4z') + line('M-16-18V0M16-18V0', INK, 9);
  const head = disc(0, -254, 14, SKIN) + `<g transform="translate(0 -256) scale(.6)">${mask(kind, color)}</g>`;
  return `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${s.toFixed(3)})">${body}${head}</g>`;
}

/** A pair in the waltz, the lady to the right: their arms raised between them. */
function pair(x, y, s, rnd, i) {
  const [man, lady] = [x, x + 96 * s];
  const arms = line(`M${(man + 20 * s).toFixed(1)} ${(y - 214 * s).toFixed(1)}Q${((man + lady) / 2).toFixed(1)} ${(y - 300 * s).toFixed(1)} ${(lady - 20 * s).toFixed(1)} ${(y - 214 * s).toFixed(1)}`, INK, 6 * s);
  return arms + dancer(man, y, s, { gown: false, kind: MASKS[(i * 3) % MASKS.length], color: '#2a2e36' })
    + dancer(lady, y, s, { gown: true, color: GOWNS[Math.floor(rnd() * GOWNS.length)], kind: MASKS[(i * 3 + 1) % MASKS.length] });
}

/** 1. The ballroom from the gallery: the floor far below, the dancers in rows by their distance, the clock between the pillars. */
export function dancers() {
  const rnd = seeded(41);
  const rows = [[600, 0.46, [360, 620, 1020, 1240]], [680, 0.6, [190, 500, 820, 1130, 1420]], [780, 0.8, [40, 360, 690, 1010, 1330]]];
  const pairs = rows.flatMap(([y, s, xs], r) => xs.map((x, i) => pair(x, y, s, rnd, r * 7 + i)));
  const near = [[60, 1090, 1.9, 4], [1420, 1100, 2.0, 9], [520, 1130, 2.3, 13]].map(([x, y, sz, i]) => pair(x, y, sz, rnd, i)).join('');
  const motes = Array.from({ length: 26 }, (_, i) => disc(((i * 137) % 1600).toFixed(0), ((i * 83) % 900).toFixed(0), 1.2 + (i % 3) * 0.6, '#f3deaf', 'opacity=".5"')).join('');
  return `<defs>${shade('f2a1-wall', [[0, '#0f1a1c'], [0.6, '#22241f'], [1, '#2b2620']])}${shade('f2a1-floor', [[0, '#3a2a1a'], [1, '#151008']])}
    ${glow('f2a1-lamp', '#ffd98a', 0.85)}${glow('f2a1-warm', '#ffc46b', 0.5)}</defs>
    ${box(-20, -20, 1640, 1040, 'url(#f2a1-wall)')}${disc(800, 300, 700, 'url(#f2a1-warm)')}
    ${[[120, 1], [480, 1], [1120, 1], [1480, 1]].map(([x]) => box(x - 26, -20, 52, 640, '#1c2a2b') + box(x - 26, -20, 14, 640, '#2b3d3c') + box(x - 34, 584, 68, 20, BRASS)).join('')}
    ${[-200, 620, 980, 1800].map((x) => box(x - 3, 0, 6, 580, '#2a2723')).join('')}
    ${line('M0 0L800 120L1600 0', '#1c2a2b', 3)}
    ${clock('f2a1-clock', 800, 310, 150)}
    ${[260, 1340].map((x) => `${shape('#0f1718', `M${x - 70} 520V340a70 70 0 0 1 140 0V520z`)}${disc(x, 330, 40, 'url(#f2a1-lamp)')}${disc(x, 330, 5, '#fff0c4')}`).join('')}
    ${[220, 480, 800, 1120, 1380].map((x, i) => `${line(`M${x} 0V${150 + (i % 2) * 40}`, '#0b0f10', 2)}${disc(x, 150 + (i % 2) * 40, 20, 'url(#f2a1-lamp)')}${disc(x, 150 + (i % 2) * 40, 6, '#fff7dc')}`).join('')}
    ${box(-20, 590, 1640, 410, 'url(#f2a1-floor)')}${[-40, 640, 1260].map((x) => disc(x, 760, 260, 'url(#f2a1-lamp)', 'opacity=".12"')).join('')}
    ${line(Array.from({ length: 13 }, (_, i) => `M${-400 + i * 180} 1000L${800 + (i - 6) * 40} 590`).join(''), '#000', 1.5, 'opacity=".35"')}
    ${pairs.join('')}${near}
    <g class="ip-fall">${motes}</g>
    <g class="ip-glow">${[260, 1340].map((x) => disc(x, 330, 120, 'url(#f2a1-lamp)', 'opacity=".5"')).join('')}</g>
    ${box(-20, 868, 1640, 12, '#4a4238')}${box(-20, 880, 1640, 20, '#1a1d1d')}${Array.from({ length: 28 }, (_, i) => box(i * 60 - 4, 900, 12, 100, '#1a1d1d')).join('')}
    ${shape('#0b0f10', 'M380 1000C386 940 418 904 462 896C500 890 540 890 578 896C622 904 652 940 660 1000z')}${disc(520, 860, 40, '#0b0f10')}
    ${line('M392 990C398 950 420 920 462 912', '#f0c77a', 3, 'opacity=".35"')}${box(-20, 980, 1640, 40, '#101314')}`;
}

/** A slip of the game, folded once and set down like a card on a table: black, with a silver edge. 0, 0 is the middle of its foot, it is 46 units high. */
export const slip = (x, y, size = 1, turn = 0) => `<g transform="translate(${x} ${y}) rotate(${turn}) scale(${size})">${shape('#05080a', 'M46-42L64-13L36 3z')}${line('M46-42L64-13', '#8f979e', 2)}
  ${shape('#141a1f', 'M-28-46L46-42L36 3L-41-1z')}${line('M-28-46L-41-1L36 3L46-42', SILVER, 3)}${line('M-28-46L46-42', '#59626b', 3)}${shape(SILVER, 'M4-31l7 9.5l-9 8.5l-7-9.5z')}</g>`;

/** A guest from the waist up, in full light: 0, 0 is the middle of the mask, which is 60 units tall. lean: how far the head turns to the tray, + to the right. */
function guest(x, y, size, { lady, color, kind, hair, lean, reach }) {
  const skin = '#d9ab84', gown = `${shape(skin, 'M-11 24H11V46C26 52 42 54 47 68L40 104H-40L-47 68C-42 54-26 52-11 46z')}${shape('#c08e66', 'M-11 24H11V38Q0 48-11 38z')}
      ${[-1, ...(reach ? [] : [1])].map((m) => line(`M${m * 46} 74C${m * 60} 108 ${m * 60} 140 ${m * 50} 172`, skin, 17) + line(`M${m * 56} 122C${m * 58} 142 ${m * 55} 158 ${m * 50} 176`, reach ? '#a83a45' : BONE, 18)).join('')}
      ${shape(color, 'M-42 88Q-22 76 0 92Q22 76 42 88C40 118 34 138 30 156C52 200 76 290 80 390H-80C-76 290-52 200-30 156C-34 138-40 118-42 88z')}${shape('#000', 'M10 90Q26 78 42 88C40 118 34 138 30 156C52 200 76 290 80 390H36C36 270 24 150 10 90z', 'opacity=".18"')}
      ${line('M-19 54Q0 76 19 54', BONE, 4, 'stroke-dasharray=".1 6.5"')}`;
  const tails = `${shape(skin, 'M-10 24H10V46H-10z')}${shape('#15191d', 'M-14 42C-34 50-60 50-67 76L-60 400H60L67 76C60 50 34 50 14 42z')}${line('M-62 84C-72 120-70 160-58 196M62 84C72 120 70 160 58 196', '#20262c', 26)}
      ${shape(BONE, 'M-15 40H15L21 74L10 176H-10L-21 74z')}${shape('#fffaf0', 'M-19 86L0 128L19 86L12 184L0 196L-12 184z')}${shape('#2a3138', 'M-15 41L-34 60L-26 78L-33 84L-9 178L-15 100zM15 41L34 60L26 78L33 84L9 178L15 100z')}
      ${shape('#d3cebd', 'M0 51L-17 42V61zM0 51L17 42V61z')}${disc(0, 51.5, 4, BONE)}${[140, 158].map((dy) => disc(0, dy, 2.6, GILT)).join('')}`;
  return `<g transform="translate(${x} ${y}) scale(${size})">${lady ? gown : tails}<g transform="rotate(${lean} 0 40)">
      ${lady ? shape(hair, 'M-29-6C-36-46 36-46 29-6C30 10 25 20 19 24H-19C-25 20-30 10-29-6z') + disc(-lean * 0.9, -40, 14, hair) : shape(skin, 'M-24-14C-24 18-12 34 0 36C12 34 24 18 24-14z') + shape(hair, 'M-27 2C-33-48 33-48 27 2z')}
      <g transform="translate(${lean * 0.55} 3)">${mask(kind, color)}</g></g></g>`;
}

/** 2. Eleven o'clock: the clock of the ball, the guests, and in front of them a white glove that holds out the tray with the black slips. */
export function tray() {
  const rnd = seeded(33), dust = Array.from({ length: 26 }, () => [rnd() * 1600, rnd() * 240, 1.2 + rnd() * 1.6]);
  const arch = (x, w, top) => shape('#6d5a34', `M${x - w - 14} 900V${top + w}a${w + 14} ${w + 14} 0 0 1 ${2 * w + 28} 0V900z`) + shape('url(#f2a2-arch)', `M${x - w} 900V${top + w}a${w} ${w} 0 0 1 ${2 * w} 0V900z`);
  const pillar = (x) => box(x - 32, 0, 64, 900, '#8fa99b') + box(x + 12, 0, 20, 900, '#5f7c70') + [[0, 96, '#1f4a43', '#16332f'], [96, 8, GILT, '#93743d'], [420, 8, GILT, '#93743d'], [428, 480, '#1f4a43', '#16332f']].map(([y, h, a, b]) => box(x - 32, y, 64, h, a) + box(x + 12, y, 20, h, b)).join('');
  const lamp = (x, y, r) => line(`M${x} ${y}V-20`, '#0c1716', 3) + disc(x, y, r * 5.5, 'url(#f2a2-lamp)', 'class="ip-glow"') + disc(x, y, r, '#fff0c4');
  const chandelier = (x) => line(`M${x} 100V176M${x - 62} 182Q${x} 212 ${x + 62} 182`, '#6d4a1c', 5) + [-62, -31, 0, 31, 62].map((dx) => disc(x + dx, 172 + (62 - Math.abs(dx)) * 0.2, 6, '#fffbe6')).join('');
  const guests = [[150, 300, 1.5, { kind: 'raven', color: '#2a2e36', hair: '#1d1713', lean: 9 }], [1470, 292, 1.5, { kind: 'white', color: '#2a2e36', hair: '#6b6458', lean: -9 }], [548, 296, 1.5, { kind: 'fox', color: '#a5483a', hair: '#3a281c', lean: 6 }], [1062, 296, 1.5, { kind: 'half', color: '#1f4a43', hair: '#1d1713', lean: -7 }],
    [340, 344, 1.72, { lady: true, reach: true, kind: 'sun', color: '#8f2f3a', hair: '#7d5a36', lean: 10 }], [1268, 340, 1.72, { lady: true, kind: 'cat', color: '#2f5c6e', hair: '#1d1713', lean: -9 }], [800, 352, 1.72, { lady: true, kind: 'owl', color: '#5b2f6e', hair: '#4a3524', lean: 3 }]];
  const slips = [[704, 510, 1, -4], [796, 512, 1, 3], [888, 508, 1, 6], [572, 546, 1.12, -6], [672, 556, 1.12, 4], [776, 560, 1.12, -4], [884, 554, 1.12, 2]];
  const sleeve = 'M1640 566C1500 540 1390 524 1300 516L1286 636C1390 672 1500 712 1640 748z';
  return `<defs>${shade('f2a2-wall', [[0, '#0f2020'], [0.5, '#2d4a45'], [1, '#23403b']])}${shade('f2a2-arch', [[0, '#ffd98a'], [0.6, '#edbb66'], [1, '#a8702f']])}${glow('f2a2-lamp', '#ffd98a', 0.8)}
      ${shade('f2a2-silver', [[0, '#e6ebec'], [0.5, '#aab4ba'], [1, '#d5dcdf']], 'x2="1" y2=".25"')}${shade('f2a2-glove', [[0, '#fbf8ee'], [1, '#d5cfbd']])}</defs>
    ${box(0, 0, 1600, 1000, 'url(#f2a2-wall)')}${arch(340, 170, 104)}${arch(1260, 170, 104)}${chandelier(340)}${chandelier(1260)}${[-10, 590, 1010, 1610].map(pillar).join('')}
    ${clock('f2a2-clock', 800, 178, 78, -30, 0)}${lamp(104, 200, 15)}${lamp(676, 262, 12)}${lamp(924, 262, 12)}${lamp(1496, 200, 15)}
    ${guests.map(([x, y, size, who]) => guest(x, y, size, who)).join('')}
    <g class="ip-fall">${[-240, 0, 240, 480].map((dy) => dust.map(([x, y, r]) => disc(x.toFixed(0), (y + dy).toFixed(0), r.toFixed(1), '#ffe9b8', 'opacity=".7"')).join('')).join('')}</g>
    <ellipse cx="760" cy="562" rx="372" ry="66" fill="#59646b"/><ellipse cx="760" cy="552" rx="372" ry="66" fill="url(#f2a2-silver)"/><ellipse cx="760" cy="552" rx="326" ry="50" fill="#7f8b92"/><ellipse cx="760" cy="556" rx="322" ry="47" fill="#a9b4ba"/>
    ${line('M446 520C520 498 620 490 720 488', '#ffffff', 4, 'opacity=".8"')}${line('M470 590C540 606 640 614 740 615', '#ffffff', 3, 'opacity=".55"')}
    ${slips.map(([x, y, k, turn]) => `<ellipse cx="${x + 8}" cy="${y + 1}" rx="${52 * k}" ry="${9 * k}" fill="#4d575e" opacity=".55"/>`).join('')}${slips.map((one) => slip(...one)).join('')}
    ${line('M419 474C446 512 474 520 500 508', '#d9ab84', 29)}${shape('#a83a45', 'M464 500C496 506 528 492 556 464C566 454 580 448 594 444L618 436C628 434 630 446 620 450L606 456V484L584 484C560 508 520 538 472 531C450 528 446 498 464 500z')}
    <g transform="translate(640 480)"><g class="ip-sway">${slip(0, 0, 1.05, -14)}</g></g>${shape('#a83a45', 'M572 462C586 464 598 458 610 453C620 451 624 463 614 468C602 476 592 484 578 486z')}${line('M474 526C518 530 556 502 580 482C594 480 604 475 613 469', '#7d2731', 5)}
    ${shape('#0f1316', sleeve)}${shape('#1c2228', 'M1640 566C1500 540 1390 524 1300 516L1297 546C1400 556 1520 580 1640 610z')}${[[1340, 640], [1376, 652], [1412, 664]].map(([x, y]) => disc(x, y, 7, BRASS)).join('')}
    ${shape(BONE, 'M1302 508L1262 506L1244 634L1286 646z')}${shape('#c9c4b2', 'M1294 582L1251 580L1244 634L1286 646z')}${disc(1272, 612, 7, GILT)}
    ${shape('url(#f2a2-glove)', 'M1266 514C1226 504 1190 506 1160 520C1120 516 1060 520 1016 530C996 535 996 556 1018 558C1054 558 1086 560 1112 566C1098 590 1056 604 1010 612C990 617 994 638 1014 638C1040 640 1080 640 1110 642C1160 650 1204 646 1250 628z')}
    ${shape('#c9c3b1', 'M1096 630C1060 632 1036 640 1040 652C1060 662 1120 664 1176 652L1216 638z')}${shape('url(#f2a2-glove)', 'M1112 566C1098 590 1056 604 1010 612C990 617 994 638 1014 638C1040 640 1080 640 1110 642C1160 650 1204 646 1250 628L1200 580z')}${line('M1112 566C1130 562 1150 556 1166 546M1030 626C1070 624 1104 618 1130 606', '#b3ac98', 4)}${line('M1196 530L1238 540M1190 552L1236 560M1190 575L1232 580', '#b3ac98', 3.5)}`;
}
