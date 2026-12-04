// Сцена плана: перспективная камера (ключи + «ручное» дыхание + шейк), свет по пресету локации, виньетка.
import React from 'react';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {easeInOut, clamp, lerp, wobble, shake} from './juice';
import {Post, MB} from './Post';
import {CHAR} from './flat';

export type V3 = [number, number, number];
export type CamKey = {t: number; pos: V3; look: V3; fov?: number};
export const camAt = (keys: CamKey[], t: number) => {
  if (t <= keys[0].t) return keys[0];
  for (let i = 1; i < keys.length; i++) {
    if (t <= keys[i].t) {
      const a = keys[i - 1], b = keys[i];
      const k = easeInOut(clamp((t - a.t) / (b.t - a.t)));
      const m = (x: V3, y: V3): V3 => [lerp(x[0], y[0], k), lerp(x[1], y[1], k), lerp(x[2], y[2], k)];
      return {t, pos: m(a.pos, b.pos), look: m(a.look, b.look), fov: lerp(a.fov ?? 38, b.fov ?? 38, k)};
    }
  }
  return keys[keys.length - 1];
};

// смаз движения при быстрых пролётах камеры (как у конкурента: смена ракурса = пролёт 0,25–0,4 с со смазом).
// Rig меряет, куда сдвинулся центр кадра и насколько «наехала» картинка за 1 кадр, Post размазывает вдоль этого.
const tmpCam = new THREE.PerspectiveCamera();
const place = (cam: THREE.PerspectiveCamera, c: CamKey, aspect: number) => {
  cam.position.set(...c.pos); cam.fov = c.fov ?? 38; cam.aspect = aspect; cam.near = 0.05; cam.far = 400;
  cam.lookAt(...c.look); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); cam.matrixWorldInverse.copy(cam.matrixWorld).invert();
};
const Rig: React.FC<{keys: CamKey[]; t: number; hits: number[]; hand: number}> = ({keys, t, hits, hand}) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const gl = useThree((s) => s.gl);
  const c = camAt(keys, t);
  {
    const asp = camera.aspect || 16 / 9;
    const c0 = camAt(keys, t - 1 / 30);
    place(tmpCam, c, asp);
    const fwd = new THREE.Vector3(...c.look).sub(new THREE.Vector3(...c.pos));
    const dist = Math.max(fwd.length(), 0.5);
    const right = new THREE.Vector3().setFromMatrixColumn(tmpCam.matrixWorld, 0).multiplyScalar(dist * 0.3);
    const P0 = new THREE.Vector3(...c.look), P1 = P0.clone().add(right);
    const a1 = P0.clone().project(tmpCam), b1 = P1.clone().project(tmpCam);
    place(tmpCam, c0, asp);
    const a0 = P0.clone().project(tmpCam), b0 = P1.clone().project(tmpCam);
    const sz1 = b1.distanceTo(a1), sz0 = b0.distanceTo(a0);
    MB.x = (a1.x - a0.x) * 0.5; MB.y = (a1.y - a0.y) * 0.5; MB.z = sz0 > 1e-4 ? sz1 / sz0 - 1 : 0;
  }
  let sx = 0, sy = 0;
  for (const h of hits) { const [a, b] = shake(t - h, 0.05, 0.32, h); sx += a; sy += b; }
  const hx = wobble(t, 1.3) * 0.025 * hand, hy = wobble(t, 4.1) * 0.018 * hand;
  camera.position.set(c.pos[0] + hx + sx, c.pos[1] + hy + sy, c.pos[2]);
  camera.fov = c.fov ?? 38; camera.near = 0.05; camera.far = 400;
  camera.lookAt(c.look[0] + hx * 0.5, c.look[1] + hy * 0.5, c.look[2]);
  camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  gl.shadowMap.type = THREE.PCFSoftShadowMap;
  gl.toneMapping = THREE.NoToneMapping;
  return null;
};

