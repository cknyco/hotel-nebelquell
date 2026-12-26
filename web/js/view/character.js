/** Skinned characters: loading the contract files, skinning on the graphics card, lit and depth-only drawing. */
import { BLOCKS, FRAME, HAZE_GLOW, LIT, SHADOWS, VIEW_TRANSFORM } from './glsl.js';
import { bindTexture, createProgram, createTexture } from './gl.js';
import { get } from '../line.js';
import { loadBitmap, uploadBitmap } from './loader.js';

const SKINNING = `
layout(location = 0) in vec3 aPosition;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aUv;
layout(location = 3) in uvec4 aJoints;
layout(location = 4) in vec4 aWeights;
uniform sampler2D uBones;   // one bone per row, four columns of its matrix

mat4 boneMatrix(uint i) {
  int y = int(i);
  return mat4(texelFetch(uBones, ivec2(0, y), 0), texelFetch(uBones, ivec2(1, y), 0), texelFetch(uBones, ivec2(2, y), 0), texelFetch(uBones, ivec2(3, y), 0));
}
mat4 skinMatrix() {
  return boneMatrix(aJoints.x) * aWeights.x + boneMatrix(aJoints.y) * aWeights.y + boneMatrix(aJoints.z) * aWeights.z + boneMatrix(aJoints.w) * aWeights.w;
}
`;
const LIT_VERTEX = FRAME + HAZE_GLOW + SKINNING + `
out vec3 vWorld, vNormal;
out vec2 vUv;
out vec4 vHaze;
void main() {
  mat4 m = skinMatrix();
  vec4 p = m * vec4(aPosition, 1.0);
  vWorld = p.xyz;
  vNormal = mat3(m) * aNormal;
  vUv = aUv;
  vHaze = hazeBefore(p.xyz);
  gl_Position = uViewProj * p;
}
`;
const LIT_FRAGMENT = FRAME + SHADOWS + LIT + VIEW_TRANSFORM + `
in vec3 vWorld, vNormal;
in vec2 vUv;
in vec4 vHaze;
out vec4 color;
uniform sampler2D uAlbedo;
uniform float uBlond;
/** In the light of lamps and fire short blond hair and skin take on one orange and cannot be told apart. There, and only there, the hair keeps its own gold:
 *  it is lit as brightly but nearly white, does not shine as skin does, and its strands stand out more.
 *  Blond is what has next to no blue but plenty of green: neither skin, beard nor leather. */
vec3 blond(vec3 albedo, vec3 lit) {
  vec3 of = albedo / max(albedo.r, 0.001);
  float hair = smoothstep(0.17, 0.09, of.b) * smoothstep(0.34, 0.42, of.g) * smoothstep(0.08, 0.16, albedo.r);
  float warm = smoothstep(1.05, 1.5, lightHere.r / max(lightHere.b, 1e-6));
  vec3 strands = pow(albedo / max(textureLod(uAlbedo, vUv, 5.0).rgb, 0.004), vec3(1.15));
  vec3 even = mix(lightHere, vec3(dot(lightHere, vec3(0.2126, 0.7152, 0.0722))), 0.66);
  return mix(lit, albedo * clamp(strands, 0.6, 1.4) * vec3(1.0, 1.06, 1.3) * even, uBlond * hair * warm);
}
void main() {
  vec3 albedo = texture(uAlbedo, vUv).rgb, light = shade(vWorld, normalize(vNormal), albedo, 0.25);
  if (uBlond > 0.0) light = blond(albedo, light);
  // Normals longer than 1 belong to what glows by itself: the water in Herr Glocke's bell, equally bright in every room.
  float own = max(length(vNormal) - 1.02, 0.0) * (0.92 + 0.08 * sin(uEye.w * 1.9) * sin(uEye.w * 3.1));
  light += own * (albedo + 0.018) * vec3(0.46, 1.0, 0.64) / uSteady.w;
  color = vec4(toDisplay(light * vHaze.w + vHaze.rgb), 1.0);
}
`;
const DEPTH_VERTEX = SKINNING + 'uniform mat4 uMatrix;\nvoid main() { gl_Position = uMatrix * (skinMatrix() * vec4(aPosition, 1.0)); }';

/** The published game has each .bin a second time, packed to less than half (tools/public/page.mjs marks the page for it). A browser that cannot
 *  unpack takes the plain one. */
