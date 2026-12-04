// Неоновая надпись над героем: трубка (обводка) + белая сердцевина + ореол. Числа счётчика — по цвету шкалы.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {canvasTex} from './toon';
import {pop} from './juice';

export const NEON = {
  zero: '#4DF7D0', // 0 — мятный: честно
  low: '#FFC23D', // 1–2 — янтарный
  mid: '#FF7A45', // 3–6 — оранжево-коралловый
  high: '#FF2F5C', // 7+ — малиново-красный
  white: '#F4F7FF',
};
// неон рисуется отдельным слоем поверх рисованной картинки (не размывается DOF, даёт свечение) — см. Post.tsx
export const NEON_LAYER = 1;
export const neonColor = (n: number) => (n <= 0 ? NEON.zero : n <= 2 ? NEON.low : n <= 6 ? NEON.mid : NEON.high);

const neonTex = (text: string, color: string, font = 'Nunito') =>
  canvasTex(`neon|${text}|${color}|${font}`, 1024, 384, (c) => {
    c.clearRect(0, 0, 1024, 384);
    let fs = text.length > 6 ? 190 : 250;
    c.font = `900 ${fs}px ${font}`;
    const w0 = c.measureText(text).width;
    if (w0 > 900) { fs = Math.floor(fs * 900 / w0); c.font = `900 ${fs}px ${font}`; }
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.lineJoin = 'round';
    const x = 512, y = 205;
    // 1) широкое свечение
    const k = Math.max(0.35, fs / 250); // длинные надписи мельче — свечение пропорционально, иначе текст «размыт»
    c.shadowColor = color; c.shadowBlur = 60 * k; c.strokeStyle = color; c.lineWidth = 22 * k; c.strokeText(text, x, y);
    // 2) трубка
    c.shadowBlur = 26 * k; c.lineWidth = 15 * k; c.strokeText(text, x, y);
    // 3) сердцевина — почти белая
    c.shadowBlur = 8 * k; c.shadowColor = '#ffffff'; c.strokeStyle = 'rgba(255,255,255,0.92)'; c.lineWidth = 5.5 * k; c.strokeText(text, x, y);
  });

const haloTex = () =>
  canvasTex('halo', 256, 256, (c) => {
    const g = c.createRadialGradient(128, 128, 0, 128, 128, 128);
    g.addColorStop(0, 'rgba(255,255,255,0.9)');
    g.addColorStop(0.45, 'rgba(255,255,255,0.35)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g; c.fillRect(0, 0, 256, 256);
  });

export type Change = {t: number; n: number | string};
export const valueAt = (changes: Change[], t: number) => {
  let v: Change | null = null;
  for (const c of changes) if (c.t <= t) v = c;
  return v;
};

// Неон-табличка. size — высота строки в единицах сцены. changes — когда что показывать (сек. внутри плана).
export const Neon: React.FC<{changes: Change[]; t: number; size?: number; position?: [number, number, number]; color?: string; halo?: boolean}> = ({
  changes, t, size = 0.3, position = [0, 0, 0], color, halo = true,
}) => {
  const cur = valueAt(changes, t);
  const text = cur ? String(cur.n) : '';
  // число → цвет шкалы; строка, начинающаяся с числа («9 ч»), — тоже по числу; иначе белый (или явный color)
  const lead = typeof cur?.n === 'string' ? parseInt(cur.n as string, 10) : NaN;
  const col = color ?? (typeof cur?.n === 'number' ? neonColor(cur.n as number) : !isNaN(lead) ? neonColor(lead) : NEON.white);
  const map = useMemo(() => (text ? neonTex(text, col) : null), [text, col]);
  if (!cur || !map) return null;
  const dt = t - cur.t;
  // вспышка: 0,22 с мерцания, затем пружинный «поп»
  const flick = dt < 0.22 ? (Math.floor(dt * 40) % 3 === 1 ? 0.25 : 1) : 1;
  const s = 0.55 + 0.45 * pop(dt);
  const breathe = 0.93 + 0.07 * Math.sin(t * 7.3) * Math.sin(t * 2.1);
  const w = size * (1024 / 384) * s, h = size * s;
  return (
    <group position={position}>
      {halo && (
        <sprite scale={[w * 0.95, h * 1.25, 1]} renderOrder={998} onUpdate={(o) => o.layers.set(NEON_LAYER)}>
          <spriteMaterial map={haloTex()} color={new THREE.Color(col).multiplyScalar(1.6)} transparent opacity={0.3 * flick * breathe} depthTest={false} depthWrite={false} blending={THREE.AdditiveBlending} />
        </sprite>
      )}
      <sprite scale={[w, h, 1]} renderOrder={999} onUpdate={(o) => o.layers.set(NEON_LAYER)}>
        <spriteMaterial map={map} color={new THREE.Color(1.25, 1.25, 1.25)} transparent opacity={flick * breathe} depthTest={false} depthWrite={false} />
      </sprite>
    </group>
  );
};