export type LightPreset = 'day' | 'morning' | 'warm' | 'sunset' | 'night' | 'stadium' | 'office' | 'street';
const LP: Record<LightPreset, {sky: string; ground: string; hemi: number; key: string; ki: number; kp: V3; fill: string; fi: number; bg: string}> = {
  day: {sky: '#FFF8EC', ground: '#8FA0B8', hemi: 1.55, key: '#FFE9C9', ki: 1.9, kp: [6, 11, 7], fill: '#BFD4FF', fi: 0.45, bg: '#DCE6F2'},
  morning: {sky: '#FFE9D2', ground: '#7B83A8', hemi: 1.35, key: '#FFC98F', ki: 2.1, kp: [-7, 8, 5], fill: '#A9B9FF', fi: 0.5, bg: '#F3D9C4'},
  warm: {sky: '#FFE6C7', ground: '#6E5A6B', hemi: 1.25, key: '#FFC27A', ki: 2.0, kp: [4, 9, 6], fill: '#9A8CFF', fi: 0.4, bg: '#3B2E45'},
  sunset: {sky: '#FFC9A8', ground: '#6A3A5A', hemi: 1.2, key: '#FF9A5A', ki: 2.2, kp: [-9, 4, 5], fill: '#C87AD8', fi: 0.55, bg: '#5A2E48'},   // низкое оранжевое солнце, розово-фиолетовая заливка
  night: {sky: '#B9C6FF', ground: '#2A2F55', hemi: 0.95, key: '#CFD8FF', ki: 1.2, kp: [5, 12, 6], fill: '#FF9DC8', fi: 0.35, bg: '#1A1E3D'},
  stadium: {sky: '#C8D4FF', ground: '#26305A', hemi: 1.05, key: '#F4F6FF', ki: 2.2, kp: [0, 20, 10], fill: '#7FA2FF', fi: 0.5, bg: '#121733'},
  office: {sky: '#F4FAFF', ground: '#8C99B0', hemi: 1.5, key: '#FFF1DC', ki: 1.6, kp: [-5, 10, 8], fill: '#C7E2FF', fi: 0.5, bg: '#D7E3EE'},
  street: {sky: '#FFF6E2', ground: '#8A97B5', hemi: 1.45, key: '#FFE2B0', ki: 2.2, kp: [10, 14, 6], fill: '#A8C8FF', fi: 0.45, bg: '#9FD0F0'},
};

export type Look2D = {mblur?: number; dof?: number; bloom?: number; ink?: number; hatch?: number; grain?: number; chroma?: number; expo?: number; charInk?: number};
export const Stage: React.FC<{keys: CamKey[]; t: number; light: LightPreset; hits?: number[]; hand?: number; children: React.ReactNode; vignette?: number; look?: Look2D}> = ({
  keys, t, light, hits = [], hand = 1, children, vignette = 0.42, look = {},
}) => {
  const ck = camAt(keys, t);
  const focus = Math.hypot(ck.pos[0] - ck.look[0], ck.pos[1] - ck.look[1], ck.pos[2] - ck.look[2]);
  const {width, height} = useVideoConfig();
  const L = LP[light];
  // flat-персонажи светятся «сами» (рисованный облик) — подстраиваем их под свет локации лёгким оттенком
  const CT: Record<LightPreset, [number, number, number]> = {day: [1, 1, 1], morning: [1.02, 0.97, 0.9], warm: [1.0, 0.93, 0.85], sunset: [1.05, 0.86, 0.8], night: [0.78, 0.8, 0.95],
    stadium: [0.95, 0.96, 1.0], office: [0.98, 1.0, 1.02], street: [1.0, 0.99, 0.96]};
  CHAR.tint.setRGB(...CT[light]);
  return (
    <AbsoluteFill style={{background: L.bg}}>
      <ThreeCanvas width={width} height={height} shadows gl={{antialias: true}} camera={{fov: 38, position: [0, 2, 8]}}>
        <color attach="background" args={[L.bg]} />
        <Rig keys={keys} t={t} hits={hits} hand={hand} />
        <hemisphereLight args={[L.sky, L.ground, L.hemi]} />
        <directionalLight position={L.kp} intensity={L.ki} color={L.key} castShadow
          shadow-mapSize-width={2048} shadow-mapSize-height={2048} shadow-bias={-0.0004} shadow-normalBias={0.02}
          shadow-camera-left={-14} shadow-camera-right={14} shadow-camera-top={14} shadow-camera-bottom={-14} shadow-camera-near={0.5} shadow-camera-far={60} />
        <directionalLight position={[-L.kp[0], 5, -6]} intensity={L.fi} color={L.fill} />
        {/* контровой: отделяет тёмные головы от фона */}
        <directionalLight position={[2, 7, -12]} intensity={1.2} color="#9FB4FF" />
        {children}
        <Post focus={focus} t={t} vignette={vignette * 0.8} {...look} />
      </ThreeCanvas>
      {/* виньетка и лёгкая «плёночная» тонировка */}
      <AbsoluteFill style={{background: `radial-gradient(120% 95% at 50% 45%, rgba(0,0,0,0) 70%, rgba(12,10,30,${vignette * 0.3}) 100%)`, pointerEvents: 'none'}} />
    </AbsoluteFill>
  );
};
