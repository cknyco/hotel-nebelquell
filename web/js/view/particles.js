/** Draws camera-facing sprites in one instanced call: puffs, chips, glows, glints and flakes. */
import { BLOCKS, DEPTH, FRAME, VIEW_TRANSFORM } from './glsl.js';
import { bindTexture, createProgram } from './gl.js';

/** Sprite looks. GLOW and GLINT shine by themselves and add light; the others are lit by the lamps. */
export const PUFF = 0, CHIP = 1, FLAKE = 2, GLOW = 3, GLINT = 4;

const MAX = 700, FLOATS = 10;   // xyz size, rgb alpha, look angle

const VERTEX = FRAME + VIEW_TRANSFORM + `
layout(location = 0) in vec4 aPlace;
layout(location = 1) in vec4 aTint;
layout(location = 2) in vec2 aLook;
out vec2 vAt;
out vec4 vTint;
flat out vec2 vLook;
out float vDepth;
void main() {
  vAt = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2.0 - 1.0;
  vec4 p = uViewProj * vec4(aPlace.xyz, 1.0);
  float c = cos(aLook.y), s = sin(aLook.y);
  vec2 corner = mat2(c, s, -s, c) * vAt;
  float focal = length(vec3(uViewProj[0][1], uViewProj[1][1], uViewProj[2][1]));
  p.xy += corner * aPlace.w * focal * vec2(9.0 / 16.0, 1.0);
  gl_Position = p;
  vDepth = p.w;
  vLook = aLook;
  vec3 tint = aTint.rgb;
  if (aLook.x < 2.5) {
    vec3 light = uAmbient.rgb;
    for (int i = 0; i < int(uClip.w); i++) {
      vec3 l = uLightPos[i].xyz - aPlace.xyz;
      light += 0.4 * uLightColor[i].rgb * uLightColor[i].w / max(dot(l, l), 0.1);
    }
    tint = toDisplay(tint * light);
  }
  vTint = vec4(tint, aTint.a);
}
`;
const FRAGMENT = FRAME + DEPTH + `
in vec2 vAt;
in vec4 vTint;
flat in vec2 vLook;
in float vDepth;
out vec4 color;
uniform vec2 uSize;

float value(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  vec4 h = fract(sin(vec4(0.0, 1.0, 57.0, 58.0) + dot(i, vec2(1.0, 57.0))) * 43758.5453);
  return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}

void main() {
  float r = length(vAt), a = 0.0;
  int look = int(vLook.x + 0.5);
  if (look == ${PUFF}) {
    float n = 0.6 * value(vAt * 2.3 + vLook.y * 9.0) + 0.4 * value(vAt * 5.1 - vLook.y * 5.0);
    a = smoothstep(1.0, 0.15, r + 0.55 * (n - 0.35)) * 0.85;
  } else if (look == ${CHIP}) a = step(max(abs(vAt.x) + 0.4 * abs(vAt.y), abs(vAt.y)), 0.8);
  else if (look == ${FLAKE}) a = smoothstep(1.0, 0.3, r);
  else if (look == ${GLOW}) a = pow(max(1.0 - r, 0.0), 2.5);
  else a = pow(max(1.0 - r, 0.0), 2.0) * clamp(0.02 / (abs(vAt.x * vAt.y) + 0.012), 0.0, 1.0);
  vec2 uv = gl_FragCoord.xy / uSize;
  float room = sceneDepth(vec2(uv.x, 1.0 - uv.y)) - vDepth;
  if (look == ${PUFF} || look == ${GLOW}) a *= clamp(room / 0.25, 0.0, 1.0); else if (room < -0.03) discard;
  a *= vTint.a;
  color = vec4(vTint.rgb * a, look >= ${GLOW} ? 0.0 : a);
}
`;

export function createParticles(gl) {
  const { id, u } = createProgram(gl, VERTEX, FRAGMENT, BLOCKS);
  const data = new Float32Array(MAX * FLOATS), buffer = gl.createBuffer(), vao = gl.createVertexArray();
  gl.bindVertexArray(vao);
  gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
  gl.bufferData(gl.ARRAY_BUFFER, data.byteLength, gl.DYNAMIC_DRAW);
  [[4, 0], [4, 16], [2, 32]].forEach(([size, offset], i) => {
    gl.enableVertexAttribArray(i);
    gl.vertexAttribPointer(i, size, gl.FLOAT, false, FLOATS * 4, offset);
    gl.vertexAttribDivisor(i, 1);
  });
  gl.bindVertexArray(null);

  return {
    /** sprites: [{pos, size, color, alpha, look, angle}], drawn in the given order */
    draw(sprites, depth, width, height) {
      const count = Math.min(sprites.length, MAX);
      for (let i = 0; i < count; i++) {
        const { pos, size, color, alpha, look, angle } = sprites[i];
        data.set(pos, i * FLOATS);
        data[i * FLOATS + 3] = size;
        data.set(color, i * FLOATS + 4);
        data[i * FLOATS + 7] = alpha;
        data[i * FLOATS + 8] = look;
        data[i * FLOATS + 9] = angle;
      }
      if (!count) return;
      gl.useProgram(id);
      gl.uniform2f(u.uSize, width, height);
      bindTexture(gl, u.uDepth, 1, depth);
      gl.bindVertexArray(vao);
      gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, data, 0, count * FLOATS);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, count);
      gl.depthMask(true);
      gl.disable(gl.BLEND);
      gl.bindVertexArray(null);
    },
  };
}
