/** GLSL shared by several programs: the per-frame uniform blocks, depth unpacking, light sums and the view transform. */

export const MAX_LIGHTS = 10;    // up to 8 lamps of the room, then the moving ones (muzzle flash, flare)
export const MAX_TILES = 16;     // shadow maps per frame, one per character and light
export const ALL_TILES = 0xffffffff;
export const CONTACTS_PER_BODY = 5;
export const MAX_CONTACTS = 8 * CONTACTS_PER_BODY;  // spheres that darken the floor where a body touches it
export const BLOCKS = { Frame: 0, Shadows: 1 };

/** Contrast of the "Medium High" look of AgX, and how much the haze scatters onwards, as in src/render.py and src/sets.py.
 *  Exposure and the density of the haze come from there too, through world.json. */
const CONTRAST = 1.2, ONWARDS = 0.45;

export const FRAME = `
layout(std140) uniform Frame {
  mat4 uViewProj;
  mat4 uInverse;
  vec4 uEye;                        // xyz, seconds
  vec4 uClip;                       // near, far, number of lamps, number of lamps and moving lights
  vec4 uAmbient;                    // rgb fill light now, bounce included; share of light scattered per metre of haze
  vec4 uSteady;                     // rgb fill light with every lamp steady, as in the picture; exposure factor
  vec4 uLightPos[${MAX_LIGHTS}];    // xyz, source radius
  vec4 uLightColor[${MAX_LIGHTS}];  // radiance of a white surface at 1 m, current level 0..1
};
`;

/** What moving bodies take away from each light at a point: soft cast shadows, with 5 reads or up to 12 where it pays. */
export const SHADOWS = `
layout(std140) uniform Shadows {
  mat4 uTileMatrix[${MAX_TILES}];
  vec4 uTileInfo[${MAX_TILES}];     // light index, strength, source radius, distance light to body
  vec4 uTileRect[${MAX_TILES}];     // corner and size in the atlas, focal length
  vec4 uContact[${MAX_CONTACTS}];   // xyz, radius; the first of each body is its middle
  vec4 uCounts;                     // tiles, bodies
};
uniform sampler2DShadow uShadowMap;
uniform uint uTileMask;   // the tiles that can matter for what is being drawn, one bit each

float hash(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }

void castShadows(vec3 p, float bias, bool fine, inout float seen[${MAX_LIGHTS}]) {
  float turn = 6.2832 * hash(gl_FragCoord.xy);
  for (int t = 0; t < int(uCounts.x); t++) {
    if ((uTileMask >> t & 1u) == 0u) continue;
    vec4 q = uTileMatrix[t] * vec4(p, 1.0);
    if (q.w <= 0.0 || abs(q.x) > q.w || abs(q.y) > q.w) continue;
    vec4 info = uTileInfo[t], rect = uTileRect[t];
    vec3 at = q.xyz / q.w * 0.5 + 0.5;
    float gap = max(q.w - info.w, 0.0);
    float blur = max(info.z * gap / info.w, 0.012) * rect.w * 0.5 / q.w;
    // The outer ring first: most points are fully lit or fully dark, and then the inner ring cannot tell anything new.
    float lit = 0.0, taps = 5.0;
    for (int k = 11; k >= 0; k--) {
      float r = sqrt((float(k) + 0.5) / 12.0), a = turn + float(k) * 2.39996;
      vec2 uv = clamp(at.xy + blur * r * vec2(cos(a), sin(a)), 0.004, 0.996);
      lit += texture(uShadowMap, vec3(rect.xy + uv * rect.z, min(at.z - bias, 1.0)));
      if (k == 7 && (!fine || lit == 0.0 || lit == 5.0)) break;
      if (k < 7) taps += 1.0;
    }
    int i = int(info.x);
    seen[i] *= mix(1.0, lit / taps, info.y);
  }
}
`;

/** Pictures come with their depth packed in two bytes; both lie top row first. */
export const DEPTH = `
uniform sampler2D uDepth;
const ivec2 PICTURE = ivec2(1280, 720);

float depthAt(ivec2 texel) {
  vec2 b = texelFetch(uDepth, clamp(texel, ivec2(0), PICTURE - 1), 0).rg * 255.0;
  return mix(uClip.x, uClip.y, (b.r * 256.0 + b.g) / 65535.0);
}
/** Smooth on surfaces, unmixed across edges. */
float sceneDepth(vec2 uv) {
  vec2 p = uv * vec2(PICTURE) - 0.5, f = fract(p);
  ivec2 i = ivec2(floor(p));
  vec4 d = vec4(depthAt(i), depthAt(i + ivec2(1, 0)), depthAt(i + ivec2(0, 1)), depthAt(i + 1));
  float lo = min(min(d.x, d.y), min(d.z, d.w)), hi = max(max(d.x, d.y), max(d.z, d.w));
  if (hi - lo > 0.04 * lo) return depthAt(ivec2(uv * vec2(PICTURE)));
  return mix(mix(d.x, d.y, f.x), mix(d.z, d.w, f.x), f.y);
}
float toFragDepth(float d) { return uClip.y / (uClip.y - uClip.x) * (1.0 - uClip.x / d); }
`;

/** Ray through a picture point, scaled so that eye + ray * depth is the world position. */
export const RAY = `
vec3 rayThrough(vec2 ndc) {
  vec4 q = uInverse * vec4(ndc, 1.0, 1.0);
  return (q.xyz / q.w - uEye.xyz) / uClip.y;
}
`;

