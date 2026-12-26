/** Thin WebGL2 layer: context, programs, textures and the multisampled scene target. */

export function createContext(canvas) {
  const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, powerPreference: 'high-performance' });
  if (!gl) throw new Error('Hotel Nebelquell needs a browser with WebGL2.');
  return gl;
}

function shader(gl, type, source) {
  const s = gl.createShader(type);
  gl.shaderSource(s, '#version 300 es\nprecision highp float;\nprecision highp sampler2DShadow;\n' + source);
  gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) + source);
  return s;
}

/** Linked program with its uniform locations in `u`. Uniform blocks are bound by name through `blocks`. */
export function createProgram(gl, vertex, fragment, blocks = {}) {
  const id = gl.createProgram();
  gl.attachShader(id, shader(gl, gl.VERTEX_SHADER, vertex));
  gl.attachShader(id, shader(gl, gl.FRAGMENT_SHADER, fragment));
  gl.linkProgram(id);
  if (!gl.getProgramParameter(id, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(id));
  const u = {};
  for (let i = 0; i < gl.getProgramParameter(id, gl.ACTIVE_UNIFORMS); i++) {
    const name = gl.getActiveUniform(id, i).name.replace('[0]', '');
    u[name] = gl.getUniformLocation(id, name);
  }
  for (const [name, slot] of Object.entries(blocks)) {
    const index = gl.getUniformBlockIndex(id, name);
    if (index !== gl.INVALID_INDEX) gl.uniformBlockBinding(id, index, slot);
  }
  return { id, u };
}

/** Points a sampler uniform at a texture unit and binds the texture there. */
export function bindTexture(gl, location, unit, texture) {
  gl.activeTexture(gl.TEXTURE0 + unit);
  gl.bindTexture(gl.TEXTURE_2D, texture);
  gl.uniform1i(location, unit);
}

export function createTexture(gl, { filter = gl.LINEAR, min = filter, wrap = gl.CLAMP_TO_EDGE }) {
  const t = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, t);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filter);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, min);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap);
  return t;
}

/** Scene target: multisampled colour and depth, resolved into a texture for the grade. */
export function createTarget(gl, width, height, wanted = 4) {
  const samples = Math.min(wanted, gl.getParameter(gl.MAX_SAMPLES));
  const buffer = (format, attachment) => {
    const b = gl.createRenderbuffer();
    gl.bindRenderbuffer(gl.RENDERBUFFER, b);
    gl.renderbufferStorageMultisample(gl.RENDERBUFFER, samples, format, width, height);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER, attachment, gl.RENDERBUFFER, b);
    return b;
  };
  const scene = gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER, scene);
  const buffers = [buffer(gl.RGBA8, gl.COLOR_ATTACHMENT0), buffer(gl.DEPTH_COMPONENT32F, gl.DEPTH_ATTACHMENT)];
  const texture = createTexture(gl, {});
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, width, height);
  const resolve = gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER, resolve);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0);
  return {
    width, height, texture,
    begin() {
      gl.bindFramebuffer(gl.FRAMEBUFFER, scene);
      gl.viewport(0, 0, width, height);
    },
    finish() {
      gl.bindFramebuffer(gl.READ_FRAMEBUFFER, scene);
      gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, resolve);
      gl.blitFramebuffer(0, 0, width, height, 0, 0, width, height, gl.COLOR_BUFFER_BIT, gl.NEAREST);
      gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0, gl.DEPTH_ATTACHMENT]);
    },
    dispose() {
      buffers.forEach((b) => gl.deleteRenderbuffer(b));
      gl.deleteTexture(texture);
      gl.deleteFramebuffer(scene);
      gl.deleteFramebuffer(resolve);
    },
  };
}
