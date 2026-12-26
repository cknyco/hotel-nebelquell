/**
 * Pictures 3 and 4 of The Night of the Masks, in the manner of introthen.js and intronow.js: the house cut open, flat shapes, lamplight.
 * 3: 1962. The house at its cellar door: on the left the ball, then a wall lamp, and a stair of real steps that goes down through the earth into
 * the dark, where the spring shimmers green. One small figure on it, a cloak from hood to hem and a storm lantern held low. It has to fit all
 * six of the case: nothing of a mask, a tool, a hand, a gait or a build may be seen.
 * 4: tonight. The house of the first film's last picture from nearer by, with its moon and its roofs: Jhon of the walk through the snow goes up
 * in the open brass lift, a lantern in his hand, and looks up; on the dark floor above black slips lie about, and out of four doors look masks.
 */
import { seeded } from './art.js';
import { box, disc, glow, halo, line, shade, shape } from './introkit.js';
import { slip } from './film2a.js';
import { mask } from './masks.js';
import { fir, peak } from './scene.js';

const DARK = '#0d1414', INK = '#2b1a0e', BRASS = '#c79a4c', GILT = '#d6ae62', BONE = '#ece8dc', SNOW = '#dfe6dd', ROOF = '#1f4a43', GREEN = '#86cbb6';
const BRIGHT = '#edbb66', MILD = '#a8702f', DIM = '#48331f';

/** Snow that falls without a seam: three sheets, one above the other, as far apart as .ip-fall slides. */
function snowfall(rnd, count) {
  const flakes = Array.from({ length: count }, () => [rnd() * 1600, rnd() * 240, 1.4 + rnd() * 2.6]);
  return `<g class="ip-fall">${[-240, 0, 240].map((dy) => flakes.map(([x, y, r]) => disc(x.toFixed(0), (y + dy).toFixed(0), r.toFixed(1), BONE)).join('')).join('')}</g>`;
}

