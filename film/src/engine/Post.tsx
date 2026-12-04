// ЭТАЛОН «2D в 3D»: постобработка кадра. Подключается в Stage автоматически.
// Проходы: 1) цвет+глубина, 2) нормали (без спрайтов), 3) яркое → размытие (свечение/bloom, 2 уровня),
// 4) итог: кистевая обводка по глубине и нормалям (переменная толщина), штриховка в тенях, бумажное зерно,
//    размытие заднего плана (DOF по глубине), свечение, хроматика у краёв, виньетка, плёночное зерно.
// Цифры — references/style.md §Рисованность; автопроверка — tools/look_check.py (доля пикселей обводки и т. д.).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {useFrame, useThree} from '@react-three/fiber';

// сдвиг кадра за 1 кадр (пишет Rig в Stage) — для смаза движения при пролётах камеры
export const MB = {x: 0, y: 0, z: 0};
export type PostOpts = {focus: number; mblur?: number; dof?: number; bloom?: number; ink?: number; hatch?: number; grain?: number; chroma?: number; vignette?: number; expo?: number; charInk?: number; t: number};

const VS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

const BRIGHT = `uniform sampler2D tColor, tNeon; uniform float thr, soft; varying vec2 vUv;
void main(){ vec3 c = texture2D(tColor, vUv).rgb; float l = max(c.r, max(c.g, c.b));
  float k = smoothstep(thr, thr + 0.12, l); vec4 n = texture2D(tNeon, vUv); gl_FragColor = vec4(n.rgb * 1.1 + c * k * soft * 0.55, 1.0); }`;

const BLUR = `uniform sampler2D tIn; uniform vec2 dir; varying vec2 vUv;
void main(){ vec3 s = texture2D(tIn, vUv).rgb * 0.227027;
  s += texture2D(tIn, vUv + dir * 1.3846).rgb * 0.316216; s += texture2D(tIn, vUv - dir * 1.3846).rgb * 0.316216;
  s += texture2D(tIn, vUv + dir * 3.2308).rgb * 0.070270; s += texture2D(tIn, vUv - dir * 3.2308).rgb * 0.070270;
  gl_FragColor = vec4(s, 1.0); }`;

