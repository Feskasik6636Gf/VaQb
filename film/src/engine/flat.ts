// FLAT-ОБЛИК ПЕРСОНАЖЕЙ (как charforge «flat»): двухтоновая заливка того же оттенка, белая полоска-блик,
// тёмно-синий контур постоянной толщины, рисованные пряди на волосах, полоски на одежде.
// Свет задан в пространстве камеры (слева-сверху-спереди): персонаж выглядит «нарисованным» с любой точки.
import * as THREE from 'three';

export const CHAR = {tint: new THREE.Color(1, 1, 1)};
export const INK2 = '#1E1B38';
const L_VIEW = new THREE.Vector3(-0.55, 0.42, 0.72).normalize();
const G_VIEW = new THREE.Vector3(-0.70, 0.65, 0.25).normalize();

const VS = /* glsl */ `
varying vec3 vN; varying vec3 vV; varying vec2 vUv; varying vec3 vObj;
#include <common>
#include <skinning_pars_vertex>
void main(){
  #include <beginnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <skinning_vertex>
  vUv = uv; vObj = position;
  vec4 mv = modelViewMatrix * vec4(transformed, 1.0);
  vV = -mv.xyz; vN = normalize(normalMatrix * objectNormal);
  gl_Position = projectionMatrix * mv;
}`;

