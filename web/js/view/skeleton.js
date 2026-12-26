/** Samples animation clips, blends from one to the next and produces skinning matrices. No WebGL here. */
import { multiply, rigid } from './math.js';

const STRIDE = 7;            // translation xyz, quaternion xyzw per bone
const BLEND_SECONDS = 0.16, SLOWLY = { carried: 0.9 };   // Herr Glocke takes his time to lift somebody

/** The pose again as seen from another place in the room: a body that is lifted starts where it stood. */
function movedTo(pose, was, is) {
  const angle = Math.atan2(was[1], was[0]) - Math.atan2(is[1], is[0]), c = Math.cos(angle), s = Math.sin(angle), C = Math.cos(angle / 2), S = Math.sin(angle / 2);
  const [x, y, , i, j, k, w] = pose, dx = was[12] - is[12], dy = was[13] - is[13];
  pose[0] = c * x - s * y + is[0] * dx + is[1] * dy;
  pose[1] = s * x + c * y - is[1] * dx + is[0] * dy;
  [pose[3], pose[4], pose[5], pose[6]] = [C * i - S * j, C * j + S * i, C * k + S * w, C * w - S * k];
}

/** Mixes pose b into pose a by t. */
function mix(a, b, t, out) {
  for (let i = 0; i < a.length; i += STRIDE) {
    for (let k = 0; k < 3; k++) out[i + k] = a[i + k] + (b[i + k] - a[i + k]) * t;
    const near = a[i + 3] * b[i + 3] + a[i + 4] * b[i + 4] + a[i + 5] * b[i + 5] + a[i + 6] * b[i + 6] < 0 ? -1 : 1;
    let length = 0;
    for (let k = 3; k < 7; k++) { out[i + k] = a[i + k] * (1 - t) + b[i + k] * near * t; length += out[i + k] ** 2; }
    for (let k = 3; k < 7; k++) out[i + k] /= Math.sqrt(length);
  }
}

/** clip: {fps, frames, loop, data: Float32Array} */
function sample(clip, seconds, size, out) {
  const at = clip.loop ? (seconds * clip.fps) % clip.frames : Math.min(seconds * clip.fps, clip.frames - 1);
  const f = Math.floor(at), g = clip.loop ? (f + 1) % clip.frames : Math.min(f + 1, clip.frames - 1);
  mix(clip.data.subarray(f * size, (f + 1) * size), clip.data.subarray(g * size, (g + 1) * size), at - f, out);
}

export function createSkeleton({ bones, clips, figure: { blend: fade = BLEND_SECONDS, slowly } = {} }) {
  const size = bones.length * STRIDE, slow = { ...SLOWLY, ...slowly };
  const target = new Float32Array(size), shown = new Float32Array(size), from = new Float32Array(size);
  const local = new Float32Array(16);
  const world = bones.map(() => new Float32Array(16));
  const skin = new Float32Array(bones.length * 16);
  let name = null, last = 0, blend = 1, stood = null;

  return {
    skin,
    /** World matrix of a bone, after pose(). */
    bone: (index) => world[index],
    /** Shows clip `anim` at `seconds` for a body placed by the matrix `root`. */
    pose(anim, seconds, root, dt) {
      const clip = clips[anim];
      if (anim !== name || (!clip.loop && seconds < last - 0.05)) {
        from.set(shown);
        if (anim in SLOWLY && stood) movedTo(from, stood, root);
        blend = name === null ? 1 : 0;
        name = anim;
      }
      last = seconds;
      stood = root;
      blend = Math.min(1, blend + dt / (slow[anim] ?? fade));
      sample(clip, seconds, size, target);
      if (blend < 1) mix(from, target, blend * blend * (3 - 2 * blend), shown); else shown.set(target);
      bones.forEach((bone, i) => {
        rigid(shown, i * STRIDE, local);
        multiply(bone.parent < 0 ? root : world[bone.parent], local, world[i]);
        multiply(world[i], bone.inverseBind, skin, i * 16);
      });
    },
  };
}
