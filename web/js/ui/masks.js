/**
 * The guests of the masked ball, as flat as the figures of the introduction: evening dress under a crust of lime, and a mask on every face.
 * The six of the case wear the mask and the colour that the notebook knows them by. 0, 0 is between the feet; a guest is 300 units tall.
 */
import { disc, line, shape } from './introkit.js';

const INK = '#0c1014', BONE = '#d9d5c6', LIME = '#c9ccc0', GOLD = '#c79a4c';
const eyes = (x, y, rx, ry, turn = 0) => [-1, 1].map((m) => `<ellipse cx="${m * x}" cy="${y}" rx="${rx}" ry="${ry}" transform="rotate(${m * turn} ${m * x} ${y})" fill="${INK}"/><circle class="glint" cx="${m * x + 0.7}" cy="${y - 0.6}" r="1.1" fill="#f4e6bc"/>`).join('');

/** Masks, 0, 0 in the middle of the face, about 50 wide and 60 tall. color: that of the person. */
const MASKS = {
  raven: (color) => `${shape('#5d4f92', 'M-18-24L-34-52L-20-40L-18-62L-8-42L2-64L6-40L20-54L16-24z')}${shape(color, 'M-23-14C-23-34 23-34 23-14C24 8 14 24 6 28H-8C-18 20-24 6-23-14z')}
    ${shape(INK, 'M-10-4C0-10 12-8 16 2C20 18 14 40 2 54C2 36-6 22-12 12z')}${line('M-3 6C6 14 8 28 4 44', '#3b4149', 1.6)}${eyes(12, -9, 6, 5, -12)}`,
  swan: (color) => `${shape('#c9c5b6', 'M-20-14C-40-24-46-50-40-66C-34-50-28-44-26-46C-28-58-22-70-16-74C-16-58-12-46-8-36zM20-14C40-24 46-50 40-66C34-50 28-44 26-46C28-58 22-70 16-74C16-58 12-46 8-36z')}
    ${shape(color, 'M-22-16C-22-38 22-38 22-16C22 8 14 26 8 32H-8C-14 26-22 8-22-16z')}${shape(INK, 'M-20-12Q0-22 20-12Q14 2 6 0L0 6L-6 0Q-14 2-20-12z')}${shape('#e0803a', 'M-7 2Q0-2 7 2L9 26Q0 36-9 26z')}${eyes(11, -9, 5, 3.4, 8)}`,
  owl: (color) => `${shape('#8f6a2a', 'M-22-20L-32-52L-10-36zM22-20L32-52L10-36z')}${shape(color, 'M-26-14C-26-40 26-40 26-14C26 10 14 30 0 36C-14 30-26 10-26-14z')}
    ${disc(-11, -9, 11.5, '#f0d9a0')}${disc(11, -9, 11.5, '#f0d9a0')}${line('M-24-26L-2-14M24-26L2-14', '#6b4a1a', 3)}${shape(INK, 'M-5-4H5L0 14z')}${line('M-10 16q5 5 10 0q5 5 10 0M-5 23q5 5 10 0', '#8f6a2a', 1.8)}${eyes(11, -9, 7, 7)}`,
  cat: (color) => `${shape(color, 'M-24-18L-28-56L-6-34H6L28-56L24-18C28 6 14 28 0 32C-14 28-28 6-24-18z')}${shape('#cfe0c0', 'M-23-28L-25-46L-13-34zM23-28L25-46L13-34z')}
    ${shape('#eef0e2', 'M-13 10Q0 0 13 10Q12 26 0 28Q-12 26-13 10z')}${shape(INK, 'M-5 7H5L0 13z')}${line('M-14 14L-40 9M-14 18L-40 20M14 14L40 9M14 18L40 20M0 13v5M-5 20q5 3 5-2q0 5 5 2', '#2a332a', 1.4)}${eyes(11, -8, 7.4, 4.6, -16)}`,
  peacock: (color) => `${[-62, -42, -21, 0, 21, 42, 62].map((a) => `<g transform="rotate(${a} 0 6)">${shape('#2f7d63', 'M0-18C-9-34-9-56 0-68C9-56 9-34 0-18z')}${disc(0, -56, 5, '#d6ae62')}${disc(0, -56, 2.8, '#1e3f86')}</g>`).join('')}
    ${shape(color, 'M-20-16C-20-38 20-38 20-16C20 8 10 28 0 38C-10 28-20 8-20-16z')}${line('M-17-20Q-10-26-4-20M17-20Q10-26 4-20M-15 0Q-9 5-4 0M15 0Q9 5 4 0', '#f2efe0', 2.6)}${shape('#d6ae62', 'M-6-4Q0-10 6-4L0 20z')}${eyes(10, -10, 5.6, 4)}`,
  fox: (color) => `${shape(color, 'M-26-16L-30-58L-10-36H10L30-58L26-16C24 0 10 14 0 34C-10 14-24 0-26-16z')}${shape(INK, 'M-30-58L-28-40L-20-46zM30-58L28-40L20-46z')}
    ${shape('#f4efe2', 'M-27-10L-34 6L-20 6L-22 16L-8 14C-4 20-2 27 0 34C2 27 4 20 8 14L22 16L20 6L34 6L27-10C18-2 8 2 4 14L0 24L-4 14C-8 2-18-2-27-10z')}${disc(0, 31, 4.6, INK)}${eyes(12, -9, 7, 4, -18)}`,
  white: () => `${shape(BONE, 'M-21-16C-21-38 21-38 21-16C21 10 12 30 0 35C-12 30-21 10-21-16z')}${line('M-3-2L-5 12Q0 15 5 12L3-2M-8 21Q0 25 8 21', '#a9a493', 1.8)}${line('M8-34L4-24L10-16M-19 6L-10 10L-8 18', '#8d8a7c', 1.3)}${eyes(9.5, -8, 5.6, 3.6)}`,
  grim: () => `${shape(BONE, 'M-23-16C-23-40 23-40 23-16C23 10 13 32 0 38C-13 32-23 10-23-16z')}${shape('#8f8c7d', 'M-23-10C-21 12-12 32 0 38C13 32 23 10 23-10C18 8 10 20 6 22H-6C-10 20-18 8-23-10z', 'opacity=".55"')}${shape(INK, 'M-9 21Q0 13 9 21Q7 30 0 31Q-7 30-9 21z')}${shape(INK, 'M-3 7L-1 2L0 7zM3 7L1 2L0 7z')}
    ${line('M7-37L3-25L10-16L6-9M-23 2L-13 6L-11 16L-15 24M18-28L12-22', '#5f5c50', 1.1)}${shape(LIME, 'M-22-26C-14-36-4-38 2-37C-4-32-14-30-20-20z')}${eyes(10, -8, 7.4, 5.6, 10)}`,
  half: (color) => `${shape('#b9b6a4', 'M-19-12C-19 10-10 30 0 34C10 30 19 10 19-12z')}${line('M-6 20Q0 23 6 20', '#7d7a6a', 1.8)}${shape(color, 'M-26-22Q0-34 26-22C28-8 20 4 8 2Q0-6-8 2C-20 4-28-8-26-22z')}${line('M-26-22Q0-34 26-22', GOLD, 1.8)}${eyes(11, -11, 5.6, 4, -8)}`,
  sun: () => `${Array.from({ length: 14 }, (_, i) => `<path fill="#a87c34" d="M-5-26L0-44L5-26z" transform="rotate(${i * 25.7} 0 0)"/>`).join('')}${disc(0, 0, 27, '#c79a4c')}${line('M-3-2L-5 10Q0 13 5 10M-9 17Q0 22 9 17', '#7a5620', 2)}${eyes(10, -6, 5.4, 3.6)}`,
  moon: () => `${shape('#aeb8c4', 'M-20-20C-14-44 22-40 24-10C26 18 6 36-14 34C2 28 8 12 2 0C-2-8-12-12-20-20z')}${shape('#8792a0', 'M-20-14C-20 10-12 26-14 34C-22 26-28 4-20-14z')}${shape('#c3ccd6', 'M-21-16C-16-22 4-18 6-2C8 12 0 26-12 30C-20 18-24 0-21-16z')}${eyes(8, -5, 5, 3.4)}`,
};
export const mask = (kind, color = '#7a2f3a') => MASKS[kind](color);

