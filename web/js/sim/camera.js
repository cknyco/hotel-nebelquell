/** Fixed cameras: the current one stays while Jhon is in its zone, then the first whose zone holds him takes over. */
import { emit } from './bus.js';
import { inside } from './geometry.js';

export function cameraFor(room, pos, current) {
  const holding = room.cameras.filter(camera => inside(pos, camera.zone)).map(camera => camera.id);
  return holding.includes(current) ? current : holding[0] ?? current;
}

export function updateCamera(g) {
  const { world, state } = g, camera = cameraFor(world.rooms[state.room], state.player.pos, state.camera);
  if (camera === state.camera) return;
  state.camera = camera;
  emit(g, 'camera', { camera });
}
