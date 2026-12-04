// Режиссура камеры «как у конкурента» (references/CAMERA_LIGHT.md §1–2, замер по всем кадрам):
//  • камера почти никогда не стоит (статика 4 %): на каждом ракурсе медленный НАЕЗД 2–4 %/с, каждый 3-й — отъезд;
//  • внутри одной локации смена ракурса — не склейка, а ПРОЛЁТ камеры за 0,25–0,4 с со смазом (Post: motion blur сам);
//  • новая локация: общий план 0,6–1 с → пролёт-наезд к крупному;
//  • жёсткая склейка — только при смене локации/времени (cut: true).
// Пример (одна сцена в Stage):
//   const keys = plan([
//     {t: 0,   ...WIDE},                 // общий план комнаты
//     {t: 0.8, ...CLOSE_HERO},           // пролёт 0,3 с к крупному герою
//     {t: 3.1, ...OTS_MOM},              // через плечо на маму (пролёт)
//     {t: 5.6, ...CLOSE_HERO, push: -0.02},
//   ], 8.0);
//   <Stage keys={keys} t={t} light={moodLight[mood]} …>
import type {CamKey, V3} from './Stage';

export type Shot = {t: number; pos: V3; look: V3; fov?: number; push?: number; cut?: boolean; swish?: number};
export type Framing = {pos: V3; look: V3; fov: number};

const add = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

/** Ключи камеры из списка ракурсов. end — конец сцены (с). push — доля пути к точке взгляда в секунду (0,03 = 3 %/с). */
export const plan = (shots: Shot[], end: number, opts: {push?: number; swish?: number} = {}): CamKey[] => {
  const P = opts.push ?? 0.03, S = opts.swish ?? 0.3;
  const keys: CamKey[] = [];
  shots.forEach((s, i) => {
    const next = shots[i + 1];
    const tEnd = next ? next.t : end;
    const sw = next ? (next.cut ? 0.001 : Math.min(next.swish ?? S, (tEnd - s.t) * 0.4)) : 0;
    const push = s.push ?? (i % 3 === 2 ? -0.02 : P);           // ритм: наезд, наезд, отъезд
    const d = Math.max(tEnd - sw - s.t, 0.05);
    const k = Math.max(-0.2, Math.min(0.25, push * d));
    const fov = s.fov ?? 38;
    if (!keys.length || keys[keys.length - 1].t < s.t) keys.push({t: s.t, pos: s.pos, look: s.look, fov});
    keys.push({t: tEnd - sw, pos: add(s.pos, s.look, k), look: s.look, fov: fov * (1 - k * 0.15)});
  });
  return keys;
};

/** Крупности по росту персонажа (м) и позиции головы: камера чуть выше глаз (+0,15…0,35 м), взгляд вниз 10–15°. */
export const frame = {
  close: (head: V3, side = 0, dist = 1.35): Framing => ({pos: [head[0] + side * 0.35, head[1] + 0.22, head[2] + dist], look: [head[0], head[1] - 0.06, head[2]], fov: 33}),
  medium: (head: V3, side = 0, dist = 2.4): Framing => ({pos: [head[0] + side * 0.6, head[1] + 0.25, head[2] + dist], look: [head[0], head[1] - 0.45, head[2]], fov: 40}),
  wide: (center: V3, dist = 5.5, height = 2.6): Framing => ({pos: [center[0] + dist * 0.35, height, center[2] + dist], look: [center[0], 0.9, center[2]], fov: 54}),
  /** через плечо: камера за плечом A (размыто на переднем плане), смотрит на голову B */
  ots: (headA: V3, headB: V3, side = 1): Framing => {
    const dx = headA[0] - headB[0], dz = headA[2] - headB[2], L = Math.hypot(dx, dz) || 1;
    const nx = -dz / L, nz = dx / L;
    return {pos: [headA[0] + dx / L * 0.55 + nx * 0.38 * side, headA[1] + 0.08, headA[2] + dz / L * 0.55 + nz * 0.38 * side], look: [headB[0], headB[1] - 0.08, headB[2]], fov: 34};
  },
};

/** Доли крупностей в ролике (замер): крупный ≈ 55 %, средний ≈ 25 %, общий ≈ 20 %. План 2–3,5 с. */
export const MIX = {close: 0.55, medium: 0.25, wide: 0.2, shotSec: [2, 3.5]};
