/**
 * What stands beside the line, each drawn once in centimetres: its foot at 0, 0, upwards is negative. draw(c, paint, turn) gets the
 * colours of the hour from paint('#rrggbb'); turn is a number between 0 and 1 of its own, so that no two are alike.
 */
const paths = new Map();
/** Fills one outline. An outline is only read once. */
export function fill(c, color, d) {
  if (!paths.has(d)) paths.set(d, new Path2D(d));
  c.fillStyle = color;
  c.fill(paths.get(d));
}
export function stroke(c, color, width, d) {
  if (!paths.has(d)) paths.set(d, new Path2D(d));
  Object.assign(c, { strokeStyle: color, lineWidth: width, lineCap: 'round', lineJoin: 'round' });
  c.stroke(paths.get(d));
}
const rect = (x, y, w, h) => `M${x} ${y}h${w}v${h}h${-w}z`;

/** The fir of the introduction, twelve metres high. */
const FIR = 'M0-1200L160-800H90L265-430H185L385 0H-385L-185-430H-265L-90-800H-160z', FIR_LIT = 'M0-1200L160-800H90L265-430H185L385 0H150L60-430L70-800z';
const FIR_SNOW = 'M0-1200L160-800L112-822L78-772L44-842L8-806zM90-800L265-430L212-456L158-398L110-478L52-420L66-620zM185-430L385 0L318-34L250 18L176-58L96 6L112-220z';
export function fir(c, paint, turn) {
  c.scale(0.85 + turn * 0.4, 0.8 + turn * 0.55);
  fill(c, paint('#1d4a42'), FIR);
  fill(c, paint('#2b6153'), FIR_LIT);
}
export function firInSnow(c, paint, turn) {
  c.scale(0.85 + turn * 0.4, 0.8 + turn * 0.55);
  fill(c, paint('#1c3a40'), FIR);
  fill(c, paint('#f2f6fa'), FIR_SNOW);
}

/** Poplars, birches and the round heads of an orchard. */
export function poplar(c, paint, turn) {
  c.scale(1, 0.8 + turn * 0.5);
  stroke(c, paint('#5b4636'), 26, 'M0 0V-300');
  fill(c, paint('#4f8a52'), 'M0-1250C110-1050 130-600 90-300Q0-180-90-300C-130-600-110-1050 0-1250z');
  fill(c, paint('#7fb064'), 'M10-1200C100-1000 120-600 86-310Q50-260 20-250C60-600 60-1000 10-1200z');
}
export function round(c, paint, turn) {
  stroke(c, paint('#5b4636'), 34, 'M0 0V-260M0-180L90-320');
  c.scale(0.8 + turn * 0.6, 0.8 + turn * 0.4);
  fill(c, paint(turn > 0.5 ? '#4a7f4b' : '#5b8f50'), 'M-250-300C-330-420-230-560-120-560C-60-690 130-680 160-550C290-540 310-380 230-290C120-220-150-220-250-300z');
  fill(c, paint('#86b468'), 'M60-640C130-630 160-590 160-550C290-540 310-380 230-290C190-265 140-250 90-245C190-330 170-480 60-640z');
}
export function cypress(c, paint, turn) {
  c.scale(0.9, 0.8 + turn * 0.5);
  fill(c, paint('#24493c'), 'M0-1150C70-900 86-500 60-60Q0 20-60-60C-86-500-70-900 0-1150z');
  fill(c, paint('#3d6a4c'), 'M6-1110C72-880 84-500 58-60Q36-20 14-10C44-400 40-800 6-1110z');
}
/** A stone pine, as they stand along that coast: a bare trunk that leans, and a flat dark cloud on it. */
export function pine(c, paint, turn) {
  if (turn > 0.5) c.scale(-1, 1);
  stroke(c, paint('#6b4530'), 44, 'M0 20C30-250-10-420 60-640');
  stroke(c, paint('#6b4530'), 26, 'M20-430C-60-540-130-590-190-640M50-560C120-620 170-650 230-670');
  fill(c, paint('#26503f'), 'M-420-640C-450-760-300-830-190-800C-120-920 100-930 170-830C300-870 470-780 440-670C420-600 260-610 150-620C40-590-90-610-190-600C-290-580-400-590-420-640z');
  fill(c, paint('#4b7a4e'), 'M-330-730C-290-810-230-815-190-800C-120-920 100-930 170-830C300-870 430-800 440-700C300-780 160-740 60-760C-60-790-200-720-330-730z');
}
export function palm(c, paint, turn) {
  if (turn > 0.5) c.scale(-1, 1);
  c.scale(1, 0.85 + turn * 0.3);
  stroke(c, paint('#7a563a'), 38, 'M0 20C-40-300-30-600 40-880');
  const leaf = 'M0 0C70-110 230-130 340-20C260-60 170-40 120-10C80-40 40-30 0 0z';
  c.translate(40, -880);
  for (const [lean, size, color] of [[-2.75, 1, '#2f5a3f'], [-2.2, 1.05, '#3f6e48'], [-1.6, 0.95, '#3f6e48'], [-0.95, 1.05, '#3f6e48'], [-0.25, 1.1, '#4b7a4e'], [0.35, 1, '#2f5a3f'], [2.85, 1, '#4b7a4e'], [3.5, 1.05, '#3f6e48']]) {
    c.save();
    c.rotate(lean);
    c.scale(size, Math.abs(lean) > 1.6 ? -size : size);
    fill(c, paint(color), leaf);
    c.restore();
  }
}
export function bush(c, paint, turn) {
  c.scale(1 + turn, 0.55 + turn * 0.4);
  fill(c, paint('#3f7048'), 'M-260 20C-280-90-160-150-90-120C-50-190 90-190 120-110C210-130 290-50 260 20z');
}

