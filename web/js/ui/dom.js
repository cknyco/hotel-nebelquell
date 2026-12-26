/** Tiny DOM helpers: h() builds an HTML element, svg() turns our own SVG markup into an element. */

import { t } from '../i18n.js';

/** Texts and labels are given in English and come out in the language in use. */
export function h(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (key.startsWith('on')) el.addEventListener(key.slice(2), value);
    else if (key === 'class') el.className = value;
    else if (key in el && key !== 'role') el[key] = value;
    else el.setAttribute(key, key === 'aria-label' ? t(value) : value);
  }
  el.append(...children.flat(Infinity).filter((child) => child != null && child !== false).map((child) => (typeof child === 'string' ? t(child) : child)));
  return el;
}

/** Only for markup written in this folder. Text from world.json goes through h(), which never parses it. */
export function svg(viewBox, markup, className = '') {
  const holder = document.createElement('template');
  holder.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${viewBox}" class="${className}" `
    + `aria-hidden="true" focusable="false">${markup}</svg>`;
  return holder.content.firstChild;
}

/** An enamel sign that can be pressed. `key` keeps the focus on the same button when a screen is redrawn. */
export function sign(label, onclick, { key = label, hint = null, disabled = false, className = '' } = {}) {
  return h('button', { class: `sign ${className}`, type: 'button', onclick, disabled, 'data-key': key },
    h('span', { class: 'sign-label' }, label), hint !== null && h('span', { class: 'sign-hint' }, hint));
}

/** Replaces the content of `el` and puts the focus back on the element with the same data-key. */
export function redraw(el, ...children) {
  const key = el.contains(document.activeElement) ? document.activeElement.dataset.key : null;
  el.replaceChildren(...children.flat(Infinity).filter(Boolean));
  if (key) el.querySelector(`[data-key="${CSS.escape(key)}"]:not(:disabled)`)?.focus();
}
