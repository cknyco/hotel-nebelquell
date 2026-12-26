/**
 * The language of everything that can be read. English is written in the code and in world.json; Spanish and German lie beside it, each in
 * data/ui.<language>.json (English text -> translation) and data/world.<language>.json (the shape of world.json, texts only).
 *
 *   await loadTexts(world)        once at the start, before the interface is built
 *   speak('de')                   from now on; may be called at any time, also with a game running
 *   t('{count} pages', {count})   a text of the interface in the language in use
 *
 * The rules never look at a text, and a saved game holds ids only, so neither notices a switch.
 */

/** In the order of the setting. Each name is written in its own language. */
export const LANGUAGES = [['en', 'English'], ['es', 'Español'], ['de', 'Deutsch']];
const LOCALES = { en: 'en-GB', es: 'es', de: 'de' };
const TRANSLATED = LANGUAGES.map(([id]) => id).filter((id) => id !== 'en');

let now = 'en', world = {}, texts = {}, words = {};
let english = {};                 // what stood in the world before the translation was laid over it, in the shape of the translation

/** The saved language, or the one of the browser: Spanish or German of any country, otherwise English. */
export const pickLanguage = (saved, browser = navigator.language) => saved ?? TRANSLATED.find((id) => new RegExp(`^${id}\\b`, 'i').test(browser)) ?? 'en';

const fetchJson = async (path) => (await fetch(path)).json();

/** ofWorld: the object that the rules and the interface use; its texts are changed in place. */
export async function loadTexts(ofWorld = {}, read = fetchJson) {
  texts = Object.fromEntries(await Promise.all(TRANSLATED.map(async (id) => {
    const [ui, rest] = await Promise.all([read(`data/ui.${id}.json`), read(`data/world.${id}.json`)]);
    return [id, { ui, world: rest }];
  })));
  world = ofWorld;
}

/** From one translation to the other the way leads through English: each of them lies on the English texts only. */
export function speak(language) {
  document.documentElement.lang = language;
  if (language === now) return;
  now = language;
  lay(world, english);
  const { ui = {}, world: translated = {} } = texts[language] ?? {};
  words = ui;
  english = lay(world, translated);
}

/** Writes texts into their places and returns what stood there, in the same shape: laid again, it undoes the change.
 *  A list of things with ids is an object by id in `texts`. A text whose place is gone is left out. */
export function lay(target, texts) {
  const before = Array.isArray(texts) ? [] : {};
  for (const [key, text] of Object.entries(texts)) {
    const at = Array.isArray(target) && !Array.isArray(texts) ? target.findIndex(({ id }) => id === key) : key;
    if (target[at] === undefined) continue;
    if (typeof text === 'string') [before[key], target[at]] = [target[at], text];
    else before[key] = lay(target[at], text);
  }
  return before;
}

/** The English text is the key. Without a translation it is shown as it is. */
export const t = (text, values = {}) => (words[text] ?? text).replace(/\{(\w+)\}/g, (_, name) => values[name]);

export const language = () => now;
/** A name of the world in the middle of a sentence. German nouns keep their capital. */
export const inline = (name) => (now === 'de' ? name : name.toLowerCase());
/** For dates and numbers. */
export const locale = () => LOCALES[now];