const HAIR = ['#1d1713', '#3a281c', '#6b6458', '#241b18', '#4a3524'];
/** A gentleman in tails, or a lady in a gown. turn: which of the two, and which colours. */
function dress(turn, color) {
  const hair = HAIR[turn % 5], lime = shape(LIME, 'M-40-236C-30-250-16-250-10-244C-18-236-30-230-34-222zM22-250C34-250 44-242 46-230C38-236 30-238 24-242z', 'opacity=".75"');
  if (turn % 2) {
    const gown = color ?? ['#4a2634', '#1f4442', '#5a4420', '#2b3558', '#3f2a4a'][(turn >> 1) % 5];
    return `${shape(gown, 'M-20-236C-28-204-22-178-18-164C-60-112-80-44-86 0H86C80-44 60-112 18-164C22-178 28-204 20-236C8-228-8-228-20-236z')}${shape('#000', 'M6-164C30-112 40-44 42 0H86C80-44 60-112 18-164z', 'opacity=".22"')}
      ${shape('#b7b9ab', 'M-34-240C-22-252 22-252 34-240L24-222C8-230-8-230-24-222z')}${line('M-33-236C-50-200-48-168-30-140M33-236C50-200 48-168 30-140', '#d3d0c2', 9)}${shape(hair, 'M-27-300C-30-336 30-336 27-300C26-284 22-272 20-268H-20C-22-272-26-284-27-300zM-12-328a12 11 0 0 1 24 0z')}${lime}`;
  }
  return `${shape('#0f1318', 'M-30 0L-24-126H24L30 0H4L0-104L-4 0z')}${shape('#171c23', 'M-46-232C-58-186-52-140-42-112L-50-46L-18-108H18L50-46L42-112C52-140 58-186 46-232C30-248-30-248-46-232z')}
    ${shape('#d6d3c6', 'M-13-243L0-172L13-243z')}${shape(INK, 'M-12-240L0-234L12-240V-228L0-234L-12-228z')}${line('M-44-226C-58-190-58-160-50-128M44-226C58-190 58-160 50-128', '#1e252d', 12)}${disc(-49, -124, 6.5, '#d3d0c2')}${disc(49, -124, 6.5, '#d3d0c2')}
    ${shape(hair, 'M-24-296C-28-330 28-330 24-296C23-280 20-270 18-266H-18C-20-270-23-280-24-296z')}${lime}`;
}

