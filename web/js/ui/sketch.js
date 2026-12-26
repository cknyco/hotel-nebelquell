/**
 * What Jhon draws into his sketchbook besides the pictures: strokes of pencil and crayon, each as a CSS url(), and the wire that holds the
 * leaves. They fill whatever they are laid on. The pictures themselves are in assets/case.
 */
import { handLine, seeded } from './art.js';

const PENCIL = '#2f2d33', RED = '#b8321c', CRAYON = '#ffd23c';

/** The tooth of the paper: strokes come out grainy, as in the pictures. */
const GRAIN = `<filter id="g" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="2" seed="4"/>
  <feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 5 0 0 0 -1.35"/><feComposite in="SourceGraphic" operator="in"/></filter>`;
const url = (width, height, markup) => `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none">${markup}</svg>`)}")`;
const strokes = (color, width, path) => `${GRAIN}<g filter="url(#g)" fill="none" stroke="${color}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round"><path d="${path}"/></g>`;

/** One pull of the red pencil through a name. */
function strike() {
  const rnd = seeded(8);
  return url(300, 20, strokes(RED, 3.4, handLine(4, 11, 296, 9, rnd, 2.4) + handLine(6, 9, 292, 12, rnd, 2.4)));
}
/** Two pulls across a picture. */
function cross() {
  const rnd = seeded(21);
  return url(100, 100, strokes(RED, 5.5, handLine(12, 14, 88, 87, rnd, 3) + handLine(86, 12, 13, 88, rnd, 3)));
}
/** Twice round the one that is left, not quite meeting, as one does it by hand. */
function round() {
  const rnd = seeded(5), points = [];
  for (let i = 0; i <= 44; i++) {
    const a = -2.5 + (i / 44) * Math.PI * 4.12, out = 1 - 0.035 * rnd() - (i > 22 ? 0.03 : 0);
    points.push(`${(200 + 193 * out * Math.sign(Math.cos(a)) * Math.abs(Math.cos(a)) ** 0.55).toFixed(1)} ${(50 + 45 * out * Math.sign(Math.sin(a)) * Math.abs(Math.sin(a)) ** 0.55).toFixed(1)}`);
  }
  return url(400, 100, strokes(RED, 3, `M${points.join('L')}`));
}
/** Yellow crayon, laid on in one zigzag. */
function crayon() {
  const rnd = seeded(12);
  let path = 'M6 88';
  for (let x = 8; x < 392; x += 9) path += `L${(x + 16 + rnd() * 6).toFixed(1)} ${(7 + rnd() * 8).toFixed(1)}L${(x + rnd() * 4).toFixed(1)} ${(88 + rnd() * 8).toFixed(1)}`;
  return url(420, 100, strokes(CRAYON, 8, path));
}
/** A place that is still empty: four strokes of the pencil. */
function frame() {
  const rnd = seeded(33), box = (wobble) => handLine(7, 7, 93, 7, rnd, wobble) + handLine(93, 7, 93, 93, rnd, wobble) + handLine(93, 93, 7, 93, rnd, wobble) + handLine(7, 93, 7, 7, rnd, wobble);
  return url(100, 100, strokes(PENCIL, 1.5, box(1) + box(1.6)));
}
/** A line under a heading, from edge to edge. */
const rule = () => url(300, 8, strokes(PENCIL, 2, handLine(2, 4, 298, 4, seeded(3), 1.2) + handLine(4, 5, 290, 3.6, seeded(4), 1.2)));

/** One turn of the wire: the hole in the paper, and the double loop out of it and round the edge of the cover. */
const WIRE = `<linearGradient id="w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2f3f2"/><stop offset=".45" stop-color="#8d9496"/><stop offset="1" stop-color="#2c3032"/></linearGradient>
  <rect x="56" y="12" width="12" height="16" rx="3" fill="#1b1712"/><path d="M57 12.6h10" stroke="#fff" stroke-opacity=".35"/>
  <g fill="none" stroke-linecap="round"><path d="M62 24C40 32 10 30 8 21S36 9 62 17" stroke="#000" stroke-opacity=".35" stroke-width="5" transform="translate(1 3)"/>
  <path d="M62 17C40 8 12 8 9 16S30 25 40 24" stroke="url(#w)" stroke-width="3.4"/><path d="M62 23C40 14 12 14 9 22S30 31 40 30" stroke="url(#w)" stroke-width="3.4"/></g>`;
const wire = () => `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 40">${WIRE}</svg>`)}")`;

/** The tooth of heavy drawing paper; it is laid beside itself without a seam. */
const paper = () => `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="420" height="420"><filter id="p" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency=".42 .5" numOctaves="4" seed="9" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 .36 0 0 0 0 .27 0 0 0 0 .13 .7 .3 0 0 -.37"/></filter><rect width="420" height="420" filter="url(#p)"/></svg>`)}")`;

/** Sets everything on the root of the interface, for notebook.css. */
export function layOut(el) {
  for (const [name, picture] of Object.entries({ strike, cross, round, crayon, frame, rule, wire, paper })) el.style.setProperty(`--${name}`, picture());
}
