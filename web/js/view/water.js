/** Live water over basins that the picture shows empty: ripples, refraction, colour with depth, reflections of the room. */
import { BLOCKS, DEPTH, FRAME, RAY, VIEW_TRANSFORM } from './glsl.js';
import { bindTexture, createProgram } from './gl.js';
import { clamp, smoothstep } from './math.js';

const DRAIN_SECONDS = 6;

const VERTEX = FRAME + `
uniform vec4 uBox;
uniform float uLevel;
out vec3 vWorld;
void main() {
  vWorld = vec3(mix(uBox.xy, uBox.zw, vec2(gl_VertexID & 1, gl_VertexID >> 1)), uLevel);
  gl_Position = uViewProj * vec4(vWorld, 1.0);
}
`;
const FRAGMENT = FRAME + DEPTH + RAY + VIEW_TRANSFORM + `
in vec3 vWorld;
out vec4 color;
uniform sampler2D uPicture;
uniform float uStir;   // 0 calm, 1 draining

vec2 slope(vec2 p, float t) {
  vec2 s = vec2(0.0);
  for (int i = 0; i < 6; i++) {
    float a = float(i) * 2.4 + 0.5, f = 2.2 * pow(1.55, float(i));
    vec2 way = vec2(cos(a), sin(a));
    s += way * cos(dot(way, p) * f + t * sqrt(f) * 1.1 + float(i)) * 0.012;
  }
  return s;
}
vec3 toPicture(vec3 p) {
  vec4 q = uViewProj * vec4(p, 1.0);
  return vec3(q.x / q.w * 0.5 + 0.5, 0.5 - q.y / q.w * 0.5, q.w);
}
vec3 linear(vec2 uv) { return pow(texture(uPicture, uv).rgb, vec3(2.2)); }

void main() {
  float t = uEye.w;
  vec3 v = normalize(uEye.xyz - vWorld), n = normalize(vec3(-slope(vWorld.xy, t) * (1.0 + 3.0 * uStir), 1.0));
  vec3 here = toPicture(vWorld);
  float path = max(sceneDepth(here.xy) / here.z - 1.0, 0.0) * distance(uEye.xyz, vWorld);
  vec2 bent = here.xy + n.xy * 0.35 * min(path, 1.0) / here.z;
  float behind = sceneDepth(bent);
  if (behind < here.z) bent = here.xy; else path = (behind / here.z - 1.0) * distance(uEye.xyz, vWorld);

  vec3 light = uAmbient.rgb, glint = vec3(0.0);
  for (int i = 0; i < int(uClip.w); i++) {
    vec3 l = uLightPos[i].xyz - vWorld;
    float d2 = dot(l, l) + uLightPos[i].w * uLightPos[i].w + 0.1;   // seen from the water a lamp is as wide as its glow
    vec3 e = uLightColor[i].rgb * uLightColor[i].w / d2;
    light += 0.5 * e;
    glint += e * 14.0 * pow(max(dot(n, normalize(normalize(l) + v)), 0.0), 500.0) * smoothstep(0.4, 0.15, uLightPos[i].w);   // glows are too wide to glint
  }
  vec3 through = exp(-path * vec3(1.1, 0.42, 0.38));
  vec3 below = linear(bent) * through + pow(toDisplay(light * vec3(0.03, 0.22, 0.17)), vec3(2.2)) * (1.0 - through);

  vec3 r = reflect(-v, n), mirrored = pow(toDisplay(uAmbient.rgb * 1.5), vec3(2.2));
  float step = 0.12;
  vec3 p = vWorld;
  for (int i = 0; i < 26; i++) {
    p += r * step;
    vec3 q = toPicture(p);
    if (any(lessThan(q.xy, vec2(0.0))) || any(greaterThan(q.xy, vec2(1.0)))) break;
    float gap = q.z - sceneDepth(q.xy);
    if (gap > 0.0 && gap < step * 2.0 + 0.1) { mirrored = linear(q.xy); break; }
    step *= 1.14;
  }
  float fresnel = 0.04 + 0.96 * pow(1.0 - max(dot(n, v), 0.0), 5.0);
  vec3 c = mix(below, mirrored, min(fresnel * 1.6, 1.0)) + min(glint, 1.5);
  c = mix(c, c * 0.55 + 0.05, smoothstep(0.05, 0.0, path));
  color = vec4(pow(c / (1.0 + 0.15 * c), vec3(1.0 / 2.2)), 1.0);
}
`;

export function createWater(gl) {
  const { id, u } = createProgram(gl, VERTEX, FRAGMENT, BLOCKS);
  let pools = [];   // [{...Water, drained: seconds since the plug was pulled}]
  return {
    enter(room, holds) {
      pools = room.water.map((w) => ({ ...w, drained: w.drainedWhen.length && holds(w.drainedWhen) ? DRAIN_SECONDS : 0 }));
    },
    update(dt, holds) {
      for (const p of pools) if (p.drained || (p.drainedWhen.length && holds(p.drainedWhen))) p.drained = clamp(p.drained + dt, 0, DRAIN_SECONDS);
    },
    draw(view) {
      if (!pools.length) return;
      gl.useProgram(id);
      bindTexture(gl, u.uPicture, 0, view.picture);
      bindTexture(gl, u.uDepth, 1, view.depth);
      for (const { box, z, drainedZ, drained } of pools) {
        const t = drained / DRAIN_SECONDS;
        gl.uniform4fv(u.uBox, box);
        gl.uniform1f(u.uLevel, z + (drainedZ - z) * smoothstep(0, 1, t));
        gl.uniform1f(u.uStir, 4 * t * (1 - t));
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      }
    },
  };
}
