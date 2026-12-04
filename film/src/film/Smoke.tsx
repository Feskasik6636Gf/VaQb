// Дымовой тест движка на ДРУГОЙ теме («что если над каждым светилось, сколько часов он спал»): 3 плана × 1,6 с.
import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import {Stage} from '../engine/Stage';
import {Person, LOOKS, crowdLook} from '../engine/Person';
import {Bedroom, Office, Classroom} from '../engine/World';
import {NEON} from '../engine/Neon';

const A: React.FC = () => { const t = useCurrentFrame() / 30; return (
  <Stage light="morning" t={t} keys={[{t: 0, pos: [1.2, 1.5, 0.6], look: [-0.6, 1.0, -3.4], fov: 40}, {t: 1.6, pos: [0.6, 1.4, -0.6], look: [-0.6, 1.1, -3.4], fov: 36}]} hits={[0.8]}>
    <Bedroom /><Person look={LOOKS.hero} t={t} position={[-0.6, 0, -3.3]} rotY={0.25} pose="cheer" emo="shy" count={[{t: 0.2, n: '4 ч'}]} />
  </Stage>); };
const B: React.FC = () => { const t = useCurrentFrame() / 30; return (
  <Stage light="office" t={t} keys={[{t: 0, pos: [0.6, 1.65, 1.3], look: [0.3, 1.15, -2.1], fov: 40}, {t: 1.6, pos: [0.3, 1.6, 0.6], look: [0.3, 1.15, -2.1], fov: 40}]}>
    <Office /><Person look={LOOKS.boss} t={t} position={[1.2, 0, -2.0]} rotY={-0.85} pose="talk" talking emo="angry" count={[{t: -9, n: '9 ч'}]} />
    <Person look={{...LOOKS.hero, top: 'shirt'}} t={t} position={[-0.6, 0, -2.2]} rotY={0.85} emo="worried" count={[{t: -9, n: '3 ч'}]} />
  </Stage>); };
const C: React.FC = () => { const t = useCurrentFrame() / 30; return (
  <Stage light="day" t={t} keys={[{t: 0, pos: [4.2, 2.7, 2.6], look: [-0.8, 0.9, -4], fov: 46}, {t: 1.6, pos: [3.0, 2.4, 2.2], look: [-1.2, 0.9, -4], fov: 46}]}>
    <Classroom />{[0, 1, 2, 3].map((i) => <Person key={i} look={crowdLook(i + 5)} t={t} seed={i} position={[-3 + i * 2, 0, -2]} rotY={0.3} pose="idle" emo="happy" count={[{t: 0.3 + i * 0.1, n: `${6 + i} ч`}]} />)}
  </Stage>); };
export const Smoke: React.FC = () => (
  <AbsoluteFill>
    <Sequence from={0} durationInFrames={48}><A /></Sequence>
    <Sequence from={48} durationInFrames={48}><B /></Sequence>
    <Sequence from={96} durationInFrames={48}><C /></Sequence>
  </AbsoluteFill>
);
void NEON;
