/**
 * The one line of text over the game while fingers play. Whoever comes first in this order speaks, and nothing is stacked:
 *   breaking free, something within reach, a message or a line that somebody says, a goal, a sound.
 * What is within reach has the line to itself when it is new; after that a message may speak, because the hand is lit all the same and the message is
 * mostly the answer to it. Texts that are longer than a line come one line after the other. No DOM.
 */

const NEW = 1.6;                                   // seconds that something new within reach comes before everything but breaking free
const START = 0.7, LETTER = 1 / 19, LEAST = 1.5;   // seconds to read a line
const GOAL = 7, SOUND = 2.4;                       // a goal shows as long as on the computer
const CRUMB = 14;                                  // letters: no line of a sentence is shorter if it can be helped
const FINDS = 3;                                   // so many things picked up wait for their turn at the most

const reading = (text) => Math.max(LEAST, START + text.length * LETTER);

/** Joins parts as long as the line holds them. */
function pack(parts, fits) {
  const lines = [];
  for (const part of parts) {
    const longer = lines.length ? `${lines.at(-1)} ${part}` : part;
    if (lines.length && fits(longer)) lines[lines.length - 1] = longer; else lines.push(part);
  }
  return lines;
}
/** Words of a sentence that is too long for one line, in lines of about the same length. */
function wrap(text, fits) {
  const words = text.split(' ');
  for (let count = 2; count <= words.length; count++) {
    const lines = pack(words, (line) => line.length <= text.length / count + 6 && fits(line));
    if (lines.length <= count) return lines;
  }
  return pack(words, fits);
}
/** A text in lines: whole sentences where they fit, otherwise the parts of a sentence if none is a crumb, otherwise words. */
export function cut(text, fits) {
  const split = (whole, marks) => whole.split(marks).filter(Boolean);
  function smaller(sentence) {
    const parts = pack(split(sentence, /(?<=[,;:]) +/), fits);
    return parts.every((part) => fits(part) && part.length >= CRUMB) ? parts : wrap(sentence, fits);
  }
  return fits(text) ? [text] : pack(split(text, /(?<=[.!?\u2026][\u201d"']?) +/).flatMap((sentence) => (fits(sentence) ? [sentence] : smaller(sentence))), fits);
}

/** fits(text, who): whether it is not too wide for the line. */
export function createLine({ fits }) {
  let talk = [], goal = [], sound = null;          // lines that are still to come: {kind, text, who, left}; those of a goal and of a message count only while they are read
  let reach = '', since = 0, answered = false;     // what is within reach, for how long, and whether something was said about it

  const lines = (kind, text, seconds = null, who = '') => {
    const parts = cut(text, (part) => fits(part, who)), all = parts.reduce((sum, part) => sum + part.length, 0);
    return parts.map((part) => ({ kind, text: part, who, left: seconds === null ? reading(part) : seconds * part.length / all }));
  };
  const say = (next) => { talk = [...next, ...talk.filter(({ kind }) => kind === 'find')]; answered = true; };
  function speak(from, dt) {
    from[0].left -= dt;
    const { kind, text, who } = from[0];
    if (from[0].left <= 0) from.shift();
    return { kind, text, who };
  }

  return {
    message(text) { if (text) say(lines('message', text)); },
    subtitle({ text, seconds }, who = '') { say(lines('subtitle', text, seconds, who)); },
    find(text) { talk = [...talk, ...lines('find', text)].slice(-FINDS); answered = true; },
    goal(text) { goal = lines('goal', text, GOAL); },
    sound(text) { sound = { text, left: SOUND }; },
    clear() { talk = []; goal = []; sound = null; },
    /** Once per frame. held, prompt: texts or ''; in a fight a goal waits. Returns {kind, text, who} or null. */
    tick(dt, { held = '', prompt = '', fight = false }) {
      since = prompt === reach ? since + dt : 0;
      if (prompt !== reach) [reach, answered] = [prompt, false];
      if (sound && (sound.left -= dt) <= 0) sound = null;
      const first = held ? { kind: 'held', text: held, who: '' } : prompt && since < NEW && !answered ? { kind: 'prompt', text: prompt, who: '' } : null;
      if (first) {
        if (talk[0]?.kind === 'subtitle') speak(talk, dt);        // the next line of the conversation comes by itself, whether this one was read or not
        return first;
      }
      if (talk.length) return speak(talk, dt);
      if (prompt) return { kind: 'prompt', text: prompt, who: '' };
      if (goal.length && !fight) return speak(goal, dt);
      return sound && fits(sound.text, '') ? { kind: 'sound', text: sound.text, who: '' } : null;
    },
  };
}