/** A line of posts, and the poles that carry the wire. */
export const post = (c, paint, turn, snow) => {
  fill(c, paint('#5a4030'), rect(-9, -120, 18, 130));
  if (snow) fill(c, paint('#eef4f8'), 'M-14-118Q0-146 14-118z');
};
export function pole(c, paint) {
  fill(c, paint('#3a2c26'), 'M-13 40L-9-800H9L13 40z');
  fill(c, paint('#3a2c26'), rect(-110, -742, 220, 16) + rect(-80, -672, 160, 14));
  for (const [x, y] of [[-100, -742], [100, -742], [-70, -672], [70, -672]]) fill(c, paint('#c9d6d2'), `M${x - 9} ${y}v-26q9-10 18 0v26z`);
}

/** The village below the line: a church with an onion on its tower, and its houses. snow 0..1 on the roofs. */
export function church(c, paint) {
  fill(c, paint('#e9e0cc'), rect(-60, -760, 260, 780) + rect(200, -470, 720, 490));
  fill(c, paint('#c9bda4'), rect(-60, -760, 90, 780));
  fill(c, paint('#8a5a42'), 'M180-470L300-720H850L950-470z');
  fill(c, paint('#4f8a78'), 'M-80-760C-80-880 40-880 60-990C66-1020 68-1080 70-1180C72-1080 74-1020 80-990C100-880 220-880 220-760z');
  fill(c, paint('#4a4038'), 'M40-560v-90a30 30 0 0 1 60 0v90zM300-140v-180a40 40 0 0 1 80 0v180zM520-140v-180a40 40 0 0 1 80 0v180zM740-140v-180a40 40 0 0 1 80 0v180z');
  fill(c, paint('#f4f7f4'), 'M196-500L300-720H850L880-645Q700-690 520-640T250-610z');
}
const HOUSES = [['#d8c4a0', '#8a4f3a'], ['#c9a987', '#74463a'], ['#e6dcc6', '#96604a']];
export function chalet(c, paint, turn, snow) {
  const [wall, roof] = HOUSES[Math.floor(turn * 3)];
  fill(c, paint(wall), rect(-230, -320, 460, 340));
  fill(c, paint(roof), 'M-300-310L-40-540H60L310-310z');
  fill(c, paint('#6b4630'), rect(-230, -190, 460, 26));
  fill(c, paint('#4a4038'), rect(-160, -140, 70, 90) + rect(-30, -140, 70, 160) + rect(110, -140, 70, 90));
  if (snow) fill(c, paint('#f0f5f7'), 'M-300-310L-40-540H60L310-310Q230-350 150-330T-40-340T-220-330z');
}
/** A farm among the vines: ochre walls, a round roof of tiles, one tower. */
export function masia(c, paint) {
  fill(c, paint('#e8c48a'), rect(-420, -470, 840, 490));
  fill(c, paint('#c99a62'), rect(-420, -470, 200, 490));
  fill(c, paint('#f0d4a0'), rect(180, -760, 210, 300));
  fill(c, paint('#b0583a'), 'M-470-460L-20-620L470-460zM150-750L285-840L420-750z');
  fill(c, paint('#5a3b2c'), 'M-70 20v-170a70 70 0 0 1 140 0V20z' + rect(-320, -340, 70, 100) + rect(-120, -340, 70, 100) + rect(80, -340, 70, 100) + rect(270, -340, 70, 100) + rect(255, -650, 60, 90));
}

/** On the water: a white steamer on the lake, and sails on the sea. */
export function steamer(c, paint) {
  fill(c, paint('#f6f2e6'), 'M-620-90H640L540 40H-520z');
  fill(c, paint('#b8442f'), 'M-552 0H570L540 40H-520z');
  fill(c, paint('#f6f2e6'), rect(-380, -220, 720, 134) + rect(-200, -320, 380, 104));
  fill(c, paint('#3d5a63'), [-330, -230, -130, -30, 70, 170, 260].map((x) => rect(x, -180, 58, 50)).join('') + rect(-160, -290, 300, 44));
  fill(c, paint('#d6ae62'), rect(-40, -500, 100, 182));
  fill(c, paint('#2b2f35'), rect(-40, -500, 100, 44));
}
export function sail(c, paint, turn) {
  if (turn > 0.5) c.scale(-1, 1);
  fill(c, paint('#5a3b30'), 'M-190-30H200L150 40H-140z');
  fill(c, paint('#fffaf0'), 'M10-60V-760C190-560 230-300 210-60z');
  fill(c, paint('#f0dcc0'), 'M-16-60V-680C-110-480-170-260-180-60z');
}

