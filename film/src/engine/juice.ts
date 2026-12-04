// Отдача (juice): все появления — с перелётом и пружинным возвратом. Параметры — references/style.md §Отдача.
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const easeInOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
export const easeOut = (t: number) => 1 - Math.pow(1 - t, 3);

// пружина: 0 → 1 с перелётом ~18 % и затуханием за ~0,45 с (при 30 к/с ≈ 14 кадров)
export const spring = (tSec: number, freq = 2.6, damp = 6.5) => {
  if (tSec <= 0) return 0;
  return 1 - Math.exp(-damp * tSec) * Math.cos(2 * Math.PI * freq * tSec);
};
// «вбивание»: масштаб 0 → 1.28 → 0.94 → 1
export const pop = (tSec: number) => (tSec <= 0 ? 0 : spring(tSec, 2.4, 7));
// шейк на удар: амплитуда a (в единицах сцены), затухание за dur секунд
export const shake = (tSec: number, a = 0.04, dur = 0.35, seed = 1) => {
  if (tSec < 0 || tSec > dur) return [0, 0];
  const k = (1 - tSec / dur) ** 2 * a;
  return [Math.sin(tSec * 71 + seed) * k, Math.cos(tSec * 59 + seed * 2) * k];
};
// плавный шум для «ручной» камеры
export const wobble = (t: number, seed = 0) =>
  Math.sin(t * 0.9 + seed) * 0.6 + Math.sin(t * 2.3 + seed * 1.7) * 0.3 + Math.sin(t * 4.1 + seed * 0.3) * 0.1;