const LADIES = ['wimmer', 'moser', 'lenz'];
/** One guest, and the mask that stays on the floor once the guest has lain down. who: an option of the case, or null for one of the others. */
export function guest({ x, y, size, turn, who = null, lean = 0 }, i) {
  const others = ['white', 'half', 'sun', 'white', 'moon', 'half', 'white', 'half'], kind = who?.mask ?? others[turn % 8];
  const worn = mask(kind, who?.color ?? ['#7a2f3a', '#1f5a54', '#3a3f7a', '#2a2530'][turn % 4]), clothes = who ? turn - turn % 2 + (LADIES.includes(who.id) ? 1 : 0) : turn;
  return `<g class="guest" data-i="${i}" ${who ? `data-who="${who.id}"` : ''} data-at="${x} ${y} ${size}"><g transform="translate(${x} ${y}) scale(${size})"><g class="mask-left" transform="translate(${(turn % 5) * 9 - 18} -8) scale(1.05 .42) rotate(${(turn * 37) % 50 - 25})">${worn}</g>
    <g class="stands">${dress(clothes, null)}<g transform="translate(0 -290) rotate(${lean})">${worn}</g></g></g></g>`;
}

/** The two of them from behind, in front of the clock: Jhon with the ears of the hare, Christoph at his side if he is there. */
export function backs(together) {
  const legs = (color, x) => `${line(`M${x - 13}-150L${x - 15}-6M${x + 13}-150L${x + 15}-6`, color, 25)}${line(`M${x - 19}-2h12M${x + 7}-2h12`, '#1d1512', 13)}`;
  const jhon = `${legs('#26303c', 0)}${line('M-40-232C-56-196-56-160-46-132M40-232C56-196 56-160 46-132', '#d99a2c', 20)}${disc(-45, -126, 8, '#c98d60')}${disc(45, -126, 8, '#c98d60')}
    ${shape('#2b2f35', 'M-44-238C-54-190-46-150-44-130H44C46-150 54-190 44-238C28-254-28-254-44-238z')}${line('M-46-206Q0-196 46-206M-47-178Q0-168 47-178M-45-150Q0-140 45-150', '#474d56', 3)}${shape('#d99a2c', 'M-20-246Q0-236 20-246L16-262H-16z')}
    ${shape('#c98d60', 'M-15-262h30v-12h-30zM-29-296c-8-2-8 14 1 14zM29-296c8-2 8 14-1 14z')}${shape('#15110f', 'M-27-276C-36-310-26-336 0-338C28-336 36-310 27-276C18-268-18-268-27-276z')}${line('M-14-322q12-8 26 0M-20-306q18-10 38-2', '#3b332f', 3)}
    ${shape('#c3b9a4', 'M-20-324C-32-356-34-388-24-398C-12-392-8-352-8-328zM20-324C32-356 34-388 24-398C12-392 8-352 8-328z')}${shape('#d98f86', 'M-19-330C-26-354-28-376-23-386C-16-378-13-350-13-330zM19-330C26-354 28-376 23-386C16-378 13-350 13-330z')}${line('M-28-298Q0-288 28-298', '#7a2f2a', 4)}`;
  const christoph = `${legs('#3a3431', 0)}${line('M-42-240C-58-202-58-166-48-138M42-240C58-202 58-166 48-138', '#1f7a7c', 21)}${disc(-47, -132, 8, '#e2b28c')}${disc(47, -132, 8, '#e2b28c')}
    ${shape('#25888a', 'M-46-246C-56-196-48-152-46-130H46C48-152 56-196 46-246C28-262-28-262-46-246z')}${line('M0-250V-134', '#1b6668', 3)}${shape('#ece8dc', 'M-20-254Q0-246 20-254L17-268H-17z')}
    ${shape('#e2b28c', 'M-16-266h32v-18h-32zM-30-306c-8-2-8 15 1 15zM30-306c8-2 8 15-1 15z')}${shape('#d6a544', 'M-27-288C-34-324-22-346 0-346S34-324 27-288C18-280-18-280-27-288z')}${line('M-32-304H-25M32-304H25', '#141414', 4)}`;
  return together ? `<g transform="translate(-58 0)">${jhon}</g><g transform="translate(58 0)">${christoph}</g>${line('M-13-128L10-130', '#d6a07a', 15)}` : jhon;
}
