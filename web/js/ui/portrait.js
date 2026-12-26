/** The speakers' portraits: head and neck come from the pictures, and the clothes they wear in the game are drawn on. */
import { CASE_PICTURES, CLOSE_UPS } from '../sim/types.js';
import { svg } from './dom.js';
import { casePicture } from './pages.js';

/** Per picture, in its own 640 x 640 pixels: where the collar meets the neck on the left and on the right, where the
 *  shoulders leave the picture, and how far the collar dips in front. */
const NECK = {
  jhon_front: { left: [206, 548], right: [462, 550], from: [52, 640], to: [660, 640], dip: 74 },
  jhon_three_quarter: { left: [206, 552], right: [458, 540], from: [46, 640], to: [660, 640], dip: 70 },
  jhon_side: { left: [250, 566], right: [486, 512], from: [262, 640], to: [600, 640], dip: 62 },
  christoph_front: { left: [172, 478], right: [382, 540], from: [-30, 610], to: [490, 640], dip: 92 },
  christoph_three_quarter: { left: [252, 548], right: [470, 494], from: [150, 640], to: [660, 632], dip: 80 },
  christoph_side: { left: [250, 520], right: [492, 478], from: [262, 640], to: [622, 640], dip: 84 },
};
const LINE = 'stroke="#1c1411" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"';

const point = ([x, y], dx = 0, dy = 0) => `${x + dx} ${y + dy}`;
/** Control point of a shoulder: steep at the neck, flat further out. */
const bend = ([x0, y0], [x1, y1]) => `${x0 + (x1 - x0) * 0.32} ${y0 + (y1 - y0) * 0.62}`;
const front = ({ left, right, dip }) => `Q${(left[0] + right[0]) / 2} ${Math.max(left[1], right[1]) + dip} ${point(right)}`;

function garment(neck) {
  const { left, right, from, to } = neck;
  return `M${point(from)}Q${bend(left, from)} ${point(left)}${front(neck)}Q${bend(right, to)} ${point(to)}V700H${from[0]}Z`;
}

/** A mustard jumper with a ribbed neck under a dark quilted vest. */
function jumper(neck) {
  const { left, right, dip } = neck, wide = right[0] - left[0], low = Math.max(left[1], right[1]);
  const rib = (t) => {
    const x = left[0] + wide * t, y = left[1] + (right[1] - left[1]) * t + 2 * t * (1 - t) * dip;
    return `M${x} ${y + 5}L${x + (t - 0.5) * 14} ${y + 26}`;
  };
  return `<path fill="#2c2e34" ${LINE} d="${garment(neck)}"/>
    <path fill="#c98d2f" ${LINE} d="M${point(left)}${front(neck)}L${point(right, 14, 30)}Q${(left[0] + right[0]) / 2} ${low + dip + 110} ${point(left, -14, 30)}Z"/>
    <path fill="none" stroke="#9a6518" stroke-width="3" d="${[0.12, 0.24, 0.36, 0.48, 0.6, 0.72, 0.84].map(rib).join('')}"/>`;
}

/** A white shirt under a teal cardigan. */
function cardigan(neck) {
  const { left, right, dip } = neck, middle = (left[0] + right[0]) / 2, low = Math.max(left[1], right[1]) + dip * 0.9;
  return `<path fill="#1f6f6c" ${LINE} d="${garment(neck)}"/><path fill="#d9d8cf" d="M${point(left)}${front(neck)}L${middle + 40} 700H${middle - 40}Z"/>
    <path fill="#f1efe8" ${LINE} d="M${point(left, -4, 2)}Q${middle - 40} ${low - 20} ${middle} ${low + 8}L${middle - 62} ${low + 46}L${point(left, -34, 40)}Z"/>
    <path fill="#e4e2da" ${LINE} d="M${point(right, 4, 2)}Q${middle + 40} ${low - 20} ${middle} ${low + 8}L${middle + 62} ${low + 46}L${point(right, 34, 40)}Z"/>`;
}

export function portrait(face) {
  if (CASE_PICTURES.includes(face)) return casePicture({ id: face });      // the guilty one, behind the mask
  const name = CLOSE_UPS[face] ?? face, clothes = (name.startsWith('jhon') ? jumper : cardigan)(NECK[name]);
  const picture = svg(face in CLOSE_UPS ? '150 45 370 370' : '0 0 640 640', `<image href="assets/portraits/${name}.webp" width="640" height="640"/>${clothes}`, 'portrait');
  picture.setAttribute('preserveAspectRatio', 'xMidYMin slice');
  return picture;
}