async function data(url, when) {
  const packed = 'packed' in document.documentElement.dataset && 'DecompressionStream' in globalThis;
  const bytes = await (await get(packed ? `${url}.gz` : url, when)).arrayBuffer(), [a, b] = new Uint8Array(bytes, 0, 2);
  if (a !== 0x1f || b !== 0x8b) return bytes;             // plain, or a server that has unpacked it already
  return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

/** Reads <name>.json, .bin and .webp. The file "items" also has `items`: the index range of each thing. A figure with `masks` has its
 *  body first and then the range of each mask, of which one is drawn. size: most pixels of the picture that clothes it.
 *  when: see line.js. */
export async function loadModel(gl, name, size, when) {
  const [info, bin, atlas] = await Promise.all([
    get(`assets/chars/${name}.json`, when).then((blob) => blob.text()).then(JSON.parse),
    data(`assets/chars/${name}.bin`, when),
    loadBitmap(`assets/chars/${name}.webp`, size, when)]);
  const { position, normal, uv, joints, weights } = info.attributes;
  const vao = gl.createVertexArray();
  gl.bindVertexArray(vao);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, bin, gl.STATIC_DRAW);
  gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, position.offset);
  gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 0, normal.offset);
  gl.vertexAttribPointer(2, 2, gl.FLOAT, false, 0, uv.offset);
  gl.vertexAttribIPointer(3, 4, gl.UNSIGNED_BYTE, 0, joints.offset);
  gl.vertexAttribPointer(4, 4, gl.UNSIGNED_BYTE, true, 0, weights.offset);
  for (let i = 0; i < 5; i++) gl.enableVertexAttribArray(i);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(bin, info.indices.offset, info.indexCount), gl.STATIC_DRAW);
  gl.bindVertexArray(null);

  const albedo = uploadBitmap(gl, atlas, { min: gl.LINEAR_MIPMAP_LINEAR }, gl.SRGB8_ALPHA8);
  gl.generateMipmap(gl.TEXTURE_2D);
  const clips = {};
  for (const [clip, c] of Object.entries(info.clips)) clips[clip] = { ...c, data: new Float32Array(bin, c.offset, c.frames * info.bones.length * 7) };
  const heights = new Float32Array(bin, position.offset, info.vertexCount * 3).filter((_, i) => i % 3 === 2);
  const body = info.masks && { indexStart: 0, indexCount: Math.min(...Object.values(info.masks).map((m) => m.indexStart)) };
  return { name, vao, body, masks: info.masks, count: info.indexCount, albedo, bones: info.bones, clips, items: info.items, figure: info.figure ?? {}, height: heights.reduce((a, b) => Math.max(a, b), 0) };
}

export function createCharacters(gl) {
  const lit = createProgram(gl, LIT_VERTEX, LIT_FRAGMENT, BLOCKS);
  const depth = createProgram(gl, DEPTH_VERTEX, 'void main() {}');

  function drawMesh(model, program, boneTexture, { indexStart, indexCount } = { indexStart: 0, indexCount: model.count }) {
    bindTexture(gl, program.u.uBones, 0, boneTexture);
    gl.bindVertexArray(model.vao);
    gl.drawElements(gl.TRIANGLES, indexCount, gl.UNSIGNED_INT, indexStart * 4);
    gl.bindVertexArray(null);
  }

  return {
    /** Texture that holds the skinning matrices of one body. */
    boneTexture(model) {
      const texture = createTexture(gl, { filter: gl.NEAREST });
      gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32F, 4, model.bones.length);
      return texture;
    },
    release: (texture) => gl.deleteTexture(texture),
    upload(model, texture, skin) {
      gl.bindTexture(gl.TEXTURE_2D, texture);
      gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 4, model.bones.length, gl.RGBA, gl.FLOAT, skin);
    },
    draw({ model, bones, seen, tiles, range }, shadowMap) {
      gl.useProgram(lit.id);
      gl.uniform1fv(lit.u.uSeen, seen);
      gl.uniform1ui(lit.u.uTileMask, tiles);
      gl.uniform1f(lit.u.uBlond, model.name.startsWith('christoph') ? 1 : 0);
      bindTexture(gl, lit.u.uAlbedo, 1, model.albedo);
      bindTexture(gl, lit.u.uShadowMap, 2, shadowMap);
      drawMesh(model, lit, bones, range);
    },
    drawDepth(model, boneTexture, matrix, range) {
      gl.useProgram(depth.id);
      gl.uniformMatrix4fv(depth.u.uMatrix, false, matrix);
      drawMesh(model, depth, boneTexture, range);
    },
  };
}