/** A storm lantern that hangs from 0, 0 and is 26 units long. light: the id of its glow. */
const lantern = (light) => `${disc(0, 15, 46, `url(#${light})`, 'class="ip-glow"')}${line('M-6 9Q0-9 6 9', BRASS, 1.3)}${shape(BRASS, 'M-3.5 5h7l2.5 4h-12z')}${box(-5, 9, 10, 11, '#ffe3a0')}
  ${disc(0, 15.5, 2.9, '#fffbe6')}${line('M-5 9v11M5 9v11', '#8a6630', 1.2)}${shape(BRASS, 'M-7 20h14l-1.5 5h-11z')}`;

const pane = (x, y, w, h) => shape('#1c3040', `M${x} ${y}v${w / 2 - h}a${w / 2} ${w / 2} 0 0 1 ${w} 0V${y}z`) + line(`M${x + w / 2} ${y - h}V${y}M${x} ${y - h * 0.5}h${w}`, INK, 4);

/** A pair of the ball, small: feet at 0, 0, the taller one 100 units. */
const waltz = (x, y, turn, gown, kinds) => `<g transform="translate(${x} ${y}) scale(${turn} 1)">
  ${shape('#15181b', 'M-24 0L-20-44C-26-62-24-76-13-80H-3C6-76 8-60 2-44L6 0H-4L-8-34L-13 0z')}${shape(BONE, 'M-6-79L-1-60L1-77z')}
  ${shape(gown, 'M10-74H24C28-62 26-54 24-47C38-30 46-14 48 0H-4C-2-16 4-34 12-47C8-56 8-64 10-74z')}${line('M-8-73L8-60L15-68M22-70L6-84L0-96', '#d9ab84', 4)}${line('M-8-73L7-61M-2-74L2-94', '#15181b', 6)}
  ${[[-8, -91, kinds[0]], [17, -85, kinds[1]]].map(([hx, hy, kind]) => `${disc(hx, hy - 1, 8.4, '#2a2018')}<g transform="translate(${hx} ${hy}) scale(.32)">${mask(kind, '#7a2f3a')}</g>`).join('')}</g>`;

const STAIR = { x: 500, y: 290, tread: 34, rise: 21, steps: 17 };
/** 3. The cellar stair at a quarter to twelve. */
export function stairs() {
  const rnd = seeded(29), { x: X, y: Y, tread, rise, steps } = STAIR, at = (i) => [X + i * tread, Y + (i + 1) * rise], [fx, fy] = at(steps);
  const profile = Array.from({ length: steps }, (_, i) => `V${at(i)[1]}h${tread}`).join('');
  const tone = (i) => { const k = i / (steps - 1); return k < 0.62 ? ['#f3cf8e', 0.95 - k * 1.25] : [GREEN, (k - 0.5) * 1.1]; };
  const edges = Array.from({ length: steps }, (_, i) => { const [x, y] = at(i), [color, alpha] = tone(i); return line(`M${x + 1} ${y}h${tread + 2}`, color, 4, `opacity="${alpha.toFixed(2)}"`); }).join('');
  const shaft = `M476 126H716V302L${fx + 34} ${302 + (fx + 34 - 716) * rise / tread}V${fy + 2}H${fx}L${X} ${Y + rise + 14}H476z`;
  const cavern = `M${fx - 34} ${fy}V${fy - 100}C1110 530 1140 500 1196 484C1250 456 1330 450 1400 458C1480 446 1570 474 1640 466V742C1500 752 1330 756 1230 742C1170 734 1160 690 1120 ${fy + 14}H${fx - 34}z`;
  const spikes = [[1180, 494, 40], [1246, 468, 26], [1322, 456, 52], [1392, 462, 30], [1474, 462, 60], [1540, 472, 34]].map(([x, y, l]) => shape(DARK, `M${x - 15} ${y - 14}h30l-15 ${l + 14}z`)).join('');
  const courses = Array.from({ length: 13 }, (_, r) => `M470 ${302 + r * 30}H1120${Array.from({ length: 8 }, (_, c) => `M${500 + c * 84 + (r % 2) * 42} ${302 + r * 30}v30`).join('')}`).join('');
  const rail = `M${X + 24} ${Y - 46}L${fx - 6} ${fy - 58}`, [wx, wy] = at(8);
  const cloaked = `${shape('#11191c', 'M12-97C5-111-12-112-18-99C-21-91-20-85-24-73C-32-50-36-32-56-21H-19L-17 0H21C21-18 23-34 21-46L33-49C36-55 31-60 25-63C22-72 18-78 12-82C15-88 15-92 12-97z')}
    ${shape('#05090a', 'M12-97C4-99 0-92 3-86C5-82 9-81 12-82C15-88 15-92 12-97z')}${line('M-9-80C-14-56-18-34-30-19M-2-76C-4-50-6-26-6-3M10-74C13-50 12-26 10-3', '#080e10', 2.6)}
    ${line('M13-96C15-92 15-88 12.5-82C18-78 22-72 25-63C31-60 35-56 33-50M21-44C23-32 21-16 21-1', '#f0b765', 2.2, 'opacity=".85"')}${line('M-17-101C-21-91-20-85-24-73C-31-52-36-34-52-22', '#a87a44', 2, 'opacity=".5"')}`;
  return `<defs>${shade('f2b3-sky', [[0, '#060a0d'], [1, '#1d3338']])}${shade('f2b3-wall', [[0, '#b07a3a'], [0.3, '#6d4a28'], [0.58, '#2a2a22'], [0.8, '#142624'], [1, '#1d4a42']], `gradientUnits="userSpaceOnUse" x1="560" y1="230" x2="${fx}" y2="${fy - 40}"`)}
      ${shade('f2b3-stone', [[0, '#c99a5a'], [0.3, '#6f5a3c'], [0.62, '#2f3a33'], [1, '#2a5f55']], `gradientUnits="userSpaceOnUse" x1="${X}" y1="0" x2="${fx}" y2="0"`)}
      ${glow('f2b3-lamp', '#ffe0a0', 0.8)}${glow('f2b3-low', '#ffc870', 0.75)}${glow('f2b3-deep', '#a9ecd6', 0.95)}<clipPath id="f2b3-shaft"><path d="${shaft}"/></clipPath><clipPath id="f2b3-cave"><path d="${cavern}"/></clipPath></defs>
    ${box(0, 0, 1600, 1000, 'url(#f2b3-sky)')}${[[900, 130, 330, 330], [1270, 60, 400, 400], [1600, 140, 330, 260]].map((m) => peak(m, 420, '#14262a', '#1c3338', rnd)).join('')}${snowfall(rnd, 40)}
    ${[[840, 286, 1], [896, 288, 1.4], [1330, 280, 1.1], [1440, 280, 1.4], [1536, 282, 1.3]].map(([x, y, s]) => fir(x, y, s, '#0a1213')).join('')}
    ${box(-20, 292, 1660, 720, '#121e1e')}${shape('#0e1818', 'M-20 560C300 520 420 610 700 640S1300 760 1620 740V1010H-20z')}
    ${line('M-20 372C120 360 260 382 440 370M-20 470C140 456 300 482 560 466M-20 580C160 566 320 594 640 574M1010 372C1180 360 1380 384 1620 368M-20 690C160 676 400 706 760 684', '#22383a', 3)}
    ${shape(SNOW, 'M728 318V268C820 300 960 262 1100 280S1420 268 1620 276V318z')}
    ${box(-20, -20, 504, 332, DARK)}${box(-20, -20, 486, 310, BRIGHT)}${box(-20, 236, 486, 54, MILD)}${pane(52, 236, 74, 150)}${pane(208, 236, 74, 150)}${pane(364, 236, 74, 150)}
    ${line('M244 0V104M176 116Q244 150 312 116', INK, 4)}${[176, 210, 244, 278, 312].map((x, i) => disc(x, [106, 118, 122, 118, 106][i], 26, 'url(#f2b3-lamp)') + disc(x, [106, 118, 122, 118, 106][i], 4.5, '#fff3d0')).join('')}
    ${waltz(92, 288, 1, '#8f2f3a', ['white', 'half'])}${waltz(238, 290, -1, '#1f6f6a', ['half', 'sun'])}${waltz(356, 288, 1, '#5b2f6e', ['moon', 'white'])}
    ${shape(ROOF, 'M466 126V40H664L748 126z')}${shape(SNOW, 'M466 88V30H664L710 86q-50-12-110-4t-134 6z')}${box(466, 124, 268, 188, DARK)}
    <path d="${shaft}" fill="${DARK}" stroke="${DARK}" stroke-width="26" stroke-linejoin="round"/>
    ${shape('#0c1a19', cavern)}<g clip-path="url(#f2b3-cave)"><g class="ip-glow"><ellipse cx="1400" cy="716" rx="430" ry="210" fill="url(#f2b3-deep)"/></g><ellipse cx="1410" cy="742" rx="300" ry="34" fill="#c9f3e4" opacity=".85"/><ellipse cx="1410" cy="746" rx="200" ry="20" fill="#f3fbf2"/>${spikes}</g>
    <g class="ip-steam" stroke="#a9ecd6" stroke-width="5" stroke-opacity=".4">${[1290, 1400, 1520].map((x, i) => `<path d="M${x} ${690 - i % 2 * 20}c-20-20 20-40 0-62s18-38 4-62"/>`).join('')}</g>
    <path d="${shaft}" fill="url(#f2b3-wall)"/><g clip-path="url(#f2b3-shaft)"><path d="${courses}" fill="none" stroke="#000" stroke-width="2" opacity=".16"/>
      <g class="ip-glow">${disc(626, 200, 230, 'url(#f2b3-lamp)')}</g>${disc(wx + 48, wy - 32, 130, 'url(#f2b3-low)')}</g>
    ${line(rail, '#1b1a14', 9, 'opacity=".5" transform="translate(3 5)"')}${line([2, 5, 8, 11, 14].map((i) => `M${at(i)[0]} ${at(i)[1] - 58}v12`).join(''), '#5d4522', 5)}${line(rail, '#8a6630', 6)}${[0, 1, 2, 3, 4, 5].map((i) => box(fx + 34 - (i % 2 ? 26 : 14), fy - 124 + i * 21, i % 2 ? 26 : 14, 19, '#2f6e62')).join('')}${line(`M${fx - 2} ${fy + 2}H1116C1150 690 1166 728 1206 738`, '#3f8374', 4, 'opacity=".7"')}
    ${line(`M${X - 20} ${Y + 50}L${fx - 58} ${fy + 8}H${fx + 30}`, DARK, 13)}${shape('url(#f2b3-stone)', `M${X - 24} ${Y}H${X}${profile}V${fy + 4}H${fx - 58}L${X - 24} ${Y + 42}z`)}${edges}${line(`M476 ${Y}H${X}`, '#f3cf8e', 4)}
    ${box(463, 146, 16, 144, '#f3cf8e')}${shape('#5b3a22', `M478 146L522 158V${Y + 12}L478 ${Y}z`)}${disc(512, 232, 3.5, GILT)}
    ${line('M626 230V206M612 230H640', BRASS, 6)}${disc(626, 194, 15, '#fff3d0')}${disc(326, 146, 24, INK)}${disc(326, 146, 20, BONE)}${line('M326 146L324 135M326 146L311 146', INK, 3.5)}
    <g transform="translate(${wx + 17} ${wy})">${cloaked}<g transform="translate(32 -51) scale(1.15)">${lantern('f2b3-low')}</g></g>`;
}

/** Jhon of the walk through the snow (introkit.js), standing, and nearer: he looks up. 0, 0 is between his feet, he is 112 units tall. */
function jhon(light) {
  const skin = '#c98f63', shadeOf = '#b0774e', jeans = '#2c3d52';
  return `${line('M3-45L8-24L8-4', '#223144', 10.5)}${line('M7-3h9', '#1f1815', 6.5)}${line('M5-68L17-58L27-70', '#b98622', 8.5)}
    ${line('M-2-45L-4-24L-6-4', jeans, 11)}${line('M-7-3h9', '#2a201b', 7)}
    ${shape('#e0a92f', 'M-11-41C-13-60-12-74-3-78C6-80 12-74 12-62V-41z')}${shape('#2b2f35', 'M-12-45C-14-60-13-74-4-77C5-79 11-73 11.5-62V-45z')}
    ${line('M-11.5-69Q0-66 11-69M-12.3-61Q0-58 11.5-61M-12.3-53Q0-50 11.5-53', '#474d56', 1.3)}${line('M9.5-73C11-68 10.6-55 10.6-45', '#8e959c', 1)}
    ${shape(skin, 'M-3-77v-9h9l.5 9q-5 3-9.5 0z')}
    <g transform="rotate(-20 1 -82)">${shape(skin, 'M-7-91c0-12 18-13 19-1l3 5l-3 1c0 6-3 9-8 9c-7 0-11-6-11-14z')}${line('M6.5-81.5q2.5.8 4.5-.5', '#8a4e36', 1)}
      ${line('M7.5-91.5v2.4', '#14100f', 1.9)}${line('M5.2-95.2q2.5-1.8 5-.7', '#14100f', 1.3)}${shape(shadeOf, 'M-3.5-91q3.5-3 4.5.5q0 4-3 4.5z')}
      ${shape('#14100f', 'M-9-86c-4-20 9-25 19-21c5 1 6 6 3 9c-5-1-9 1-12 2c0 5-3 6-4 11c-3 1-4 1-6-1z')}${line('M-6-98q5-8 13-7', '#3b332f', 1.2)}</g>
    ${shape('#3a4048', 'M-7-77Q1-73 8-77L7-81.5Q0-78-6-81.5z')}${line('M-1-69L-8-56L-6-44', '#e0a92f', 9.5)}${line('M-10.3-47.5l8.5-1.2', '#b98622', 2)}${disc(-5.8, -41, 4.2, skin)}
    <g transform="translate(28.5 -73) scale(1.05)">${lantern(light)}</g>${disc(28, -73, 4.2, skin)}`;
}

/** Somebody in a half-open door, 0, 0 on the floor in the middle of it, and only the mask in the light. way: 1 looks to the right, -1 to the left. */
const doorway = (x, y, way, kind, color, dress) => `<g transform="translate(${x} ${y}) scale(${way} 1)">${shape('#2b1a0e', 'M-58 0V-152a58 58 0 0 1 116 0V0z')}${shape('#0a1010', 'M-48 0V-152a48 48 0 0 1 96 0V0z')}
    ${shape(dress, 'M-6 0C-10-60-8-96 14-104C36-98 46-84 48-60V0z')}${disc(16, -128, 25, '#14100f')}<g transform="translate(21 -124) rotate(12) scale(${way * 1.12} 1.12)">${mask(kind, color)}</g>
    ${shape('#6b4527', 'M-48 0V-152C-48-176-34-194-10-199V8z')}${shape('#573619', 'M-40-22V-84L-18-82V-16zM-40-100V-152C-39-164-32-174-18-180V-98z')}${disc(-15, -90, 3.6, GILT)}${line('M-10-198V8', '#d9a55c', 2.5, 'opacity=".7"')}</g>`;

/** 4. The lift goes up, and he is awaited. */
export function lift() {
  const rnd = seeded(61), floor = 392, below = 656;
  const roof = (x0, x1, ends) => shape(ROOF, `M${x0} 398L${x0 + 66 * ends[0]} 300H${x1 - 66 * ends[1]}L${x1} 398z`) + shape(SNOW, `M${x0 + 48 * ends[0]} 326L${x0 + 68 * ends[0]} 288H${x1 - 68 * ends[1]}L${x1 - 48 * ends[1]} 326q-80-22-190-8t-${x1 - x0 - 190 - 48 * (ends[0] + ends[1])} 8z`);
  const lamp = (x, y, r) => disc(x, y, r, 'url(#f2b4-lamp)', 'class="ip-glow"') + disc(x, y, 7, '#fff3d0');
  const books = box(416, 408, 276, 232, MILD) + box(436, 452, 116, 188, INK) + [0, 1, 2, 3].map((r) => Array.from({ length: 9 }, (_, i) => box(443 + i * 11.6, 460 + r * 45 + (i * 7 + r) % 4 * 3, 9.6, 36 - (i * 7 + r) % 4 * 3, ['#b8442f', GILT, '#5fa08d', BONE][(i * 3 + r) % 4])).join('')).join('')
    + [588, 626, 664].map((x, i) => disc(x, 470, 15, BONE) + line(`M${x} 470l${[7, -5, 6][i]}-7`, INK, 3)).join('') + shape('#7a2f22', 'M580 640V584q0-16 16-16h64q16 0 16 16v56z') + shape('#8f3a2a', 'M572 640v-34q0-10 10-10t10 10v14h72v-14q0-10 10-10t10 10v34z');
  const office = box(908, 408, 276, 232, BRIGHT) + shape('#2a6f62', 'M948 640V500q0-20 20-20h44q20 0 20 20v140z') + line('M990 480V408', '#1f4a43', 14) + box(962, 560, 56, 34, '#1a3a34') + box(966, 564, 48, 26, '#ff9d4a', 'class="ip-glow"') + line('M956 528h68', '#5fa08d', 4)
    + line('M1072 570h88M1086 572v66M1146 572v66', INK, 9) + line('M1116 568V536', INK, 5) + lamp(1116, 526, 84);
  const wings = box(-20, 398, 424, 260, DARK) + box(-20, 410, 408, 230, DIM) + shape('#8b8672', 'M96 640q4-92 62-92q36-32 92 0q58-4 66 92z') + pane(318, 590, 52, 112) + box(1196, 398, 440, 260, DARK) + box(1212, 410, 428, 230, DIM) + [1240, 1330, 1420, 1510].map((x) => pane(x, 600, 62, 134)).join('') + line('M1300 640v-34h130v34', INK, 9);
  const ground = box(-20, below - 16, 424, 400, DARK) + box(-20, below, 408, 300, MILD) + line('M40 800H330', '#f4efe2', 12) + [110, 185, 260].map((x) => line(`M${x} 796v-26`, '#f4efe2', 6) + lamp(x, 762, 46)).join('') + box(1196, below - 16, 440, 400, DARK) + box(1212, below, 428, 300, DIM) + [1250, 1370, 1490].map((x) => pane(x, 850, 80, 160)).join('')
    + box(416, below, 276, 300, BRIGHT) + shape(INK, 'M430 960V830h44v-28h44v-28h44v-28h44v-28h44v-28h42v270z', 'opacity=".85"') + box(908, below, 276, 300, BRIGHT) + shape('#7a4a1e', 'M960 960V800h180v160z') + line('M946 800h208', INK, 9);
  const cage = `${shape('#1a2321', 'M712 334Q800 272 888 334V628H712z')}${line(`M712 520H888${Array.from({ length: 8 }, (_, i) => `M${712 + i * 22} 520l22 54l-22 54M${734 + i * 22} 520l-22 54l22 54`).join('')}`, '#8a6630', 2.5)}<g class="ip-glow">${disc(850, 480, 190, 'url(#f2b4-lamp)')}</g>`;
  const front = `${line('M712 334V628M888 334V628', GILT, 8)}${line('M724 346V626M733 346V626M742 346V626', BRASS, 3.5)}${line('M720 400l26 44l-26 44l26 44l-26 44l26 44M746 400l-26 44l26 44l-26 44l26 44l-26 44', BRASS, 2.5)}
    ${line('M712 334Q800 272 888 334', GILT, 7)}${box(702, 330, 196, 13, GILT)}${box(702, 340, 196, 4, '#8a6630')}${box(698, 626, 204, 15, GILT)}${box(698, 637, 204, 5, '#8a6630')}${disc(800, 300, 9, GILT)}`;
  return `<defs>${shade('f2b4-sky', [[0, '#060a0d'], [1, '#1d3338']])}${glow('f2b4-lamp', '#ffe0a0', 0.75)}${glow('f2b4-near', '#ffd98a', 0.6)}${shade('f2b4-corridor', [[0, '#2a2018'], [1, '#54391f']])}</defs>
    ${box(0, 0, 1600, 1000, 'url(#f2b4-sky)')}${halo(1400, 190, 46, BONE)}${[[110, 150, 420, 400], [400, 90, 420, 420], [1230, 110, 460, 460], [1610, 220, 330, 260]].map((m) => peak(m, 560, '#14262a', '#1c3338', rnd)).join('')}${snowfall(rnd, 46)}
    ${roof(-90, 410, [0, 1])}${roof(1190, 1690, [1, 0])}${wings}${shape(ROOF, 'M372 142L442 50H1158L1228 142z')}${shape(SNOW, 'M404 100L450 38H1150L1196 100q-120-24-280-8t-330-2t-182 10z')}
    ${box(400, 138, 800, 900, DARK)}${box(416, 152, 768, floor - 152, 'url(#f2b4-corridor)')}${box(416, floor - 6, 768, 6, '#7a2f22')}${books}${office}${ground}
    ${doorway(488, floor - 6, 1, 'owl', '#5a4420', '#1c2526')}${doorway(620, floor - 6, 1, 'cat', '#5d4f92', '#2a1c2e')}${doorway(980, floor - 6, -1, 'fox', '#8f2f3a', '#1a1f26')}${doorway(1112, floor - 6, -1, 'swan', '#2f5c6e', '#16282c')}
    ${box(692, 152, 216, 890, DARK)}${box(704, 152, 192, 890, '#141d1c')}${line('M713 152V1000M887 152V1000', '#34443f', 5)}${line('M792 186V330M808 186V330', '#5f7f74', 3)}${disc(800, 184, 24, '#34443f')}${disc(800, 184, 15, '#141d1c')}${disc(800, 184, 5, BRASS)}
    ${[[440, 0.46, 5], [530, 0.4, -12], [566, 0.5, 3], [668, 0.46, 12], [934, 0.46, -9], [1022, 0.5, 4], [1064, 0.4, -14], [1160, 0.46, -3]].map(([x, size, turn]) => slip(x, floor - 4, size, turn)).join('')}
    <g class="ip-lift">${cage}<g transform="translate(790 627) scale(2.32)">${jhon('f2b4-near')}</g>${front}</g>`;
}
