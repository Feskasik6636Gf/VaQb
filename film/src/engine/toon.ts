// Материалы «мультяшного 3D»: ступенчатый свет (4 тона) + контур обратной оболочкой.
// ПЛАНКА (проверяется tools/look_check.py): у героя кадра ≥ 3 различимых тона светотени, контур 1,5–3 px.
import * as THREE from 'three';

let _grad: THREE.DataTexture | null = null;
export const gradientMap = () => {
  if (_grad) return _grad;
  // 4 ступени: тень, полутень, свет, блик-свет (v2: тень светлее и цветнее — как у рисованного оригинала)
  const steps = [115, 179, 255]; // 3 ступени: 0,45 / 0,7 / 1,0
  const data = new Uint8Array(steps.length * 4);
  steps.forEach((v, i) => data.set([v, v, v, 255], i * 4));
  _grad = new THREE.DataTexture(data, steps.length, 1, THREE.RGBAFormat);
  _grad.minFilter = THREE.NearestFilter;
  _grad.magFilter = THREE.NearestFilter;
  _grad.needsUpdate = true;
  return _grad;
};

const cache = new Map<string, THREE.Material>();
export const toon = (color: string, opts: {emissive?: string; ei?: number; key?: string; rim?: boolean} = {}) => {
  const k = `${color}|${opts.emissive ?? ''}|${opts.ei ?? 0}|${opts.key ?? ''}|${opts.rim === false ? 'norim' : ''}`;
  if (!cache.has(k)) {
    const m = new THREE.MeshToonMaterial({color, gradientMap: gradientMap()});
    // контурный свет (rim) + холодная подкраска тени — прямо в шейдере материала
    m.onBeforeCompile = (sh) => {
      sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', `
        vec3 _V = normalize(vViewPosition);
        float _rim = ${opts.rim === false ? '0.0' : 'smoothstep(0.8, 0.83, 1.0 - clamp(dot(normal, _V), 0.0, 1.0)) * step(0.0, normal.y + 0.2)'};
        float _l = dot(outgoingLight, vec3(0.299, 0.587, 0.114));
        float _base = dot(diffuseColor.rgb, vec3(0.299, 0.587, 0.114)) + 0.001;
        float _sh = 1.0 - smoothstep(0.35, 0.75, _l / _base);
        outgoingLight = mix(outgoingLight, outgoingLight * vec3(0.9, 0.91, 1.06), _sh * 0.5);
        outgoingLight += vec3(0.66, 0.72, 1.0) * _rim * 0.45 * (0.35 + _base);
        #include <opaque_fragment>`);
    };
    m.customProgramCacheKey = () => 'toon-rim-v2' + (opts.rim === false ? 'n' : 'r');
    if (opts.emissive) { m.emissive = new THREE.Color(opts.emissive); m.emissiveIntensity = opts.ei ?? 1; }
    cache.set(k, m);
  }
  return cache.get(k)!;
};
export const basic = (color: string, opacity = 1) => {
  const k = `b|${color}|${opacity}`;
  if (!cache.has(k)) cache.set(k, new THREE.MeshBasicMaterial({color, transparent: opacity < 1, opacity, depthWrite: opacity >= 1}));
  return cache.get(k)!;
};
export const INK = '#171a2e';
export const outlineMat = () => {
  if (!cache.has('outline')) cache.set('outline', new THREE.MeshBasicMaterial({color: INK, side: THREE.BackSide}));
  return cache.get('outline')!;
};

// Холст → текстура (вывески, плакаты, вставки). Рисуем один раз и кэшируем по ключу.
const tcache = new Map<string, THREE.CanvasTexture>();
export const canvasTex = (key: string, w: number, h: number, draw: (c: CanvasRenderingContext2D) => void) => {
  if (tcache.has(key)) return tcache.get(key)!;
  const cv = document.createElement('canvas');
  cv.width = w; cv.height = h;
  const c = cv.getContext('2d')!;
  draw(c);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  tcache.set(key, t);
  return t;
};

// детерминированный ГПСЧ
export const rng = (seed: number) => {
  let s = seed >>> 0 || 1;
  return () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
};
