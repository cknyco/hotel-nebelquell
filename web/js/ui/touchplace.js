/**
 * Where everything stands that fingers need, in CSS pixels. The picture belongs to the room: whatever fits into the black bars beside it
 * (telephones) or above and below it (tablets) stands there, on one axis with equal gaps. What does not fit lies over the picture, small and half
 * transparent; nothing stands half in and half out. No DOM, so that a test can add up what is covered.
 */

const LARGE = 32, LEAST = 26, SMALL = 22, TINY = 16;     // radius of the two for the right thumb and of the others; the least when room is short
const EDGE = 8, GAP = 10, UNDER = 28;                    // to the edge of the glass, between two signs, and for two lines of a hint under the hand
export const REACH = 8;                                  // a finger may miss a sign by so much
const TALL = 420, LIFT = 0.2;                            // on a tablet the thumbs are higher up, because the hands hold it at the sides
export const LETTERS = 15, WIDER = 18, LEADING = 1.3;    // the one line of text: size of its letters, on a tablet, and height of the line
const share = (size) => 0.06 + Math.max(0, size - 1) * 0.04 / 0.3;       // of the picture that may be covered: 6 %, with the largest letters 10 %
const WIDEST = 0.86, READABLE = 17;                      // so much of its width a line may take; and letters that it always holds, also on the smallest telephones
const KNOB = 0.4;                                        // of the stick; the rest of it is a ring that one sees through

/** The picture is 16:9 and in the middle, see base.css. */
export function pictureIn(width, height) {
  const w = Math.min(width, height * 16 / 9), h = w * 9 / 16;
  return { left: (width - w) / 2, top: (height - h) / 2, right: (width + w) / 2, bottom: (height + h) / 2, width: w, height: h };
}

/** width, height: of the window. safe: {top, right, bottom, left}, what the notch and the home bar take. size: of the text, as in the settings. */
export function placeControls(width, height, safe, size = 1) {
  const picture = pictureIn(width, height), bar = { left: picture.left - safe.left, right: width - picture.right - safe.right, top: picture.top - safe.top, bottom: height - picture.bottom - safe.bottom };
  const side = Math.min(bar.left, bar.right), fits = (room, least) => room >= 2 * least, inSides = fits(side, LEAST), rows = !inSides && fits(bar.top, TINY);
  const places = rows ? inRows(width, height, safe, picture, bar) : inColumns(width, height, safe, picture, bar, { inSides, side });
  places.signs.pet = places.signs.reload;
  return { ...places, picture, line: lineOf(places, width, height, safe, picture, bar, size) };
}

/** Telephones: pockets, floor plan, notebook and the glass from the top left, the stick below; pause at the top right, crosshair and hand below, and
 *  the small one for loading a weapon that is not empty between them, clear of the motor. The paw stands in its place while Olivia is near. */
function inColumns(width, height, safe, picture, bar, { inSides, side }) {
  const large = inSides ? Math.min(LARGE, side / 2 - 2) : LEAST, smallInSides = side >= 2 * TINY;
  const axis = (from, sign, inBar, room) => (inBar ? from - sign * room / 2 : from + sign * (large + 4));      // from: the edge of the picture; sign: towards its middle
  const left = [axis(picture.left, 1, inSides, bar.left), axis(picture.left, 1, smallInSides, bar.left)], right = [axis(picture.right, -1, inSides, bar.right), axis(picture.right, -1, smallInSides, bar.right)];
  const top = safe.top + EDGE, lift = Math.max(0, height - TALL) * LIFT, bottom = height - Math.max(safe.bottom, EDGE) - (inSides ? UNDER : 0) - lift, thumb = bottom - large;
  const room = (thumb - large - GAP - top) / 4 - GAP, small = Math.max(TINY, Math.min(SMALL, smallInSides ? side / 2 - 1 : TINY, room / 2)), slot = (x, i) => ({ x, y: top + small + i * (2 * small + GAP), r: small, over: !smallInSides });
  const big = (x, y) => ({ x, y, r: large, over: !inSides }), fire = big(right[0], thumb - 2 * large - GAP), motor = slot(right[1], 1), from = motor.y + motor.r, to = fire.y - fire.r;
  const reload = { ...motor, y: (from + to) / 2, r: Math.min(small, Math.max(TINY, (to - from) / 2 - 5)) };
  return {
    beside: !inSides,                     // hints stand beside their sign in one line, over the picture; otherwise in the bar, one word under the other
    signs: { pockets: slot(left[1], 0), plan: slot(left[1], 1), notebook: slot(left[1], 2), pause: slot(right[1], 0), use: big(right[0], thumb), fire, reload },
    glass: [slot(left[1], 2), slot(left[1], 3)], motor, rest: big(left[0], thumb), wide: inSides ? side - 2 : 0,
  };
}

