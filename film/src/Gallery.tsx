// Галерея эталонов: кадр 0 — 12 поз, кадр 1 — 10 обликов толпы, кадры 2–9 — локации, 10 — герои-образцы, 11 — 10 эмоций крупно, 12 — позы на модели Тоби, 13 — все герои из Blender. node tools/stills.mjs Gallery 0,1,...
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {Stage} from './engine/Stage';
import {Person, LOOKS, crowdLook, Pose, Emo} from './engine/Person';
import {Bedroom, Classroom, Corridor, Market, Stadium, Office, Dining, Hall} from './engine/World';
import {Crowd} from './engine/Crowd';
import {charIds} from './engine/Model';

const POSES: Pose[] = ['idle', 'wave', 'point', 'cheer', 'shrug', 'facepalm', 'hips', 'cross', 'talk', 'phone', 'think', 'walk'];
const EMOS: Emo[] = ['neutral', 'happy', 'laugh', 'surprised', 'sad', 'angry', 'shy', 'smug', 'worried', 'awe'];
const floor = <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[40, 30]} /><meshToonMaterial color="#C9D0E4" /></mesh>;
export const Gallery: React.FC = () => {
  const f = useCurrentFrame();
  const t = 1.3;
  if (f === 0) return <Stage light="day" t={0} keys={[{t: 0, pos: [0, 1.6, 7.5], look: [0, 0.8, 0], fov: 40}]}>{floor}{POSES.map((p, i) => <Person key={p} look={i % 2 ? crowdLook(i) : Object.values(LOOKS)[i / 2]} t={t + i * 0.37} seed={i} position={[(i - 5.5) * 0.95, 0, 0]} pose={p} emo={EMOS[i % 10]} count={[{t: -9, n: i}]} />)}</Stage>;
  if (f === 1) return <Stage light="day" t={0} keys={[{t: 0, pos: [0, 1.25, 4.2], look: [0, 1.0, 0], fov: 40}]}>{floor}{EMOS.map((e, i) => <Person key={e} look={crowdLook(i + 20)} t={2.0} seed={i} position={[(i - 4.5) * 0.66, 0, 0]} emo={e} eyes={[0, 0]} />)}</Stage>;
  const beige = <mesh position={[0, 0, -3]}><planeGeometry args={[60, 30]} /><meshBasicMaterial color="#D9C4A5" /></mesh>;
  if (f === 10) return <Stage light="day" t={0} hand={0} keys={[{t: 0, pos: [0, 0.8, 6.2], look: [0, 0.75, 0], fov: 30}]}>{beige}{['toby', 'sunny', 'hale', 'hero', 'mom', 'teacher'].map((k, i) => <Person key={k} look={LOOKS[k]} t={0.4} seed={i} position={[(i - 2.5) * 0.62, 0, 0]} emo={(['laugh', 'happy', 'angry', 'sad', 'smug', 'neutral'] as Emo[])[i]} eyes={[0, 0]} />)}</Stage>;
  if (f === 11) return <Stage light="day" t={0} hand={0} keys={[{t: 0, pos: [0, 1.33, 3.2], look: [0, 1.3, 0], fov: 30}]}>{beige}{EMOS.map((e, i) => <Person key={e} look={Object.values(LOOKS)[i % 12]} t={0.4} seed={i} position={[((i % 5) - 2) * 0.42, i < 5 ? 0.22 : -0.22, 0]} emo={e} eyes={[0, 0]} />)}</Stage>;
  if (f === 13) { const ids = charIds().filter((c) => !c.startsWith('crowd_')).slice(0, 18); const ks = ids.length ? ids : Object.keys(LOOKS); return <Stage light="day" t={0} hand={0} keys={[{t: 0, pos: [0, 0.9, 7.8], look: [0, 0.8, 0], fov: 30}]}>{beige}{ks.map((k, i) => <Person key={k} look={ids.length ? {...LOOKS.hero, model: k} : LOOKS[k]} t={0.4 + i * 0.1} seed={i} position={[((i % 9) - 4) * 0.58, 0, i < 9 ? 0.8 : -0.8]} emo={EMOS[i % 10]} eyes={[0, 0]} />)}</Stage>; }
  if (f === 12) { const ps: Pose[] = ['idle', 'wave', 'cheer', 'point', 'think', 'walk', 'hips', 'shrug'];
    return <Stage light="day" t={0} hand={0} keys={[{t: 0, pos: [0, 0.85, 6.4], look: [0, 0.78, 0], fov: 30}]}>{beige}{ps.map((p, i) => <Person key={p} look={{...LOOKS.toby, model: 'toby'}} t={0.6 + i * 0.13} seed={i} position={[(i - 3.5) * 0.55, 0, 0]} pose={p} emo={EMOS[(i * 3) % 10]} eyes={[0, 0]} talking={i === 4} />)}</Stage>; }
  const L = [
    ['morning', <Bedroom />, [1.5, 1.7, 1.0], [-0.5, 1.0, -3.5]], ['day', <Classroom />, [4.2, 2.6, 2.6], [-0.8, 0.9, -4]], ['day', <Corridor />, [0, 1.6, 3], [0, 1.4, -6]],
    ['street', <Market />, [-1, 2.4, 3.6], [0, 1.2, -3]], ['stadium', <><Stadium /><Crowd t={1} rows={7} cols={26} origin={[0, 0.68, -9]} dx={1.25} dz={0.8} dy={0.55} cheer /></>, [0, 2.2, 5], [0, 5, -11]],
    ['office', <Office />, [3, 2, 2], [0, 1.1, -4]], ['warm', <Dining />, [0, 2.2, 2.2], [0, 1, -2.6]], ['day', <><Hall /><Crowd t={1} rows={10} cols={14} origin={[0, 0, -6]} dx={1.2} dz={-1.1} /></>, [0, 3.4, -12.5], [0, 0.8, -2]],
  ][Math.min(f - 2, 7)] as any;
  return <Stage light={L[0]} t={0} keys={[{t: 0, pos: L[2], look: L[3], fov: 46}]}>{L[1]}</Stage>;
};
