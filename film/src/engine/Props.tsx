// ВСТАВКИ-ПРЕДМЕТЫ: лист/карточка/записка на столе, строки «вбиваются» по времени; свитер; зачёркивание.
import React from 'react';
import * as THREE from 'three';
import {canvasTex, toon} from './toon';
import {B} from './World';
import {pop, clamp, easeOut} from './juice';

export type Line = {t: number; text: string; size?: number; color?: string; font?: 'Nunito' | 'Caveat'; y: number; strike?: number; box?: string};

const lineTex = (l: Line) =>
  canvasTex(`ln|${l.text}|${l.size}|${l.color}|${l.font}|${l.box}`, 1024, 160, (c) => {
    c.clearRect(0, 0, 1024, 160);
    if (l.box) { c.fillStyle = l.box; const w = Math.min(1000, c.measureText(l.text).width + 0); c.beginPath(); c.roundRect(12, 18, 1000, 124, 28); c.fill(); void w; }
    c.fillStyle = l.color ?? '#2E3350';
    c.font = `${l.font === 'Caveat' ? 700 : 900} ${l.size ?? 80}px ${l.font ?? 'Nunito'}`;
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText(l.text, 512, 84);
  });

// лист бумаги (w×h) лежит на столе; строки появляются с «поп»
export const Paper: React.FC<{t: number; lines: Line[]; w?: number; h?: number; color?: string; tape?: boolean; rot?: number}> = ({t, lines, w = 2.2, h = 2.9, color = '#FBF7EE', tape = true, rot = -0.04}) => (
  <group rotation={[-Math.PI / 2, 0, rot]} position={[0, 0.82, 0]}>
    <mesh position={[0.04, -0.05, -0.006]}><planeGeometry args={[w, h]} /><meshBasicMaterial color="#000" transparent opacity={0.18} /></mesh>
    <mesh><planeGeometry args={[w, h]} /><meshBasicMaterial color={color} /></mesh>
    {/* лёгкая тень от верхнего края, чтобы лист не был плоским */}
    <mesh position={[0, -h * 0.25, 0.0005]}><planeGeometry args={[w, h * 0.5]} /><meshBasicMaterial color="#8a7a60" transparent opacity={0.06} /></mesh>
    {/* линовка */}
    {Array.from({length: 11}).map((_, i) => <mesh key={i} position={[0, h / 2 - 0.3 - i * 0.24, 0.001]}><planeGeometry args={[w * 0.9, 0.008]} /><meshBasicMaterial color="#B9C7E6" /></mesh>)}
    {tape && <mesh position={[0, h / 2 - 0.02, 0.003]} rotation={[0, 0, 0.05]}><planeGeometry args={[0.6, 0.16]} /><meshBasicMaterial color="#F2E2A0" transparent opacity={0.8} /></mesh>}
    {lines.map((l, i) => {
      const k = pop(t - l.t);
      if (t < l.t) return null;
      const lw = w * 0.92, lh = lw * (160 / 1024);
      return (
        <group key={i} position={[0, l.y, 0.004]} scale={[k, k, 1]}>
          <mesh><planeGeometry args={[lw, lh]} /><meshBasicMaterial map={lineTex(l)} transparent /></mesh>
          {l.strike !== undefined && t > l.strike && (
            <mesh position={[(-lw * 0.32) * (1 - clamp((t - l.strike) / 0.3)), 0, 0.002]} scale={[clamp((t - l.strike) / 0.3), 1, 1]}>
              <planeGeometry args={[lw * 0.62, 0.05]} /><meshBasicMaterial color="#E8364F" />
            </mesh>
          )}
        </group>
      );
    })}
  </group>
);

// стол-подложка для вставок (дерево) + карандаш + кружка
export const InsertDesk: React.FC<{wood?: string}> = ({wood = '#8C5A36'}) => {
  const tex = canvasTex('desk-' + wood, 512, 512, (c) => { c.fillStyle = wood; c.fillRect(0, 0, 512, 512); for (let i = 0; i < 40; i++) { c.strokeStyle = `rgba(60,30,10,${0.06 + (i % 5) * 0.02})`; c.lineWidth = 2 + (i % 3); c.beginPath(); c.moveTo(0, i * 13); c.bezierCurveTo(170, i * 13 + 8, 340, i * 13 - 8, 512, i * 13 + 4); c.stroke(); } });
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.8, 0]} receiveShadow><planeGeometry args={[9, 6]} /><meshToonMaterial map={tex} /></mesh>
      <group position={[1.75, 0.84, 0.6]} rotation={[0, 0.5, Math.PI / 2]}>
        <mesh material={toon('#F2B233')} castShadow><cylinderGeometry args={[0.045, 0.045, 1.1, 6]} /></mesh>
        <mesh position={[0, 0.6, 0]} material={toon('#F1D2A8')}><coneGeometry args={[0.045, 0.12, 6]} /></mesh>
      </group>
      {[[-2.2, 1.1, '#FFE27A', 0.3], [2.3, -1.0, '#9FE3D2', -0.2], [-2.4, -1.3, '#FFB3C7', 0.15]].map(([x, z, c, r], i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, r as number]} position={[x as number, 0.805, z as number]}><planeGeometry args={[0.6, 0.6]} /><meshBasicMaterial color={c as string} /></mesh>))}
      <mesh position={[2.0, 0.86, -1.6]} rotation={[0, 0.4, 0]} material={toon('#E8574A')} castShadow><boxGeometry args={[0.35, 0.12, 0.2]} /></mesh>
      <group position={[-1.75, 0.8, -0.7]}>
        <mesh position={[0, 0.2, 0]} material={toon('#3FB6A8')} castShadow><cylinderGeometry args={[0.22, 0.2, 0.4, 24]} /></mesh>
        <mesh position={[0, 0.38, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.19, 24]} /><meshBasicMaterial color="#5B3A26" /></mesh>
      </group>
    </group>
  );
};