/** Scene-linear light to display colour, following Blender's AgX. Needs FRAME. The curve is fitted to Blender's own output:
 *  on average 1.4 of 255 steps off for random colours, 0.9 for greys. */
export const VIEW_TRANSFORM = `
vec3 toDisplay(vec3 c) {
  const mat3 into = mat3(0.6274, 0.0691, 0.0164, 0.3293, 0.9195, 0.0880, 0.0433, 0.0113, 0.8956);
  const mat3 inset = mat3(0.856627, 0.137319, 0.111898, 0.095121, 0.761242, 0.076799, 0.048252, 0.101439, 0.811302);
  const mat3 outset = mat3(1.127101, -0.141330, -0.141330, -0.110607, 1.157824, -0.110607, -0.016494, -0.016494, 1.251936);
  const mat3 back = mat3(1.6605, -0.1246, -0.0182, -0.5876, 1.1329, -0.1006, -0.0728, -0.0083, 1.1187);
  c = inset * (into * c) * uSteady.w;
  c = (log2(max(c, 1e-10)) + 12.47393) / 16.5;
  c = clamp((c - 0.606) * ${CONTRAST.toFixed(2)} + 0.606, 0.0, 1.0);   // around middle grey
  c = ((((((37.0933 * c - 104.8732) * c + 104.7137) * c - 44.1611) * c + 8.6746) * c - 0.4409) * c + 0.0091);
  c = clamp(back * pow(max(outset * clamp(c, 0.0, 1.0), 0.0), vec3(2.4)), 0.0, 1.0);
  return mix(12.92 * c, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
}
`;

/** Covers the picture with one triangle; vUv has its origin at the top left, like the pictures. */
export const FULLSCREEN = `
out vec2 vUv;
void main() {
  vec2 p = vec2(gl_VertexID == 1 ? 3.0 : -1.0, gl_VertexID == 2 ? 3.0 : -1.0);
  vUv = vec2(p.x, -p.y) * 0.5 + 0.5;
  gl_Position = vec4(p, 0.0, 1.0);
}
`;

/** Light that reaches a live body, as scene-linear colour. Needs FRAME and SHADOWS. */
export const LIT = `
uniform float uSeen[${MAX_LIGHTS}];   // share of each light that the furniture lets through

vec3 lightHere;   // what falls on the point that was shaded last, whatever colour it has itself
vec3 shade(vec3 p, vec3 n, vec3 albedo, float gloss) {
  vec3 toEye = normalize(uEye.xyz - p);
  if (dot(n, toEye) < 0.0) n = normalize(n - 1.02 * dot(n, toEye) * toEye);
  float seen[${MAX_LIGHTS}];
  for (int i = 0; i < ${MAX_LIGHTS}; i++) seen[i] = uSeen[i];
  castShadows(p + n * 0.03, 0.0004, false, seen);
  float graze = pow(1.0 - max(dot(n, toEye), 0.0), 4.0);
  // A little more fill towards the eye than the lamps give: faces have to stay readable.
  vec3 light = uAmbient.rgb * (0.7 + 0.3 * n.z + 0.6 * max(dot(n, toEye), 0.0)), shine = uAmbient.rgb * graze * 0.4;
  float power = mix(6.0, 90.0, gloss);
  for (int i = 0; i < int(uClip.w); i++) {
    vec3 l = uLightPos[i].xyz - p;
    float d2 = max(dot(l, l), 0.05);
    l /= sqrt(d2);
    vec3 e = uLightColor[i].rgb * uLightColor[i].w * seen[i] / d2;
    float facing = max((dot(n, l) + 0.1) / 1.1, 0.0);
    light += e * facing;
    float spread = max(dot(n, normalize(l + toEye)), 0.0);
    shine += e * facing * (0.04 + 0.3 * graze) * (power + 8.0) / 8.0 * pow(spread, power);
  }
  lightHere = light;
  return albedo * light + shine * (0.2 + gloss);
}
`;

/** The thin mist between eye and body, lit by the lamps; the rooms were rendered in the same mist. Smooth enough to be
 *  worked out per vertex. Returns the light it adds and, in w, the share of the body's light that gets through. */
export const HAZE_GLOW = `
vec4 hazeBefore(vec3 p) {
  float far = distance(p, uEye.xyz);
  vec3 ray = (p - uEye.xyz) / far, glow = vec3(0.0);
  for (int i = 0; i < int(uClip.w); i++) {
    vec3 l = uLightPos[i].xyz - uEye.xyz;
    float along = dot(l, ray), wide = 0.3 + uLightPos[i].w, aside = sqrt(max(dot(l, l) - along * along, 0.0) + wide * wide);
    vec3 way = normalize(ray * clamp(along, 0.0, far) - l);
    float phase = ${(1 - ONWARDS ** 2).toFixed(4)} / pow(${(1 + ONWARDS ** 2).toFixed(4)} + 2.0 * ${ONWARDS} * dot(way, ray), 1.5);
    glow += phase * uLightColor[i].rgb * uLightColor[i].w * (atan((far - along) / aside) + atan(along / aside)) / aside;
  }
  return vec4(uAmbient.w * 0.25 * glow, exp(-uAmbient.w * far));
}
`;
