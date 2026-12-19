// „Das Puzzle“ – Innen-Standbilder für die Zeitraffer-Puzzles
// 1 Halle schräg Richtung Galerie · 2 Büro Richtung Fensterband · 3 Fußbodenheizung (Röntgen) schräg
import { look } from './2026-11-24.js';
const SUNB = { elev: 30, azim: 25, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const INT = { ...SUNB, exposure: 0.42, hemiI: 0.28, intI: 1.05, fogD: 0.0001 };
export const DURATION = 3;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3;
  const S = (o) => ({ dur: 1, ao: 0.9, ease: k => k, shadowR: 14, look: INT, doorOpen: 1, van: [30, 30], ...o });
  return [
    S({ pos: [[X - 0.6, 2.4, -1.6], [X - 0.6, 2.4, -1.6]], target: [[X + 0.3, 2.7, -12], [X + 0.3, 2.7, -12]], fov: 66, shadowC: [X, 0, -7] }),
    S({ pos: [[24.8, 4.4, -11.2], [24.8, 4.4, -11.2]], target: [[21.8, 4.2, -14.6], [21.8, 4.2, -14.6]], fov: 62, shadowC: [X, 0, -12], shadowR: 12 }),
    S({ floorx: [0.3, 0.3], pos: [[X - 1.2, 1.8, -6], [X - 1.2, 1.8, -6]], target: [[X + 0.8, 0, -9], [X + 0.8, 0, -9]], fov: 64, shadowC: [X, 0, -7] }),
  ];
};
