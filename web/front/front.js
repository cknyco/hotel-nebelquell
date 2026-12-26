/**
 * The page before the game: three languages, and Play. While it is read, the game's code and texts arrive (half a megabyte); figures, pictures and
 * sounds only when somebody wants to play. The press on Play also is what browsers ask for before they let a page make sound.
 */
const root = document.documentElement, front = document.getElementById('front'), play = front.querySelector('.front-play'), styles = document.getElementById('game-styles');
const SETTINGS = 'nebelquell.settings', LANGUAGES = ['en', 'es', 'de'];      // as in js/save.js and js/i18n.js

function settings() {
  try { return JSON.parse(localStorage.getItem(SETTINGS)) ?? {}; } catch { return {}; }
}
root.lang = settings().language ?? LANGUAGES.find((id) => navigator.language.toLowerCase().startsWith(id)) ?? 'en';
for (const button of front.querySelectorAll('[data-speak]')) button.addEventListener('click', () => {
  root.lang = button.dataset.speak;
  try { localStorage.setItem(SETTINGS, JSON.stringify({ ...settings(), language: root.lang })); } catch { /* then the game starts in the language of the browser */ }
});

const styled = new Promise((resolve) => { if (styles.sheet) resolve(); else for (const type of ['load', 'error']) styles.addEventListener(type, resolve); });
for (const file of ['world.json', ...LANGUAGES.slice(1).flatMap((id) => [`ui.${id}.json`, `world.${id}.json`])]) fetch(`data/${file}`).catch(() => {});

async function start() {
  play.setAttribute('aria-busy', 'true');
  await styled;
  styles.media = 'all';
  const view = document.querySelector('meta[name="viewport"]');
  view.content = view.dataset.game;
  for (const one of [front, document.getElementById('front-styles')]) one.remove();
  await import('../js/main.js');
}
if ('pressed' in play.dataset) start();                 // somebody was faster than this file
else play.addEventListener('click', start, { once: true });
play.focus({ preventScroll: true });
