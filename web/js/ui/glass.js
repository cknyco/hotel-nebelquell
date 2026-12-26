/** Jhon's health: a spa drinking glass. The water sinks as he is hurt, and white lime climbs from the bottom. */
import { t } from '../i18n.js';
import { h, svg } from './dom.js';
import { healthWord } from './facts.js';

const TOP = 22;
const BOTTOM = 178;
let count = 0;                  // clip paths need an id of their own per drawing

export function createGlass() {
  const id = `glass-${count++}`;
  const scale = [25, 50, 75].map((n) => {
    const y = BOTTOM - ((BOTTOM - TOP) * n) / 100;
    return `<path class="v-scale" d="M34 ${y}h${n === 50 ? 30 : 20}"/>`;
  }).join('');
  const drawing = svg('0 0 130 200', `
    <defs><clipPath id="${id}"><path d="M26 14h68l-7 168H33z"/></clipPath></defs>
    <path class="v-back" d="M22 10h76l-8 178H30z"/>
    <g clip-path="url(#${id})"><g class="v-water"><path d="M0 0h130v200H0z"/><path class="v-top" d="M0 0h130v3H0z"/></g>
    <g class="v-lime"><path d="M0 6q9-9 18 0t18 0t18 0t18 0t18 0t18 0t18 0V200H0z"/></g></g>
    ${scale}<path class="v-line" d="M22 10h76l-8 178H30zM95 52c30-6 34 66-3 70M96 64c18-2 18 42-2 46"/><path class="v-shine" d="M36 26l5 128"/>`, 'glass');
  const water = drawing.querySelector('.v-water');
  const lime = drawing.querySelector('.v-lime');
  const word = h('span', { class: 'glass-word' });
  const el = h('div', { class: 'glass-box', role: 'img' }, drawing, word);
  return {
    el,
    set(hp, max) {
      const level = hp / max;
      const text = t(healthWord(hp, max));
      water.style.transform = `translateY(${BOTTOM - (BOTTOM - TOP) * level}px)`;
      lime.style.transform = `translateY(${186 - (1 - level) * 52}px)`;
      el.classList.toggle('low', level < 0.3);
      word.textContent = text;
      el.setAttribute('aria-label', t('Health: {word}, {level} of 100', { word: text, level: Math.round(level * 100) }));
    },
  };
}
