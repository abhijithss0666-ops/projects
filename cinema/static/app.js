/**
 * FormFlux Cinema — WebGL2 real-time 6-world amphitheater engine.
 * Renders Bouquet, Rose, Butterfly, Watch, Cherry Tree, and Astronaut
 * simultaneously in one frame with an automated camera director,
 * Fire & Lightning dissolve intro, pedestal energy rings, and snowfall.
 */

const HEROES = [
  { id: 'bouquet',   label: 'Bouquet',     pos: [ 0.0, 1.30, -2.8] },
  { id: 'rose',      label: 'Rose',        pos: [-4.5, 0.70,  2.2] },
  { id: 'butterfly', label: 'Butterfly',   pos: [ 0.0, 0.65,  3.2] },
  { id: 'watch',     label: 'Watch',       pos: [ 4.5, 0.30,  2.2] },
  { id: 'cherry',    label: 'Cherry Tree', pos: [-5.0, 1.15, -2.2] },
  { id: 'astronaut', label: 'Astronaut',   pos: [ 5.0, 1.10, -2.2] },
];

const MOVIE_DURATION = 36.0;
const INTRO_DURATION = 3.8;
const SHOTS = [
  { t: 0.0,  sub: 'Act I · Opening',    main: 'Symphony of Six',   eye: [  0.0, 2.4, 19.5], target: [ 0.0, 1.00, -0.4], fov: 0.64 },
  { t: 4.8,  sub: 'Act II · Overview',  main: 'All Six Worlds',    eye: [  9.5, 5.6, 15.2], target: [ 0.0, 0.90, -0.4], fov: 0.60 },
  { t: 9.5,  sub: '01 · Center Throne', main: 'Rose Bouquet',      eye: [  0.9, 2.2,  3.6], target: [ 0.0, 1.35, -2.8], fov: 0.56 },
  { t: 13.8, sub: '02 · Front Left',    main: 'Crimson Rose',      eye: [ -6.2, 1.9,  7.4], target: [-4.5, 0.70,  2.2], fov: 0.56 },
  { t: 17.8, sub: '03 · Center Stage',  main: 'Morpho Butterfly',  eye: [ -1.4, 2.1,  8.2], target: [ 0.0, 0.65,  3.2], fov: 0.55 },
  { t: 21.8, sub: '04 · Front Right',   main: 'Rose Gold Watch',   eye: [  6.5, 1.3,  7.5], target: [ 4.5, 0.30,  2.2], fov: 0.56 },
  { t: 25.8, sub: '05 · Back Left',     main: 'Cherry Blossom',    eye: [ -7.8, 2.9,  4.0], target: [-5.0, 1.25, -2.2], fov: 0.58 },
  { t: 29.8, sub: '06 · Back Right',    main: 'Zero-G Astronaut',  eye: [  7.8, 2.7,  4.2], target: [ 5.0, 1.15, -2.2], fov: 0.56 },
  { t: 33.2, sub: 'Finale',             main: 'FormFlux Universe', eye: [ -1.8, 6.2, 18.8], target: [ 0.0, 0.85, -0.2], fov: 0.64 },
];

// ---------------------------------------------------------------------------
// GLSL Shader Sources (explicit non-overlapping attribute locations)
// ---------------------------------------------------------------------------

const SCENE_VS = `#version 300 es
precision highp float;
layout(location = 0) in vec3 aPos0;
layout(location = 1) in vec3 aDelta;
layout(location = 2) in vec3 aNormal;
layout(location = 3) in vec3 aColor;
layout(location = 4) in float aEmissive;
layout(location = 5) in vec4 aMeta; // x=partId, y=param, z=phase, w=epIdx

uniform mat4 uMVP;
uniform float uTime;
uniform float uBloom;

out vec3 vPos;
out vec3 vNormal;
out vec3 vColor;
out float vEmissive;
out vec4 vMeta;

void main() {
  vec3 pos = aPos0 + aDelta * uBloom;
  vec3 norm = aNormal;
  float part = aMeta.x;
  float param = aMeta.y;
  float phase = aMeta.z;
  float ep = aMeta.w;

  if (part < 0.5 && ep < 0.5) {
    pos.y += sin(uTime * 2.0 + phase) * 0.018 * pow(param, 2.0);
  } else if (part > 4.5 && part < 5.5) {
    float w = pow(param, 1.5);
    pos.x += sin(uTime * 2.7 - param * 5.0 + phase) * 0.065 * w;
    pos.z += cos(uTime * 2.2 - param * 4.5 + phase) * 0.045 * w;
  } else if (part > 9.5 && part < 10.5) {
    // Active butterfly wing flap
    pos.y += sin(uTime * 5.4) * 0.42 * phase * param * 0.95;
  } else if (part > 11.5 && part < 12.5) {
    pos.x += sin(uTime * 1.3 + phase) * 0.055;
    pos.y += cos(uTime * 1.6 + phase) * 0.025;
  } else if (part > 12.5 && part < 13.5) {
    pos.y += sin(uTime * 1.5) * 0.16;
  } else if (part > 13.5 && part < 14.5) {
    pos.y += sin(uTime * 1.8 + phase) * 0.024 * pow(param, 1.8);
  }

  if (ep < 3.5) {
    pos.y += sin(uTime * 1.15 + ep * 1.3) * 0.075;
  }

  vPos = pos;
  vNormal = norm;
  vColor = aColor;
  vEmissive = aEmissive;
  vMeta = aMeta;
  gl_Position = uMVP * vec4(pos, 1.0);
}`;

