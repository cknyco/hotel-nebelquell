/** Brass dials: the barometers, the mixing gauge and the motor gauge of the cable car. */
import { svg } from './dom.js';

const rad = (deg) => ((deg - 90) * Math.PI) / 180;
const point = (deg, r) => `${(100 + Math.cos(rad(deg)) * r).toFixed(1)} ${(100 + Math.sin(rad(deg)) * r).toFixed(1)}`;

/** marks: [{deg, text}], written at radius `reach`. Angles run clockwise from the top. Returns {el, turn(deg)}. */
export function gauge({ marks, from, to, ticks, reach = 54, caption = '', className = '' }) {
  const lines = Array.from({ length: ticks + 1 }, (_, i) => {
    const deg = from + ((to - from) * i) / ticks;
    return `<path class="g-tick" d="M${point(deg, 76)}L${point(deg, 70)}"/>`;
  }).join('');
  const labels = marks.map(({ deg, text }) => {
    const [x, y] = point(deg, reach).split(' ');
    return `<path class="g-mark" d="M${point(deg, 78)}L${point(deg, 67)}"/><text x="${x}" y="${y}">${text}</text>`;
  }).join('');
  const el = svg('0 0 200 200', `
    <circle class="g-rim" cx="100" cy="100" r="96"/><circle class="g-groove" cx="100" cy="100" r="89"/>
    <circle class="g-face" cx="100" cy="100" r="83"/><path class="g-arc" d="M${point(from, 78)}A78 78 0 ${to - from > 180 ? 1 : 0} 1 ${point(to, 78)}"/>
    ${lines}${labels}<text class="g-caption" x="100" y="150">${caption}</text>
    <g class="g-needle"><path d="M100 28l4 66h-8z"/><path d="M96 106h8l2 24a6 6 0 0 1-12 0z"/></g>
    <circle class="g-hub" cx="100" cy="100" r="9"/><path class="g-shine" d="M38 60A74 74 0 0 1 96 27"/>`, `gauge ${className}`);
  const needle = el.querySelector('.g-needle');
  const turn = (deg) => { needle.style.transform = `rotate(${deg}deg)`; };
  turn(from);
  return { el, turn };
}
