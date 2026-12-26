/** How the light on the room has changed since the picture was rendered: flickering lamps, shadows of live bodies, muzzle
 *  flash. Worked out from the depth at a lower resolution, as one colour factor per point. */
import { ALL_TILES, BLOCKS, CONTACTS_PER_BODY, DEPTH, FRAME, FULLSCREEN, MAX_LIGHTS, RAY, SHADOWS } from './glsl.js';
import { bindTexture, createProgram, createTexture } from './gl.js';

const SHEETS = 6;

/** SWING and SHEETS are only compiled in for rooms that have such a lamp, or wet sheets on a line. */
const FRAGMENT = FRAME + SHADOWS + DEPTH + RAY + `
in vec2 vUv;
out vec4 change;   // factor / (1 + factor)

#ifdef SWING
uniform vec4 uRest;   // where the lamp hung when the picture was rendered, and its number
uniform vec3 uHook;
/** Its shade: more light below than above, so that an edge wanders over the walls. */
float below(vec3 p, vec3 bulb) { return 0.3 + 0.7 * smoothstep(0.05, 0.45, dot(normalize(p - bulb), normalize(bulb - uHook))); }
#endif
#ifdef SHEETS
uniform vec4 uSheets[${SHEETS}];
/** On a sheet light counts from both sides: whoever stands between it and a lamp is seen as a shadow on it. */
bool onSheet(vec3 p) {
  for (int i = 0; i < ${SHEETS}; i++) if (all(greaterThan(p.xy, uSheets[i].xy - 0.06)) && all(lessThan(p.xy, uSheets[i].zw + 0.06)) && p.z > 0.2 && p.z < 1.95) return true;
  return false;
}
#endif

vec3 worldAt(vec2 uv, float d) { return uEye.xyz + rayThrough(vec2(uv.x, 1.0 - uv.y) * 2.0 - 1.0) * d; }

/** Surface direction from the four neighbours, taking the nearer one on each axis so that edges stay clean. */
vec3 normalAt(ivec2 t, float d) {
  vec2 size = vec2(PICTURE), uv = (vec2(t) + 0.5) / size;
  float l = depthAt(t - ivec2(1, 0)), r = depthAt(t + ivec2(1, 0)), u = depthAt(t - ivec2(0, 1)), b = depthAt(t + ivec2(0, 1));
  vec3 c = worldAt(uv, d);
  vec3 dx = abs(r - d) < abs(l - d) ? worldAt(uv + vec2(1.0, 0.0) / size, r) - c : c - worldAt(uv - vec2(1.0, 0.0) / size, l);
  vec3 dy = abs(b - d) < abs(u - d) ? worldAt(uv + vec2(0.0, 1.0) / size, b) - c : c - worldAt(uv - vec2(0.0, 1.0) / size, u);
  return normalize(cross(dy, dx));
}

float contact(vec3 p, vec3 n) {
  float open = 1.0;
  for (int b = 0; b < int(uCounts.y) * ${CONTACTS_PER_BODY}; b += ${CONTACTS_PER_BODY}) {
    if (distance(uContact[b].xyz, p) > 2.0) continue;
    for (int i = b; i < b + ${CONTACTS_PER_BODY}; i++) {
      vec3 to = uContact[i].xyz - p;
      float r2 = uContact[i].w * uContact[i].w, d2 = dot(to, to);
      if (d2 < r2 * 40.0) open *= 1.0 - 0.85 * clamp(dot(n, to) / sqrt(d2) + 0.25, 0.0, 1.0) * min(r2 / d2, 1.0) * (1.0 - d2 / (r2 * 40.0));
    }
  }
  return open;
}

void main() {
  ivec2 t = ivec2(vUv * vec2(PICTURE));
  float d = depthAt(t);
  if (d > uClip.y * 0.99) { change = vec4(0.5); return; }
  vec3 p = worldAt((vec2(t) + 0.5) / vec2(PICTURE), d), n = normalAt(t, d);
  float seen[${MAX_LIGHTS}];
  for (int i = 0; i < ${MAX_LIGHTS}; i++) seen[i] = 1.0;
  castShadows(p + n * 0.01, 0.0, FINE, seen);
  float open = contact(p, n);
  vec3 now = uAmbient.rgb * open, then = uSteady.rgb;
#ifdef SHEETS
  bool sheet = onSheet(p);
  if (sheet) { now *= 0.4; then *= 0.4; }
#endif
  for (int i = 0; i < int(uClip.w); i++) {
    vec3 l = uLightPos[i].xyz - p;
    float d2 = max(dot(l, l), 0.05);
    float facing = dot(n, l) / sqrt(d2);
#ifdef SHEETS
    if (sheet) facing *= facing < 0.0 ? -1.4 : 0.6;
#endif
    vec3 e = uLightColor[i].rgb * (0.15 + 0.85 * max(facing, 0.0)) / d2;
#ifdef SWING
    if (i == int(uRest.w)) {
      vec3 r = uRest.xyz - p;
      float at = max(dot(r, r), 0.05);
      then += uLightColor[i].rgb * (0.15 + 0.85 * max(dot(n, r) / sqrt(at), 0.0)) / at * below(p, uRest.xyz);
      now += e * below(p, uLightPos[i].xyz) * uLightColor[i].w * seen[i] * mix(1.0, open, 0.8);
      continue;
    }
#endif
    now += e * uLightColor[i].w * seen[i] * mix(1.0, open, 0.8);
    if (i < int(uClip.z)) then += e;
  }
#ifdef SHEETS
  if (sheet) now *= 1.0 + 0.05 * sin(5.0 * (p.x + p.y) + 1.6 * p.z - 1.1 * uEye.w) * sin(0.37 * uEye.w + p.x);   // the damp cloth stirs
#endif
  vec3 k = pow(now / then, vec3(1.35));   // the view transform is steeper than plain gamma
  change = vec4(k / (1.0 + k), 1.0);
}
`;

