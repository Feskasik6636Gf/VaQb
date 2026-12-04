// Ролик «Что если ты потеряешь все воспоминания» (спелл-би, Пип, дедушка Феликс, кассета).
// Планы — по timeline.json; ракурсы внутри плана — через plan() (пролёты, а не склейки) по НОМЕРАМ СЛОВ озвучки (c.w(i)).
import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import TL from './timeline.json';
import {Stage, CamKey, LightPreset, V3} from '../engine/Stage';
import {Person, LOOKS, Look, crowdLook} from '../engine/Person';
import {Bedroom, Classroom, Corridor, Market, Office, Dining, Hall, B} from '../engine/World';
import {Crowd} from '../engine/Crowd';
import {Paper, InsertDesk} from '../engine/Props';
import {Neon, NEON} from '../engine/Neon';
import {plan, frame, Shot} from '../engine/camera';
import {pop, clamp} from '../engine/juice';

const tl = TL as any;
const FPS = 30;
type Ctx = {t: number; d: number; e: (k: string) => number; T: number; t0: number; w: (i: number) => number};
type Fr = {pos: V3; look: V3; fov: number};
type Mood = 'day' | 'morning' | 'sunset' | 'evening' | 'night';

// ---------- герои ----------
const hero: Look = LOOKS.hero;
const cal: Look = LOOKS.friend;
const tobias: Look = LOOKS.rex;
const wren: Look = LOOKS.bea;
const ollie: Look = {...LOOKS.gus, height: 0.92};
const ezra: Look = {...LOOKS.nico, height: 0.7};
const mom: Look = LOOKS.mom;
const grandpa: Look = {...LOOKS.hero, model: 'felix', height: 0.98};
const judge: Look = LOOKS.teacher;
const judge2: Look = LOOKS.boss;
const doctor: Look = LOOKS.boss;
const abara: Look = LOOKS.coach;

const face = (a: V3, b: V3) => Math.atan2(b[0] - a[0], b[2] - a[2]);
const hd = (p: V3, h = 1): V3 => [p[0], p[1] + 1.3 * h, p[2]];
const at = (c: Ctx, i: number, off = 0) => Math.max(0, c.w(i) + off);
/** список ракурсов: [номер слова, рамка, опции] */
type CamSpec = [number, Fr, Partial<Shot>?];
const cam = (c: Ctx, list: CamSpec[]): CamKey[] => {
  let last = -1;
  const shots: Shot[] = list.map(([wi, f, o], i) => {
    let t = i === 0 ? 0 : at(c, wi, -0.1);
    if (t <= last + 0.9) t = last + 0.9;
    last = t;
    return {t, ...f, ...(o ?? {})};
  });
  return plan(shots, c.d);
};
const cl = (p: V3, h = 1, side = 0, dist = 1.35): Fr => { const f = frame.close(hd(p, h), side, Math.max(dist, 1.35) + 0.3); return {...f, pos: [f.pos[0], f.pos[1] + 0.06, f.pos[2]], look: [f.look[0], f.look[1] + 0.1, f.look[2]], fov: 36}; };
const sit = (p: V3): V3 => [p[0], p[1] - 0.2, p[2]];
const md = (p: V3, h = 1, side = 0, dist = 2.4) => frame.medium(hd(p, h), side, dist);
const wd = (center: V3, dist = 5.5, height = 2.6) => frame.wide(center, dist, height);
const ots = (a: V3, b: V3, side = 1, ha = 1, hb = 1) => frame.ots(hd(a, ha), hd(b, hb), side);
const fr = (pos: V3, look: V3, fov = 40): Fr => ({pos, look, fov});

type ShotDef = {light: LightPreset; keys: (c: Ctx) => CamKey[]; hits?: (c: Ctx) => number[]; body: (c: Ctx) => React.ReactNode; hand?: number; expo?: number; over?: (c: Ctx) => React.ReactNode};

// ---------- сокращения ----------
const PP = (c: Ctx, look: Look, pos: V3, rotY = 0, o: any = {}) => <Person key={o.key ?? JSON.stringify(pos) + look.model} look={look} t={c.t} position={pos} rotY={rotY} {...o} />;
const mood = (m: Mood) => m;

// ---------- Hall: спелл-би ----------
const PH: V3 = [0.1, 0, -1.0];
const PG: V3 = [1.4, 0, -1.0];
const HP: V3 = [0, 1, -13.5];
const JP: V3 = [3.0, 1, -13.3];
const mic = () => (
  <group>
    <B p={[0, 1.55, -12.7]} s={[0.035, 1.1, 0.035]} c="#2B2B33" />
    <B p={[0, 2.12, -12.78]} s={[0.12, 0.09, 0.12]} c="#555" />
    <B p={[0, 1.05, -12.7]} s={[0.35, 0.04, 0.35]} c="#2B2B33" />
  </group>
);
const trophy = (p: V3) => (
  <group position={p}>
    <B p={[0, 0.0, 0]} s={[0.16, 0.05, 0.16]} c="#3A2A20" />
    <B p={[0, 0.12, 0]} s={[0.05, 0.2, 0.05]} c="#E8B53A" />
    <B p={[0, 0.3, 0]} s={[0.2, 0.16, 0.12]} c="#F2C94C" />
  </group>
);
const hallCrowd = (c: Ctx, cheer = false) => <Crowd t={c.t} rows={5} cols={9} origin={[0, 0, -6.2]} dx={1.35} dz={1.1} full={1} cheer={cheer} rotY={Math.PI} emo={cheer ? 'happy' : 'neutral'} />;
const stageScene = (c: Ctx, extra: React.ReactNode) => <><Hall />{mic()}{extra}</>;

const studio = () => (
  <group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[40, 30]} /><meshToonMaterial color="#2B3160" /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, -2]}><circleGeometry args={[6, 64]} /><meshToonMaterial color="#3A4380" /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.015, -2]}><ringGeometry args={[5.9, 6.05, 64]} /><meshBasicMaterial color={NEON.high} /></mesh>
    <mesh position={[0, 6, -9]}><planeGeometry args={[40, 14]} /><meshBasicMaterial color="#1A1F45" /></mesh>
  </group>
);
const neonAt = (changes: {t: number; n: number | string}[], c: Ctx, p: V3, size = 0.8, color?: string) => (
  <group position={p}><Neon changes={changes} t={c.t} size={size} color={color} /></group>
);

// ---------- Corridor ----------
const corridorKids = (c: Ctx, n = 7) => {
  const pos: V3[] = [[-1.2, 0, -3], [1.0, 0, -4.2], [-0.4, 0, -5.2], [1.3, 0, -6.4], [-1.4, 0, -7.2], [0.2, 0, -8], [-0.9, 0, -2]];
  return pos.slice(0, n).map((p, i) => (
    <Person key={i} look={crowdLook(i + 41)} t={c.t} seed={i} position={p} rotY={i % 2 ? -0.5 : 0.4} pose={(['idle', 'talk', 'phone', 'hips', 'idle', 'cross'] as any)[i % 6]} emo={(['happy', 'neutral', 'laugh'] as any)[i % 3]} talking={i % 4 === 1} />
  ));
};
// ---------- Classroom ----------
const classKids = (c: Ctx, skip: number[] = []) => {
  const out: React.ReactNode[] = [];
  for (let r = 0; r < 3; r++) for (let k = 0; k < 4; k++) {
    const x = -3.3 + k * 2.2, z = -4.2 + r * 1.9 + 0.62;
    for (const s of [-0.38, 0.38]) {
      const i = r * 8 + k * 2 + (s > 0 ? 1 : 0);
      if (skip.includes(i)) continue;
      out.push(<Person key={i} look={crowdLook(i + 3)} t={c.t} seed={i} position={[x + s, 0, z]} rotY={Math.PI} pose="sit" emo="neutral" />);
    }
  }
  return out;
};
const CH: V3 = [-1.48, 0, 0.22];   // место героя в классе (ряд 3, левая парта)

