// Same fragment code as the OWL widget. The WebGL origin is bottom-left;
// the widget's p and the rows of the packed Earth map both start at the top.
async function createOrbit(canvas) {
  const gl = canvas.getContext("webgl2", {
    alpha: false, depth: false, stencil: false, antialias: false,
    preserveDrawingBuffer: true, powerPreference: "low-power"
  });
  if (!gl) throw new Error("WebGL 2 unavailable");

  const vertex = `#version 300 es
void main() {
  gl_Position = vec4(gl_VertexID == 1 ? 3.0 : -1.0,
                     gl_VertexID == 2 ? 3.0 : -1.0, 0.0, 1.0);
}`;
  const fragment = `#version 300 es
precision highp float;
precision highp sampler2D;
uniform vec2 size;
out vec4 pixel;
#line 1
${AGSL
    .replace(/\buniform\s+shader\s+world\s*;/, "uniform sampler2D world;")
    .replace(/\bworld\.eval\s*\(/g, "texture(world, ")
    .replace(/\b(?:half|float)([234])\b/g, "vec$1")
    .replace(/\bhalf\b/g, "float")
    .replace(/\bvec4\s+main\s*\(/, "vec4 orbitColor(")}
void main() {
  pixel = orbitColor(vec2(gl_FragCoord.x, size.y - gl_FragCoord.y));
}`;

  const program = gl.createProgram();
  if (!program) throw new Error("Cannot allocate the orbit program");
  function attach(stage, source) {
    const sh = gl.createShader(stage);
    if (!sh) throw new Error("Cannot allocate a shader");
    gl.shaderSource(sh, source);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
      const log = gl.getShaderInfoLog(sh);
      gl.deleteShader(sh);
      const label = stage === gl.VERTEX_SHADER ? "vertex" : "fragment (AGSL lines)";
      throw new Error("Orbit " + label + ": " + log);
    }
    gl.attachShader(program, sh);
    gl.deleteShader(sh); // Retained until the program is released.
  }

  let map;
  try {
    attach(gl.VERTEX_SHADER, vertex);
    attach(gl.FRAGMENT_SHADER, fragment);
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS))
      throw new Error("Orbit link: " + gl.getProgramInfoLog(program));
    const atlas = new Image();
    atlas.src = WORLD;
    await atlas.decode();
    map = gl.createTexture();
    if (!map) throw new Error("Cannot allocate the Earth map");
    gl.useProgram(program);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, map);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, atlas);
    gl.uniform1i(gl.getUniformLocation(program, "world"), 0);
    const status = gl.getError();
    if (status !== gl.NO_ERROR) throw new Error("Orbit texture upload: " + status);
  } catch (err) {
    if (map) gl.deleteTexture(map);
    gl.deleteProgram(program);
    throw err;
  }
  const bgLoc=gl.getUniformLocation(program,"skyId");
  const [sizeLoc, sceneLoc, timingLoc, solarLoc, sensorLoc] =
    ["size", "scene", "timing", "solar", "sensor"].map(name => gl.getUniformLocation(program, name));
  return function draw(scene, timing, solar, sensor, skyId) {
    const bounds=canvas.getBoundingClientRect();
    const scale=Math.min(devicePixelRatio||1,2,780/Math.max(1,bounds.width,bounds.height));
    const width=Math.max(1,Math.round(bounds.width*scale)),height=Math.max(1,Math.round(bounds.height*scale));
    if(canvas.width!==width||canvas.height!==height){canvas.width=width;canvas.height=height}
    const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
    if (!w || !h) return;
    gl.viewport(0, 0, w, h);
    gl.uniform2f(sizeLoc, w, h);
    gl.uniform1f(bgLoc, skyId);
    gl.uniform4fv(sceneLoc, scene);
    gl.uniform4fv(timingLoc, timing);
    gl.uniform4fv(solarLoc, solar);
    gl.uniform4fv(sensorLoc, sensor);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
}