const SCENE_FS = `#version 300 es
precision highp float;
in vec3 vPos;
in vec3 vNormal;
in vec3 vColor;
in float vEmissive;
in vec4 vMeta;

uniform vec3 uEye;
uniform float uTime;
uniform float uReveal;
uniform float uFireAmt;
uniform float uFlashAmt;

out vec4 fragColor;

void main() {
  float stagger = vMeta.w * 0.065;
  float hNorm = clamp((vPos.y + 1.5) / 5.2, 0.0, 1.0);
  float wobble = sin(vPos.x * 2.8 + uTime * 3.8) * 0.055
               + cos(vPos.z * 2.9 - uTime * 3.2) * 0.055;
  float revealEdge = (uReveal * 1.55 - 0.16) - stagger;
  float distEdge = (hNorm + wobble) - revealEdge;

  if (uReveal < 0.999 && distEdge > 0.06) discard;

  vec3 N = normalize(vNormal);
  if (!gl_FrontFacing) N = -N;
  vec3 V = normalize(uEye - vPos);

  vec3 L1 = normalize(vec3(5.0, 9.0, 10.0));
  vec3 L2 = normalize(vec3(-8.0, 4.0, -6.0));
  vec3 LFire = normalize(vec3(sin(uTime * 4.0) * 2.0, -4.0, cos(uTime * 3.5) * 2.0));

  float d1 = max(dot(N, L1), 0.0);
  float d2 = max(dot(N, L2), 0.0) * 0.48;
  float flick = 0.78 + 0.22 * sin(uTime * 11.0) * cos(uTime * 7.5);
  float dFire = max(dot(N, LFire), 0.0) * uFireAmt * flick * 0.45;
  float spec = pow(max(dot(N, normalize(L1 + V)), 0.0), 34.0) * 0.28;
  float rim = pow(1.0 - max(dot(N, V), 0.0), 2.5);

  vec3 warm = vec3(1.0, 0.93, 0.82);
  vec3 fireCol = vec3(1.0, 0.46, 0.08);
  vec3 boltCol = vec3(0.42, 0.86, 1.0);

  float em = vEmissive;
  if (vMeta.x > 5.5 && vMeta.x < 6.5) {
    em = 0.7 + 1.2 * pow(0.5 + 0.5 * sin(vMeta.y * 38.0 - uTime * 5.0), 2.0);
  } else if (vMeta.x > 9.5 && vMeta.x < 10.5) {
    spec += pow(max(0.0, sin(vPos.x * 3.0 + uTime * 3.0)), 4.0) * 0.32;
  } else if (vMeta.x > 10.5 && vMeta.x < 11.5) {
    spec += pow(max(0.0, cos(vPos.x * 5.0 - uTime * 2.1)), 8.0) * 0.42;
  }

  vec3 lit = vColor * (0.28 + 0.78 * d1 * warm + d2 * vec3(0.75, 0.74, 1.0))
           + vColor * dFire * fireCol
           + fireCol * rim * 0.16 * uFireAmt * flick
           + boltCol * rim * (0.22 + uFlashAmt * 1.1)
           + warm * spec
           + vColor * em * 1.05;

  float alpha = 1.0;
  if (uReveal < 0.999) {
    alpha = smoothstep(0.06, -0.09, distEdge) * smoothstep(0.0, 0.10, uReveal);
    float band = smoothstep(0.06, -0.01, distEdge) * smoothstep(-0.24, -0.01, distEdge);
    float mixArc = 0.5 + 0.5 * sin(vPos.x * 9.0 + vPos.z * 8.0 + uTime * 17.0);
    vec3 edgeCol = mix(vec3(1.4, 0.5, 0.08), vec3(0.5, 1.1, 1.7), smoothstep(0.25, 0.85, mixArc));
    edgeCol = mix(edgeCol, vec3(1.8, 1.7, 1.5), pow(band, 3.0) * 0.8);
    lit += edgeCol * band * 2.0;
  }

  lit = lit / (lit + vec3(0.32)) * 1.24;
  fragColor = vec4(clamp(lit, 0.0, 1.0) * alpha, alpha);
}`;

const FLOOR_VS = `#version 300 es
precision highp float;
layout(location = 0) in vec2 aXZ;
uniform mat4 uMVP;
out vec2 vXZ;
void main() {
  vXZ = aXZ;
  gl_Position = uMVP * vec4(aXZ.x, -1.65, aXZ.y, 1.0);
}`;

const FLOOR_FS = `#version 300 es
precision highp float;
in vec2 vXZ;
uniform float uTime;
uniform float uFlashAmt;
uniform vec2 uPed[6];
out vec4 fragColor;

void main() {
  float r = length(vXZ);
  if (r > 13.5) discard;
  float ang = atan(vXZ.y, vXZ.x);

  float ring1 = exp(-pow((r - 7.6) * 5.0, 2.0)) * (0.55 + 0.45 * sin(ang * 12.0 + uTime * 1.2));
  float ring2 = exp(-pow((r - 4.0) * 7.0, 2.0)) * (0.4 + 0.6 * cos(ang * 8.0 - uTime * 0.9));
  float ring3 = exp(-pow((r - 10.6) * 3.5, 2.0)) * 0.3;

  vec3 col = vec3(0.06, 0.025, 0.08) * smoothstep(13.5, 2.0, r);
  col += mix(vec3(1.0, 0.45, 0.10), vec3(0.32, 0.80, 1.0), 0.5 + 0.5 * sin(ang * 3.0 + uTime * 0.7)) * ring1 * 0.75;
  col += vec3(1.0, 0.78, 0.38) * ring2 * 0.35;
  col += vec3(0.35, 0.72, 1.0) * (ring3 + ring1 * uFlashAmt * 0.9);

  for (int i = 0; i < 6; i++) {
    float d = length(vXZ - uPed[i]);
    float pRing = exp(-pow((d - 1.65) * 8.0, 2.0));
    float pPool = exp(-d * d * 0.48) * 0.35;
    vec3 pc = (i == 0 || i == 1) ? vec3(1.0, 0.45, 0.25) :
              (i == 2 || i == 5) ? vec3(0.30, 0.85, 1.0) :
              (i == 3)           ? vec3(1.0, 0.78, 0.35) :
                                   vec3(1.0, 0.62, 0.82);
    col += pc * (pRing * 0.78 + pPool);
  }

  float alpha = smoothstep(13.5, 8.2, r) * 0.85;
  fragColor = vec4(col * alpha, alpha);
}`;

