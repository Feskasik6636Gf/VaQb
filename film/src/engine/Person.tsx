// ЭТАЛОН ПЕРСОНАЖА v3 «flat» (облик charforge: белая фарфоровая голова, рисованное лицо, причёски-«перья»,
// длинное тело, толстые руки-«сосиски» с манжетами и белыми кистями-варежками, прямые длинные ноги, белые кеды).
// Заливка — 2 тона одного оттенка + белая полоска-блик, тёмно-синий контур постоянной толщины (flat.ts).
// Новый персонаж = копия LOOKS-образца с изменёнными полями, а не новая модель. API тот же, что у v2:
// позы (17), эмоции (10), походка, прыжок, неон над головой, разговор, взгляд.
import React from 'react';
import * as THREE from 'three';
import {flat, ink, superEllipsoid, headGeo, hp, HEAD} from './flat';
import {faceGeo, faceMat} from './face';
import {hairParts, HairStyle} from './hair';
import {Neon, Change} from './Neon';
import {CHARS, charIds, useInstance, pose as poseModel, faceFor} from './Model';
import {spring, clamp, lerp} from './juice';

export type Hair = 'none' | 'beanie' | 'cap' | 'bob' | 'puffs' | 'bun' | 'curly' | 'fringe' | 'long' | 'spiky' | 'grandma' | 'feather' | 'zigzag' | 'side';
export type Top = 'hoodie' | 'shirt' | 'sweater' | 'suit' | 'apron' | 'jersey' | 'cardigan' | 'tee' | 'vest';
export type Emo = 'neutral' | 'happy' | 'laugh' | 'surprised' | 'sad' | 'angry' | 'shy' | 'smug' | 'worried' | 'awe';
export type Pose = 'idle' | 'wave' | 'point' | 'cheer' | 'shrug' | 'facepalm' | 'hips' | 'cross' | 'talk' | 'sit' | 'hold' | 'clap' | 'phone' | 'shy' | 'present' | 'walk' | 'think';

export type Look = {
  top: Top; topColor: string; pants: string; shoes: string; sole?: string;
  hair: Hair; hairColor: string; height?: number; width?: number;
  head?: string;            // цвет кожи (по умолчанию фарфорово-белый)
  glasses?: boolean | 'round' | 'square'; glassesColor?: string;
  tie?: string;
  shirt?: string;           // рубашка под жилетом/пиджаком, рукава жилета
  stripe?: string; stripes?: number;   // полоски на верхе: цвет и частота
  hairUnder?: string;       // волосы из-под шапки/кепки
  sweep?: 1 | -1;           // куда зачёсана чёлка
  prop?: 'none' | 'phone' | 'notebook' | 'mug' | 'fish' | 'clipboard' | 'gift';
  model?: string;           // id персонажа из Blender (public/characters/<id>) — тогда рисуется он, остальное — запасной облик
};

export type PersonProps = {
  look: Look; t: number;
  position?: [number, number, number]; rotY?: number;
  pose?: Pose; poses?: {t: number; p: Pose}[];
  emo?: Emo; emos?: {t: number; e: Emo}[];
  eyes?: [number, number];
  walk?: {from: [number, number]; to: [number, number]; t0: number; t1: number};
  count?: Change[]; countSize?: number;
  seed?: number; talking?: boolean; jump?: number[];
  outline?: boolean;
};

const at = <T,>(list: {t: number}[] | undefined, t: number, key: string, def: T): T => {
  if (!list || !list.length) return def;
  let v: any = def;
  for (const it of list) if (it.t <= t) v = (it as any)[key];
  return v as T;
};