// свитер с оленем (на подарочной бумаге)
export const Sweater: React.FC<{t: number; t0: number}> = ({t, t0}) => {
  const knit = canvasTex('knit', 512, 512, (c) => {
    c.fillStyle = '#C8323C'; c.fillRect(0, 0, 512, 512);
    c.fillStyle = 'rgba(255,255,255,0.08)'; for (let y = 0; y < 512; y += 12) for (let x = 0; x < 512; x += 12) { c.beginPath(); c.ellipse(x + 6, y + 6, 4, 6, 0.5, 0, 7); c.fill(); }
    c.fillStyle = '#F4EFE6';
    for (let x = 0; x < 512; x += 32) { c.fillRect(x, 60, 16, 16); c.fillRect(x + 16, 76, 16, 16); c.fillRect(x, 420, 16, 16); c.fillRect(x + 16, 436, 16, 16); }
    // олень пикселями
    const px = (gx: number, gy: number) => c.fillRect(176 + gx * 16, 170 + gy * 16, 16, 16);
    [[2, 0], [6, 0], [2, 1], [3, 1], [5, 1], [6, 1], [3, 2], [4, 2], [5, 2], [4, 3], [5, 3], [3, 4], [4, 4], [5, 4], [6, 4], [7, 4], [8, 4], [3, 5], [4, 5], [5, 5], [6, 5], [7, 5], [8, 5], [3, 6], [8, 6], [3, 7], [8, 7]].forEach(([a, b]) => px(a, b));
    c.fillStyle = '#FFC23D'; px(4, 2.6);
  });
  const k = easeOut(clamp((t - t0) / 0.5));
  return (
    <group position={[0, 0.83, 0]} rotation={[-Math.PI / 2, 0, 0.05]} scale={0.8 + 0.2 * pop(t - t0)}>
      <mesh position={[0, 0, -0.004]}><planeGeometry args={[3.6, 2.6]} /><meshToonMaterial color="#3F7FD9" /></mesh>
      <mesh position={[0, -0.1 + (1 - k) * 0.3, 0.002]}><planeGeometry args={[1.8, 1.9]} /><meshToonMaterial map={knit} /></mesh>
      {[-1, 1].map((s) => <mesh key={s} position={[s * 1.15, 0.25, 0.001]} rotation={[0, 0, s * 0.5]}><planeGeometry args={[0.6, 1.4]} /><meshToonMaterial map={knit} /></mesh>)}
    </group>
  );
};

// большой экран стадиона с «живой» картинкой: кадр-рамка, синий фон, плашка снизу
export const ScreenFrame: React.FC<{label: string; children?: React.ReactNode}> = ({label, children}) => {
  const lab = canvasTex('scr-' + label, 1024, 128, (c) => { c.fillStyle = '#E8364F'; c.fillRect(0, 0, 1024, 128); c.fillStyle = '#FFF'; c.font = '900 76px Nunito'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(label, 512, 68); });
  const bg = canvasTex('scr-bg', 512, 320, (c) => { const g = c.createLinearGradient(0, 0, 0, 320); g.addColorStop(0, '#3C5BD6'); g.addColorStop(1, '#1E2E7A'); c.fillStyle = g; c.fillRect(0, 0, 512, 320); c.fillStyle = 'rgba(255,255,255,0.02)'; for (let y = 0; y < 320; y += 4) c.fillRect(0, y, 512, 1); const r = c.createRadialGradient(256, 150, 10, 256, 150, 260); r.addColorStop(0, 'rgba(255,255,255,0.25)'); r.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = r; c.fillRect(0, 0, 512, 320); });
  return (
    <group>
      <mesh position={[0, 0, 0]}><planeGeometry args={[10, 5.8]} /><meshBasicMaterial map={bg} toneMapped={false} /></mesh>
      {children}
      <mesh position={[0, -2.35, 2.2]} renderOrder={5}><planeGeometry args={[10, 1.1]} /><meshBasicMaterial map={lab} toneMapped={false} /></mesh>
    </group>
  );
};
export {B};
