// Пример режиссуры «как у конкурента» (references/CAMERA_LIGHT.md): общий план → пролёт к крупному → через плечо → отъезд.
// Камера: plan() из engine/camera.ts (наезд 3 %/с, пролёт 0,3 с со смазом). Свет: время суток (mood) у локации и у персонажей.
import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {Stage} from './engine/Stage';
import {Bedroom} from './engine/World';
import {Person, LOOKS} from './engine/Person';
import {plan, frame} from './engine/camera';
import {moodLight, Mood} from './engine/Baked';

export const CamDemo: React.FC<{mood?: Mood}> = ({mood = 'night'}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f / fps;
  const hero: [number, number, number] = [-0.6, 1.35, -3.3], mom: [number, number, number] = [0.9, 1.5, -2.6];
  const keys = plan([
    {t: 0, ...frame.wide([0, 0, -3], 5.2, 2.6)},
    {t: 0.9, ...frame.close(hero, -0.5)},
    {t: 3.2, ...frame.ots(hero, mom, -1)},
    {t: 5.4, ...frame.medium(hero, 0.4)},
  ], 7.5);
  return (
    <Stage keys={keys} t={t} light={moodLight[mood]}>
      <Bedroom mood={mood} />
      <Person look={LOOKS.hero} t={t} seed={1} position={[hero[0], 0, hero[2]]} rotY={0.5} emo="sad" />
      <Person look={LOOKS.mom} t={t} seed={2} position={[mom[0], 0, mom[2]]} rotY={-0.9} emo="neutral" />
    </Stage>
  );
};
