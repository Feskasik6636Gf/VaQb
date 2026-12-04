// ЭТАЛОННЫЕ ЛОКАЦИИ. Пол y=0, задняя стена при z=-D, камера смотрит в −z. Новая локация = копия ближайшей.
// Планка (style.md §Локации): ≥ 12 предметов в кадре общего плана, 3 плана глубины (передний/средний/дальний),
// окно или источник света, 2+ «рассказывающие» детали (плакат, часы, табличка), пол с рисунком.
import React from 'react';
import * as THREE from 'three';
import {toon, basic, canvasTex, rng} from './toon';
import {BakedWorld, hasWorld, Mood} from './Baked';

type V3 = [number, number, number];
export const B: React.FC<{p: V3; s: V3; c: string; r?: V3; cast?: boolean; e?: string; ei?: number}> = ({p, s, c, r, cast = true, e, ei}) => (
  <mesh position={p} scale={s} rotation={r ?? [0, 0, 0]} material={toon(c, e ? {emissive: e, ei} : {})} castShadow={cast} receiveShadow>
    <boxGeometry args={[1, 1, 1]} />
  </mesh>
);
const Cyl: React.FC<{p: V3; r: number; h: number; c: string; seg?: number; rt?: number}> = ({p, r, h, c, seg = 20, rt}) => (
  <mesh position={p} material={toon(c)} castShadow receiveShadow>
    <cylinderGeometry args={[rt ?? r, r, h, seg]} />
  </mesh>
);
const Ball: React.FC<{p: V3; r: number; c: string; s?: V3}> = ({p, r, c, s}) => (
  <mesh position={p} scale={s ? [s[0] * r, s[1] * r, s[2] * r] : r} material={toon(c)} castShadow>
    <sphereGeometry args={[1, 20, 16]} />
  </mesh>
);
const Pic: React.FC<{p: V3; w: number; h: number; tex: THREE.Texture; r?: V3; frame?: string; glow?: boolean}> = ({p, w, h, tex, r, frame, glow}) => (
  <group position={p} rotation={r ?? [0, 0, 0]}>
    {frame && <B p={[0, 0, -0.02]} s={[w + 0.08, h + 0.08, 0.03]} c={frame} cast={false} />}
    <mesh>
      <planeGeometry args={[w, h]} />
      {glow ? <meshBasicMaterial map={tex} toneMapped={false} /> : <meshToonMaterial map={tex} />}
    </mesh>
  </group>
);

