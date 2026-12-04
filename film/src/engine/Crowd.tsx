// Толпа. Ближние ряды — полные Person (crowdLook), дальние — упрощённые LowPerson (тот же flat-облик, без контура и кистей).
import React from 'react';
import * as THREE from 'three';
import {flat, ink, superEllipsoid, headGeo} from './flat';
import {faceGeo, faceMat} from './face';
import {hairParts, HairStyle} from './hair';
import {Person, crowdLook, Emo, Pose} from './Person';
import {Neon, Change} from './Neon';

const TORSO = superEllipsoid(0.135, 0.088, 0.25, 0.34, 0.3, 24, 14);
const HEADG = headGeo(undefined, 24, 16);
const LEG = new THREE.CapsuleGeometry(0.05, 0.48, 4, 8);
const ARM = new THREE.CapsuleGeometry(0.048, 0.32, 4, 8);
const BALL = new THREE.SphereGeometry(1, 12, 8);
const PANTS = ['#2E4C8F', '#26262E', '#3A3C4A', '#7A4522', '#55506B'];
const TOPS = ['#E03A3A', '#3B6FD8', '#46B37B', '#F0C44C', '#9B6BD3', '#3FB6A8', '#F08A3C', '#E26D9A'];
const HAIRS: HairStyle[] = ['feather', 'zigzag', 'side', 'bob', 'zigzag', 'feather', 'bun'];
const HAIRC = ['#2E1C14', '#6B3E26', '#9A4E22', '#E2B85A', '#C98B3C', '#1B1B22'];

export const LowPerson: React.FC<{p: [number, number, number]; i: number; t: number; cheer?: boolean; count?: Change[]; rotY?: number}> = ({p, i, t, cheer, count, rotY = 0}) => {
  const bob = cheer ? Math.abs(Math.sin(t * 7 + i * 1.7)) * 0.12 : Math.sin(t * 2 + i) * 0.01;
  const H = 0.95 + ((i * 37) % 20) / 100;
  const last = count && count.length ? count[count.length - 1] : null;
  const big = last && typeof last.n === 'number' && last.n >= 7 && t >= last.t;
  const top = flat(TOPS[i % TOPS.length]), skin = flat('#F1EDE6');
  const hp = hairParts(HAIRS[i % HAIRS.length], i);
  const hm = flat(HAIRC[(i * 3) % HAIRC.length], {strokes: 0.6, den: 9, gloss: 0.6});
  const armA = cheer ? 2.6 + Math.sin(t * 7 + i) * 0.15 : 0.08;
  return (
    <group position={[p[0], p[1] + bob, p[2]]} rotation={[0, rotY, 0]} scale={H}>
      {[-1, 1].map((s) => <mesh key={'l' + s} geometry={LEG} position={[s * 0.053, 0.31, 0]} material={flat(PANTS[i % PANTS.length])} />)}
      <mesh geometry={TORSO} position={[0, 0.85, 0]} material={top} />
      <mesh geometry={TORSO} position={[0, 0.85, 0]} material={ink(0.006)} />
      {[-1, 1].map((s) => (
        <group key={'a' + s} position={[s * 0.177, 1.03, 0]} rotation={[0, 0, s * armA]}>
          <mesh geometry={ARM} position={[0, -0.2, 0]} material={top} />
          <mesh geometry={BALL} position={[0, -0.42, 0]} scale={[0.04, 0.05, 0.035]} material={skin} />
        </group>
      ))}
      <group position={[0, 1.31, 0]}>
        <mesh geometry={HEADG} material={skin} />
        <mesh geometry={HEADG} material={ink(0.007)} />
        <mesh geometry={faceGeo()} material={faceMat(cheer ? 'laugh' : i % 3 ? 'happy' : 'neutral', false, 0, 0)} />
        {hp.hair && <mesh geometry={hp.hair} material={hm} />}
        {hp.hair && <mesh geometry={hp.hair} material={ink(0.006)} />}
        {hp.balls?.map(([x, y, z, r], k) => <mesh key={k} geometry={BALL} position={[x, y, z]} scale={r} material={hm} />)}
      </group>
      {count && <Neon changes={count} t={t} size={big ? 0.7 : 0.42} position={[0, 1.78, 0]} halo={false} />}
    </group>
  );
};

// сетка людей: rows×cols, шаг dx/dz, подъём по рядам dy (трибуны). counts(i) → изменения неона
export const Crowd: React.FC<{t: number; rows: number; cols: number; origin: [number, number, number]; dx?: number; dz?: number; dy?: number; full?: number; cheer?: boolean; counts?: (i: number) => Change[] | undefined; emo?: Emo; pose?: Pose; adult?: boolean; seed?: number; rotY?: number}> = ({
  t, rows, cols, origin, dx = 0.75, dz = 0.9, dy = 0, full = 0, cheer, counts, emo = 'happy', pose, adult, seed = 0, rotY = 0,
}) => {
  const out: React.ReactNode[] = [];
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const i = r * cols + c + seed;
    const jx = (((i * 7919) % 100) / 100 - 0.5) * dx * 0.35;
    const x = origin[0] + (c - (cols - 1) / 2) * dx + jx + (r % 2) * dx * 0.5;
    const y = origin[1] + r * dy, z = origin[2] - r * dz;
    if (r < full) out.push(<Person key={i} look={crowdLook(i, adult)} t={t} seed={i} position={[x, y, z]} rotY={rotY} emo={emo} pose={pose ?? (cheer ? 'cheer' : 'idle')} count={counts?.(i)} countSize={0.26} outline={r < 2} />);
    else out.push(<LowPerson key={i} p={[x, y, z]} i={i} t={t} cheer={cheer} count={counts?.(i)} rotY={rotY} />);
  }
  return <group>{out}</group>;
};
