/** Just enough of a page for a screen of the interface to run in Node: elements, classes, styles, focus, clicks that bubble, fading text. */

class Element {
  constructor(tag) { Object.assign(this, { tag, parent: null, childNodes: [], attributes: {}, dataset: {}, listeners: {}, className: '', hidden: false, faded: false,
    styles: { setProperty(name, value) { this[name] = value; } } }); }

  get children() { return this.childNodes.filter((node) => node instanceof Element); }
  get firstChild() { return this.childNodes[0]; }
  get lastChild() { return this.childNodes.at(-1); }
  get content() { return this; }
  /** Like in a page: an object to read and change, and a text when it is set as a whole. */
  get style() { return this.styles; }
  set style(text) { this.setAttribute('style', text); }
  set innerHTML(markup) { this.replaceChildren(Object.assign(new Element('svg'), { markup })); }
  get textContent() { return this.childNodes.map((node) => node.textContent ?? node).join(''); }
  set textContent(text) { this.replaceChildren(text); }
  get classList() {
    const names = new Set(this.className.split(' ').filter(Boolean)), keep = () => { this.className = [...names].join(' '); };
    return { add: (name) => { names.add(name); keep(); }, contains: (name) => names.has(name), toggle: (name, on) => { names[on ? 'add' : 'delete'](name); keep(); } };
  }

  append(...nodes) { for (const node of nodes) { if (node instanceof Element) node.parent = this; this.childNodes.push(node); } }
  after(...nodes) { const { parent } = this; for (const node of nodes) { node.parent = parent; parent.childNodes.splice(parent.childNodes.indexOf(this) + 1, 0, node); } }
  replaceChildren(...nodes) { this.childNodes = []; this.append(...nodes); }
  remove() { this.parent.childNodes = this.parent.childNodes.filter((node) => node !== this); }
  setAttribute(name, value) { this.attributes[name] = value; if (name.startsWith('data-')) this.dataset[name.slice(5)] = value; }
  addEventListener(type, listener) { this.listeners[type] = listener; }
  all(test) { return this.children.flatMap((child) => [...(test(child) ? [child] : []), ...child.all(test)]); }
  querySelectorAll(tag) { return this.all((el) => el.tag === tag); }
  /** By one class, one tag, or [data-key="..."]. */
  querySelector(one) {
    const [, key] = /^\[data-key="(.*)"\]$/.exec(one) ?? [];
    return this.all((el) => (key ? el.dataset.key === key : one[0] === '.' ? el.classList.contains(one.slice(1)) : el.tag === one))[0] ?? null;
  }
  closest(tag) { return this.tag === tag ? this : this.parent?.closest(tag) ?? null; }
  contains(node) { return node === this || this.all((el) => el === node).length > 0; }
  focus() { document.activeElement = this; }
  click() { for (let el = this; el; el = el.parent) el.listeners.click?.({ target: this }); }
  getAnimations() { return this.all((el) => el.attributes.style?.includes('animation-delay') && !el.faded).map((el) => ({ finish: () => { el.faded = true; } })); }
}

globalThis.document ??= { documentElement: {} };
document.createElement = (tag) => new Element(tag);
