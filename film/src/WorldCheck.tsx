// Кадры для автокалибровки локаций (tools/world_grade.py): только мир, без людей. Кадр = номер локации × 2 + ракурс;
// +500 — тот же кадр без цветокоррекции (сырой запечённый свет), от него подбирается grade.
// Ракурсы: из world.json "cams" ([[pos, look, fov], …]) или сами — от зрителя вглубь и из угла.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {Stage, V3} from './engine/Stage';
import {BakedWorld, WORLDS, moodLight} from './engine/Baked';

export const worldIds = () => Object.keys(WORLDS).sort();
export const WorldCheck: React.FC = () => {
  const F = useCurrentFrame();
  const raw = F >= 500;
  const f = F % 500;
  const ids = worldIds();
  const id = ids[Math.floor(f / 2)];
  if (!id) return null;
  const info: any = WORLDS[id].info;
  const [x0, , z0, x1, , z1] = info.bounds;
  const cx = (x0 + x1) / 2;
  const auto: [V3, V3, number][] = [[[cx, 1.7, z1 - 0.6], [cx, 1.1, z0], 50], [[x1 - 0.7, 2.3, z1 - 0.7], [x0 + (x1 - x0) * 0.3, 0.9, z0 + (z1 - z0) * 0.3], 50]];
  const [pos, look, fov] = (info.cams || auto)[f % 2] || auto[f % 2];
  return <Stage light={(moodLight as any)[info.mood] || info.light || 'day'} t={0} hand={0} keys={[{t: 0, pos, look, fov}]} vignette={0}>
    {/* пустота за краем локации — пурпурная, world_grade её не считает */}
    <color attach="background" args={['#FF00FF']} />
    <BakedWorld id={id} grade={raw ? {gain: 1, gamma: 1, sat: 1, con: 1, temp: 0} : undefined} />
  </Stage>;
};
