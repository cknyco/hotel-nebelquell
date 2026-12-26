/** Shared drawing: seeded randomness, unsteady hand-drawn lines, tide lines of dried mineral water, the wordmark. */

export function seeded(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const f = (n) => n.toFixed(2);

/** One stroke from a to b as a steady but human hand draws it: slightly bowed, ending a little past the corner. */
export function handLine(x0, y0, x1, y1, rnd, wobble = 0.12) {
  const w = () => (rnd() - 0.5) * 2 * wobble;
  const at = (t, k) => `${f(x0 + (x1 - x0) * t + w() * k)} ${f(y0 + (y1 - y0) * t + w() * k)}`;
  return `M${at(-0.012, 1)}C${at(0.33, 1.6)} ${at(0.66, 1.6)} ${at(1.012, 1)}`;
}

/** Closed uneven ring around (cx, cy), used for stains. */
function ring(cx, cy, radius, waves) {
  const points = [];
  for (let i = 0; i < 72; i++) {
    const a = (i / 72) * Math.PI * 2;
    const r = radius * waves.reduce((sum, [k, amp, phase]) => sum + amp * Math.sin(k * a + phase), 1);
    points.push(`${f(cx + Math.cos(a) * r)} ${f(cy + Math.sin(a) * r * 0.86)}`);
  }
  return `M${points.join('L')}Z`;
}

/** Tide lines left by evaporated mineral water, as a CSS url(). The rim is strongest, inner lines crowd to one side. */
export function stain(seed, color, strength) {
  const rnd = seeded(seed);
  const waves = [2, 3, 5, 7, 11].map((k) => [k, (0.22 * rnd()) / Math.sqrt(k), rnd() * 6.28]);
  const lines = [];
  for (let i = 0; i < 9; i++) {
    const shrink = 1 - i * 0.075 - rnd() * 0.03;
    const alpha = i === 0 ? strength : strength * (0.25 + rnd() * 0.45);
    const drift = i * 5;
    lines.push(`<path d="${ring(250 + drift, 250 + drift * 0.7, 205 * shrink, waves)}" stroke-opacity="${f(alpha)}" `
      + `stroke-width="${f(i === 0 ? 3.2 : 0.8 + rnd() * 1.6)}" fill-opacity="${f(strength * 0.05)}"/>`);
  }
  const markup = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 500"><g fill="${color}" stroke="${color}">`
    + `${lines.join('')}</g></svg>`;
  return `url("data:image/svg+xml,${encodeURIComponent(markup)}")`;
}

const LETTERS = {
  N: [62, 'M7 100V0M55 100V0M7 8L55 74'],
  E: [50, 'M7 0V100M7 7H50M7 37H40M7 93H50'],
  B: [62, 'M7 0V100M7 7H27A15 15 0 0 1 27 37H7M27 37A28 28 0 0 1 27 93H7'],
  L: [48, 'M7 0V93H48'],
  Q: [104, 'M52 7A43 43 0 1 1 51.9 7Z'],
  U: [62, 'M7 0V64A24 29 0 0 0 55 64V0'],
  H: [62, 'M7 0V100M55 0V100M7 46H55'],
  O: [86, 'M43 7A36 43 0 1 1 42.9 7Z'],
  T: [62, 'M0 7H62M31 7V100'],
};
const GAP = 17;

/** HOTEL above the name of the house, as on an enamel sign: the same letters at a third of their size and wide apart, the left edges in line. */
const SMALL = 0.32, WIDE = 78, ABOVE = -66;
function hotel() {
  let x = 0;
  const strokes = [...'HOTEL'].map((letter) => {
    const [width, d] = LETTERS[letter], path = `<path d="${d}" transform="translate(${x} 0)"/>`;
    x += width + WIDE;
    return path;
  });
  return `<g class="wm-letters wm-hotel" transform="translate(0 ${ABOVE}) scale(${SMALL})">${strokes.join('')}</g>`;
}

/** The name of the house, with a Q for "Quell": a basin that overflows and runs away under the rest of the word. whole: the name of the game. */
export function wordmark(whole = false) {
  let x = 0;
  let qx = 0;
  const strokes = [...'NEBELQUELL'].map((letter) => {
    const [width, d] = LETTERS[letter];
    if (letter === 'Q') { x -= 11; qx = x; }
    const path = `<path d="${d}" transform="translate(${x} 0)"/>`;
    x += width + GAP;
    return path;
  });
  const end = x - GAP;
  const stream = [0, 1, 2].map((i) => {
    const points = [];
    for (let sx = qx + 15 + i * 6; sx <= end - i * 30; sx += 6) {
      const fall = Math.min(1, Math.max(0, (sx - qx - 62) / 62));
      const y = 60 + i * 8 + fall * fall * (3 - 2 * fall) * (54 - i * 2) - Math.sin((sx - qx) / 21) * (4 - 2 * fall);
      points.push(`${f(sx)} ${f(y)}`);
    }
    return `<path d="M${points.join('L')}"/>`;
  }).join('');
  const steam = [0, 1, 2].map((i) => {
    const sx = qx + 38 + i * 13;
    return `<path d="M${sx} 48C${sx - 14} 34 ${sx + 15} 22 ${sx} 6S${sx - 12} -20 ${sx + 5} -38"/>`;
  }).join('');
  return {
    viewBox: whole ? `-4 ${ABOVE - 4} ${end + 8} ${134 - ABOVE + 8}` : `-4 -42 ${end + 8} 180`,
    markup: `${whole ? hotel() : ''}<g class="wm-steam">${steam}</g><g class="wm-letters">${strokes.join('')}</g><g class="wm-stream">${stream}</g>`,
  };
}