// --- текстуры ---
const tiles = (key: string, a: string, b: string, n = 8, line = 'rgba(0,0,0,0.08)') => {
  const t = canvasTex(key, 512, 512, (c) => {
    const s = 512 / n;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { c.fillStyle = (i + j) % 2 ? a : b; c.fillRect(i * s, j * s, s, s); }
    c.strokeStyle = line; c.lineWidth = 3;
    for (let i = 0; i <= n; i++) { c.beginPath(); c.moveTo(i * s, 0); c.lineTo(i * s, 512); c.stroke(); c.beginPath(); c.moveTo(0, i * s); c.lineTo(512, i * s); c.stroke(); }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
};
const planks = (key: string, base: string) => {
  const t = canvasTex(key, 512, 512, (c) => {
    const R = rng(7);
    c.fillStyle = base; c.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 8; i++) {
      c.fillStyle = `rgba(${R() > 0.5 ? '255,240,220' : '60,30,10'},${0.05 + R() * 0.07})`; c.fillRect(0, i * 64, 512, 64);
      c.fillStyle = 'rgba(40,20,10,0.25)'; c.fillRect(0, i * 64, 512, 3); c.fillRect(R() * 512, i * 64, 3, 64);
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
};
const skyTex = (key: string, top: string, bot: string, trees = true, city = false) =>
  canvasTex(key, 512, 384, (c) => {
    const g = c.createLinearGradient(0, 0, 0, 384); g.addColorStop(0, top); g.addColorStop(1, bot);
    c.fillStyle = g; c.fillRect(0, 0, 512, 384);
    const R = rng(3);
    if (city) for (let i = 0; i < 14; i++) { const w = 30 + R() * 40, h = 90 + R() * 200, x = i * 38 - 10; c.fillStyle = `rgba(70,80,130,${0.35 + R() * 0.3})`; c.fillRect(x, 384 - h, w, h); c.fillStyle = 'rgba(255,230,160,0.5)'; for (let k = 0; k < 8; k++) c.fillRect(x + 5 + (k % 3) * 9, 384 - h + 12 + Math.floor(k / 3) * 18, 4, 7); }
    if (trees) for (let i = 0; i < 7; i++) { c.fillStyle = i % 2 ? '#6FB36A' : '#5AA25F'; c.beginPath(); c.arc(i * 85 + R() * 30, 330 - R() * 40, 60 + R() * 30, 0, Math.PI * 2); c.fill(); }
    c.fillStyle = 'rgba(255,255,255,0.85)';
    for (let i = 0; i < 3; i++) { const x = 60 + i * 170, y = 60 + R() * 50; c.beginPath(); c.ellipse(x, y, 50, 16, 0, 0, Math.PI * 2); c.ellipse(x + 30, y - 10, 34, 16, 0, 0, Math.PI * 2); c.fill(); }
  });
const posterTex = (key: string, bg: string, draw: (c: CanvasRenderingContext2D) => void) =>
  canvasTex(key, 256, 340, (c) => { c.fillStyle = bg; c.fillRect(0, 0, 256, 340); draw(c); });
const textTex = (key: string, text: string, bg: string, fg: string, size = 80, w = 512, h = 160, font = 'Nunito') =>
  canvasTex(key, w, h, (c) => { c.fillStyle = bg; c.fillRect(0, 0, w, h); c.fillStyle = fg; c.font = `900 ${size}px ${font}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, w / 2, h / 2 + 4); });

// --- комната ---
const Room: React.FC<{w: number; d: number; h: number; wall: string; stripe?: string; stripeH?: number; floor: THREE.Texture | string; rep?: number; ceil?: string; side?: boolean}> = ({
  w, d, h, wall, stripe, stripeH = 0.9, floor, rep = 6, ceil, side = true,
}) => {
  if (typeof floor !== 'string') floor.repeat.set(rep, rep * (d / w));
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -d / 2 + 2]} receiveShadow>
        <planeGeometry args={[w, d + 4]} />
        {typeof floor === 'string' ? <meshToonMaterial color={floor} /> : <meshToonMaterial map={floor} />}
      </mesh>
      <B p={[0, h / 2, -d]} s={[w, h, 0.1]} c={wall} cast={false} />
      {side && <B p={[-w / 2, h / 2, -d / 2 + 1]} s={[0.1, h, d + 2]} c={wall} cast={false} />}
      {side && <B p={[w / 2, h / 2, -d / 2 + 1]} s={[0.1, h, d + 2]} c={wall} cast={false} />}
      {stripe && <B p={[0, stripeH / 2, -d + 0.06]} s={[w, stripeH, 0.04]} c={stripe} cast={false} />}
      {stripe && side && [-1, 1].map((s) => <B key={s} p={[s * (w / 2 - 0.06), stripeH / 2, -d / 2 + 1]} s={[0.04, stripeH, d + 2]} c={stripe} cast={false} />)}
      <B p={[0, 0.05, -d + 0.08]} s={[w, 0.1, 0.05]} c="#3b3550" cast={false} />
      {ceil && <B p={[0, h, -d / 2 + 1]} s={[w, 0.08, d + 2]} c={ceil} cast={false} />}
    </group>
  );
};
const Window: React.FC<{p: V3; w: number; h: number; r?: V3; sky: THREE.Texture; frame?: string}> = ({p, w, h, r, sky, frame = '#F4F1EA'}) => (
  <group position={p} rotation={r ?? [0, 0, 0]}>
    <mesh><planeGeometry args={[w, h]} /><meshBasicMaterial map={sky} toneMapped={false} /></mesh>
    {[-1, 0, 1].map((k) => <B key={'v' + k} p={[(k * w) / 2, 0, 0.03]} s={[0.07, h + 0.07, 0.07]} c={frame} cast={false} />)}
    {[-1, 0, 1].map((k) => <B key={'h' + k} p={[0, (k * h) / 2, 0.03]} s={[w + 0.07, 0.07, 0.07]} c={frame} cast={false} />)}
    <B p={[0, -h / 2 - 0.06, 0.1]} s={[w + 0.25, 0.06, 0.2]} c={frame} />
  </group>
);
const Clock: React.FC<{p: V3}> = ({p}) => (
  <group position={p}>
    <mesh rotation={[Math.PI / 2, 0, 0]} material={toon('#2E3350')}><cylinderGeometry args={[0.24, 0.24, 0.05, 32]} /></mesh>
    <mesh position={[0, 0, 0.03]}><circleGeometry args={[0.2, 32]} /><meshBasicMaterial color="#FBF8F0" /></mesh>
    <B p={[0.05, 0.03, 0.05]} s={[0.12, 0.02, 0.01]} r={[0, 0, 0.5]} c="#222" cast={false} />
    <B p={[0, 0.07, 0.05]} s={[0.015, 0.15, 0.01]} c="#222" cast={false} />
  </group>
);
const Plant: React.FC<{p: V3; s?: number}> = ({p, s = 1}) => (
  <group position={p} scale={s}>
    <Cyl p={[0, 0.2, 0]} r={0.16} rt={0.2} h={0.4} c="#C9714B" />
    {[0, 1, 2, 3, 4].map((i) => <Ball key={i} p={[Math.cos(i * 1.3) * 0.12, 0.55 + (i % 2) * 0.15, Math.sin(i * 1.3) * 0.12]} r={0.17} c={i % 2 ? '#4FA45E' : '#3E8E52'} />)}
  </group>
);
const Lamp: React.FC<{p: V3; c?: string}> = ({p, c = '#FFE7B0'}) => (
  <group position={p}>
    {/* светильник — в слое свечения (bloom), см. Post.tsx */}
    <mesh scale={[1.6, 0.06, 0.35]} onUpdate={(o) => o.layers.set(1)}><boxGeometry args={[1, 1, 1]} /><meshBasicMaterial color={new THREE.Color(c).multiplyScalar(0.8)} /></mesh>
    <B p={[0, 0.04, 0]} s={[1.7, 0.03, 0.42]} c="#C9D0DC" cast={false} />
  </group>
);

// ============ ЛОКАЦИИ ============
export const Bedroom: React.FC<{mood?: Mood}> = ({mood}) => {
  if (hasWorld('bedroom')) return <BakedWorld id="bedroom" mood={mood} />;
  const sky = skyTex('sky-morning', '#FFC9A3', '#FFE8C8');
  return (
    <group>
      <Room w={9} d={6} h={3.4} wall="#C7D0EC" stripe="#8E9DD0" stripeH={1.0} floor={planks('pl-bed', '#C9945F')} rep={3} ceil="#E9E4F2" />
      <Window p={[1.6, 1.95, -5.94]} w={1.7} h={1.3} sky={sky} />
      {/* кровать */}
      <group position={[-1.8, 0, -4.2]}>
        <B p={[0, 0.25, 0]} s={[1.6, 0.5, 2.4]} c="#7C5A44" />
        <B p={[0, 0.58, 0.05]} s={[1.5, 0.22, 2.25]} c="#F4F1EA" />
        <B p={[0, 0.72, 0.35]} s={[1.56, 0.12, 1.6]} c="#E8574A" />
        <B p={[0, 0.73, 0.35]} s={[1.57, 0.04, 0.12]} c="#F2B233" cast={false} />
        <B p={[0, 0.76, -0.82]} s={[1.0, 0.18, 0.4]} c="#FFFFFF" />
        <B p={[0, 0.95, -1.18]} s={[1.6, 1.4, 0.12]} c="#6B4A37" />
      </group>
      {/* тумбочка + лампа + будильник */}
      <B p={[-0.5, 0.3, -5.3]} s={[0.6, 0.6, 0.5]} c="#9A6B4C" />
      <Cyl p={[-0.5, 0.78, -5.3]} r={0.05} h={0.35} c="#3a3550" />
      <Cyl p={[-0.5, 1.02, -5.3]} r={0.22} rt={0.12} h={0.25} c="#FFD27A" />
      <B p={[-0.3, 0.66, -5.15]} s={[0.16, 0.12, 0.08]} c="#3F7FD9" />
      {/* шкаф, полка, плакаты, коврик */}
      <B p={[3.4, 1.2, -5.4]} s={[1.4, 2.4, 0.9]} c="#E0B98C" />
      <B p={[3.05, 1.2, -4.94]} s={[0.04, 2.2, 0.02]} c="#8C6A4C" cast={false} />
      <B p={[3.75, 1.2, -4.94]} s={[0.04, 2.2, 0.02]} c="#8C6A4C" cast={false} />
      <Pic p={[-1.6, 2.2, -5.93]} w={0.9} h={1.2} frame="#2E3350" tex={posterTex('p-rocket', '#2C3C7A', (c) => { c.fillStyle = '#F2B233'; c.beginPath(); c.arc(190, 70, 30, 0, 7); c.fill(); c.fillStyle = '#F4F1EA'; c.fillRect(105, 110, 46, 140); c.beginPath(); c.moveTo(105, 110); c.lineTo(128, 60); c.lineTo(151, 110); c.fill(); c.fillStyle = '#E8574A'; c.fillRect(90, 220, 76, 30); c.fillStyle = '#FFB347'; c.beginPath(); c.moveTo(110, 250); c.lineTo(128, 310); c.lineTo(146, 250); c.fill(); })} />
      <Pic p={[0.1, 2.35, -5.93]} w={0.6} h={0.6} frame="#F4F1EA" tex={posterTex('p-wave', '#3FB6A8', (c) => { c.strokeStyle = '#fff'; c.lineWidth = 14; for (let i = 0; i < 4; i++) { c.beginPath(); for (let x = 0; x < 256; x += 8) c.lineTo(x, 100 + i * 50 + Math.sin(x / 20) * 15); c.stroke(); } })} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.6, 0.012, -3]} receiveShadow><circleGeometry args={[1.3, 40]} /><meshToonMaterial color="#F2B233" /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.6, 0.016, -3]}><ringGeometry args={[0.9, 1.0, 40]} /><meshBasicMaterial color="#E8574A" /></mesh>
      <B p={[3.0, 0.15, -3.2]} s={[0.5, 0.3, 0.4]} c="#3F7FD9" />
      <B p={[-3.6, 1.6, -5.85]} s={[1.4, 0.05, 0.25]} c="#8C6A4C" />
      {[0, 1, 2, 3, 4, 5].map((k) => <B key={k} p={[-4.1 + k * 0.2, 1.78, -5.85]} s={[0.12, 0.32, 0.2]} c={['#E8574A', '#3F7FD9', '#F2B233', '#46B37B', '#9B6BD3', '#3FB6A8'][k]} />)}
      <B p={[1.1, 0.03, -2.2]} s={[0.28, 0.05, 0.12]} r={[0, 0.6, 0]} c="#F4F1EA" />
      <Ball p={[2.3, 0.18, -2.6]} r={0.18} c="#E8574A" />
      {/* дверь (выход мамы) */}
      <B p={[4.44, 1.1, -2.6]} s={[0.06, 2.2, 1.0]} c="#F4F1EA" />
    </group>
  );
};

export const Classroom: React.FC<{mood?: Mood}> = ({mood}) => {
  if (hasWorld('classroom')) return <BakedWorld id="classroom" mood={mood} />;   // модель из Blender (worldforge): парты, стулья, свет из окон
  const sky = skyTex('sky-day', '#8FD0F5', '#D9F1FF');
  const board = canvasTex('board', 1024, 400, (c) => {
    c.fillStyle = '#2F4A44'; c.fillRect(0, 0, 1024, 400);
    c.strokeStyle = 'rgba(255,255,255,0.75)'; c.lineWidth = 6; c.font = '700 64px Caveat'; c.fillStyle = 'rgba(255,255,255,0.85)';
    c.fillText('Домашнее задание', 60, 90); c.fillText('§ 14, упр. 3–7', 60, 170);
    c.beginPath(); c.arc(800, 200, 90, 0, Math.PI * 2); c.stroke(); c.beginPath(); c.moveTo(710, 200); c.lineTo(890, 200); c.stroke();
    c.fillText('π r²', 760, 340);
  });
  const desks: React.ReactNode[] = [];
  for (let r = 0; r < 3; r++) for (let k = 0; k < 4; k++) {
    const x = -3.3 + k * 2.2, z = -4.2 + r * 1.9;
    desks.push(
      <group key={`${r}${k}`} position={[x, 0, z]}>
        <B p={[0, 0.7, 0]} s={[1.5, 0.08, 0.75]} c="#2D3044" />
        <B p={[0, 0.35, 0.05]} s={[1.4, 0.62, 0.55]} c="#E3C796" />
        <B p={[-0.3, 0.75, 0.05]} s={[0.36, 0.01, 0.26]} c="#FFFFFF" cast={false} />
      </group>,
    );
  }
  return (
    <group>
      <Room w={11} d={8} h={3.6} wall="#F1EADB" stripe="#3E8F86" stripeH={1.0} floor={tiles('t-class', '#DADCE3', '#CFD2DB', 10)} rep={4} ceil="#F7F4EE" />
      <B p={[-0.6, 2.0, -7.93]} s={[4.2, 1.7, 0.06]} c="#5C4634" />
      <Pic p={[-0.6, 2.0, -7.89]} w={4.0} h={1.55} tex={board} />
      <B p={[-0.6, 1.12, -7.8]} s={[4.0, 0.06, 0.18]} c="#5C4634" />
      <Clock p={[2.6, 2.9, -7.92]} />
      <Pic p={[3.6, 2.0, -7.93]} w={1.0} h={1.3} frame="#2E3350" tex={posterTex('p-atom', '#F7F0DE', (c) => { c.strokeStyle = '#3F7FD9'; c.lineWidth = 7; for (let i = 0; i < 3; i++) { c.save(); c.translate(128, 150); c.rotate(i * 1.05); c.beginPath(); c.ellipse(0, 0, 95, 34, 0, 0, 7); c.stroke(); c.restore(); } c.fillStyle = '#E8574A'; c.beginPath(); c.arc(128, 150, 16, 0, 7); c.fill(); c.fillStyle = '#2E3350'; c.font = '900 34px Nunito'; c.textAlign = 'center'; c.fillText('АТОМ', 128, 300); })} />
      <Pic p={[-3.9, 2.1, -7.93]} w={1.1} h={1.1} frame="#F4F1EA" tex={posterTex('p-planets', '#26346B', (c) => { [['#F2B233', 70, 170, 46], ['#5CC6E8', 150, 120, 20], ['#E8574A', 200, 210, 26], ['#7ED17A', 120, 260, 14]].forEach(([col, x, y, r]) => { c.fillStyle = col as string; c.beginPath(); c.arc(x as number, y as number, r as number, 0, 7); c.fill(); }); })} />
      <Window p={[5.44, 2.0, -5.0]} r={[0, -Math.PI / 2, 0]} w={2.0} h={1.5} sky={sky} />
      <Window p={[5.44, 2.0, -2.2]} r={[0, -Math.PI / 2, 0]} w={2.0} h={1.5} sky={sky} />
      {/* стол учителя */}
      <B p={[-3.6, 0.72, -6.7]} s={[1.8, 0.1, 0.9]} c="#8C5E3C" />
      <B p={[-3.6, 0.35, -6.7]} s={[1.7, 0.65, 0.8]} c="#A9744E" />
      <B p={[-3.2, 0.86, -6.65]} s={[0.5, 0.18, 0.35]} c="#E8574A" />
      <Ball p={[-4.1, 0.86, -6.6]} r={0.11} c="#D93A3A" />
      <Lamp p={[-1, 3.52, -4]} /><Lamp p={[2.5, 3.52, -4]} /><Lamp p={[-1, 3.52, -1]} /><Lamp p={[2.5, 3.52, -1]} />
      {desks}
      <Plant p={[4.6, 0, -7.2]} />
      {/* средний план: рюкзаки у парт, книги, пенал, мусорка, шкаф */}
      {[[-3.9, -3.6, '#3F7FD9'], [0.5, -1.7, '#E8574A'], [2.7, -3.6, '#46B37B'], [-1.7, 0.2, '#9B6BD3'], [3.9, 0.2, '#F2B233']].map(([x, z, c], i) => (
        <group key={i} position={[x as number, 0, z as number]} rotation={[0, i * 0.7, 0]}>
          <B p={[0, 0.22, 0]} s={[0.34, 0.44, 0.18]} c={c as string} />
          <B p={[0, 0.2, 0.1]} s={[0.24, 0.2, 0.05]} c={c as string} />
        </group>))}
      {[-3.3, -1.1, 1.1, 3.3].map((x, i) => <group key={'bk' + i}><B p={[x + 0.4, 0.78, -2.3]} s={[0.28, 0.06, 0.2]} c={['#E8574A', '#3FB6A8', '#F2B233', '#9B6BD3'][i]} /><B p={[x - 0.35, 0.77, -0.4]} s={[0.22, 0.03, 0.08]} c="#46B37B" /></group>)}
      <Cyl p={[4.8, 0.25, -5.6]} r={0.22} rt={0.26} h={0.5} c="#5C6B8A" />
      <B p={[-5.1, 1.0, -3.0]} s={[0.6, 2.0, 1.6]} c="#A9744E" />
      {[0.5, 1.0, 1.5].map((y) => [0, 1, 2, 3, 4].map((k) => <B key={`${y}${k}`} p={[-4.78, y + 0.15, -3.6 + k * 0.28]} s={[0.04, 0.3, 0.2]} c={['#E8574A', '#3F7FD9', '#F2B233', '#46B37B', '#9B6BD3'][(k + y * 2) % 5]} />))}
    </group>
  );
};

export const Corridor: React.FC<{mood?: Mood}> = ({mood}) => {
  if (hasWorld('corridor')) return <BakedWorld id="corridor" mood={mood} />;
  const lockers: React.ReactNode[] = [];
  const cols = ['#3E9C8F', '#2F8A7E'];
  for (let i = 0; i < 16; i++) for (const s of [-1, 1]) {
    const z = 1 - i * 0.62;
    lockers.push(
      <group key={`${i}${s}`} position={[s * 2.2, 0, z]} rotation={[0, -s * Math.PI / 2, 0]}>
        <B p={[0, 1.05, 0]} s={[0.58, 1.9, 0.5]} c={cols[i % 2]} />
        {[0.3, 0.42, 0.54].map((y) => <B key={y} p={[0, 1.55 + y * 0.4, 0.26]} s={[0.36, 0.03, 0.02]} c="#24675F" cast={false} />)}
        <B p={[0.18, 1.0, 0.27]} s={[0.04, 0.16, 0.04]} c="#D8DDE5" cast={false} />
      </group>,
    );
  }
  return (
    <group>
      <Room w={4.4} d={10} h={3.2} wall="#F0E6D2" stripe="#F2B233" stripeH={0.12} floor={tiles('t-corr', '#E6E2DA', '#C9C2B6', 6)} rep={2} ceil="#F7F4EE" />
      {lockers}
      {/* окно в торце, доска объявлений, баннер */}
      <Window p={[0, 1.8, -9.93]} w={2.2} h={1.6} sky={skyTex('sky-day', '#8FD0F5', '#D9F1FF')} />
      <Pic p={[0, 2.85, -9.9]} w={2.4} h={0.42} tex={textTex('ban-school', 'ШКОЛА №17', '#E8574A', '#FFF7E8', 70)} glow />
      {[1, -2, -5, -8].map((z) => <Lamp key={z} p={[0, 3.12, z]} />)}
      <B p={[0, 0.01, -4]} s={[1.2, 0.01, 12]} c="#D9D1C2" cast={false} />
      <B p={[-1.7, 0.3, -5.2]} s={[0.4, 0.06, 1.6]} c="#8C5E3C" /><B p={[-1.7, 0.15, -4.6]} s={[0.35, 0.3, 0.06]} c="#5C4634" /><B p={[-1.7, 0.15, -5.8]} s={[0.35, 0.3, 0.06]} c="#5C4634" />
      <group position={[2.0, 0, -8.6]}><B p={[0, 1.2, 0]} s={[0.5, 1.6, 1.2]} c="#C9A24A" /><B p={[-0.26, 1.25, 0]} s={[0.02, 1.4, 1.05]} c="#BFE3F2" cast={false} />
        {[0.7, 1.15, 1.6].map((y) => <Cyl key={y} p={[-0.1, y, 0]} r={0.07} rt={0.12} h={0.22} c="#F2B233" />)}</group>
      {[0.4, -2.1, -4.5, -6.9].map((z, i) => <Pic key={z} p={[i % 2 ? 1.93 : -1.93, 1.75, z]} r={[0, i % 2 ? -Math.PI / 2 : Math.PI / 2, 0]} w={0.42} h={0.55} tex={posterTex('lk' + i, ['#F2B233', '#E8574A', '#FFFFFF', '#9FE3D2'][i], (c) => { c.fillStyle = '#2E3350'; c.font = '900 46px Nunito'; c.textAlign = 'center'; c.fillText(['КРУЖОК', 'ТИХО!', 'ОЛИМП.', 'ХОР'][i], 128, 170); })} />)}
    </group>
  );
};

export const Market: React.FC<{mood?: Mood}> = ({mood}) => {
  if (hasWorld('market')) return <BakedWorld id="market" mood={mood} />;
  const awn = canvasTex('awning', 512, 128, (c) => { for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#FFF4E4' : '#E8574A'; c.fillRect(i * 64, 0, 64, 128); } });
  const awn2 = canvasTex('awning2', 512, 128, (c) => { for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#FFF4E4' : '#3F7FD9'; c.fillRect(i * 64, 0, 64, 128); } });
  const Stall: React.FC<{x: number; tex: THREE.Texture; sign: string; goods: string[]}> = ({x, tex, sign, goods}) => (
    <group position={[x, 0, -3]}>
      <B p={[0, 0.4, 0]} s={[2.6, 0.8, 1.0]} c="#B98A5E" />
      {[-0.9, 0, 0.9].map((xx) => <B key={xx} p={[xx, 0.4, 0.505]} s={[0.7, 0.6, 0.02]} c="#A8794F" cast={false} />)}
      <B p={[0, 0.82, 0]} s={[2.7, 0.06, 1.1]} c="#8C6342" />
      {goods.map((g, i) => <Ball key={i} p={[-1 + (i % 6) * 0.4, 0.92, -0.2 + Math.floor(i / 6) * 0.35]} r={0.13} c={g} s={g === '#B9C7D6' ? [1.8, 0.6, 0.8] : [1, 1, 1]} />)}
      {[-1.25, 1.25].map((s) => <B key={s} p={[s, 1.5, -0.5]} s={[0.08, 3.0, 0.08]} c="#6B4A37" />)}
      <mesh position={[0, 2.85, 0.1]} rotation={[0.45, 0, 0]} castShadow><planeGeometry args={[2.9, 1.3]} /><meshToonMaterial map={tex} side={THREE.DoubleSide} /></mesh>
      <Pic p={[0, 2.25, 0.55]} w={1.5} h={0.4} tex={textTex('sign-' + sign, sign, '#FFF7E8', '#2E3350', 70)} />
    </group>
  );
  const fish = Array.from({length: 12}, () => '#B9C7D6');
  return (
    <group>
      {/* земля: асфальт + тротуар */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow><planeGeometry args={[40, 30]} /><meshToonMaterial map={tiles('t-pave', '#D8CFC2', '#CEC4B5', 8)} /></mesh>
      {/* дома на заднем плане */}
      {[-9, -5.5, -2, 1.5, 5, 8.5].map((x, i) => (
        <group key={x} position={[x, 0, -9 - (i % 2)]}>
          <B p={[0, 3 + (i % 3), 0]} s={[3.3, 6 + (i % 3) * 2, 2]} c={['#E9B28A', '#9FB7D9', '#E8D6A8', '#C49BC8', '#9FD1B8', '#E99A8A'][i]} />
          {Array.from({length: 12}).map((_, k) => <B key={k} p={[-1 + (k % 3), 1.6 + Math.floor(k / 3) * 1.4, 1.02]} s={[0.5, 0.7, 0.03]} c="#5C6E9A" e="#FFE2A0" ei={0.12} cast={false} />)}
        </group>
      ))}
      <Stall x={-3} tex={awn} sign="РЫБА" goods={fish} />
      <Stall x={1.2} tex={awn2} sign="РЫБА" goods={fish} />
      <Stall x={5.2} tex={awn} sign="ОВОЩИ" goods={['#E8574A', '#F2B233', '#7ED17A', '#E8574A', '#F08A3C', '#7ED17A', '#E8574A', '#F2B233']} />
      {/* фонари, деревья */}
      {[-6.5, 3.2].map((x) => (
        <group key={x} position={[x, 0, -4.5]}>
          <Cyl p={[0, 1.6, 0]} r={0.06} h={3.2} c="#2E3350" />
          <Ball p={[0, 3.3, 0]} r={0.2} c="#FFE7B0" />
        </group>
      ))}
      {[-8, 8].map((x) => (<group key={x} position={[x, 0, -6]}><Cyl p={[0, 0.8, 0]} r={0.15} h={1.6} c="#7A5236" /><Ball p={[0, 2.2, 0]} r={1.0} c="#4FA45E" /><Ball p={[0.5, 2.7, 0.2]} r={0.7} c="#5DB56A" /></group>))}
      <mesh position={[0, 12, -14]}><planeGeometry args={[60, 30]} /><meshBasicMaterial map={skyTex('sky-street', '#7EC4EE', '#DDF1FF', false)} toneMapped={false} /></mesh>
    </group>
  );
};

// стадион: поле, трибуны с упрощённой толпой (LowCrowd — снаружи), табло-экран
export const Stadium: React.FC<{screen?: React.ReactNode; mood?: Mood}> = ({screen, mood}) => {
  if (hasWorld('stadium')) return <><BakedWorld id="stadium" mood={mood} /><group position={[0, 9.0, -15]}>{screen}</group></>;   // экран живой поверх запечённого
  const grass = canvasTex('grass', 512, 512, (c) => { for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#4E9F50' : '#5AAE5B'; c.fillRect(0, i * 64, 512, 64); } c.strokeStyle = 'rgba(255,255,255,0.85)'; c.lineWidth = 6; c.strokeRect(20, 20, 472, 472); c.beginPath(); c.moveTo(20, 256); c.lineTo(492, 256); c.stroke(); c.beginPath(); c.arc(256, 256, 70, 0, 7); c.stroke(); });
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -2]} receiveShadow><planeGeometry args={[30, 22]} /><meshToonMaterial map={grass} /></mesh>
      {/* трибуны: ступени по дуге сзади */}
      {Array.from({length: 7}).map((_, r) => <B key={r} p={[0, 0.4 + r * 0.55, -9 - r * 0.8]} s={[34, 0.55, 0.8]} c={r % 2 ? '#2F3D78' : '#384A8C'} cast={false} />)}
      {/* мачты света */}
      {[-13, 13].map((x) => (
        <group key={x} position={[x, 0, -12]}>
          <Cyl p={[0, 6, 0]} r={0.15} h={12} c="#8C95B5" />
          <mesh position={[0, 12.2, 0]} scale={[2.4, 1.2, 0.3]} onUpdate={(o) => o.layers.set(1)}><boxGeometry args={[1, 1, 1]} /><meshBasicMaterial color={new THREE.Color(1.5, 1.5, 1.6)} /></mesh>
          <B p={[0, 12.2, -0.25]} s={[2.6, 1.4, 0.2]} c="#3A4060" cast={false} />
        </group>
      ))}
      {/* экран */}
      <group position={[0, 9.0, -15]}>
        <B p={[0, 0, -0.2]} s={[10.6, 6.2, 0.3]} c="#1E2238" />
        <B p={[0, -5.4, -0.3]} s={[0.5, 4.6, 0.5]} c="#3A4060" />
        {screen}
      </group>
      <mesh position={[0, 10, -30]}><planeGeometry args={[120, 50]} /><meshBasicMaterial color="#141A3A" /></mesh>
    </group>
  );
};

export const Office: React.FC<{interview?: boolean; mood?: Mood}> = ({interview, mood}) => {
  if (hasWorld(interview ? 'office_interview' : 'office')) return <BakedWorld id={interview ? 'office_interview' : 'office'} mood={mood} />;
  const city = skyTex('sky-office', '#9CCBF0', '#E6F3FF', false, true);
  return (
    <group>
      <Room w={12} d={8} h={3.4} wall="#E4E8EE" stripe="#5C6B8A" stripeH={0.1} floor={tiles('t-office', '#B9C2CF', '#AEB8C6', 6)} rep={3} ceil="#F4F6FA" />
      {[-4, 0, 4].map((x) => <Window key={x} p={[x, 1.95, -7.93]} w={3.2} h={2.0} sky={city} frame="#5C6B8A" />)}
      {!interview && [-3.2, 0, 3.2].map((x) => [-5.4, -2.8].map((z) => (
        <group key={`${x}${z}`} position={[x, 0, z]}>
          <B p={[0, 0.75, 0]} s={[2.2, 0.07, 1.0]} c="#F4F1EA" />
          {[-1, 1].map((s) => <B key={s} p={[s * 1.0, 0.37, 0]} s={[0.06, 0.74, 0.9]} c="#8C95B5" />)}
          <B p={[0, 1.15, -0.25]} s={[0.8, 0.5, 0.05]} c="#23283D" />
          <B p={[0, 1.15, -0.22]} s={[0.72, 0.42, 0.01]} c="#5CC6E8" e="#5CC6E8" ei={0.6} cast={false} />
          <B p={[0, 0.85, -0.25]} s={[0.1, 0.2, 0.1]} c="#23283D" />
          <B p={[0.6, 0.82, 0.15]} s={[0.12, 0.14, 0.12]} c="#E8574A" />
          <B p={[-0.6, 0.8, 0.15]} s={[0.4, 0.03, 0.3]} c="#FFFFFF" />
          <B p={[0.0, 0.48, 0.75]} s={[0.5, 0.08, 0.5]} c="#3D4459" /><B p={[0.0, 0.78, 0.98]} s={[0.5, 0.55, 0.07]} c="#3D4459" /><B p={[0, 0.22, 0.75]} s={[0.06, 0.44, 0.06]} c="#23283D" />
        </group>
      )))}
      {interview && (
        <group position={[0, 0, -3.6]}>
          <B p={[0, 0.75, 0]} s={[2.6, 0.08, 1.2]} c="#7C5A44" />
          <B p={[0, 0.37, 0]} s={[2.4, 0.7, 1.0]} c="#5C4634" />
          <B p={[-0.7, 0.81, 0.1]} s={[0.4, 0.02, 0.55]} c="#FFFFFF" cast={false} />
          <B p={[0.8, 0.86, -0.1]} s={[0.12, 0.16, 0.12]} c="#3F7FD9" />
          <Pic p={[3.5, 2.0, -4.33]} w={1.2} h={0.9} frame="#2E3350" tex={posterTex('p-graph', '#F7F0DE', (c) => { c.strokeStyle = '#46B37B'; c.lineWidth = 12; c.beginPath(); c.moveTo(20, 300); c.lineTo(90, 220); c.lineTo(150, 250); c.lineTo(236, 60); c.stroke(); })} />
        </group>
      )}
      <Plant p={[5.3, 0, -7.2]} s={1.4} /><Plant p={[-5.3, 0, -7.2]} s={1.2} />
      <group position={[-5.2, 0, -4.5]}><B p={[0, 0.5, 0]} s={[0.5, 1.0, 0.5]} c="#F4F1EA" /><Cyl p={[0, 1.3, 0]} r={0.2} h={0.6} c="#8FD0F5" /></group>
      {[-3, 0, 3].map((x) => <Lamp key={x} p={[x, 3.32, -3.5]} />)}
    </group>
  );
};

export const Dining: React.FC<{mood?: Mood}> = ({mood}) => {
  if (hasWorld('dining')) return <BakedWorld id="dining" mood={mood} />;
  const wall = canvasTex('wp-grandma', 512, 512, (c) => { c.fillStyle = '#F2D9C4'; c.fillRect(0, 0, 512, 512); c.fillStyle = 'rgba(201,111,134,0.35)'; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { c.beginPath(); c.arc(i * 64 + (j % 2) * 32 + 16, j * 64 + 32, 9, 0, 7); c.fill(); } });
  wall.wrapS = wall.wrapT = THREE.RepeatWrapping; wall.repeat.set(5, 2);
  return (
    <group>
      <Room w={9} d={6} h={3.3} wall="#F2D9C4" stripe="#8C5E3C" stripeH={0.9} floor={planks('pl-gr', '#A9744E')} rep={3} ceil="#F6E9DC" />
      <mesh position={[0, 2.1, -5.93]}><planeGeometry args={[9, 2.4]} /><meshToonMaterial map={wall} /></mesh>
      <Window p={[2.4, 1.95, -5.9]} w={1.5} h={1.2} sky={skyTex('sky-eve', '#3B3F7A', '#9C7FB8', false, true)} />
      {/* гирлянда */}
      {Array.from({length: 14}).map((_, i) => <Ball key={i} p={[-3.8 + i * 0.58, 3.0 - Math.sin((i / 13) * Math.PI) * 0.35, -5.8]} r={0.07} c={['#F2B233', '#E8574A', '#46B37B', '#3F7FD9'][i % 4]} />)}
      {/* стол со скатертью */}
      <group position={[0, 0, -2.6]}>
        <B p={[0, 0.74, 0]} s={[3.2, 0.06, 1.6]} c="#FFFFFF" />
        <B p={[0, 0.5, 0]} s={[3.25, 0.45, 1.65]} c="#F4EFE6" />
        <B p={[0, 0.25, 0]} s={[2.9, 0.5, 1.3]} c="#7C5A44" />
        {/* торт со свечами */}
        <Cyl p={[0, 0.92, 0]} r={0.36} h={0.3} c="#F7C7D6" />
        <Cyl p={[0, 1.09, 0]} r={0.36} h={0.05} c="#FFFFFF" />
        {[-0.15, 0, 0.15].map((x) => <group key={x}><Cyl p={[x, 1.2, 0.05]} r={0.02} h={0.18} c="#5CC6E8" /><Ball p={[x, 1.33, 0.05]} r={0.035} c="#FFC23D" /></group>)}
        {[-1.1, 1.1].map((x) => <group key={x}><Cyl p={[x, 0.78, 0.3]} r={0.24} h={0.02} c="#FFFFFF" /><Cyl p={[x, 0.86, -0.25]} r={0.07} h={0.18} c="#C8E6F5" /></group>)}
        <Ball p={[-0.6, 0.85, -0.45]} r={0.12} c="#E8574A" /><Ball p={[-0.45, 0.85, -0.5]} r={0.11} c="#F2B233" />
      </group>
      <B p={[-3.6, 1.0, -5.5]} s={[1.2, 2.0, 0.6]} c="#8C5E3C" />
      {[0.5, 1.2, 1.7].map((y) => <B key={y} p={[-3.6, y, -5.18]} s={[1.0, 0.04, 0.05]} c="#5C4634" cast={false} />)}
      <Pic p={[-1.2, 2.2, -5.9]} w={0.7} h={0.9} frame="#C9A24A" tex={posterTex('p-family', '#F7F0DE', (c) => { c.fillStyle = '#252a48'; [[80, 160], [176, 160], [128, 230]].forEach(([x, y]) => { c.beginPath(); c.arc(x, y, 34, 0, 7); c.fill(); }); })} />
    </group>
  );
};

// актовый зал: «600 учеников» — сцена с занавесом + ряды (толпа — LowCrowd)
export const Hall: React.FC<{mood?: Mood}> = ({mood}) => hasWorld('hall') ? <BakedWorld id="hall" mood={mood} /> : (
  <group>
    <Room w={22} d={16} h={6} wall="#E9DCC6" stripe="#8C5E3C" stripeH={1.2} floor={planks('pl-hall', '#C9945F')} rep={6} ceil="#F1E9DA" />
    <B p={[0, 0.5, -14.5]} s={[12, 1.0, 3]} c="#7C5A44" />
    <B p={[0, 3.5, -15.9]} s={[12, 5, 0.1]} c="#B8323C" />
    {[-5.5, 5.5].map((x) => <B key={x} p={[x, 3.5, -15.6]} s={[1.4, 5.2, 0.3]} c="#9A2630" />)}
    <Pic p={[0, 5.3, -15.8]} w={6} h={0.8} tex={textTex('ban-hall', 'ДЕНЬ ШКОЛЫ', '#2E3350', '#F2B233', 90, 768, 120)} glow />
    {[-6, 0, 6].map((x) => [-4, -10, 2].map((z) => <Lamp key={`${x}${z}`} p={[x, 5.9, z]} />))}
    <B p={[0, 3, 7.5]} s={[22, 6, 0.2]} c="#E9DCC6" cast={false} />
    <B p={[0, 0.6, 7.38]} s={[22, 1.2, 0.05]} c="#8C5E3C" cast={false} />
    {[-7, 7].map((x) => <B key={x} p={[x, 1.2, 7.3]} s={[1.6, 2.4, 0.1]} c="#7C5A44" cast={false} />)}
    {[-11, 11].map((x) => <B key={x} p={[x, 3, -4.25]} s={[0.2, 6, 23.5]} c="#E9DCC6" cast={false} />)}
  </group>
);

export const LOCATIONS = {bedroom: Bedroom, classroom: Classroom, corridor: Corridor, market: Market, stadium: Stadium, office: Office, dining: Dining, hall: Hall};

// МИКРО-ГЭГ: кот на прилавке/подоконнике. look — угол головы (следит за происходящим), t — для хвоста
export const Cat: React.FC<{p: V3; t: number; look?: number; c?: string; rot?: number}> = ({p, t, look = 0, c = '#F08A3C', rot = 0}) => (
  <group position={p} rotation={[0, rot, 0]} scale={0.55}>
    <Ball p={[0, 0.25, 0]} r={0.28} c={c} s={[1.35, 0.85, 0.9]} />
    <group position={[0.32, 0.5, 0]} rotation={[0, look, 0]}>
      <Ball p={[0, 0, 0]} r={0.19} c={c} />
      {[-1, 1].map((k) => <mesh key={k} position={[0, 0.17, k * 0.1]} rotation={[k * 0.3, 0, 0]} material={toon(c)}><coneGeometry args={[0.06, 0.13, 8]} /></mesh>)}
      {[-1, 1].map((k) => <mesh key={'e' + k} position={[0.17, 0.03, k * 0.07]} scale={[0.01, 0.035, 0.025]} material={basic('#1b1a2a')}><sphereGeometry args={[1, 10, 8]} /></mesh>)}
    </group>
    <group position={[-0.36, 0.3, 0]} rotation={[0, 0, 0.9 + Math.sin(t * 3) * 0.35]}>
      <mesh position={[0, 0.2, 0]} material={toon(c)}><cylinderGeometry args={[0.035, 0.045, 0.42, 8]} /></mesh>
    </group>
  </group>
);
