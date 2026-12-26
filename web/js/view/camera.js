/** Turns a camera of world.json into matrices. Same projection as the Blender camera that rendered the picture. */
import { cross, dot, invert, lookAt, multiply, normalize, perspective, sub, transform } from './math.js';

export const ASPECT = 16 / 9;

export function makeCamera({ id, pos, target, fov, near, far, grade = 0 }) {
  const view = lookAt(pos, target);
  const proj = perspective(fov * Math.PI / 180, ASPECT, near, far);
  const viewProj = multiply(proj, view);
  const forward = normalize(sub(target, pos));
  return { id, pos, near, far, grade, forward, right: normalize(cross(forward, [0, 0, 1])), viewProj, inverse: invert(viewProj) };
}

/** World point to picture coordinates 0..1 (x right, y down) and depth along the view axis. */
export function project(camera, p) {
  const [x, y, , w] = transform(camera.viewProj, p);
  return { x: 0.5 + 0.5 * x / w, y: 0.5 - 0.5 * y / w, depth: w };
}

/** -1 left .. 1 right, as heard from the camera. */
export function pan(camera, p) {
  return dot(normalize(sub(p, camera.pos)), camera.right);
}
