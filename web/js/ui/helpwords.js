/**
 * The words of the help. Every place, number and answer comes from world.json; what is said about the look of a place was
 * checked against the pictures in assets/bg.
 *
 * Names in braces: controls of prompts.js, {thing} the words of the prompt at the place, {sign} the sign of a door, the rest numbers
 * and names from the world, see helpValues().
 */
import { t } from '../i18n.js';
import { ORDER } from './bells.js';
import { turned } from './dials.js';
import { signOver } from './signs.js';

export const HEADS = {
  goal: ['Where to go', 'What to do there', 'The exact solution'],
  puzzle: ['Where the clue is', 'What it means', 'The exact solution'],
  clock: ['What the slips say', 'Whom and what that rules out', 'The exact solution'],
  case: ['The slip', 'What it concludes', 'Whom it rules out'],
};

const PAPERS = 'It is written here:';
/** For the puzzles the screen puts it before the answer, unless he already stands there. */
export const PRESS = 'When "{thing}" appears below, press {use}.';

const LOADED = 'Load your weapon before you do. It will not stay quiet.';

const unarmed = ({ taken }) => !taken.office_pistol && 'The porter\'s pistol still lies on the desk in his office. Fetch it first.';
const hasFlareGun = ({ inventory }) => inventory.some((slot) => slot?.type === 'flare_gun');

/** task -> what to do there, and exactly how. A function gets the state. */
export const TASKS = {
  phone: {
    what: ({ taken }) => ['Answer the telephone on the desk.', !taken.office_pistol && 'The porter\'s pistol lies there too. Take it along.'],
    how: ['The desk stands next to the green stove.', PRESS],
  },
  locker_key: {
    what: (state) => ['Look for the small key to the cold locker. The gallery key is in that locker.', unarmed(state)],
    how: ['Cross the kitchen, past the table, to the range opposite the dining hall door.', 'On the wall to the left of the range something shines golden: the small key.', PRESS],
  },
  locker: {
    what: (state) => ['You have the small key. Open the cold locker with it. The gallery key is inside.', unarmed(state)],
    how: ['The cold locker is the big white cupboard with two doors, near the green light.', PRESS, 'The gallery key is behind the butter.'],
  },
  barometers: {
    what: (state) => [unarmed(state), 'Set the three barometers as they stood on the last night of the year.', PAPERS],
    how: ['Set them like this and press {ok}:'],
  },
  fuse: {
    what: (state) => ['Take a ceramic fuse from the workbench.', unarmed(state) || LOADED],
    how: ['From the door to Hydrotherapy, follow the wall to the workbench under the lamp.', PRESS],
  },
  escape: {
    what: ['Do not fight Herr Glocke. Run to the door with the green light.'],
    how: ['Hold {run} to run. The door is bolted: press {use} to draw the bolt, and again to go through.', 'He never goes into the porter\'s office.'],
  },
  pump: {
    what: ['You have the fuse. Fit it into the pump panel.'],
    how: ['The panel is the grey box with two gauges, on the wall between the crusted door and the needle shower.', PRESS],
  },
  valves: {
    what: ['Mix water at exactly {target} degrees at the three valves.', PAPERS],
    how: ['Open them like this and press {ok}:'],
  },
  crust: {
    what: ['You have the warm water. Pour it over the door that is overgrown with white crust.'],
    how: ['Stand at that door and press {use}: the warm water loosens the crust.', 'Press {use} again to go through.'],
  },
  bells: {
    what: ['Drain the great pool with the four bells in the wooden frame.', PAPERS],
    how: ['Strike each bell once, in this order:'],
  },
  christoph: {
    what: ['Go to Christoph and pour the warm water over his boots.'],
    how: ['Walk up to Christoph.', PRESS, 'The warm water sets him free.'],
  },
  ring: {
    what: ['Christoph\'s wedding ring went down the drain of the great pool. Now it lies in the strainer.'],
    how: ['The strainer is the stone basin under the thick pipe.', PRESS],
  },
  desk: {
    what: ({ taken }) => ['First load your weapons, heal, and save at the radio in the porter\'s office.',
      !taken.gallery_flare_gun && 'Take the flare gun along: it is in the red box in the winter gallery, next to the door to the cable car.', 'Then start the cable car at the control desk.'],
    how: ['The green desk stands near the ticket booth with the sign FAHRKARTEN.', PRESS, 'After that the door stays shut, and you have to hold out for {power} seconds.'],
  },
  hold: {
    what: ['Hold out for {power} seconds while Christoph works at the desk. Nobody can hurt him.'],
    how: (state) => ['Do not let them drive you into a corner.', 'After {enters} seconds Herr Glocke comes in through the door with the sign {sign}. Keep away from it.',
      hasFlareGun(state) ? 'A signal flare stuns him. Soon after, Christoph throws you one, and shells as well.' : 'Soon after, Christoph throws you shells.'],
  },
  board: {
    what: ['Get into the cable car. It waits for only {waits} seconds.'],
    how: ['Go to the open door of the car.', PRESS],
  },
  lift: {
    what: ['The pump is running, and the lift runs with it. Ride up to the numbered rooms.'],
    how: ['The lift has a folding gate of brass. It is on the wall next to the counter.', 'Stand at it and press {use}.'],
  },
  call_4: {
    what: ['Answer the telephone in the corridor. It is Christoph.'],
    how: ['It hangs on the wall next to the door to the card room.', PRESS],
  },
  house_book: {
    what: ['Read the house book. All six people, six things and six rooms stand in it.'],
    how: ['It lies on the reading stand in the corner, under the lamp.', PRESS],
  },
  slip: {
    what: ['A black slip with a silver edge lies there. A guest wrote on it what he saw that night.', 'Jhon copies it into the notebook, where he can strike out the names that it rules out.'],
    how: ['{spot}', PRESS],
  },
  dance_card: {
    what: ['Read Adele Wimmer\'s dance card. It tells the first number of the safe.'],
    how: ['It lies on the dressing table with the mirror.', PRESS],
  },
  patient_card: {
    what: ['Read the director\'s card. It has the other two numbers of the safe on it.'],
    how: ['It lies on the doctor\'s desk.', PRESS],
  },
  safe: {
    what: ['Open the director\'s safe. The hare mask is in it. With a mask the doorman lets you into the ballroom.', PAPERS],
    how: ['Set the three dials like this and press {ok}:'],
  },
  tower_key: {
    what: ['Take the key from the hook. It opens the bell tower, behind the chapel.', LOADED],
    how: ['Walk past the hanging sheets to the wall at the far end. The key shines golden there.', PRESS],
  },
  accuse: {
    what: ['The clock has three brass rings: who, with what, and where. Turn each ring to the name that is left in the notebook. Then say it aloud.', 'A wrong answer costs nothing but a fright. You can try as often as you like.'],
    how: ['The big clock stands across from the double door.', PRESS],
  },
};

