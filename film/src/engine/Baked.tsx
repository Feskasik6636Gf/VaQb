// ЛОКАЦИИ ИЗ BLENDER (worldforge): вся комната — одна модель с «запечённым» светом (мягкие тени, отражённый свет,
// затенение в углах — как в рендере Cycles), поверх — живое: тени персонажей на полу, лучи из окон, пылинки, вид за окном.
// Файлы: public/worlds/<id>/model.glb + lightmap.webp (или .jpg, поле lightmap в world.json) + world.json; список — public/worlds/index.json.
// Новая локация: python tools/make_world.py <id> (Blender) — см. references/WORLDS.md.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import {staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {canvasTex, rng} from './toon';

type Win = {c: [number, number, number]; n: [number, number, number]; w: number; h: number};
type LegacyWin = {x: number; z: number; w: number; y0: number; y1: number};
export type WorldInfo = {
  name: string; lightmap?: string; bounds: [number, number, number, number, number, number];
  sun: {dir: [number, number, number]; color: string; strength: number};
  windows: (Win | LegacyWin)[];
  seats?: {x: number; z: number; rotY: number; seat_y: number}[]; desks?: {x: number; z: number; top: number}[];
  outside?: 'day' | 'morning' | 'evening' | 'night' | 'none';
  backdrop?: {kind: 'day' | 'morning' | 'evening' | 'night'; z: number};
  // цветокоррекция мира под эталон (ставит tools/world_grade.py по кадрам): яркость, гамма, насыщенность, контраст
  grade?: {gain: number; gamma: number; sat: number; con?: number; temp?: number};   // temp: баланс белого (−0,25 холоднее … +0,08 теплее)
};
// Ручная правка для проверки: <BakedWorld grade={{gain: 0.8, gamma: 1.2, sat: 1.3, con: 1.2}} />
// окна в общем виде: центр, нормаль внутрь комнаты, ширина, высота (старый формат класса — окно в правой стене)
const normWin = (w: Win | LegacyWin): Win => ('c' in w ? w : {c: [w.x, (w.y0 + w.y1) / 2, w.z], n: [-1, 0, 0], w: w.w, h: w.y1 - w.y0});
type Loaded = {info: WorldInfo; scene: THREE.Object3D; map: THREE.Texture};
export const WORLDS: Record<string, Loaded> = {};
export const hasWorld = (id: string) => !!WORLDS[id];
// время суток локации (worldforge/moods.py): тот же интерьер, запечённый в другом свете — id «bedroom_night» и т. п.
export type Mood = 'day' | 'morning' | 'sunset' | 'evening' | 'night';
export const worldId = (id: string, mood?: Mood) => (mood && mood !== 'day' && hasWorld(`${id}_${mood}`) ? `${id}_${mood}` : id);
// свет персонажей под время суток (Stage light): ночью — лунный синий, на закате — оранжево-розовый
export const moodLight = {day: 'day', morning: 'morning', sunset: 'sunset', evening: 'warm', night: 'night'} as const;

export const loadWorlds = async () => {
  let ids: string[] = [];
  try { ids = await (await fetch(staticFile('worlds/index.json'))).json(); } catch { return; }
  const gl = new GLTFLoader(); gl.setMeshoptDecoder(MeshoptDecoder);
  const tl = new THREE.TextureLoader();
  await Promise.all(ids.map(async (id) => {
    const base = `worlds/${id}/`;
    const info: WorldInfo = await (await fetch(staticFile(base + 'world.json'))).json();
    const [g, map] = await Promise.all([gl.loadAsync(staticFile(base + 'model.glb')), tl.loadAsync(staticFile(base + (info.lightmap ?? 'lightmap.jpg')))]);
    map.flipY = false; map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
    map.generateMipmaps = true; map.minFilter = THREE.LinearMipmapLinearFilter;
    WORLDS[id] = {info, scene: g.scene, map};
  }));
};

