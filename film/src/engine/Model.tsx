// ПЕРСОНАЖИ ИЗ BLENDER (charforge): готовая модель GLB со скелетом + рисованные лица PNG по эмоциям.
// Это ТОЧНО те же персонажи, что на рендерах charforge (геометрия, причёски, одежда, пропорции),
// а рисовка повторена шейдером flat.ts (2 тона + блик + пряди/полоски + контур).
// Модели лежат в public/characters/<id>/ (model.glb, char.json, face/*.png); список — public/characters/index.json.
// Новые персонажи делает tools/make_character.py (Blender + charforge) — см. references/CHARACTERS.md.
import React, {useEffect, useMemo, useState} from 'react';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import {clone as skClone} from 'three/examples/jsm/utils/SkeletonUtils.js';
import {continueRender, delayRender, staticFile} from 'remotion';
import {flat, ink} from './flat';
import {loadWorlds} from './Baked';

export type CharInfo = {
  id: string; name: string; height: number; top: number; floor: number; hip_z: number; outline: string; outline_w: number;
  materials: Record<string, {role: string; color?: number[]; tint?: number[] | null; pattern?: any}>;
  faces: string[]; face_material: string | null;
};
type Loaded = {info: CharInfo; scene: THREE.Object3D; faces: Record<string, THREE.Texture>};
export const CHARS: Record<string, Loaded> = {};
export const charIds = () => Object.keys(CHARS);

// ---------- загрузка всех персонажей до первого кадра ----------
const loadAll = async () => {
  let ids: string[] = [];
  try { ids = await (await fetch(staticFile('characters/index.json'))).json(); } catch { return; }
  const gl = new GLTFLoader(); gl.setMeshoptDecoder(MeshoptDecoder);
  const tl = new THREE.TextureLoader();
  await Promise.all(ids.map(async (id) => {
    const base = `characters/${id}/`;
    const info: CharInfo = await (await fetch(staticFile(base + 'char.json'))).json();
    const g = await gl.loadAsync(staticFile(base + 'model.glb'));
    const faces: Record<string, THREE.Texture> = {};
    await Promise.all(info.faces.flatMap((e) => ['', '_blink', '_talk'].map(async (suf) => {
      const t = await tl.loadAsync(staticFile(`${base}face/${e}${suf}.png`));
      t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
      faces[e + suf] = t;
    })));
    CHARS[id] = {info, scene: g.scene, faces};
  }));
};
let _ready: Promise<void> | null = null;
export const CharGate: React.FC<{children: React.ReactNode}> = ({children}) => {
  const [ok, setOk] = useState(false);
  const [h] = useState(() => delayRender('characters'));
  useEffect(() => { (_ready ??= Promise.all([loadAll(), loadWorlds()]).then(() => undefined)).catch((e) => console.error('characters', e)).then(() => { setOk(true); continueRender(h); }); }, []);
  return ok ? <>{children}</> : null;
};

// ---------- материалы модели ----------
const PAT: Record<string, 1 | 2 | 3 | 4> = {stripes: 1, strands: 2, ribs: 3, image: 4};
const matFor = (cid: string, name: string, geo: THREE.BufferGeometry, faceTex?: THREE.Texture): THREE.Material => {
  const L = CHARS[cid];
  const m = L.info.materials[name];
  if (!m || m.role === 'ink' || m.role === 'ink_line' || !m.color) {
    return flat([0.012, 0.011, 0.04], {gloss: 0, key: 'inkline'});
  }
  const p = m.pattern;
  const role = m.role;
  const o: any = {thr: 0.04, gloss: role === 'hair' ? 0.78 * 0.8 : 0.78, shade: 0.84, tintK: 0.35, stint: m.tint ?? [0.70, 0.72, 0.88], key: cid + name};
  if (p) {
    o.pat = PAT[p.type] ?? 0;
    if (p.type === 'stripes') { o.c2 = p.color2; o.pf = p.freq ?? 7; o.pw = p.width ?? 0.5; geo.computeBoundingBox(); const b = geo.boundingBox!; o.bmin = b.min.toArray(); o.bmax = b.max.toArray(); }
    if (p.type === 'strands') {
      const k = p.strokes ?? 0.25;
      o.c2 = (m.color as number[]).map((c, i) => c + ((p.dark?.[i] ?? c * 0.5) - c) * k); o.pf = p.density ?? 9; o.seed = p.seed ?? 0;
    }
    if (p.type === 'ribs') { o.c2 = (m.color as number[]).map((c) => c * (p.dark ?? 0.8)); o.pf = p.count ?? 36; o.pw = 0.12; o.axis = p.axis === 'Y' ? 1 : 0; }
    if (p.type === 'image') o.map = faceTex ?? null;
  }
  return flat(m.color as number[], o);
};

type Inst = {root: THREE.Object3D; bones: Record<string, THREE.Bone>; rest: Record<string, {local: THREE.Quaternion; arm: THREE.Quaternion}>;
  down: Record<string, THREE.Quaternion>; head?: THREE.Mesh; headGeo?: THREE.BufferGeometry; scale: number; hip: number};