const FIRE_VS = `#version 300 es
precision highp float;
layout(location = 0) in vec4 aSeed;
layout(location = 1) in vec4 aStyle;
uniform mat4 uMVP;
uniform float uTime;
uniform float uScale;
uniform float uBurst;
uniform float uFirePower;
out float vLife;
out float vPhase;
out float vKind;
out float vAlpha;

void main() {
  float life = fract(aSeed.z + uTime * aSeed.w);
  float ang = aSeed.x + uTime * (0.35 + 0.65 * uBurst) + life * 0.8;
  float r = aSeed.y + sin(uTime * 2.5 + aStyle.y + life * 5.0) * aStyle.z;
  float y = -1.6 + life * (4.4 + 2.4 * uBurst);
  vec4 clip = uMVP * vec4(r * cos(ang), y, r * sin(ang), 1.0);
  gl_Position = clip;
  float env = sin(life * 3.14159265);
  gl_PointSize = clamp(aStyle.x * (0.7 + 0.8 * env) * (1.0 + uBurst * 0.55) * uScale / max(1.6, clip.w), 3.0, 96.0);
  vLife = life;
  vPhase = aStyle.y + uTime * 2.4;
  vKind = aStyle.w;
  vAlpha = env * uFirePower * (0.48 + 0.55 * uBurst);
}`;

const FIRE_FS = `#version 300 es
precision highp float;
in float vLife;
in float vPhase;
in float vKind;
in float vAlpha;
out vec4 fragColor;

void main() {
  vec2 uv = gl_PointCoord - 0.5;
  uv.x += sin(uv.y * 9.0 + vPhase * 2.0) * 0.08;
  float d = length(vec2(uv.x * 1.2, uv.y * 0.92 + 0.06)) * 2.0;
  if (d > 1.0) discard;
  float c = pow(max(0.0, 1.0 - d), 1.8) * (0.75 + 0.25 * sin(uv.x * 12.0 + vPhase));
  vec3 fire = mix(vec3(1.0, 0.94, 0.68), vec3(1.0, 0.45, 0.08), smoothstep(0.0, 0.55, vLife));
  fire = mix(fire, vec3(0.75, 0.08, 0.04), smoothstep(0.45, 1.0, vLife));
  vec3 elec = mix(vec3(0.48, 0.92, 1.0), vec3(0.55, 0.28, 1.0), vLife);
  vec3 col = mix(fire, elec, vKind * (0.55 + 0.45 * sin(vPhase * 2.2)));
  float a = c * vAlpha * 0.46;
  fragColor = vec4(col * a, a);
}`;

// Explicit non-overlapping attribute locations for billboarded lightning ribbons.
const BOLT_VS = `#version 300 es
precision highp float;
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec3 aDir;
layout(location = 2) in float aSide;
layout(location = 3) in vec3 aStyle;
uniform mat4 uMVP;
uniform vec3 uEye;
out float vSide;
out float vAlpha;
out float vTint;

void main() {
  vec3 perp = cross(aDir, normalize(uEye - aPos));
  float len = length(perp);
  perp = len > 1e-4 ? perp / len : vec3(1.0, 0.0, 0.0);
  vSide = aSide;
  vAlpha = aStyle.y;
  vTint = aStyle.z;
  gl_Position = uMVP * vec4(aPos + perp * aSide * aStyle.x, 1.0);
}`;

const BOLT_FS = `#version 300 es
precision highp float;
in float vSide;
in float vAlpha;
in float vTint;
out vec4 fragColor;

void main() {
  float e = abs(vSide);
  float core = exp(-e * e * 22.0);
  float mid  = exp(-e * e * 5.0) * 0.75;
  float halo = pow(max(0.0, 1.0 - e), 2.1) * 0.36;
  vec3 col = vec3(1.0) * core * 1.5
           + mix(vec3(0.42, 0.88, 1.0), vec3(1.0, 0.65, 0.16), vTint) * mid
           + mix(vec3(0.46, 0.24, 1.0), vec3(1.0, 0.24, 0.04), vTint) * halo;
  fragColor = vec4(col * vAlpha, (core + mid + halo) * vAlpha);
}`;

const SNOW_VS = `#version 300 es
precision highp float;
layout(location = 0) in vec4 aSeed;
layout(location = 1) in vec4 aStyle;
uniform mat4 uMVP;
uniform float uTime;
uniform float uScale;
out float vRot;
out float vAlpha;
out float vHue;

void main() {
  float ang = aSeed.x + uTime * 0.06;
  float r = aSeed.y + aStyle.z * sin(uTime * 0.7 + aStyle.y);
  float y = mod(aSeed.z - uTime * aSeed.w + 2.5, 11.5) - 2.0;
  vec4 clip = uMVP * vec4(r * cos(ang), y, r * sin(ang), 1.0);
  gl_Position = clip;
  gl_PointSize = clamp(aStyle.x * uScale / max(1.8, clip.w), 3.0, 48.0);
  vRot = uTime * aStyle.w + aStyle.y;
  vAlpha = smoothstep(-2.0, -0.5, y) * (1.0 - smoothstep(8.2, 9.5, y)) * 0.86;
  vHue = fract(aStyle.y * 0.73);
}`;