/** changes, fine: see quality.js. */
export function createRelight(gl, { changes: [width, height], fine }) {
  const programs = {};
  const program = (needs) => (programs[needs] ??= createProgram(gl, FULLSCREEN, `${needs}#define FINE ${fine}\n${FRAGMENT}`, BLOCKS));
  let needs = '', sheets = [];
  program(needs);
  const texture = createTexture(gl, {}), target = gl.createFramebuffer();
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGB10_A2, width, height);
  gl.bindFramebuffer(gl.FRAMEBUFFER, target);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0);
  return {
    texture,
    /** Call when the room changes. */
    enter(room) {
      sheets = room.solids.filter((s) => s.prop === 'hanging_sheet').slice(0, SHEETS).flatMap((s) => s.box);
      needs = (sheets.length ? '#define SHEETS\n' : '') + (room.decor.some((d) => d.prop === 'swinging_lamp') ? '#define SWING\n' : '');
      program(needs);
    },
    /** lights: result of lighting.update() */
    draw(depth, shadowMap, { list, swinging }) {
      const { id, u } = program(needs);
      gl.bindFramebuffer(gl.FRAMEBUFFER, target);
      gl.viewport(0, 0, width, height);
      gl.disable(gl.DEPTH_TEST);
      gl.useProgram(id);
      bindTexture(gl, u.uDepth, 1, depth);
      bindTexture(gl, u.uShadowMap, 2, shadowMap);
      gl.uniform1ui(u.uTileMask, ALL_TILES);
      if (sheets.length) gl.uniform4fv(u.uSheets, new Float32Array(SHEETS * 4).fill(-9).map((far, i) => sheets[i] ?? far));
      if (swinging >= 0) {
        gl.uniform4f(u.uRest, ...list[swinging].hang.rest, swinging);
        gl.uniform3f(u.uHook, ...list[swinging].hang.hook);
      }
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.enable(gl.DEPTH_TEST);
    },
  };
}
