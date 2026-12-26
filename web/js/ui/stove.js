/** The green stove in the porter's office: the herb tin on the left, the cup on the stove, the cook's teas on a card.
 *  Which herbs are in the cup is known only here; the rules hear of it when the water is poured. */
import { HERBS, TEAS, herbCount, isKnown, teaFor } from '../sim/brewing.js';
import { inline, t } from '../i18n.js';
import { h, redraw, sign, svg } from './dom.js';
import { itemIcon } from './icons.js';

const WELCOME = 'Warm and dry. The first friendly thing in this house.';
const REFUSED = {
  mixture: 'That makes no tea. It takes two or three different herbs.',
  herbs: 'There is none of that left in the tin.',
  pockets: 'All eight hooks are taken. Something has to go into the trunk first.',
};
/** What the water looks like with these herbs in it. */
const COLOURS = { mender_tea: '#d9822b', steady_tea: '#b3b352', breath_tea: '#6f7a35', holy_tea: '#a8321f', arnica: '#d9b25a', sage: '#a9b98a', pine_honey: '#a8642a' };
const WATER = '#b8cbc4';

const LASTING = {
  steady: { does: 'half the loss over distance, twice the reach high and low, twice the critical hits', starts: 'Your hands are steady.', ends: 'Your hands are your own again.' },
  breath: { does: 'you run faster and pull free of a grip in half the presses', starts: 'Your breath goes all the way down.', ends: 'Your breath is short again.' },
};
/** What he notices when effects start or end. */
export const effectText = (effects, moment) => effects.map((effect) => t(LASTING[effect][moment])).join(' ');

/** What a cup does, in one or two plain sentences. */
export function teaFacts(world, tea) {
  const { heal, effects } = TEAS[tea];
  const [effect, seconds] = Object.entries(effects)[0] ?? [];
  const lasting = Object.keys(effects).length > 1 ? 'a steady hand and long breath together' : LASTING[effect]?.does;
  return [heal > 0 && (heal >= world.player.hp ? t('Gives back all health.') : t('Gives back {heal} health.', { heal })),
    seconds && t('For {seconds} seconds: {lasting}.', { seconds, lasting: t(lasting) })].filter(Boolean).join(' ');
}

/** One line for the pockets: what is in the tin. Empty if nothing is. */
export function tinText(world, state) {
  const herbs = HERBS.filter((herb) => herbCount(state, herb)).map((herb) => `${world.items[herb].name}\u00a0\u00d7${herbCount(state, herb)}`);
  return herbs.length ? t('In the herb tin: {herbs}', { herbs: herbs.join(', ') }) : '';
}

/** Our stove from the front: two courses of green tiles, a shelf with kettle and cup, embers behind an iron door. */
function drawing() {
  const tile = (x, y) => `<path class="st-tile" d="M${x} ${y}h76v66h-76z"/><path class="st-raised" d="M${x + 15} ${y + 14}h46v38h-46z"/>`
    + `<path class="st-shine" d="M${x + 19} ${y + 48}v-30h30"/>`;
  const course = (x0, y, count) => Array.from({ length: count }, (_, i) => tile(x0 + i * 80, y)).join('');
  const embers = [0, 1, 2, 3].map((i) => `<path class="st-ember" style="animation-delay:${-i * 0.7}s" d="M166 ${298 + i * 13}h68v7h-68z"/>`).join('');
  return svg('0 0 400 370', `
    <path class="st-grout" d="M36 0h328v190H36zM0 208h400v162H0z"/>${course(42, -18, 4)}${course(42, 52, 4)}${course(42, 122, 4)}${course(2, 226, 5)}${course(2, 296, 5)}
    <path class="st-shelf" d="M-4 190h408v28H-4z"/><path class="st-shine" d="M8 197h300"/>
    <path class="st-iron" d="M142 252h116v106H142z"/><path class="st-iron st-frame" d="M152 262h96v86h-96z"/><path class="st-iron" d="M160 288h80v62h-80z"/>${embers}<circle class="st-brass" cx="238" cy="275" r="6"/>
    <g class="st-kettle"><path d="M66 186c-14-34-4-62 26-68h30c30 6 40 34 26 68z"/><path d="M146 146c18 0 20-22 36-26l4 7c-14 6-14 34-36 40z"/><path class="st-lid" d="M88 118c2-10 36-10 38 0z"/><circle cx="107" cy="106" r="5"/>
      <path class="st-handle" d="M78 128C70 70 144 70 136 128"/><path class="st-gleam" d="M80 172c-6-20 0-34 10-42"/></g>
    <g class="st-steam"><path d="M262 112c-12-14 12-24 0-40s8-22 2-36"/><path d="M284 108c-10-12 12-22 2-38s8-24 0-38"/><path d="M306 112c-12-14 10-24 0-40s6-20 2-34"/></g>
    <ellipse class="st-china" cx="284" cy="186" rx="66" ry="9"/><path class="st-china" d="M238 126h92c0 34-14 58-34 58h-24c-20 0-34-24-34-58z"/>
    <path class="st-ear" d="M328 136c24-6 28 30-8 32"/><path class="st-band" d="M239 140c20 6 70 6 90 0"/>
    <ellipse class="st-china" cx="284" cy="126" rx="46" ry="9"/><ellipse class="st-drink" cx="284" cy="127" rx="41" ry="6.500"/>`, 'stove-picture');
}