/** Houses of the city: flat roofs, narrow balconies, shutters, a lit window here and there. */
export function block(c, paint, turn, low) {
  const floors = low ? 2 : 4 + Math.floor(turn * 2.6), w = 560 + turn * 320, high = floors * 310;
  fill(c, paint(['#d99a6c', '#e8c08c', '#c47e5e', '#dcb39a'][Math.floor(turn * 13) % 4]), rect(-w / 2, -high - 40, w, high + 80));
  fill(c, paint('#8d5847'), rect(-w / 2 - 20, -high - 66, w + 40, 34) + rect(w / 2 - 170, -high - 220, 110, 160));
  const cols = Math.round(w / 170), gap = w / cols, at = [];
  for (let f = 0; f < floors; f++) for (let i = 0; i < cols; i++) at.push([-w / 2 + gap * (i + 0.5), -high + f * 310, (i * 3 + f * 5 + Math.floor(turn * 40)) % 9 === 0]);
  for (const [x, y, lit] of at) {
    c.fillStyle = lit ? '#ffd98a' : paint('#4c3b42');
    c.fillRect(x - 38, y + 50, 76, 190);
  }
  c.fillStyle = paint('#4c3b42');
  for (let f = 0; f < floors; f++) c.fillRect(-w / 2 + 24, -high + f * 310 + 236, w - 48, 12);
}
/** The towers everybody knows, far off above the roofs. */
export function family(c, paint) {
  c.scale(0.62, 0.62);
  const tower = (x, w, h) => `M${x - w} 200L${x - w * 0.9} ${-h * 0.5}Q${x - w * 0.62} ${-h * 0.86} ${x - w * 0.1} ${-h}h${w * 0.2}Q${x + w * 0.62} ${-h * 0.86} ${x + w * 0.9} ${-h * 0.5}L${x + w} 200z`;
  const four = [[-330, 1720], [-130, 1980], [130, 1980], [330, 1720]];
  fill(c, paint('#9c6656'), tower(0, 210, 2560) + tower(-240, 110, 2060) + tower(240, 110, 2060));
  fill(c, paint('#c08468'), four.map(([x, h]) => tower(x, 104, h)).join('') + 'M-470 200V-620L-330-760H330L470-620V200z');
  fill(c, paint('#7d4c42'), four.map(([x, h]) => [0.42, 0.5, 0.58, 0.66, 0.74, 0.82].map((u) => rect(x - 40, -h * u - 44, 22, 92) + rect(x + 18, -h * u - 44, 22, 92)).join('')).join('')
    + 'M-150 200V-260Q-150-420 0-560Q150-420 150-260V200zM-400 200v-330q0-90 80-130q80 40 80 130V200zM240 200v-330q0-90 80-130q80 40 80 130V200z');
  fill(c, paint('#ffd98a'), [[0, 2560, 1.6], ...four.map(([x, h]) => [x, h, 1])].map(([x, h, s]) => `M${x - 26 * s} ${-h - 30}h${52 * s}v${40 * s}h${-52 * s}zM${x - 7 * s} ${-h - 90 * s}h${14 * s}v${110 * s}h${-14 * s}z`).join(''));
}

/** On the platform. */
export function column(c, paint) {
  fill(c, paint('#3c4a56'), 'M-26 0L-20-420H20L26 0z' + rect(-44, -26, 88, 30));
  fill(c, paint('#52636f'), rect(4, -420, 12, 396));
  stroke(c, paint('#3c4a56'), 14, 'M0-330Q10-430 120-440M0-330Q-10-430-120-440');
  fill(c, 'rgb(255 214 138 / .16)', 'M-210-418a90 90 0 0 1 180 0a90 90 0 0 1-180 0zM30-418a90 90 0 0 1 180 0a90 90 0 0 1-180 0z');
  fill(c, '#ffe9b8', 'M-146-418a26 26 0 0 1 52 0a26 26 0 0 1-52 0zM94-418a26 26 0 0 1 52 0a26 26 0 0 1-52 0z');
}
export function bench(c, paint) {
  fill(c, paint('#7a4f34'), rect(-170, -56, 340, 14) + rect(-170, -104, 340, 12) + rect(-170, -84, 340, 12));
  fill(c, paint('#2e3a44'), rect(-150, -110, 10, 114) + rect(140, -110, 10, 114));
}
export function tub(c, paint) {
  fill(c, paint('#a8583a'), 'M-46-80H46L34 0H-34z');
  c.translate(0, -78);
  c.scale(0.3, 0.3);
  for (const [lean, flip] of [[-2.5, -1], [-2, -1], [-1.5, 1], [-1, 1], [-0.5, 1], [-3, -1]]) {
    c.save();
    c.rotate(lean);
    c.scale(1, flip);
    fill(c, paint('#4b7a4e'), 'M0 0C70-90 230-100 380 0C260-30 100-20 0 0z');
    c.restore();
  }
}
