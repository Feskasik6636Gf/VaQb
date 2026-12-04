// ПРИЧЁСКИ flat-персонажа (перенос charforge hair.py): «шлем» по линии роста + широкие плоские пряди-«перья».
// Все причёски собираются один раз на (стиль, зерно, головной убор) и кэшируются.
import * as THREE from 'three';
import {capGeo, clumpGeo, Clump, hl, hp, merge, jit, HEAD} from './flat';

export type HairStyle = 'none' | 'feather' | 'zigzag' | 'side' | 'bob' | 'long' | 'bun' | 'puffs' | 'curly' | 'grandma' | 'beanie' | 'cap' | 'spiky' | 'fringe';
export type HairParts = {hair?: THREE.BufferGeometry; hat?: THREE.BufferGeometry; hatBand?: THREE.BufferGeometry; brim?: THREE.BufferGeometry; balls?: [number, number, number, number][]};

const ss = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const sphere = (c: THREE.Vector3, r: number): [number, number, number, number] => [c.x, c.y, c.z, r];

type Hat = {line: (az: number) => number; s: number};

const feather = (J: (a: number) => number, sweep: 1 | -1, hat?: Hat): THREE.BufferGeometry[] => {
  const nape = -54, sc = 1.06;
  const out: THREE.BufferGeometry[] = [capGeo(hl(32, -10, nape, 1.1), () => sc)];
  const top = (az: number, el: number) => (hat ? Math.min(el, hat.line(az) - 6) : el);
  const add = (c: Clump) => out.push(clumpGeo(c, hat));
  for (let az = 100; az < 265; az += 26) {
    const elEnd = Math.max(-30 - 24 * Math.pow(Math.max(0, -Math.cos(az * Math.PI / 180)), 1.5), nape - 4);
    add({az0: az + J(6), el0: top(az, 45 + J(5)), az1: az + J(8), el1: elEnd + J(4), width: 0.5, s: sc + 0.015, tipOut: 0.08, lift: 0.03, thick: 0.3});
  }
  for (const g of [-1, 1]) {
    add({az0: g * 50, el0: top(g * 50, 55), az1: g * (88 + J(4)), el1: -16 + J(4), width: 0.44, s: sc + 0.02, tipOut: 0.15, lift: 0.03, sway: 0.03 * g, thick: 0.28});
    add({az0: g * 72, el0: top(g * 72, 45), az1: g * (102 + J(4)), el1: -30 + J(4), width: 0.38, s: sc + 0.015, tipOut: 0.17, lift: 0.02, sway: 0.02 * g, thick: 0.28});
  }
  const n = 5;
  for (let i = 0; i < n; i++) {
    const t = -1 + (2 * i) / (n - 1);
    const az0 = -sweep * 22 + t * 30, az1 = az0 + sweep * (26 + 12 * Math.abs(t)) + J(4);
    if (!hat) add({az0, el0: 80, az1, el1: 8 + 9 * Math.abs(t) + J(4), width: 0.52, s: sc + 0.03 + 0.008 * i, tipOut: 0.11 + J(0.03), lift: 0.06, thick: 0.28, ease: 0.9, sway: 0.03 * sweep});
    else { const e0 = hat.line(az0) - 8; add({az0, el0: e0, az1: az0 + (az1 - az0) * 0.5, el1: e0 - 6 - 3 * Math.abs(t), width: 0.44, s: sc + 0.004 * i, tipOut: 0.05, lift: 0, thick: 0.22, ease: 0.9}); }
  }
  if (!hat) for (let i = 0; i < 7; i++) { const az = -150 + i * 50; add({az0: az, el0: 86, az1: az * 1.05 + J(8), el1: 54 + J(5), width: 0.46, s: sc + 0.045, tipOut: 0.1, lift: 0.05, thick: 0.3}); }
  return out;
};

const zigzag = (o: {fringe?: number; side?: number; nape?: number; teeth?: number; span?: number; depth?: number} = {}) => {
  const {fringe = 30, side = -6, nape = -52, teeth = 6, span = 62, depth = 14} = o;
  const back = hl(side, side, nape, 1.1);
  const base = (az: number) => { const a = Math.abs(az); if (a <= span) return fringe; if (a <= span + 16) return fringe + (side - fringe) * ss(span, span + 16, a); return back(az); };
  const low = (az: number) => {
    let el = base(az);
    if (Math.abs(az) < span) { const fr = (((az + span) / (2 * span)) * teeth) % 1; const v = 1 - Math.abs(2 * fr - 1); el -= depth * v * ss(span, span * 0.75, Math.abs(az)); }
    return el;
  };
  return capGeo(low, (_az, el) => 1.06 + 0.03 + 0.04 * ss(10, 70, el), 0.97, 240, 22);
};