export function createStove({ world, cmd, sound, close, hint }) {
  const nameOf = (type) => world.items[type].name;
  const listed = (herbs) => {
    const names = herbs.map((herb, i) => (i ? inline(nameOf(herb)) : nameOf(herb)));
    return t('{list} and {last}', { last: names.pop(), list: names.join(', ') });
  };
  let state = null;
  let drawn = '';
  let cup = [];                    // herbs in the cup, in the order they went in
  let fresh = null;                // the tea just brewed, still steaming until the next choice
  const remark = h('p', { class: 'stove-remark', role: 'status' });
  const tin = h('div', { class: 'tin', role: 'group', 'aria-label': 'Herb tin' });
  const picture = drawing();
  picture.setAttribute('preserveAspectRatio', 'xMidYMid slice');
  const drink = picture.querySelector('.st-drink');
  const floating = h('div', { class: 'cup-herbs', 'aria-hidden': 'true' });
  const result = h('div', { class: 'paper mixture', 'aria-live': 'polite' });
  const pour = sign('Pour the water', () => cmd({ cmd: 'brew', herbs: [...cup] }), { key: 'pour', hint: hint('tab') });
  const leave = sign('Close the door', () => close(), { key: 'close', hint: hint('back'), className: 'small' });
  const teas = h('div', { class: 'paper teas', role: 'group', 'aria-label': 'Teas' });
  const shelf = h('footer', { class: 'cups' });
  const el = h('section', { class: 'screen stove', 'aria-label': 'Stove' },
    h('header', { class: 'bar' }, h('h2', {}, 'The green stove'), remark, leave),
    h('div', { class: 'stove-row' }, tin, h('div', { class: 'hearth' }, h('div', { class: 'stove-front' }, picture, floating), result, pour), teas), shelf);

  function say(text) { remark.textContent = t(text); }

  /** Another choice in the cup: the last tea is gone from the stove. */
  function choose(herbs, text) {
    cup = herbs;
    fresh = null;
    say(text);
    draw();
  }

  function toggle(herb) {
    const inside = cup.includes(herb);
    if (!inside && !herbCount(state, herb)) {
      sound('ui_error');
      return say(t('No {herb} in the tin.', { herb: inline(nameOf(herb)) }));
    }
    sound('ui_move');
    choose(inside ? cup.filter((other) => other !== herb) : [...cup, herb], '');
  }

  /** A press on a tea that has a name puts its herbs into the cup, as far as the tin holds them. */
  function fill(tea) {
    const missing = TEAS[tea].needs.filter((herb) => !herbCount(state, herb));
    choose(TEAS[tea].needs.filter((herb) => herbCount(state, herb)),
      missing.length ? t('Not enough for {tea}: there is no {herbs} in the tin.', { tea: nameOf(tea),
        herbs: missing.map((herb) => inline(nameOf(herb))).reduce((herbs, last) => t('{herbs} and no {last}', { herbs, last })) }) : '');
  }

  function herbButton(herb) {
    const count = herbCount(state, herb);
    const inside = cup.includes(herb);
    return h('button', { class: `herb ${count ? '' : 'none'}`, type: 'button', 'data-key': herb, 'aria-pressed': inside, onclick: () => toggle(herb),
      'aria-label': t(inside ? '{herb}, {count} in the tin, one in the cup' : '{herb}, {count} in the tin', { herb: nameOf(herb), count }) },
    h('span', { class: 'herb-picture' }, itemIcon(herb)), h('span', { class: 'herb-name' }, nameOf(herb)),
    h('span', { class: 'herb-count' }, `\u00d7${count}`), h('span', { class: 'herb-state' }, inside ? 'In the cup' : count ? 'Add to the cup' : 'None left'));
  }

  function teaRow(tea) {
    const known = isKnown(state, tea);
    if (!known) return h('p', { class: 'tea unknown' }, h('b', {}, 'A tea without a name'), h('small', {}, 'Not brewed yet, and nobody has told you about it.'));
    return h('button', { class: 'tea', type: 'button', 'data-key': tea, 'aria-pressed': teaFor(cup) === tea, onclick: () => fill(tea) },
      h('b', {}, nameOf(tea)), h('span', { class: 'tea-needs', role: 'img', 'aria-label': listed(TEAS[tea].needs) }, TEAS[tea].needs.map((herb) => h('span', { class: herbCount(state, herb) ? '' : 'none' }, itemIcon(herb)))),
      h('small', {}, teaFacts(world, tea)));
  }

  function mixture() {
    const tea = teaFor(cup) ?? fresh;
    if (!cup.length && !fresh) return ['An empty cup', 'Choose two or three different herbs from the tin.'];
    if (!tea) return [t('{herb} and hot water', { herb: nameOf(cup[0]) }), 'One herb alone does nothing. Add another.'];
    return isKnown(state, tea) ? [nameOf(tea), teaFacts(world, tea)] : ['A tea without a name', t('{herbs}. You will know what it does once it is brewed.', { herbs: listed(cup) })];
  }

  function draw() {
    const cups = Object.keys(TEAS).map((tea) => [tea, state.inventory.filter((slot) => slot?.type === tea).length]).filter(([, count]) => count);
    const free = state.inventory.filter((slot) => slot === null).length;
    const [title, text] = mixture();
    for (const [button, action] of [[pour, 'tab'], [leave, 'back']]) button.querySelector('.sign-hint').textContent = t(hint(action));
    redraw(tin, HERBS.map(herbButton));
    drink.style.fill = COLOURS[teaFor(cup) ?? cup[0] ?? fresh] ?? WATER;
    picture.classList.toggle('poured', Boolean(fresh));
    floating.replaceChildren(...cup.map(itemIcon));
    result.replaceChildren(h('h3', {}, title), h('p', {}, text));
    redraw(teas, h('h3', {}, 'Teas of the house'), Object.keys(TEAS).map(teaRow));
    shelf.replaceChildren(h('h3', {}, 'Cups in the pockets'), ...cups.map(([tea, count]) => h('span', { class: 'cup' }, itemIcon(tea), count > 1 ? `${nameOf(tea)} \u00d7${count}` : nameOf(tea))),
      h('span', { class: 'cups-free' }, cups.length ? '' : t('None yet.'), ' ', free === 1 ? 'One hook is free.' : free ? t('{count} hooks are free.', { count: free }) : 'No hook is free.'));
  }

  function sync(now) {
    const seen = JSON.stringify([now.tea, now.inventory, now.notes.length, hint('tab'), hint('back')]);
    state = now;
    if (seen === drawn) return;
    drawn = seen;
    cup = cup.filter((herb) => herbCount(state, herb));
    draw();
  }

  return {
    el,
    back: close,
    /** Pours from anywhere, so that a controller need not travel to the sign after every herb. */
    on(action) {
      if (action !== 'tab') return false;
      pour.click();
      return true;
    },
    say,
    sync,
    open(now) {
      cup = [];
      fresh = null;
      drawn = '';
      say(WELCOME);
      sync(now);
      tin.firstChild.focus();
    },
    /** For the events brew and brew_failed; the next sync draws. */
    brewed({ tea, slot }) {
      cup = [];
      fresh = tea;
      say(t('{tea}, hot. It goes on hook {hook}.', { tea: nameOf(tea), hook: slot + 1 }));
    },
    failed({ reason }) { say(REFUSED[reason]); },
  };
}
