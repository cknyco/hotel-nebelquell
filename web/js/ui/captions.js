/** Sounds in writing. Only what a listener would act on, plus the bells, which one puzzle and the stalker depend on. */

import { t } from '../i18n.js';

const distance = (gain) => (gain < 0.34 ? 1 : gain < 0.67 ? 2 : 3);

const BELL = { 1: 'A bell tolls, far off', 2: 'A bell tolls, coming nearer', 3: 'A bell tolls, very close' };
const STEP = { 1: 'Heavy steps, far off', 2: 'Heavy steps, coming nearer', 3: 'Heavy steps, very close' };

const TEXT = {
  glocke_swing: 'A chain whips through the air', glocke_stunned: 'His bell sinks to a long hum', glocke_recover: 'His bell starts again',
  glocke_door: 'A door is forced open', steeped_moan: 'Someone moans', steeped_alert: 'Someone draws a wet breath',
  steeped_lunge: 'Wet feet, fast', steeped_rise: 'Crust cracks and falls', phone_ring: 'A telephone rings', dry_fire: 'Click. Empty',
  door_locked: 'The door is locked', car_power: 'The motor winds up', car_ready: 'Two strokes of the departure bell',
  lift_ride: 'Water rushes, and the lift comes', doorman_bow: 'Clockwork whirs', safe_open: 'Heavy bolts slide back', pipes_who: 'The pipes whisper: who?',
  clock_wrong: 'The Midnight Clock strikes once', clock_right: 'The Midnight Clock strikes twelve', all_rest: 'Far and near, they lie down',
  mask_alert: 'A gasp behind a mask', mask_lunge: 'Dancing shoes, fast', glocke_takes: 'A chain closes round something', glocke_hum: 'Somebody hums, in tune',
  bell_down: 'A bronze bell is set down', lights_on: 'Every lamp goes on, and the music jumps',
  pump_start: 'The pump shudders and starts', pool_drain: 'Water runs away below', door_crust: 'Crust hisses and lets go',
  bell_lark: 'The Lark: high and thin', bell_blackbird: 'The Blackbird: clear and bright', bell_stag: 'The Stag: round and warm',
  bell_ox: 'The Ox: deep, felt in the floor', puzzle_wrong: 'A dull knock', puzzle_solved: 'Something gives way',
};

/** {text, near 1..3, group} or null. Captions of one group replace each other. */
export function captionFor(name, gain = 1) {
  const near = distance(gain);
  if (name === 'glocke_toll') return { text: t(BELL[near]), near, group: 'glocke' };
  if (name === 'glocke_step') return { text: t(STEP[near]), near, group: 'step' };
  return TEXT[name] ? { text: t(TEXT[name]), near, group: name } : null;
}
