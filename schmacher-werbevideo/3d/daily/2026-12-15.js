// „Vom Plan zur Halle“ – Standbilder, die erst als Bauplan gezeichnet und dann eingefärbt werden
// 0 Front von rechts mit offenem Tor · 1 Halle mittig, Blick nach oben (Raumhöhe) · 2 Büro auf der Galerie
import { look } from './2026-11-24.js';
const SUNB = { elev: 30, azim: 25, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const INT = { ...SUNB, exposure: 0.42, hemiI: 0.28, intI: 1.05, fogD: 0.0001 };
export const DURATION = 3;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3;
  const S = (o) => ({ dur: 1, ao: 0.9, ease: k => k, shadowR: 14, look: INT, doorOpen: 1, van: [30, 30], ...o });
  return [
    S({ look: look(0.5), pos: [[X + 5, 1.6, 9], [X + 5, 1.6, 9]], target: [[X - 0.5, 3.0, -2], [X - 0.5, 3.0, -2]], fov: 52, shadowC: [X, 0, 0], shadowR: 25 }),
    S({ pos: [[X + 0.2, 1.3, -0.6], [X + 0.2, 1.3, -0.6]], target: [[X + 0.2, 4.2, -12], [X + 0.2, 4.2, -12]], fov: 70, shadowC: [X, 0, -7] }),
    S({ pos: [[23.2, 4.6, -10.6], [23.2, 4.6, -10.6]], target: [[23.0, 4.0, -15], [23.0, 4.0, -15]], fov: 64, shadowC: [X, 0, -12], shadowR: 12 }),
  ];
};
