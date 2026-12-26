/** Uploads what every program needs per frame: camera, clock and lights (block Frame). */
import { BLOCKS, MAX_LIGHTS } from './glsl.js';

const LIGHT_POS = 48, LIGHT_COLOR = LIGHT_POS + MAX_LIGHTS * 4;

export function createFrame(gl) {
  const data = new Float32Array(LIGHT_COLOR + MAX_LIGHTS * 4);
  const buffer = gl.createBuffer();
  gl.bindBufferBase(gl.UNIFORM_BUFFER, BLOCKS.Frame, buffer);
  gl.bufferData(gl.UNIFORM_BUFFER, data.byteLength, gl.DYNAMIC_DRAW);

  return {
    /** lights: result of lighting.update(); haze and exposure: how the room was rendered */
    upload(camera, time, lights, { haze, exposure }) {
      data.set(camera.viewProj, 0);
      data.set(camera.inverse, 16);
      data.set([...camera.pos, time, camera.near, camera.far, lights.lamps, lights.list.length], 32);
      data.set([...lights.ambient, haze, ...lights.steady, 2 ** exposure], 40);
      lights.list.forEach((l, i) => {
        data.set([...l.pos, l.radius], LIGHT_POS + i * 4);
        data.set([...l.color, l.level], LIGHT_COLOR + i * 4);
      });
      gl.bindBuffer(gl.UNIFORM_BUFFER, buffer);
      gl.bufferSubData(gl.UNIFORM_BUFFER, 0, data);
    },
  };
}