// ---------- вид за окном ----------
const outsideTex = (kind: string) => canvasTex('wout-' + kind, 1024, 512, (c) => {
  const g = c.createLinearGradient(0, 0, 0, 512);
  const [top, bot] = kind === 'evening' ? ['#F6B57E', '#FFE2B8'] : kind === 'night' ? ['#141C3E', '#2C3766'] : kind === 'morning' ? ['#9CCBEB', '#FFE6CC'] : ['#8EC5F0', '#E4F3FF'];
  g.addColorStop(0, top); g.addColorStop(1, bot); c.fillStyle = g; c.fillRect(0, 0, 1024, 512);
  const R = rng(5);
  if (kind !== 'night') {
    c.fillStyle = 'rgba(255,255,255,0.9)';
    for (let i = 0; i < 5; i++) { const x = R() * 1024, y = 40 + R() * 140; for (let k = 0; k < 4; k++) { c.beginPath(); c.ellipse(x + k * 34, y - (k % 2) * 14, 60, 24, 0, 0, 7); c.fill(); } }
  }
  // дальние дома и деревья
  for (let i = 0; i < 16; i++) { const w = 50 + R() * 70, h = 80 + R() * 160, x = i * 66 - 20; c.fillStyle = kind === 'night' ? '#222A52' : `rgba(${150 + R() * 40},${160 + R() * 30},${190 + R() * 30},1)`; c.fillRect(x, 512 - h - 60, w, h + 60); }
  for (let i = 0; i < 22; i++) { const x = i * 50 + R() * 30, y = 430 - R() * 60, r = 50 + R() * 40; c.fillStyle = kind === 'night' ? '#18223F' : ['#6FAE5E', '#5E9F55', '#7DBB68'][i % 3]; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }
  c.fillStyle = kind === 'night' ? '#141B33' : '#6CA45A'; c.fillRect(0, 470, 1024, 42);
});