const FS = /* glsl */ `
uniform vec3 uBase, uTint, uStripe, uL, uG, uSTint, uC2, uBMin, uBMax;
uniform float uThr, uGloss, uStrokes, uDen, uStripeF, uStripeOn, uShade, uPat, uPF, uPW, uAxis, uSeed, uTintK, uGW;
uniform sampler2D uMap;
varying vec3 vN; varying vec3 vV; varying vec2 vUv; varying vec3 vObj;
vec3 toS(vec3 c){ return pow(max(c, 0.0), vec3(1.0 / 2.2)); }
vec3 toL(vec3 c){ return pow(max(c, 0.0), vec3(2.2)); }
float h1(float x){ return fract(sin(x * 127.1) * 43758.5453); }
float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p){ return 0.62 * vn(p) + 0.38 * vn(p * 2.03 + 7.1); }
void main(){
  vec3 n = normalize(vN); if (!gl_FrontFacing) n = -n;
  vec3 v = normalize(vV);
  vec3 base = uBase;
  // узоры charforge: 1 полоски (Generated Z), 2 пряди (волна по UV.x), 3 рубчик (UV), 4 лицо-картинка
  if (uPat > 0.5 && uPat < 1.5) {
    float gz = clamp((vObj.y - uBMin.y) / max(uBMax.y - uBMin.y, 1e-5), 0.0, 1.0);
    float s = fract(gz * uPF); float aa = fwidth(gz * uPF) * 0.8;
    base = mix(base, uC2, smoothstep(uPW - aa, uPW + aa, s));
  } else if (uPat > 1.5 && uPat < 2.5) {
    vec2 p = vUv * vec2(1.0, 0.25) * uPF;
    float n = p.x * 20.0 + 1.2 * (fbm(p * 1.2 * 2.0) * 2.0 - 1.0) * 3.0 + uSeed;
    float w = 0.5 + 0.5 * sin(n - 1.5708);
    float aa = fwidth(w) * 0.6;
    base = mix(base, uC2, smoothstep(0.955 - aa, 0.999, w));
  } else if (uPat > 2.5 && uPat < 3.5) {
    float x = (uAxis < 0.5 ? vUv.x : vUv.y) * uPF;
    float pp = abs(fract(x * 0.5 + 0.5) * 2.0 - 1.0) * 0.5; // pingpong 0..0.5
    base = mix(base, uC2, 1.0 - smoothstep(uPW * 0.4, uPW, pp));
  } else if (uPat > 3.5) {
    vec4 fc = texture2D(uMap, vUv);
    base = mix(base, fc.rgb, fc.a);
  }
  if (uStripeOn > 0.5) {
    float s = fract(vObj.y * uStripeF);
    float aa = fwidth(vObj.y * uStripeF) * 1.2;
    float m = smoothstep(0.5 - aa, 0.5 + aa, s) * (1.0 - smoothstep(1.0 - aa, 1.0, s));
    base = mix(base, uStripe, m);
  }
  // тень: тот же оттенок, темнее (×0,84 по яркости), чуть насыщеннее и холоднее
  // тень как в charforge: base × mix(1, ShadowTint, k) → HSV: насыщенность ×1,06, яркость ×0,84
  vec3 bt = base * mix(vec3(1.0), uSTint, uTintK);
  vec3 bs = toS(bt);
  float mxc = max(bs.r, max(bs.g, bs.b)), mnc = min(bs.r, min(bs.g, bs.b));
  vec3 sh = bs;
  if (mxc > 1e-4) { vec3 hue = (bs - mnc) / max(mxc - mnc, 1e-4); float sat = clamp((mxc - mnc) / mxc * 1.06, 0.0, 1.0);
    sh = mxc * mix(vec3(1.0), hue, sat) * uShade; }
  vec3 shadow = toL(sh);
  float lum = dot(toS(base), vec3(0.299, 0.587, 0.114));
  float ndl = dot(n, uL);
  float w = fwidth(ndl) * 0.75 + 0.006;
  float lit = smoothstep(uThr - w, uThr + w, ndl);
  vec3 col = mix(shadow, base, lit);
  // рисованные пряди: тонкие тёмные линии вдоль пряди (uv.x — поперёк, uv.y — вдоль)
  if (uStrokes > 0.0) {
    float x = vUv.x * uDen + 0.35 * sin(vUv.y * 5.0 + floor(vUv.x * uDen) * 1.7);
    float id = floor(x);
    float f = abs(fract(x) - 0.5);
    float aa = fwidth(x) * 1.0 + 0.02;
    float line = 1.0 - smoothstep(0.035, 0.035 + aa, f);
    float y0 = 0.12 + 0.25 * h1(id), y1 = 0.55 + 0.4 * h1(id + 9.0);
    line *= smoothstep(y0, y0 + 0.05, vUv.y) * (1.0 - smoothstep(y1 - 0.05, y1, vUv.y));
    line *= step(0.35, h1(id + 3.0));
    col *= 1.0 - uStrokes * line * 0.45;
  }
  // блик: полоса «Facing» у края, только со стороны света, только на освещённой части
  float fc = 1.0 - abs(dot(n, v));
  float band = smoothstep(0.14, 0.17, fc) * (1.0 - smoothstep(0.31, 0.34, fc));
  float side = smoothstep(0.20, 0.50, dot(n, uG));
  float g = band * side * lit * uGloss * min(lum * 2.5 + 0.25, 1.0);
  col = mix(col, mix(base, vec3(1.0), uGW), g);
  col *= uTint;
  gl_FragColor = vec4(col, 1.0);
  #include <colorspace_fragment>
}`;

export type FlatOpts = {gloss?: number; strokes?: number; den?: number; stripe?: string; stripeF?: number; thr?: number; shade?: number;
  // узоры charforge (модели из Blender)
  pat?: 0 | 1 | 2 | 3 | 4; c2?: string | number[]; pf?: number; pw?: number; axis?: 0 | 1; seed?: number; bmin?: number[]; bmax?: number[];
  stint?: number[]; tintK?: number; map?: THREE.Texture | null; key?: string};
