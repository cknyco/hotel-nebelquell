/** Their song on the radio of room 22: the log of that radio (data.song) sends the command `radio`, which turns it on or off. It is off at first, and off
 *  again when he leaves the room. What is heard is the affair of the interface. */
import { emit, roomOf } from './bus.js';

const hasSong = g => roomOf(g).interact.some(({ data }) => data.song);

export function turnRadio(g, on) {
  if (!hasSong(g) || Boolean(g.state.radio) === on) return;
  g.state.radio = on;
  emit(g, 'radio', { on });
}