// рука: [вперёд, наружу, сгиб локтя] (радианы). ПЛАНКА: во всех позах, кроме idle/walk, локоть согнут ≥ 0,5
type Arm = [number, number, number];
const POSES: Record<Pose, {L: Arm; R: Arm; lean?: number; tilt?: number}> = {
  idle: {L: [0.04, 0.1, 0.12], R: [0.04, 0.1, 0.12]},
  wave: {L: [0.04, 0.1, 0.12], R: [0.25, 2.2, 1.35]},
  point: {L: [0.04, 0.1, 0.15], R: [1.45, 0.12, 0.05]},
  cheer: {L: [0.15, 2.65, 0.35], R: [0.15, 2.65, 0.35], tilt: -0.1},
  shrug: {L: [0.2, 0.75, 1.55], R: [0.2, 0.75, 1.55], tilt: 0.15},
  facepalm: {L: [0.04, 0.1, 0.15], R: [1.25, -0.2, 2.3], lean: 0.08, tilt: 0.2},
  hips: {L: [-0.25, 0.75, 1.7], R: [-0.25, 0.75, 1.7]},
  cross: {L: [0.65, -0.02, 2.0], R: [0.65, -0.02, 2.0]},
  talk: {L: [0.45, 0.2, 1.0], R: [0.65, 0.25, 1.15]},
  sit: {L: [0.45, 0.12, 0.9], R: [0.45, 0.12, 0.9]},
  hold: {L: [0.55, 0.1, 1.25], R: [0.55, 0.1, 1.25]},
  clap: {L: [0.85, -0.1, 1.0], R: [0.85, -0.1, 1.0]},
  phone: {L: [0.04, 0.1, 0.15], R: [0.35, 0.18, 2.5], tilt: 0.12},
  shy: {L: [0.35, -0.15, 1.1], R: [0.35, -0.15, 1.1], tilt: 0.18, lean: 0.05},
  present: {L: [0.04, 0.1, 0.15], R: [0.9, 0.75, 0.5]},
  walk: {L: [0, 0.08, 0.3], R: [0, 0.08, 0.3]},
  think: {L: [0.5, -0.02, 1.6], R: [0.45, -0.02, 2.35], tilt: -0.12},
};

// ---- размеры (рост до макушки ≈ 1,46 при height 1) ----
const HIP = 0.6, TORSO_C = 0.85, TA = 0.135, TB = 0.088, TC = 0.25, SH_Y = 1.03, NECK = [1.075, 1.18] as const, HEAD_Y = 1.31;
const G = {
  torso: superEllipsoid(TA, TB, TC, 0.34, 0.3, 48, 28),
  head: headGeo(),
  sphere: new THREE.SphereGeometry(1, 28, 20),
  sphereLo: new THREE.SphereGeometry(1, 14, 10),
  upper: new THREE.CapsuleGeometry(0.049, 0.12, 8, 16),
  fore: new THREE.CapsuleGeometry(0.049, 0.11, 8, 16),
  thigh: new THREE.CapsuleGeometry(0.05, 0.22, 8, 16),
  shin: new THREE.CapsuleGeometry(0.05, 0.2, 8, 16),
  cyl: new THREE.CylinderGeometry(1, 1, 1, 20),
  box: superEllipsoid(0.5, 0.5, 0.5, 0.18, 0.18, 16, 10),
  shoe: superEllipsoid(0.05, 0.088, 0.034, 0.5, 0.45, 28, 14),
  hoodRoll: new THREE.TorusGeometry(0.068, 0.034, 14, 32, Math.PI * 1.3),
  lensR: new THREE.TorusGeometry(0.028, 0.0032, 8, 28),
  lensS: new THREE.TorusGeometry(0.03, 0.0032, 6, 4),
};

const SKIN = '#F1EDE6';
const W_INK = 0.0088;

// меш + контур
const F: React.FC<{g: THREE.BufferGeometry; m: THREE.Material; p?: [number, number, number]; r?: [number, number, number]; s?: number | [number, number, number]; ol?: boolean; w?: number; cast?: boolean}> = ({g, m, p, r, s, ol = true, w = W_INK, cast = true}) => (
  <group position={p} rotation={r as any} scale={s as any}>
    <mesh geometry={g} material={m} castShadow={cast} />
    {ol && <mesh geometry={g} material={ink(w)} />}
  </group>
);

const lighter = (c: string, k: number) => '#' + new THREE.Color(c).convertLinearToSRGB().multiplyScalar(k).convertSRGBToLinear().getHexString();

