/**
 * The way home, after the credits of the ending midnight: about fifteen seconds in a night train, from the snow to the sea. We sit in the
 * compartment and look out (trainland.js); the pane shows the two of them, and Olivia stands at the sill (trainroom.js). journey.js says when
 * what happens; the sound amb_train runs beside it. At the end the evening light fills the window, and the terrace comes out of it.
 * A goes on at once, B back to the credits, the menu button to the title. In the calm picture nothing moves: five pictures melt into one another.
 */
import { h } from './dom.js';
import { css, ease, END, knock } from './journey.js';
import { drawLand, drawSign } from './trainland.js';
import { createRoom } from './trainroom.js';

const PICTURE = [1600, 1000];
const WIDEST = 2560;                                  // pixels; more would only cost
const STILLS = [1.4, 5.6, 8.6, 12.3, 17.4], STAY = 3.2, MELT = 1.3;
const AFTERGLOW = [255, 220, 166];                    // the light in which one picture ends and the next begins; also in terrace.css

export function createTrain({ sound, quiet, settings, song, next, back, skip }) {
  const canvas = h('canvas', { class: 'train-picture' }), c = canvas.getContext?.('2d'), before = h('canvas');
  const el = h('section', { class: 'screen train', 'aria-label': '' }, canvas);
  const calm = () => settings.reducedEffects || globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  let room = null, time = 0, leaving = 0, ready = 0;  // leaving: how much of the light has come after a press; ready: which room was asked for last

  /** As many pixels as the screen has there. The compartment is drawn anew for them. */
  function fit() {
    const wide = el.clientWidth, tall = el.clientHeight, dense = Math.min(devicePixelRatio, WIDEST / wide);
    const [w, high] = [Math.round(wide * dense), Math.round(tall * dense)];
    if (!w || (canvas.width === w && canvas.height === high)) return;
    Object.assign(canvas, { width: w, height: high });
    const asked = ++ready, first = !room;
    createRoom(scale()).then((made) => {
      if (asked !== ready) return;
      room = made;
      if (first) sound('amb_train');
    });
  }
  const scale = () => Math.max(canvas.width / PICTURE[0], canvas.height / PICTURE[1]);

  function paint(t, still) {
    const s = scale();
    c.globalAlpha = 1;
    c.setTransform(s, 0, 0, s, (canvas.width - PICTURE[0] * s) / 2, (canvas.height - PICTURE[1] * s) / 2);
    c.save();
    c.beginPath();
    c.rect(90, 80, 1420, 632);
    c.clip();
    c.translate(0, still ? 0 : 2.6 * knock(t));
    drawLand(c, t, still);
    drawSign(c, t);
    c.restore();
    room.draw(c, t, still);
  }
  function shade(color, alpha) {
    if (alpha <= 0) return;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.fillStyle = css(color, alpha);
    c.fillRect(0, 0, canvas.width, canvas.height);
  }

  const go = () => { if (!leaving) quiet(); leaving ||= 0.001; };
  el.addEventListener('click', go);
  return {
    el, back, skip,
    open() {
      time = leaving = 0;
      room = null;
      canvas.width = 0;
      quiet();
      song.prepare();
    },
    poll(dt) {
      fit();
      if (!room) return;
      time += dt;
      const still = calm(), length = still ? STILLS.length * STAY : END;
      if (still) {
        const at = Math.min(STILLS.length - 1, Math.floor(time / STAY)), melt = at ? ease(0, MELT, time - at * STAY) : 1;
        if (melt < 1) melted(STILLS[at - 1], STILLS[at], melt); else paint(STILLS[at], true);
      } else paint(Math.min(time, END), false);
      shade([6, 9, 14], 1 - ease(0, 1.6, time));
      if (leaving) leaving += dt * 1.8;
      shade(AFTERGLOW, Math.max(ease(length - 1.3, length - 0.05, time), ease(0, 1, leaving)));
      if (time < length && leaving < 1) return;
      quiet();
      next();
    },
    on(action) {
      if (action === 'back' || action === 'leave') return false;
      if (!['up', 'down', 'left', 'right'].includes(action)) go();      // a stick that is only touched does not end the journey
      return true;
    },
  };

  /** From one still picture into the next: the old one lies over the new one and goes. */
  function melted(from, to, alpha) {
    paint(from, true);
    Object.assign(before, { width: canvas.width, height: canvas.height }).getContext('2d').drawImage(canvas, 0, 0);
    paint(to, true);
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.globalAlpha = 1 - alpha;
    c.drawImage(before, 0, 0);
    c.globalAlpha = 1;
  }
}