// ---------- лучи из окон: объём вдоль солнца, аддитивно, гаснет вглубь ----------
const SHAFT_VS = `varying float vK; varying vec2 vE; attribute float k; attribute vec2 e;
void main(){ vK = k; vE = e; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const SHAFT_FS = `uniform vec3 col; uniform float amt; varying float vK; varying vec2 vE;
void main(){ float edge = smoothstep(0.0, 0.25, vE.x) * smoothstep(1.0, 0.75, vE.x) * smoothstep(0.0, 0.2, vE.y) * smoothstep(1.0, 0.8, vE.y);
  float a = amt * exp(-vK * 2.2) * (0.35 + 0.65 * edge); gl_FragColor = vec4(col * a, 1.0); }`;
const winCorners = (w: Win) => {
  const c = new THREE.Vector3(...w.c), n = new THREE.Vector3(...w.n), up = new THREE.Vector3(0, 1, 0);
  const t = new THREE.Vector3().crossVectors(up, n).normalize();
  return [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => c.clone().addScaledVector(t, a * w.w / 2).addScaledVector(up, b * w.h / 2));
};
const shaftGeo = (w: Win, dir: THREE.Vector3, L: number) => {
  // прямоугольник окна и он же, сдвинутый вдоль луча; 4 боковые грани
  const P0 = winCorners(w);
  const P1 = P0.map((p) => p.clone().addScaledVector(dir, L));
  const pos: number[] = [], k: number[] = [], e: number[] = [];
  const E0 = [[0, 0], [1, 0], [1, 1], [0, 1]];
  const quad = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, d: THREE.Vector3, ka: number[], ea: number[][]) => {
    for (const [p, kk, ee] of [[a, ka[0], ea[0]], [b, ka[1], ea[1]], [c, ka[2], ea[2]], [a, ka[0], ea[0]], [c, ka[2], ea[2]], [d, ka[3], ea[3]]] as any) { pos.push(p.x, p.y, p.z); k.push(kk); e.push(ee[0], ee[1]); }
  };
  for (let i = 0; i < 4; i++) {
    const j = (i + 1) % 4;
    quad(P0[i], P0[j], P1[j], P1[i], [0, 0, 1, 1], [[E0[i][0], 0], [E0[j][0], 0], [E0[j][0], 1], [E0[i][0], 1]].map(([u, v]) => [i % 2 ? v : u, i % 2 ? u : v]));
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('k', new THREE.Float32BufferAttribute(k, 1));
  g.setAttribute('e', new THREE.Float32BufferAttribute(e, 2));
  return g;
};

// ---------- пылинки ----------
const DUST_VS = `uniform float t, px; attribute vec3 seed; varying float vA;
void main(){ vec3 p = position + vec3(sin(t * 0.21 + seed.x * 6.28) * 0.25, sin(t * 0.13 + seed.y * 6.28) * 0.18 + t * 0.01, cos(t * 0.17 + seed.z * 6.28) * 0.25);
  vec4 mv = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mv;
  gl_PointSize = px * (0.6 + seed.x) / -mv.z; vA = 0.35 + 0.65 * seed.y; }`;
const DUST_FS = `varying float vA; uniform vec3 col; void main(){ vec2 d = gl_PointCoord - 0.5; float a = smoothstep(0.5, 0.0, length(d)) * vA; gl_FragColor = vec4(col * a * 0.55, 1.0); }`;

export const BakedWorld: React.FC<{id: string; mood?: Mood; dust?: number; shafts?: number; outside?: WorldInfo['outside']; grade?: WorldInfo['grade']}> = ({id: baseId, mood, dust = 1, shafts = 1, outside, grade: gradeOverride}) => {
  const id = worldId(baseId, mood);
  const W = WORLDS[id];
  const frame = useCurrentFrame(); const {fps} = useVideoConfig(); const t = frame / fps;
  const built = useMemo(() => {
    if (!W) return null;
    const g = {gain: 1, gamma: 1, sat: 1, con: 1, temp: 0, ...(W.info.grade || {}), ...(gradeOverride || {})};
    const mat = new THREE.MeshBasicMaterial({map: W.map});
    // grade в линейном цвете, сразу после текстуры света
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.wGain = {value: g.gain}; sh.uniforms.wGamma = {value: g.gamma}; sh.uniforms.wSat = {value: g.sat}; sh.uniforms.wCon = {value: g.con}; sh.uniforms.wTemp = {value: g.temp};
      sh.fragmentShader = 'uniform float wGain, wGamma, wSat, wCon, wTemp;\n' + sh.fragmentShader.replace('#include <map_fragment>',
        `#include <map_fragment>
        { vec3 c = pow(max(diffuseColor.rgb, 0.0), vec3(wGamma)) * wGain * vec3(1.0 + wTemp, 1.0, 1.0 - wTemp); float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
          c = max(mix(vec3(l), c, wSat), 0.0);
          vec3 p = pow(c, vec3(1.0 / 2.2)); p = max(0.45 + (p - 0.45) * wCon, 0.0);   // контраст вокруг средне-серого (как глаз)
          diffuseColor.rgb = pow(p, vec3(2.2)); }`);
    };
    mat.customProgramCacheKey = () => 'baked-grade';
    const root = W.scene.clone(true);
    root.traverse((o: any) => { if (o.isMesh) { o.material = mat; o.castShadow = false; o.receiveShadow = false; o.userData.baked = true; o.frustumCulled = false; } });
    const info = W.info;
    const [x0, , z0, x1, y1, z1] = info.bounds;
    const wins = (info.windows || []).map(normWin);
    const sd = new THREE.Vector3(...info.sun.dir).normalize();
    const sunCol = new THREE.Color(info.sun.color);
    // лучи только из окон, в которые солнце светит внутрь
    const lit = info.sun.strength > 0 ? wins.filter((w) => sd.dot(new THREE.Vector3(...w.n)) > 0.15) : [];
    const shaftMat = new THREE.ShaderMaterial({vertexShader: SHAFT_VS, fragmentShader: SHAFT_FS, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      uniforms: {col: {value: sunCol}, amt: {value: 0.06 * shafts}}});
    const shaftGeos = lit.map((w) => shaftGeo(w, sd, 7));
    const R = rng(13); const n = 420;
    const pos = new Float32Array(n * 3), seed = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      // гуще в лучах у окон
      const w = lit[i % Math.max(lit.length, 1)];
      let p: THREE.Vector3;
      if (w && R() < 0.65) {
        const cs = winCorners(w); const a = R(), b = R();
        p = cs[0].clone().lerp(cs[1], a).add(cs[3].clone().sub(cs[0]).multiplyScalar(b)).addScaledVector(sd, R() * 4.5);
      } else p = new THREE.Vector3(x0 + R() * (x1 - x0), 0.3 + R() * (Math.min(y1, 4) - 0.6), z0 + R() * (z1 - z0));
      pos.set([p.x, p.y, p.z], i * 3); seed.set([R(), R(), R()], i * 3);
    }
    const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); dg.setAttribute('seed', new THREE.BufferAttribute(seed, 3));
    const dm = new THREE.ShaderMaterial({vertexShader: DUST_VS, fragmentShader: DUST_FS, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      uniforms: {t: {value: 0}, px: {value: 9}, col: {value: new THREE.Color('#FFF1D6')}}});
    // вид за окном: одна картинка на стену, в 4 м за ней
    const walls = new Map<string, Win[]>();
    for (const w of wins) { const k = w.n.map((v) => Math.round(v)).join(','); walls.set(k, [...(walls.get(k) || []), w]); }
    const views = [...walls.values()].map((ws) => {
      const nn = new THREE.Vector3(...ws[0].n).round();
      const c = new THREE.Vector3(...ws[0].c).addScaledVector(nn, -4);
      const along = Math.abs(nn.z) > 0.5;          // стена вдоль x
      if (along) c.x = (x0 + x1) / 2; else c.z = (z0 + z1) / 2;
      c.y = 1.8;
      return {p: c.toArray() as [number, number, number], rotY: Math.atan2(nn.x, nn.z), width: (along ? x1 - x0 : z1 - z0) + 12};
    });
    return {root, shaftMat, shaftGeos, dg, dm, info, views, dust: info.backdrop ? 0.4 : 1};
  }, [id, JSON.stringify(gradeOverride || null)]);
  if (!W || !built) return null;
  built.dm.uniforms.t.value = t;
  const {info} = built;
  const [x0, , z0, x1, , z1] = info.bounds;
  const out = outside ?? info.outside ?? 'day';
  const bd = info.backdrop;
  return (
    <group>
      <primitive object={built.root} />
      {/* тени персонажей на запечённом полу */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[(x0 + x1) / 2, 0.004, (z0 + z1) / 2]} receiveShadow>
        <planeGeometry args={[x1 - x0, z1 - z0]} />
        <shadowMaterial transparent opacity={0.2} color="#3A2A40" />
      </mesh>
      {out !== 'none' && built.views.map((v, i) => (
        <mesh key={i} position={v.p} rotation={[0, v.rotY, 0]}>
          <planeGeometry args={[v.width, 9]} />
          <meshBasicMaterial map={outsideTex(out)} toneMapped={false} />
        </mesh>
      ))}
      {bd && (
        <mesh position={[(x0 + x1) / 2, 14, bd.z]}>
          <planeGeometry args={[(x1 - x0) * 3.5, 30]} />
          <meshBasicMaterial map={outsideTex(bd.kind)} toneMapped={false} />
        </mesh>
      )}
      {shafts > 0 && built.shaftGeos.map((g, i) => <mesh key={i} geometry={g} material={built.shaftMat} frustumCulled={false} renderOrder={5} />)}
      {dust > 0 && <points geometry={built.dg} material={built.dm} frustumCulled={false} renderOrder={6} />}
    </group>
  );
};