const HairMesh: React.FC<{look: Look; seed: number; ol: boolean}> = ({look, seed, ol}) => {
  const style = ({fringe: 'feather', spiky: 'zigzag'} as Record<string, HairStyle>)[look.hair] ?? (look.hair as HairStyle);
  const parts = hairParts(style, seed, look.sweep);
  const hatLike = style === 'beanie' || style === 'cap';
  const hairC = hatLike ? (look.hairUnder ?? ['#6B3E26', '#2E1C14', '#A8642F', '#C98B3C'][seed % 4]) : look.hairColor;
  const hm = flat(hairC, {strokes: 0.8, den: 9, gloss: 0.62});
  const hatM = flat(look.hairColor, {strokes: 0.45, den: 42, gloss: 0.5});
  return (
    <group>
      {parts.hair && <F g={parts.hair} m={hm} ol={ol} />}
      {parts.hat && <F g={parts.hat} m={hatM} ol={ol} />}
      {parts.hatBand && <F g={parts.hatBand} m={flat(look.hairColor, {strokes: 0.5, den: 60, gloss: 0.5, shade: 0.8})} ol={ol} />}
      {parts.brim && <F g={parts.brim} m={flat(look.hairColor, {gloss: 0.4})} ol={ol} />}
      {parts.balls?.map(([x, y, z, r], i) => <F key={i} g={G.sphere} m={hm} p={[x, y, z]} s={r} ol={ol} />)}
    </group>
  );
};

