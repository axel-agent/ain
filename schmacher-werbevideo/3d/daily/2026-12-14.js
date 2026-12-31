// „Die Bewerbung“ – Standbilder für die „Arbeitsproben“ im Lebenslauf
// 0 Halle aus der schräg vom Tor Richtung Galerie · 1 Blick von der Galerie in die Halle · 2 Front bei Tag mit offenem Tor
import { look } from './2026-11-24.js';
const SUNB = { elev: 30, azim: 25, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const INT = { ...SUNB, exposure: 0.42, hemiI: 0.28, intI: 1.05, fogD: 0.0001 };
export const DURATION = 3;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3;
  const S = (o) => ({ dur: 1, ao: 0.9, ease: k => k, shadowR: 14, look: INT, doorOpen: 1, van: [30, 30], ...o });
  return [
    S({ pos: [[X - 1.5, 2.0, -0.8], [X - 1.5, 2.0, -0.8]], target: [[X + 0.9, 2.6, -12], [X + 0.9, 2.6, -12]], fov: 66, shadowC: [X, 0, -7] }),
    S({ pos: [[X - 1.0, 5.0, -9.4], [X - 1.0, 5.0, -9.4]], target: [[X + 0.4, 0.4, -3], [X + 0.4, 0.4, -3]], fov: 60, shadowC: [X, 0, -7] }),
    S({ look: look(0.5), pos: [[X - 4, 1.2, 7], [X - 4, 1.2, 7]], target: [[X + 0.5, 3.4, -2], [X + 0.5, 3.4, -2]], fov: 52, shadowC: [X, 0, 0], shadowR: 25 }),
  ];
};
