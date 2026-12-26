/** Draws the room picture in its present light and writes its depth, so that furniture hides live bodies. */
import { BLOCKS, DEPTH, FRAME, FULLSCREEN } from './glsl.js';
import { bindTexture, createProgram } from './gl.js';

/** SWING is only compiled in for a room with a lamp that swings: there the piece of the picture that shows it is moved. */
const FRAGMENT = FRAME + DEPTH + `
#ifdef SWING
uniform vec4 uHang;    // hook and lamp in the picture
uniform vec4 uSwung;   // how far the lamp has swung from there; how far away hook and lamp are
vec2 swung(vec2 uv) {
  vec2 wide = vec2(16.0 / 9.0, 1.0), a = uHang.xy * wide, way = uHang.zw * wide - a, p = uv * wide - a;
  float t = clamp(dot(p, way) / dot(way, way), 0.0, 1.2), away = mix(uSwung.z, uSwung.w, t);
  if (distance(p, way * t) * away > 0.7) return uv;
  vec2 from = uv - uSwung.xy * t;
  // Only where the lamp is now, and where it was with its soft edge: there the wall beside it fills the gap.
  float off = abs(sceneDepth(from) - away);
  for (int i = 0; i < 9; i++) off = min(off, abs(sceneDepth(uv + vec2(i % 3 - 1, i / 3 - 1) * 2.5 / vec2(PICTURE)) - away));
  return off < 0.33 ? from : uv;
}
#else
#define swung(uv) uv
#endif
in vec2 vUv;
out vec4 color;
uniform sampler2D uPicture, uChange;
uniform float uGain;

#ifdef SOFT
#define picture(uv) texture(uPicture, uv).rgb
#else
/** Sharper than bilinear when the window is larger than the picture (Catmull-Rom in nine reads). */
vec3 picture(vec2 uv) {
  vec2 size = vec2(PICTURE), p = uv * size, c = floor(p - 0.5) + 0.5, f = p - c;
  vec2 w0 = f * (-0.5 + f * (1.0 - 0.5 * f)), w1 = 1.0 + f * f * (-2.5 + 1.5 * f);
  vec2 w2 = f * (0.5 + f * (2.0 - 1.5 * f)), w3 = f * f * (-0.5 + 0.5 * f), w12 = w1 + w2;
  vec2 at[3] = vec2[3]((c - 1.0) / size, (c + w2 / w12) / size, (c + 2.0) / size), w[3] = vec2[3](w0, w12, w3);
  vec3 sum = vec3(0.0);
  for (int y = 0; y < 3; y++) for (int x = 0; x < 3; x++) sum += texture(uPicture, vec2(at[x].x, at[y].y)).rgb * w[x].x * w[y].y;
  return clamp(sum, 0.0, 1.0);
}
#endif

/** The change of light from relight.js, averaged over a few points to smooth its grain. */
vec3 change(vec2 uv) {
  vec2 step = 0.75 / vec2(textureSize(uChange, 0));
  uv.y = 1.0 - uv.y;
  vec3 k = 0.25 * (texture(uChange, uv + step).rgb + texture(uChange, uv - step).rgb
    + texture(uChange, uv + step * vec2(1, -1)).rgb + texture(uChange, uv + step * vec2(-1, 1)).rgb);
  return k / (1.001 - k);
}

void main() {
  vec2 at = swung(vUv);
  gl_FragDepth = toFragDepth(sceneDepth(at) + 0.012);
  vec3 k = change(vUv) * uGain, c = pow(picture(at), vec3(2.2));
  color = vec4(pow(c * k / (1.0 + c * (k - 1.0)), vec3(1.0 / 2.2)), 1.0);
}
`;

/** sharp: see quality.js. */
export function createBackground(gl, { sharp }) {
  const fragment = (sharp ? '' : '#define SOFT\n') + FRAGMENT, still = createProgram(gl, FULLSCREEN, fragment, BLOCKS);
  let bent = null;
  return {
    /** gain: how much brighter than rendered; bright places hardly change. lamp: {hook, rest, now}, places in the picture as project()
     *  gives them, of a lamp that swings. */
    draw({ picture, depth }, change, gain, lamp) {
      const { id, u } = lamp ? bent ??= createProgram(gl, FULLSCREEN, '#define SWING\n' + fragment, BLOCKS) : still;
      gl.useProgram(id);
      if (lamp) {
        const { hook, rest, now } = lamp;
        gl.uniform4f(u.uHang, hook.x, hook.y, rest.x, rest.y);
        gl.uniform4f(u.uSwung, now.x - rest.x, now.y - rest.y, hook.depth, rest.depth);
      }
      gl.uniform1f(u.uGain, gain);
      bindTexture(gl, u.uPicture, 0, picture);
      bindTexture(gl, u.uDepth, 1, depth);
      bindTexture(gl, u.uChange, 2, change);
      gl.depthFunc(gl.ALWAYS);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.depthFunc(gl.LEQUAL);
    },
  };
}