export const Person: React.FC<PersonProps> = (p) => {
  const {look, t, seed = 1} = p;
  const ol = p.outline !== false;
  const H = look.height ?? 1, W = look.width ?? 1;
  const pose = at<Pose>(p.poses, t, 'p', p.pose ?? 'idle');
  const emo = at<Emo>(p.emos, t, 'e', p.emo ?? 'neutral');
  let [x, y, z] = p.position ?? [0, 0, 0];
  let rotY = p.rotY ?? 0;
  let walking = pose === 'walk';
  if (p.walk) {
    const {from, to, t0, t1} = p.walk;
    const k = clamp((t - t0) / (t1 - t0));
    x = lerp(from[0], to[0], k); z = lerp(from[1], to[1], k);
    if (k > 0 && k < 1) { walking = true; rotY = Math.atan2(to[0] - from[0], to[1] - from[1]); }
  }
  const P = POSES[pose] ?? POSES.idle;
  const sit = pose === 'sit';
  let lastT = -10;
  if (p.poses) for (const it of p.poses) if (it.t <= t) lastT = it.t;
  const pk = clamp(spring(t - lastT, 2.2, 7), 0, 1.15);
  const prev = (() => { let pv: Pose = p.pose ?? 'idle'; if (p.poses) { for (const it of p.poses) if (it.t < lastT) pv = it.p; } return POSES[pv] ?? POSES.idle; })();
  const mix = (a: Arm, b: Arm): Arm => [lerp(a[0], b[0], pk), lerp(a[1], b[1], pk), lerp(a[2], b[2], pk)];
  let L = mix(prev.L, P.L), R = mix(prev.R, P.R);
  const br = Math.sin(t * 2.2 + seed) * 0.006;
  const wph = t * 9.5 + seed;
  let thL = 0, thR = 0, knL = 0, knR = 0, bob = 0;
  if (walking) {
    thL = Math.sin(wph) * 0.5; thR = -thL;
    knL = Math.max(0, Math.sin(wph + 1.6)) * 0.75; knR = Math.max(0, Math.sin(wph + 1.6 + Math.PI)) * 0.75;
    bob = Math.abs(Math.cos(wph)) * 0.03;
    L = [-Math.sin(wph) * 0.45, 0.08, 0.35 + Math.max(0, Math.sin(wph)) * 0.4]; R = [Math.sin(wph) * 0.45, 0.08, 0.35 + Math.max(0, -Math.sin(wph)) * 0.4];
  }
  if (sit) { thL = thR = -1.5; knL = knR = 1.45; }
  if (pose === 'wave') R = [R[0], R[1], R[2] + Math.sin(t * 11) * 0.35];
  if (pose === 'talk') { L = [L[0] + Math.sin(t * 4.1 + seed) * 0.2, L[1], L[2] + Math.sin(t * 3.7 + seed) * 0.3]; R = [R[0] + Math.sin(t * 3.3 + seed * 2) * 0.25, R[1], R[2] + Math.sin(t * 4.4) * 0.3]; }
  if (pose === 'clap') { const c = Math.abs(Math.sin(t * 9)) * 0.25; L = [L[0], L[1] + c, L[2]]; R = [R[0], R[1] + c, R[2]]; }
  if (pose === 'cheer') { const c = Math.sin(t * 8 + seed) * 0.18; L = [L[0], L[1] + c, L[2] + c]; R = [R[0], R[1] - c, R[2] - c]; bob = Math.abs(Math.sin(t * 8 + seed)) * 0.05; }
  let jy = 0;
  for (const j of p.jump ?? []) { const d = t - j; if (d > 0 && d < 0.45) jy = Math.max(jy, Math.sin((d / 0.45) * Math.PI) * 0.16); }
  const lean = (P.lean ?? 0) + (walking ? 0.05 : 0);
  const tilt = (P.tilt ?? 0) * pk + Math.sin(t * 1.3 + seed) * 0.03;
  const eyes = p.eyes ?? [Math.sin(t * 0.7 + seed) * 0.3, 0];
  const hipY = sit ? 0.48 : HIP;
  const ph0 = (t + seed * 0.77) % 3.2;
  if (look.model && CHARS[look.model]) {
    const talkOpen = !!p.talking && Math.abs(Math.sin(t * 13 + seed)) > 0.45;
    return <ModelBody cid={look.model} seed={seed} x={x} y={y + jy} z={z} rotY={rotY} H={H} bob={bob + br} lean={lean} sit={sit}
      motion={{L, R, thL, thR, knL, knR, tilt}} emo={emo} blink={ph0 < 0.12} talk={talkOpen} count={p.count} countSize={p.countSize} t={t} />;
  }

  // ---- материалы ----
  const skinC = look.head ?? SKIN;
  const skin = flat(skinC, {gloss: 0.78, thr: -0.12});
  const stripe = look.stripe ? {stripe: look.stripe, stripeF: look.stripes ?? 16} : {};
  const topM = flat(look.topColor, {gloss: 0.7, ...stripe});
  const shirtC = look.shirt ?? '#F3F0EA';
  const shirtM = flat(shirtC, {gloss: 0.7});
  const sleeveM = look.top === 'vest' ? shirtM : topM;
  const pantM = flat(look.pants, {gloss: 0.7}), shoeM = flat(look.shoes, {gloss: 0.6});
  const shortSleeve = look.top === 'tee' || look.top === 'jersey';

  // моргание и рот
  const ph = (t + seed * 0.77) % 3.2;
  const blink = ph < 0.12;
  const mouth = p.talking ? (Math.abs(Math.sin(t * 13 + seed)) > 0.45 ? 0.35 + 0.65 * Math.abs(Math.sin(t * 7.3 + seed)) : 0) : 0;

  const arm = (side: number, a: Arm) => (
    <group position={[side * (TA * W + 0.042), SH_Y, 0]} rotation={[-a[0], 0, side * a[1]]}>
      <F g={G.sphere} m={sleeveM} s={0.056} ol={ol} />
      <F g={G.upper} m={sleeveM} p={[0, -0.095, 0]} ol={ol} />
      {shortSleeve && <F g={G.cyl} m={sleeveM} p={[0, -0.13, 0]} s={[0.056, 0.03, 0.056]} ol={ol} />}
      <group position={[0, -0.19, 0]} rotation={[-a[2], 0, 0]}>
        <mesh geometry={G.sphereLo} scale={0.049} material={shortSleeve ? skin : sleeveM} />
        <F g={G.fore} m={shortSleeve ? skin : sleeveM} p={[0, -0.09, 0]} ol={ol} />
        {!shortSleeve && <F g={G.cyl} m={sleeveM} p={[0, -0.168, 0]} s={[0.053, 0.03, 0.053]} ol={ol} />}
        <F g={G.sphere} m={skin} p={[0, -0.228, 0.004]} s={[0.04, 0.05, 0.034]} ol={ol} />
        <F g={G.sphere} m={skin} p={[-side * 0.034, -0.212, 0.012]} r={[0, 0, side * 0.5]} s={[0.014, 0.022, 0.014]} ol={ol} />
      </group>
    </group>
  );
  const leg = (side: number, th: number, kn: number) => (
    <group position={[side * 0.053 * W, hipY, 0]} rotation={[th, 0, 0]}>
      <F g={G.thigh} m={pantM} p={[0, -0.145, 0]} ol={ol} />
      <group position={[0, -0.29, 0]} rotation={[kn, 0, 0]}>
        <mesh geometry={G.sphereLo} scale={0.05} material={pantM} />
        <F g={G.shin} m={pantM} p={[0, -0.13, 0]} ol={ol} />
        <F g={G.cyl} m={pantM} p={[0, -0.235, 0]} s={[0.052, 0.03, 0.052]} ol={ol} />
        <group position={[0, -0.27, 0.022]} rotation={[-th - kn, 0, 0]}>
          <F g={G.shoe} m={shoeM} ol={ol} />
          <mesh geometry={G.box} position={[0, -0.026, 0]} scale={[0.104, 0.016, 0.18]} material={flat(look.sole ?? '#F4F1EA', {gloss: 0})} />
        </group>
      </group>
    </group>
  );
  const front = TB + 0.002;
  return (
    <group position={[x, y + jy, z]} rotation={[0, rotY, 0]} scale={H}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, 0]} scale={[0.2 * W, 0.14, 1]}>
        <circleGeometry args={[1, 24]} />
        <meshBasicMaterial color="#0b0d1c" transparent opacity={0.2} depthWrite={false} />
      </mesh>
      <group position={[0, bob + br, 0]} rotation={[lean, 0, 0]}>
        {leg(-1, thL, knL)}{leg(1, thR, knR)}
        <group position={[0, TORSO_C, 0]} scale={[W, 1, 1]}>
          <F g={G.torso} m={topM} ol={ol} />
          {/* шея */}
          <F g={G.cyl} m={skin} p={[0, (NECK[0] + NECK[1]) / 2 - TORSO_C, 0]} s={[0.025, NECK[1] - NECK[0], 0.025]} ol={ol} />
          {look.top === 'hoodie' && (
            <>
              <F g={G.hoodRoll} m={topM} p={[0, TC - 0.005, -0.012]} r={[Math.PI / 2 + 0.25, 0, -1.15 * Math.PI]} ol={ol} />
              <F g={G.sphere} m={topM} p={[0, TC - 0.13, -TB + 0.004]} s={[0.085, 0.12, 0.012]} ol={ol} />
              {[-1, 1].map((s) => <F key={s} g={G.cyl} m={flat(lighter(look.topColor, 1.35))} p={[s * 0.026, TC - 0.08, front + 0.006]} s={[0.006, 0.1, 0.006]} ol={ol} w={0.003} />)}
              <F g={G.box} m={flat(lighter(look.topColor, 1.18), {gloss: 0.5})} p={[0, -0.09, front - 0.002]} s={[0.15, 0.1, 0.012]} ol={ol} w={0.004} />
            </>
          )}
          {(look.top === 'shirt' || look.top === 'cardigan') && (
            <>
              {[-1, 1].map((s) => <F key={s} g={G.box} m={look.top === 'shirt' ? topM : shirtM} p={[s * 0.026, TC - 0.02, front - 0.006]} r={[0.35, 0, s * 0.55]} s={[0.05, 0.03, 0.012]} ol={ol} w={0.004} />)}
              <mesh geometry={G.box} position={[0, -0.02, front + 0.001]} scale={[0.004, 0.42, 0.004]} material={flat('#2B2135', {gloss: 0})} />
              {[0.12, 0.02, -0.08].map((yy) => <mesh key={yy} geometry={G.sphereLo} position={[0.012, yy, front + 0.002]} scale={0.006} material={flat('#2B2135', {gloss: 0})} />)}
            </>
          )}
          {(look.top === 'vest' || look.top === 'suit') && (
            <>
              {/* рубашка в вырезе */}
              <F g={G.box} m={shirtM} p={[0, 0.01, front - 0.003]} s={[0.06, TC * 2 - 0.04, 0.012]} ol={ol} w={0.004} />
              {[-1, 1].map((s) => <F key={'c' + s} g={G.box} m={shirtM} p={[s * 0.022, TC - 0.02, front]} r={[0.35, 0, s * 0.55]} s={[0.045, 0.028, 0.012]} ol={ol} w={0.004} />)}
              {look.top === 'suit' && [-1, 1].map((s) => <F key={'l' + s} g={G.box} m={flat(lighter(look.topColor, 1.08), {gloss: 0.5})} p={[s * 0.048, TC - 0.1, front + 0.004]} r={[0, 0, s * 0.32]} s={[0.035, 0.17, 0.01]} ol={ol} w={0.004} />)}
            </>
          )}
          {(look.tie || look.top === 'suit') && (
            <>
              <F g={G.box} m={flat(look.tie ?? '#2F6FD6', {gloss: 0.6})} p={[0, TC - 0.035, front + 0.008]} s={[0.026, 0.022, 0.012]} ol={ol} w={0.003} />
              <F g={G.box} m={flat(look.tie ?? '#2F6FD6', {gloss: 0.6})} p={[0, TC - 0.15, front + 0.008]} s={[0.022, 0.2, 0.01]} ol={ol} w={0.003} />
            </>
          )}
          {look.top === 'sweater' && <F g={G.cyl} m={flat(lighter(look.topColor, 0.85))} p={[0, -TC + 0.02, 0]} s={[TA + 0.004, 0.04, TB + 0.004]} ol={ol} />}
          {look.top === 'jersey' && <F g={G.box} m={flat('#FFFFFF', {gloss: 0.3})} p={[0, 0.03, front]} s={[0.08, 0.09, 0.01]} ol={ol} w={0.003} />}
          {look.top === 'apron' && <F g={G.box} m={flat('#F5F1E8')} p={[0, -0.05, front + 0.002]} s={[0.2, 0.34, 0.012]} ol={ol} />}
          {look.top === 'cardigan' && <F g={G.box} m={shirtM} p={[0, 0.04, front - 0.002]} s={[0.045, TC * 2 - 0.1, 0.01]} ol={ol} w={0.003} />}
        </group>
        {arm(-1, L)}{arm(1, R)}
        <group position={[0, HEAD_Y, 0]} rotation={[tilt * 0.4, 0, tilt]}>
          <F g={G.head} m={skin} ol={ol} w={W_INK * 1.15} />
          <mesh geometry={faceGeo()} material={faceMat(emo, blink, mouth, eyes[0])} renderOrder={2} />
          <HairMesh look={look} seed={seed} ol={ol} />
          {look.glasses && [-1, 1].map((s) => {
            const c = hp(s * 17, -7, 1.0); const sq = look.glasses === 'square';
            return <mesh key={s} geometry={sq ? G.lensS : G.lensR} position={[c.x, c.y, c.z + 0.012]} rotation={[0, s * 0.3, sq ? Math.PI / 4 : 0]} scale={sq ? [1.05, 0.85, 1] : 1} material={flat(look.glassesColor ?? '#7A3E1E', {gloss: 0})} />;
          })}
          {look.glasses && <mesh geometry={G.box} position={[0, hp(0, -5, 1).y, hp(0, -5, 1).z + 0.012]} scale={[0.03, 0.004, 0.004]} material={flat(look.glassesColor ?? '#7A3E1E', {gloss: 0})} />}
        </group>
        {p.count && <Neon changes={p.count} t={t} size={p.countSize ?? 0.3} position={[0, 1.76, 0]} />}
      </group>
    </group>
  );
};