const cache = new Map<string, THREE.ShaderMaterial>();
export const flat = (color: string | number[], o: FlatOpts = {}) => {
  const col = Array.isArray(color) ? new THREE.Color(color[0], color[1], color[2]) : new THREE.Color(color);
  const k = `${color}|${JSON.stringify({...o, map: o.map ? o.map.uuid : null})}`;
  if (!cache.has(k)) {
    const m = new THREE.ShaderMaterial({
      vertexShader: VS, fragmentShader: FS,
      uniforms: {
        uBase: {value: col}, uTint: {value: CHAR.tint},
        uStripe: {value: o.stripe ? new THREE.Color(o.stripe) : col.clone()}, uStripeOn: {value: o.stripe ? 1 : 0}, uStripeF: {value: o.stripeF ?? 9},
        uL: {value: L_VIEW}, uG: {value: G_VIEW}, uThr: {value: o.thr ?? 0.04}, uGloss: {value: o.gloss ?? 0.78},
        uStrokes: {value: o.strokes ?? 0}, uDen: {value: o.den ?? 7}, uShade: {value: o.shade ?? 0.84},
        uPat: {value: o.pat ?? 0}, uC2: {value: Array.isArray(o.c2) ? new THREE.Color(o.c2[0], o.c2[1], o.c2[2]) : new THREE.Color((o.c2 as string | undefined) ?? col)},
        uPF: {value: o.pf ?? 7}, uPW: {value: o.pw ?? 0.5}, uAxis: {value: o.axis ?? 0}, uSeed: {value: o.seed ?? 0},
        uBMin: {value: new THREE.Vector3(...((o.bmin ?? [0, 0, 0]) as [number, number, number]))}, uBMax: {value: new THREE.Vector3(...((o.bmax ?? [1, 1, 1]) as [number, number, number]))},
        uSTint: {value: new THREE.Color(...((o.stint ?? [0.70, 0.72, 0.88]) as [number, number, number]))}, uTintK: {value: o.tintK ?? 0.35},
        uGW: {value: 1.0}, uMap: {value: o.map ?? null},
      },
    });
    m.extensions = {derivatives: true} as any;
    m.userData.flat = true;
    cache.set(k, m);
  }
  return cache.get(k)!;
};

// контур: обратная оболочка, выдавленная по нормали в пространстве камеры → одинаковая толщина у всех частей
const OVS = /* glsl */ `
uniform float uW;
#include <common>
#include <skinning_pars_vertex>
void main(){
  #include <beginnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <skinning_vertex>
  vec4 mv = modelViewMatrix * vec4(transformed, 1.0);
  vec3 n = normalize(normalMatrix * objectNormal);
  float d = max(-mv.z, 0.1);
  mv.xyz += n * uW * mix(1.0, d / 3.0, 0.6);
  gl_Position = projectionMatrix * mv;
}`;
const OFS = /* glsl */ `
uniform vec3 uC;
void main(){ gl_FragColor = vec4(uC, 1.0);
  #include <colorspace_fragment>
}`;
const ocache = new Map<number, THREE.ShaderMaterial>();
export const ink = (w = 0.0062) => {
  if (!ocache.has(w)) ocache.set(w, new THREE.ShaderMaterial({vertexShader: OVS, fragmentShader: OFS, side: THREE.BackSide,
    uniforms: {uW: {value: w}, uC: {value: new THREE.Color(INK2)}}}));
  ocache.get(w)!.userData.flat = true;
  return ocache.get(w)!;
};

// ---------- геометрия ----------
const spow = (x: number, e: number) => Math.sign(x) * Math.pow(Math.abs(x), e);
// скруглённый «кирпичик» (суперэллипсоид): корпус, обувь
export const superEllipsoid = (a: number, b: number, c: number, eh = 0.35, ev = 0.35, nu = 40, nv = 24) => {
  const pos: number[] = [], uv: number[] = [], idx: number[] = [];
  for (let j = 0; j <= nv; j++) {
    const vv = -Math.PI / 2 + (Math.PI * j) / nv;
    for (let i = 0; i <= nu; i++) {
      const uu = -Math.PI + (2 * Math.PI * i) / nu;
      const cv = spow(Math.cos(vv), ev), sv = spow(Math.sin(vv), ev);
      pos.push(a * cv * spow(Math.sin(uu), eh), c * sv, b * cv * spow(Math.cos(uu), eh));
      uv.push(i / nu, j / nv);
    }
  }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
    const p = j * (nu + 1) + i, q = p + nu + 1;
    idx.push(p, p + 1, q, p + 1, q + 1, q);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
};

