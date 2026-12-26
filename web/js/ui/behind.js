/** Is Jhon behind this part of the display? The cameras stand still, so he can walk under anything that lies over the picture. */
import { makeCamera, project } from '../view/camera.js';

const TALL = 1.9, HALF = 0.4;   // metres

export function createBehind(world) {
  const picture = document.getElementById('game');
  let camera = null, seen = '';
  return (el, { room, camera: id, player: { pos: [x, y] } }) => {
    if (seen !== `${room}/${id}`) camera = makeCamera(world.rooms[room].cameras.find((c) => c.id === id));
    seen = `${room}/${id}`;
    const [rx, ry] = camera.right;
    const feet = project(camera, [x, y, 0]), head = project(camera, [x, y, TALL]), side = project(camera, [x + rx * HALF, y + ry * HALF, 0]);
    if (feet.depth <= 0 || head.depth <= 0) return false;
    const area = picture.getBoundingClientRect(), box = el.getBoundingClientRect(), half = side.x - feet.x;
    const across = (v) => area.x + v * area.width, down = (v) => area.y + v * area.height;
    return across(Math.min(feet.x, head.x) - half) < box.right && across(Math.max(feet.x, head.x) + half) > box.left
      && down(head.y) < box.bottom && down(feet.y) > box.top;
  };
}