const ModelBody: React.FC<{cid: string; seed: number; x: number; y: number; z: number; rotY: number; H: number; bob: number; lean: number; sit: boolean;
  motion: any; emo: Emo; blink: boolean; talk: boolean; count?: Change[]; countSize?: number; t: number}> = (q) => {
  const I = useInstance(q.cid, q.seed);
  poseModel(I, q.motion);
  faceFor(I, q.cid, q.emo, q.blink, q.talk);
  return (
    <group position={[q.x, q.y, q.z]} rotation={[0, q.rotY, 0]} scale={q.H}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, 0]} scale={[0.2, 0.14, 1]}>
        <circleGeometry args={[1, 24]} />
        <meshBasicMaterial color="#0b0d1c" transparent opacity={0.2} depthWrite={false} />
      </mesh>
      <group position={[0, q.bob + (q.sit ? 0.48 - I.hip : 0), 0]} rotation={[q.lean, 0, 0]}>
        <primitive object={I.root} />
      </group>
      {q.count && <Neon changes={q.count} t={q.t} size={q.countSize ?? 0.3} position={[0, 1.78, 0]} />}
    </group>
  );
};

// ОБРАЗЦЫ ОБЛИКА. model — готовая модель из Blender (public/characters). Новый персонаж: chars/<id>.json → python tools/make_character.py → {...LOOKS.hero, model: '<id>'}
export const LOOKS: Record<string, Look> = {
  hero: {model: 'hero', top: 'hoodie', topColor: '#3B6FD8', pants: '#26262E', shoes: '#F4F1EC', hair: 'feather', hairColor: '#9A4E22', sweep: -1},
  toby: {model: 'toby', top: 'vest', topColor: '#E03A3A', shirt: '#F3F0EA', pants: '#2E4C8F', shoes: '#F4F1EC', hair: 'feather', hairColor: '#E2B85A'},
  sunny: {model: 'sunny', top: 'tee', topColor: '#F0C44C', stripe: '#2F4A9A', stripes: 16, pants: '#3A3C4A', shoes: '#F4F1EC', hair: 'zigzag', hairColor: '#E8C25A'},
  hale: {model: 'hale', top: 'suit', topColor: '#9A5A2A', tie: '#2F6FD6', pants: '#7A4522', shoes: '#4A2E1C', sole: '#3A2416', hair: 'side', hairColor: '#9E9AA0', glasses: 'square', height: 1.06},
  mom: {model: 'mom', top: 'cardigan', topColor: '#8F5FB8', pants: '#3A3550', shoes: '#4A3030', hair: 'bob', hairColor: '#3B2418', height: 1.08},
  teacher: {model: 'teacher', top: 'shirt', topColor: '#4E9C8F', pants: '#38405C', shoes: '#30282A', hair: 'bun', hairColor: '#5A3522', height: 1.08, glasses: 'round'},
  seller: {model: 'seller', top: 'apron', topColor: '#D9534F', pants: '#3C4B63', shoes: '#2E2A28', hair: 'cap', hairColor: '#F2F2F2', height: 1.06, width: 1.1},
  coach: {model: 'coach', top: 'jersey', topColor: '#2C6BD6', pants: '#23283D', shoes: '#F4F4F4', hair: 'cap', hairColor: '#C8323C', height: 1.08, width: 1.08},
  boss: {model: 'boss', top: 'suit', topColor: '#3D4459', pants: '#2C3142', shoes: '#1E1E22', hair: 'side', hairColor: '#2A1E18', height: 1.1, tie: '#D9534F'},
  grandma: {model: 'grandma', top: 'cardigan', topColor: '#C96F86', pants: '#4D4560', shoes: '#5A3B3B', hair: 'grandma', hairColor: '#B8ADA2', height: 1.0, width: 1.06, glasses: 'round'},
  friend: {model: 'friend', top: 'hoodie', topColor: '#3FB6A8', pants: '#3A3F58', shoes: '#F0ECE2', hair: 'puffs', hairColor: '#2E1C14'},
  rex: {model: 'rex', top: 'hoodie', topColor: '#E03A3A', pants: '#26262E', shoes: '#F4F1EC', hair: 'feather', hairColor: '#2E1C14'},
  maple: {model: 'maple', top: 'hoodie', topColor: '#46B37B', pants: '#26262E', shoes: '#F4F1EC', hair: 'long', hairColor: '#C4652E'},
  gus: {model: 'gus', top: 'hoodie', topColor: '#F0C44C', pants: '#26262E', shoes: '#F4F1EC', hair: 'side', hairColor: '#2E1C14', glasses: 'round'},
  bea: {model: 'bea', top: 'hoodie', topColor: '#E26D9A', pants: '#26262E', shoes: '#F4F1EC', hair: 'bob', hairColor: '#2E1C14'},
  nico: {model: 'nico', top: 'hoodie', topColor: '#9B6BD3', pants: '#26262E', shoes: '#F4F1EC', hair: 'beanie', hairColor: '#3A6FD8'},
  finn: {model: 'finn', top: 'hoodie', topColor: '#3B6FD8', pants: '#26262E', shoes: '#F4F1EC', hair: 'beanie', hairColor: '#3A6FD8', hairUnder: '#9A4E22'},
};
const TOPS = ['#E03A3A', '#3B6FD8', '#46B37B', '#F0C44C', '#9B6BD3', '#3FB6A8', '#F08A3C', '#E26D9A', '#5C6B8A', '#9A5A2A'];
const PANTS = ['#2E4C8F', '#26262E', '#3A3C4A', '#7A4522', '#55506B', '#30343F'];
const HAIRS: Hair[] = ['feather', 'zigzag', 'side', 'bob', 'feather', 'beanie', 'bun', 'curly', 'long', 'cap', 'puffs', 'zigzag'];
const HAIRC = ['#2E1C14', '#6B3E26', '#9A4E22', '#E2B85A', '#C98B3C', '#1B1B22', '#9E9AA0'];
const TOPT: Top[] = ['hoodie', 'hoodie', 'tee', 'vest', 'shirt', 'sweater', 'tee', 'jersey'];
// толпа: детерминированная вариация облика по номеру
export const crowdLook = (i: number, adult = false): Look => {
  const h = (k: number) => ((i * 2654435761 + k * 40503) >>> 0) % 1000 / 1000;
  // если есть готовые персонажи из Blender для толпы (id начинается с crowd_) — берём их
  const pool = charIds().filter((id) => id.startsWith('crowd_'));
  const model = pool.length ? pool[Math.floor(h(14) * pool.length)] : undefined;
  const top = adult ? (['shirt', 'sweater', 'suit', 'hoodie', 'cardigan', 'vest'] as Top[])[Math.floor(h(1) * 6)] : TOPT[Math.floor(h(1) * TOPT.length)];
  return {
    top, topColor: TOPS[Math.floor(h(2) * TOPS.length)], pants: PANTS[Math.floor(h(3) * PANTS.length)],
    shoes: h(4) > 0.3 ? '#F4F1EC' : '#3A3236', sole: '#F2F0EA',
    stripe: top === 'tee' && h(10) > 0.5 ? ['#2F4A9A', '#F4F1EA', '#E03A3A'][Math.floor(h(11) * 3)] : undefined, stripes: 16,
    hair: HAIRS[Math.floor(h(6) * HAIRS.length)], hairColor: HAIRC[Math.floor(h(7) * HAIRC.length)],
    height: (adult ? 1.06 : 0.94) + h(8) * 0.1, width: 0.95 + h(9) * 0.1,
    sweep: h(12) > 0.5 ? 1 : -1, tie: top === 'suit' || (top === 'shirt' && h(13) > 0.6) ? '#2F6FD6' : undefined,
    model, ...(model ? {height: 0.92 + h(8) * 0.1} : {}),
  };
};