const SNOW_FS = `#version 300 es
precision highp float;
in float vRot;
in float vAlpha;
in float vHue;
uniform sampler2D uTex;
uniform float uFlashAmt;
out vec4 fragColor;

void main() {
  vec2 uv = gl_PointCoord - 0.5;
  float c = cos(vRot);
  float s = sin(vRot);
  vec4 tex = texture(uTex, vec2(uv.x * c - uv.y * s, uv.x * s + uv.y * c) + 0.5);
  if (tex.a < 0.02) discard;
  vec3 col = vHue < 0.62 ? vec3(0.95, 0.98, 1.0)
           : vHue < 0.84 ? vec3(1.0, 0.76, 0.86)
           : vec3(1.0, 0.86, 0.52);
  col += vec3(0.32, 0.72, 1.0) * uFlashAmt * 0.45;
  fragColor = vec4(col * tex.a * vAlpha, tex.a * vAlpha);
}`;

// ---------------------------------------------------------------------------
// Math & WebGL2 Utilities
// ---------------------------------------------------------------------------

function createSeededRandom(seed) {
  let state = seed >>> 0;
  return () => {
    state = (state * 1664525 + 1013904223) >>> 0;
    return state / 4294967296;
  };
}

function perspective(fov, aspect, near, far) {
  const f = 1 / Math.tan(fov / 2);
  const nf = 1 / (near - far);
  return new Float32Array([
    f / aspect, 0, 0, 0,
    0, f, 0, 0,
    0, 0, (far + near) * nf, -1,
    0, 0, 2 * far * near * nf, 0,
  ]);
}

function lookAt(eye, target, up) {
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const norm = (a) => {
    const l = Math.hypot(a[0], a[1], a[2]) || 1;
    return [a[0] / l, a[1] / l, a[2] / l];
  };
  const cross = (a, b) => [
    a[1] * b[2] - a[2] * b[1],
    a[2] * b[0] - a[0] * b[2],
    a[0] * b[1] - a[1] * b[0],
  ];
  const z = norm(sub(eye, target));
  const x = norm(cross(up, z));
  const y = cross(z, x);
  return new Float32Array([
    x[0], y[0], z[0], 0,
    x[1], y[1], z[1], 0,
    x[2], y[2], z[2], 0,
    -(x[0] * eye[0] + x[1] * eye[1] + x[2] * eye[2]),
    -(y[0] * eye[0] + y[1] * eye[1] + y[2] * eye[2]),
    -(z[0] * eye[0] + z[1] * eye[1] + z[2] * eye[2]),
    1,
  ]);
}

function mulMat4(a, b) {
  const out = new Float32Array(16);
  for (let i = 0; i < 4; i++) {
    for (let j = 0; j < 4; j++) {
      out[j * 4 + i] =
        a[i] * b[j * 4] +
        a[4 + i] * b[j * 4 + 1] +
        a[8 + i] * b[j * 4 + 2] +
        a[12 + i] * b[j * 4 + 3];
    }
  }
  return out;
}

const easeInOutCubic = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

function compileShader(gl, type, source) {
  const shader = gl.createShader(type);
  gl.shaderSource(shader, source);
  gl.compileShader(shader);
  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
    throw new Error(`Shader compile failed: ${gl.getShaderInfoLog(shader)}`);
  }
  return shader;
}

function createProgram(gl, vsSource, fsSource) {
  const program = gl.createProgram();
  gl.attachShader(program, compileShader(gl, gl.VERTEX_SHADER, vsSource));
  gl.attachShader(program, compileShader(gl, gl.FRAGMENT_SHADER, fsSource));
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    throw new Error(`Program link failed: ${gl.getProgramInfoLog(program)}`);
  }
  return program;
}

function createSnowTexture(gl) {
  const size = 128;
  const off = document.createElement('canvas');
  off.width = off.height = size;
  const ctx = off.getContext('2d');
  ctx.translate(size / 2, size / 2);

  const grad = ctx.createRadialGradient(0, 0, 2, 0, 0, size / 2);
  grad.addColorStop(0, 'rgba(255,255,255,0.95)');
  grad.addColorStop(0.3, 'rgba(235,245,255,0.5)');
  grad.addColorStop(1, 'rgba(220,235,255,0)');
  ctx.fillStyle = grad;
  ctx.beginPath();
  ctx.arc(0, 0, size / 2, 0, Math.PI * 2);
  ctx.fill();

  ctx.strokeStyle = 'rgba(255,255,255,0.95)';
  ctx.lineCap = 'round';
  for (let i = 0; i < 6; i++) {
    ctx.save();
    ctx.rotate((i * Math.PI) / 3);
    ctx.lineWidth = 3.2;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(0, -48);
    ctx.stroke();
    ctx.lineWidth = 2.2;
    for (const [y, len] of [[-22, 13], [-36, 9]]) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(-len, y - len * 0.72);
      ctx.moveTo(0, y);
      ctx.lineTo(len, y - len * 0.72);
      ctx.stroke();
    }
    ctx.restore();
  }

  const tex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, off);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.generateMipmap(gl.TEXTURE_2D);
  return tex;
}

// ---------------------------------------------------------------------------
// Application Bootstrap
// ---------------------------------------------------------------------------

