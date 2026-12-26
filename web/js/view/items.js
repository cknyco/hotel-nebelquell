/** Draws pick-ups lying in the room, things that stand there, and the weapon in Jhon's hand. All models are ranges of one file
 *  (src/items3d.py). */
import { ALL_TILES, CONTACTS_PER_BODY, MAX_LIGHTS } from './glsl.js';
import { multiply, placement } from './math.js';
import { WEAPONS } from '../sim/types.js';

/** Where the shot leaves each weapon, in the space of its grip: muzzle along x, up along z. */
export const MUZZLES = { pistol: [0.16, 0, 0.042], shotgun: [0.75, 0, 0.03], flare_gun: [0.176, 0, 0.038] };

const LIT_BY_ALL = new Float32Array(MAX_LIGHTS).fill(1);
const ON_ITS_SIDE = new Float32Array([1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0.016, 1]);
const ON_A_HOOK = new Float32Array([0, 0, -1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1]);   // its length down, its face into the room

/** How a thing lies in the room: turned a little differently at every place, weapons flat on their side. hangs: yaw of its wall. */
export function lying({ type, pos: [x, y, z], hangs }) {
  if (hangs !== undefined) return multiply(placement(x, y, z, hangs), ON_A_HOOK);
  const place = placement(x, y, z, x * 7 + y * 3);
  return WEAPONS.includes(type) ? multiply(place, ON_ITS_SIDE) : place;
}

export function createItems(characters, model) {
  const bones = characters.boneTexture(model);   // the file has a single bone: the item's place
  return {
    draw(type, matrix, shadowMap, seen = LIT_BY_ALL, tiles = ALL_TILES) {
      characters.upload(model, bones, matrix);
      characters.draw({ model, bones, seen, tiles, range: model.items[type] }, shadowMap);
    },
    /** A thing that stands in the room as a body for shadows.js: it darkens the floor and throws a shadow. */
    standing({ model: type, pos, yaw }) {
      const { min, max } = model.items[type], matrix = placement(...pos, yaw), high = max[2] / 2, wide = Math.hypot(max[0], max[1]);
      const contacts = Array.from({ length: CONTACTS_PER_BODY }, (_, i) => [pos[0], pos[1], pos[2] + Math.min(high, wide), i ? 0 : Math.min(high, wide)]);
      return { type, matrix, contacts, seen: LIT_BY_ALL, center: [pos[0], pos[1], pos[2] + high], radius: Math.hypot(max[0] - min[0], max[1] - min[1], max[2]) / 2,
        drawDepth: (light) => this.drawDepth(type, matrix, light) };
    },
    drawDepth(type, matrix, light) {
      characters.upload(model, bones, matrix);
      characters.drawDepth(model, bones, light, model.items[type]);
    },
  };
}