export const buildHair = (style: HairStyle, seed: number, opt: {sweep?: 1 | -1} = {}): HairParts => {
  const J = jit(seed + 11);
  const sweep = opt.sweep ?? (seed % 2 ? 1 : -1);
  const sc = 1.06;
  switch (style) {
    case 'none': return {};
    case 'feather': case 'fringe': return {hair: merge(feather(J, sweep))};
    case 'zigzag': case 'spiky': return {hair: merge([zigzag()])};
    case 'side': {
      const out = [capGeo(hl(30, -12, -56, 1.1), () => sc)];
      const add = (c: Clump) => out.push(clumpGeo(c));
      for (let az = 95; az < 270; az += 22) { const elEnd = Math.max(-34 - 26 * Math.pow(Math.max(0, -Math.cos(az * Math.PI / 180)), 1.5), -60); add({az0: az + J(6), el0: 40 + J(6), az1: az + J(10), el1: elEnd + J(5), width: 0.42, s: sc + 0.012, tipOut: 0.05, lift: 0.025}); }
      for (const g of [-1, 1]) for (const [k, az] of [[0, 62], [1, 80]]) add({az0: g * (az - 15), el0: 40, az1: g * (az + 4 + J(4)), el1: -28 - k * 6 + J(4), width: 0.32, s: sc + 0.012, tipOut: 0.07, lift: 0.02, sway: 0.02 * g});
      for (let i = 0; i < 7; i++) { const az = -30 + (85 * i) / 6; add({az0: -30 + i * 2, el0: 66, az1: (az + 18) * sweep, el1: 12 + i * 2 + J(3), width: 0.34, s: sc + 0.02, tipOut: 0.06, lift: 0.04, ease: 0.8}); }
      for (let i = 0; i < 8; i++) { const az = -120 + (260 * i) / 7; add({az0: az, el0: 84, az1: az * 1.05, el1: 50, width: 0.36, s: sc + 0.03, tipOut: 0.05, lift: 0.03}); }
      return {hair: merge(out)};
    }
    case 'bob': case 'long': {
      const long = style === 'long';
      const out = [capGeo(hl(34, -18, long ? -40 : -58, 1.1), () => sc)];
      const add = (c: Clump) => out.push(clumpGeo(c));
      if (long) {
        for (let az = 76; az < 285; az += 23) add({az0: 6 + (az - 180) * 0.15, el0: 84, az1: az + J(5), el1: -30 + J(5), width: 0.6, s: sc + 0.015, lift: 0.03, drop: 0.2 * (0.85 + J(0.1)), tipOut: 0, thick: 0.26, tipW: 0.05});
        for (const g of [-1, 1]) for (let k = 0; k < 2; k++) add({az0: 12, el0: 80, az1: g * (66 + 14 * k), el1: -26, width: 0.42, s: sc + 0.02, lift: 0.03, drop: 0.2 * (0.72 - 0.1 * k), thick: 0.26, ease: 0.8, sway: 0.02 * g, tipW: 0.05});
        for (let i = 0; i < 5; i++) { const az = -40 + 20 * i; add({az0: 12, el0: 72, az1: az + (az > 12 ? 18 : -10), el1: 14 + Math.abs(az) * 0.1, width: 0.32, s: sc + 0.02, tipOut: 0.05, lift: 0.03}); }
      } else {
        for (let az = 60; az <= 300; az += 15) { const elEnd = -52 - 16 * Math.pow(Math.max(0, -Math.cos(az * Math.PI / 180)), 1.5); add({az0: az < 180 ? az * 0.3 : (az - 360) * 0.3, el0: 84, az1: az, el1: elEnd + J(3), width: 0.42, s: sc + 0.02, lift: 0.05, tipOut: -0.02, thick: 0.34}); }
        for (let i = 0; i < 7; i++) { const az = -48 + 16 * i; add({az0: az * 0.4, el0: 70, az1: az, el1: 10, width: 0.32, s: sc + 0.02, tipOut: 0.03, lift: 0.03}); }
      }
      return {hair: merge(out)};
    }
    case 'bun': case 'grandma': case 'puffs': {
      const out = [capGeo(hl(34, -18, -58, 1.1), () => sc)];
      for (let i = 0; i < 5; i++) { const az = -42 + 21 * i; out.push(clumpGeo({az0: az * 0.5, el0: 66, az1: az * 1.1, el1: 18 + J(3), width: 0.3, s: sc + 0.015, tipOut: 0.04, lift: 0.02})); }
      for (const g of [-1, 1]) out.push(clumpGeo({az0: g * 40, el0: 50, az1: g * 66, el1: -22, width: 0.24, s: sc + 0.012, tipOut: 0.03, lift: 0.01}));
      const balls = style === 'puffs' ? [-1, 1].map((g) => sphere(hp(g * 70, 52, sc + 0.32), HEAD.R * 0.42))
        : [sphere(hp(180, style === 'grandma' ? 40 : 58, sc + (style === 'grandma' ? 0.3 : 0.2)), HEAD.R * (style === 'grandma' ? 0.5 : 0.42))];
      return {hair: merge(out), balls};
    }
    case 'curly': {
      const out = [capGeo(hl(32, -12, -52, 1.1), () => 1.08)];
      const balls: [number, number, number, number][] = [];
      for (let i = 0; i < 46; i++) {
        let az = J(180), el = 30 + J(55);
        if (Math.abs(az) < 50 && el < 25) el = 25 + Math.abs(J(15));
        balls.push(sphere(hp(az, el, 1.12), HEAD.R * (0.2 + Math.abs(J(0.06)))));
      }
      return {hair: merge(out), balls};
    }
    case 'beanie': {
      const line = hl(18, 6, -4);
      const hat: Hat = {line, s: 1.13};
      const dome = capGeo(line, (az, el) => 1.13 + 0.08 * Math.pow(Math.max(0, Math.sin(el * Math.PI / 180)), 3) * (0.6 + 0.2 * Math.cos((az - 180) * Math.PI / 180)), 1.08, 120, 20);
      const band = capGeo((az) => line(az) - 2, () => 1.17, 1.1, 120, 4, (az) => line(az) + 12);
      return {hair: merge(feather(J, sweep, hat)), hat: dome, hatBand: band};
    }
    case 'cap': {
      const line = hl(26, 8, 2);
      const hat: Hat = {line, s: 1.1};
      const dome = capGeo(line, () => 1.1, 1.05, 120, 18);
      const out: THREE.BufferGeometry[] = [];
      for (let az = 70; az <= 290; az += 22) out.push(clumpGeo({az0: az, el0: line(az) - 4, az1: az + J(6), el1: -30 + J(4), width: 0.44, s: 1.06, tipOut: 0.06, lift: 0.01, thick: 0.26}, hat));
      // козырёк: изогнутая пластина спереди
      const pts: number[] = [], idx: number[] = [], uv: number[] = [];
      const N = 24;
      for (let i = 0; i < N; i++) {
        const a = -62 + (124 * i) / (N - 1);
        const pin = hp(a, line(a) + 3, 1.097);
        const dir = new THREE.Vector3(Math.sin(a * Math.PI / 180) * 0.9, 0, Math.cos(a * Math.PI / 180)).normalize();
        const pout = pin.clone().addScaledVector(dir, 0.55 * HEAD.R * Math.cos(a * Math.PI / 180 * 0.9)).add(new THREE.Vector3(0, -0.06 * HEAD.R, 0));
        for (const [p, dy] of [[pin, 0], [pout, 0], [pin, -0.025 * HEAD.R], [pout, -0.025 * HEAD.R]] as [THREE.Vector3, number][]) { pts.push(p.x, p.y + dy, p.z); uv.push(0, 0); }
      }
      for (let i = 0; i < N - 1; i++) {
        const a = i * 4, b = a + 4;
        idx.push(a, a + 1, b + 1, a, b + 1, b);           // верх
        idx.push(a + 2, b + 3, a + 3, a + 2, b + 2, b + 3); // низ
        idx.push(a + 1, a + 3, b + 3, a + 1, b + 3, b + 1); // край
      }
      const brim = new THREE.BufferGeometry();
      brim.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
      brim.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      brim.setIndex(idx); brim.computeVertexNormals();
      return {hair: out.length ? merge(out) : undefined, hat: dome, brim};
    }
  }
  return {};
};

const cache = new Map<string, HairParts>();
export const hairParts = (style: HairStyle, seed: number, sweep?: 1 | -1) => {
  const k = `${style}|${seed % 7}|${sweep ?? 0}`;
  if (!cache.has(k)) cache.set(k, buildHair(style, seed % 7, {sweep}));
  return cache.get(k)!;
};
