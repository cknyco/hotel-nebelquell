/** Last pass: chromatic offset, vignette, grain, the mist that closes over a door, and fades to black. */
import { FULLSCREEN } from './glsl.js';
import { bindTexture, createProgram } from './gl.js';

const FRAGMENT = `
in vec2 vUv;
out vec4 color;
uniform sampler2D uScene;
uniform vec4 uGrade;   // seconds, effects 0..1, mist 0..1, fade to black 0..1
uniform vec3 uWay;     // where the mist comes from in the picture, and 1 while it is lifting
uniform float uAspect;
uniform vec2 uShake;   // shift of the picture

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float value(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.0), f.x), f.y);
}
float cloud(vec2 p) {
  float s = 0.0, a = 0.5;
  for (int i = 0; i < 5; i++) { s += a * value(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 7.0; a *= 0.5; }
  return s;
}

/** Spring mist rolls out of the doorway until nothing is left of the room, then thins out over the next one. */
vec4 mist(vec2 at, float t) {
  vec2 p = at * vec2(uAspect, 1.0) * 2.2;
  vec2 warp = vec2(cloud(p + vec2(0.0, t * 0.5)), cloud(p + vec2(5.2, -t * 0.4)));
  float body = cloud(p + warp * 1.8 + vec2(t * 0.25, t * 0.35));
  float reach = distance(at * vec2(uAspect, 1.0), uWay.xy * vec2(uAspect, 1.0)) / 1.9;
  float edge = mix(reach, 0.5, uWay.z) * 0.55 + body * 0.75;
  float thick = smoothstep(edge - 0.16, edge + 0.22, uGrade.z * 1.4);
  vec3 tone = mix(vec3(0.035, 0.055, 0.062), vec3(0.34, 0.41, 0.42), smoothstep(0.2, 0.85, body)) * (1.0 - 0.8 * smoothstep(0.7, 1.0, uGrade.z));
  return vec4(tone, thick);
}

void main() {
  vec2 out_ = vUv - 0.5;
  float r2 = dot(out_, out_);
  vec2 uv = vec2(vUv.x, 1.0 - vUv.y) + uShake, split = vec2(out_.x, -out_.y) * r2 * 0.006 * uGrade.y;
  vec3 c = vec3(texture(uScene, uv + split).r, texture(uScene, uv).g, texture(uScene, uv - split).b);
  c *= 1.0 - 0.75 * smoothstep(0.12, 0.62, r2);
  if (uGrade.z > 0.0) { vec4 m = mist(vUv, uGrade.x); c = mix(c, m.rgb, m.a); }
  float grain = hash(gl_FragCoord.xy + fract(uGrade.x * 7.13) * 311.0) + hash(gl_FragCoord.xy * 1.31 + fract(uGrade.x * 3.7) * 173.0) - 1.0;
  c += grain * 0.022 * uGrade.y * (1.0 - 0.6 * dot(c, vec3(0.33)));
  color = vec4(c * (1.0 - uGrade.w) + (hash(gl_FragCoord.xy) - 0.5) / 255.0, 1.0);
}
`;

export function createPost(gl) {
  const { id, u } = createProgram(gl, FULLSCREEN, FRAGMENT);
  return {
    /** mist: {amount, from: [x, y] in the picture, lifting}. The calm picture only fades to black and back. */
    draw(scene, { time, calm, mist, fade, shake, width, height }) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.viewport(0, 0, width, height);
      gl.disable(gl.DEPTH_TEST);
      gl.useProgram(id);
      bindTexture(gl, u.uScene, 0, scene);
      gl.uniform4f(u.uGrade, time % 1000, calm ? 0 : 1, calm ? 0 : mist.amount, calm ? Math.max(fade, mist.amount) : fade);
      gl.uniform3f(u.uWay, ...mist.from, mist.lifting ? 1 : 0);
      gl.uniform1f(u.uAspect, 16 / 9);
      gl.uniform2f(u.uShake, shake * Math.sin(time * 71), shake * Math.sin(time * 53 + 1));
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.enable(gl.DEPTH_TEST);
    },
  };
}