// голова: эллипсоид, нижняя половина чуть уже («яйцо»)
export type HeadF = {R: number; Ry: number; Rz: number; egg: number};
export const HEAD: HeadF = {R: 0.155, Ry: 0.162, Rz: 0.152, egg: 0.1};
const D2R = Math.PI / 180;
// az: 0 — лицо (+z), +90 — левый бок персонажа (+x); el: 90 — макушка
export const hp = (az: number, el: number, s = 1, h: HeadF = HEAD): THREE.Vector3 => {
  const a = az * D2R, e = el * D2R;
  const dx = Math.sin(a) * Math.cos(e), dy = Math.sin(e), dz = Math.cos(a) * Math.cos(e);
  const k = 1 - h.egg * Math.pow(Math.max(0, -dy), 2);
  return new THREE.Vector3(dx * h.R * k * s, dy * h.Ry * s, dz * h.Rz * k * s);
};
export const headGeo = (h: HeadF = HEAD, nu = 48, nv = 32) => {
  const g = new THREE.SphereGeometry(1, nu, nv);
  const p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i);
    const k = 1 - h.egg * Math.pow(Math.max(0, -y), 2);
    p.setXYZ(i, p.getX(i) * h.R * k, y * h.Ry, p.getZ(i) * h.Rz * k);
  }
  g.computeVertexNormals();
  return g;
};

// линия роста волос: высота края (в градусах) по азимуту — спереди / сбоку / сзади
export const hl = (front: number, side: number, back: number, k = 1.4) => (az: number) => {
  const w = (1 + Math.cos(az * D2R)) / 2;
  return w < 0.5 ? back + (side - back) * Math.pow(Math.min(1, 2 * w), k) : side + (front - side) * Math.pow((w - 0.5) * 2, k);
};