const FINAL = `
uniform sampler2D tColor, tDepth, tNormal, tBloomA, tBloomB, tNeon, tMask;
uniform float charInk, soft;
uniform vec3 mb;
uniform vec2 res; uniform vec3 lightV; uniform float near, far, focus, dofAmt, bloomAmt, inkAmt, hatchAmt, grainAmt, chromaAmt, vigAmt, time, expo;
varying vec2 vUv;
float lin(float d){ float z = d * 2.0 - 1.0; return (2.0 * near * far) / (far + near - z * (far - near)); }
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y); }
float D(vec2 uv){ return lin(texture2D(tDepth, uv).r); }
vec3 N(vec2 uv){ return texture2D(tNormal, uv).rgb * 2.0 - 1.0; }
void main(){
  vec2 px = 1.0 / res;
  float d0 = D(vUv);
  // --- DOF: радиус размытия растёт с удалением от фокуса (только задний и очень близкий план)
  float coc = clamp(abs(d0 - focus) / (focus * 1.4) - 0.12, 0.0, 1.0) * dofAmt;
  vec3 col = vec3(0.0); float wsum = 0.0;
  for (int i = 0; i < 12; i++) {
    float a = float(i) * 2.39996; float r = sqrt(float(i) / 12.0);
    vec2 o = vec2(cos(a), sin(a)) * r * coc * 4.0 * px * res.y / 1080.0;
    col += texture2D(tColor, vUv + o).rgb; wsum += 1.0;
  }
  col /= wsum;
  // --- смаз движения камеры (пролёты): вдоль сдвига кадра + радиально при резком наезде; медленный дрейф не трогаем
  vec2 mv = (mb.xy + (vUv - 0.5) * clamp(mb.z, -0.12, 0.12)) * 0.55;   // «затвор» 0,55 кадра
  float ml = length(mv);
  if (ml > 0.06) mv *= 0.06 / ml;                                        // не длиннее 6 % кадра
  float mlen = length(mv * res);
  if (mlen > 4.0) {
    vec3 acc = vec3(0.0); float jit = hash(vUv * res + time) - 0.5;      // сдвиг по пикселю прячет «ступеньки»
    for (int i = 0; i < 16; i++) { float f = (float(i) + 0.5 + jit) / 16.0 - 0.5; acc += texture2D(tColor, vUv - mv * f).rgb; }
    col = mix(col, acc / 16.0, smoothstep(4.0, 14.0, mlen));
  }
  // --- хроматика у краёв кадра
  vec2 cc = vUv - 0.5; float r2 = dot(cc, cc);
  if (chromaAmt > 0.0) { vec2 o = cc * r2 * chromaAmt * 0.02;
    col.r = mix(col.r, texture2D(tColor, vUv + o).r, 0.8); col.b = mix(col.b, texture2D(tColor, vUv - o).b, 0.8); }
  // --- обводка: перепад глубины (силуэты) и нормалей (рёбра); толщина «кистью» — шум вдоль кадра
  float wob = 0.6 + 0.8 * vnoise(vUv * res / 38.0);           // 1,5–4 px при inkAmt 2,5
  float near01 = mix(1.0, 0.5, smoothstep(6.0, 22.0, d0));    // вдаль — тоньше
  float w = inkAmt * wob * near01 * res.y / 1080.0;
  vec2 o1 = px * w;
  float dl = D(vUv - vec2(o1.x, 0.0)), dr = D(vUv + vec2(o1.x, 0.0)), du = D(vUv + vec2(0.0, o1.y)), dd = D(vUv - vec2(0.0, o1.y));
  float dEdge = (abs(dl - d0) + abs(dr - d0) + abs(du - d0) + abs(dd - d0)) / max(d0, 0.3);
  vec3 nC = N(vUv);
  dEdge *= max(abs(nC.z), 0.12) * 1.6;         // скользящие углы (потолок, пол вдали) не дают ложных пятен
  dEdge = smoothstep(0.025, 0.08, dEdge);
  vec3 n0 = N(vUv);
  float nEdge = (1.0 - dot(n0, N(vUv + vec2(o1.x, 0.0)))) + (1.0 - dot(n0, N(vUv + vec2(0.0, o1.y)))) + (1.0 - dot(n0, N(vUv - vec2(o1.x, 0.0)))) + (1.0 - dot(n0, N(vUv - vec2(0.0, o1.y))));
  nEdge = smoothstep(0.18, 0.48, nEdge);
  float far01 = smoothstep(far * 0.35, far * 0.6, d0); // небо/фон без обводки
  float edge = max(dEdge, nEdge * 0.85) * (1.0 - far01) * (1.0 - coc * 0.7);
  // «сухая кисть»: разрывы линии
  edge *= 0.88 + 0.12 * step(0.2, vnoise(vUv * res / 6.0));
  // flat-персонажи рисуют свой контур сами: кистевую обводку и штриховку рядом с ними гасим (маска с запасом в ~6 px)
  float mk = 0.0;
  for (int i = 0; i < 8; i++) { float a = float(i) * 0.785398; mk = max(mk, texture2D(tMask, vUv + vec2(cos(a), sin(a)) * px * (w * 1.5 + 9.0 * res.y / 1080.0)).r); }
  mk = max(mk, texture2D(tMask, vUv).r);
  edge *= 1.0 - mk * charInk;
  edge *= 1.0 - soft;              // мир из Blender (мягкий 3D, как у конкурента): обводки нет, контур только у персонажей
  vec3 ink = vec3(0.11, 0.10, 0.14); // #1C1A24 — тёмная нейтральная тушь (не лавандовая)
  // --- штриховка в тенях (диагональ 45°, только тёмные тона)
  float lum = dot(col, vec3(0.299, 0.587, 0.114));
  float ndl = dot(normalize(n0), normalize(lightV));
  float hatch = step(0.55, fract((gl_FragCoord.x + gl_FragCoord.y) * res.y / 1080.0 / 6.0)) * (1.0 - smoothstep(0.25, 0.35, ndl)) * (1.0 - smoothstep(0.3, 0.45, lum));
  col = mix(col, col * 0.55, hatch * hatchAmt * (1.0 - far01) * 0.25 * (1.0 - mk) * (1.0 - soft));
  // --- бумага: крупное пятно + волокна
  float paper = vnoise(vUv * res / 220.0) * 0.6 + vnoise(vUv * res / 3.5) * 0.4;
  col *= 1.0 + (paper - 0.5) * 0.07 * (1.0 - soft);
  col = mix(min(col * expo, vec3(0.93)), min(col * expo, vec3(1.0)), soft);
  // цвет: насыщенность ×1,15, S-кривая +10 %, чёрная точка 0 (убирает «молочную дымку»)
  float gl0 = dot(col, vec3(0.299, 0.587, 0.114)); col = max(mix(vec3(gl0), col, mix(1.15, 1.06, soft)), 0.0);
  vec3 sc = col * col * (3.0 - 2.0 * col); col = mix(col, sc, mix(0.10, 0.16, soft));
  col = mix(col, col * vec3(1.03, 1.0, 0.95) + vec3(0.012, 0.008, 0.0), soft * 0.3);   // лёгкая тёплая «плёнка» (тепло сцены даёт время суток, moods.py)
  // --- свечение (только слой неона/ламп)
  vec3 bloom = texture2D(tBloomA, vUv).rgb * 0.6 + texture2D(tBloomB, vUv).rgb * 0.9;
  col += bloom * bloomAmt;
  // --- обводка поверх (после свечения), непрозрачная
  col = mix(col, ink, clamp(edge * 1.4, 0.0, 1.0) * 0.97);
  // неон — чётко поверх (свой слой), свечение уже в bloom
  vec4 nz = texture2D(tNeon, vUv);
  col = col * (1.0 - clamp(nz.a, 0.0, 1.0)) + nz.rgb;
  // --- виньетка и зерно
  col *= 1.0 - vigAmt * smoothstep(0.18, 0.75, r2 * 1.6);
  col += (hash(vUv * res + time * 61.0) - 0.5) * grainAmt;
  gl_FragColor = vec4(col, 1.0);
  #include <colorspace_fragment>
}`;

