// ЛИЦО flat-персонажа: рисуется на холсте (как charforge face.py) и натягивается на переднюю часть головы.
// Маленькие тёмные глаза-овалы с бликом, тонкие брови-штрихи, маленький рот, румянец-штриховка «///».
// Текстура кэшируется по ключу (эмоция, моргание, рот, взгляд) — новые холсты появляются только при смене.
import * as THREE from 'three';
import {HEAD} from './flat';

export type FaceEmo = 'neutral' | 'happy' | 'laugh' | 'surprised' | 'sad' | 'angry' | 'shy' | 'smug' | 'worried' | 'awe';
const SZ = 1024;
// покрытие холста по голове: азимут ±63°, высота ±57°
export const FACE_PHI = 2.2, FACE_THETA = 2.0;
const X = (az: number) => ((az * Math.PI / 180) / FACE_PHI + 0.5) * SZ;
const Y = (el: number) => (0.5 - (el * Math.PI / 180) / FACE_THETA) * SZ;
const PX = SZ / (FACE_PHI * 180 / Math.PI);   // px на градус

const INKC = '#2B2135', EYE = '#4A3147', IRIS = '#8E6A8A', MOUTH = '#B23A4C', TONGUE = '#E9707E', BLUSH = '#E9877F';

const geoCache: {g?: THREE.BufferGeometry} = {};
export const faceGeo = () => {
  if (geoCache.g) return geoCache.g;
  const g = new THREE.SphereGeometry(1.008, 64, 48, Math.PI / 2 - FACE_PHI / 2, FACE_PHI, Math.PI / 2 - FACE_THETA / 2, FACE_THETA);
  const p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i) / 1.008;
    const k = 1 - HEAD.egg * Math.pow(Math.max(0, -y), 2);
    p.setXYZ(i, p.getX(i) * HEAD.R * k, p.getY(i) * HEAD.Ry, p.getZ(i) * HEAD.Rz * k);
  }
  g.computeVertexNormals();
  geoCache.g = g;
  return g;
};

type Ctx = CanvasRenderingContext2D;
const line = (c: Ctx, pts: [number, number][], w = 0.75, col = INKC) => {
  c.strokeStyle = col; c.lineWidth = w * PX; c.lineCap = 'round'; c.lineJoin = 'round';
  c.beginPath(); pts.forEach(([a, e], i) => (i ? c.lineTo(X(a), Y(e)) : c.moveTo(X(a), Y(e)))); c.stroke();
};
const curve = (c: Ctx, a0: number, e0: number, am: number, em: number, a1: number, e1: number, w = 0.75, col = INKC) => {
  c.strokeStyle = col; c.lineWidth = w * PX; c.lineCap = 'round';
  c.beginPath(); c.moveTo(X(a0), Y(e0)); c.quadraticCurveTo(X(am), Y(em), X(a1), Y(e1)); c.stroke();
};
const ell = (c: Ctx, a: number, e: number, rx: number, ry: number, col: string, rot = 0) => {
  c.fillStyle = col; c.beginPath(); c.ellipse(X(a), Y(e), rx * PX, ry * PX, rot, 0, Math.PI * 2); c.fill();
};