/** Tablets: the small ones in the bar above, the thumbs in the bar below if it is high enough. */
function inRows(width, height, safe, picture, bar) {
  const small = Math.min(SMALL, bar.top / 2 - 1), inBar = bar.bottom >= 2 * LEAST + 2, large = inBar ? Math.min(LARGE, bar.bottom / 2 - 2) : LEAST, left = safe.left + EDGE, right = width - safe.right - EDGE;
  const slot = (i) => ({ x: left + small + i * (2 * small + GAP), y: safe.top + bar.top / 2, r: small, over: false }), last = (i) => ({ ...slot(0), x: right - small - i * (2 * small + GAP) });
  const y = inBar ? picture.bottom + bar.bottom / 2 : picture.bottom - EDGE - large - Math.max(0, height - TALL) * LIFT, big = (x, up = 0) => ({ x, y: y - up, r: large, over: !inBar }), step = 2 * large + GAP;
  const fire = inBar ? big(right - large - step) : big(right - large, step), least = Math.min(small, TINY + 4), reload = { ...fire, ...(inBar ? { x: fire.x - large - GAP - least } : { y: fire.y - large - GAP - least }), r: least };
  return {
    beside: true,
    signs: { pockets: slot(0), plan: slot(1), notebook: slot(2), pause: last(0), use: big(right - large), fire, reload },
    glass: [slot(2), slot(3)], motor: last(1), rest: big(left + large), wide: 0,
  };
}

/** The one line of text: in the bar below if there is one, otherwise at the lower edge of the picture and clear of the home bar. It is as wide as
 *  the share of the picture allows that may be covered, but on a telephone of 320 lines it needs a little more. */
function lineOf(places, width, height, safe, picture, bar, size) {
  const letters = (Math.min(width, height) > TALL * 1.4 ? WIDER : LETTERS) * size, high = letters * LEADING, below = bar.bottom >= high + 6, x = width / 2;
  const { fire, use } = places.signs, between = Math.min(...[fire, use].filter((sign) => sign.over || below).map((sign) => sign.x - sign.r), picture.right) - x - 2 * GAP;
  const left = share(size) * picture.width * picture.height - signsOver({ ...places, picture });
  const y = below ? picture.bottom + Math.min(GAP, (bar.bottom - high) / 2) + high : Math.min(picture.bottom - EDGE, height - safe.bottom - 2);
  return { x, bottom: y, width: Math.floor(Math.min(2 * between, picture.width * WIDEST, below ? Infinity : Math.max(left / high, READABLE * letters))), letters, high, over: !below };
}

/** Square pixels of the picture that lie under signs, at the most: all of them, the glass, the motor, and a thumb on the stick. Over the picture only one
 *  of the small sign for loading, the paw and the motor is seen at a time, see touchpad.js. */
export function signsOver({ signs: { reload, pet, ...signs }, glass, motor, rest, picture }) {
  const round = ({ r }) => Math.PI * r * r, ring = ({ r }) => round({ r: r * KNOB }) + 2 * Math.PI * r * 2;
  return [...Object.values(signs), glass[1], motor.r > reload.r ? motor : reload].filter(({ over }) => over).reduce((sum, sign) => sum + round(sign), 0) + ring(rest) * Number(rest.x - rest.r < picture.right);
}

/** What a finger at x, y touches: a sign of `shown`, the free place for the left thumb, or nothing. prompt: a DOMRect or null; to tap it is what `means` says. */
export function touchedAt(x, y, signs, shown, width, prompt = null, means = 'use') {
  const near = shown.map((name) => ({ name, off: Math.hypot(signs[name].x - x, signs[name].y - y) - signs[name].r })).filter(({ off }) => off < REACH);
  if (near.length) return near.reduce((a, b) => (b.off < a.off ? b : a)).name;
  const [dx, dy] = prompt ? [REACH, Math.max(REACH, (44 - prompt.height) / 2)] : [];
  if (prompt && x > prompt.left - dx && x < prompt.right + dx && y > prompt.top - dy && y < prompt.bottom + dy) return means;
  return x < width / 2 ? 'walk' : null;
}