const quad = () => {
  const g = new THREE.PlaneGeometry(2, 2);
  return g;
};

export const Post: React.FC<PostOpts> = (o) => {
  const {gl, scene, camera, size} = useThree();
  const W = Math.round(size.width * gl.getPixelRatio()), H = Math.round(size.height * gl.getPixelRatio());
  const R = useMemo(() => {
    const depth = new THREE.DepthTexture(W, H); depth.type = THREE.UnsignedIntType;
    const rtC = new THREE.WebGLRenderTarget(W, H, {depthTexture: depth, samples: 4, type: THREE.HalfFloatType});
    const rtN = new THREE.WebGLRenderTarget(W, H, {samples: 4});
    const rtZ = new THREE.WebGLRenderTarget(W, H, {samples: 4, type: THREE.HalfFloatType});
    const rtM = new THREE.WebGLRenderTarget(Math.round(W / 2), Math.round(H / 2));
    const white = new THREE.MeshBasicMaterial({color: '#ffffff'});
    const mk = (s: number) => new THREE.WebGLRenderTarget(Math.round(W / s), Math.round(H / s), {type: THREE.HalfFloatType});
    const b2a = mk(2), b2b = mk(2), b8a = mk(8), b8b = mk(8);
    const nm = new THREE.MeshNormalMaterial();
    const geo = quad(); const qs = new THREE.Scene(); const qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const mesh = new THREE.Mesh(geo); mesh.frustumCulled = false; qs.add(mesh);
    const bright = new THREE.ShaderMaterial({vertexShader: VS, fragmentShader: BRIGHT, uniforms: {tColor: {value: null}, tNeon: {value: null}, thr: {value: 0.9}, soft: {value: 0}}, depthTest: false, depthWrite: false});
    const blur = new THREE.ShaderMaterial({vertexShader: VS, fragmentShader: BLUR, uniforms: {tIn: {value: null}, dir: {value: new THREE.Vector2()}}, depthTest: false, depthWrite: false});
    const fin = new THREE.ShaderMaterial({vertexShader: VS, fragmentShader: FINAL, depthTest: false, depthWrite: false, uniforms: {
      tColor: {value: rtC.texture}, tDepth: {value: depth}, tNormal: {value: rtN.texture}, tBloomA: {value: b2a.texture}, tBloomB: {value: b8a.texture}, tNeon: {value: rtZ.texture}, tMask: {value: rtM.texture}, charInk: {value: 1}, soft: {value: 0},
      res: {value: new THREE.Vector2(W, H)}, near: {value: 0.05}, far: {value: 400}, focus: {value: 4}, dofAmt: {value: 1}, bloomAmt: {value: 1}, inkAmt: {value: 3.0}, lightV: {value: new THREE.Vector3(0, 1, 0)}, expo: {value: 1},
      hatchAmt: {value: 1}, grainAmt: {value: 0.035}, chromaAmt: {value: 1}, vigAmt: {value: 0.35}, time: {value: 0}, mb: {value: new THREE.Vector3()}}});
    return {rtC, rtN, rtZ, rtM, white, b2a, b2b, b8a, b8b, nm, qs, qc, mesh, bright, blur, fin};
  }, [W, H]);
  useFrame(() => {
    const cam = camera as THREE.PerspectiveCamera;
    // 0) неон отдельным слоем (прозрачный фон)
    const bg0 = scene.background; scene.background = null;
    cam.layers.set(1); gl.setClearColor(0x000000, 0); gl.setRenderTarget(R.rtZ); gl.clear(); gl.render(scene, cam);
    cam.layers.set(0); scene.background = bg0;
    // 1) цвет + глубина
    gl.setRenderTarget(R.rtC); gl.clear(); gl.render(scene, cam);
    // 2) нормали (спрайты и прозрачное — прячем)
    const hidden: THREE.Object3D[] = [];
    scene.traverse((ob: any) => { if (ob.visible && ob.material && ob.material.transparent && !ob.isSprite) { hidden.push(ob); ob.visible = false; } });
    const bg = scene.background; scene.background = new THREE.Color('#8080ff');
    scene.overrideMaterial = R.nm; gl.setRenderTarget(R.rtN); gl.clear(); gl.render(scene, cam); scene.overrideMaterial = null;
    scene.background = bg; hidden.forEach((ob) => (ob.visible = true));
    // 2б) маска flat-персонажей (их материалы помечены userData.flat)
    const off: THREE.Object3D[] = [];
    scene.traverse((ob: any) => { if (ob.visible && ob.isMesh && !(ob.material && ob.material.userData && ob.material.userData.flat)) { off.push(ob); ob.visible = false; } });
    const bgm = scene.background; scene.background = null; gl.setClearColor(0x000000, 1);
    scene.overrideMaterial = R.white; gl.setRenderTarget(R.rtM); gl.clear(); gl.render(scene, cam); scene.overrideMaterial = null;
    scene.background = bgm; off.forEach((ob) => (ob.visible = true));
    // 3) свечение
    const pass = (mat: THREE.Material, rt: THREE.WebGLRenderTarget | null) => { R.mesh.material = mat; gl.setRenderTarget(rt); gl.clear(); gl.render(R.qs, R.qc); };
    let soft = 0; scene.traverse((ob: any) => { if (ob.userData && ob.userData.baked) soft = 1; });
    R.bright.uniforms.soft.value = soft; R.fin.uniforms.soft.value = soft;
    R.bright.uniforms.tColor.value = R.rtC.texture; R.bright.uniforms.tNeon.value = R.rtZ.texture; pass(R.bright, R.b2a);
    const bl = (src: THREE.WebGLRenderTarget, tmp: THREE.WebGLRenderTarget, k: number) => {
      R.blur.uniforms.tIn.value = src.texture; R.blur.uniforms.dir.value.set(k / src.width, 0); pass(R.blur, tmp);
      R.blur.uniforms.tIn.value = tmp.texture; R.blur.uniforms.dir.value.set(0, k / src.height); pass(R.blur, src);
    };
    bl(R.b2a, R.b2b, 1.0); bl(R.b2a, R.b2b, 1.5);
    R.blur.uniforms.tIn.value = R.b2a.texture; R.blur.uniforms.dir.value.set(0, 0); pass(R.blur, R.b8a);
    bl(R.b8a, R.b8b, 1.0); bl(R.b8a, R.b8b, 1.6);
    // 4) итог
    const u = R.fin.uniforms;
    u.near.value = cam.near; u.far.value = cam.far; u.focus.value = o.focus; u.dofAmt.value = o.dof ?? 1; u.bloomAmt.value = o.bloom ?? 0.42;
    u.inkAmt.value = o.ink ?? 3.0; u.hatchAmt.value = o.hatch ?? 1; u.grainAmt.value = (o.grain ?? 0.03) * (soft ? 0.6 : 1); u.chromaAmt.value = o.chroma ?? 0; u.vigAmt.value = o.vignette ?? 0.25; u.expo.value = o.expo ?? 1;
    // направление ключевого света в пространстве камеры — для штриховки по NdotL
    let key: any = null; scene.traverse((ob: any) => { if (!key && ob.isDirectionalLight && ob.castShadow) key = ob; });
    if (key) { const d = new THREE.Vector3().subVectors(key.position, key.target.position).normalize(); d.transformDirection(cam.matrixWorldInverse); u.lightV.value.copy(d); }
    u.time.value = o.t; u.charInk.value = o.charInk ?? 1;
    u.mb.value.set(MB.x, MB.y, MB.z).multiplyScalar(o.mblur ?? 1);
    pass(R.fin, null);
  }, 1);
  return null;
};