// =====================================================================================
const S: Record<string, ShotDef> = {
  // ----- 1. Спелл-би -----
  bee1: {light: 'day', keys: (c) => cam(c, [
      [-1, fr([4.5, 2.9, -2.4], [0, 1.9, -13.5], 52)], [3, md(HP, 1, 0.3, 3.4)], [17, cl(JP, 1.08, -0.3, 2.0)], [23, cl(HP, 1, 0.2, 1.4)]]),
    body: (c) => stageScene(c, <>{hallCrowd(c)}
      {PP(c, hero, HP, 0, {pose: 'idle', emos: [{t: 0, e: 'happy'}, {t: at(c, 9), e: 'worried'}, {t: at(c, 12), e: 'surprised'}], count: [{t: at(c, 11), n: 'NAME: ???'}], countSize: 0.3})}
      {PP(c, judge, JP, face(JP, HP), {pose: 'talk', talking: c.t > at(c, 17) && c.t < at(c, 26), emo: 'neutral'})}</>)},
  bee2: {light: 'day', hits: (c) => [at(c, 38)], keys: (c) => cam(c, [
      [27, cl(HP, 1, -0.2, 1.3)], [36, md(HP, 1, 0, 4.0)], [40, cl(JP, 1.08, -0.3, 1.9)], [48, fr([0.6, 0.55, -11.6], [0, 0.15, -13.5], 40)]]),
    body: (c) => stageScene(c, <>{hallCrowd(c)}
      {PP(c, hero, HP, 0, {pose: 'idle', emo: 'surprised', talking: c.t < at(c, 35)})}
      {PP(c, c.t > at(c, 43) ? judge2 : judge, JP, face(JP, HP), {pose: 'idle', emo: c.t > at(c, 43) ? 'worried' : 'neutral', key: 'j'})}</>)},
  bee3: {light: 'day', keys: (c) => cam(c, [[56, wd([0, 1, -9], 8.5, 3.0)], [64, md(HP, 1, 0, 3.4)], [70, cl(HP, 1, 0.2, 1.5)]]),
    body: (c) => stageScene(c, <>{hallCrowd(c)}{PP(c, hero, HP, 0, {pose: 'idle', emo: 'worried', eyes: [0, 1]})}{PP(c, judge2, JP, face(JP, HP), {emo: 'worried'})}</>),
    over: (c) => {
      const a = at(c, 68), b = at(c, 70);
      const op = c.t < a ? 0 : c.t < b ? clamp((c.t - a) / (b - a)) : clamp(1 - (c.t - b) / 0.6);
      return op > 0 ? <AbsoluteFill style={{background: '#000', opacity: op}}><div style={{position: 'absolute', left: 0, right: 0, top: '50%', height: 4, background: '#fff', opacity: op > 0.8 ? 1 : 0, transform: `scaleX(${op > 0.8 ? 0.3 : 1})`, margin: '0 auto', width: '100%'}} /></AbsoluteFill> : null;
    }},
  bee4: {light: 'day', keys: (c) => cam(c, [
      [74, fr([1.4, 2.2, -14.7], [0, 1.5, -6], 54)], [83, cl(HP, 1, -0.2, 1.4)], [89, md(HP, 1, 0, 3.0)], [97, wd([0, 1, -8], 8.0, 3.0)]]),
    body: (c) => stageScene(c, <>{hallCrowd(c, c.t > at(c, 99))}
      {PP(c, hero, HP, 0, {pose: 'idle', emos: [{t: 0, e: 'worried'}, {t: at(c, 85), e: 'happy'}, {t: at(c, 89), e: 'surprised'}], talking: c.t > at(c, 83) && c.t < at(c, 88)})}
      {PP(c, judge2, JP, face(JP, HP), {pose: 'clap', emo: 'happy'})}
      {neonAt([{t: at(c, 83), n: 'E P H E M E R A L'}], c, [0, 3.2, -13.5], 0.7, NEON.high)}</>)},
  trophy: {light: 'day', keys: (c) => cam(c, [[101, md(HP, 1, 0.3, 3.0)], [106, cl(HP, 1, -0.2, 1.3)], [115, cl(JP, 1.08, -0.2, 1.9)], [120, cl(HP, 1, 0.1, 1.3)]]),
    body: (c) => stageScene(c, <>{hallCrowd(c, true)}
      {PP(c, hero, HP, 0, {pose: c.t > at(c, 106) ? 'hold' : 'idle', emos: [{t: 0, e: 'happy'}, {t: at(c, 115), e: 'worried'}, {t: at(c, 120), e: 'surprised'}], count: [{t: at(c, 121), n: 'MEMORIES: 0'}], countSize: 0.3})}
      {PP(c, LOOKS.seller, [-1.0, 1, -13.2], face([-1, 1, -13.2], HP), {pose: c.t < at(c, 106) ? 'present' : 'clap', emo: 'happy'})}
      {c.t > at(c, 106) && trophy([0.18, 1.45, -13.2])}</>)},

  // ----- 2. Мама / врач -----
  momBack: {light: 'day', keys: (c) => {
      const a: V3 = [-1.4, 1, -9.3], m: V3 = [-0.1, 1, -9.0];
      return cam(c, [[125, wd([-0.8, 1, -9.2], 5.0, 2.2)], [130, cl(m, 1.08, 0.3, 1.6)], [147, ots(a, m, 1)], [154, cl(a, 1, -0.2, 1.3)], [170, cl(m, 1.08, 0.3, 1.6)]]);
    },
    body: (c) => { const a: V3 = [-1.4, 1, -9.3], m: V3 = [-0.1, 1, -9.0];
      return stageScene(c, <>{PP(c, hero, a, face(a, m), {pose: 'idle', emo: c.t > at(c, 163) ? 'neutral' : 'surprised'})}
      {PP(c, mom, m, face(m, a), {pose: 'talk', talking: c.t > at(c, 147) && c.t < at(c, 152), emos: [{t: 0, e: 'happy'}, {t: at(c, 133), e: 'sad'}, {t: at(c, 147), e: 'worried'}, {t: at(c, 170), e: 'laugh'}]})}
      <B p={[2.2, 0.35, -9.6]} s={[0.8, 0.7, 0.8]} c="#6A4A38" /></>); }},
  doctor: {light: 'office', keys: (c) => cam(c, [[183, fr([0.3, 1.9, 0.6], [0, 1.1, -3.6], 46)], [187, cl([-0.9, 0, -2.6], 1.1, 0.3, 1.7)], [196, cl([0.9, 0, -4.6], 1.0, 0.3, 1.6)], [201, md([-0.9, 0, -2.6], 1.1, 0, 2.6)], [210, cl([0.9, 0, -4.6], 1.0, -0.4, 1.8)]]),
    body: (c) => <><Office interview />
      {PP(c, doctor, [-0.9, 0, -2.6], 0.3, {pose: 'talk', talking: c.t > at(c, 185) && c.t < at(c, 201), emo: 'neutral', key: 'd'})}
      {PP(c, hero, [0.9, 0, -4.6], Math.PI - 0.3, {pose: 'sit', emo: 'neutral', key: 'h'})}</>},
  doctor2: {light: 'office', keys: (c) => cam(c, [[225, md([0.9, 0, -4.6], 1.0, 0.3, 2.8)], [230, cl([0.9, 0, -4.6], 1.0, 0.2, 1.4)], [238, fr([0.1, 1.9, -0.8], [0, 1.1, -3.8], 44)]]),
    body: (c) => <><Office interview />
      {PP(c, hero, [0.9, 0, -4.6], Math.PI - 0.3, {pose: 'sit', emo: 'sad', key: 'h', count: [{t: at(c, 230), n: 'DAYS LIVED: 0'}], countSize: 0.3})}
      {PP(c, doctor, [-0.9, 0, -2.6], 0.3, {emo: 'neutral', key: 'd'})}</>},
  house: {light: 'sunset', keys: (c) => cam(c, [[246, wd([0, 0, -2], 6.5, 2.4)], [254, md([0.5, 0, -2.2], 1.08, 0.3, 3.0)], [262, cl([-0.6, 0, -2.6], 0.7, 0.2, 1.4)], [268, md([-0.6, 0, -2.6], 0.7, 0, 2.4)]]),
    body: (c) => <><Market mood="sunset" />
      {PP(c, mom, [0.8, 0, -1.8], 2.2, {pose: 'point', talking: c.t < at(c, 264), emo: 'happy', key: 'm'})}
      {PP(c, hero, [-0.4, 0, -1.4], 0.6, {pose: 'idle', emo: 'neutral', key: 'h'})}
      {PP(c, ezra, [-1.6, 0, -2.8], 0.4, {pose: 'hold', emo: 'happy', key: 'e'})}</>},
  shoebox0: {light: 'warm', keys: (c) => cam(c, [[275, wd([-0.5, 0, -3.5], 5.5, 2.0)], [280, fr([-1.4, 0.5, -1.2], [-1.4, 0.2, -3.4], 42)], [296, fr([0, 4.3, 1.1], [0, 0.8, -0.1], 38), {cut: true}]]),
    body: (c) => c.t < at(c, 295) ? <><Bedroom mood="evening" />
      {PP(c, hero, [-0.5, 0, -2.6], 0.2, {pose: 'point', emo: 'surprised', key: 'h'})}
      <B p={[-1.4, 0.12, -4.1]} s={[0.5, 0.22, 0.3]} c="#C79A62" /><B p={[-1.4, 0.24, -4.1]} s={[0.52, 0.03, 0.32]} c="#E8E1CF" /></>
      : <><InsertDesk /><Paper t={c.t} lines={[
        {t: -1, y: 0.9, text: 'DON\'T OPEN THIS', size: 92, color: '#2E3350'}, {t: at(c, 297), y: 0.4, text: 'UNTIL YOU REALLY', size: 92, color: '#2E3350'}, {t: at(c, 299), y: -0.1, text: 'NEED IT.', size: 110, color: '#D9364F'},
        {t: at(c, 304), y: -0.9, text: '- you', size: 110, font: 'Caveat', color: '#2E7D6A'}]} /></>},
  lightest: {light: 'morning', keys: (c) => cam(c, [[306, md([-0.6, 0, -3.3], 1, 0, 3.6)], [310, cl([-0.6, 0, -3.3], 1, -0.2, 1.7)], [316, wd([-0.6, 0, -3.4], 5.5, 2.2)]]),
    body: (c) => <><Bedroom mood="morning" />
      {PP(c, hero, [-0.6, 0, -3.3], 0.25, {poses: [{t: 0, p: 'idle'}, {t: at(c, 309), p: 'cheer'}], emos: [{t: 0, e: 'happy'}, {t: at(c, 309), e: 'laugh'}], jump: [at(c, 309), at(c, 312)], count: [{t: at(c, 311), n: 'FEELS LIGHT'}], countSize: 0.3})}</>},
  forget: {light: 'morning', keys: (c) => cam(c, [[321, cl([-0.6, 0, -3.3], 1, 0.2, 1.5)], [331, md([-0.6, 0, -3.3], 1, -0.3, 2.8)]]),
    body: (c) => <><Bedroom mood="morning" />
      {PP(c, hero, [-0.6, 0, -3.3], 0.25, {pose: 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 330), e: 'sad'}], count: [{t: at(c, 321), n: 'MONDAY: ?'}, {t: at(c, 330), n: 'GUINEA PIG: ?'}], countSize: 0.3})}</>},
  embar: {light: 'day', keys: (c) => cam(c, [[337, md(CH, 1, -0.3, 2.6)], [345, cl(CH, 1, 0.3, 1.4)], [352, fr([-0.2, 2.6, 2.6], [-1.2, 0.9, -3.4], 48)]]),
    body: (c) => <><Classroom mood="morning" />{classKids(c, [8 * 2 + 2])}
      {PP(c, hero, CH, Math.PI, {pose: 'sit', emos: [{t: 0, e: 'neutral'}, {t: at(c, 345), e: 'shy'}, {t: at(c, 358), e: 'happy'}], count: [{t: at(c, 342), n: '...'}], countSize: 0.3, key: 'h'})}</>},
  pickle: {light: 'day', keys: (c) => cam(c, [[361, fr([-0.9, 1.4, -1.1], [-1.48, 1.3, 0.22], 46)], [366, cl([-1.28, 0, 0.22], 1, 0.3, 1.4)], [379, cl([-2.2, 0, 0.22], 1, 0.4, 1.7)], [386, md(CH, 1, 0, 2.4)], [396, cl(CH, 1, 0.3, 1.3)]]),
    body: (c) => <><Classroom />{classKids(c, [8 * 2 + 2, 8 * 2 + 3])}
      {PP(c, hero, CH, Math.PI + 0.35, {pose: 'sit', emos: [{t: 0, e: 'neutral'}, {t: at(c, 371), e: 'awe'}], key: 'h'})}
      {PP(c, cal, [-0.85, 0, 0.22], Math.PI - 0.6, {pose: 'sit', emos: [{t: 0, e: 'neutral'}, {t: at(c, 383), e: 'surprised'}], key: 'c', talking: c.t > at(c, 389) && c.t < at(c, 395)})}
      <B p={[-1.45, 0.82, -0.05]} s={[0.1, 0.1, 0.1]} c="#7DBE4A" /></>},
  locker: {light: 'day', keys: (c) => cam(c, [[396, wd([0, 1, -2.5], 5.0, 2.4)], [404, cl([0.1, 0, -3.4], 1, 0.3, 1.5)], [418, ots([0.7, 0, -3.8], [-0.1, 0, -3.4], 1)], [430, cl([0.7, 0, -3.8], 1, -0.2, 1.6)], [439, wd([0, 1, -3.5], 6.0, 2.2)]]),
    body: (c) => <><Corridor />{corridorKids(c, 4)}
      {PP(c, hero, [-0.1, 0, -3.4], 0.7, {pose: 'idle', emos: [{t: 0, e: 'happy'}, {t: at(c, 410), e: 'surprised'}, {t: at(c, 417), e: 'happy'}], talking: c.t > at(c, 417) && c.t < at(c, 429), key: 'h'})}
      {PP(c, tobias, [0.8, 0, -3.8], -1.9, {pose: c.t < at(c, 409) ? 'point' : 'cross', emos: [{t: 0, e: 'smug'}, {t: at(c, 430), e: 'worried'}], key: 't'})}</>},
  wren1: {light: 'day', keys: (c) => cam(c, [[446, fr([-0.4, 1.5, -0.4], [-1.3, 1.25, 0.22], 46)], [450, cl([-0.8, 0, 0.22], 1, 0.3, 1.5)], [470, cl(CH, 1, -0.3, 1.4)], [480, md([-1.15, 0, 0.22], 1, 0, 2.4)]]),
    body: (c) => <><Classroom />{classKids(c, [8 * 2 + 2, 8 * 2 + 3])}
      {PP(c, hero, CH, Math.PI - 0.5, {pose: 'sit', emos: [{t: 0, e: 'neutral'}, {t: at(c, 473), e: 'happy'}, {t: at(c, 486), e: 'shy'}], talking: c.t > at(c, 473) && c.t < at(c, 478), key: 'h'})}
      {PP(c, wren, [-0.82, 0, 0.22], Math.PI + 0.4, {pose: 'sit', emos: [{t: 0, e: 'neutral'}, {t: at(c, 484), e: 'happy'}], talking: c.t > at(c, 450) && c.t < at(c, 466), key: 'w'})}</>},

  // ----- 3. Истории -----
  stories: {light: 'day', keys: (c) => cam(c, [[495, wd([0, 1, -2.5], 5.0, 2.3)], [504, ots([0.6, 0, -3.2], [-0.6, 0, -2.6], 1)], [511, cl([-1.0, 0, -3.2], 1.0, 0.2, 1.5)], [517, cl([0.6, 0, -3.2], 1, -0.3, 1.5)]]),
    body: (c) => <><Corridor />{corridorKids(c, 3)}
      {PP(c, hero, [-0.6, 0, -2.6], 0.5, {pose: 'idle', emo: 'neutral', key: 'h'})}
      {PP(c, cal, [-1.0, 0, -3.8], 0.1, {pose: 'talk', talking: c.t > at(c, 508) && c.t < at(c, 515), emo: 'smug', count: [{t: at(c, 511), n: 'YOU OWE ME $40'}], countSize: 0.3, key: 'c'})}
      {PP(c, tobias, [0.7, 0, -3.4], -0.5, {pose: 'talk', talking: c.t > at(c, 514), emo: 'happy', count: [{t: at(c, 518), n: 'BEST FRIENDS'}], countSize: 0.3, key: 't'})}</>},
  storiesB: {light: 'day', keys: (c) => cam(c, [[529, cl([-0.9, 0, -3.3], 1, 0.2, 1.5)], [541, cl([0.8, 0, -3.3], 0.7, -0.2, 1.3)], [558, cl([0, 0, -3.5], 1.08, 0, 1.7)]]),
    body: (c) => <><Corridor />
      {PP(c, wren, [-0.9, 0, -3.3], 0.3, {pose: 'shy', talking: c.t > at(c, 529) && c.t < at(c, 540), emo: 'shy', count: [{t: at(c, 535), n: 'WINTER DANCE'}], countSize: 0.3, key: 'w'})}
      {PP(c, ezra, [0.8, 0, -3.3], -0.3, {pose: 'hold', talking: c.t > at(c, 541) && c.t < at(c, 556), emo: 'smug', count: [{t: at(c, 548), n: 'ALL YOUR GAMES'}], countSize: 0.3, key: 'e'})}
      {PP(c, mom, [0, 0, -3.5], 0, {pose: 'talk', talking: c.t > at(c, 560), emo: 'happy', count: [{t: at(c, 567), n: 'PANCAKES ON SUNDAY'}], countSize: 0.3, key: 'm'})}</>},
  storiesC: {light: 'day', keys: (c) => cam(c, [[574, cl([0.6, 0, -3.3], 1.08, -0.2, 1.7)], [582, md([-0.3, 0, -3.0], 1, 0, 3.0)], [596, cl([-0.3, 0, -3.0], 1, 0.2, 1.3)]]),
    body: (c) => <><Corridor />
      {PP(c, abara, [0.6, 0, -3.3], -0.4, {pose: 'talk', talking: c.t > at(c, 574) && c.t < at(c, 581), emo: 'happy', count: [{t: at(c, 578), n: 'MATH: NATURAL'}], countSize: 0.3, key: 'a'})}
      {PP(c, {...hero, topColor: c.t > at(c, 591) ? '#46B37B' : c.t > at(c, 586) ? '#E03A3A' : '#3B6FD8'}, [-0.3, 0, -3.0], 0.9, {pose: 'idle', emo: 'worried', key: 'h', count: [{t: at(c, 586), n: 'WHO AM I?'}], countSize: 0.3})}</>},
  storiesD: {light: 'day', keys: (c) => cam(c, [[604, ots([-0.3, 0, -3.0], [-1.0, 0, -3.8], 1)], [611, md([-0.3, 0, -3.0], 1, 0, 2.8)], [620, cl([-0.3, 0, -3.0], 1, 0.3, 1.4)], [630, wd([0, 1, -3.0], 5.0, 2.2)], [641, cl([-0.3, 0, -3.0], 1, 0, 1.3)]]),
    body: (c) => <><Corridor />
      {PP(c, cal, [-1.0, 0, -3.8], 0.2, {pose: 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 607), e: 'smug'}], key: 'c'})}
      {PP(c, hero, [-0.3, 0, -3.0], 0.9, {pose: c.t < at(c, 610) ? 'present' : 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 630), e: 'laugh'}, {t: at(c, 641), e: 'sad'}], key: 'h', count: c.t > at(c, 641) ? [{t: at(c, 644), n: 'WHERE AM I?'}] : undefined, countSize: 0.3})}</>},

  amnesia: {light: 'warm', hand: 0.6, keys: (c) => cam(c, [[648, fr([0, 4.5, 1.2], [0, 0.8, -0.1], 38)], [677, fr([0, 4.0, 0.95], [0, 0.8, -0.05], 38)]]),
    body: (c) => <><InsertDesk /><Paper t={c.t} color="#FFFDF6" lines={[
      {t: -1, y: 1.15, text: 'AMNESIA', size: 100, color: '#5C6B8A'},
      {t: at(c, 655), y: 0.55, text: 'they lose: stories', size: 92, font: 'Caveat', color: '#D9364F'},
      {t: at(c, 659), y: -0.05, text: 'they keep: who they are', size: 92, font: 'Caveat', color: '#2E7D6A'},
      {t: at(c, 667), y: -0.6, text: 'tastes · jokes', size: 80, color: '#2E3350'},
      {t: at(c, 670), y: -1.15, text: 'how they treat people', size: 80, color: '#2E3350'}]} /></>},
  hallway: {light: 'day', keys: (c) => cam(c, [[699, cl([-0.3, 0, -2.4], 1, 0.3, 1.6)], [704, ots([0.5, 0, -3.6], [-0.3, 0, -2.4], 1)], [711, wd([0, 1, -4.0], 6.0, 2.4)], [726, cl([1.0, 0, -6.4], 0.92, 0.2, 1.5)], [733, md([-0.3, 0, -2.4], 1, 0, 3.0)]]),
    body: (c) => <><Corridor />{corridorKids(c, 2)}
      {PP(c, hero, [-0.3, 0, -2.4], 0.3, {pose: 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 731), e: 'worried'}], key: 'h', count: [{t: at(c, 728), n: 'WHAT TO DO?'}], countSize: 0.3})}
      {PP(c, tobias, [0.5, 0, -3.6], -1.0, {pose: 'point', talking: c.t < at(c, 711), emo: 'smug', key: 't'})}
      {PP(c, ollie, [1.0, 0, -6.4], 0.2, {pose: 'hold', emo: 'neutral', key: 'o'})}</>},
  hallway2: {light: 'day', keys: (c) => cam(c, [[740, fr([-0.8, 1.7, 0.2], [0.4, 1.2, -4.6], 38)], [748, cl([1.0, 0, -4.8], 0.92, 0.2, 1.4)], [755, md([0.1, 0, -4.2], 1, 0, 2.6)], [765, cl([-0.3, 0, -2.4], 1, 0.2, 1.4)], [775, wd([0, 1, -4.0], 6.5, 2.4)]]),
    body: (c) => {
      const hz = c.t < at(c, 757) ? clamp((c.t - at(c, 735)) / (at(c, 757) - at(c, 735))) : 0;
      const away = c.t > at(c, 772) ? clamp((c.t - at(c, 772)) / 5) : 0;
      return <><Corridor />
      {PP(c, tobias, [0.6, 0, -2.8], -0.6, {pose: 'cross', emo: 'smug', key: 't'})}
      {PP(c, ollie, [1.0, 0, -4.8], 0.5, {pose: 'hold', emos: [{t: 0, e: 'neutral'}, {t: at(c, 740), e: 'worried'}, {t: at(c, 750), e: 'sad'}], key: 'o'})}
      {PP(c, hero, [-0.4 + 0.9 * hz - 0.9 * away, 0, -2.2 - 1.2 * hz - 2 * away], 0.8 + (away ? Math.PI : 0), {pose: 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 757), e: 'sad'}], key: 'h'})}</>;
    }},
  nobody: {light: 'night', keys: (c) => cam(c, [[785, md([-0.6, 0, -3.3], 1, 0, 3.4)], [794, cl([-0.6, 0, -3.3], 1, 0.2, 1.5)], [800, wd([-0.6, 0, -3.5], 6.0, 2.4)]]),
    body: (c) => <><Bedroom mood="night" />{PP(c, hero, [-0.6, 0, -3.3], 0.25, {pose: 'idle', emos: [{t: 0, e: 'sad'}, {t: at(c, 803), e: 'worried'}], key: 'h', count: [{t: at(c, 800), n: 'WHO NEEDS ME?'}], countSize: 0.3})}</>},

  // ----- 4. Дедушка -----
  dinner: {light: 'warm', keys: (c) => cam(c, [[809, fr([0.4, 1.7, 2.6], [0.3, 1.2, -2.6], 46)], [820, cl(sit([1.95, 0, -2.6]), 1.02, 0.3, 1.6)], [836, cl(sit([1.95, 0, -2.6]), 1.02, -0.3, 1.4)], [850, md([0.4, 0, -1.2], 1, 0, 3.2)], [858, cl([0.5, 0, -1.2], 1, 0.2, 1.5)]]),
    body: (c) => <><Dining />
      {PP(c, grandpa, [1.95, 0, -2.5], -0.6, {pose: 'sit', emo: 'neutral', key: 'g', eyes: [0, 0.6]})}
      {PP(c, mom, [-0.6, 0, -3.5], 0, {pose: 'sit', emo: 'neutral', key: 'm'})}
      {PP(c, ezra, [0.7, 0, -3.5], 0, {pose: 'sit', emo: 'happy', key: 'e'})}
      {PP(c, hero, [0.5, 0, -1.2], 1.6, {pose: 'idle', emo: 'neutral', key: 'h'})}</>},
  dinner2: {light: 'warm', keys: (c) => cam(c, [[864, ots([0.5, 0, -1.2], [1.95, 0, -2.5], 1, 1, 1.02)], [868, cl([0.5, 0, -1.2], 1, 0.2, 1.4)], [873, cl(sit([1.95, 0, -2.5]), 1.02, 0.3, 1.5)], [884, cl(sit([-0.6, 0, -3.5]), 1.08, 0.3, 1.6)], [892, md([0.5, 0, -2], 1, 0, 3.6)]]),
    body: (c) => <><Dining />
      {PP(c, grandpa, [1.95, 0, -2.5], -0.6, {pose: 'sit', emos: [{t: 0, e: 'neutral'}, {t: at(c, 873), e: 'happy'}], talking: (c.t > at(c, 864) && c.t < at(c, 867)) || (c.t > at(c, 872) && c.t < at(c, 878)), key: 'g'})}
      {PP(c, mom, [-0.6, 0, -3.5], 0, {pose: c.t > at(c, 885) ? 'facepalm' : 'sit', emos: [{t: 0, e: 'neutral'}, {t: at(c, 885), e: 'sad'}], key: 'm'})}
      {PP(c, ezra, [0.7, 0, -3.5], 0, {pose: 'sit', emo: 'neutral', key: 'e'})}
      {PP(c, hero, [0.5, 0, -1.2], 1.6, {pose: 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 868), e: 'worried'}], talking: c.t > at(c, 869) && c.t < at(c, 871), key: 'h'})}</>},
  porch: {light: 'warm', keys: (c) => cam(c, [[900, fr([0.8, 1.8, 2.6], [0.8, 1.1, -1.3], 46)], [906, cl(PH, 1, 0.3, 1.5)], [919, cl(PG, 0.98, -0.3, 1.5)], [931, md([0.8, 0, -1.0], 1, 0, 3.4)]]),
    body: (c) => <><Dining mood="evening" />
      {PP(c, hero, PH, 0.5, {pose: 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 920), e: 'worried'}], talking: c.t > at(c, 914) && c.t < at(c, 922), key: 'h'})}
      {PP(c, grandpa, PG, -0.5, {pose: 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 922), e: 'happy'}], talking: c.t > at(c, 922) && c.t < at(c, 924), key: 'g'})}</>},
  porch2: {light: 'warm', keys: (c) => cam(c, [[941, md([0.8, 0, -1.0], 1, 0, 3.0)], [947, cl(PG, 0.98, -0.3, 1.5)], [956, cl(PG, 0.98, 0.3, 1.4)], [966, cl(PH, 1, 0.2, 1.4)], [976, fr([0.8, 1.8, 2.6], [0.8, 1.1, -1.3], 46)]]),
    body: (c) => <><Dining mood="evening" />
      {PP(c, hero, PH, 0.5, {pose: 'idle', emos: [{t: 0, e: 'happy'}, {t: at(c, 972), e: 'happy'}], talking: c.t > at(c, 972) && c.t < at(c, 975), key: 'h', count: c.t > at(c, 980) ? undefined : undefined})}
      {PP(c, grandpa, PG, -0.5, {pose: 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 955), e: 'awe'}, {t: at(c, 966), e: 'happy'}], talking: c.t > at(c, 965) && c.t < at(c, 971), key: 'g'})}
      {c.t > at(c, 942) && c.t < at(c, 955) && <B p={[0.9, 1.0, -0.8]} s={[0.4, 0.14, 0.3]} c="#C96F86" />}</>},
  sat1: {light: 'night', keys: (c) => cam(c, [[986, fr([0, 1.7, 3.0], [0, 1.2, -5], 46)], [996, cl([0.1, 0, -6.2], 1.02, 0.3, 1.8)], [1010, md([0.1, 0, -6.2], 1.02, 0, 3.0)], [1021, cl([0.1, 0, -6.2], 1.02, -0.3, 1.5)], [1030, cl([0.0, 0, -4.2], 1, 0.3, 1.4)]]),
    body: (c) => <><Corridor mood="evening" />
      {PP(c, grandpa, [0.1, 0, -6.2], 0.1, {pose: 'idle', emos: [{t: 0, e: 'sad'}, {t: at(c, 1020), e: 'sad'}], key: 'g'})}
      {PP(c, hero, [0.0, 0, -4.2], Math.PI, {pose: 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 1021), e: 'worried'}], talking: c.t > at(c, 1021) && c.t < at(c, 1024), key: 'h'})}</>},
  sat2: {light: 'night', keys: (c) => cam(c, [[1041, cl([0.1, 0, -6.2], 1.02, 0.3, 1.4)], [1050, md([0.1, 0, -6.2], 1.02, 0, 2.6)], [1062, cl([0.0, 0, -4.2], 1, 0.3, 1.4)], [1070, cl([0.1, 0, -6.2], 1.02, -0.2, 1.3)]]),
    body: (c) => <><Corridor mood="evening" />
      {PP(c, grandpa, [0.1, 0, -6.2], 0.1, {pose: 'talk', emo: 'sad', talking: c.t > at(c, 1041) && c.t < at(c, 1075), key: 'g', count: [{t: at(c, 1041), n: 'WHERE\'S PIP?'}], countSize: 0.3})}
      {PP(c, hero, [0.0, 0, -4.2], Math.PI, {pose: 'idle', emo: 'worried', key: 'h'})}</>},
  momFloor: {light: 'night', keys: (c) => cam(c, [[1076, wd([0, 0, -4.5], 5.5, 2.0)], [1084, cl([1.1, 0, -4.0], 1.08, -0.3, 1.5)], [1100, ots([0, 0, -3.4], [1.1, 0, -4.0], 1)], [1110, cl([0, 0, -3.4], 1, 0.2, 1.4)]]),
    body: (c) => <><Corridor mood="evening" />
      {PP(c, mom, [1.1, -0.3, -4.0], -0.2, {pose: 'sit', emos: [{t: 0, e: 'worried'}, {t: at(c, 1100), e: 'sad'}], talking: c.t > at(c, 1096) && c.t < at(c, 1130), key: 'm'})}
      {PP(c, hero, [0, 0, -3.4], 1.2, {pose: 'idle', emo: 'worried', key: 'h'})}
      {PP(c, grandpa, [-1.2, 0, -3.6], 0.8, {pose: 'idle', emo: 'neutral', key: 'g'})}</>},
  momFloor2: {light: 'night', keys: (c) => cam(c, [[1131, cl([0, 0, -3.4], 1, 0.2, 1.4)], [1143, md([0, 0, -3.4], 1, 0, 3.0)], [1155, cl([1.1, 0, -4.0], 1.08, -0.3, 1.5)], [1164, cl([0, 0, -3.4], 1, -0.2, 1.3)]]),
    body: (c) => <><Corridor mood="evening" />
      {PP(c, mom, [1.1, -0.3, -4.0], -0.2, {pose: 'sit', emos: [{t: 0, e: 'sad'}, {t: at(c, 1160), e: 'neutral'}], talking: c.t > at(c, 1131) && c.t < at(c, 1160), key: 'm'})}
      {PP(c, hero, [0, 0, -3.4], 1.2, {pose: 'idle', emos: [{t: 0, e: 'worried'}, {t: at(c, 1159), e: 'sad'}], key: 'h', count: [{t: at(c, 1159), n: 'HIS MEMORY: YOU'}], countSize: 0.3})}
      {PP(c, grandpa, [-1.2, 0, -3.6], 0.8, {pose: 'idle', emo: 'neutral', key: 'g'})}</>},

  // ----- 5. Кассета -----
  shoebox: {light: 'night', keys: (c) => cam(c, [[1173, md([-0.6, 0, -3.3], 1, 0, 3.2)], [1180, cl([-0.6, 0, -3.3], 1, 0.3, 1.3)], [1194, fr([-0.6, 1.9, -2.2], [-0.6, 0.6, -3.4], 38)], [1209, cl([-0.6, 0, -3.3], 1, -0.2, 1.3)]]),
    body: (c) => <><Bedroom mood="night" />
      {PP(c, hero, [-0.6, 0, -3.3], 0.1, {pose: 'hold', emos: [{t: 0, e: 'neutral'}, {t: at(c, 1195), e: 'surprised'}], key: 'h'})}
      <B p={[-0.6, 0.65, -2.95]} s={[0.4, 0.22, 0.28]} c="#C79A62" />
      {c.t > at(c, 1194) && <><B p={[-0.82, 0.8, -2.8]} s={[0.12, 0.1, 0.08]} c="#4A4A55" /><B p={[-0.55, 0.8, -2.8]} s={[0.1, 0.12, 0.08]} c="#F2C94C" /></>}</>},
  tape: {light: 'warm', hand: 0.6, keys: (c) => cam(c, [[1221, fr([0, 4.3, 1.1], [0, 0.8, -0.1], 38)], [1260, fr([0, 4.0, 0.95], [0, 0.8, -0.05], 38)]]),
    body: (c) => <><InsertDesk /><Paper t={c.t} lines={[
      {t: -1, y: 1.1, text: 'THE TAPE', size: 90, color: '#2E3350'},
      {t: at(c, 1222), y: 0.55, text: '"Hey. It\'s me."', size: 100, font: 'Caveat', color: '#2E7D6A'},
      {t: at(c, 1239), y: -0.05, text: 'if you don\'t know who you are', size: 84, font: 'Caveat', color: '#2E3350'},
      {t: at(c, 1244), y: -0.6, text: 'that\'s okay.', size: 100, font: 'Caveat', color: '#D9364F'}]} /></>},
  tape2: {light: 'warm', hand: 0.6, keys: (c) => cam(c, [[1268, fr([0, 4.5, 1.2], [0, 0.8, -0.1], 38)], [1300, fr([0, 4.0, 0.95], [0, 0.8, -0.05], 38)]]),
    body: (c) => <><InsertDesk /><Paper t={c.t} color="#FFFDF6" lines={[
      {t: at(c, 1268), y: 1.1, text: 'GRANDPA CALLS "PIP".', size: 80, color: '#2E3350'},
      {t: at(c, 1271), y: 0.55, text: '1. a lemon drop', size: 92, font: 'Caveat', color: '#2E7D6A'},
      {t: at(c, 1276), y: 0.0, text: '   in his left pocket', size: 84, font: 'Caveat', color: '#2E7D6A'},
      {t: at(c, 1284), y: -0.55, text: '2. hum the fishing song', size: 92, font: 'Caveat', color: '#2E3350'},
      {t: at(c, 1300), y: -1.1, text: 'up · up · down', size: 100, font: 'Caveat', color: '#D9364F'},
      {t: at(c, 1309), y: -1.65, text: '3. don\'t cry', size: 100, font: 'Caveat', color: '#2E3350'}]} /></>},
  click: {light: 'night', hits: (c) => [c.e('click')], keys: (c) => cam(c, [[1339, cl([-0.6, 0, -3.3], 1, 0.1, 1.3)], [1348, fr([-0.6, 1.4, -2.2], [-0.6, 1.0, -3.4], 38)], [1356, wd([-0.4, 0, -3.5], 6.0, 2.2)], [1370, cl([-0.6, 0, -3.3], 1, 0.3, 1.3)]]),
    body: (c) => <><Bedroom mood="night" />
      {PP(c, hero, [-0.6, 0, -3.3], 0.1, {pose: 'hold', emos: [{t: 0, e: 'sad'}, {t: at(c, 1342), e: 'worried'}, {t: at(c, 1352), e: 'neutral'}], key: 'h', talking: c.t > at(c, 1320) && c.t < at(c, 1337)})}
      <B p={[-0.6, 1.0, -3.0]} s={[0.16, 0.2, 0.08]} c="#F2C94C" /></>},
  lemon2: {light: 'warm', keys: (c) => cam(c, [[1381, fr([0.8, 1.8, 2.6], [0.8, 1.1, -1.3], 46)], [1388, cl(PH, 1, 0.3, 1.5)], [1398, cl(PG, 0.98, -0.3, 1.5)], [1413, md([0.8, 0, -1.0], 1, 0, 3.0)]]),
    body: (c) => <><Dining mood="evening" />
      {PP(c, hero, PH, 0.5, {pose: 'idle', emos: [{t: 0, e: 'worried'}, {t: at(c, 1395), e: 'neutral'}], key: 'h'})}
      {PP(c, grandpa, PG, -0.5, {pose: 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 1397), e: 'surprised'}, {t: at(c, 1413), e: 'awe'}], key: 'g'})}
      {c.t > at(c, 1397) && <B p={[1.28, 0.78, -0.9]} s={[0.06, 0.06, 0.06]} c="#F2C94C" />}</>},
  pip: {light: 'warm', keys: (c) => cam(c, [[1424, cl(PG, 0.98, -0.3, 1.5)]]),
    body: (c) => <><Dining mood="evening" />
      {PP(c, grandpa, PG, -0.5, {pose: 'idle', emos: [{t: 0, e: 'awe'}, {t: at(c, 1425), e: 'happy'}], talking: c.t > at(c, 1425), key: 'g'})}
      {PP(c, hero, PH, 0.5, {pose: 'idle', emo: 'surprised', key: 'h'})}</>},
  window: {light: 'warm', keys: (c) => cam(c, [[1428, cl(PH, 1, 0.3, 1.5)], [1436, fr([0.8, 1.8, 2.6], [0.8, 1.1, -1.3], 46)], [1460, cl(PH, 1, 0.2, 1.4)]]),
    body: (c) => <><Dining mood="evening" />
      {PP(c, hero, PH, 0.5, {pose: 'idle', emos: [{t: 0, e: 'awe'}, {t: at(c, 1461), e: 'laugh'}, {t: at(c, 1464), e: 'sad'}], key: 'h', count: [{t: at(c, 1437), n: 'A LAKE AT SUNRISE'}, {t: at(c, 1441), n: 'A GREEN BOAT'}, {t: at(c, 1445), n: 'A MAN IN A CARDIGAN'}, {t: at(c, 1454), n: 'WAIT FOR IT'}, {t: at(c, 1477), n: 'MEMORY: 1'}], countSize: 0.26})}
      {PP(c, grandpa, PG, -0.5, {pose: 'idle', emo: 'happy', key: 'g'})}</>},

  // ----- 6. Возвращаются -----
  slowly: {light: 'morning', keys: (c) => cam(c, [[1486, md([-0.6, 0, -3.3], 1, 0, 3.4)], [1496, cl([-0.6, 0, -3.3], 1, 0.2, 1.4)], [1510, md([-0.6, 0, -3.3], 1, -0.3, 2.6)], [1520, cl([-0.6, 0, -3.3], 1, 0, 1.3)]]),
    body: (c) => <><Bedroom mood="morning" />{PP(c, hero, [-0.6, 0, -3.3], 0.25, {pose: 'idle', emos: [{t: 0, e: 'happy'}, {t: at(c, 1505), e: 'laugh'}], key: 'h', count: [{t: at(c, 1489), n: 'MEMORIES: 1'}, {t: at(c, 1495), n: 'MEMORIES: 2'}, {t: at(c, 1505), n: 'THE DAY EZRA WAS BORN'}, {t: at(c, 1512), n: 'FIRST BIKE RIDE'}, {t: at(c, 1520), n: 'GRANDPA\'S LAUGH'}], countSize: 0.3})}</>},
  slowly2: {light: 'day', keys: (c) => cam(c, [[1526, cl([-1.5, 0, 0.22], 1, 0.3, 1.4)], [1540, md([-1.5, 0, 0.22], 1, 0, 3.0)], [1555, cl([-1.5, 0, 0.22], 1, -0.2, 1.3)], [1565, wd([-1.5, 0, -2], 6.0, 2.4)]]),
    body: (c) => <><Classroom />{classKids(c, [8 * 2 + 2])}
      {PP(c, hero, CH, Math.PI, {pose: 'sit', emos: [{t: 0, e: 'worried'}, {t: at(c, 1545), e: 'happy'}, {t: at(c, 1559), e: 'neutral'}], key: 'h', count: [{t: at(c, 1526), n: 'THE GUINEA PIG'}, {t: at(c, 1534), n: 'MONDAY DREAD'}, {t: at(c, 1546), n: 'THE PICKLE'}, {t: at(c, 1560), n: 'STILL HATE PICKLES'}], countSize: 0.3})}</>},
  thursday: {light: 'night', keys: (c) => cam(c, [[1574, fr([0, 1.7, 3.0], [0, 1.2, -4], 46)], [1585, cl([1.0, 0, -4.8], 0.92, 0.2, 1.4)], [1600, cl([-0.3, 0, -2.4], 1, 0.3, 1.4)], [1620, md([-0.3, 0, -2.4], 1, 0, 3.0)]]),
    body: (c) => <><Corridor mood="evening" />
      {PP(c, ollie, [1.0, 0, -4.8], 0.5, {pose: 'hold', emo: 'sad', key: 'o'})}
      {PP(c, hero, [-0.3, 0, -2.4], 0.9, {pose: c.t > at(c, 1618) ? 'facepalm' : 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 1591), e: 'worried'}, {t: at(c, 1600), e: 'sad'}], key: 'h', count: [{t: at(c, 1591), n: 'I REMEMBER'}], countSize: 0.3})}</>},
  choice: {light: 'night', keys: (c) => cam(c, [[1636, md([-0.6, 0, -3.3], 1, 0, 3.4)], [1643, cl([-0.6, 0, -3.3], 1, 0.2, 1.4)], [1655, wd([-0.6, 0, -3.5], 6.0, 2.4)]]),
    body: (c) => <><Bedroom mood="night" />{PP(c, hero, [-0.6, 0, -3.3], 0.25, {pose: 'idle', emos: [{t: 0, e: 'sad'}, {t: at(c, 1644), e: 'worried'}], key: 'h', count: [{t: at(c, 1648), n: 'TAKE IT BACK?'}], countSize: 0.3})}</>},
  choice2: {light: 'night', keys: (c) => cam(c, [[1664, cl([-0.6, 0, -3.3], 1, -0.2, 1.4)], [1677, md([-0.6, 0, -3.3], 1, 0, 3.0)], [1686, cl([-0.6, 0, -3.3], 1, 0.3, 1.3)]]),
    body: (c) => <><Bedroom mood="night" />{PP(c, hero, [-0.6, 0, -3.3], 0.25, {pose: 'think', emos: [{t: 0, e: 'worried'}, {t: at(c, 1686), e: 'neutral'}], key: 'h', count: [{t: at(c, 1665), n: 'EVERY DAY = ONE MORE TO CARRY'}, {t: at(c, 1687), n: '♪ ♪ ♫'}], countSize: 0.3})}</>},

  // ----- 7. Прощение -----
  friday: {light: 'day', keys: (c) => cam(c, [[1694, wd([0, 1, -3.5], 6.0, 2.4)], [1703, cl([1.0, 0, -4.8], 0.92, 0.2, 1.4)], [1710, md([-0.2, 0, -3.0], 1, 0, 2.8)], [1717, cl([-0.2, 0, -3.0], 1, 0.3, 1.3)], [1730, cl([1.0, 0, -4.8], 0.92, -0.2, 1.4)]]),
    body: (c) => <><Corridor />{corridorKids(c, 2)}
      {PP(c, ollie, [1.0, 0, -4.8], 0.1 + Math.PI, {pose: c.t < at(c, 1704) ? 'hold' : 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 1704), e: 'worried'}, {t: at(c, 1740), e: 'neutral'}], key: 'o'})}
      {PP(c, hero, [-0.2, 0, -3.0], 0.9, {pose: c.t > at(c, 1707) ? 'present' : 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 1714), e: 'sad'}], talking: c.t > at(c, 1714) && c.t < at(c, 1728), key: 'h'})}</>},
  friday2: {light: 'day', keys: (c) => cam(c, [[1740, cl([1.0, 0, -4.8], 0.92, 0.2, 1.4)], [1750, cl([-0.2, 0, -3.0], 1, 0.3, 1.4)], [1766, md([0.4, 0, -3.8], 1, 0, 3.4)], [1778, cl([1.0, 0, -4.8], 0.92, -0.2, 1.3)]]),
    body: (c) => <><Corridor />{corridorKids(c, 2)}
      {PP(c, ollie, [1.0, 0, -4.8], 0.9 + Math.PI, {pose: 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 1745), e: 'smug'}], talking: c.t > at(c, 1745) && c.t < at(c, 1753), key: 'o'})}
      {PP(c, hero, [-0.2, 0, -3.0], 0.9, {pose: 'idle', emos: [{t: 0, e: 'sad'}, {t: at(c, 1757), e: 'happy'}], talking: c.t > at(c, 1754) && c.t < at(c, 1757), key: 'h'})}</>},
  tobias: {light: 'day', keys: (c) => cam(c, [[1785, md([0.2, 0, -3.5], 1, 0, 3.4)], [1796, cl([0.8, 0, -3.8], 1, -0.3, 1.5)], [1806, cl([-0.4, 0, -3.2], 1, 0.3, 1.4)], [1820, cl([0.8, 0, -3.8], 1, -0.3, 1.5)]]),
    body: (c) => <><Corridor />
      {PP(c, tobias, [0.8, 0, -3.8], -1.9, {pose: 'cross', emos: [{t: 0, e: 'smug'}, {t: at(c, 1816), e: 'worried'}, {t: at(c, 1821), e: 'shy'}], talking: c.t > at(c, 1785) && c.t < at(c, 1798), key: 't'})}
      {PP(c, hero, [-0.4, 0, -3.2], 0.9, {pose: 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 1806), e: 'happy'}], talking: c.t > at(c, 1805) && c.t < at(c, 1815), key: 'h'})}</>},
  cal: {light: 'day', keys: (c) => cam(c, [[1828, md([-0.2, 0, -3.0], 1, 0, 3.2)], [1840, cl([-1.0, 0, -3.8], 1, 0.3, 1.5)], [1852, cl([-0.2, 0, -3.0], 1, 0.3, 1.4)], [1859, cl([-1.0, 0, -3.8], 1, 0.3, 1.4)]]),
    body: (c) => <><Corridor />
      {PP(c, cal, [-1.0, 0, -3.8], 0.2, {pose: c.t < at(c, 1832) ? 'present' : 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 1840), e: 'smug'}, {t: at(c, 1857), e: 'angry'}], talking: c.t > at(c, 1840) && c.t < at(c, 1850), key: 'c'})}
      {PP(c, hero, [-0.2, 0, -3.0], 0.9, {pose: c.t > at(c, 1852) ? 'present' : 'idle', emo: 'neutral', key: 'h', talking: c.t > at(c, 1834) && c.t < at(c, 1838)})}
      {c.t > at(c, 1854) && <B p={[-0.5, 1.2, -3.0]} s={[0.07, 0.2, 0.07]} c="#7DBE4A" />}</>},
  wren2: {light: 'day', keys: (c) => cam(c, [[1863, md([-1.15, 0, 0.22], 1, 0, 2.6)], [1872, cl([-0.82, 0, 0.22], 1, 0.3, 1.5)], [1884, cl(CH, 1, -0.3, 1.4)], [1896, md([-1.15, 0, 0.22], 1, 0, 2.6)]]),
    body: (c) => <><Classroom />{classKids(c, [8 * 2 + 2, 8 * 2 + 3])}
      {PP(c, hero, CH, Math.PI - 0.5, {pose: 'sit', emos: [{t: 0, e: 'neutral'}, {t: at(c, 1876), e: 'happy'}], talking: c.t > at(c, 1868) && c.t < at(c, 1885), key: 'h'})}
      {PP(c, wren, [-0.82, 0, 0.22], Math.PI + 0.4, {pose: 'sit', emos: [{t: 0, e: 'neutral'}, {t: at(c, 1883), e: 'shy'}, {t: at(c, 1902), e: 'laugh'}], talking: c.t > at(c, 1885) && c.t < at(c, 1895), key: 'w'})}</>},

  newtape: {light: 'night', keys: (c) => cam(c, [[1905, md([-0.6, 0, -3.3], 1, 0, 3.4)], [1916, cl([-0.6, 0, -3.3], 1, 0.2, 1.4)], [1946, fr([-0.6, 1.9, -2.2], [-0.6, 0.6, -3.4], 38)], [1958, cl([-0.6, 0, -3.3], 1, -0.2, 1.3)]]),
    body: (c) => <><Bedroom mood="night" />
      {PP(c, hero, [-0.6, 0, -3.3], 0.1, {pose: 'hold', emos: [{t: 0, e: 'neutral'}, {t: at(c, 1916), e: 'happy'}], talking: c.t > at(c, 1916) && c.t < at(c, 1956), key: 'h', count: [{t: at(c, 1931), n: 'LEMON DROPS'}, {t: at(c, 1934), n: 'LEFT POCKET'}, {t: at(c, 1937), n: 'HUM THE SONG'}, {t: at(c, 1949), n: 'LEAVE IT EMPTY'}], countSize: 0.3})}
      <B p={[-0.6, 0.65, -2.95]} s={[0.4, 0.22, 0.28]} c="#C79A62" /></>},

  // ----- 8. Финал -----
  nextbee: {light: 'day', keys: (c) => cam(c, [[1966, fr([4.5, 2.9, -2.4], [0, 1.9, -13.5], 52)], [1984, cl(JP, 1.08, -0.3, 2.0)], [1994, fr([0, 2.0, -4.0], [-2.0, 1.4, -8.8], 44)], [2008, fr([-1.0, 1.9, -6.0], [-3.2, 1.2, -9.2], 44)], [2020, fr([1.5, 1.8, -5.0], [3.4, 1.2, -9.0], 44)]]),
    body: (c) => stageScene(c, <>{hallCrowd(c)}
      {PP(c, hero, HP, 0, {pose: 'idle', emos: [{t: 0, e: 'happy'}, {t: at(c, 1993), e: 'neutral'}], key: 'h'})}
      {PP(c, judge2, JP, face(JP, HP), {pose: 'idle', emo: 'worried', key: 'j'})}
      {PP(c, mom, [-3.2, 0, -9.0], Math.PI, {pose: 'hold', emo: 'happy', key: 'm'})}
      {PP(c, ezra, [-2.1, 0, -9.0], Math.PI, {pose: 'cheer', emo: 'happy', key: 'e'})}
      {PP(c, grandpa, [3.4, 0, -9.0], Math.PI, {pose: 'idle', emos: [{t: 0, e: 'neutral'}, {t: at(c, 2024), e: 'happy'}], key: 'g', talking: c.t > at(c, 2024)})}</>)},
  spell: {light: 'day', keys: (c) => cam(c, [[2040, cl(HP, 1, 0.2, 1.4)], [2051, md(HP, 1, 0, 3.0)], [2065, fr([2.2, 1.8, -6.0], [3.4, 1.2, -9.0], 40)], [2076, wd([0, 1, -9], 8.0, 3.0)], [2085, cl(HP, 1, 0.1, 1.4)]]),
    body: (c) => stageScene(c, <>{hallCrowd(c, c.t > at(c, 2076))}
      {PP(c, hero, HP, 0, {pose: 'idle', emos: [{t: 0, e: 'happy'}, {t: at(c, 2076), e: 'laugh'}], talking: c.t < at(c, 2046), key: 'h', count: [{t: at(c, 2040), n: 'E P H E M E R A L'}, {t: at(c, 2051), n: 'EVERY TIME I WAS BAD AT IT'}], countSize: 0.3})}
      {PP(c, judge2, JP, face(JP, HP), {pose: 'idle', emo: 'worried', key: 'j'})}
      {PP(c, grandpa, [3.4, 0, -9.0], Math.PI, {pose: 'idle', emo: 'happy', key: 'g'})}
      {c.t > at(c, 2066) && <B p={[3.32, 1.08, -8.9]} s={[0.06, 0.06, 0.06]} c="#F2C94C" />}</>)},
  pip2: {light: 'day', keys: (c) => cam(c, [[2091, cl([2.2, 0, -9.0], 1.0, -0.3, 1.5)], [2093, cl([3.4, 0, -9.0], 1.02, 0.3, 1.3)]]),
    body: (c) => stageScene(c, <>{hallCrowd(c)}
      {PP(c, hero, [2.2, 0, -9.0], Math.PI / 2 + 0.4, {pose: 'idle', emo: 'happy', key: 'h'})}
      {PP(c, grandpa, [3.4, 0, -9.0], -Math.PI / 2, {pose: 'idle', emo: 'happy', talking: c.t > at(c, 2091), key: 'g'})}</>)},
  question: {light: 'night', keys: (c) => cam(c, [[2095, fr([0, 1.6, 4.4], [0, 1.7, -1], 40)]]),
    body: (c) => <>{studio()}
      {neonAt([{t: at(c, 2095), n: 'WOULD YOU WANT'}], c, [0, 3.0, -1], 0.75, NEON.high)}
      {neonAt([{t: at(c, 2098), n: 'TO LOSE ALL'}], c, [0, 2.1, -1], 0.75, NEON.low)}
      {neonAt([{t: at(c, 2101), n: 'YOUR MEMORIES?'}], c, [0, 1.2, -1], 0.75, NEON.zero)}</>},
  end: {light: 'night', keys: (c) => cam(c, [[0, fr([0, 1.6, 4.4], [0, 1.7, -1], 40)]]),
    body: (c) => <>{studio()}
      {neonAt([{t: 0.3, n: 'WHAT IF…'}], c, [0, 2.6, -1], 0.8, NEON.zero)}
      {neonAt([{t: 0.8, n: 'YOU LOST YOUR MEMORIES'}], c, [0, 1.5, -1], 0.7, NEON.high)}</>},
};