const EX = 17, EY = -7;   // глаза: ±17° по азимуту, −7° по высоте
const openEye = (c: Ctx, s: number, lx: number, ly: number, h = 1, lid = 0) => {
  const a = s * EX + lx, e = EY + ly;
  c.save();
  c.beginPath(); c.ellipse(X(a), Y(e), 2.4 * PX, 3.5 * PX * h, 0, 0, Math.PI * 2); c.clip();
  ell(c, a, e, 2.4, 3.5 * h, EYE);
  ell(c, a, e - 1.3 * h, 1.7, 1.6 * h, IRIS);
  ell(c, a - 0.7, e + 1.4 * h, 0.85, 0.95, '#FFFFFF');
  if (lid > 0) { c.globalCompositeOperation = 'destination-out'; c.fillRect(X(a - 4), Y(e + 4), 8 * PX, (lid * 7) * PX); c.globalCompositeOperation = 'source-over'; }
  c.restore();
  // верхнее веко — короткий штрих
  if (lid > 0) line(c, [[a - 2.9, e + 3.5 - lid * 7], [a + 2.9, e + 3.5 - lid * 7]], 0.7);
  else curve(c, a - 2.9, e + 2.6 * h, a, e + 4.4 * h, a + 2.9, e + 2.6 * h, 0.55);
};
const roundEye = (c: Ctx, s: number) => {   // удивление: кольцо с точкой
  const a = s * EX, e = EY + 0.5;
  c.strokeStyle = INKC; c.lineWidth = 0.55 * PX; c.beginPath(); c.ellipse(X(a), Y(e), 2.7 * PX, 3.3 * PX, 0, 0, Math.PI * 2); c.stroke();
  ell(c, a, e, 1.1, 1.3, EYE);
};
const closedHappy = (c: Ctx, s: number) => curve(c, s * EX - 3, EY - 0.6, s * EX, EY + 3.4, s * EX + 3, EY - 0.6, 0.75);
const closedDown = (c: Ctx, s: number) => curve(c, s * EX - 3, EY + 0.6, s * EX, EY - 2.0, s * EX + 3, EY + 0.6, 0.7);
const brow = (c: Ctx, s: number, tilt: number, dy = 0) => {
  // tilt > 0 — внутренний край вниз (злость), < 0 — вверх (грусть)
  const ai = s * 11, ao = s * 23, e = 6.5 + dy;
  line(c, [[ai, e - tilt * 2.2], [ao, e + tilt * 2.2]], 0.7);
};
const blush = (c: Ctx, strong = false) => {
  for (const s of [-1, 1]) for (let k = 0; k < (strong ? 4 : 3); k++) {
    const a = s * 26 + (k - 1) * 2.0 * (strong ? 1.1 : 1), e = -15;
    line(c, [[a - 0.8, e - 1.4], [a + 0.8, e + 1.4]], 0.42, BLUSH);
  }
};

