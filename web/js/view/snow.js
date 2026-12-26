/** Snow falling outside the windows, seen through the glass: three layers of flakes behind each pane. */
import { BLOCKS, FRAME } from './glsl.js';
import { createProgram } from './gl.js';

const INSET = -0.17;   // just in front of the glass, which sits back in the wall
const PANES = new Set(['tall_window', 'arched_window', 'broken_window', 'small_window', 'round_window', 'belfry_arch']);

const VERTEX = FRAME + `
uniform vec4 uPlace;    // bottom centre xyz, yaw
uniform vec2 uExtent;   // width, height
out vec3 vWorld;
out vec2 vPane;
void main() {
  vPane = vec2(gl_VertexID & 1, gl_VertexID >> 1);
  vec2 inward = vec2(cos(uPlace.w), sin(uPlace.w)), along = vec2(-inward.y, inward.x);
  vWorld = uPlace.xyz + vec3(inward * ${INSET} + along * (vPane.x - 0.5) * uExtent.x, vPane.y * uExtent.y);
  gl_Position = uViewProj * vec4(vWorld, 1.0);
}
`;
const FRAGMENT = FRAME + `
uniform vec4 uPlace;
in vec3 vWorld;
in vec2 vPane;
out vec4 color;

vec3 random(vec2 c) { return fract(sin(vec3(dot(c, vec2(127.1, 311.7)), dot(c, vec2(269.5, 183.3)), dot(c, vec2(419.2, 371.9)))) * 43758.5453); }

void main() {
  vec2 inward = vec2(cos(uPlace.w), sin(uPlace.w)), along = vec2(-inward.y, inward.x);
  vec3 ray = normalize(vWorld - uEye.xyz);
  float out_ = max(-dot(ray.xy, inward), 0.05), flakes = 0.0;
  for (int k = 0; k < 3; k++) {
    float away = 0.35 + float(k) * 0.8, cell = 0.2 + float(k) * 0.08;
    vec3 p = vWorld + ray * away / out_;
    vec2 at = vec2(dot(p.xy, along) + uEye.w * (0.25 + 0.1 * float(k)) + 0.08 * sin(uEye.w * 0.8 + p.z * 2.0), p.z + uEye.w * (0.75 - 0.12 * float(k))) / cell;
    vec2 c = floor(at);
    vec3 r = random(c + float(k) * 17.0);
    float d = length(at - c - 0.2 - 0.6 * r.xy) * cell;
    flakes += smoothstep(0.013, 0.004, d) * step(0.35, r.z) * (0.9 - 0.2 * float(k));
  }
  vec2 rim = smoothstep(vec2(0.0), vec2(0.05), vPane) * smoothstep(vec2(1.0), vec2(0.95), vPane);
  color = vec4(vec3(0.62, 0.72, 0.85) * flakes * rim.x * rim.y * 0.75, 0.0);
}
`;

export function createSnow(gl) {
  const { id, u } = createProgram(gl, VERTEX, FRAGMENT, BLOCKS);
  let panes = [];
  return {
    enter(room) { panes = room.decor.filter((d) => PANES.has(d.prop)); },
    draw() {
      if (!panes.length) return;
      gl.useProgram(id);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE);
      gl.depthMask(false);
      for (const { pos, yaw, size } of panes) {
        gl.uniform4f(u.uPlace, ...pos, yaw);
        gl.uniform2f(u.uExtent, size[0], size[2]);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      }
      gl.depthMask(true);
      gl.disable(gl.BLEND);
    },
  };
}