const ShotView: React.FC<{s: any}> = ({s}) => {
  const f = useCurrentFrame();
  const t = f / FPS, d = s.t1 - s.t0;
  const def = S[s.id];
  if (!def) return <AbsoluteFill style={{background: 'red', color: 'white', fontSize: 80}}>no shot {s.id}</AbsoluteFill>;
  const ctx: Ctx = {t, d, T: s.t0 + t, t0: s.t0, e: (k) => (s.ev[k] !== undefined ? s.ev[k] - s.t0 : 99), w: (i) => (tl.words[Math.min(i, tl.words.length - 1)].t - s.t0)};
  const dy = def.hand === 0.6 ? 0 : 0.12;
  const keys = def.keys(ctx).map((k) => ({...k, pos: [k.pos[0], k.pos[1] + dy, k.pos[2]] as V3, look: [k.look[0], k.look[1] + dy, k.look[2]] as V3}));
  const expo = def.expo ?? (def.light === 'day' ? 0.86 : def.light === 'office' ? 0.9 : 1);
  return <><Stage keys={keys} t={t} light={def.light} hits={def.hits?.(ctx) ?? []} hand={def.hand ?? 1} look={{expo}}>{def.body(ctx)}</Stage>{def.over?.(ctx)}</>;
};

// ---------- оверлей: заголовок-хук, плашки глав, субтитры ----------
const neonCss = (c: string) => ({color: '#fff', textShadow: `0 0 6px #fff, 0 0 14px ${c}, 0 0 30px ${c}, 0 0 60px ${c}`, WebkitTextStroke: `2px ${c}`});
type Grp = {s: number; e: number; words: {w: string; s: number}[]};
const GROUPS: Grp[] = (() => {
  const out: Grp[] = []; let cur: Grp | null = null;
  tl.words.forEach((w: any) => {
    if (!cur) cur = {s: w.t, e: w.e, words: []};
    cur.words.push({w: w.w, s: w.t}); cur.e = w.e;
    if (/[.?!]$/.test(w.w) || cur.words.length >= 6 || (/,$/.test(w.w) && cur.words.length >= 3)) { out.push(cur); cur = null; }
  });
  if (cur) out.push(cur);
  return out;
})();
const Overlay: React.FC = () => {
  const f = useCurrentFrame(); const T = f / FPS;
  const ch = [...tl.chapters].reverse().find((c: any) => c.t <= T);
  const dt = ch ? T - ch.t : 99;
  const chapOp = dt < 2.6 ? clamp(dt / 0.15) * clamp((2.6 - dt) / 0.3) : 0;
  const hookOp = T < 3.9 ? clamp((3.9 - T) / 0.35) : 0;
  const hs = pop(T - 0.05);
  const g = GROUPS.find((x) => T >= x.s - 0.04 && T <= x.e + 0.3);
  return (
    <AbsoluteFill style={{pointerEvents: 'none', fontFamily: 'Nunito'}}>
      {hookOp > 0 && (
        <div style={{position: 'absolute', left: 200, right: 200, top: 70, padding: '26px 0 34px', borderRadius: '50%', background: 'radial-gradient(closest-side, rgba(255,47,92,0.30), rgba(255,47,92,0))', textAlign: 'center', opacity: hookOp, transform: `scale(${0.6 + 0.4 * hs})`}}>
          <div style={{fontSize: 92, fontWeight: 900, letterSpacing: 2, ...neonCss('#FF2F5C')}}>WHAT IF YOU LOST</div>
          <div style={{fontSize: 92, fontWeight: 900, letterSpacing: 2, ...neonCss('#FFC23D')}}>ALL YOUR MEMORIES?</div>
        </div>
      )}
      {ch && chapOp > 0 && T > 3.9 && (
        <div style={{position: 'absolute', left: 70, top: 60, opacity: chapOp, transform: `translateX(${(1 - pop(dt)) * -60}px)`, display: 'flex', alignItems: 'center', gap: 18}}>
          <div style={{width: 14, height: 14, borderRadius: 7, background: '#4DF7D0', boxShadow: '0 0 14px #4DF7D0'}} />
          <div style={{fontSize: 46, fontWeight: 900, letterSpacing: 6, ...neonCss('#4DF7D0'), WebkitTextStroke: '1px #4DF7D0'}}>{ch.name}</div>
        </div>
      )}
      {g && T < tl.duration - 5 && (
        <div style={{position: 'absolute', left: 140, right: 140, bottom: 64, textAlign: 'center', fontSize: 50, fontWeight: 900, lineHeight: 1.15, color: '#fff', WebkitTextStroke: '9px #14122B', paintOrder: 'stroke fill', textShadow: '0 4px 10px rgba(0,0,0,0.45)'}}>
          {g.words.map((w, i) => <span key={i} style={{color: T >= w.s - 0.02 ? '#fff' : 'rgba(255,255,255,0.55)'}}>{w.w}{' '}</span>)}
        </div>
      )}
    </AbsoluteFill>
  );
};

export const Film: React.FC = () => (
  <AbsoluteFill style={{background: '#111'}}>
    {tl.shots.map((s: any) => (
      <Sequence key={s.id} from={Math.round(s.t0 * FPS)} durationInFrames={Math.max(1, Math.round((s.t1 - s.t0) * FPS))}>
        <ShotView s={s} />
      </Sequence>
    ))}
    <Overlay />
  </AbsoluteFill>
);
export const FILM_FRAMES = Math.round(tl.duration * FPS);