const draw = (c: Ctx, emo: FaceEmo, blink: boolean, mouth: number, lx: number) => {
  const my = -27;
  const ly = 0;
  const eyes = (h = 1, lid = 0) => [-1, 1].forEach((s) => (blink ? closedDown(c, s) : openEye(c, s, lx, ly, h, lid)));
  switch (emo) {
    case 'neutral': eyes(); brow(c, -1, 0); brow(c, 1, 0); break;
    case 'happy': eyes(); brow(c, -1, -0.15, 0.6); brow(c, 1, -0.15, 0.6); blush(c); break;
    case 'laugh': [-1, 1].forEach((s) => closedHappy(c, s)); brow(c, -1, -0.2, 1.4); brow(c, 1, -0.2, 1.4); blush(c, true); break;
    case 'surprised': if (blink) eyes(); else [-1, 1].forEach((s) => roundEye(c, s)); brow(c, -1, -0.1, 3); brow(c, 1, -0.1, 3); break;
    case 'sad': eyes(0.95, 0.12); brow(c, -1, -0.45, 0.5); brow(c, 1, -0.45, 0.5); break;
    case 'angry': eyes(0.9, 0.22); brow(c, -1, 0.55, -1.2); brow(c, 1, 0.55, -1.2);
      { // знак «злость» на лбу
        const a = 24, e = 27; c.strokeStyle = '#E0453F'; c.lineWidth = 0.6 * PX;
        for (const [dx, dy] of [[-1, 1], [1, 1], [1, -1], [-1, -1]]) { c.beginPath(); c.moveTo(X(a + dx * 0.6), Y(e + dy * 0.6)); c.quadraticCurveTo(X(a + dx * 0.8), Y(e + dy * 0.8), X(a + dx * 2.4), Y(e + dy * 0.6)); c.moveTo(X(a + dx * 0.6), Y(e + dy * 0.6)); c.quadraticCurveTo(X(a + dx * 0.8), Y(e + dy * 0.8), X(a + dx * 0.6), Y(e + dy * 2.4)); c.stroke(); }
      } break;
    case 'shy': [-1, 1].forEach((s) => closedDown(c, s)); brow(c, -1, -0.3, 0.6); brow(c, 1, -0.3, 0.6); blush(c, true); break;
    case 'smug': eyes(0.95, 0.42); brow(c, -1, 0.1, 0.4); brow(c, 1, -0.25, 1.4); break;
    case 'worried': eyes(1.05); brow(c, -1, -0.5, 1.2); brow(c, 1, -0.5, 1.2);
      { const a = 27, e = 16; c.fillStyle = '#7FB7E8'; c.beginPath(); c.moveTo(X(a), Y(e + 2.6)); c.quadraticCurveTo(X(a + 1.6), Y(e - 0.2), X(a), Y(e - 0.6)); c.quadraticCurveTo(X(a - 1.6), Y(e - 0.2), X(a), Y(e + 2.6)); c.fill(); }
      break;
    case 'awe': eyes(1.15); [-1, 1].forEach((s) => ell(c, s * EX + 0.9 + lx, EY - 1.4, 0.45, 0.5, '#FFFFFF')); brow(c, -1, -0.2, 2.2); brow(c, 1, -0.2, 2.2); blush(c); break;
  }
  // рот
  const open = mouth > 0 ? mouth : (emo === 'laugh' ? 1 : emo === 'surprised' || emo === 'awe' ? 0.6 : 0);
  if (open > 0 && (emo === 'surprised' || emo === 'awe') && mouth === 0) {
    ell(c, 0, my + 0.5, 1.8, 2.3, MOUTH); line(c, [[-1.8, my + 0.5], [-1.8, my + 0.5]], 0.01);
    c.strokeStyle = INKC; c.lineWidth = 0.5 * PX; c.beginPath(); c.ellipse(X(0), Y(my + 0.5), 1.8 * PX, 2.3 * PX, 0, 0, Math.PI * 2); c.stroke();
  } else if (open > 0) {
    const w = 4.2 + (emo === 'laugh' ? 1.4 : 0), d = 2.2 + 3.2 * open;
    c.fillStyle = MOUTH; c.beginPath(); c.moveTo(X(-w), Y(my + 1)); c.lineTo(X(w), Y(my + 1));
    c.quadraticCurveTo(X(w * 0.9), Y(my + 1 - d), X(0), Y(my + 1 - d)); c.quadraticCurveTo(X(-w * 0.9), Y(my + 1 - d), X(-w), Y(my + 1)); c.fill();
    ell(c, 0, my + 1 - d * 0.72, w * 0.5, d * 0.28, TONGUE);
    c.fillStyle = '#FFFFFF'; c.fillRect(X(-w * 0.8), Y(my + 1), w * 1.6 * PX, 0.9 * PX);
    c.strokeStyle = INKC; c.lineWidth = 0.55 * PX; c.beginPath(); c.moveTo(X(-w), Y(my + 1)); c.lineTo(X(w), Y(my + 1));
    c.quadraticCurveTo(X(w * 0.9), Y(my + 1 - d), X(0), Y(my + 1 - d)); c.quadraticCurveTo(X(-w * 0.9), Y(my + 1 - d), X(-w), Y(my + 1)); c.stroke();
  } else if (emo === 'happy') curve(c, -3.2, my + 1.2, 0, my - 2.2, 3.2, my + 1.2, 0.7);
  else if (emo === 'sad' || emo === 'angry') curve(c, -2.4, my - 1.0, 0, my + 1.4, 2.4, my - 1.0, 0.7);
  else if (emo === 'worried') line(c, [[-2.6, my], [-1.3, my + 0.8], [0, my], [1.3, my + 0.8], [2.6, my]], 0.6);
  else if (emo === 'smug') curve(c, -2.6, my + 0.2, 0.6, my - 1.2, 3.0, my + 1.4, 0.7);
  else if (emo === 'shy') curve(c, -1.6, my + 0.4, 0, my - 0.9, 1.6, my + 0.4, 0.6);
  else line(c, [[-1.8, my], [1.8, my]], 0.65);
};

const tex = new Map<string, THREE.CanvasTexture>();
export const faceTex = (emo: FaceEmo, blink: boolean, mouth: number, look: number) => {
  const m = Math.round(mouth * 3) / 3, lx = Math.round(look * 2) / 2;
  const key = `${emo}|${blink ? 1 : 0}|${m}|${lx}`;
  if (!tex.has(key)) {
    const cv = document.createElement('canvas'); cv.width = SZ; cv.height = SZ;
    const c = cv.getContext('2d')!;
    // черты лица чуть крупнее, чем в Blender: ролик смотрят с телефона
    c.translate(X(0), Y(-10)); c.scale(1.22, 1.22); c.translate(-X(0), -Y(-10));
    draw(c, emo, blink, m, lx * 1.6);
    const t = new THREE.CanvasTexture(cv);
    t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    tex.set(key, t);
  }
  return tex.get(key)!;
};
const mats = new Map<string, THREE.MeshBasicMaterial>();
export const faceMat = (emo: FaceEmo, blink: boolean, mouth: number, look: number) => {
  const t = faceTex(emo, blink, mouth, look);
  const k = t.uuid;
  if (!mats.has(k)) mats.set(k, new THREE.MeshBasicMaterial({map: t, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2}));
  mats.get(k)!.userData.flat = true;
  return mats.get(k)!;
};