// «шлем» волос: замкнутая оболочка от линии low(az) до макушки; s(az, el) — толщина-объём
export const capGeo = (low: (az: number) => number, sOut: (az: number, el: number) => number, sIn = 0.97, nAz = 120, nEl = 18,
  high?: (az: number) => number) => {
  const pos: number[] = [], uv: number[] = [], idx: number[] = [];
  const rows = nEl, n = nAz;
  const pt = (layer: number) => {
    for (let r = 0; r < rows; r++) for (let c = 0; c <= n; c++) {
      const az = -180 + (360 * c) / n;
      const lo = low(az);
      const hi = high ? high(az) : 88;
      const el = lo + ((hi - lo) * r) / (rows - 1);
      const s = layer === 0 ? sOut(az, el) : sIn;
      const p = hp(az, el, s);
      pos.push(p.x, p.y, p.z);
      uv.push(c / n * 1.0, r / (rows - 1));
    }
  };
  pt(0); pt(1);
  const W = n + 1, off = rows * W;
  for (let r = 0; r < rows - 1; r++) for (let c = 0; c < n; c++) {
    const a = r * W + c, b = a + 1, d = a + W, e = d + 1;
    idx.push(a, b, e, a, e, d);
    idx.push(off + a, off + e, off + b, off + a, off + d, off + e);
  }
  for (let c = 0; c < n; c++) { const a = c, b = c + 1; idx.push(a, off + a, off + b, a, off + b, b); }
  if (high) {   // верхний край кольца (отворот шапки)
    for (let c = 0; c < n; c++) { const a = (rows - 1) * W + c, b = a + 1; idx.push(a, off + b, off + a, a, b, off + b); }
  } else {      // макушка
    const top = pos.length / 3; const tp = hp(0, 90, sOut(0, 90)); pos.push(tp.x, tp.y, tp.z); uv.push(0.5, 1);
    for (let c = 0; c < n; c++) { const a = (rows - 1) * W + c; idx.push(a, a + 1, top); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
};

// прядь-«перо»: широкая плоская лента по голове от (az0, el0) к (az1, el1)
export type Clump = {az0: number; el0: number; az1: number; el1: number; width?: number; s?: number; lift?: number; tipOut?: number;
  thick?: number; sway?: number; ease?: number; drop?: number; n?: number; tipW?: number};
export const clumpGeo = (cl: Clump, hat?: {line: (az: number) => number; s: number}) => {
  const {az0, el0, az1, el1, width = 0.4, s = 1.06, lift = 0.03, tipOut = 0.06, thick = 0.3, sway = 0, ease = 1, drop = 0, n = 22, tipW = 0.02} = cl;
  const spine: THREE.Vector3[] = [], wd: number[] = [];
  for (let i = 0; i < n; i++) {
    const t = i / (n - 1), te = Math.pow(t, ease);
    const az = az0 + (az1 - az0) * te, el = el0 + (el1 - el0) * te;
    let sc = s + lift * Math.sin(Math.PI * t) + tipOut * t * t * t;
    sc = Math.max(sc, 1.035 + thick * width * 0.18);
    if (hat && el > hat.line(az) - 4) sc = Math.min(sc, hat.s - 0.06);
    spine.push(hp(az, el, sc));
    wd.push(width * HEAD.R * Math.pow(1 - t, 0.8) + tipW * HEAD.R);
  }
  if (drop > 0) {
    const last = spine[spine.length - 1].clone();
    const out = new THREE.Vector3(last.x, 0, last.z).normalize();
    const m = Math.round(n * 1.2);
    const w0 = width * HEAD.R * 0.75;
    for (let i = 1; i <= m; i++) {
      const k = i / m;
      spine.push(last.clone().add(new THREE.Vector3(0, -drop * k, 0)).addScaledVector(out, 0.012 * k));
      wd.push(w0 * Math.pow(1 - k, 0.7) + tipW * HEAD.R);
    }
    for (let i = 0; i < n; i++) wd[i] = width * HEAD.R * (1 - 0.25 * (i / (n - 1)));
  }
  const N = spine.length, ring = 10;
  const pos: number[] = [], uv: number[] = [], idx: number[] = [];
  for (let i = 0; i < N; i++) {
    const p = spine[i];
    const tan = spine[Math.min(N - 1, i + 1)].clone().sub(spine[Math.max(0, i - 1)]).normalize();
    let nrm = new THREE.Vector3(p.x / HEAD.R, p.y / HEAD.Ry, p.z / HEAD.Rz).normalize();
    if (p.y < -HEAD.Ry * 0.6) nrm = nrm.lerp(new THREE.Vector3(p.x, 0, p.z).normalize(), Math.min(1, (-p.y / HEAD.Ry - 0.6) / 0.6)).normalize();
    const side = new THREE.Vector3().crossVectors(nrm, tan).normalize();
    const up = new THREE.Vector3().crossVectors(tan, side).normalize();
    const sw = sway ? Math.sin(Math.PI * (i / (N - 1))) * sway * HEAD.R : 0;
    for (let r = 0; r <= ring; r++) {
      const a = (r / ring) * Math.PI * 2;
      const q = p.clone().addScaledVector(side, Math.cos(a) * wd[i] + sw).addScaledVector(up, Math.sin(a) * wd[i] * thick);
      pos.push(q.x, q.y, q.z);
      uv.push(r / ring, i / (N - 1));
    }
  }
  for (let i = 0; i < N - 1; i++) for (let r = 0; r < ring; r++) {
    const a = i * (ring + 1) + r, b = a + 1, c = a + ring + 1, d = c + 1;
    idx.push(a, b, c, b, d, c);
  }
  // корень закрыт веером
  const c0 = pos.length / 3; pos.push(spine[0].x, spine[0].y, spine[0].z); uv.push(0.5, 0);
  for (let r = 0; r < ring; r++) idx.push(c0, r + 1, r);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
};

export const merge = (gs: THREE.BufferGeometry[]) => {
  const pos: number[] = [], uv: number[] = [], nrm: number[] = [], idx: number[] = [];
  let off = 0;
  for (const g of gs) {
    const p = g.attributes.position.array, u = g.attributes.uv.array, nn = g.attributes.normal.array;
    for (let i = 0; i < p.length; i++) { pos.push(p[i]); nrm.push(nn[i]); }
    for (let i = 0; i < u.length; i++) uv.push(u[i]);
    const ix = g.index!.array;
    for (let i = 0; i < ix.length; i++) idx.push(ix[i] + off);
    off += g.attributes.position.count;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
};

// детерминированный шум для прядей
export const jit = (seed: number) => { let s = (seed * 2654435761) >>> 0 || 1; return (a: number) => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return (s / 4294967296 * 2 - 1) * a; }; };
