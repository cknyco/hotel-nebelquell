/**
 * How much the game draws and holds. "full" is the game as it was made on a Mac. "light" is for telephones, which have a tenth of the
 * graphics power and take a page away that holds too much. The room pictures have 720 lines, so light loses little of them: the edges of
 * the figures are a little softer, and what is cut most cannot be seen at all, because it is kept in memory for later.
 */
export const LEVELS = {
  full: {
    lines: 1080,              // of the canvas at most
    samples: 4,               // per pixel, for the edges of the figures
    sharp: true,              // room pictures larger than they are, without looking soft
    changes: [960, 540],      // size at which shadows and flicker on the room are worked out, see relight.js
    fine: true,               // up to 12 reads for a soft shadow instead of 5
    atlas: 2048,              // pixels of the picture that clothes a figure: 22 MB each, or 6
    neighbours: true,         // the rooms behind the doors lie in graphics memory too, or wait as files
    rate: null,               // samples a second of music and wind once decoded; null: as many as the loudspeaker takes
  },
  light: { lines: 720, samples: 2, sharp: false, changes: [640, 360], fine: false, atlas: 1024, neighbours: false, rate: 24000 },
};

const SMALL = 600, ENOUGH = 8;       // pixels of the shorter side of a telephone; gigabytes from which a tablet takes the full level
/** Not every browser tells its memory (Safari does not); a tablet that keeps silent gets the light level. */
export const suits = ({ coarse, side, memory = 0 }) => (coarse && (side < SMALL || memory < ENOUGH) ? 'light' : 'full');
/** Is this a telephone, whatever level it draws at? */
export const isTelephone = ({ coarse, side } = here()) => coarse && side < SMALL;
const here = () => ({ coarse: matchMedia('(pointer: coarse)').matches, side: Math.min(screen.width, screen.height), memory: navigator.deviceMemory });

/** choice: the setting, 'auto' | 'full' | 'light'. */
export const levelFor = (choice, device) => ({ ...(LEVELS[choice] ?? LEVELS[suits(device ?? here())]) });

const FRAMES = 90, SLOW = 1 / 32, LESS = 0.8, LEAST = 432;      // so many pictures that took so long on average, a hitch now and then does no harm: fewer lines, down to this
/** Watches how fast the pictures follow each other, and calls onSlow(lines) when the telephone cannot keep up. */
export function createPace(onSlow) {
  let sum = 0, count = 0;
  return (dt, { lines }) => {
    if (dt <= 0) return;                                          // paused
    sum += dt;
    if (++count < FRAMES) return;
    if (sum / count > SLOW && lines > LEAST) onSlow(Math.max(LEAST, Math.round(lines * LESS)));
    sum = count = 0;
  };
}