const sanitize = (n: string) => n.replace(/[\s.:/[\]]/g, '');
export const instance = (cid: string): Inst => {
  const L = CHARS[cid];
  const root = skClone(L.scene);
  // масштаб по макушке ГОЛОВЫ (не по причёске): все одного роста, пышные волосы не уменьшают персонажа
  const headTop = (L.info as any).head_center ? (L.info as any).head_center[2] + (L.info as any).head_r - L.info.floor : L.info.height;
  const S = 1.29 / headTop;
  root.scale.setScalar(S);
  const meshes: THREE.SkinnedMesh[] = [];
  root.traverse((o: any) => { if (o.isMesh) meshes.push(o); o.frustumCulled = false; });
  let head: THREE.Mesh | undefined;
  for (const m of meshes) {
    const mname = (m.material as THREE.Material).name;
    if (mname === L.info.face_material) head = m;
    const noInk = !!(m.userData?.cf_no_ink || m.parent?.userData?.cf_no_ink);
    m.material = noInk ? flat((L.info.materials[mname]?.color ?? [0.02, 0.02, 0.04]) as number[], {gloss: 0, thr: 0.04, shade: 0.84, key: cid + mname + 'n'} as any)
      : matFor(cid, mname, m.geometry, mname === L.info.face_material ? L.faces['neutral'] : undefined);
    m.castShadow = true;
    if (noInk) continue;                 // очки и т.п.: тёмная оправа сама и есть линия (как в charforge)
    // контур: та же геометрия и скелет, обратная оболочка
    const w = L.info.outline_w * S * 0.95;
    const o = (m as any).isSkinnedMesh ? new THREE.SkinnedMesh(m.geometry, ink(w)) : new THREE.Mesh(m.geometry, ink(w));
    if ((m as any).isSkinnedMesh) (o as unknown as THREE.SkinnedMesh).bind(m.skeleton, m.bindMatrix);
    o.frustumCulled = false;
    m.parent!.add(o); o.position.copy(m.position); o.quaternion.copy(m.quaternion); o.scale.copy(m.scale);
  }
  const bones: Record<string, THREE.Bone> = {};
  root.traverse((o: any) => { if (o.isBone) bones[o.name] = o; });
  root.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(root.matrixWorld).invert();
  const rest: Inst['rest'] = {}; const down: Inst['down'] = {};
  for (const [n, b] of Object.entries(bones)) {
    const m = new THREE.Matrix4().multiplyMatrices(inv, b.matrixWorld);
    const q = new THREE.Quaternion(); m.decompose(new THREE.Vector3(), q, new THREE.Vector3());
    rest[n] = {local: b.quaternion.clone(), arm: q};
  }
  // поворот «кость → строго вниз» для рук и ног (позы скила заданы от висящей вниз руки)
  for (const [a, c] of [['upper_armL', 'forearmL'], ['upper_armR', 'forearmR'], ['thighL', 'shinL'], ['thighR', 'shinR'], ['forearmL', 'handL'], ['forearmR', 'handR'], ['shinL', 'footL'], ['shinR', 'footR']]) {
    if (!bones[a] || !bones[c]) continue;
    const pa = new THREE.Vector3().setFromMatrixPosition(new THREE.Matrix4().multiplyMatrices(inv, bones[a].matrixWorld));
    const pc = new THREE.Vector3().setFromMatrixPosition(new THREE.Matrix4().multiplyMatrices(inv, bones[c].matrixWorld));
    down[a] = new THREE.Quaternion().setFromUnitVectors(pc.sub(pa).normalize(), new THREE.Vector3(0, -1, 0));
  }
  const hip = L.info.hip_z * S;
  return {root, bones, rest, down, head, scale: S, hip};
};

// поворот R (в осях персонажа) для кости — как charforge.skeleton.apply_pose
const _q = new THREE.Quaternion(), _qi = new THREE.Quaternion();
export const setBone = (I: Inst, name: string, R: THREE.Quaternion) => {
  const b = I.bones[name]; const r = I.rest[name];
  if (!b || !r) return;
  _qi.copy(r.arm).invert();
  _q.copy(_qi).multiply(R).multiply(r.arm);
  b.quaternion.copy(r.local).multiply(_q);
};
export const resetBones = (I: Inst) => { for (const [n, b] of Object.entries(I.bones)) b.quaternion.copy(I.rest[n].local); };

const E = (x: number, y: number, z: number) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, 'XYZ'));
const conj = (Qd: THREE.Quaternion | undefined, R: THREE.Quaternion) => (Qd ? Qd.clone().invert().multiply(R).multiply(Qd) : R);

export type Motion = {L: [number, number, number]; R: [number, number, number]; thL: number; thR: number; knL: number; knR: number; tilt: number};
export const pose = (I: Inst, m: Motion) => {
  resetBones(I);
  for (const [side, a, up, fo] of [[-1, m.R, 'upper_armR', 'forearmR'], [1, m.L, 'upper_armL', 'forearmL']] as const) {
    const Eu = E(-a[0], 0, side * a[1]);
    setBone(I, up, Eu.clone().multiply(I.down[up] ?? new THREE.Quaternion()));
    setBone(I, fo, conj(I.down[up], E(-a[2], 0, 0)));
  }
  for (const [th, kn, t, s, f] of [[m.thL, m.knL, 'thighL', 'shinL', 'footL'], [m.thR, m.knR, 'thighR', 'shinR', 'footR']] as const) {
    setBone(I, t, E(th, 0, 0).multiply(I.down[t] ?? new THREE.Quaternion()));
    setBone(I, s, conj(I.down[t], E(kn, 0, 0)));
    setBone(I, f, E(-(th + kn), 0, 0));
  }
  setBone(I, 'head', E(m.tilt * 0.4, 0, m.tilt));
};

export const faceFor = (I: Inst, cid: string, emo: string, blink: boolean, talk: boolean) => {
  if (!I.head) return;
  const L = CHARS[cid];
  const e = L.faces[emo] ? emo : 'neutral';
  const key = e + (blink ? '_blink' : talk ? '_talk' : '');
  const tex = L.faces[key] ?? L.faces[e];
  I.head.material = matFor(cid, L.info.face_material!, I.head.geometry, tex);
};

export const useInstance = (cid: string, seed: number) => useMemo(() => instance(cid), [cid, seed]);