function init() {
  const canvas = document.getElementById('gl');
  const flashEl = document.getElementById('flash');
  const capEl = document.getElementById('caption');
  const capSubEl = document.getElementById('capSub');
  const capMainEl = document.getElementById('capMain');
  const progEl = document.getElementById('progress');
  const loaderEl = document.getElementById('loader');
  const modeBtn = document.getElementById('modeBtn');
  const playBtn = document.getElementById('playBtn');
  const barsBtn = document.getElementById('barsBtn');

  const gl = canvas.getContext('webgl2', { antialias: true, alpha: true });
  if (!gl) {
    loaderEl.querySelector('p').textContent = 'WebGL2 is not available in this browser.';
    return;
  }

  const sceneProg = createProgram(gl, SCENE_VS, SCENE_FS);
  const floorProg = createProgram(gl, FLOOR_VS, FLOOR_FS);
  const fireProg = createProgram(gl, FIRE_VS, FIRE_FS);
  const boltProg = createProgram(gl, BOLT_VS, BOLT_FS);
  const snowProg = createProgram(gl, SNOW_VS, SNOW_FS);

  const uniforms = {
    scene: {
      mvp: gl.getUniformLocation(sceneProg, 'uMVP'),
      time: gl.getUniformLocation(sceneProg, 'uTime'),
      bloom: gl.getUniformLocation(sceneProg, 'uBloom'),
      eye: gl.getUniformLocation(sceneProg, 'uEye'),
      reveal: gl.getUniformLocation(sceneProg, 'uReveal'),
      fireAmt: gl.getUniformLocation(sceneProg, 'uFireAmt'),
      flashAmt: gl.getUniformLocation(sceneProg, 'uFlashAmt'),
    },
    floor: {
      mvp: gl.getUniformLocation(floorProg, 'uMVP'),
      time: gl.getUniformLocation(floorProg, 'uTime'),
      flashAmt: gl.getUniformLocation(floorProg, 'uFlashAmt'),
      ped: gl.getUniformLocation(floorProg, 'uPed'),
    },
    fire: {
      mvp: gl.getUniformLocation(fireProg, 'uMVP'),
      time: gl.getUniformLocation(fireProg, 'uTime'),
      scale: gl.getUniformLocation(fireProg, 'uScale'),
      burst: gl.getUniformLocation(fireProg, 'uBurst'),
      power: gl.getUniformLocation(fireProg, 'uFirePower'),
    },
    bolt: {
      mvp: gl.getUniformLocation(boltProg, 'uMVP'),
      eye: gl.getUniformLocation(boltProg, 'uEye'),
    },
    snow: {
      mvp: gl.getUniformLocation(snowProg, 'uMVP'),
      time: gl.getUniformLocation(snowProg, 'uTime'),
      scale: gl.getUniformLocation(snowProg, 'uScale'),
      tex: gl.getUniformLocation(snowProg, 'uTex'),
      flashAmt: gl.getUniformLocation(snowProg, 'uFlashAmt'),
    },
  };

  // Scene VAO (all 6 sculptures merged into a single draw call)
  const sceneVAO = gl.createVertexArray();
  gl.bindVertexArray(sceneVAO);
  const sceneVBO = gl.createBuffer();
  const sceneIBO = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, sceneVBO);
  const SCENE_STRIDE = 17 * 4;
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, SCENE_STRIDE, 0);
  gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, SCENE_STRIDE, 12);
  gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 3, gl.FLOAT, false, SCENE_STRIDE, 24);
  gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 3, gl.FLOAT, false, SCENE_STRIDE, 36);
  gl.enableVertexAttribArray(4); gl.vertexAttribPointer(4, 1, gl.FLOAT, false, SCENE_STRIDE, 48);
  gl.enableVertexAttribArray(5); gl.vertexAttribPointer(5, 4, gl.FLOAT, false, SCENE_STRIDE, 52);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, sceneIBO);
  let sceneIndexCount = 0;

  // Obsidian arena floor
  const floorVAO = gl.createVertexArray();
  gl.bindVertexArray(floorVAO);
  const floorVBO = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, floorVBO);
  gl.bufferData(
    gl.ARRAY_BUFFER,
    new Float32Array([-14, -14, 14, -14, 14, 14, -14, -14, 14, 14, -14, 14]),
    gl.STATIC_DRAW
  );
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);

  // Fire & hybrid plasma particles
  const rand = createSeededRandom(9941);
  const FIRE_COUNT = 320;
  const fireSeeds = new Float32Array(FIRE_COUNT * 4);
  const fireStyles = new Float32Array(FIRE_COUNT * 4);
  for (let i = 0; i < FIRE_COUNT; i++) {
    const rim = rand() < 0.65;
    fireSeeds[i * 4 + 0] = rand() * Math.PI * 2;
    fireSeeds[i * 4 + 1] = rim ? 6.4 + rand() * 3.8 : 0.8 + rand() * 5.2;
    fireSeeds[i * 4 + 2] = rand();
    fireSeeds[i * 4 + 3] = 0.22 + rand() * 0.34;
    fireStyles[i * 4 + 0] = 52 + rand() * 72;
    fireStyles[i * 4 + 1] = rand() * Math.PI * 2;
    fireStyles[i * 4 + 2] = 0.25 + rand() * 0.65;
    fireStyles[i * 4 + 3] = rand() < 0.32 ? 1.0 : 0.0;
  }
  const fireVAO = gl.createVertexArray();
  gl.bindVertexArray(fireVAO);
  const fireVBO1 = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, fireVBO1);
  gl.bufferData(gl.ARRAY_BUFFER, fireSeeds, gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0);
  const fireVBO2 = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, fireVBO2);
  gl.bufferData(gl.ARRAY_BUFFER, fireStyles, gl.STATIC_DRAW);
  gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 0, 0);

  // Snowflakes, sakura petals, and golden stardust
  const SNOW_COUNT = 520;
  const snowSeeds = new Float32Array(SNOW_COUNT * 4);
  const snowStyles = new Float32Array(SNOW_COUNT * 4);
  for (let i = 0; i < SNOW_COUNT; i++) {
    snowSeeds[i * 4 + 0] = rand() * Math.PI * 2;
    snowSeeds[i * 4 + 1] = 1.0 + rand() * 11.5;
    snowSeeds[i * 4 + 2] = -2.0 + rand() * 11.5;
    snowSeeds[i * 4 + 3] = 0.42 + rand() * 0.72;
    snowStyles[i * 4 + 0] = 18 + rand() * 34;
    snowStyles[i * 4 + 1] = rand() * Math.PI * 2;
    snowStyles[i * 4 + 2] = 0.25 + rand() * 0.8;
    snowStyles[i * 4 + 3] = (rand() * 2 - 1) * 1.4;
  }
  const snowVAO = gl.createVertexArray();
  gl.bindVertexArray(snowVAO);
  const snowVBO1 = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, snowVBO1);
  gl.bufferData(gl.ARRAY_BUFFER, snowSeeds, gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0);
  const snowVBO2 = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, snowVBO2);
  gl.bufferData(gl.ARRAY_BUFFER, snowStyles, gl.STATIC_DRAW);
  gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 0, 0);
  const snowTex = createSnowTexture(gl);

  // Dynamic billboarded lightning ribbons
  const MAX_SEGS = 480;
  const boltVerts = new Float32Array(MAX_SEGS * 6 * 10);
  const boltVAO = gl.createVertexArray();
  gl.bindVertexArray(boltVAO);
  const boltVBO = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, boltVBO);
  gl.bufferData(gl.ARRAY_BUFFER, boltVerts.byteLength, gl.DYNAMIC_DRAW);
  const BOLT_STRIDE = 10 * 4;
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, BOLT_STRIDE, 0);
  gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, BOLT_STRIDE, 12);
  gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 1, gl.FLOAT, false, BOLT_STRIDE, 24);
  gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 3, gl.FLOAT, false, BOLT_STRIDE, 28);
  let boltVertCount = 0;

  const pedestalFlat = new Float32Array(HEROES.flatMap((h) => [h.pos[0], h.pos[2]]));

  // Runtime state
  const state = {
    playing: true,
    cinemaMode: true,
    fireOn: true,
    boltOn: true,
    snowOn: true,
    movieTime: 0.0,
    introTime: 0.0,
    simTime: 0.0,
    boltTimer: 0.0,
    flashAmt: 0.0,
    lastShotIdx: -1,
    freeAzim: 0.0,
    freeElev: 0.28,
    freeDist: 17.5,
    dragging: false,
    lx: 0,
    ly: 0,
  };

  function setCinemaMode(enabled) {
    state.cinemaMode = enabled;
    modeBtn.classList.toggle('active', enabled);
    modeBtn.textContent = enabled ? 'Cinema Cam' : 'Free Cam';
  }

  function jumpToShot(index) {
    const shot = SHOTS[index];
    if (!shot) return;
    state.movieTime = shot.t;
    state.lastShotIdx = -1;
    setCinemaMode(true);
    if (index === 0) {
      state.introTime = 0.0;
      state.flashAmt = 0.95;
    }
  }

  // Chapter buttons
  const chContainer = document.getElementById('chapters');
  const chBtns = SHOTS.map((_, i) => {
    const btn = document.createElement('button');
    btn.className = `ch-btn${i === 0 ? ' active' : ''}`;
    btn.textContent = i === 0 ? 'Intro' : i === 1 ? 'All 6' : i === SHOTS.length - 1 ? 'Finale' : HEROES[i - 2].label;
    btn.addEventListener('click', () => jumpToShot(i));
    chContainer.appendChild(btn);
    return btn;
  });

  // UI event bindings
  const bindToggle = (id, key, onLabel, offLabel) => {
    const btn = document.getElementById(id);
    btn.addEventListener('click', () => {
      state[key] = !state[key];
      btn.classList.toggle('active', state[key]);
      if (onLabel) btn.textContent = state[key] ? onLabel : offLabel;
    });
  };

  modeBtn.addEventListener('click', () => setCinemaMode(!state.cinemaMode));
  bindToggle('playBtn', 'playing', 'Playing', 'Paused');
  bindToggle('fireBtn', 'fireOn');
  bindToggle('boltBtn', 'boltOn');
  bindToggle('snowBtn', 'snowOn');
  barsBtn.addEventListener('click', () => {
    document.body.classList.toggle('no-bars');
    barsBtn.classList.toggle('active');
  });
  document.getElementById('replayBtn').addEventListener('click', () => jumpToShot(0));
  document.getElementById('timeline').addEventListener('click', (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    state.movieTime = Math.max(0, Math.min(MOVIE_DURATION, ((e.clientX - rect.left) / rect.width) * MOVIE_DURATION));
    state.lastShotIdx = -1;
    setCinemaMode(true);
  });

  // Pointer orbit controls
  canvas.addEventListener('pointerdown', (e) => {
    state.dragging = true;
    state.lx = e.clientX;
    state.ly = e.clientY;
    setCinemaMode(false);
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener('pointermove', (e) => {
    if (!state.dragging) return;
    state.freeAzim -= (e.clientX - state.lx) * 0.006;
    state.freeElev = Math.max(-0.2, Math.min(1.25, state.freeElev + (e.clientY - state.ly) * 0.006));
    state.lx = e.clientX;
    state.ly = e.clientY;
  });
  canvas.addEventListener('pointerup', () => { state.dragging = false; });
  canvas.addEventListener('wheel', (e) => {
    e.preventDefault();
    setCinemaMode(false);
    state.freeDist = Math.max(4.5, Math.min(28.0, state.freeDist * (1 + e.deltaY * 0.001)));
  }, { passive: false });

  // Keyboard shortcuts
  window.addEventListener('keydown', (e) => {
    if (e.code === 'Space') {
      e.preventDefault();
      playBtn.click();
    } else if (e.key === 'r' || e.key === 'R') {
      jumpToShot(0);
    } else if (e.key === 'c' || e.key === 'C') {
      setCinemaMode(!state.cinemaMode);
    } else if (e.key === 'l' || e.key === 'L') {
      barsBtn.click();
    } else if (e.key >= '1' && e.key <= '6') {
      jumpToShot(Number(e.key) + 1);
    }
  });

  // Lightning geometry builder
  function pushSegment(ax, ay, az, bx, by, bz, width, alpha, tint) {
    if (boltVertCount + 6 > MAX_SEGS * 6) return;
    let dx = bx - ax, dy = by - ay, dz = bz - az;
    const len = Math.hypot(dx, dy, dz) || 1;
    dx /= len; dy /= len; dz /= len;
    const verts = [
      [ax, ay, az, -1], [bx, by, bz, -1], [bx, by, bz, 1],
      [ax, ay, az, -1], [bx, by, bz, 1],  [ax, ay, az, 1],
    ];
    const base = boltVertCount * 10;
    for (let i = 0; i < 6; i++) {
      const o = base + i * 10;
      const v = verts[i];
      boltVerts[o + 0] = v[0]; boltVerts[o + 1] = v[1]; boltVerts[o + 2] = v[2];
      boltVerts[o + 3] = dx;   boltVerts[o + 4] = dy;   boltVerts[o + 5] = dz;
      boltVerts[o + 6] = v[3];
      boltVerts[o + 7] = width; boltVerts[o + 8] = alpha; boltVerts[o + 9] = tint;
    }
    boltVertCount += 6;
  }

  function addArc(a, b, width, alpha, tint, jitter = 0.55, steps = 12) {
    let prev = a;
    for (let i = 1; i <= steps; i++) {
      const t = i / steps;
      const j = Math.sin(t * Math.PI) * jitter;
      const cur = i === steps ? b : [
        a[0] + (b[0] - a[0]) * t + (Math.random() - 0.5) * j,
        a[1] + (b[1] - a[1]) * t + (Math.random() - 0.5) * j + Math.sin(t * Math.PI) * 0.55,
        a[2] + (b[2] - a[2]) * t + (Math.random() - 0.5) * j,
      ];
      pushSegment(prev[0], prev[1], prev[2], cur[0], cur[1], cur[2], width * (0.65 + 0.55 * Math.sin(t * Math.PI)), alpha, tint);
      prev = cur;
    }
  }

  function rebuildLightning(burst) {
    boltVertCount = 0;
    if (!state.boltOn) return;
    const links = [[4, 0], [0, 5], [1, 2], [2, 3], [4, 1], [5, 3]];
    const count = burst > 0.2 ? links.length : 3;
    for (let i = 0; i < count; i++) {
      const pair = links[(i + Math.floor(state.simTime * 2)) % links.length];
      addArc(HEROES[pair[0]].pos, HEROES[pair[1]].pos, 0.095 + 0.05 * burst, 0.65 + 0.35 * burst, i % 2 ? 0.85 : 0.0, 0.62, 11);
    }
    if (Math.random() < (burst > 0.2 ? 0.9 : 0.32)) {
      const hero = HEROES[Math.floor(Math.random() * HEROES.length)];
      addArc(
        [hero.pos[0] + (Math.random() - 0.5) * 2.0, 9.2, hero.pos[2] + (Math.random() - 0.5) * 2.0],
        [hero.pos[0], hero.pos[1] - 0.8, hero.pos[2]],
        0.16, 0.95, Math.random() < 0.35 ? 0.8 : 0.0, 0.95, 14
      );
      state.flashAmt = Math.min(1, Math.max(state.flashAmt, 0.42 + 0.45 * burst));
    }
    gl.bindBuffer(gl.ARRAY_BUFFER, boltVBO);
    gl.bufferSubData(gl.ARRAY_BUFFER, 0, boltVerts.subarray(0, boltVertCount * 10));
  }

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.floor(canvas.clientWidth * dpr);
    const h = Math.floor(canvas.clientHeight * dpr);
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
      gl.viewport(0, 0, w, h);
    }
  }

  function getCamera() {
    if (!state.cinemaMode) {
      return {
        eye: [
          state.freeDist * Math.cos(state.freeElev) * Math.sin(state.freeAzim),
          0.9 + state.freeDist * Math.sin(state.freeElev),
          state.freeDist * Math.cos(state.freeElev) * Math.cos(state.freeAzim),
        ],
        target: [0, 0.9, -0.2],
        fov: 0.62,
      };
    }

    let idx = 0;
    for (let i = 0; i < SHOTS.length; i++) {
      if (state.movieTime >= SHOTS[i].t) idx = i;
    }
    const current = SHOTS[idx];
    const next = SHOTS[(idx + 1) % SHOTS.length];
    const endT = idx === SHOTS.length - 1 ? MOVIE_DURATION : next.t;
    const t = easeInOutCubic(Math.max(0, Math.min(1, (state.movieTime - current.t) / Math.max(0.1, endT - current.t))));

    if (idx !== state.lastShotIdx) {
      state.lastShotIdx = idx;
      chBtns.forEach((b, i) => b.classList.toggle('active', i === idx));
      capSubEl.textContent = current.sub;
      capMainEl.textContent = current.main;
      capEl.classList.add('show');
      window.setTimeout(() => {
        if (state.lastShotIdx === idx) capEl.classList.remove('show');
      }, 2700);
    }

    const eye = lerp3(current.eye, next.eye, t);
    eye[0] += Math.sin(state.simTime * 0.5) * 0.35;
    return {
      eye,
      target: lerp3(current.target, next.target, t),
      fov: lerp(current.fov, next.fov, t),
    };
  }

  let lastTime = performance.now();
  function render(now) {
    const dt = Math.min((now - lastTime) / 1000, 0.05);
    lastTime = now;

    if (state.playing) {
      state.simTime += dt;
      state.introTime = Math.min(INTRO_DURATION, state.introTime + dt);
      if (state.cinemaMode) state.movieTime = (state.movieTime + dt) % MOVIE_DURATION;
    }
    progEl.style.width = `${((state.movieTime / MOVIE_DURATION) * 100).toFixed(2)}%`;

    const p = state.introTime / INTRO_DURATION;
    const reveal = p < 0.06 ? 0.0 : Math.min(1.0, Math.pow((p - 0.06) / 0.80, 0.82));
    const burst = p < 1.0 ? Math.sin(Math.min(1.0, p / 0.92) * Math.PI) * 1.15 : state.movieTime > 33.2 ? 0.55 : 0.0;

    state.boltTimer -= dt;
    if (state.boltTimer <= 0) {
      rebuildLightning(burst);
      state.boltTimer = burst > 0.2 ? 0.065 : 0.095;
    }
    state.flashAmt = Math.max(0, state.flashAmt - dt * 3.2);
    flashEl.style.opacity = (state.flashAmt * (state.boltOn ? 0.55 : 0.0)).toFixed(3);

    resize();
    const cam = getCamera();
    const mvp = mulMat4(
      perspective(cam.fov, canvas.width / Math.max(1, canvas.height), 0.1, 120),
      lookAt(cam.eye, cam.target, [0, 1, 0])
    );
    const ptScale = canvas.height * 0.011;
    const bloomAnim = 0.94 + Math.sin(state.simTime * 1.15) * 0.16;

    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);

    // 1. Obsidian stage & glowing pedestals
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.enable(gl.DEPTH_TEST);
    gl.depthMask(false);
    gl.useProgram(floorProg);
    gl.uniformMatrix4fv(uniforms.floor.mvp, false, mvp);
    gl.uniform1f(uniforms.floor.time, state.simTime);
    gl.uniform1f(uniforms.floor.flashAmt, state.flashAmt * (state.boltOn ? 1 : 0));
    gl.uniform2fv(uniforms.floor.ped, pedestalFlat);
    gl.bindVertexArray(floorVAO);
    gl.drawArrays(gl.TRIANGLES, 0, 6);

    // 2. All 6 sculptures simultaneously in one frame
    if (sceneIndexCount > 0 && reveal > 0.001) {
      if (reveal < 0.999) {
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      } else {
        gl.disable(gl.BLEND);
      }
      gl.enable(gl.DEPTH_TEST);
      gl.depthMask(true);
      gl.useProgram(sceneProg);
      gl.uniformMatrix4fv(uniforms.scene.mvp, false, mvp);
      gl.uniform1f(uniforms.scene.time, state.simTime);
      gl.uniform1f(uniforms.scene.bloom, bloomAnim);
      gl.uniform3fv(uniforms.scene.eye, cam.eye);
      gl.uniform1f(uniforms.scene.reveal, reveal);
      gl.uniform1f(uniforms.scene.fireAmt, (state.fireOn ? 1.0 : 0.0) + burst * 0.7);
      gl.uniform1f(uniforms.scene.flashAmt, state.flashAmt * (state.boltOn ? 1 : 0));
      gl.bindVertexArray(sceneVAO);
      gl.drawElements(gl.TRIANGLES, sceneIndexCount, gl.UNSIGNED_INT, 0);
    }

    // 3. Fire & hybrid plasma vortex
    if (state.fireOn) {
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE);
      gl.enable(gl.DEPTH_TEST);
      gl.depthMask(false);
      gl.useProgram(fireProg);
      gl.uniformMatrix4fv(uniforms.fire.mvp, false, mvp);
      gl.uniform1f(uniforms.fire.time, state.simTime);
      gl.uniform1f(uniforms.fire.scale, ptScale);
      gl.uniform1f(uniforms.fire.burst, burst);
      gl.uniform1f(uniforms.fire.power, 1.0);
      gl.bindVertexArray(fireVAO);
      gl.drawArrays(gl.POINTS, 0, FIRE_COUNT);
    }

    // 4. Billboarded 3D lightning arcs
    if (state.boltOn && boltVertCount > 0) {
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE);
      gl.enable(gl.DEPTH_TEST);
      gl.depthMask(false);
      gl.useProgram(boltProg);
      gl.uniformMatrix4fv(uniforms.bolt.mvp, false, mvp);
      gl.uniform3fv(uniforms.bolt.eye, cam.eye);
      gl.bindVertexArray(boltVAO);
      gl.drawArrays(gl.TRIANGLES, 0, boltVertCount);
    }

    // 5. Drifting snowflakes, sakura petals, and golden stardust
    if (state.snowOn) {
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.enable(gl.DEPTH_TEST);
      gl.depthMask(false);
      gl.useProgram(snowProg);
      gl.uniformMatrix4fv(uniforms.snow.mvp, false, mvp);
      gl.uniform1f(uniforms.snow.time, state.simTime);
      gl.uniform1f(uniforms.snow.scale, ptScale);
      gl.uniform1f(uniforms.snow.flashAmt, state.flashAmt * (state.boltOn ? 1 : 0));
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, snowTex);
      gl.uniform1i(uniforms.snow.tex, 0);
      gl.bindVertexArray(snowVAO);
      gl.drawArrays(gl.POINTS, 0, SNOW_COUNT);
    }

    gl.depthMask(true);
    requestAnimationFrame(render);
  }

  fetch('/api/all_episodes')
    .then((res) => {
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return res.arrayBuffer();
    })
    .then((buffer) => {
      const counts = new Uint32Array(buffer, 0, 2);
      const vertexCount = counts[0];
      const indexCount = counts[1];
      const verts = new Float32Array(buffer, 8, vertexCount * 17);
      const indices = new Uint32Array(buffer, 8 + vertexCount * 17 * 4, indexCount);

      gl.bindVertexArray(sceneVAO);
      gl.bindBuffer(gl.ARRAY_BUFFER, sceneVBO);
      gl.bufferData(gl.ARRAY_BUFFER, verts, gl.STATIC_DRAW);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, sceneIBO);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, indices, gl.STATIC_DRAW);
      sceneIndexCount = indexCount;

      loaderEl.classList.add('hide');
      state.introTime = 0.0;
      state.flashAmt = 0.95;
      requestAnimationFrame(render);
    })
    .catch((err) => {
      loaderEl.querySelector('p').textContent = `Failed to load 3D scene: ${err.message}`;
    });
}

init();