/** Said with every step of the case. */
export const OPTIONAL = 'Nobody has to solve this. The cable car leaves without it, too.';

/** What the papers of a puzzle mean. The answer itself comes after it. */
export const MEANING = {
  barometers: ['On the 28th all three stood at "{fair}".',
    'By the 30th the valley had dropped one mark, the house two and the summit three.',
    'On the last night the valley climbed back that one mark. The house stayed where it was. The summit could not fall any lower.',
    'The marks from low to high: {marks}.'],
  valves: ['The water comes in at {temps} degrees. Open {total} turns in all, no more and no fewer.',
    'The mix has to show {target} degrees: mostly tepid return, and only a little of the other two.'],
  safe: ['The first number is that of Adele\'s dance with the director. On her card it is number {dance}.', 'The other two stand on his card at the doctor\'s, from top to bottom: the glasses of wine, then the hours of sleep.'],
  bells: ['Each bell once. First: {first}. Last: {last}.', '{third} does not come straight after {first}.'],
};

/** Where a paper lies, apart from the room. */
export const SPOTS = {
  diary: 'on the table with the green lamp',
  diary_page: 'on the bench near the door to the reading room',
  standing_order: 'on the couch next to the valves',
  bell_rule: 'on the wall, next to the bathhouse door',
  dance_card: 'on the dressing table with the mirror',
  patient_card: 'on the doctor\'s desk',
};

/** The answer of a puzzle as rows of two, in the order in which it is entered. */
export function answer({ kind, labels, marks, solution }) {
  if (kind === 'bells') return solution.map((bell, i) => [t(ORDER[i]), labels[bell]]);
  return solution.map((value, i) => [labels[i], kind === 'valves' ? turned(value) : marks?.[value] ?? String(value)]);
}

const listed = (names) => t('{list} and {last}', { list: names.slice(0, -1).join(', '), last: names.at(-1) });

/** The words that the prompt shows at a thing. */
const promptOf = (world, { label, type, step }) => label ?? (type ? t('Take: {item}', { item: world.items[type].name }) : step ? world.case.slip.label : '');

/** What the names in braces stand for, apart from the controls. */
export function helpValues(world, thing) {
  const { finale, puzzles: { barometers, valves, bells, safe }, rooms: { station } } = world, names = bells.solution.map((bell) => bells.labels[bell]);
  return {
    thing: promptOf(world, thing), spot: thing.step ?? '',
    sign: signOver(station, station.doors.find((door) => door.id === finale.stalkerDoor)),
    power: finale.powerSeconds, enters: finale.stalkerAt, waits: finale.boardSeconds,
    target: valves.target, total: valves.total, temps: listed(valves.temps),
    fair: barometers.marks[3], marks: barometers.marks.join(', '), first: names[0], third: names[2], last: names[3], dance: safe.solution[0],
  };
}
