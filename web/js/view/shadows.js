/** Shadow maps of the live bodies: each body gets one tile per light for its strongest lights (block Shadows). */
import { BLOCKS, CONTACTS_PER_BODY, MAX_CONTACTS, MAX_TILES } from './glsl.js';
import { lookAt, multiply, perspective, smoothstep, transform } from './math.js';

const TILE = 256, GRID = 4, LIGHTS_PER_BODY = 3;
const INFO = MAX_TILES * 16, RECT = INFO + MAX_TILES * 4, CONTACT = RECT + MAX_TILES * 4, COUNTS = CONTACT + MAX_CONTACTS * 4;

/** The strongest lights on a body. Strength fades to 0 where a weaker light takes over, so shadows never jump,
 *  and also when the light comes so near that it would stand inside the body. */
function strongest(body, lights) {
  const found = lights.map((light, index) => {
    const d2 = light.pos.reduce((s, v, k) => s + (v - body.center[k]) ** 2, 0);
    const brightness = (light.color[0] + light.color[1] + light.color[2]) * light.level * body.seen[index] / d2;
    return { body, light, index, brightness, distance: Math.sqrt(d2) };
  }).sort((a, b) => b.brightness - a.brightness);
  const next = found[LIGHTS_PER_BODY]?.brightness ?? 0;
  return found.slice(0, LIGHTS_PER_BODY)
    .map((f) => ({ ...f, strength: (1 - next / f.brightness) * smoothstep(0.4, 0.8, f.distance / body.radius) })).filter((f) => f.strength > 0);
}

/** True if the shadow in this tile can fall on the body: it stands in the beam and not between light and caster. */
function reaches(body, { body: caster, half, distance, matrix }) {
  if (body === caster) return true;
  const [x, y, , depth] = transform(matrix, body.center), room = depth + body.radius / Math.sin(half);
  return depth > distance - body.radius && Math.abs(x) < room && Math.abs(y) < room;
}

export function createShadows(gl) {
  const size = TILE * GRID, texture = gl.createTexture(), target = gl.createFramebuffer(), buffer = gl.createBuffer();
  const data = new Float32Array(COUNTS + 4);
  gl.bindTexture(gl.TEXTURE_2D, texture);
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, size, size);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE);
  gl.bindFramebuffer(gl.FRAMEBUFFER, target);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, texture, 0);
  gl.bindBufferBase(gl.UNIFORM_BUFFER, BLOCKS.Shadows, buffer);
  gl.bufferData(gl.UNIFORM_BUFFER, data.byteLength, gl.DYNAMIC_DRAW);

  return {
    texture,
    /** bodies: [{center, radius, seen, contacts:[[x,y,z,r]], drawDepth(matrix)}]; each gets `tiles`, the bits of the
     *  shadow maps that can touch it. */
    render(bodies, lights) {
      const tiles = bodies.flatMap((b) => strongest(b, lights)).sort((a, b) => b.strength * b.brightness - a.strength * a.brightness).slice(0, MAX_TILES);
      gl.bindFramebuffer(gl.FRAMEBUFFER, target);
      gl.viewport(0, 0, size, size);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      tiles.forEach((tile, t) => {
        const { body, light, index, distance, strength } = tile, half = tile.half = Math.asin(Math.min(body.radius / distance, 0.94));
        const matrix = tile.matrix = multiply(perspective(2 * half, 1, Math.max(distance - body.radius, 0.05), distance + body.radius + 6), lookAt(light.pos, body.center));
        const x = t % GRID, y = Math.floor(t / GRID);
        gl.viewport(x * TILE, y * TILE, TILE, TILE);
        body.drawDepth(matrix);
        data.set(matrix, t * 16);
        data.set([index, strength, light.radius, distance], INFO + t * 4);
        data.set([x / GRID, y / GRID, 1 / GRID, 1 / Math.tan(half)], RECT + t * 4);
      });
      for (const b of bodies) b.tiles = tiles.reduce((bits, tile, t) => (reaches(b, tile) ? bits | 1 << t : bits), 0);
      const near = bodies.slice(0, MAX_CONTACTS / CONTACTS_PER_BODY);
      near.flatMap((b) => b.contacts).forEach((c, i) => data.set(c, CONTACT + i * 4));
      data.set([tiles.length, near.length, 0, 0], COUNTS);
      gl.bindBuffer(gl.UNIFORM_BUFFER, buffer);
      gl.bufferSubData(gl.UNIFORM_BUFFER, 0, data);
    },
  };
}
